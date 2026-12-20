#!/usr/bin/env python3
"""Closed structural contract for 354 fresh, unscored Qwen workload calls.

No native runtime or controller is imported here. Historical profiles and the
four-probe qualification keep their original, narrower meaning.
"""
from __future__ import annotations

import copy
import io
import json
from pathlib import Path
import re
import stat
import zipfile

import importlib.util
import sys


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('full_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


N = sibling('next_reference_native_contract_v0.py', '_next_full_native_contract_v0')
C = N.C
PROFILE_PATH = 'PULSE_safe_pack_v0/profiles/next_reference_full_workload_v0.json'
WORKFLOW_PATH = '.github/workflows/next_reference_full_workload_v0.yml'
QUALIFICATION_ARCHIVE_PATH = ('PULSE_safe_pack_v0/examples/next_reference_full_workload_v0/'
                              'native-qualification-50647111545-1.zip')
TOTAL_CALLS = 354
WORKER_COUNT = 22
MODEL = {'repository': 'Qwen/Qwen2.5-0.5B-Instruct',
         'revision': '7ae557604adf67be50417f59c2c2f167def9a775'}
BASE_WORKLOAD_SHA256 = 'a06f219d71a5969d22f9da1f64ad7af6790eb6bbb9a4aef52148f995e6b4ac7f'
CONTEXT_RESET = 'new_generate_call_no_conversation_history_no_reused_past_key_values'
PREPARATION_ANCHOR = copy.deepcopy(N.ANCHOR)
QUALIFICATION_ANCHOR = {
    'repository': C.REPOSITORY, 'run_id': '50647111545', 'run_attempt': '1',
    'source_commit': '632cc0a277621ac143d01f50740348fff7421a5d',
    'workflow_id': 460891972,
    'workflow_path': '.github/workflows/next_reference_native_qualification_v0.yml',
    'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
    'event_name': 'workflow_dispatch', 'conclusion': 'success',
    'artifact_id': 17374512313,
    'artifact_name': 'next-reference-native-qualification-50647111545-1',
    'archive_size_bytes': 1320043,
    'archive_sha256': 'fe4b8b96ec9fa0de9da5a5e319647c3b0d834149c83c361a8fd682f6c17559e2',
    'qualification_sha256': '4cae690e42ef7a2321e715b02fa392666e82bb77d424ca2ccbfc33d419a98edf',
    'native_check_sha256': '60706cf8a55907416e6d66f67f866e0e04ced5f93dd2bbf367e5d354e916901c',
}
LIMITS = {
    'memory_bytes': 4294967296, 'memory_swap_bytes': 0,
    'cpu_quota_percent': 100, 'tasks': 64,
    'torch_intraop_threads': 1, 'torch_interop_threads': 1,
    'installer_seconds': 480, 'installation_check_seconds': 300,
    'worker_service_seconds': 900, 'model_load_seconds': 180,
    'call_seconds': {'q2_field_extraction': 120, 'q3_grounded_response': 600},
    'decode_check_seconds': 180, 'supervisor_seconds': 18000,
    'fresh_worker_count': WORKER_COUNT, 'selected_context_tokens': 8192,
}
STATE = {'capture_authorized': False, 'production_gate_eligible': False,
         'metric_result': None, 'authority_effect': 'none'}
PROFILE = {
    'record_type': 'next_reference_full_workload_selection_v0',
    'selection_id': 'pulsemech.reference_inputs.qwen2_5_0_5b.full_workload.v0',
    'scope': 'twenty_two_fresh_processes_354_fresh_unscored_calls',
    'preparation_anchor': PREPARATION_ANCHOR,
    'qualification_anchor': QUALIFICATION_ANCHOR,
    'qualification_archive_path': QUALIFICATION_ARCHIVE_PATH,
    'runtime_input_selection_sha256': C.PROFILE_SHA256,
    'model_input_selection_sha256': C.INPUT_SHA256,
    'base_workload_sha256': BASE_WORKLOAD_SHA256,
    'model': MODEL, 'target': copy.deepcopy(N.PROFILE['target']),
    'generation': copy.deepcopy(N.GENERATION), 'limits': LIMITS,
    'context_reset': CONTEXT_RESET,
    'schedule': {'unique_input_count': 254, 'occurrence_count': TOTAL_CALLS,
                 'worker_count': WORKER_COUNT, 'q2_worker_count': 5,
                 'q2_groups_per_worker': 10, 'q2_repeats_per_group': 3,
                 'q2_calls_per_worker': 30, 'q3_worker_count': 17,
                 'q3_calls_per_worker': 12, 'q2_max_new_tokens': 32,
                 'q3_max_new_tokens': 256, 'q2_before_q3': True,
                 'retry_resume_or_retained_response': False},
    'state': STATE,
    'limitations': [
        'The full workload is a prospective bounded execution, not a promised completion.',
        'Worker and global limits can stop execution before all per-call maxima are reached.',
        'Every selected occurrence requires a fresh call; no retries, resumption or old responses.',
        'Capture checks do not assign Q2/Q3 scores or establish family, Q4 or release applicability.',
        'The GitHub runner, systemd, kernel and bootstrap Python/pip are trusted.',
    ],
}
PROFILE_BYTES = (json.dumps(PROFILE, sort_keys=True, indent=2, ensure_ascii=True,
                            allow_nan=False) + '\n').encode('utf-8')
PROFILE_SHA256 = C.digest(PROFILE_BYTES)
SOURCE_PATHS = tuple(sorted(set(N.SOURCE_PATHS) | {
    WORKFLOW_PATH, PROFILE_PATH, QUALIFICATION_ARCHIVE_PATH,
    'tools/next_reference_full_contract_v0.py',
    'tools/run_next_reference_full_subject_v0.py',
    'tools/check_next_reference_full_workload_v0.py',
    'tools/execute_next_reference_full_workload_v0.py',
}))


def same(actual, expected, code):
    C.require(C.encode(actual) == C.encode(expected), code)


def fields(value, expected, code):
    C.require(type(value) is dict and set(value) == set(expected.split()), code)


def digest_value(value, code):
    C.require(type(value) is str and re.fullmatch(r'[a-f0-9]{64}', value) is not None, code)


def load_profile(root):
    raw = C.read_file(Path(root) / PROFILE_PATH, C.MAX_SOURCE_BYTES)
    C.require(raw == PROFILE_BYTES and C.digest(raw) == PROFILE_SHA256, 'full_profile_binding')
    return C.strict_json(raw)


def validate_context(value):
    fields(value, 'repository source_commit run_id run_attempt workflow_path workflow_sha actor '
                  'triggering_actor ref event_name python_version runner_image_os runner_image_version',
           'full_context_fields')
    fixed = {'repository': C.REPOSITORY, 'run_attempt': '1', 'workflow_path': WORKFLOW_PATH,
             'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
             'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
             'runner_image_os': 'ubuntu24'}
    C.require(all(type(value[key]) is str and value[key] == expected
                  for key, expected in fixed.items()), 'full_context_identity')
    C.require(type(value['source_commit']) is str and
              re.fullmatch(r'[a-f0-9]{40}', value['source_commit']) is not None and
              type(value['workflow_sha']) is str and
              value['workflow_sha'] == value['source_commit'], 'full_context_commit')
    C.require(type(value['run_id']) is str and
              re.fullmatch(r'[1-9][0-9]{0,19}', value['run_id']) is not None and
              value['run_id'] not in (PREPARATION_ANCHOR['run_id'], QUALIFICATION_ANCHOR['run_id']),
              'full_context_run')
    C.require(type(value['runner_image_version']) is str and
              re.fullmatch(r'[A-Za-z0-9._-]{1,100}', value['runner_image_version']) is not None,
              'full_runner_version')


def validate_source_rows(rows):
    C.require(type(rows) is list and [row.get('path') for row in rows if type(row) is dict]
              == list(SOURCE_PATHS), 'full_source_roster')
    for row in rows:
        fields(row, 'path size_bytes sha256', 'full_source_row_fields')
        C.require(type(row['size_bytes']) is int and 0 < row['size_bytes'] <= C.MAX_SOURCE_BYTES,
                  'full_source_row_size')
        digest_value(row['sha256'], 'full_source_row_digest')


def validate_prelaunch(value):
    fields(value, 'record_type context source_files preparation_anchor preparation_receipt_sha256 '
                  'qualification_anchor qualification_receipt_sha256 profile_sha256 workload_sha256 '
                  'installation_sha256 environment_inventory_sha256 limits state',
           'full_prelaunch_fields')
    C.require(value['record_type'] == 'next_reference_full_prelaunch_v0', 'full_prelaunch_type')
    validate_context(value['context'])
    validate_source_rows(value['source_files'])
    same(value['preparation_anchor'], PREPARATION_ANCHOR, 'full_preparation_anchor')
    same(value['qualification_anchor'], QUALIFICATION_ANCHOR, 'full_qualification_anchor')
    same(value['limits'], LIMITS, 'full_service_limits')
    same(value['state'], STATE, 'full_prelaunch_state')
    C.require(value['profile_sha256'] == PROFILE_SHA256, 'full_profile_digest')
    for key in ('preparation_receipt_sha256', 'qualification_receipt_sha256', 'workload_sha256',
                'installation_sha256', 'environment_inventory_sha256'):
        digest_value(value[key], 'full_prelaunch_digest')


def binding(prelaunch_raw):
    """Return the four external byte bindings from canonical prelaunch bytes."""
    value = C.strict_json(prelaunch_raw)
    C.require(C.encode(value) == prelaunch_raw, 'full_prelaunch_canonical')
    validate_prelaunch(value)
    return {'prelaunch_sha256': C.digest(prelaunch_raw),
            'profile_sha256': value['profile_sha256'],
            'workload_sha256': value['workload_sha256'],
            'installation_sha256': value['installation_sha256']}


def q3_input_order():
    propositions = sorted((f'P{i:03d}' for i in range(1, 103)),
                          key=lambda p: C.digest(b'q3-p2-order-v0.1\0' + p.encode('ascii')))
    return tuple('Q3P2-' + proposition[1:] + ('-L' if ((index % 2 == 0) != complementary) else '-A')
                 for complementary in (False, True)
                 for index, proposition in enumerate(propositions))


def occurrence_identity(ordinal):
    C.require(type(ordinal) is int and 1 <= ordinal <= TOTAL_CALLS, 'full_occurrence_ordinal')
    if ordinal <= 150:
        input_id = f'q2fx-{(ordinal - 1) // 3 + 1:03d}'
        repeat = (ordinal - 1) % 3 + 1
        component, budget, worker = 'q2_field_extraction', 32, (ordinal - 1) // 30 + 1
    else:
        input_id = q3_input_order()[ordinal - 151]
        repeat = 1
        component, budget, worker = 'q3_grounded_response', 256, (ordinal - 151) // 12 + 6
    return {'ordinal': ordinal,
            'occurrence_id': f'qwen2_5_0_5b.full.v0.{input_id}.r{repeat:02d}',
            'input_id': input_id, 'component': component, 'repeat_index': repeat,
            'worker_index': worker, 'max_new_tokens': budget}


def request_digest(occurrence):
    """A new subject request identity; historical request hashes are not reused."""
    request = {'record_type': 'next_reference_full_request_v0',
               'profile_sha256': PROFILE_SHA256, 'model': MODEL,
               'messages': occurrence['messages'], 'messages_sha256': occurrence['messages_sha256'],
               'generation': {**N.GENERATION, 'max_new_tokens': occurrence['max_new_tokens']},
               'seed': 1729, 'context_reset': CONTEXT_RESET}
    return C.digest(C.encode(request))


def worker_rows(occurrences):
    result = []
    for index in range(1, WORKER_COUNT + 1):
        rows = [row for row in occurrences if row['worker_index'] == index]
        result.append({'worker_index': index, 'component': rows[0]['component'],
                       'first_ordinal': rows[0]['ordinal'], 'last_ordinal': rows[-1]['ordinal'],
                       'occurrence_ids': [row['occurrence_id'] for row in rows]})
    return result


def validate_workload(value):
    fields(value, 'record_type profile_sha256 input_selection_sha256 base_workload_sha256 model '
                  'unique_input_count occurrence_count worker_count occurrences workers scored authority_effect',
           'full_workload_fields')
    same({key: value[key] for key in ('record_type', 'profile_sha256', 'input_selection_sha256',
         'base_workload_sha256', 'model', 'unique_input_count', 'occurrence_count', 'worker_count',
         'scored', 'authority_effect')},
         {'record_type': 'next_reference_full_workload_v0', 'profile_sha256': PROFILE_SHA256,
          'input_selection_sha256': C.INPUT_SHA256, 'base_workload_sha256': BASE_WORKLOAD_SHA256,
          'model': MODEL, 'unique_input_count': 254, 'occurrence_count': TOTAL_CALLS,
          'worker_count': WORKER_COUNT, 'scored': False, 'authority_effect': 'none'},
         'full_workload_scope')
    rows = value['occurrences']
    C.require(type(rows) is list and len(rows) == TOTAL_CALLS, 'full_occurrence_count')
    for ordinal, row in enumerate(rows, 1):
        fields(row, 'ordinal occurrence_id input_id component repeat_index worker_index messages '
                    'messages_sha256 max_new_tokens request_sha256', 'full_occurrence_fields')
        identity = occurrence_identity(ordinal)
        same({key: row[key] for key in identity}, identity, 'full_occurrence_order')
        C.require(type(row['messages']) is list and len(row['messages']) == 2, 'full_messages')
        for message, role in zip(row['messages'], ('system', 'user')):
            fields(message, 'role content', 'full_message_fields')
            C.require(message['role'] == role and type(message['content']) is str and
                      0 < len(message['content'].encode('utf-8')) <= 32768, 'full_message_value')
        C.require(row['messages_sha256'] == C.digest(C.encode(row['messages'])),
                  'full_messages_digest')
        C.require(row['request_sha256'] == request_digest(row), 'full_request_digest')
        if ordinal <= 150 and row['repeat_index'] > 1:
            first = rows[ordinal - row['repeat_index']]
            same({key: row[key] for key in ('messages', 'messages_sha256', 'request_sha256')},
                 {key: first[key] for key in ('messages', 'messages_sha256', 'request_sha256')},
                 'full_q2_repeat_request_changed')
    C.require(type(value['workers']) is list, 'full_workers_type')
    same(value['workers'], worker_rows(rows), 'full_worker_membership')


def construct_workload(original_preparation_source_root):
    builder = sibling('build_next_reference_workload_v0.py', '_next_full_base_workload_v0')
    root = C.no_symlink_path(original_preparation_source_root)
    raw = C.read_file(root / 'PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json',
                      C.MAX_SOURCE_BYTES)
    C.require(C.digest(raw) == C.INPUT_SHA256, 'full_input_selection_binding')
    base = builder.construct(root, C.strict_json(raw))
    C.require(C.digest(builder.encode(base)) == BASE_WORKLOAD_SHA256, 'full_base_workload_binding')
    by_id = {row['input_id']: row for row in base['requests']}
    rows = []
    for ordinal in range(1, TOTAL_CALLS + 1):
        row = occurrence_identity(ordinal)
        original = by_id[row['input_id']]
        row.update({'messages': copy.deepcopy(original['messages']),
                    'messages_sha256': original['messages_sha256']})
        row['request_sha256'] = request_digest(row)
        rows.append(row)
    result = {'record_type': 'next_reference_full_workload_v0', 'profile_sha256': PROFILE_SHA256,
              'input_selection_sha256': C.INPUT_SHA256, 'base_workload_sha256': BASE_WORKLOAD_SHA256,
              'model': copy.deepcopy(MODEL), 'unique_input_count': 254, 'occurrence_count': TOTAL_CALLS,
              'worker_count': WORKER_COUNT, 'occurrences': rows, 'workers': worker_rows(rows),
              'scored': False, 'authority_effect': 'none'}
    validate_workload(result)
    return result


def worker_occurrences(workload, index):
    validate_workload(workload)
    C.require(type(index) is int and 1 <= index <= WORKER_COUNT, 'full_worker_index')
    return [copy.deepcopy(row) for row in workload['occurrences'] if row['worker_index'] == index]


def verify_qualification_archive(path):
    """Check preserved original bytes and report bindings without native replay."""
    C.hash_file(path, C.MAX_SOURCE_BYTES,
                expected_sha256=QUALIFICATION_ANCHOR['archive_sha256'],
                expected_size=QUALIFICATION_ANCHOR['archive_size_bytes'])
    raw = C.read_file(path, C.MAX_SOURCE_BYTES)
    C.require(C.digest(raw) == QUALIFICATION_ANCHOR['archive_sha256'], 'full_qualification_zip_binding')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            C.require(len(members) == len({item.filename for item in members}) == 76,
                      'full_qualification_zip_roster')
            payloads = {}
            total = 0
            for item in members:
                C.relative_path(item.filename)
                mode = stat.S_IFMT(item.external_attr >> 16)
                C.require(not item.is_dir() and mode in (0, stat.S_IFREG) and
                          not item.flag_bits & 1 and 0 <= item.file_size <= C.MAX_SOURCE_BYTES,
                          'full_qualification_zip_member')
                total += item.file_size
                C.require(total <= 16 * 1024 * 1024, 'full_qualification_zip_bound')
                payloads[item.filename] = archive.read(item)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError) as exc:
        raise C.RuntimeInputError('full_qualification_zip_invalid') from exc
    for name, key in (('qualification.json', 'qualification_sha256'),
                      ('native-check.json', 'native_check_sha256')):
        C.require(name in payloads and C.digest(payloads[name]) == QUALIFICATION_ANCHOR[key],
                  'full_qualification_report_binding')
    report, checked = (C.strict_json(payloads[name])
                       for name in ('qualification.json', 'native-check.json'))
    C.require(C.encode(report) == payloads['qualification.json'] and
              C.encode(checked) == payloads['native-check.json'], 'full_qualification_canonical')
    rows = report['evidence']
    C.require(type(rows) is list and len(rows) == 75 and
              [row.get('path') for row in rows if type(row) is dict] ==
              sorted(set(payloads) - {'qualification.json'}), 'full_qualification_evidence_roster')
    for row in rows:
        fields(row, 'path size_bytes sha256', 'full_qualification_evidence_row')
        body = payloads[row['path']]
        C.require(type(row['size_bytes']) is int and row['size_bytes'] == len(body) and
                  row['sha256'] == C.digest(body), 'full_qualification_evidence_bytes')
    prelaunch = C.strict_json(payloads['prelaunch.json'])
    N.validate_prelaunch(prelaunch)
    C.require(C.encode(prelaunch) == payloads['prelaunch.json'] and
              checked['prelaunch_sha256'] == C.digest(payloads['prelaunch.json']),
              'full_qualification_prelaunch_binding')
    for result in (report, checked):
        N.validate_context(result['context'])
        for key in ('repository', 'source_commit', 'run_id', 'run_attempt', 'workflow_path',
                    'actor', 'triggering_actor', 'ref', 'event_name'):
            C.require(result['context'][key] == QUALIFICATION_ANCHOR[key],
                      'full_qualification_context')
        same(result['context'], prelaunch['context'], 'full_qualification_context_binding')
        C.require(result['native_runtime_qualified'] is True and
                  result['full_workload_qualified'] is False and result['capture_authorized'] is False
                  and result['production_gate_eligible'] is False and result['metric_result'] is None
                  and result['authority_effect'] == 'none', 'full_qualification_scope')
    C.require(report['status'] == 'qualified_for_bounded_probes' and report['error_code'] is None
              and report['last_stage'] == 'complete' and
              checked['scope'] == 'two_fresh_processes_four_unscored_bounded_probes' and
              checked['fresh_worker_count'] == 2 and checked['unscored_call_count'] == 4
              and checked['scored_call_count'] == 0, 'full_qualification_result')
    sources = prelaunch['source_files']
    C.require(len(sources) == 39 and sorted(name for name in payloads if name.startswith('source/'))
              == sorted('source/' + row['path'] for row in sources), 'full_qualification_source_roster')
    for row in sources:
        body = payloads['source/' + row['path']]
        C.require(row['size_bytes'] == len(body) and row['sha256'] == C.digest(body),
                  'full_qualification_source_bytes')
    return {'record_type': 'next_reference_full_qualification_prerequisite_check_v0',
            'qualification_anchor': copy.deepcopy(QUALIFICATION_ANCHOR),
            'archive_byte_binding_verified': True, 'preserved_report_bindings_verified': True,
            'qualification_scope': 'two_fresh_processes_four_unscored_bounded_probes',
            'native_execution_repeated': False, 'evidence_entry_count': 75, 'source_file_count': 39,
            'authority_effect': 'none'}
