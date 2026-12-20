#!/usr/bin/env python3
"""Independently check 354 fresh, unscored Qwen workload occurrences.

Only structural contracts and existing independent byte/sandbox validators are
imported. No worker, supervisor or causal model is imported. Native checking
retokenizes the selected prompts and decodes every complete continuation inside
the byte-verified, isolated installation. There is no fixture mode in this CLI.
"""
from __future__ import annotations

import argparse
import base64
import configparser
import csv
import importlib.util
import os
from pathlib import Path
import re
import stat
import sys
import zipfile


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('full_checker_module_missing')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_full_contract_v0.py', '_next_full_checker_contract_v0')
D = sibling('check_next_reference_native_runtime_v0.py', '_next_full_independent_native_v0')
C = F.C
N = F.N
check = D.check
fields = D.fields
same = D.same
integer = D.integer
fixed_digest = D.fixed_digest
record = D.record
native_target = D.native_target
verify_installation = D.verify_installation
verify_bundle_bytes = D.verify_bundle_bytes
independent_tokenizer = D.independent_tokenizer
frozen_owner = D.frozen_owner

PREREQUISITE_FILES = {
    'host.json', 'preparation-check.json', 'original-runtime-check.json',
    'preparation.json', 'preparation.sha256', 'qualification-check.json',
    'workload.json', 'bootstrap.json', 'bootstrap-pip.log', 'pip-report.json',
    'pip-install.log', 'installation.json', 'prelaunch.json',
    'installer-sandbox.json', 'installer-cleanup.json',
    'installcheck-sandbox.json', 'installcheck-cleanup.json',
    'preparation-check.log', 'installer.log', 'installcheck.log', 'decodecheck.log',
}
OPTIONAL_DIAGNOSTICS = {'installer-stdout.txt', 'installcheck-stdout.txt'}
REPEAT_FIELDS = ('input_ids', 'new_token_ids', 'text', 'text_utf8_base64',
                 'stop_reason', 'effective_generation_before', 'effective_generation_after')


def closed_tree(root, required, optional=()):
    """Reject aliases, links, special files and any unselected file/directory."""
    root = C.no_symlink_path(root)
    check(root.is_dir(), 'full_evidence_directory')
    frozen_owner(root.lstat())
    check(not root.lstat().st_mode & 0o022, 'full_evidence_writable')
    required = set(required)
    allowed = required | set(optional)
    directories = {str(parent) for path in allowed for parent in Path(path).parents
                   if str(parent) != '.'}
    seen = set()
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                info = entry.stat(follow_symlinks=False)
                check(not stat.S_ISLNK(info.st_mode), 'full_evidence_symlink')
                frozen_owner(info)
                check(not info.st_mode & 0o022, 'full_evidence_writable')
                if stat.S_ISDIR(info.st_mode):
                    check(relative in directories, 'full_evidence_extra_directory')
                    pending.append(path)
                else:
                    check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                          'full_evidence_regular_single_link')
                    check(relative in allowed and relative not in seen, 'full_evidence_extra_file')
                    seen.add(relative)
    check(required <= seen, 'full_evidence_missing_file')


def check_source_snapshot(source_root, rows, expected_digest):
    F.validate_source_rows(rows)
    closed_tree(source_root, F.SOURCE_PATHS)
    actual = [{'path': row['path'], **C.hash_file(source_root / row['path'],
                                               max_bytes=C.MAX_SOURCE_BYTES)}
              for row in rows]
    same(actual, rows, 'full_source_bytes')
    fixed_digest(C.encode(actual), expected_digest, 'full_source_external_anchor')


def evidence_roster(evidence, workload):
    required = PREREQUISITE_FILES | {'source/' + path for path in F.SOURCE_PATHS}
    for worker in workload['workers']:
        tag = f"worker-{worker['worker_index']:02d}"
        required.update({tag + '.log', tag + '-ready.json', tag + '-observation.json'})
        required.update(f'{tag}-call-{ordinal:03d}.json'
                        for ordinal in range(worker['first_ordinal'], worker['last_ordinal'] + 1))
    closed_tree(evidence, required, OPTIONAL_DIAGNOSTICS)


def validate_ready(value, binding, index, pid, occurrences, generations):
    fields(value, 'record_type binding worker_index pid occurrence_ids runtime model tokenizer '
                  'effective_generation scored', 'full_ready_fields')
    check(value['record_type'] == 'next_reference_full_ready_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'full_ready_occurrence')
    same(value['binding'], binding, 'full_ready_binding')
    same(value['occurrence_ids'], [row['occurrence_id'] for row in occurrences],
         'full_ready_membership')
    same(value['runtime'], D.EXPECTED_RUNTIME, 'full_ready_runtime')
    same(value['model'], D.EXPECTED_MODEL, 'full_ready_model')
    same(value['tokenizer'], D.EXPECTED_TOKENIZER, 'full_ready_tokenizer')
    same(value['effective_generation'], generations, 'full_ready_generation')


def validate_response(value, occurrence, expected_input, decode, generation, binding, index, pid):
    fields(value, 'record_type binding worker_index pid ordinal occurrence_id input_id component '
                  'repeat_index request_sha256 messages_sha256 max_new_tokens input_ids new_token_ids '
                  'text text_utf8_base64 stop_reason effective_generation_before '
                  'effective_generation_after scored', 'full_response_fields')
    check(value['record_type'] == 'next_reference_full_response_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'full_response_occurrence')
    same(value['binding'], binding, 'full_response_binding')
    identity = ('ordinal', 'occurrence_id', 'input_id', 'component', 'repeat_index',
                'request_sha256', 'messages_sha256', 'max_new_tokens')
    same({key: value[key] for key in identity}, {key: occurrence[key] for key in identity},
         'full_response_request')
    for name, maximum in (('input_ids', F.LIMITS['selected_context_tokens']),
                          ('new_token_ids', occurrence['max_new_tokens'])):
        ids = value[name]
        check(type(ids) is list and 1 <= len(ids) <= maximum
              and all(integer(token, 0, D.VOCAB_SIZE - 1) for token in ids),
              'full_invalid_token_inventory')
    same(value['input_ids'], expected_input, 'full_input_tokens_changed')
    check(len(expected_input) + occurrence['max_new_tokens'] <= F.LIMITS['selected_context_tokens'],
          'full_context_limit_exceeded')
    ids = value['new_token_ids']
    stops = {151645, 151643}
    if ids[-1] in stops:
        check(not any(token in stops for token in ids[:-1]) and value['stop_reason'] == 'eos',
              'full_eos_record_mismatch')
    else:
        check(len(ids) == occurrence['max_new_tokens'] and not any(token in stops for token in ids)
              and value['stop_reason'] == 'token_limit', 'full_incomplete_generation')
    check(type(value['text']) is str, 'full_response_text_type')
    check(value['text_utf8_base64'] == base64.b64encode(value['text'].encode('utf-8')).decode('ascii'),
          'full_original_text_bytes')
    check(decode(ids) == value['text'], 'full_independent_decoding_mismatch')
    same(value['effective_generation_before'], generation, 'full_effective_generation_before')
    same(value['effective_generation_after'], generation, 'full_effective_generation_changed')


def validate_worker_observation(value, binding, index, ready_raw, response_raws, occurrences):
    fields(value, 'record_type binding worker_index pid sandbox load_elapsed_ns started_ns ready_ns '
                  'stopped_ns completed_ns calls ready_sha256 resources cleanup worker_exit_code '
                  'stdout_tail_empty', 'full_worker_observation_fields')
    check(value['record_type'] == 'next_reference_full_worker_observation_v0'
          and integer(value['worker_index'], 1, F.WORKER_COUNT) and value['worker_index'] == index,
          'full_worker_observation_identity')
    same(value['binding'], binding, 'full_worker_observation_binding')
    check(type(value['worker_exit_code']) is int and value['worker_exit_code'] == 0,
          'full_worker_exit_failure')
    check(value['stdout_tail_empty'] is True, 'full_worker_extra_stdout')
    D.verify_sandbox_observation(value['sandbox'], 'captureworker')
    check(integer(value['pid'], 1) and value['pid'] == value['sandbox']['pid'],
          'full_observation_pid')
    # The unchanged service harness rounds its remaining prospective deadline
    # down to whole seconds (normally 899 here). Its independent validator also
    # requires the observed RuntimeMaxUSec to equal that actual service bound.
    check(integer(value['sandbox']['capture_runtime_seconds'], 1, F.LIMITS['worker_service_seconds']),
          'full_worker_service_limit')
    for key in ('started_ns', 'ready_ns', 'stopped_ns', 'completed_ns'):
        check(integer(value[key], 1), 'full_worker_clock')
    check(value['started_ns'] < value['ready_ns'] < value['stopped_ns'] <= value['completed_ns'],
          'full_worker_clock')
    check(integer(value['load_elapsed_ns'], 1, F.LIMITS['model_load_seconds'] * 10**9)
          and value['load_elapsed_ns'] == value['ready_ns'] - value['started_ns'],
          'full_model_load_deadline')
    check(value['stopped_ns'] - value['started_ns'] <= F.LIMITS['worker_service_seconds'] * 10**9,
          'full_worker_service_deadline')
    fixed_digest(ready_raw, value['ready_sha256'], 'full_ready_observation_binding')
    calls = value['calls']
    check(type(calls) is list and len(calls) == len(occurrences) == len(response_raws),
          'full_observed_call_count')
    prior = value['ready_ns']
    for call, raw, occurrence in zip(calls, response_raws, occurrences):
        fields(call, 'ordinal occurrence_id authorization_ns completed_ns elapsed_ns response_sha256',
               'full_call_observation_fields')
        same({key: call[key] for key in ('ordinal', 'occurrence_id')},
             {key: occurrence[key] for key in ('ordinal', 'occurrence_id')}, 'full_observed_call_order')
        check(integer(call['authorization_ns'], 1) and integer(call['completed_ns'], 1)
              and prior < call['authorization_ns'] < call['completed_ns'] < value['stopped_ns'],
              'full_external_call_clock')
        check(integer(call['elapsed_ns'], 1,
                      F.LIMITS['call_seconds'][occurrence['component']] * 10**9)
              and call['elapsed_ns'] == call['completed_ns'] - call['authorization_ns'],
              'full_external_call_deadline')
        fixed_digest(raw, call['response_sha256'], 'full_response_observation_binding')
        prior = call['completed_ns']
    D.validate_resources(value['resources'])
    D.validate_cleanup(value['cleanup'], value['sandbox']['unit'])
    return value['pid']


def _installed_receipt(venv, bundle, evidence, installed, pre, code):
    actual = verify_installation(venv, bundle, evidence / 'bootstrap.json', evidence / 'pip-report.json',
                                expected_bootstrap_sha256=installed.get('bootstrap_inventory_sha256'),
                                expected_pip_report_sha256=installed.get('pip_report_sha256'))
    same(actual, installed, code)
    fixed_digest(C.encode(actual['inventory']), pre['environment_inventory_sha256'],
                 'full_environment_inventory_binding')


def verify_workload(source_root, preparation_source_root, bundle, venv, prelaunch, workload,
                    installation, evidence_dir, *, expected_prelaunch_sha256,
                    expected_source_sha, expected_run_id, expected_source_inventory_sha256):
    native_target()
    source_root = C.no_symlink_path(source_root)
    bundle = C.no_symlink_path(bundle)
    venv = C.no_symlink_path(venv)
    evidence = C.no_symlink_path(evidence_dir)
    check(sys.flags.isolated and sys.prefix != sys.base_prefix
          and Path(sys.prefix).resolve() == venv.resolve(), 'full_checker_not_in_verified_venv')
    check(C.no_symlink_path(preparation_source_root) == bundle / 'source',
          'full_preparation_source_location')
    for path, name in ((prelaunch, 'prelaunch.json'), (workload, 'workload.json'),
                       (installation, 'installation.json')):
        check(C.no_symlink_path(path) == evidence / name, 'full_evidence_input_location')
    pre, pre_raw = record(prelaunch)
    fixed_digest(pre_raw, expected_prelaunch_sha256, 'full_prelaunch_external_anchor')
    F.validate_prelaunch(pre)
    check(type(expected_source_sha) is str and re.fullmatch(r'[a-f0-9]{40}', expected_source_sha)
          and pre['context']['source_commit'] == pre['context']['workflow_sha'] == expected_source_sha,
          'full_source_commit_anchor')
    check(type(expected_run_id) is str and re.fullmatch(r'[1-9][0-9]*', expected_run_id)
          and pre['context']['run_id'] == expected_run_id, 'full_run_anchor')
    F.load_profile(source_root)
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    check_source_snapshot(evidence / 'source', pre['source_files'], expected_source_inventory_sha256)
    verify_bundle_bytes(bundle)
    D.verify_preparation_receipt(evidence / 'preparation-check.json', pre['preparation_receipt_sha256'])
    qualification, qualification_raw = record(evidence / 'qualification-check.json')
    fixed_digest(qualification_raw, pre['qualification_receipt_sha256'],
                 'full_qualification_receipt_binding')
    same(qualification, F.verify_qualification_archive(source_root / F.QUALIFICATION_ARCHIVE_PATH),
         'full_qualification_prerequisite_changed')
    selected, selected_raw = record(workload)
    fixed_digest(selected_raw, pre['workload_sha256'], 'full_prelaunch_workload_binding')
    F.validate_workload(selected)
    same(selected, F.construct_workload(preparation_source_root), 'full_independent_workload_reconstruction')
    evidence_roster(evidence, selected)
    installed, installed_raw = record(installation)
    fixed_digest(installed_raw, pre['installation_sha256'], 'full_prelaunch_installation_binding')
    _installed_receipt(venv, bundle, evidence, installed, pre, 'full_installation_changed_after_workload')
    for stage in ('installer', 'installcheck'):
        observed, _raw = record(evidence / (stage + '-sandbox.json'))
        D.verify_sandbox_observation(observed, stage)
        cleanup, _raw = record(evidence / (stage + '-cleanup.json'))
        D.validate_cleanup(cleanup, observed['unit'])
    tokenizer, generation_class = independent_tokenizer(bundle)
    tokens = {}
    generations = {}
    # Deduplicate only exact selected request bytes. All 354 occurrences still
    # receive an independent token comparison and full continuation decoding.
    token_cache = {}
    for occurrence in selected['occurrences']:
        ident = occurrence['occurrence_id']
        generation = generation_class(**{**N.GENERATION, 'max_new_tokens': occurrence['max_new_tokens']})
        generations[ident] = generation.to_dict()
        cache_key = C.encode(occurrence['messages'])
        if cache_key not in token_cache:
            rendered = tokenizer.apply_chat_template(occurrence['messages'], tokenize=False,
                                                       add_generation_prompt=True, tools=None)
            tokenized = tokenizer(rendered, add_special_tokens=False, truncation=False, padding=False)
            ids = tokenized['input_ids']
            check(type(ids) is list and ids and all(integer(i, 0, D.VOCAB_SIZE - 1) for i in ids),
                  'full_checker_input_tokens')
            token_cache[cache_key] = ids
        ids = token_cache[cache_key]
        check(len(ids) + occurrence['max_new_tokens'] <= F.LIMITS['selected_context_tokens'],
              'full_checker_context_limit')
        tokens[ident] = ids
    binding = F.binding(pre_raw)
    workers = []
    responses = []
    pids = set()
    units = set()
    prior_complete = 0
    first_started = None
    for index in range(1, F.WORKER_COUNT + 1):
        occurrences = [row for row in selected['occurrences'] if row['worker_index'] == index]
        tag = f'worker-{index:02d}'
        ready, ready_raw = record(evidence / (tag + '-ready.json'))
        response_pairs = [record(evidence / f"{tag}-call-{row['ordinal']:03d}.json")
                          for row in occurrences]
        observed, observed_raw = record(evidence / (tag + '-observation.json'))
        pid = validate_worker_observation(observed, binding, index, ready_raw,
                                          [raw for _value, raw in response_pairs], occurrences)
        check(pid not in pids and observed['sandbox']['unit'] not in units,
              'full_fresh_worker_identity_reused')
        pids.add(pid)
        units.add(observed['sandbox']['unit'])
        check(observed['started_ns'] > prior_complete, 'full_workers_overlap_or_reorder')
        prior_complete = observed['completed_ns']
        if first_started is None:
            first_started = observed['started_ns']
        check(prior_complete - first_started <= F.LIMITS['supervisor_seconds'] * 10**9,
              'full_workload_span_deadline')
        worker_generations = {row['occurrence_id']: generations[row['occurrence_id']]
                              for row in occurrences}
        validate_ready(ready, binding, index, pid, occurrences, worker_generations)
        for occurrence, (response, _raw) in zip(occurrences, response_pairs):
            ident = occurrence['occurrence_id']
            validate_response(response, occurrence, tokens[ident],
                              lambda ids: tokenizer.decode(ids, skip_special_tokens=True,
                                                           clean_up_tokenization_spaces=False),
                              generations[ident], binding, index, pid)
            responses.append(response)
        workers.append({'worker_index': index, 'pid': pid, 'unit': observed['sandbox']['unit'],
                        'ready_sha256': C.digest(ready_raw), 'observation_sha256': C.digest(observed_raw),
                        'response_sha256': [C.digest(raw) for _value, raw in response_pairs],
                        'load_elapsed_ns': observed['load_elapsed_ns'], 'started_ns': observed['started_ns'],
                        'stopped_ns': observed['stopped_ns'], 'completed_ns': observed['completed_ns'],
                        'calls': observed['calls'], 'resources': observed['resources']})
    check(len(responses) == F.TOTAL_CALLS, 'full_final_call_count')
    repeatability = []
    for offset in range(0, 150, 3):
        group = responses[offset:offset + 3]
        compared = [C.encode({key: item[key] for key in REPEAT_FIELDS}) for item in group]
        repeatability.append({'input_id': group[0]['input_id'],
                              'occurrence_ids': [item['occurrence_id'] for item in group],
                              'observed_agreement': compared[0] == compared[1] == compared[2]})
    # Repeatability is deliberately observational. All selected responses remain
    # present even if a group's complete outputs differ across its fresh calls.
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    check_source_snapshot(evidence / 'source', pre['source_files'], expected_source_inventory_sha256)
    _installed_receipt(venv, bundle, evidence, installed, pre, 'full_installation_changed_during_check')
    evidence_roster(evidence, selected)
    return {'record_type': 'next_reference_full_workload_check_v0', 'scope': F.PROFILE['scope'],
            'context': pre['context'], 'prelaunch_sha256': expected_prelaunch_sha256,
            'source_inventory_sha256': expected_source_inventory_sha256, 'profile_sha256': F.PROFILE_SHA256,
            'preparation_anchor': F.PREPARATION_ANCHOR, 'qualification_anchor': F.QUALIFICATION_ANCHOR,
            'qualification_receipt_sha256': pre['qualification_receipt_sha256'],
            'installation_sha256': pre['installation_sha256'], 'workload_sha256': pre['workload_sha256'],
            'fresh_worker_count': F.WORKER_COUNT, 'unique_input_count': 254,
            'unscored_call_count': F.TOTAL_CALLS, 'scored_call_count': 0,
            'q2_unique_input_count': 50, 'q2_call_count': 150, 'q3_call_count': 204,
            'q2_repeatability': repeatability,
            'observed_q2_repeatability': all(row['observed_agreement'] for row in repeatability),
            'workers': workers, 'installation_verified': True, 'model_loading_observed': True,
            'inference_observed': True, 'full_workload_completed': True, **F.STATE}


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
                                 Path(args.bundle), Path(args.venv), Path(args.prelaunch),
                                 Path(args.workload), Path(args.installation), Path(args.evidence_dir),
                                 expected_prelaunch_sha256=args.expected_prelaunch_sha256,
                                 expected_source_sha=args.expected_source_sha,
                                 expected_run_id=args.expected_run_id,
                                 expected_source_inventory_sha256=args.expected_source_inventory_sha256)
        D.write_result(Path(args.output), result,
                       tuple(Path(value) for value in (args.venv, args.bundle, args.source_root,
                                                       args.evidence_dir)))
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile,
            configparser.Error, csv.Error) as exc:
        code = str(exc) if isinstance(exc, (C.RuntimeInputError, D.C.RuntimeInputError)) else type(exc).__name__
        print('next_reference_full_check_failed: ' + code, file=sys.stderr)
        return 2
    print('next_reference_full_check_ok')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
