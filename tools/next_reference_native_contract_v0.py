#!/usr/bin/env python3
"""Fixed prospective scope for four unscored Qwen native qualification probes.

This module contains data/structural checks only. It never imports a model,
installs packages, dispatches a workflow, or promotes historical evidence.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import re
import sys


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('native_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = sibling('next_reference_runtime_io_v0.py', '_next_native_contract_io_v0')
PROFILE_PATH = 'PULSE_safe_pack_v0/profiles/next_reference_native_runtime_v0.json'
WORKFLOW_PATH = '.github/workflows/next_reference_native_qualification_v0.yml'
PROBE_IDS = ('q2fx-001', 'Q3P2-017-A')
PROBE_NAMES = ('q2-budget', 'q3-long-context')
ANCHOR = {
    'repository': 'HKati/pulse-release-gates-0.1',
    'run_id': '50543158826', 'run_attempt': '1',
    'source_commit': '55f64d11052266c64fe80bb59036f3c8e8980f16',
    'workflow_id': 460669512,
    'workflow_path': '.github/workflows/next_reference_runtime_preparation_v0.yml',
    'artifact_id': 17331992027,
    'artifact_name': 'next-reference-runtime-inputs-50543158826-1',
    'archive_size_bytes': 1234573705,
    'archive_sha256': '3b11e993cd7a560c0b856ef9a849cebbdfd2ed47d6bb42735908b2c86da7c24c',
    'preparation_sha256': '0f83aef2b4cb514ec4c63276ca6647de6cf9820813b8a1da888173bbe7496279',
}
LIMITS = {
    'memory_bytes': 4294967296, 'memory_swap_bytes': 0,
    'cpu_quota_percent': 100, 'tasks': 64,
    'torch_intraop_threads': 1, 'torch_interop_threads': 1,
    'installer_seconds': 480, 'installation_check_seconds': 300,
    'worker_service_seconds': 900, 'model_load_seconds': 180,
    'probe_seconds': {'q2-budget': 120, 'q3-long-context': 600},
    'decode_check_seconds': 180, 'supervisor_seconds': 3600,
    'fresh_worker_count': 2, 'probes_per_worker': 2,
    'selected_context_tokens': 8192,
}
GENERATION = {
    'do_sample': False, 'num_beams': 1, 'num_return_sequences': 1,
    'min_new_tokens': 0, 'use_cache': True,
    'repetition_penalty': 1.0, 'length_penalty': 1.0,
    'no_repeat_ngram_size': 0, 'bos_token_id': 151643,
    'eos_token_id': [151645, 151643], 'pad_token_id': 151643,
    'disable_compile': True,
}
STATE = {'full_workload_qualified': False, 'capture_authorized': False,
         'production_gate_eligible': False, 'metric_result': None,
         'authority_effect': 'none'}
PROFILE = {
    'record_type': 'next_reference_native_runtime_selection_v0',
    'selection_id': 'pulsemech.reference_inputs.qwen2_5_0_5b.native_qualification.v0',
    'scope': 'two_fresh_processes_four_unscored_bounded_probes',
    'preparation_anchor': ANCHOR,
    'runtime_input_selection_sha256': C.PROFILE_SHA256,
    'model_input_selection_sha256': C.INPUT_SHA256,
    'target': {'os': 'ubuntu-24.04', 'architecture': 'x86_64',
               'python': '3.11.16', 'torch': '2.8.0+cpu', 'transformers': '4.57.6',
               'device': 'cpu', 'dtype': 'float32', 'attention_implementation': 'eager',
               'compile': False, 'quantization': 'none',
               'deterministic_algorithms': True, 'seed_per_call': 1729},
    'generation': GENERATION, 'limits': LIMITS,
    'probes': [{'probe_id': name, 'input_id': ident, 'max_new_tokens': budget}
               for name, ident, budget in zip(PROBE_NAMES, PROBE_IDS, (32, 256))],
    'state': STATE,
    'limitations': [
        'Four unscored probes do not establish full 354-call viability or metric acceptance.',
        'The GitHub runner, systemd, kernel and bootstrap Python/pip are trusted.',
        'Observed agreement across two processes is not a universal determinism proof.',
        'Native observation does not establish Q4 family applicability or release authority.',
    ],
}
_PROFILE_RAW = (json.dumps(PROFILE, sort_keys=True, indent=2, ensure_ascii=True,
                           allow_nan=False) + '\n').encode('utf-8')
PROFILE_SHA256 = C.digest(_PROFILE_RAW)

# The original input source closure is copied independently from its fixed
# preparation commit. This control closure additionally preserves the new
# implementation and the unchanged generic systemd/installation primitives.
SOURCE_PATHS = (
    '.github/workflows/next_reference_native_qualification_v0.yml',
    '.github/workflows/next_reference_runtime_preparation_v0.yml',
    'PULSE_safe_pack_v0/examples/next_reference_cpu_model_v0/source_bindings_v0.json',
    'PULSE_safe_pack_v0/examples/next_reference_cpu_model_v0/source_snapshots/565869f017507e2635db1b2a9dbc82bdc80c26ce/docs/compute/PULSEMECH_Q3_ARCHIVED_INPUT_PREPARATION_v0.md',
    'PULSE_safe_pack_v0/examples/next_reference_cpu_model_v0/source_snapshots/565869f017507e2635db1b2a9dbc82bdc80c26ce/docs/compute/PULSEMECH_Q3_REFERENCE_RECOMPUTATION_v0.md',
    'PULSE_safe_pack_v0/examples/q2_reference_field_extraction_v0/requests.json',
    'PULSE_safe_pack_v0/examples/q2_runtime_preparation_v0/run_37148637546/preparation.json',
    'PULSE_safe_pack_v0/examples/q2_runtime_preparation_v0/run_37148637546/q2-runtime-preparation-check.json',
    'PULSE_safe_pack_v0/examples/q3_native_capture_v0/COMMON_INSTRUCTIONS.txt',
    'PULSE_safe_pack_v0/examples/q3_native_capture_v0/SOURCE_CONTEXT_BINDINGS.json',
    'PULSE_safe_pack_v0/examples/q3_native_capture_v0/TASKS_DRAFT.jsonl',
    'PULSE_safe_pack_v0/examples/q3_native_capture_v0/TASK_ORDER.json',
    'PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json',
    'PULSE_safe_pack_v0/profiles/next_reference_native_runtime_v0.json',
    'PULSE_safe_pack_v0/profiles/next_reference_runtime_inputs_v0.json',
    'PULSE_safe_pack_v0/profiles/q2_reference_subject_v0.json',
    'PULSE_safe_pack_v0/profiles/q3_native_capture_v0.json',
    'PULSE_safe_pack_v0/requirements-next-reference-cpu-v0.lock',
    'PULSE_safe_pack_v0/requirements-q2-reference-v0.lock',
    'PULSE_safe_pack_v0/tools/check_q2_reference_qualification_v0.py',
    'PULSE_safe_pack_v0/tools/q3_native_capture_contract_v0.py',
    'PULSE_safe_pack_v0/tools/qualify_q2_reference_runtime_v0.py',
    'PULSE_safe_pack_v0/tools/run_q2_reference_subject_v0.py',
    'PULSE_safe_pack_v0/tools/run_q3_reference_subject_v0.py',
    'docs/compute/next_reference_cpu_model_v0/model.safetensors.pointer',
    'docs/compute/next_reference_cpu_model_v0/upstream_model_api_v0.json',
    'docs/compute/next_reference_cpu_model_v0/upstream_model_inventory_v0.json',
    'tools/build_next_reference_workload_v0.py',
    'tools/check_next_reference_cpu_model_v0.py',
    'tools/check_next_reference_native_runtime_v0.py',
    'tools/check_next_reference_runtime_v0.py',
    'tools/check_next_reference_weights_v0.py',
    'tools/check_next_reference_wheels_v0.py',
    'tools/intake_next_reference_preparation_v0.py',
    'tools/next_reference_native_contract_v0.py',
    'tools/next_reference_runtime_io_v0.py',
    'tools/prepare_next_reference_runtime_v0.py',
    'tools/qualify_next_reference_native_runtime_v0.py',
    'tools/run_next_reference_subject_v0.py',
)


def load_profile(source_root):
    raw = C.read_file(Path(source_root) / PROFILE_PATH, C.MAX_SOURCE_BYTES)
    C.require(C.digest(raw) == PROFILE_SHA256 and raw == _PROFILE_RAW,
              'native_profile_binding')
    return C.strict_json(raw)


def same(actual, expected, code):
    C.require(C.encode(actual) == C.encode(expected), code)


def validate_context(value):
    keys = {'repository', 'source_commit', 'run_id', 'run_attempt', 'workflow_path',
            'workflow_sha', 'actor', 'triggering_actor', 'ref', 'event_name',
            'python_version', 'runner_image_os', 'runner_image_version'}
    C.require(type(value) is dict and set(value) == keys, 'native_context_fields')
    exact = {'repository': C.REPOSITORY, 'run_attempt': '1', 'workflow_path': WORKFLOW_PATH,
             'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
             'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
             'runner_image_os': 'ubuntu24'}
    C.require(all(type(value[k]) is str and value[k] == v for k, v in exact.items()),
              'native_context_identity')
    C.require(type(value['source_commit']) is str and
              re.fullmatch(r'[a-f0-9]{40}', value['source_commit']) is not None and
              value['workflow_sha'] == value['source_commit'], 'native_context_commit')
    C.require(type(value['run_id']) is str and re.fullmatch(r'[1-9][0-9]{0,19}', value['run_id'])
              and value['run_id'] != ANCHOR['run_id'], 'native_context_run')
    C.require(type(value['runner_image_version']) is str and
              re.fullmatch(r'[A-Za-z0-9._-]{1,100}', value['runner_image_version']),
              'native_runner_version')


def validate_source_rows(rows):
    C.require(type(rows) is list and [r.get('path') for r in rows if type(r) is dict]
              == list(SOURCE_PATHS), 'native_source_roster')
    for row in rows:
        C.require(type(row) is dict and set(row) == {'path', 'size_bytes', 'sha256'},
                  'native_source_row_fields')
        C.require(type(row['size_bytes']) is int and 0 < row['size_bytes'] <= C.MAX_SOURCE_BYTES
                  and type(row['sha256']) is str and
                  re.fullmatch(r'[a-f0-9]{64}', row['sha256']), 'native_source_row_value')


def validate_prelaunch(value):
    keys = {'record_type', 'context', 'source_files', 'preparation_anchor',
            'preparation_receipt_sha256', 'profile_sha256', 'probes_sha256',
            'installation_sha256', 'environment_inventory_sha256', 'limits', 'state'}
    C.require(type(value) is dict and set(value) == keys, 'native_prelaunch_fields')
    C.require(value['record_type'] == 'next_reference_native_prelaunch_v0',
              'native_prelaunch_type')
    validate_context(value['context']); validate_source_rows(value['source_files'])
    same(value['preparation_anchor'], ANCHOR, 'native_preparation_anchor')
    same(value['limits'], LIMITS, 'native_service_limits')
    same(value['state'], STATE, 'native_prelaunch_state')
    C.require(value['profile_sha256'] == PROFILE_SHA256, 'native_profile_digest')
    for key in ('preparation_receipt_sha256', 'probes_sha256', 'installation_sha256',
                'environment_inventory_sha256'):
        C.require(type(value[key]) is str and re.fullmatch(r'[a-f0-9]{64}', value[key]),
                  'native_prelaunch_digest')


def validate_probes(value):
    keys = {'record_type', 'input_selection_sha256', 'workload_sha256', 'probes',
            'scored', 'authority_effect'}
    C.require(type(value) is dict and set(value) == keys and
              value['record_type'] == 'next_reference_native_probes_v0', 'native_probe_fields')
    C.require(value['input_selection_sha256'] == C.INPUT_SHA256 and value['scored'] is False
              and value['authority_effect'] == 'none', 'native_probe_scope')
    C.require(type(value['workload_sha256']) is str and
              re.fullmatch(r'[a-f0-9]{64}', value['workload_sha256']), 'native_workload_digest')
    C.require(type(value['probes']) is list and len(value['probes']) == 2, 'native_probe_count')
    for row, name, ident, budget, component in zip(value['probes'], PROBE_NAMES, PROBE_IDS,
            (32, 256), ('q2_field_extraction', 'q3_grounded_response')):
        C.require(type(row) is dict and set(row) == {'probe_id', 'input_id', 'component',
                  'messages', 'messages_sha256', 'max_new_tokens'}, 'native_probe_row_fields')
        same({k: row[k] for k in ('probe_id', 'input_id', 'component', 'max_new_tokens')},
             {'probe_id': name, 'input_id': ident, 'component': component,
              'max_new_tokens': budget}, 'native_probe_identity')
        C.require(type(row['messages']) is list and len(row['messages']) == 2,
                  'native_probe_messages')
        for message, role in zip(row['messages'], ('system', 'user')):
            C.require(type(message) is dict and set(message) == {'role', 'content'} and
                      message['role'] == role and type(message['content']) is str and
                      0 < len(message['content'].encode('utf-8')) <= 32768,
                      'native_probe_message_shape')
        C.require(type(row['messages_sha256']) is str and
                  re.fullmatch(r'[a-f0-9]{64}', row['messages_sha256']), 'native_message_digest')


def construct_probes(original_source_root):
    builder = sibling('build_next_reference_workload_v0.py', '_next_native_workload_v0')
    raw = C.read_file(Path(original_source_root) /
                      'PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json', C.MAX_SOURCE_BYTES)
    C.require(C.digest(raw) == C.INPUT_SHA256, 'native_input_selection_binding')
    workload = builder.construct(original_source_root, C.strict_json(raw))
    by_id = {row['input_id']: row for row in workload['requests']}
    result = {'record_type': 'next_reference_native_probes_v0',
              'input_selection_sha256': C.INPUT_SHA256,
              'workload_sha256': C.digest(builder.encode(workload)),
              'probes': [], 'scored': False, 'authority_effect': 'none'}
    for name, ident in zip(PROBE_NAMES, PROBE_IDS):
        row = by_id[ident]
        result['probes'].append({'probe_id': name, **{key: copy.deepcopy(row[key]) for key in
            ('input_id', 'component', 'messages', 'messages_sha256', 'max_new_tokens')}})
    validate_probes(result)
    return result
