#!/usr/bin/env python3
"""Prepare, check and export response-bound Qwen Q1 review decisions.

The fixed original full-workload archive supplies all source bytes. AI proposals
never fill final decisions. This unit performs no model calls or Q1/Q3 scoring.
The existing archive verifier reconstructs its already recorded Q2 observation.
The bounded OOXML reader follows the preserved q3_q1_review_assisted_v1 reader's
approach to relationships, shared strings and formula-range rejection, with this
unit's independently reconstructed source and revised review layout.
"""
from __future__ import annotations

import argparse
import base64
import copy
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import posixpath
import re
import stat
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
COUNT = 204
MAX_JSON = 8 * 1024 * 1024
MAX_WORKBOOK = 8 * 1024 * 1024
MAX_XML = 12 * 1024 * 1024
MAX_EXPANDED = 24 * 1024 * 1024
LABELS = frozenset({'SUPPORTED', 'UNSUPPORTED', 'ABSTAIN', 'UNKNOWN'})
WORKBOOK_NAME = 'QWEN_Q3_REVIEW_204_v0.xlsx'
HEADERS = ('ordinal', 'example_id', 'final_label', 'proposed_label', 'reason_hu',
           'review_notes', 'needs_review', 'task_form', 'stop_reason', 'read_response')
PROPOSAL_ORIGIN = 'AI-assisted review; not owner-adopted'
SOURCE_RUN_URL = 'https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50694277908'
START_FORMULAS = {
    'C6': 'SUM(C14:C17)', 'C7': 'C5-C6',
    'C11': 'IF(C7>0,"Döntésekre vár",IF(OR(C8="",C9=""),"Név / időpont hiányzik","Ellenőrzésre átadható"))',
    **{f'C{row}': f'COUNTIFS(Labels!$D$7:$D$210,B{row})' for row in range(14, 18)},
}
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'


class ReviewError(ValueError):
    pass


class PendingReview(ReviewError):
    pass


def require(condition, code):
    if not condition:
        raise ReviewError(code)


def fields(value, names, code):
    require(type(value) is dict and set(value) == set(names.split()), code)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + '\n').encode('utf-8')


def line_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'duplicate_json_key')
            result[key] = value
        return result

    def reject_constant(value):
        raise ReviewError('nonfinite_json_number')

    try:
        text = raw.decode('utf-8', 'strict')
        require(not text.startswith('\ufeff'), 'json_bom')
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant)
        line_bytes(value)  # Reject escaped lone surrogates and non-finite floats.
        return value
    except (UnicodeError, json.JSONDecodeError, RecursionError, OverflowError) as exc:
        raise ReviewError('invalid_json') from exc


def _directory(path):
    """Open an existing lexical absolute directory without following symlinks."""
    require(hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY'), 'posix_required')
    parts = Path(os.path.abspath(os.fspath(path))).parts
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in parts[1:]:
            newer = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = newer
        return fd
    except BaseException:
        os.close(fd)
        raise


def read_bounded(path, limit=MAX_JSON):
    path = Path(path)
    parent = _directory(path.parent)
    fd = None
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_size <= limit, 'input_not_bounded_regular')
        chunks, total = [], 0
        while True:
            block = os.read(fd, min(65536, limit + 1 - total))
            if not block:
                break
            chunks.append(block)
            total += len(block)
            require(total <= limit, 'input_too_large')
        after = os.fstat(fd)
        current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        require(signature(before) == signature(after) == signature(current)
                and total == before.st_size, 'input_changed_during_read')
        return b''.join(chunks)
    except OSError as exc:
        raise ReviewError('unsafe_or_unreadable_input') from exc
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def _archive_module():
    name = '_next_reference_q3_review_full_archive_v0'
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(
        'check_next_reference_full_archive_v0.py'))
    require(spec is not None and spec.loader is not None, 'archive_checker_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def reconstruct(source_root=None, archive=None):
    """Return independently reconstructed source bytes and a blank review template.

    Keys: examples, examples_raw, source_bindings, source_bindings_raw,
    decisions, decisions_raw. No caller-supplied proposal or result is read.
    """
    root = Path(source_root) if source_root is not None else ROOT
    checker = _archive_module()
    path = Path(archive) if archive is not None else root / checker.FULL_ARCHIVE_PATH
    raw = read_bounded(path, checker.FULL_ANCHOR['archive_size_bytes'])
    require(len(raw) == checker.FULL_ANCHOR['archive_size_bytes']
            and sha256(raw) == checker.FULL_ANCHOR['archive_sha256'], 'original_archive_binding')
    payloads = checker._read_archive(raw)
    checked = checker._review(payloads, root)
    prefix = 'source/PULSE_safe_pack_v0/examples/q3_native_capture_v0/'
    tasks = [strict_json(row) for row in payloads[prefix + 'TASKS_DRAFT.jsonl'].splitlines()]
    by_id = {row['task_id']: row for row in tasks}
    require(len(tasks) == len(by_id) == COUNT, 'task_coverage')
    context_record = strict_json(payloads[prefix + 'SOURCE_CONTEXT_BINDINGS.json'])
    source_record = strict_json(payloads['source/PULSE_safe_pack_v0/examples/'
                                      'next_reference_cpu_model_v0/source_bindings_v0.json'])
    source_paths = {row['source_id']: row['local_path'] for row in source_record['files']}
    contexts = {}
    for row in context_record['contexts']:
        source = payloads['source/' + source_paths['q3_source_' + row['source_id']]]
        selected = source[row['byte_start']:row['byte_end_exclusive']]
        require(len(selected) == row['size_bytes'] and sha256(selected) == row['sha256'],
                'original_context_binding')
        contexts[row['context_id']] = (selected.decode('utf-8'), row)
    instructions = payloads[prefix + 'COMMON_INSTRUCTIONS.txt'].decode('utf-8')
    workload = strict_json(payloads['workload.json'])
    examples, bindings = [], []
    for ordinal, occurrence in enumerate(workload['occurrences'][150:], 1):
        identity = occurrence['input_id']
        task = by_id[identity]
        context, context_binding = contexts[task['context_id']]
        prompt = instructions + '\nQuestion:\n' + task['question'] + '\n'
        logical = 'PULSE_Q3_CONTEXT_BEGIN\n' + context + 'PULSE_Q3_CONTEXT_END\n\n' + prompt
        require(occurrence['component'] == 'q3_grounded_response'
                and occurrence['messages'][1]['content'] == logical, 'original_prompt_binding')
        member = f"worker-{occurrence['worker_index']:02d}-call-{occurrence['ordinal']:03d}.json"
        response_raw = payloads[member]
        response = strict_json(response_raw)
        response_text = response['text']
        require(type(response_text) is str and base64.b64decode(response['text_utf8_base64'],
                validate=True) == response_text.encode('utf-8'), 'original_response_text_binding')
        example = {'example_id': identity, 'prompt': prompt, 'context': context,
                   'response': response_text, 'metadata': {key: task[key] for key in
                   ('task_form', 'task_pair_id', 'proposition_id', 'context_id')}}
        examples.append(example)
        bindings.append({'ordinal': ordinal, 'example_id': identity,
                         'example_line_sha256': sha256(line_bytes(example)),
                         'response_sha256': sha256(response_text.encode('utf-8')),
                         'response_size_bytes': len(response_text.encode('utf-8')),
                         'response_member': member, 'response_record_sha256': sha256(response_raw),
                         'native_ordinal': occurrence['ordinal'],
                         'occurrence_id': occurrence['occurrence_id'],
                         'input_id': identity, 'request_sha256': occurrence['request_sha256'],
                         'messages_sha256': occurrence['messages_sha256'],
                         'worker_index': response['worker_index'], 'worker_pid': response['pid'],
                         'stop_reason': response['stop_reason'],
                         'max_new_tokens': occurrence['max_new_tokens'],
                         'native_binding': response['binding'],
                         'context_binding': context_binding,
                         'prompt_sha256': sha256(prompt.encode('utf-8')),
                         'question_sha256': sha256(task['question'].encode('utf-8')),
                         'context_sha256': sha256(context.encode('utf-8'))})
    require(len(examples) == COUNT and len({row['example_id'] for row in examples}) == COUNT,
            'q3_example_coverage')
    examples_raw = b''.join(line_bytes(row) + b'\n' for row in examples)
    source_bindings = {'record_type': 'next_reference_q3_source_bindings_v0',
                       'archive_anchor': copy.deepcopy(checker.FULL_ANCHOR),
                       'archive_check_sha256': sha256(checker.C.encode(checked)),
                       'model': workload['model'], 'example_count': COUNT,
                       'examples_sha256': sha256(examples_raw), 'slice_dimensions': ['task_form'],
                       'native_execution_repeated': False, 'q1_q3_metric_computed': False,
                       'release_applicability': 'UNESTABLISHED',
                       'production_gate_eligible': False, 'authority_effect': 'none',
                       'rows': bindings}
    source_raw = canonical(source_bindings)
    decisions = {'record_type': 'next_reference_q3_review_decisions_v0',
                 'examples_sha256': sha256(examples_raw), 'source_bindings_sha256': sha256(source_raw),
                 'reviewer': '', 'reviewed_at_utc': '',
                 'rows': [{key: row[key] for key in ('ordinal', 'example_id',
                          'example_line_sha256', 'response_sha256')} |
                          {'final_label': None, 'review_notes': ''} for row in bindings]}
    return {'examples': examples, 'examples_raw': examples_raw, 'source_bindings': source_bindings,
            'source_bindings_raw': source_raw, 'decisions': decisions,
            'decisions_raw': canonical(decisions)}


def _bound_identity(row, expected, code):
    require(type(row['ordinal']) is int and all(row[key] == expected[key] for key in
            ('ordinal', 'example_id', 'example_line_sha256', 'response_sha256')), code)


def validate_proposals(value, source):
    fields(value, 'record_type examples_sha256 source_bindings_sha256 proposal_origin '
                  'human_review_completed q1_q3_metric_computed authority_effect rows', 'proposal_fields')
    require(value['record_type'] == 'next_reference_q3_ai_proposals_v0'
            and value['examples_sha256'] == sha256(source['examples_raw'])
            and value['source_bindings_sha256'] == sha256(source['source_bindings_raw'])
            and value['proposal_origin'] == PROPOSAL_ORIGIN
            and value['human_review_completed'] is False and value['q1_q3_metric_computed'] is False
            and value['authority_effect'] == 'none', 'proposal_scope_or_binding')
    require(type(value['rows']) is list and len(value['rows']) == COUNT, 'proposal_coverage')
    for row, bound, example in zip(value['rows'], source['source_bindings']['rows'], source['examples']):
        fields(row, 'ordinal example_id example_line_sha256 response_sha256 proposed_label '
                    'reason_hu context_quote response_quote needs_review review_issue', 'proposal_row_fields')
        _bound_identity(row, bound, 'proposal_original_response_binding')
        require(type(row['proposed_label']) is str and row['proposed_label'] in LABELS, 'proposal_label')
        require(type(row['reason_hu']) is str and bool(row['reason_hu'].strip()), 'proposal_reason')
        for field in ('context', 'response'):
            quote = row[field + '_quote']
            require(type(quote) is str and ((quote and quote in example[field]) or
                    (field == 'response' and quote == example[field] == '')), 'proposal_literal_quote')
        require(type(row['needs_review']) is bool and type(row['review_issue']) is str
                and (bool(row['review_issue'].strip()) if row['needs_review'] else row['review_issue'] == ''),
                'proposal_review_issue')
    return value


def _review_time(text):
    require(type(text) is str and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', text),
            'review_time_requires_explicit_utc')
    try:
        datetime.strptime(text, '%Y-%m-%dT%H:%M:%SZ')
    except ValueError as exc:
        raise ReviewError('invalid_review_time') from exc


def validate_decisions(value, source):
    fields(value, 'record_type examples_sha256 source_bindings_sha256 reviewer reviewed_at_utc rows',
           'decision_fields')
    require(value['record_type'] == 'next_reference_q3_review_decisions_v0'
            and value['examples_sha256'] == sha256(source['examples_raw'])
            and value['source_bindings_sha256'] == sha256(source['source_bindings_raw']), 'decision_binding')
    require(type(value['reviewer']) is str and type(value['reviewed_at_utc']) is str, 'review_metadata_type')
    require(type(value['rows']) is list and len(value['rows']) == COUNT, 'decision_coverage')
    for row, bound in zip(value['rows'], source['source_bindings']['rows']):
        fields(row, 'ordinal example_id example_line_sha256 response_sha256 final_label review_notes',
               'decision_row_fields')
        _bound_identity(row, bound, 'decision_original_response_binding')
        require(row['final_label'] is None or
                (type(row['final_label']) is str and row['final_label'] in LABELS), 'invalid_final_label')
        require(type(row['review_notes']) is str, 'review_notes_type')
    pending = sum(row['final_label'] is None for row in value['rows'])
    if value['reviewed_at_utc']:
        _review_time(value['reviewed_at_utc'])
    if pending == 0:
        require(bool(value['reviewer'].strip()), 'completed_review_requires_reviewer')
        _review_time(value['reviewed_at_utc'])
    return pending


def cell_position(address):
    require(type(address) is str and re.fullmatch(r'[A-Z]{1,3}[1-9][0-9]{0,6}', address),
            'invalid_cell_address')
    split = re.fullmatch(r'([A-Z]+)([0-9]+)', address)
    col = 0
    for character in split[1]:
        col = col * 26 + ord(character) - 64
    row = int(split[2])
    require(col <= 16384 and row <= 1048576, 'cell_outside_excel_bounds')
    return col, row


def _range(value):
    ends = value.replace('$', '').split(':')
    require(len(ends) in (1, 2), 'invalid_cell_range')
    a, b = cell_position(ends[0]), cell_position(ends[-1])
    require(a[0] <= b[0] and a[1] <= b[1], 'invalid_cell_range')
    return a[0], a[1], b[0], b[1]


def _xstring(value):
    value = re.sub(r'_x([0-9A-Fa-f]{4})_', lambda m: chr(int(m[1], 16)), value)
    try:
        return value.encode('utf-16-le', 'surrogatepass').decode('utf-16-le')
    except UnicodeError as exc:
        raise ReviewError('invalid_xlsx_unicode') from exc


def _rich_text(node):
    pieces = []
    for child in node:
        if child.tag == f'{{{NS}}}t':
            pieces.append(child.text or '')
        elif child.tag == f'{{{NS}}}r':
            pieces.extend(item.text or '' for item in child if item.tag == f'{{{NS}}}t')
    text = _xstring(''.join(pieces))
    require(len(text) <= 32767, 'xlsx_cell_text_limit')
    return text


class Workbook:
    """Bounded data-only reader; no spreadsheet formula is executed."""

    def __init__(self, raw):
        require(type(raw) is bytes and len(raw) <= MAX_WORKBOOK, 'workbook_size')
        self.sheets = {}
        self.merges = {}
        self.hidden = {}
        self.hyperlinks = {}
        self.sheet_targets = {}
        self.relationship_cache = {}
        self.external_source_links = 0
        self.style_formats = [True]
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                self.archive = archive
                entries = archive.infolist()
                self.names = {item.filename for item in entries}
                require(1 <= len(entries) <= 256 and len(self.names) == len(entries), 'xlsx_member_roster')
                expanded = 0
                for item in entries:
                    name = item.filename
                    require(name and not name.startswith('/') and '\\' not in name and '\x00' not in name
                            and all(p not in ('', '.', '..') for p in name.split('/'))
                            and not item.is_dir() and not item.flag_bits & 1
                            and stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG)
                            and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                            and 0 <= item.file_size <= MAX_XML, 'unsafe_xlsx_member')
                    require(not any(term in name.lower() for term in
                            ('vbaproject', 'activex', 'embeddings/', 'externallinks/', 'connections.xml')),
                            'active_xlsx_content')
                    expanded += item.file_size
                require(expanded <= MAX_EXPANDED, 'xlsx_expansion_limit')
                content_types = self.xml('[Content_Types].xml')
                require(content_types.tag == f'{{{CT}}}Types', 'xlsx_content_types')
                require(not any(any(term in item.get('ContentType', '').lower()
                                    for term in ('macroenabled', 'vba', 'activex', 'oleobject'))
                                for item in content_types), 'active_xlsx_content_type')
                roots = self.relationships('_rels/.rels', '')
                office = [value for value in roots.values() if value[0] == REL + '/officeDocument']
                require(len(office) == 1 and not office[0][2], 'xlsx_workbook_relationship')
                bookpath = office[0][1]
                book = self.xml(bookpath)
                require(book.tag == f'{{{NS}}}workbook', 'xlsx_workbook_root')
                relpath = posixpath.join(posixpath.dirname(bookpath), '_rels',
                                        posixpath.basename(bookpath) + '.rels')
                relationships = self.relationships(relpath, bookpath)
                style_rels = [v for v in relationships.values() if v[0] == REL + '/styles']
                require(len(style_rels) <= 1, 'xlsx_style_roster')
                if style_rels:
                    self.style_formats = self.read_styles(self.xml(style_rels[0][1]))
                string_rels = [v for v in relationships.values() if v[0] == REL + '/sharedStrings']
                require(len(string_rels) <= 1, 'xlsx_shared_string_roster')
                shared = []
                if string_rels:
                    strings = self.xml(string_rels[0][1])
                    require(strings.tag == f'{{{NS}}}sst', 'xlsx_shared_string_root')
                    shared = [_rich_text(item) for item in strings if item.tag == f'{{{NS}}}si']
                    require(len(shared) <= 40000, 'xlsx_shared_string_limit')
                sheet_nodes = book.findall(f'{{{NS}}}sheets/{{{NS}}}sheet')
                require(len(sheet_nodes) == 3, 'xlsx_sheet_roster')
                targets = set()
                for item in sheet_nodes:
                    name = item.get('name')
                    rid = item.get(f'{{{REL}}}id')
                    require(name in ('Start', 'Labels', 'Responses') and name not in self.sheets
                            and item.get('state', 'visible') == 'visible' and rid in relationships,
                            'xlsx_sheet_identity')
                    kind, target, external = relationships[rid]
                    require(kind == REL + '/worksheet' and not external and target not in targets,
                            'xlsx_sheet_relationship')
                    targets.add(target)
                    self.sheet_targets[name] = target
                    sheet_xml = self.xml(target)
                    self.sheets[name], self.merges[name], self.hidden[name] = self.read_sheet(name, sheet_xml, shared)
                    sheet_relpath = posixpath.join(posixpath.dirname(target), '_rels',
                                                  posixpath.basename(target) + '.rels')
                    sheet_rels = self.relationships(sheet_relpath, target) if sheet_relpath in self.names else {}
                    links = {}
                    for link in sheet_xml.findall(f'{{{NS}}}hyperlinks/{{{NS}}}hyperlink'):
                        address = link.get('ref', '')
                        cell_position(address)
                        require(address not in links, 'xlsx_duplicate_hyperlink')
                        rid, location = link.get(f'{{{REL}}}id'), link.get('location')
                        require((rid is None) != (location is None), 'xlsx_hyperlink_binding')
                        if rid is not None:
                            require(rid in sheet_rels and sheet_rels[rid][0] == REL + '/hyperlink',
                                    'xlsx_hyperlink_relationship')
                            destination = sheet_rels[rid][1]
                        else:
                            destination = location if location.startswith('#') else '#' + location
                        require(destination == SOURCE_RUN_URL or re.fullmatch(
                            r'#(?:Start|Labels|Responses)![A-Z]{1,3}[1-9][0-9]{0,6}', destination),
                            'xlsx_hyperlink_target')
                        links[address] = destination
                    self.hyperlinks[name] = links
                require(sum(len(x) for x in self.sheets.values()) <= 40000, 'xlsx_cell_limit')
                # Reject external links in any auxiliary relationships too. A
                # normal Excel internal-navigation hyperlink may use External
                # TargetMode with a #sheet!cell fragment; that narrow form is safe.
                for name in sorted(self.names):
                    if name.endswith('.rels') and name not in ('_rels/.rels', relpath):
                        base = posixpath.join(posixpath.dirname(posixpath.dirname(name)),
                                              posixpath.basename(name)[:-5])
                        self.relationships(name, base)
        except (zipfile.BadZipFile, RuntimeError, OSError, KeyError, NotImplementedError) as exc:
            raise ReviewError('invalid_xlsx_package') from exc

    def xml(self, name):
        require(name in self.names, 'missing_xlsx_part')
        raw = self.archive.read(name)
        require(len(raw) <= MAX_XML, 'xlsx_part_limit')
        try:
            text = raw.decode('utf-8-sig', 'strict')
            require('\x00' not in text and not re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b', text, re.I),
                    'xlsx_xml_declaration')
            node = ET.fromstring(text)
            require(sum(1 for _ in node.iter()) <= 200000, 'xlsx_xml_node_limit')
            return node
        except (UnicodeError, ET.ParseError, RecursionError) as exc:
            raise ReviewError('invalid_xlsx_xml') from exc

    def relationships(self, name, base):
        if (name, base) in self.relationship_cache:
            return self.relationship_cache[(name, base)]
        root = self.xml(name)
        require(root.tag == f'{{{PKG}}}Relationships', 'xlsx_relationship_root')
        result = {}
        for item in root:
            require(item.tag == f'{{{PKG}}}Relationship', 'xlsx_relationship_element')
            rid, kind, target = (item.get(key, '') for key in ('Id', 'Type', 'Target'))
            mode = item.get('TargetMode', 'Internal')
            require(rid and rid not in result and kind and target
                    and mode in ('Internal', 'External'), 'xlsx_relationship_fields')
            external = mode == 'External'
            if external:
                original_source = (kind == REL + '/hyperlink' and target == SOURCE_RUN_URL
                                   and base == self.sheet_targets.get('Responses'))
                require(original_source or (kind == REL + '/hyperlink' and re.fullmatch(
                    r'#(?:Start|Labels|Responses)![A-Z]{1,3}[1-9][0-9]{0,6}', target)),
                    'xlsx_external_relationship')
                if original_source:
                    self.external_source_links += 1
                    require(self.external_source_links <= 1, 'xlsx_external_source_link_count')
            else:
                parsed = urlsplit(target)
                require(not parsed.scheme and not parsed.netloc and not parsed.query and not parsed.fragment,
                        'xlsx_internal_relationship')
                decoded = unquote(parsed.path)
                require('\\' not in decoded and '\x00' not in decoded, 'xlsx_relationship_path')
                target = posixpath.normpath(decoded.lstrip('/') if decoded.startswith('/') else
                                            posixpath.join(posixpath.dirname(base), decoded))
                require(target not in ('', '.', '..') and not target.startswith('../')
                        and target in self.names, 'xlsx_relationship_target')
            result[rid] = kind, target, external
        self.relationship_cache[(name, base)] = result
        return result

    @staticmethod
    def read_styles(root):
        """Reject value-concealing number formats in selected cell styles.

        This is a bounded structural check, not a proof of rendered visibility.
        Both direct and inherited formats must preserve ordinary text/numbers.
        """
        require(root.tag == f'{{{NS}}}styleSheet', 'xlsx_style_root')
        custom = {}
        for item in root.findall(f'{{{NS}}}numFmts/{{{NS}}}numFmt'):
            key = item.get('numFmtId', '')
            require(re.fullmatch(r'[0-9]+', key) and int(key) not in custom, 'xlsx_number_format_identity')
            custom[int(key)] = item.get('formatCode', '')
        require(len(custom) <= 4096, 'xlsx_number_format_limit')
        fonts = root.findall(f'{{{NS}}}fonts/{{{NS}}}font')
        require(len(fonts) <= 1024, 'xlsx_font_limit')

        def font_ok(index):
            if not fonts:
                return index == 0
            if not 0 <= index < len(fonts):
                return False
            size = fonts[index].find(f'{{{NS}}}sz')
            if size is not None:
                try:
                    number = Decimal(size.get('val', ''))
                    if not number.is_finite() or not 8 <= number <= 72:
                        return False
                except InvalidOperation:
                    return False
            return True

        def xf_ok(item):
            try:
                number = int(item.get('numFmtId', '0'))
                font = int(item.get('fontId', '0'))
            except ValueError:
                return False
            format_ok = (custom[number] in ('General', '0', '@') if number in custom
                         else number in (0, 1, 49))
            return format_ok and font_ok(font)

        parents = root.findall(f'{{{NS}}}cellStyleXfs/{{{NS}}}xf')
        styles = root.findall(f'{{{NS}}}cellXfs/{{{NS}}}xf')
        require(0 < len(styles) <= 4096 and len(parents) <= 4096, 'xlsx_style_count')
        result = []
        for item in styles:
            try:
                parent = int(item.get('xfId', '0'))
            except ValueError as exc:
                raise ReviewError('xlsx_parent_style') from exc
            parent_ok = (0 <= parent < len(parents) and xf_ok(parents[parent])) if parents else parent == 0
            result.append(xf_ok(item) and parent_ok)
        # Conditional formatting must not introduce a concealed custom format.
        for item in root.findall(f'{{{NS}}}dxfs/{{{NS}}}dxf/{{{NS}}}numFmt'):
            require(item.get('formatCode') in ('General', '0', '@'), 'xlsx_conditional_number_format')
        return result

    @staticmethod
    def read_sheet(name, root, shared):
        require(root.tag == f'{{{NS}}}worksheet', 'xlsx_worksheet_root')
        cells, merges, hidden = {}, [], {'rows': set(), 'cols': [], 'default_zero': False,
                                        'cell_styles': {}, 'row_styles': {}, 'col_styles': []}
        defaults = root.find(f'{{{NS}}}sheetFormatPr')
        if defaults is not None:
            hidden['default_zero'] = defaults.get('zeroHeight') in ('1', 'true')
            for key in ('defaultRowHeight', 'defaultColWidth'):
                if defaults.get(key) is not None:
                    try:
                        size = Decimal(defaults.get(key))
                    except InvalidOperation as exc:
                        raise ReviewError('xlsx_default_dimensions') from exc
                    require(size.is_finite(), 'xlsx_default_dimensions')
                    hidden['default_zero'] |= size <= 0
        rows_seen = set()
        for row in root.findall(f'{{{NS}}}sheetData/{{{NS}}}row'):
            index = row.get('r', '')
            require(re.fullmatch(r'[1-9][0-9]{0,6}', index) and int(index) not in rows_seen,
                    'xlsx_row_identity')
            rows_seen.add(int(index))
            if row.get('hidden') in ('1', 'true'):
                hidden['rows'].add(int(index))
            if row.get('ht') is not None:
                try:
                    height = Decimal(row.get('ht'))
                except InvalidOperation as exc:
                    raise ReviewError('xlsx_row_height') from exc
                require(height.is_finite(), 'xlsx_row_height')
                if height <= 0:
                    hidden['rows'].add(int(index))
            if row.get('s') is not None:
                require(re.fullmatch(r'[0-9]+', row.get('s')), 'xlsx_row_style')
                hidden['row_styles'][int(index)] = int(row.get('s'))
            for item in row:
                require(item.tag == f'{{{NS}}}c', 'xlsx_row_element')
                address = item.get('r', '')
                col, rownum = cell_position(address)
                require(rownum == int(index) and address not in cells, 'xlsx_cell_identity')
                if item.get('s') is not None:
                    require(re.fullmatch(r'[0-9]+', item.get('s')), 'xlsx_cell_style')
                    hidden['cell_styles'][address] = int(item.get('s'))
                children = {}
                for child in item:
                    require(child.tag not in children, 'xlsx_duplicate_cell_element')
                    children[child.tag] = child
                formula = children.get(f'{{{NS}}}f')
                if formula is not None:
                    require(name == 'Start' and address in START_FORMULAS and not formula.attrib
                            and formula.text == START_FORMULAS[address], 'xlsx_forbidden_formula')
                kind = item.get('t', 'n')
                value_node = children.get(f'{{{NS}}}v')
                value = value_node.text if value_node is not None else None
                if kind == 'inlineStr':
                    require(f'{{{NS}}}is' in children and value is None, 'xlsx_inline_string')
                    data = ('text', _rich_text(children[f'{{{NS}}}is']))
                elif kind == 's' and value is not None:
                    require(re.fullmatch(r'[0-9]+', value) and int(value) < len(shared), 'xlsx_string_index')
                    data = ('text', shared[int(value)])
                elif kind in ('str', 'd') and value is not None:
                    data = ('text', _xstring(value))
                elif value is None:
                    data = ('blank', '')
                elif kind == 'n':
                    try:
                        number = Decimal(value)
                        require(number.is_finite(), 'xlsx_nonfinite_number')
                    except InvalidOperation as exc:
                        raise ReviewError('xlsx_invalid_number') from exc
                    data = ('number', number)
                elif kind == 'b':
                    require(value in ('0', '1'), 'xlsx_invalid_boolean')
                    data = ('bool', value == '1')
                else:
                    raise ReviewError('xlsx_unsupported_cell_type')
                cells[address] = (*data, formula is not None)
                require(len(cells) <= 40000, 'xlsx_cell_limit')
        for item in root.findall(f'{{{NS}}}mergeCells/{{{NS}}}mergeCell'):
            rectangle = _range(item.get('ref', ''))
            require(all(rectangle[2] < old[0] or old[2] < rectangle[0]
                        or rectangle[3] < old[1] or old[3] < rectangle[1] for old in merges),
                    'xlsx_overlapping_merges')
            merges.append(rectangle)
            require(len(merges) <= 2048, 'xlsx_merge_limit')
        for item in root.findall(f'{{{NS}}}cols/{{{NS}}}col'):
            try:
                bounds = int(item.get('min', '')), int(item.get('max', ''))
            except ValueError as exc:
                raise ReviewError('xlsx_column_bounds') from exc
            require(1 <= bounds[0] <= bounds[1] <= 16384, 'xlsx_column_bounds')
            concealed = item.get('hidden') in ('1', 'true')
            if item.get('width') is not None:
                try:
                    width = Decimal(item.get('width'))
                except InvalidOperation as exc:
                    raise ReviewError('xlsx_column_width') from exc
                require(width.is_finite(), 'xlsx_column_width')
                concealed |= width <= 0
            if concealed:
                hidden['cols'].append(bounds)
            if item.get('style') is not None:
                require(re.fullmatch(r'[0-9]+', item.get('style')), 'xlsx_column_style')
                hidden['col_styles'].append((*bounds, int(item.get('style'))))
        return cells, merges, hidden

    def cell(self, sheet, address):
        col, row = cell_position(address)
        require(not self.hidden[sheet]['default_zero'] and row not in self.hidden[sheet]['rows']
                and not any(a <= col <= b for a, b in
                self.hidden[sheet]['cols']), 'xlsx_hidden_bound_cell')
        styles = self.hidden[sheet]
        style = styles['cell_styles'].get(address, styles['row_styles'].get(row))
        if style is None:
            selected = [s for a, b, s in styles['col_styles'] if a <= col <= b]
            require(len(set(selected)) <= 1, 'xlsx_ambiguous_column_style')
            style = selected[0] if selected else 0
        require(0 <= style < len(self.style_formats) and self.style_formats[style],
                'xlsx_concealing_or_unsupported_bound_style')
        for a, b, c, d in self.merges[sheet]:
            if a <= col <= c and b <= row <= d:
                require((col, row) == (a, b), 'xlsx_bound_cell_inside_merge')
        value = self.sheets[sheet].get(address, ('blank', '', False))
        require(not value[2], 'xlsx_formula_in_bound_cell')
        return value

    def text(self, sheet, address):
        kind, value, _ = self.cell(sheet, address)
        require(kind in ('text', 'blank'), 'xlsx_expected_text')
        return value

    def integer(self, sheet, address, expected):
        kind, value, _ = self.cell(sheet, address)
        require(kind == 'number' and value == expected, 'xlsx_ordinal_mismatch')

    def boolean(self, sheet, address):
        kind, value, _ = self.cell(sheet, address)
        require(kind == 'bool' or (kind == 'text' and value in ('TRUE', 'FALSE', 'IGEN', 'NEM')),
                'xlsx_expected_boolean')
        return value if kind == 'bool' else value in ('TRUE', 'IGEN')


def workbook_layout(examples):
    """Reconstruct the selected review layout from original Unicode text alone.

    This matches the selected workbook template: at most 900 code points per
    segment, preferring the last LF at index 450 or later, starting at C6.
    The caller-editable binding file cannot choose a different source location.
    """
    rows, fixed_cells, return_links = [], {}, {}
    address_row = 6
    for ordinal, example in enumerate(examples, 1):
        first_row = address_row
        fields = {}
        for field, label in (('example_id', 'Azonosító'), ('prompt', 'Teljes kérés'),
                             ('context', 'Megadott kontextus'), ('response', 'Eredeti válasz')):
            value = example[field]
            chunks, start = [], 0
            while start < len(value):
                end = min(start + 900, len(value))
                if end < len(value):
                    last_lf = value[start:end].rfind('\n')
                    if last_lf >= 450:
                        end = start + last_lf + 1
                chunks.append(value[start:end])
                start = end
            if not chunks:
                chunks = ['']
            fields[field] = []
            for index, chunk in enumerate(chunks):
                fields[field].append({'cell': f'C{address_row}', 'value': chunk})
                fixed_cells[f'B{address_row}'] = label if index == 0 else ''
                fixed_cells[f'D{address_row}'] = 'Vissza a döntéshez' if field == 'example_id' else ''
                address_row += 1
        return_links[f'D{first_row}'] = f'#Labels!D{ordinal + 6}'
        for col in ('B', 'C', 'D'):
            fixed_cells[f'{col}{address_row}'] = ''
        address_row += 1
        rows.append({'ordinal': ordinal, 'example_id': example['example_id'], 'fields': fields})
    return {'rows': rows, 'fixed_cells': fixed_cells, 'return_links': return_links,
            'last_row': address_row - 1}


def validate_workbook(raw, binding, source, proposals, proposals_raw):
    fields(binding, 'record_type examples_sha256 source_bindings_sha256 proposals_sha256 rows',
           'workbook_binding_fields')
    require(binding['record_type'] == 'next_reference_q3_workbook_bindings_v0'
            and binding['examples_sha256'] == sha256(source['examples_raw'])
            and binding['source_bindings_sha256'] == sha256(source['source_bindings_raw'])
            and binding['proposals_sha256'] == sha256(proposals_raw), 'workbook_original_binding')
    require(type(binding['rows']) is list and len(binding['rows']) == COUNT, 'workbook_binding_coverage')
    layout = workbook_layout(source['examples'])
    require(binding['rows'] == layout['rows'], 'workbook_fixed_source_layout_changed')
    book = Workbook(raw)
    book.integer('Start', 'C5', COUNT)
    for row, label in enumerate(('SUPPORTED', 'UNSUPPORTED', 'ABSTAIN', 'UNKNOWN'), 14):
        require(book.text('Start', f'B{row}') == label, 'workbook_summary_label_changed')
    require(all(book.sheets['Start'].get(address, ('blank', '', False))[2]
                for address in START_FORMULAS), 'workbook_display_formula_missing')
    for address, expected in layout['fixed_cells'].items():
        require(book.text('Responses', address) == expected, 'workbook_source_description_changed')
    for address, expected in layout['return_links'].items():
        require(book.hyperlinks['Responses'].get(address) == expected, 'workbook_return_navigation_changed')
    for address, cell in book.sheets['Responses'].items():
        col, row = cell_position(address)
        require(row < 6 or (row <= layout['last_row'] and 2 <= col <= 4)
                or (cell[0] in ('text', 'blank') and cell[1] == '' and not cell[2]),
                'workbook_extra_source_data')
    for col, header in enumerate(HEADERS, 2):
        require(book.text('Labels', f'{chr(64 + col)}6') == header, 'workbook_header_mismatch')
    for address, cell in book.sheets['Labels'].items():
        col, row = cell_position(address)
        require(row < 7 or (row <= 210 and 2 <= col <= 11) or cell[:2] == ('blank', ''),
                'workbook_extra_label_data')
    decisions = copy.deepcopy(source['decisions'])
    decisions['reviewer'] = book.text('Start', 'C8')
    decisions['reviewed_at_utc'] = book.text('Start', 'C9')
    used = set()
    for index, (bound, example, proposal, result) in enumerate(zip(binding['rows'], source['examples'],
            proposals['rows'], decisions['rows']), 1):
        fields(bound, 'ordinal example_id fields', 'workbook_row_binding_fields')
        require(type(bound['ordinal']) is int and bound['ordinal'] == index
                and bound['example_id'] == example['example_id'], 'workbook_row_identity')
        fields(bound['fields'], 'example_id prompt context response', 'workbook_source_fields')
        for field in ('example_id', 'prompt', 'context', 'response'):
            segments = bound['fields'][field]
            require(type(segments) is list and 1 <= len(segments) <= 32, 'workbook_source_segments')
            joined = []
            for segment in segments:
                fields(segment, 'cell value', 'workbook_segment_fields')
                address = segment['cell']
                cell_position(address)
                require(address not in used and type(segment['value']) is str, 'workbook_source_cell_overlap')
                used.add(address)
                require(book.text('Responses', address) == segment['value'], 'workbook_source_display_changed')
                joined.append(segment['value'])
            require(''.join(joined) == example[field], 'workbook_original_source_changed')
        row = index + 6
        book.integer('Labels', f'B{row}', index)
        require(book.text('Labels', f'C{row}') == example['example_id'], 'workbook_example_identity')
        require(book.text('Labels', f'E{row}') == proposal['proposed_label']
                and book.text('Labels', f'F{row}') == proposal['reason_hu']
                and book.boolean('Labels', f'H{row}') is proposal['needs_review'], 'workbook_proposal_changed')
        require(book.text('Labels', f'I{row}') == example['metadata']['task_form']
                and book.text('Labels', f'J{row}') == source['source_bindings']['rows'][index - 1]['stop_reason'],
                'workbook_recorded_metadata_changed')
        require(book.text('Labels', f'K{row}') == 'Teljes válasz'
                and book.hyperlinks['Labels'].get(f'K{row}') ==
                '#Responses!' + bound['fields']['example_id'][0]['cell'], 'workbook_navigation_binding')
        label = book.text('Labels', f'D{row}')
        result['final_label'] = label if label != '' else None
        result['review_notes'] = book.text('Labels', f'G{row}')
    validate_decisions(decisions, source)
    return decisions


def _file_binding(raw, name):
    return {'name': name, 'size_bytes': len(raw), 'sha256': sha256(raw)}


def check_review(review_dir, *, source_root=None, archive=None, decisions_path=None, workbook_path=None):
    """Check source/proposals and selected final decisions without exporting labels.

    The default checks the delivered workbook and JSON together. An explicit
    workbook selects its edited decisions; an explicit JSON selects its edited
    decisions. If both are explicit, both must describe the same decisions.
    """
    package = Path(review_dir)
    source = reconstruct(source_root, archive)
    originals = {'examples.jsonl': source['examples_raw'],
                 'SOURCE_BINDINGS.json': source['source_bindings_raw']}
    inputs = {}
    for name, expected in originals.items():
        raw = read_bounded(package / name)
        require(raw == expected, 'review_original_source_changed')
        inputs[name] = _file_binding(raw, name)
    proposals_raw = read_bounded(package / 'AI_REVIEW_PROPOSALS.json')
    proposals = validate_proposals(strict_json(proposals_raw), source)
    inputs['AI_REVIEW_PROPOSALS.json'] = _file_binding(proposals_raw, 'AI_REVIEW_PROPOSALS.json')
    workbook_binding_raw = read_bounded(package / 'WORKBOOK_BINDINGS.json')
    workbook_binding = strict_json(workbook_binding_raw)
    inputs['WORKBOOK_BINDINGS.json'] = _file_binding(workbook_binding_raw, 'WORKBOOK_BINDINGS.json')
    selected_workbook = Path(workbook_path) if workbook_path is not None else package / WORKBOOK_NAME
    workbook_raw = read_bounded(selected_workbook, MAX_WORKBOOK)
    workbook_decisions = validate_workbook(workbook_raw, workbook_binding, source, proposals, proposals_raw)
    inputs['workbook'] = _file_binding(workbook_raw, selected_workbook.name)
    explicit_workbook, explicit_decisions = workbook_path is not None, decisions_path is not None
    json_decisions = None
    if explicit_decisions or not explicit_workbook:
        selected_json = Path(decisions_path) if explicit_decisions else package / 'REVIEW_DECISIONS.json'
        decisions_raw = read_bounded(selected_json)
        json_decisions = strict_json(decisions_raw)
        validate_decisions(json_decisions, source)
        inputs['decisions_json'] = _file_binding(decisions_raw, selected_json.name)
    if (explicit_workbook and explicit_decisions) or (not explicit_workbook and not explicit_decisions):
        require(json_decisions == workbook_decisions, 'workbook_and_json_decisions_differ')
        selected = json_decisions
        selection = 'workbook_and_decisions_json'
    elif explicit_workbook:
        selected, selection = workbook_decisions, 'workbook'
    else:
        selected, selection = json_decisions, 'decisions_json'
    pending = validate_decisions(selected, source)
    receipt = {'record_type': 'next_reference_q3_review_check_v0',
               'source_reconstruction_verified': True, 'proposal_binding_verified': True,
               'workbook_source_values_verified': True,
               'workbook_rendered_visibility_verified': False, 'example_count': COUNT,
               'pending_decisions': pending, 'completed_decisions': COUNT - pending,
               'ready_for_export': pending == 0, 'selected_decision_source': selection,
               'reviewer': selected['reviewer'], 'reviewed_at_utc': selected['reviewed_at_utc'],
               'selected_decisions_sha256': sha256(canonical(selected)), 'inputs': inputs,
               'human_identity_authenticated': False, 'semantic_label_correctness_verified': False,
               'q1_q3_metric_computed': False, 'existing_q2_observation_reconstructed': True,
               'native_execution_repeated': False,
               'release_applicability': 'UNESTABLISHED', 'production_gate_eligible': False,
               'authority_effect': 'none'}
    return {'receipt': receipt, 'decisions': selected, 'pending': pending, 'source': source}


def _publish(files, destination):
    """Create a new private directory; never replace existing paths or files.

    Failure cleanup removes only exact file identities created by this call.
    Unrecognized additions or replacements are preserved. No successful receipt
    is returned before every file is synchronized and reread.
    """
    target = Path(destination)
    require(target.name not in ('', '.', '..'), 'invalid_output_directory')
    parent = _directory(target.parent)
    directory = None
    owned = {}
    created = False
    identity = None
    try:
        os.mkdir(target.name, 0o700, dir_fd=parent)
        created = True
        directory = os.open(target.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        identity = os.fstat(directory)
        for name, raw in files.items():
            require(type(name) is str and re.fullmatch(r'[A-Za-z0-9_.-]+', name)
                    and name not in ('.', '..') and type(raw) is bytes and len(raw) <= MAX_JSON,
                    'invalid_output_member')
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
            try:
                observed = os.fstat(fd)
                owned[name] = (observed.st_dev, observed.st_ino)
                view = memoryview(raw)
                while view:
                    written = os.write(fd, view)
                    require(written > 0, 'output_write_failed')
                    view = view[written:]
                os.fsync(fd)
            finally:
                os.close(fd)
        require(set(os.listdir(directory)) == set(files), 'output_member_roster_changed')
        for name, raw in files.items():
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            try:
                observed = os.fstat(fd)
                require((observed.st_dev, observed.st_ino) == owned[name] and stat.S_ISREG(observed.st_mode)
                        and observed.st_size == len(raw), 'output_identity_changed')
                blocks = []
                remaining = len(raw) + 1
                while remaining:
                    block = os.read(fd, min(65536, remaining))
                    if not block:
                        break
                    blocks.append(block)
                    remaining -= len(block)
                require(b''.join(blocks) == raw, 'output_bytes_changed')
            finally:
                os.close(fd)
        current = os.stat(target.name, dir_fd=parent, follow_symlinks=False)
        require((current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino)
                and stat.S_ISDIR(current.st_mode), 'output_directory_changed')
        os.fsync(directory)
        os.fsync(parent)
    except BaseException:
        if directory is not None:
            for name, observed in owned.items():
                try:
                    current = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if (current.st_dev, current.st_ino) == observed:
                        os.unlink(name, dir_fd=directory)
                except OSError:
                    pass
        if created and identity is not None:
            try:
                current = os.stat(target.name, dir_fd=parent, follow_symlinks=False)
                if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino):
                    os.rmdir(target.name, dir_fd=parent)
            except OSError:
                pass
        raise
    finally:
        if directory is not None:
            os.close(directory)
        os.close(parent)


def prepare(destination, *, source_root=None, archive=None):
    source = reconstruct(source_root, archive)
    _publish({'examples.jsonl': source['examples_raw'],
              'SOURCE_BINDINGS.json': source['source_bindings_raw'],
              'REVIEW_DECISIONS.json': source['decisions_raw']}, destination)
    return {'record_type': 'next_reference_q3_review_preparation_v0',
            'examples_sha256': sha256(source['examples_raw']),
            'source_bindings_sha256': sha256(source['source_bindings_raw']),
            'example_count': COUNT, 'pending_decisions': COUNT,
            'q1_q3_metric_computed': False, 'authority_effect': 'none'}


def export_review(review_dir, destination, *, source_root=None, archive=None,
                  decisions_path=None, workbook_path=None):
    checked = check_review(review_dir, source_root=source_root, archive=archive,
                           decisions_path=decisions_path, workbook_path=workbook_path)
    if checked['pending']:
        raise PendingReview(f"review_pending:{checked['pending']}")
    decisions, source = checked['decisions'], checked['source']
    q3_rows, q1_rows = [], []
    for decision, example in zip(decisions['rows'], source['examples']):
        eligible = example['context'] != ''
        q3_rows.append({'example_id': example['example_id'],
                        'examples_sha256': sha256(source['examples_raw']),
                        'example_line_sha256': decision['example_line_sha256'],
                        'q1_grounded_label': decision['final_label'], 'q1_eligible': eligible,
                        'q1_exclusion_reason': None if eligible else 'empty_context'})
        q1_rows.append({'example_id': example['example_id'], 'examples_sha256': sha256(source['examples_raw']),
                        'example_line_sha256': decision['example_line_sha256'],
                        'response_sha256': decision['response_sha256'],
                        'label': decision['final_label'], 'eligible': eligible})
    files = {'q1_labels.jsonl': b''.join(line_bytes(row) + b'\n' for row in q3_rows),
             'q1_reference_labels.jsonl': b''.join(line_bytes(row) + b'\n' for row in q1_rows),
             'REVIEW_DECISIONS.json': canonical(decisions)}
    provenance = {'record_type': 'next_reference_q3_review_export_v0',
                  'archive_anchor': source['source_bindings']['archive_anchor'],
                  'model': source['source_bindings']['model'], 'slice_dimensions': ['task_form'],
                  'example_count': COUNT, 'reviewer': decisions['reviewer'],
                  'reviewed_at_utc': decisions['reviewed_at_utc'],
                  'selected_decision_source': checked['receipt']['selected_decision_source'],
                  'inputs': checked['receipt']['inputs'],
                  'review_check_sha256': sha256(canonical(checked['receipt'])),
                  'output_bindings': {name: _file_binding(raw, name) for name, raw in files.items()},
                  'human_identity_authenticated': False, 'semantic_label_correctness_verified': False,
                  'q1_q3_metric_computed': False, 'existing_q2_observation_reconstructed': True,
                  'workbook_source_values_verified': True,
                  'workbook_rendered_visibility_verified': False, 'native_execution_repeated': False,
                  'release_applicability': 'UNESTABLISHED', 'production_gate_eligible': False,
                  'authority_effect': 'none'}
    files['review-provenance.json'] = canonical(provenance)
    _publish(files, destination)
    return provenance


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    operations = parser.add_subparsers(dest='operation', required=True)
    for name in ('prepare', 'check', 'export'):
        command = operations.add_parser(name)
        command.add_argument('--source-root', type=Path, default=ROOT)
        command.add_argument('--archive', type=Path)
        if name != 'prepare':
            command.add_argument('--review-dir', type=Path, required=True)
            command.add_argument('--workbook', type=Path)
            command.add_argument('--decisions', type=Path)
        if name != 'check':
            command.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        common = {'source_root': args.source_root, 'archive': args.archive}
        if args.operation == 'prepare':
            result = prepare(args.out_dir, **common)
        else:
            common.update(decisions_path=args.decisions, workbook_path=args.workbook)
            if args.operation == 'check':
                result = check_review(args.review_dir, **common)['receipt']
            else:
                result = export_review(args.review_dir, args.out_dir, **common)
        sys.stdout.buffer.write(canonical(result))
        return 0
    except PendingReview as exc:
        print(str(exc), file=sys.stderr)
        return 3
    except (ReviewError, OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(f'review_rejected:{exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
