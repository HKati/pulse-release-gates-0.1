#!/usr/bin/env python3
"""Independently verify one complete fresh Qwen family/Q4 capture.

This module imports no worker or controller. The actual dependency prompts are
reconstructed from original preceding response records, then retokenized and
decoded inside the separately verified native environment. Capture integrity is
distinct from every subsequently reconstructed predicate or release decision.
"""
from __future__ import annotations

import argparse
import base64
import configparser
import csv
import datetime
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import zipfile


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('family_checker_module_missing')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_family_contract_v0.py', '_next_family_checker_contract_v0')
D = sibling('check_next_reference_native_runtime_v0.py', '_next_family_independent_native_v0')
C, N = F.C, F.N
check, fields, same = D.check, D.fields, D.same
integer, fixed_digest, record = D.integer, D.fixed_digest, D.record
native_target, verify_installation = D.native_target, D.verify_installation
verify_bundle_bytes, independent_tokenizer = D.verify_bundle_bytes, D.independent_tokenizer
frozen_owner = D.frozen_owner

PREREQUISITE_FILES = {
    'host.json', 'preparation-check.json', 'original-runtime-check.json',
    'preparation.json', 'preparation.sha256', 'full-workload-check.json',
    'workload.json', 'bootstrap.json', 'bootstrap-pip.log', 'pip-report.json',
    'pip-install.log', 'installation.json', 'prelaunch.json', 'acquisition-clock.json',
    'installer-sandbox.json', 'installer-cleanup.json',
    'installcheck-sandbox.json', 'installcheck-cleanup.json',
    'preparation-check.log', 'installer.log', 'installcheck.log', 'decodecheck.log',
}
OPTIONAL_DIAGNOSTICS = {'installer-stdout.txt', 'installcheck-stdout.txt'}
IDENTITY_FIELDS = ('ordinal', 'occurrence_id', 'input_id', 'component', 'kind',
                   'repeat_index', 'request_sha256', 'messages_sha256', 'max_new_tokens')


def closed_tree(root, required, optional=()):
    """Reject every unselected path, alias, writable input or special file."""
    root = C.no_symlink_path(root)
    check(root.is_dir(), 'family_evidence_directory')
    frozen_owner(root.lstat())
    check(not root.lstat().st_mode & 0o022, 'family_evidence_writable')
    required = set(required)
    allowed = required | set(optional)
    directories = {str(parent) for path in allowed for parent in Path(path).parents
                   if str(parent) != '.'}
    seen, pending = set(), [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                info = entry.stat(follow_symlinks=False)
                check(not stat.S_ISLNK(info.st_mode), 'family_evidence_symlink')
                frozen_owner(info)
                check(not info.st_mode & 0o022, 'family_evidence_writable')
                if stat.S_ISDIR(info.st_mode):
                    check(relative in directories, 'family_evidence_extra_directory')
                    pending.append(path)
                else:
                    check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                          'family_evidence_regular_single_link')
                    check(relative in allowed and relative not in seen, 'family_evidence_extra_file')
                    seen.add(relative)
    check(required <= seen, 'family_evidence_missing_file')


def check_source_snapshot(source_root, rows, expected_digest):
    F.validate_source_rows(rows)
    closed_tree(source_root, F.SOURCE_PATHS)
    actual = [{'path': row['path'], **C.hash_file(source_root / row['path'],
                                               max_bytes=C.MAX_SOURCE_BYTES)} for row in rows]
    same(actual, rows, 'family_source_bytes')
    fixed_digest(C.encode(actual), expected_digest, 'family_source_external_anchor')


def evidence_roster(evidence, workload):
    required = PREREQUISITE_FILES | {'source/' + path for path in F.SOURCE_PATHS}
    for worker in workload['workers']:
        tag = f"worker-{worker['worker_index']:02d}"
        required.update({tag + '.log', tag + '-ready.json', tag + '-input.json',
                         tag + '-observation.json'})
        required.update(f'{tag}-call-{ordinal:03d}.json'
                        for ordinal in range(worker['first_ordinal'], worker['last_ordinal'] + 1))
    closed_tree(evidence, required, OPTIONAL_DIAGNOSTICS)


def reconstruct_occurrence(task, slot, prior_raws):
    """Independent input reconstruction; no worker materializer is called."""
    selected = [row for row in task['cases']['occurrences'] if row['occurrence_id'] == slot['input_id']]
    check(len(selected) == 1, 'family_checker_input_selection')
    source = selected[0]
    if source['input_kind'] == 'fixed_request':
        prompt = source['prompt']['utf8']
        raw = prompt.encode('utf-8')
        check(C.digest(raw) == source['prompt']['sha256'] and
              len(raw) == source['prompt']['size_bytes'], 'family_checker_fixed_prompt')
        parent = None
    else:
        check(slot['kind'] == 'family' and
              source['input_kind'] == 'exact_prior_raw_response_json_string' and
              len(source['depends_on']) == 1, 'family_checker_dependency_kind')
        predecessor = source['depends_on'][0]
        template = source['prompt_template']
        check(template['slot']['source_occurrence_id'] == predecessor and predecessor in prior_raws,
              'family_checker_predecessor_missing')
        previous_raw = prior_raws[predecessor]
        previous = C.strict_json(previous_raw)
        check(C.encode(previous) == previous_raw and previous['kind'] == 'family'
              and previous['input_id'] == predecessor and previous['ordinal'] < slot['ordinal'],
              'family_checker_predecessor_identity')
        text = previous['text']
        check(type(text) is str and len(text.encode('utf-8')) <= 8192,
              'family_checker_predecessor_text')
        for side in ('prefix', 'suffix'):
            part = template[side]
            raw = part['utf8'].encode('utf-8')
            check(C.digest(raw) == part['sha256'] and len(raw) == part['size_bytes'],
                  'family_checker_framing_bytes')
        prompt = (template['prefix']['utf8'] +
                  json.dumps(text, ensure_ascii=True, separators=(',', ':'), allow_nan=False) +
                  template['suffix']['utf8'])
        parent = {'occurrence_id': predecessor, 'response_record_sha256': C.digest(previous_raw),
                  'response_utf8_sha256': C.digest(text.encode('utf-8'))}
    check(type(prompt) is str and 0 < len(prompt.encode('utf-8')) <= 65536,
          'family_checker_prompt_bound')
    messages = [{'role': 'system', 'content': task['subject']['definition']['system_instruction']},
                {'role': 'user', 'content': prompt}]
    result = {**slot, 'messages': messages, 'messages_sha256': C.digest(C.encode(messages)),
              'parent': parent}
    request = {'record_type': 'next_reference_family_request_v0',
               'profile_sha256': F.PROFILE_SHA256, 'subject_sha256': F.SUBJECT_SHA256,
               'model': F.MODEL, 'messages': messages, 'messages_sha256': result['messages_sha256'],
               'parent': parent, 'generation': {**F.GENERATION, 'max_new_tokens': 32},
               'seed': 1729, 'context_reset': F.CONTEXT_RESET}
    result['request_sha256'] = C.digest(C.encode(request))
    return result


def reconstruct_checkpoint(task, workload, index, prior_raws, binding):
    """Derive cross-worker parents directly from the selected dependency graph."""
    selected = F.worker_occurrences(workload, index)
    cases = {row['occurrence_id']: row for row in task['cases']['occurrences']}
    local, required = set(), set()
    for slot in selected:
        if slot['kind'] != 'family':
            continue
        for parent in cases[slot['input_id']]['depends_on']:
            if parent not in local:
                required.add(parent)
        local.add(slot['input_id'])
    names = [name for name in task['cases']['execution_order'] if name in required]
    check(set(names) == required and all(name in prior_raws for name in names),
          'family_checker_checkpoint_predecessor_missing')
    parents = []
    for name in names:
        raw = prior_raws[name]
        value = C.strict_json(raw)
        check(C.encode(value) == raw, 'family_checker_checkpoint_canonical')
        parents.append({'input_id': name, 'response_record_sha256': C.digest(raw), 'response': value})
    return {'record_type': 'next_reference_family_worker_input_v0', 'binding': binding,
            'worker_index': index, 'parents': parents}


def validate_ready(value, binding, index, pid, occurrences, generation, worker_input_sha256):
    fields(value, 'record_type binding worker_index pid worker_input_sha256 occurrence_ids runtime '
                  'model tokenizer effective_generation scored', 'family_ready_fields')
    check(value['record_type'] == 'next_reference_family_ready_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'family_ready_occurrence')
    same(value['binding'], binding, 'family_ready_binding')
    check(value['worker_input_sha256'] == worker_input_sha256, 'family_ready_worker_input')
    same(value['occurrence_ids'], [row['occurrence_id'] for row in occurrences], 'family_ready_membership')
    same(value['runtime'], D.EXPECTED_RUNTIME, 'family_ready_runtime')
    same(value['model'], D.EXPECTED_MODEL, 'family_ready_model')
    same(value['tokenizer'], D.EXPECTED_TOKENIZER, 'family_ready_tokenizer')
    same(value['effective_generation'], {'32': generation}, 'family_ready_generation')


def validate_response(value, occurrence, expected_input, decode, generation, binding, index, pid):
    fields(value, 'record_type binding worker_index pid ordinal occurrence_id input_id component '
                  'kind repeat_index request_sha256 messages_sha256 max_new_tokens prompt_utf8 parent '
                  'input_ids new_token_ids text text_utf8_base64 stop_reason effective_generation_before '
                  'effective_generation_after scored', 'family_response_fields')
    check(value['record_type'] == 'next_reference_family_response_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'family_response_occurrence')
    same(value['binding'], binding, 'family_response_binding')
    same({key: value[key] for key in IDENTITY_FIELDS},
         {key: occurrence[key] for key in IDENTITY_FIELDS}, 'family_response_request')
    same(value['parent'], occurrence['parent'], 'family_response_parent')
    check(value['prompt_utf8'] == occurrence['messages'][1]['content'], 'family_response_prompt')
    for name, maximum in (('input_ids', F.LIMITS['selected_context_tokens']), ('new_token_ids', 32)):
        ids = value[name]
        check(type(ids) is list and 1 <= len(ids) <= maximum and
              all(integer(token, 0, D.VOCAB_SIZE - 1) for token in ids), 'family_invalid_token_inventory')
    same(value['input_ids'], expected_input, 'family_input_tokens_changed')
    check(len(expected_input) + 32 <= F.LIMITS['selected_context_tokens'], 'family_context_limit_exceeded')
    ids, stops = value['new_token_ids'], {151645, 151643}
    if ids[-1] in stops:
        check(not any(token in stops for token in ids[:-1]) and value['stop_reason'] == 'eos',
              'family_eos_record_mismatch')
    else:
        check(len(ids) == 32 and not any(token in stops for token in ids)
              and value['stop_reason'] == 'token_limit', 'family_incomplete_generation')
    check(type(value['text']) is str and len(value['text'].encode('utf-8')) <= 8192,
          'family_response_text_bound')
    check(value['text_utf8_base64'] == base64.b64encode(value['text'].encode('utf-8')).decode('ascii'),
          'family_original_text_bytes')
    check(decode(ids) == value['text'], 'family_independent_decoding_mismatch')
    same(value['effective_generation_before'], generation, 'family_effective_generation_before')
    same(value['effective_generation_after'], generation, 'family_effective_generation_changed')


def validate_worker_observation(value, binding, index, ready_raw, response_raws, occurrences,
                                worker_input_raw):
    fields(value, 'record_type binding worker_index pid sandbox load_elapsed_ns started_ns ready_ns '
                  'stopped_ns completed_ns calls ready_sha256 worker_input_sha256 resources cleanup '
                  'worker_exit_code stdout_tail_empty', 'family_worker_observation_fields')
    check(value['record_type'] == 'next_reference_family_worker_observation_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index,
          'family_worker_observation_identity')
    same(value['binding'], binding, 'family_worker_observation_binding')
    fixed_digest(worker_input_raw, value['worker_input_sha256'], 'family_worker_input_observation')
    check(type(value['worker_exit_code']) is int and value['worker_exit_code'] == 0,
          'family_worker_exit_failure')
    check(value['stdout_tail_empty'] is True, 'family_worker_extra_stdout')
    D.verify_sandbox_observation(value['sandbox'], 'captureworker')
    check(integer(value['pid'], 1) and value['pid'] == value['sandbox']['pid'], 'family_observation_pid')
    check(integer(value['sandbox']['capture_runtime_seconds'], 1, F.LIMITS['worker_service_seconds']),
          'family_worker_service_limit')
    for key in ('started_ns', 'ready_ns', 'stopped_ns', 'completed_ns'):
        check(integer(value[key], 1), 'family_worker_clock')
    check(value['started_ns'] < value['ready_ns'] < value['stopped_ns'] <= value['completed_ns'],
          'family_worker_clock')
    check(integer(value['load_elapsed_ns'], 1, F.LIMITS['model_load_seconds'] * 10**9)
          and value['load_elapsed_ns'] == value['ready_ns'] - value['started_ns'], 'family_model_load_deadline')
    check(value['stopped_ns'] - value['started_ns'] <= F.LIMITS['worker_service_seconds'] * 10**9,
          'family_worker_service_deadline')
    fixed_digest(ready_raw, value['ready_sha256'], 'family_ready_observation_binding')
    calls = value['calls']
    check(type(calls) is list and len(calls) == len(occurrences) == len(response_raws),
          'family_observed_call_count')
    prior = value['ready_ns']
    for call, raw, occurrence in zip(calls, response_raws, occurrences):
        fields(call, 'ordinal occurrence_id authorization_ns completed_ns elapsed_ns response_sha256',
               'family_call_observation_fields')
        same({key: call[key] for key in ('ordinal', 'occurrence_id')},
             {key: occurrence[key] for key in ('ordinal', 'occurrence_id')}, 'family_observed_call_order')
        check(integer(call['authorization_ns'], 1) and integer(call['completed_ns'], 1)
              and prior < call['authorization_ns'] < call['completed_ns'] < value['stopped_ns'],
              'family_external_call_clock')
        check(integer(call['elapsed_ns'], 1, F.LIMITS['call_seconds'] * 10**9)
              and call['elapsed_ns'] == call['completed_ns'] - call['authorization_ns'],
              'family_external_call_deadline')
        fixed_digest(raw, call['response_sha256'], 'family_response_observation_binding')
        prior = call['completed_ns']
    D.validate_resources(value['resources'])
    D.validate_cleanup(value['cleanup'], value['sandbox']['unit'])
    return value['pid']


def validate_clock(value, binding, context, first_started, last_completed):
    fields(value, 'record_type context binding start_utc end_utc start_monotonic_ns end_monotonic_ns',
           'family_clock_fields')
    check(value['record_type'] == 'next_reference_family_clock_v0', 'family_clock_type')
    same(value['context'], context, 'family_clock_context')
    same(value['binding'], binding, 'family_clock_binding')
    times = []
    for key in ('start_utc', 'end_utc'):
        text = value[key]
        check(type(text) is str and re.fullmatch(
            r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z', text),
            'family_clock_utc')
        try:
            times.append(datetime.datetime.fromisoformat(text.replace('Z', '+00:00')))
        except ValueError:
            check(False, 'family_clock_utc')
    check(times[1] >= times[0], 'family_clock_utc_order')
    start, end = value['start_monotonic_ns'], value['end_monotonic_ns']
    check(integer(start, 1) and integer(end, 1) and start < first_started <= last_completed < end
          and 0 < end - start <= F.LIMITS['supervisor_seconds'] * 10**9, 'family_clock_monotonic_span')


def _installed_receipt(venv, bundle, evidence, installed, pre, code):
    actual = verify_installation(venv, bundle, evidence / 'bootstrap.json', evidence / 'pip-report.json',
                                expected_bootstrap_sha256=installed.get('bootstrap_inventory_sha256'),
                                expected_pip_report_sha256=installed.get('pip_report_sha256'))
    same(actual, installed, code)
    fixed_digest(C.encode(actual['inventory']), pre['environment_inventory_sha256'],
                 'family_environment_inventory_binding')


def verify_workload(source_root, preparation_source_root, bundle, venv, prelaunch, workload,
                    installation, evidence_dir, *, expected_prelaunch_sha256, expected_source_sha,
                    expected_run_id, expected_source_inventory_sha256):
    native_target()
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    venv, evidence = C.no_symlink_path(venv), C.no_symlink_path(evidence_dir)
    check(sys.flags.isolated and sys.prefix != sys.base_prefix
          and Path(sys.prefix).resolve() == venv.resolve(), 'family_checker_not_in_verified_venv')
    check(C.no_symlink_path(preparation_source_root) == bundle / 'source', 'family_preparation_source_location')
    for path, name in ((prelaunch, 'prelaunch.json'), (workload, 'workload.json'),
                       (installation, 'installation.json')):
        check(C.no_symlink_path(path) == evidence / name, 'family_evidence_input_location')
    pre, pre_raw = record(prelaunch)
    fixed_digest(pre_raw, expected_prelaunch_sha256, 'family_prelaunch_external_anchor')
    F.validate_prelaunch(pre)
    check(type(expected_source_sha) is str and re.fullmatch(r'[a-f0-9]{40}', expected_source_sha)
          and pre['context']['source_commit'] == pre['context']['workflow_sha'] == expected_source_sha,
          'family_source_commit_anchor')
    check(type(expected_run_id) is str and re.fullmatch(r'[1-9][0-9]*', expected_run_id)
          and pre['context']['run_id'] == expected_run_id, 'family_run_anchor')
    F.load_profile(source_root)
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    check_source_snapshot(evidence / 'source', pre['source_files'], expected_source_inventory_sha256)
    verify_bundle_bytes(bundle)
    D.verify_preparation_receipt(evidence / 'preparation-check.json', pre['preparation_receipt_sha256'])
    prerequisite, prerequisite_raw = record(evidence / 'full-workload-check.json')
    fixed_digest(prerequisite_raw, pre['full_workload_receipt_sha256'], 'family_full_workload_receipt_binding')
    same(prerequisite, F.verify_full_workload_archive(source_root / F.FULL_ARCHIVE_PATH),
         'family_full_workload_prerequisite_changed')
    selected, selected_raw = record(workload)
    fixed_digest(selected_raw, pre['workload_sha256'], 'family_prelaunch_workload_binding')
    F.validate_workload(selected)
    same(selected, F.construct_workload(source_root), 'family_independent_workload_reconstruction')
    task = F.load_task(source_root)
    evidence_roster(evidence, selected)
    installed, installed_raw = record(installation)
    fixed_digest(installed_raw, pre['installation_sha256'], 'family_prelaunch_installation_binding')
    _installed_receipt(venv, bundle, evidence, installed, pre, 'family_installation_changed_after_capture')
    for stage in ('installer', 'installcheck'):
        observed, _raw = record(evidence / (stage + '-sandbox.json'))
        D.verify_sandbox_observation(observed, stage)
        cleanup, _raw = record(evidence / (stage + '-cleanup.json'))
        D.validate_cleanup(cleanup, observed['unit'])
    tokenizer, generation_class = independent_tokenizer(bundle)
    generation = generation_class(**{**F.GENERATION, 'max_new_tokens': 32}).to_dict()
    binding = F.binding(pre_raw)
    workers, responses, prior_raws = [], [], {}
    pids, units = set(), set()
    prior_complete, first_started = 0, None
    for index in range(1, F.WORKER_COUNT + 1):
        occurrences = F.worker_occurrences(selected, index)
        tag = f'worker-{index:02d}'
        checkpoint, checkpoint_raw = record(evidence / (tag + '-input.json'))
        F.validate_worker_input(checkpoint, selected, index, binding)
        same(checkpoint, reconstruct_checkpoint(task, selected, index, prior_raws, binding),
             'family_checkpoint_not_actual_predecessors')
        ready, ready_raw = record(evidence / (tag + '-ready.json'))
        response_pairs = [record(evidence / f"{tag}-call-{row['ordinal']:03d}.json") for row in occurrences]
        observed, observed_raw = record(evidence / (tag + '-observation.json'))
        pid = validate_worker_observation(observed, binding, index, ready_raw,
            [raw for _value, raw in response_pairs], occurrences, checkpoint_raw)
        check(pid not in pids and observed['sandbox']['unit'] not in units, 'family_fresh_worker_identity_reused')
        pids.add(pid)
        units.add(observed['sandbox']['unit'])
        check(observed['started_ns'] > prior_complete, 'family_workers_overlap_or_reorder')
        prior_complete = observed['completed_ns']
        if first_started is None:
            first_started = observed['started_ns']
        check(prior_complete - first_started <= F.LIMITS['supervisor_seconds'] * 10**9,
              'family_capture_span_deadline')
        validate_ready(ready, binding, index, pid, occurrences, generation, C.digest(checkpoint_raw))
        for slot, (response, raw) in zip(occurrences, response_pairs):
            occurrence = reconstruct_occurrence(task, slot, prior_raws)
            rendered = tokenizer.apply_chat_template(occurrence['messages'], tokenize=False,
                                                       add_generation_prompt=True, tools=None)
            check(type(rendered) is str and 0 < len(rendered.encode('utf-8')) <= 262144,
                  'family_checker_rendered_prompt')
            tokenized = tokenizer(rendered, add_special_tokens=False, truncation=False, padding=False)
            ids = tokenized['input_ids']
            check(type(ids) is list and ids and all(integer(i, 0, D.VOCAB_SIZE - 1) for i in ids),
                  'family_checker_input_tokens')
            check(len(ids) + 32 <= F.LIMITS['selected_context_tokens'], 'family_checker_context_limit')
            if 'attention_mask' in tokenized:
                same(tokenized['attention_mask'], [1] * len(ids), 'family_checker_attention_mask')
            validate_response(response, occurrence, ids,
                lambda tokens: tokenizer.decode(tokens, skip_special_tokens=True,
                                                 clean_up_tokenization_spaces=False),
                generation, binding, index, pid)
            responses.append(response)
            if slot['kind'] == 'family':
                check(slot['input_id'] not in prior_raws, 'family_checker_duplicate_family_input')
                prior_raws[slot['input_id']] = raw
        workers.append({'worker_index': index, 'pid': pid, 'unit': observed['sandbox']['unit'],
                        'worker_input_sha256': C.digest(checkpoint_raw),
                        'ready_sha256': C.digest(ready_raw), 'observation_sha256': C.digest(observed_raw),
                        'response_sha256': [C.digest(raw) for _value, raw in response_pairs],
                        'load_elapsed_ns': observed['load_elapsed_ns'], 'started_ns': observed['started_ns'],
                        'stopped_ns': observed['stopped_ns'], 'completed_ns': observed['completed_ns'],
                        'calls': observed['calls'], 'resources': observed['resources']})
    check(len(responses) == F.TOTAL_CALLS and list(prior_raws) == task['cases']['execution_order'],
          'family_final_call_coverage')
    check(sum(row['parent'] is not None for row in responses) == 24, 'family_final_dependency_coverage')
    clock, clock_raw = record(evidence / 'acquisition-clock.json')
    validate_clock(clock, binding, pre['context'], first_started, prior_complete)
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    check_source_snapshot(evidence / 'source', pre['source_files'], expected_source_inventory_sha256)
    _installed_receipt(venv, bundle, evidence, installed, pre, 'family_installation_changed_during_check')
    evidence_roster(evidence, selected)
    return {'record_type': 'next_reference_family_capture_check_v0', 'scope': F.PROFILE['scope'],
            'context': pre['context'], 'prelaunch_sha256': expected_prelaunch_sha256,
            'source_inventory_sha256': expected_source_inventory_sha256, 'profile_sha256': F.PROFILE_SHA256,
            'preparation_anchor': F.PREPARATION_ANCHOR, 'full_workload_anchor': F.FULL_ANCHOR,
            'full_workload_receipt_sha256': pre['full_workload_receipt_sha256'],
            'installation_sha256': pre['installation_sha256'], 'workload_sha256': pre['workload_sha256'],
            'clock_sha256': C.digest(clock_raw), 'fresh_worker_count': F.WORKER_COUNT,
            'total_call_count': F.TOTAL_CALLS, 'family_call_count': 98, 'derived_call_count': 24,
            'warmup_call_count': 2, 'measured_call_count': 200, 'workers': workers,
            'installation_verified': True, 'model_loading_observed': True, 'inference_observed': True,
            'capture_completed': True, **F.STATE}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    native = sub.add_parser('verify-workload')
    for key in ('source-root', 'preparation-source-root', 'bundle', 'venv', 'prelaunch', 'workload',
                'installation', 'evidence-dir', 'output', 'expected-prelaunch-sha256',
                'expected-source-sha', 'expected-run-id', 'expected-source-inventory-sha256'):
        native.add_argument('--' + key, required=True)
    args = parser.parse_args(argv)
    try:
        result = verify_workload(Path(args.source_root), Path(args.preparation_source_root),
            Path(args.bundle), Path(args.venv), Path(args.prelaunch), Path(args.workload),
            Path(args.installation), Path(args.evidence_dir),
            expected_prelaunch_sha256=args.expected_prelaunch_sha256,
            expected_source_sha=args.expected_source_sha, expected_run_id=args.expected_run_id,
            expected_source_inventory_sha256=args.expected_source_inventory_sha256)
        D.write_result(Path(args.output), result,
            tuple(Path(value) for value in (args.venv, args.bundle, args.source_root, args.evidence_dir)))
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile,
            configparser.Error, csv.Error) as exc:
        code = str(exc) if isinstance(exc, (C.RuntimeInputError, D.C.RuntimeInputError)) else type(exc).__name__
        print('next_reference_family_check_failed: ' + code, file=sys.stderr)
        return 2
    print('next_reference_family_check_ok')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
