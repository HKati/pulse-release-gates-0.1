"""Response-bound review regressions; test judgments are never semantic labels."""
from __future__ import annotations

import copy
import importlib.util
import io
import json
from pathlib import Path
import sys
import warnings
import xml.etree.ElementTree as ET
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('next_reference_q3_review_tested_v0',
                                            ROOT / 'tools/next_reference_q3_review_v0.py')
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)


@pytest.fixture(scope='module')
def source():
    return M.reconstruct(ROOT)


def proposals_for(source):
    """Obviously test-only proposals over actual source bytes, not annotation."""
    rows = []
    for bound, example in zip(source['source_bindings']['rows'], source['examples']):
        rows.append({key: bound[key] for key in ('ordinal', 'example_id',
                     'example_line_sha256', 'response_sha256')} |
                    {'proposed_label': 'UNKNOWN', 'reason_hu': 'SYNTHETIC TEST ONLY: no semantic judgment.',
                     'context_quote': example['context'][:40], 'response_quote': example['response'][:40],
                     'needs_review': True, 'review_issue': 'SYNTHETIC TEST ONLY'})
    return {'record_type': 'next_reference_q3_ai_proposals_v0',
            'examples_sha256': M.sha256(source['examples_raw']),
            'source_bindings_sha256': M.sha256(source['source_bindings_raw']),
            'proposal_origin': M.PROPOSAL_ORIGIN, 'human_review_completed': False,
            'q1_q3_metric_computed': False, 'authority_effect': 'none', 'rows': rows}


def completed_decisions(source):
    value = copy.deepcopy(source['decisions'])
    value['reviewer'] = 'SYNTHETIC TEST REVIEWER; NOT AN ACTUAL ANNOTATION'
    value['reviewed_at_utc'] = '2099-01-02T03:04:05Z'
    for row in value['rows']:
        row['final_label'] = 'UNKNOWN'
        row['review_notes'] = 'SYNTHETIC TEST ONLY'
    return value


def workbook_data(source, proposals, decisions=None):
    decisions = decisions or source['decisions']
    cells = {name: {} for name in ('Start', 'Labels', 'Responses')}
    cells['Start'].update({'C5': ('number', 204), 'C8': ('text', decisions['reviewer']),
                           'C9': ('text', decisions['reviewed_at_utc'])})
    cells['Start'].update({address: ('formula', formula, '999') for address, formula in M.START_FORMULAS.items()})
    cells['Start'].update({f'B{row}': ('text', label) for row, label in
                          enumerate(('SUPPORTED', 'UNSUPPORTED', 'ABSTAIN', 'UNKNOWN'), 14)})
    for col, header in enumerate(M.HEADERS, 2):
        cells['Labels'][f'{chr(64 + col)}6'] = ('text', header)
    layout = M.workbook_layout(source['examples'])
    bindings = layout['rows']
    cells['Responses'].update({address: ('text', value) for address, value in layout['fixed_cells'].items()})
    cells['Responses'].update({address: ('link', 'Vissza a döntéshez', target[1:])
                               for address, target in layout['return_links'].items()})
    for ordinal, (example, proposed, decision) in enumerate(zip(
            source['examples'], proposals['rows'], decisions['rows']), 1):
        row = ordinal + 6
        values = [ordinal, example['example_id'], decision['final_label'] or '',
                  proposed['proposed_label'], proposed['reason_hu'], decision['review_notes'],
                  'IGEN' if proposed['needs_review'] else 'NEM', example['metadata']['task_form'],
                  source['source_bindings']['rows'][ordinal - 1]['stop_reason'], 'Teljes válasz']
        for col, value in enumerate(values, 2):
            cells['Labels'][f'{chr(64 + col)}{row}'] = ('number' if col == 2 else 'text', value)
        bound = bindings[ordinal - 1]
        for field in ('example_id', 'prompt', 'context', 'response'):
            for segment in bound['fields'][field]:
                cells['Responses'][segment['cell']] = ('text', segment['value'])
        cells['Labels'][f'K{row}'] = ('link', 'Teljes válasz',
                                      'Responses!' + bound['fields']['example_id'][0]['cell'])
    binding = {'record_type': 'next_reference_q3_workbook_bindings_v0',
               'examples_sha256': M.sha256(source['examples_raw']),
               'source_bindings_sha256': M.sha256(source['source_bindings_raw']),
               'proposals_sha256': M.sha256(M.canonical(proposals)), 'rows': bindings}
    return cells, binding


def workbook_bytes(cells, *, shared=False):
    """Small OOXML writer for parser tests; it calculates no formulas."""
    parts = {}
    strings = []
    string_ids = {}
    for index, (name, sheet_cells) in enumerate(cells.items(), 1):
        root = ET.Element(f'{{{M.NS}}}worksheet')
        data = ET.SubElement(root, f'{{{M.NS}}}sheetData')
        rows = {}
        links = []
        for address, item in sorted(sheet_cells.items(), key=lambda p: M.cell_position(p[0])[::-1]):
            rownum = M.cell_position(address)[1]
            if rownum not in rows:
                rows[rownum] = ET.SubElement(data, f'{{{M.NS}}}row', {'r': str(rownum)})
            cell = ET.SubElement(rows[rownum], f'{{{M.NS}}}c', {'r': address})
            kind, value = item[:2]
            if kind in ('text', 'link'):
                if kind == 'link':
                    links.append((address, item[2]))
                if shared:
                    if value not in string_ids:
                        string_ids[value] = len(strings)
                        strings.append(value)
                    cell.set('t', 's')
                    ET.SubElement(cell, f'{{{M.NS}}}v').text = str(string_ids[value])
                else:
                    cell.set('t', 'inlineStr')
                    inline = ET.SubElement(cell, f'{{{M.NS}}}is')
                    ET.SubElement(inline, f'{{{M.NS}}}t',
                                  {'{http://www.w3.org/XML/1998/namespace}space': 'preserve'}).text = value
            elif kind == 'number':
                ET.SubElement(cell, f'{{{M.NS}}}v').text = str(value)
            elif kind == 'bool':
                cell.set('t', 'b')
                ET.SubElement(cell, f'{{{M.NS}}}v').text = '1' if value else '0'
            elif kind == 'formula':
                ET.SubElement(cell, f'{{{M.NS}}}f', item[3] if len(item) > 3 else {}).text = value
                ET.SubElement(cell, f'{{{M.NS}}}v').text = item[2] if len(item) > 2 else '0'
        if links:
            hyperlink_nodes = ET.SubElement(root, f'{{{M.NS}}}hyperlinks')
            for address, location in links:
                ET.SubElement(hyperlink_nodes, f'{{{M.NS}}}hyperlink', {'ref': address, 'location': location})
        parts[f'xl/worksheets/sheet{index}.xml'] = ET.tostring(root, encoding='utf-8')
    types = ET.Element(f'{{{M.CT}}}Types')
    ET.SubElement(types, f'{{{M.CT}}}Override', {'PartName': '/xl/workbook.xml',
                  'ContentType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'})
    parts['[Content_Types].xml'] = ET.tostring(types, encoding='utf-8')
    root_rels = ET.Element(f'{{{M.PKG}}}Relationships')
    ET.SubElement(root_rels, f'{{{M.PKG}}}Relationship',
                  {'Id': 'book', 'Type': M.REL + '/officeDocument', 'Target': 'xl/workbook.xml'})
    parts['_rels/.rels'] = ET.tostring(root_rels, encoding='utf-8')
    book = ET.Element(f'{{{M.NS}}}workbook')
    sheets = ET.SubElement(book, f'{{{M.NS}}}sheets')
    rels = ET.Element(f'{{{M.PKG}}}Relationships')
    for index, name in enumerate(cells, 1):
        ET.SubElement(sheets, f'{{{M.NS}}}sheet', {'name': name, 'sheetId': str(index),
                      f'{{{M.REL}}}id': f'sheet{index}'})
        ET.SubElement(rels, f'{{{M.PKG}}}Relationship', {'Id': f'sheet{index}',
                      'Type': M.REL + '/worksheet', 'Target': f'worksheets/sheet{index}.xml'})
    if shared:
        string_root = ET.Element(f'{{{M.NS}}}sst')
        for value in strings:
            node = ET.SubElement(string_root, f'{{{M.NS}}}si')
            split = len(value) // 2
            for piece in (value[:split], value[split:]):
                run = ET.SubElement(node, f'{{{M.NS}}}r')
                ET.SubElement(run, f'{{{M.NS}}}t').text = piece
        parts['xl/sharedStrings.xml'] = ET.tostring(string_root, encoding='utf-8')
        ET.SubElement(rels, f'{{{M.PKG}}}Relationship', {'Id': 'strings',
                      'Type': M.REL + '/sharedStrings', 'Target': 'sharedStrings.xml'})
    parts['xl/workbook.xml'] = ET.tostring(book, encoding='utf-8')
    parts['xl/_rels/workbook.xml.rels'] = ET.tostring(rels, encoding='utf-8')
    result = io.BytesIO()
    with zipfile.ZipFile(result, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, raw in parts.items():
            archive.writestr(name, raw)
    return result.getvalue()


@pytest.fixture
def packet(tmp_path, source):
    proposals = proposals_for(source)
    cells, binding = workbook_data(source, proposals)
    for name, raw in {'examples.jsonl': source['examples_raw'],
                      'SOURCE_BINDINGS.json': source['source_bindings_raw'],
                      'REVIEW_DECISIONS.json': source['decisions_raw'],
                      'AI_REVIEW_PROPOSALS.json': M.canonical(proposals),
                      'WORKBOOK_BINDINGS.json': M.canonical(binding),
                      M.WORKBOOK_NAME: workbook_bytes(cells)}.items():
        (tmp_path / name).write_bytes(raw)
    return tmp_path, proposals, cells, binding


def test_original_archive_reconstruction_matches_independent_exact_examples(source):
    assert len(source['examples_raw']) == 692057
    assert M.sha256(source['examples_raw']) == '346c3d5c90c33d3fadf6aa18a619fcd3491f955328f2fb6f27dbee7c65dfc215'
    assert source['examples_raw'].endswith(b'\n')
    assert len(source['examples']) == 204
    assert [r['native_ordinal'] for r in source['source_bindings']['rows']] == list(range(151, 355))
    assert sum(r['stop_reason'] == 'token_limit' for r in source['source_bindings']['rows']) == 10
    assert source['source_bindings']['slice_dimensions'] == ['task_form']
    assert M.validate_decisions(source['decisions'], source) == 204


def test_changed_outer_archive_rejected_before_derivation(tmp_path):
    original = ROOT / 'PULSE_safe_pack_v0/examples/next_reference_family_v0/full-workload-50694277908-1.zip'
    changed = bytearray(original.read_bytes())
    changed[-1] ^= 1
    path = tmp_path / 'changed.zip'
    path.write_bytes(changed)
    with pytest.raises(M.ReviewError, match='original_archive_binding'):
        M.reconstruct(ROOT, path)


def test_default_packet_check_keeps_204_pending_and_ignores_display_formula(packet):
    directory, _, _, _ = packet
    checked = M.check_review(directory)
    assert checked['pending'] == 204
    assert checked['receipt']['completed_decisions'] == 0
    assert checked['receipt']['ready_for_export'] is False
    assert checked['receipt']['human_identity_authenticated'] is False
    assert checked['receipt']['q1_q3_metric_computed'] is False
    assert checked['receipt']['existing_q2_observation_reconstructed'] is True
    assert checked['receipt']['workbook_source_values_verified'] is True
    assert checked['receipt']['workbook_rendered_visibility_verified'] is False


def test_pending_export_cli_returns_three_and_creates_nothing(packet, capsys):
    directory, _, _, _ = packet
    destination = directory / 'export'
    assert M.main(['export', '--review-dir', str(directory), '--out-dir', str(destination)]) == 3
    assert 'review_pending:204' in capsys.readouterr().err
    assert not destination.exists()


def test_complete_explicit_json_export_preserves_unknown_and_response_bindings(packet, source):
    directory, _, _, _ = packet
    edited = directory / 'edited-decisions.json'
    edited.write_bytes(M.canonical(completed_decisions(source)))
    output = directory / 'export'
    receipt = M.export_review(directory, output, decisions_path=edited)
    q3 = [json.loads(row) for row in (output / 'q1_labels.jsonl').read_bytes().splitlines()]
    q1 = [json.loads(row) for row in (output / 'q1_reference_labels.jsonl').read_bytes().splitlines()]
    assert len(q3) == len(q1) == 204
    assert all(r['q1_grounded_label'] == 'UNKNOWN' and r['q1_eligible'] is True for r in q3)
    assert all(r['label'] == 'UNKNOWN' and r['eligible'] is True for r in q1)
    assert set(q3[0]) == {'example_id', 'examples_sha256', 'example_line_sha256',
                          'q1_grounded_label', 'q1_eligible', 'q1_exclusion_reason'}
    assert q3[0]['example_line_sha256'] == M.sha256(source['examples_raw'].split(b'\n')[0])
    assert q3[0]['example_line_sha256'] != M.sha256(source['examples_raw'].split(b'\n')[0] + b'\n')
    assert receipt['selected_decision_source'] == 'decisions_json'
    assert receipt['human_identity_authenticated'] is False
    assert receipt['semantic_label_correctness_verified'] is False
    assert receipt['authority_effect'] == 'none'
    for name, binding in receipt['output_bindings'].items():
        assert M.sha256((output / name).read_bytes()) == binding['sha256']


def test_edited_workbook_overrides_unselected_blank_template(packet, source):
    directory, proposals, _, _ = packet
    complete = completed_decisions(source)
    cells, _ = workbook_data(source, proposals, complete)
    edited = directory / 'edited.xlsx'
    edited.write_bytes(workbook_bytes(cells, shared=True))
    checked = M.check_review(directory, workbook_path=edited)
    assert checked['pending'] == 0
    assert checked['receipt']['selected_decision_source'] == 'workbook'
    assert json.loads((directory / 'REVIEW_DECISIONS.json').read_bytes())['rows'][0]['final_label'] is None
    receipt = M.export_review(directory, directory / 'workbook-export', workbook_path=edited)
    assert receipt['selected_decision_source'] == 'workbook'
    assert receipt['inputs']['workbook']['sha256'] == M.sha256(edited.read_bytes())
    with pytest.raises(M.ReviewError, match='decisions_differ'):
        M.check_review(directory, workbook_path=edited, decisions_path=directory / 'REVIEW_DECISIONS.json')


def test_changed_examples_and_rehashed_source_bindings_cannot_replace_original(packet):
    directory, _, _, _ = packet
    path = directory / 'examples.jsonl'
    examples = [json.loads(line) for line in path.read_bytes().splitlines()]
    examples[0]['response'] += ' REPLACED'
    raw = b''.join(M.line_bytes(row) + b'\n' for row in examples)
    path.write_bytes(raw)
    binding_path = directory / 'SOURCE_BINDINGS.json'
    binding = json.loads(binding_path.read_bytes())
    binding['examples_sha256'] = M.sha256(raw)
    binding['rows'][0]['response_sha256'] = M.sha256(examples[0]['response'].encode())
    binding_path.write_bytes(M.canonical(binding))
    with pytest.raises(M.ReviewError, match='original_source_changed'):
        M.check_review(directory)


@pytest.mark.parametrize('mutation', ['missing', 'extra', 'duplicate', 'old-response', 'changed-quote',
                                      'invented-quote', 'label', 'adopted-claim'])
def test_proposal_mutations_rejected(source, mutation):
    value = proposals_for(source)
    if mutation == 'missing': value['rows'].pop()
    elif mutation == 'extra': value['rows'].append(copy.deepcopy(value['rows'][0]))
    elif mutation == 'duplicate': value['rows'][1] = copy.deepcopy(value['rows'][0])
    elif mutation == 'old-response': value['rows'][0]['response_sha256'] = '0' * 64
    elif mutation == 'changed-quote': value['rows'][0]['context_quote'] = ''
    elif mutation == 'invented-quote': value['rows'][0]['response_quote'] = 'THIS QUOTE DOES NOT OCCUR IN THE RESPONSE'
    elif mutation == 'label': value['rows'][0]['proposed_label'] = 'SUPPORTED '
    else: value['human_review_completed'] = True
    with pytest.raises(M.ReviewError):
        M.validate_proposals(value, source)


@pytest.mark.parametrize('mutation', ['missing', 'extra', 'duplicate', 'old-response', 'invalid-label',
                                      'eligibility', 'blank-reviewer', 'date-only', 'offset-time', 'invalid-date'])
def test_decision_mutations_rejected(source, mutation):
    value = completed_decisions(source)
    if mutation == 'missing': value['rows'].pop()
    elif mutation == 'extra': value['rows'].append(copy.deepcopy(value['rows'][0]))
    elif mutation == 'duplicate': value['rows'][1] = copy.deepcopy(value['rows'][0])
    elif mutation == 'old-response': value['rows'][0]['response_sha256'] = '0' * 64
    elif mutation == 'invalid-label': value['rows'][0]['final_label'] = 'unknown'
    elif mutation == 'eligibility': value['rows'][0]['q1_eligible'] = False
    elif mutation == 'blank-reviewer': value['reviewer'] = '  '
    elif mutation == 'date-only': value['reviewed_at_utc'] = '2099-01-02'
    elif mutation == 'offset-time': value['reviewed_at_utc'] = '2099-01-02T03:04:05+00:00'
    else: value['reviewed_at_utc'] = '2099-02-30T03:04:05Z'
    with pytest.raises(M.ReviewError):
        M.validate_decisions(value, source)


@pytest.mark.parametrize('mutation', ['identity', 'ordinal', 'source', 'source-and-binding', 'overlap',
                                      'missing-field', 'proposed-label', 'reason', 'needs-review',
                                      'stop-reason', 'source-formula', 'final-formula', 'proposal-formula',
                                      'metadata-formula-range', 'extra-row', 'wrong-link', 'external-formula'])
def test_workbook_tampering_rejected(source, mutation):
    proposals = proposals_for(source)
    cells, binding = workbook_data(source, proposals)
    source_cell = binding['rows'][0]['fields']['response'][0]['cell']
    if mutation == 'identity': cells['Labels']['C7'] = ('text', 'OLD-RESPONSE')
    elif mutation == 'ordinal': cells['Labels']['B7'] = ('number', 2)
    elif mutation == 'source': cells['Responses'][source_cell] = ('text', 'CHANGED')
    elif mutation == 'source-and-binding':
        cells['Responses'][source_cell] = ('text', 'CHANGED')
        binding['rows'][0]['fields']['response'][0]['value'] = 'CHANGED'
    elif mutation == 'overlap': binding['rows'][0]['fields']['response'][0]['cell'] = binding['rows'][0]['fields']['context'][0]['cell']
    elif mutation == 'missing-field': binding['rows'][0]['fields']['prompt'] = []
    elif mutation == 'proposed-label': cells['Labels']['E7'] = ('text', 'SUPPORTED')
    elif mutation == 'reason': cells['Labels']['F7'] = ('text', 'CHANGED REASON')
    elif mutation == 'needs-review': cells['Labels']['H7'] = ('text', 'NEM')
    elif mutation == 'stop-reason': cells['Labels']['J7'] = ('text', 'token_limit')
    elif mutation == 'source-formula': cells['Responses'][source_cell] = ('formula', '1+1', '2')
    elif mutation == 'final-formula': cells['Labels']['D7'] = ('formula', 'E7', '0')
    elif mutation == 'proposal-formula': cells['Labels']['E7'] = ('formula', 'D7', '0')
    elif mutation == 'metadata-formula-range': cells['Start']['B7'] = ('formula', '1+1', '0', {'t': 'array', 'ref': 'B7:C9'})
    elif mutation == 'wrong-link': cells['Labels']['K7'] = ('link', 'Teljes válasz', 'Responses!B999')
    elif mutation == 'external-formula': cells['Start']['C11'] = ('formula', 'WEBSERVICE("https://example.invalid")', '0')
    else: cells['Labels']['D211'] = ('text', 'SUPPORTED')
    with pytest.raises(M.ReviewError):
        M.validate_workbook(workbook_bytes(cells), binding, source, proposals, M.canonical(proposals))


def test_original_text_cannot_be_relocated_while_a_decoy_occupies_its_review_cell(source):
    proposals = proposals_for(source)
    cells, binding = workbook_data(source, proposals)
    original_cell = binding['rows'][0]['fields']['response'][0]['cell']
    cells['Responses']['XFD1048576'] = cells['Responses'][original_cell]
    cells['Responses'][original_cell] = ('text', 'SYNTHETIC DECOY RESPONSE AT THE REVIEW LOCATION')
    binding['rows'][0]['fields']['response'][0]['cell'] = 'XFD1048576'
    with pytest.raises(M.ReviewError, match='fixed_source_layout_changed'):
        M.validate_workbook(workbook_bytes(cells), binding, source, proposals, M.canonical(proposals))


def test_fixed_layout_segments_count_unicode_code_points_and_prefer_late_newline():
    example = {'example_id': 'SYNTHETIC', 'prompt': '🥦' * 901,
               'context': 'a' * 450 + '\n' + 'b' * 500, 'response': ''}
    layout = M.workbook_layout([example])
    fields = layout['rows'][0]['fields']
    assert fields['example_id'] == [{'cell': 'C6', 'value': 'SYNTHETIC'}]
    assert fields['prompt'] == [{'cell': 'C7', 'value': '🥦' * 900}, {'cell': 'C8', 'value': '🥦'}]
    assert fields['context'] == [{'cell': 'C9', 'value': 'a' * 450 + '\n'},
                                  {'cell': 'C10', 'value': 'b' * 500}]
    assert fields['response'] == [{'cell': 'C11', 'value': ''}]
    assert layout['fixed_cells']['B9'] == 'Megadott kontextus'
    assert layout['fixed_cells']['B10'] == ''
    assert layout['return_links'] == {'D6': '#Labels!D7'}
    assert layout['last_row'] == 12


def _concealed_workbook(raw, mutation, response_cell, format_code=';;;'):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    source_sheet = ET.fromstring(parts['xl/worksheets/sheet3.xml'])
    if mutation == 'zero-row':
        rownum = str(M.cell_position(response_cell)[1])
        row = next(item for item in source_sheet.findall(f'{{{M.NS}}}sheetData/{{{M.NS}}}row')
                   if item.get('r') == rownum)
        row.set('ht', '0')
        row.set('customHeight', '1')
    elif mutation == 'zero-column':
        cols = ET.Element(f'{{{M.NS}}}cols')
        ET.SubElement(cols, f'{{{M.NS}}}col', {'min': '3', 'max': '3', 'width': '0', 'customWidth': '1'})
        source_sheet.insert(0, cols)
    elif mutation == 'zero-default':
        source_sheet.insert(0, ET.Element(f'{{{M.NS}}}sheetFormatPr', {'zeroHeight': '1'}))
    else:
        labels_sheet = ET.fromstring(parts['xl/worksheets/sheet2.xml'])
        selected = next(item for item in labels_sheet.iter(f'{{{M.NS}}}c') if item.get('r') == 'D7')
        selected.set('s', '1')
        parts['xl/worksheets/sheet2.xml'] = ET.tostring(labels_sheet, encoding='utf-8')
        styles = ET.Element(f'{{{M.NS}}}styleSheet')
        formats = ET.SubElement(styles, f'{{{M.NS}}}numFmts')
        ET.SubElement(formats, f'{{{M.NS}}}numFmt', {'numFmtId': '201', 'formatCode': format_code})
        fonts = ET.SubElement(styles, f'{{{M.NS}}}fonts')
        font = ET.SubElement(fonts, f'{{{M.NS}}}font')
        ET.SubElement(font, f'{{{M.NS}}}sz', {'val': '11'})
        parent_styles = ET.SubElement(styles, f'{{{M.NS}}}cellStyleXfs')
        ET.SubElement(parent_styles, f'{{{M.NS}}}xf', {'numFmtId': '0', 'fontId': '0'})
        if mutation == 'inherited-format':
            ET.SubElement(parent_styles, f'{{{M.NS}}}xf', {'numFmtId': '201', 'fontId': '0'})
        cell_styles = ET.SubElement(styles, f'{{{M.NS}}}cellXfs')
        ET.SubElement(cell_styles, f'{{{M.NS}}}xf', {'numFmtId': '0', 'fontId': '0', 'xfId': '0'})
        ET.SubElement(cell_styles, f'{{{M.NS}}}xf',
                      {'numFmtId': '0' if mutation == 'inherited-format' else '201', 'fontId': '0',
                       'xfId': '1' if mutation == 'inherited-format' else '0', 'applyNumberFormat': '1'})
        parts['xl/styles.xml'] = ET.tostring(styles, encoding='utf-8')
        rels = ET.fromstring(parts['xl/_rels/workbook.xml.rels'])
        ET.SubElement(rels, f'{{{M.PKG}}}Relationship', {'Id': 'styles', 'Type': M.REL + '/styles',
                      'Target': 'styles.xml'})
        parts['xl/_rels/workbook.xml.rels'] = ET.tostring(rels, encoding='utf-8')
    parts['xl/worksheets/sheet3.xml'] = ET.tostring(source_sheet, encoding='utf-8')
    result = io.BytesIO()
    with zipfile.ZipFile(result, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, value in parts.items():
            archive.writestr(name, value)
    return result.getvalue()


@pytest.mark.parametrize('mutation', ['zero-row', 'zero-column', 'zero-default',
                                      'concealing-format', 'inherited-format'])
def test_bound_source_and_final_decision_concealment_is_rejected(source, mutation):
    proposals = proposals_for(source)
    cells, binding = workbook_data(source, proposals, completed_decisions(source))
    response_cell = binding['rows'][0]['fields']['response'][0]['cell']
    raw = _concealed_workbook(workbook_bytes(cells), mutation, response_cell)
    with pytest.raises(M.ReviewError, match='hidden_bound_cell|unsupported_bound_style'):
        M.validate_workbook(raw, binding, source, proposals, M.canonical(proposals))


@pytest.mark.parametrize('format_code', ['General', '0', '@'])
def test_selected_plain_custom_formats_remain_accepted(source, format_code):
    proposals = proposals_for(source)
    cells, binding = workbook_data(source, proposals, completed_decisions(source))
    raw = _concealed_workbook(workbook_bytes(cells), 'plain-format',
                              binding['rows'][0]['fields']['response'][0]['cell'], format_code)
    selected = M.validate_workbook(raw, binding, source, proposals, M.canonical(proposals))
    assert M.validate_decisions(selected, source) == 0


def test_prepare_refuses_existing_destination_and_preserves_sentinel(tmp_path):
    destination = tmp_path / 'existing'
    destination.mkdir()
    sentinel = destination / 'sentinel'
    sentinel.write_bytes(b'preserve me')
    with pytest.raises(FileExistsError):
        M.prepare(destination)
    assert sentinel.read_bytes() == b'preserve me'
    assert set(p.name for p in destination.iterdir()) == {'sentinel'}


def test_prepare_writes_only_originals_and_blank_decisions(tmp_path, source):
    destination = tmp_path / 'new'
    result = M.prepare(destination)
    assert result['pending_decisions'] == 204
    assert set(p.name for p in destination.iterdir()) == {'examples.jsonl', 'SOURCE_BINDINGS.json', 'REVIEW_DECISIONS.json'}
    assert (destination / 'examples.jsonl').read_bytes() == source['examples_raw']


@pytest.mark.parametrize('parent_link', [False, True])
def test_read_rejects_file_and_parent_symlinks(tmp_path, parent_link):
    real = tmp_path / 'real'
    real.mkdir()
    (real / 'data').write_bytes(b'data')
    link = tmp_path / 'link'
    link.symlink_to(real if parent_link else real / 'data')
    with pytest.raises((M.ReviewError, OSError)):
        M.read_bounded(link / 'data' if parent_link else link)


def test_small_shared_string_parser_retains_unicode_and_literal_escape():
    cells = {'Start': {'A1': ('text', 'SYNTHETIC κ 🥦\ntrailing\n'), 'A2': ('text', '_x005F_x0041_')},
             'Labels': {}, 'Responses': {}}
    book = M.Workbook(workbook_bytes(cells, shared=True))
    assert book.text('Start', 'A1') == 'SYNTHETIC κ 🥦\ntrailing\n'
    assert book.text('Start', 'A2') == '_x0041_'


@pytest.mark.parametrize('mutation', ['duplicate-member', 'dtd', 'external-target', 'active-content'])
def test_small_workbook_container_rejects_unsafe_forms(mutation):
    raw = workbook_bytes({'Start': {'A1': ('text', 'SYNTHETIC')}, 'Labels': {}, 'Responses': {}})
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    if mutation == 'dtd': parts['xl/worksheets/sheet1.xml'] = b'<!DOCTYPE worksheet [<!ENTITY x "a">]>' + parts['xl/worksheets/sheet1.xml']
    elif mutation == 'external-target':
        parts['_rels/.rels'] = parts['_rels/.rels'].replace(b'Target="xl/workbook.xml"', b'Target="https://example.invalid/book.xml" TargetMode="External"')
    elif mutation == 'active-content': parts['xl/vbaProject.bin'] = b'not executable; synthetic test only'
    buffer = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name, data in parts.items(): archive.writestr(name, data)
            if mutation == 'duplicate-member': archive.writestr('xl/workbook.xml', parts['xl/workbook.xml'])
    with pytest.raises(M.ReviewError):
        M.Workbook(buffer.getvalue())


@pytest.mark.parametrize('url,count,accepted', [(M.SOURCE_RUN_URL, 1, True),
                                              (M.SOURCE_RUN_URL, 2, False),
                                              (M.SOURCE_RUN_URL + '?changed=1', 1, False)])
def test_small_workbook_allows_only_one_exact_original_source_link(url, count, accepted):
    raw = workbook_bytes({'Start': {}, 'Labels': {}, 'Responses': {'B1': ('text', 'SYNTHETIC source link')}})
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    sheet = ET.fromstring(parts['xl/worksheets/sheet3.xml'])
    links = ET.SubElement(sheet, f'{{{M.NS}}}hyperlinks')
    ET.SubElement(links, f'{{{M.NS}}}hyperlink', {'ref': 'B1', f'{{{M.REL}}}id': 'link1'})
    parts['xl/worksheets/sheet3.xml'] = ET.tostring(sheet, encoding='utf-8')
    rels = ET.Element(f'{{{M.PKG}}}Relationships')
    for index in range(1, count + 1):
        ET.SubElement(rels, f'{{{M.PKG}}}Relationship', {'Id': f'link{index}',
                      'Type': M.REL + '/hyperlink', 'TargetMode': 'External', 'Target': url})
    parts['xl/worksheets/_rels/sheet3.xml.rels'] = ET.tostring(rels, encoding='utf-8')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in parts.items(): archive.writestr(name, data)
    if accepted:
        assert M.Workbook(buffer.getvalue()).hyperlinks['Responses']['B1'] == M.SOURCE_RUN_URL
    else:
        with pytest.raises(M.ReviewError):
            M.Workbook(buffer.getvalue())


@pytest.mark.parametrize('raw', [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":"\\ud800"}', b'\xef\xbb\xbf{}'])
def test_strict_json_rejects_ambiguous_values(raw):
    with pytest.raises(M.ReviewError):
        M.strict_json(raw)
