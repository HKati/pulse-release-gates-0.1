#!/usr/bin/env python3
"""Verify the fixed original Qwen family/Q4 archive and its recorded metrics.

This is an offline review of preserved bytes. The independent metric checker
reconstructs the existing reports without calling their producers. Recorded
installation, tokenizer, decoding and containment observations are checked for
consistency; the excluded native environment is not restored or reverified.
Negative metric outcomes are valid evidence and confer no release authority.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter
import copy
import importlib.util
import io
from pathlib import Path
import stat
import sys
import tempfile
import urllib.parse
import zipfile


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('family_archive_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_family_contract_v0.py', '_family_archive_contract_v0')
K = sibling('check_next_reference_family_capture_v0.py', '_family_archive_capture_checker_v0')
M = sibling('next_reference_family_metrics_v0.py', '_family_archive_metrics_checker_v0')
C, D = F.C, K.D
ROOT = Path(__file__).resolve().parents[1]
FAMILY_ARCHIVE_PATH = ('PULSE_safe_pack_v0/examples/next_reference_family_v0/'
                       'family-acquisition-51045287530-1.zip')
FAMILY_ANCHOR = {
    'repository': 'HKati/pulse-release-gates-0.1',
    'run_id': '51045287530', 'run_attempt': '1',
    'source_commit': '190e4368a8fab42aab6b68be07b3982c9355dceb',
    'workflow_path': '.github/workflows/next_reference_family_acquisition_v0.yml',
    'job_id': 157603405858, 'artifact_id': 17541224065,
    'artifact_name': 'next-reference-family-acquisition-51045287530-1',
    'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
    'event_name': 'workflow_dispatch', 'conclusion': 'success',
    'archive_size_bytes': 7099648,
    'archive_sha256': '613a48731e4dc142fb8f0064f289d779b0a1ed6cab0c251ffa5d29348a9a6652',
    'family_acquisition_sha256': '23e03defaafa5ce47bde1df9924a87b35b50987fa7c6eb302a185aa354b09a6a',
    'prelaunch_sha256': 'ce1d7713458cbde7adc285fc96a76083acc931a7d33773cbb0e3ff0b7f74fded',
    'family_check_sha256': 'bae0308a92b7c6e88e6d86acc28e50629d0058581a9ce6f0634805a59164614c',
    'metrics_check_sha256': 'ffe0ac0d75be689f0157ee0369cc8bb95f235c14497f5a522316270ae3511b5d',
    'source_inventory_sha256': '05a4c56511b4af831f0f1735b8d442d05e944c270b6bb2a5ff1c9c8fcd32c1d6',
}
# Only this outer artifact exceeds the unchanged generic source/member bound.
MAX_ARCHIVE_BYTES = 7099648
MAX_EXPANDED_BYTES = 16 * 1024 * 1024
MEMBER_COUNT, EVIDENCE_COUNT, SOURCE_COUNT = 346, 345, 77
NON_AUTHORITY = {'capture_authorized': False, 'metric_result': None,
                 'release_applicability': 'UNESTABLISHED',
                 'production_gate_eligible': False, 'authority_effect': 'none'}


def record(payloads, name):
    C.require(name in payloads and type(payloads[name]) is bytes,
              'family_archive_record_missing')
    raw = payloads[name]
    value = C.strict_json(raw)
    canonical = M.encode_record(name, value) if name in M.FINAL_OUTPUT_FILES else C.encode(value)
    C.require(raw == canonical, 'family_archive_record_noncanonical')
    return value, raw


def _read_archive(raw):
    """Bound the original ZIP before materializing any preserved member."""
    C.require(type(raw) is bytes and 0 < len(raw) <= MAX_ARCHIVE_BYTES,
              'family_archive_size')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            C.require(len(members) == len({row.filename for row in members}) == MEMBER_COUNT,
                      'family_archive_roster')
            payloads, total = {}, 0
            for item in members:
                C.relative_path(item.filename)
                C.require(not item.is_dir() and not item.flag_bits & 1
                          and stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG)
                          and 0 <= item.file_size <= C.MAX_SOURCE_BYTES,
                          'family_archive_member')
                total += item.file_size
                C.require(total <= MAX_EXPANDED_BYTES, 'family_archive_expansion')
                with archive.open(item) as stream:
                    body = stream.read(C.MAX_SOURCE_BYTES + 1)
                C.require(len(body) == item.file_size, 'family_archive_member_size')
                payloads[item.filename] = body
            return payloads
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError) as exc:
        raise C.RuntimeInputError('family_archive_invalid') from exc


def _inventory(payloads, report):
    C.require(type(payloads) is dict and len(payloads) == MEMBER_COUNT,
              'family_archive_inventory')
    rows = report['evidence']
    C.require(type(rows) is list and len(rows) == EVIDENCE_COUNT and
              [row.get('path') for row in rows if type(row) is dict] ==
              sorted(set(payloads) - {'family-acquisition.json'}), 'family_archive_inventory')
    total = 0
    for row in rows:
        F.fields(row, 'path size_bytes sha256', 'family_archive_inventory_row')
        C.relative_path(row['path'])
        body = payloads[row['path']]
        C.require(type(body) is bytes and type(row['size_bytes']) is int
                  and 0 <= len(body) == row['size_bytes'] <= C.MAX_SOURCE_BYTES
                  and C.digest(body) == row['sha256'], 'family_archive_inventory_bytes')
        total += len(body)
    C.require(total + len(payloads['family-acquisition.json']) <= MAX_EXPANDED_BYTES,
              'family_archive_expansion')


def _source_bindings(payloads, pre, source_root):
    """Bind both selected resources and the sibling implementations we execute."""
    F.validate_source_rows(pre['source_files'])
    C.require(len(pre['source_files']) == SOURCE_COUNT and
              C.digest(C.encode(pre['source_files'])) == FAMILY_ANCHOR['source_inventory_sha256'],
              'family_archive_source_inventory')
    C.require(sorted(name for name in payloads if name.startswith('source/')) ==
              ['source/' + row['path'] for row in pre['source_files']],
              'family_archive_source_roster')
    roots = {C.no_symlink_path(source_root), C.no_symlink_path(ROOT)}
    for root in roots:
        C.require(root.is_dir(), 'family_archive_source_directory')
        for row in pre['source_files']:
            body = payloads['source/' + row['path']]
            C.require(len(body) == row['size_bytes'] and C.digest(body) == row['sha256']
                      and C.read_file(root / row['path']) == body, 'family_archive_source_bytes')


def _review_context(pre, report, checked):
    F.validate_prelaunch(pre)
    for value in (report, checked):
        F.same(value['context'], pre['context'], 'family_archive_context_binding')
        for key in ('repository', 'source_commit', 'run_id', 'run_attempt', 'workflow_path',
                    'actor', 'triggering_actor', 'ref', 'event_name'):
            F.same(value['context'][key], FAMILY_ANCHOR[key], 'family_archive_context')
        F.same(value['preparation_anchor'], F.PREPARATION_ANCHOR, 'family_archive_preparation_anchor')
        F.same(value['full_workload_anchor'], F.FULL_ANCHOR, 'family_archive_full_workload_anchor')
        C.require(value['profile_sha256'] == F.PROFILE_SHA256, 'family_archive_profile_binding')
        for key, expected in F.STATE.items():
            F.same(value[key], expected, 'family_archive_authority')
    C.require(report['record_type'] == 'next_reference_family_acquisition_v0'
              and report['status'] == 'completed_for_family_q4_acquisition'
              and all(report[key] is True for key in
                      ('acquisition_completed', 'capture_completed', 'metrics_verified'))
              and report['error_code'] is None and report['last_stage'] == 'complete'
              and report['truncated_diagnostics'] == [], 'family_archive_completion')
    F.same(report['execution_scope'], F.PROFILE['scope'], 'family_archive_scope')
    F.same(report['limits'], F.LIMITS, 'family_archive_limits')
    F.same(report['limitations'], F.PROFILE['limitations'], 'family_archive_limitations')
    counts = {'expected_worker_count': 7, 'attempted_worker_count': 7,
              'completed_worker_count': 7, 'last_worker_index': 7,
              'expected_call_count': 202, 'observed_response_count': 202,
              'go_authorization_count': 202, 'expected_family_occurrence_count': 98,
              'expected_measured_call_count': 200, 'expected_warmup_call_count': 2}
    for key, expected in counts.items():
        F.same(report[key], expected, 'family_archive_population')
    C.require(checked['record_type'] == 'next_reference_family_capture_check_v0'
              and all(checked[key] is True for key in ('capture_completed', 'installation_verified',
                       'inference_observed', 'model_loading_observed')), 'family_archive_capture_scope')
    F.same(checked['scope'], F.PROFILE['scope'], 'family_archive_scope')
    for key, expected in {'fresh_worker_count': 7, 'total_call_count': 202,
                          'family_call_count': 98, 'derived_call_count': 24,
                          'warmup_call_count': 2, 'measured_call_count': 200}.items():
        F.same(checked[key], expected, 'family_archive_population')
    for key in ('workload_sha256', 'installation_sha256', 'full_workload_receipt_sha256'):
        F.same(checked[key], pre[key], 'family_archive_capture_binding')
    C.require(checked['prelaunch_sha256'] == FAMILY_ANCHOR['prelaunch_sha256']
              and checked['source_inventory_sha256'] == FAMILY_ANCHOR['source_inventory_sha256'],
              'family_archive_capture_binding')


def _review_runtime(payloads, pre):
    """Review recorded receipt relationships; do not inspect an installed venv."""
    preparation, preparation_raw = record(payloads, 'preparation.json')
    metadata, metadata_raw = record(payloads, 'preparation-check.json')
    original, _ = record(payloads, 'original-runtime-check.json')
    installed, installed_raw = record(payloads, 'installation.json')
    _bootstrap, bootstrap_raw = record(payloads, 'bootstrap.json')
    anchor = F.PREPARATION_ANCHOR
    C.require(C.digest(preparation_raw) == anchor['preparation_sha256'] and
              payloads['preparation.sha256'] ==
              (anchor['preparation_sha256'] + '  bundle/preparation.json\n').encode('ascii'),
              'family_archive_preparation_binding')
    C.require(C.digest(metadata_raw) == pre['preparation_receipt_sha256'] and
              C.digest(installed_raw) == pre['installation_sha256'], 'family_archive_runtime_binding')
    C.validate_context(preparation['context'], anchor['source_commit'], anchor['run_id'])
    for value in (metadata, original):
        C.require(value['record_type'] == 'next_reference_runtime_check_v0'
                  and value['preparation_sha256'] == anchor['preparation_sha256']
                  and value['selection_sha256'] == C.PROFILE_SHA256
                  and value['input_selection_sha256'] == C.INPUT_SHA256
                  and value['source_commit_bound'] is True
                  and value['full_wheel_sha256_verified'] is True,
                  'family_archive_runtime_identity')
        F.same(value['context'], preparation['context'], 'family_archive_runtime_context')
        F.same(value['target'], preparation['target'], 'family_archive_runtime_target')
        F.same(value['state'], C.STATE, 'family_archive_runtime_authority')
    F.same(preparation['state'], C.STATE, 'family_archive_preparation_authority')
    C.require(preparation['selection_sha256'] == C.PROFILE_SHA256
              and preparation['input_selection_sha256'] == C.INPUT_SHA256,
              'family_archive_preparation_selection')
    C.require(original['check_mode'] == 'native_dependency_resolution'
              and original['native_dependency_resolution_checked'] is True
              and type(original['native_dependency_resolution']) is dict,
              'family_archive_original_runtime_scope')
    normalized = copy.deepcopy(original)
    normalized.update(check_mode='metadata_only', native_dependency_resolution_checked=False,
                      native_dependency_resolution=None)
    F.same(metadata, normalized, 'family_archive_runtime_check_relation')
    C.require(installed['record_type'] == 'next_reference_native_installation_check_v0'
              and installed['preparation_sha256'] == anchor['preparation_sha256']
              and installed['runtime_input_selection_sha256'] == C.PROFILE_SHA256
              and installed['authority_effect'] == 'none'
              and installed['production_gate_eligible'] is False,
              'family_archive_installation_identity')
    C.require(installed['bootstrap_inventory_sha256'] == C.digest(bootstrap_raw)
              and installed['pip_report_sha256'] == C.digest(payloads['pip-report.json'])
              and pre['environment_inventory_sha256'] == C.digest(C.encode(installed['inventory'])),
              'family_archive_installation_binding')
    # This validates recorded inventory structure, not the omitted file bytes.
    D.frozen_bootstrap_inventory(bootstrap_raw)
    inventory = D.frozen_bootstrap_inventory(C.encode(installed['inventory']))
    C.require([row['path'] for row in installed['inventory']] == sorted(inventory),
              'family_archive_installation_inventory')
    resolution = original['native_dependency_resolution']
    C.require(resolution['record_type'] == 'next_reference_native_dependency_resolution_v0'
              and all(resolution[key] is True for key in ('dry_run', 'hashes_required', 'offline'))
              and all(resolution[key] is False for key in ('installation_performed', 'model_loaded',
                      'inference_executed', 'native_runtime_qualified', 'production_gate_eligible'))
              and resolution['authority_effect'] == 'none', 'family_archive_resolution_scope')
    wheels = {D.normalized(row['distribution']): row for row in resolution['wheels']}
    C.require(type(resolution['wheel_count']) is int and
              len(wheels) == len(resolution['wheels']) == resolution['wheel_count'] == 30,
              'family_archive_wheel_roster')
    wheel_rows = [row for row in preparation['files'] if row['path'].endswith('.whl')]
    wheel_files = {Path(row['path']).name: row for row in wheel_rows}
    C.require(len(wheel_files) == len(wheel_rows) == len(wheels)
              and set(wheel_files) == {row['filename'] for row in wheels.values()},
              'family_archive_prepared_wheel_roster')
    # pip output has its own original formatting; bind and parse its raw bytes.
    pip = C.strict_json(payloads['pip-report.json'])
    C.require(type(pip) is dict and pip['version'] == '1' and type(pip['install']) is list,
              'family_archive_pip_report')
    downloads = {}
    for item in pip['install']:
        name = D.normalized(item['metadata']['name'])
        C.require(name in wheels and name not in downloads, 'family_archive_pip_roster')
        wheel = wheels[name]
        prepared_wheel = wheel_files[wheel['filename']]
        C.relative_path(prepared_wheel['path'])
        selected_parts = Path(prepared_wheel['path']).parts
        C.require(prepared_wheel['sha256'] == wheel['sha256'],
                  'family_archive_prepared_wheel_binding')
        download = item['download_info']
        url = urllib.parse.urlsplit(download['url'])
        path = Path(urllib.parse.unquote(url.path))
        C.require(url.scheme == 'file' and not url.netloc and not url.query and not url.fragment
                  and path.is_absolute() and '..' not in path.parts
                  and path.parts[-len(selected_parts):] == selected_parts
                  and item['metadata']['version'] == wheel['version']
                  and item.get('is_yanked', False) is False,
                  'family_archive_pip_selection')
        F.same(download['archive_info']['hashes'], {'sha256': wheel['sha256']},
               'family_archive_pip_wheel_binding')
        downloads[name] = wheel['version']
    versions = {name: row['version'] for name, row in wheels.items()}
    F.same(downloads, versions, 'family_archive_pip_roster')
    F.same({name: row['version'] for name, row in installed['distributions'].items()}, versions,
           'family_archive_installed_distributions')
    return {'recorded_installed_inventory_count': len(inventory),
            'recorded_distribution_count': len(versions)}


def _recorded_response(response, occurrence, generation, binding, index, pid):
    """Check preserved token/text structure without retokenizing or decoding."""
    F.fields(response, F.RESPONSE_FIELDS, 'family_archive_response_fields')
    C.require(response['record_type'] == 'next_reference_family_response_v0'
              and type(response['worker_index']) is int and response['worker_index'] == index
              and type(response['pid']) is int and response['pid'] == pid
              and response['scored'] is False, 'family_archive_response_identity')
    F.same(response['binding'], binding, 'family_archive_response_binding')
    F.same({key: response[key] for key in K.IDENTITY_FIELDS},
           {key: occurrence[key] for key in K.IDENTITY_FIELDS}, 'family_archive_response_request')
    F.same(response['parent'], occurrence['parent'], 'family_archive_response_parent')
    F.same(response['prompt_utf8'], occurrence['messages'][1]['content'],
           'family_archive_response_prompt')
    for key, maximum in (('input_ids', F.LIMITS['selected_context_tokens'] - 32), ('new_token_ids', 32)):
        ids = response[key]
        C.require(type(ids) is list and 1 <= len(ids) <= maximum
                  and all(type(value) is int and 0 <= value < D.VOCAB_SIZE for value in ids),
                  'family_archive_token_inventory')
    ids, stops = response['new_token_ids'], {151645, 151643}
    C.require(not any(value in stops for value in ids[:-1]), 'family_archive_generation_stop')
    C.require((ids[-1] in stops and response['stop_reason'] == 'eos')
              or (ids[-1] not in stops and len(ids) == 32 and response['stop_reason'] == 'token_limit'),
              'family_archive_generation_stop')
    text = response['text']
    C.require(type(text) is str and len(text.encode('utf-8')) <= 8192
              and response['text_utf8_base64'] == base64.b64encode(text.encode('utf-8')).decode('ascii'),
              'family_archive_original_text')
    for key in ('effective_generation_before', 'effective_generation_after'):
        F.same(response[key], generation, 'family_archive_recorded_generation')


def _review_capture(payloads, pre, report, checked, source_root):
    """Reconstruct recorded lifecycle, response identity and actual-parent edges."""
    workload, workload_raw = record(payloads, 'workload.json')
    C.require(C.digest(workload_raw) == pre['workload_sha256'], 'family_archive_workload_binding')
    F.validate_workload(workload)
    F.same(workload, F.construct_workload(source_root), 'family_archive_workload_reconstruction')
    required = (K.PREREQUISITE_FILES | K.OPTIONAL_DIAGNOSTICS | set(M.FINAL_OUTPUT_FILES) |
                {'family-acquisition.json', 'family-check.json', 'decodecheck-sandbox.json',
                 'decodecheck-cleanup.json', 'decodecheck-stdout.txt'} |
                {'metrics-execution/decodecheck' + suffix for suffix in
                 ('-sandbox.json', '-cleanup.json', '-stdout.txt', '.log')} |
                {'source/' + path for path in F.SOURCE_PATHS})
    for worker in workload['workers']:
        tag = f"worker-{worker['worker_index']:02d}"
        required.update(tag + suffix for suffix in ('.log', '-ready.json', '-input.json', '-observation.json'))
        required.update(f'{tag}-call-{ordinal:03d}.json'
                        for ordinal in range(worker['first_ordinal'], worker['last_ordinal'] + 1))
    C.require(set(payloads) == required, 'family_archive_evidence_roster')
    task, binding = F.load_task(source_root), F.binding(payloads['prelaunch.json'])
    clock, clock_raw = record(payloads, 'acquisition-clock.json')
    C.require(C.digest(clock_raw) == checked['clock_sha256'], 'family_archive_clock_binding')
    F.validate_clock(clock, pre['context'], binding)
    C.require(all(type(report[key]) is int and report[key] > 0
                  for key in ('phase_start_ns', 'phase_end_ns'))
              and report['phase_start_ns'] < clock['start_monotonic_ns']
              < clock['end_monotonic_ns'] < report['phase_end_ns']
              and report['phase_end_ns'] - report['phase_start_ns'] <= F.LIMITS['supervisor_seconds'] * 10**9,
              'family_archive_phase_clock')
    prior_raws, responses, observations, rebuilt = {}, [], [], []
    pids, units, prior, generation, transfers = set(), set(), clock['start_monotonic_ns'], None, 0
    for index in range(1, F.WORKER_COUNT + 1):
        tag = f'worker-{index:02d}'
        slots = F.worker_occurrences(workload, index)
        checkpoint, checkpoint_raw = record(payloads, tag + '-input.json')
        F.validate_worker_input(checkpoint, workload, index, binding)
        F.same(checkpoint, K.reconstruct_checkpoint(task, workload, index, prior_raws, binding),
               'family_archive_checkpoint_reconstruction')
        transfers += len(checkpoint['parents'])
        ready, ready_raw = record(payloads, tag + '-ready.json')
        observed, observed_raw = record(payloads, tag + '-observation.json')
        pairs = [record(payloads, f"{tag}-call-{slot['ordinal']:03d}.json") for slot in slots]
        pid = K.validate_worker_observation(observed, binding, index, ready_raw,
            [raw for _value, raw in pairs], slots, checkpoint_raw)
        C.require(pid not in pids and observed['sandbox']['unit'] not in units
                  and prior < observed['started_ns'] < observed['completed_ns'] < clock['end_monotonic_ns'],
                  'family_archive_worker_sequence')
        pids.add(pid); units.add(observed['sandbox']['unit']); prior = observed['completed_ns']
        selected_generation = ready['effective_generation']['32']
        C.require(type(selected_generation) is dict, 'family_archive_recorded_generation')
        for key, expected in {**F.GENERATION, 'max_new_tokens': 32}.items():
            F.same(selected_generation[key], expected, 'family_archive_selected_generation')
        if generation is None:
            generation = selected_generation
        K.validate_ready(ready, binding, index, pid, slots, generation, C.digest(checkpoint_raw))
        for slot, (response, raw) in zip(slots, pairs):
            occurrence = K.reconstruct_occurrence(task, slot, prior_raws)
            _recorded_response(response, occurrence, generation, binding, index, pid)
            responses.append(response)
            if slot['kind'] == 'family':
                C.require(slot['input_id'] not in prior_raws, 'family_archive_duplicate_family_input')
                prior_raws[slot['input_id']] = raw
        observations.append(observed)
        rebuilt.append({'worker_index': index, 'pid': pid, 'unit': observed['sandbox']['unit'],
                        'worker_input_sha256': C.digest(checkpoint_raw),
                        'ready_sha256': C.digest(ready_raw), 'observation_sha256': C.digest(observed_raw),
                        'response_sha256': [C.digest(raw) for _value, raw in pairs],
                        **{key: observed[key] for key in ('load_elapsed_ns', 'started_ns', 'stopped_ns',
                                                         'completed_ns', 'calls', 'resources')}})
    F.same(rebuilt, checked['workers'], 'family_archive_checker_projection')
    C.require(len(responses) == F.TOTAL_CALLS and list(prior_raws) == list(F.FAMILY_INPUT_IDS)
              and sum(row['parent'] is not None for row in responses) == 24,
              'family_archive_response_coverage')
    K.validate_clock(clock, binding, pre['context'], observations[0]['started_ns'], prior)
    for prefix, stage in (('', 'installer'), ('', 'installcheck'), ('', 'decodecheck'),
                          ('metrics-execution/', 'decodecheck')):
        sandbox, _ = record(payloads, prefix + stage + '-sandbox.json')
        cleanup, _ = record(payloads, prefix + stage + '-cleanup.json')
        D.verify_sandbox_observation(sandbox, stage)
        D.validate_cleanup(cleanup, sandbox['unit'])
    host, _ = record(payloads, 'host.json')
    F.same(host['context'], pre['context'], 'family_archive_host_context')
    C.require(host['python'] == pre['context']['python_version'] and host['authority_effect'] == 'none',
              'family_archive_host_scope')
    return {'cross_worker_parent_transfer_count': transfers,
            'response_stop_reasons': dict(sorted(Counter(row['stop_reason'] for row in responses).items())),
            'family_stop_reasons': dict(sorted(Counter(row['stop_reason'] for row in responses
                                                      if row['kind'] == 'family').items())),
            'maximum_worker_memory_peak_bytes': max(row['resources']['memory_peak_bytes']
                                                    for row in observations),
            'controller_phase_elapsed_ns': report['phase_end_ns'] - report['phase_start_ns']}


def _review(payloads, source_root):
    """Review admitted payload relationships; the public API also binds ZIP bytes."""
    source_root = C.no_symlink_path(source_root)
    report, report_raw = record(payloads, 'family-acquisition.json')
    C.require(C.digest(report_raw) == FAMILY_ANCHOR['family_acquisition_sha256'],
              'family_archive_terminal_binding')
    _inventory(payloads, report)
    pre, pre_raw = record(payloads, 'prelaunch.json')
    checked, check_raw = record(payloads, 'family-check.json')
    _metrics, metrics_raw = record(payloads, 'metrics-check.json')
    for raw, field in ((pre_raw, 'prelaunch_sha256'), (check_raw, 'family_check_sha256'),
                       (metrics_raw, 'metrics_check_sha256')):
        C.require(C.digest(raw) == FAMILY_ANCHOR[field], 'family_archive_record_anchor')
    # All executed source bytes are bound before task or metric reconstruction.
    _source_bindings(payloads, pre, source_root)
    _review_context(pre, report, checked)
    F.load_profile(source_root)
    runtime = _review_runtime(payloads, pre)
    prerequisite, prerequisite_raw = record(payloads, 'full-workload-check.json')
    C.require(C.digest(prerequisite_raw) == pre['full_workload_receipt_sha256'],
              'family_archive_full_workload_binding')
    F.same(prerequisite, F.verify_full_workload_archive(source_root / F.FULL_ARCHIVE_PATH),
           'family_archive_full_workload_reconstruction')
    capture = _review_capture(payloads, pre, report, checked, source_root)
    with tempfile.TemporaryDirectory(prefix='next-family-archive-') as temporary:
        evidence = C.no_symlink_path(temporary)
        for name, raw in payloads.items():
            target = evidence / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(raw)
        # This path imports the two existing checkers, never their producers.
        metrics = M.verify_metrics(source_root, evidence,
            expected_prelaunch_sha256=FAMILY_ANCHOR['prelaunch_sha256'],
            expected_check_sha256=FAMILY_ANCHOR['family_check_sha256'])
        C.require(M.encode_record('metrics-check.json', metrics) == metrics_raw,
                  'family_archive_metrics_reconstruction')
    _source_bindings(payloads, pre, source_root)
    family, _ = record(payloads, 'family-model-report.json')
    q4, _ = record(payloads, 'q4-report.json')
    bindings = {name: {'size_bytes': len(payloads[name]), 'sha256': C.digest(payloads[name])}
                for name in ('family-acquisition.json', 'prelaunch.json', 'family-check.json',
                             'original-runtime-check.json', 'preparation-check.json', 'preparation.json',
                             'installation.json', 'full-workload-check.json', 'workload.json',
                             'acquisition-clock.json', *M.FINAL_OUTPUT_FILES)}
    return {'record_type': 'next_reference_family_archive_check_v0', 'verification_result': 'VERIFIED',
            'family_anchor': copy.deepcopy(FAMILY_ANCHOR), 'context': pre['context'],
            'observation_scope': 'offline_preserved_byte_relationships_and_independent_family_q4_metrics',
            'preserved_report_bindings_verified': True, 'source_bytes_verified': True,
            'runtime_receipt_relationships_verified': True, 'workload_reconstructed': True,
            'recorded_worker_lifecycle_verified': True, 'actual_parent_checkpoints_reconstructed': True,
            'offline_metrics_verified': True, 'original_metrics_receipt_reproduced': True,
            'archive_member_count': MEMBER_COUNT, 'evidence_entry_count': EVIDENCE_COUNT,
            'expanded_size_bytes': sum(map(len, payloads.values())), 'source_file_count': SOURCE_COUNT,
            'source_inventory_sha256': FAMILY_ANCHOR['source_inventory_sha256'], 'bindings': bindings,
            'fresh_worker_count': 7, 'total_call_count': 202, 'family_call_count': 98,
            'derived_call_count': 24, 'warmup_call_count': 2, 'measured_call_count': 200,
            'recorded_capture_completed': True, 'recorded_installation_verified': True,
            'recorded_model_loading_observed': True, 'recorded_inference_observed': True,
            **runtime, **capture,
            'family_metric_pass': metrics['family_metric_pass'], 'family_overall_metric_pass': family['metric_pass'],
            'sanitizer_evaluated': family['sanitizer_evaluated'], 'q4_metric_pass': metrics['q4_metric_pass'],
            'q4_counts': q4['counts'], 'q4_metrics': q4['metrics'], 'q4_checks': q4['checks'],
            'q4_pricing_scope': q4['pricing']['cost_basis'],
            'native_execution_repeated': False, 'native_tokenization_repeated': False,
            'native_decoding_repeated': False, 'installed_environment_reverified': False,
            'hosted_containment_repeated': False, **NON_AUTHORITY}


def verify_archive(path, source_root=ROOT):
    """Return a deterministic receipt for this one externally anchored archive."""
    raw = C.read_file(path, MAX_ARCHIVE_BYTES)
    C.require(len(raw) == FAMILY_ANCHOR['archive_size_bytes']
              and C.digest(raw) == FAMILY_ANCHOR['archive_sha256'], 'family_archive_outer_binding')
    result = _review(_read_archive(raw), source_root)
    return {**result, 'archive_byte_binding_verified': True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    created = False
    try:
        output = C.no_symlink_path(args.output)
        C.require(output.parent.is_dir() and not output.exists(), 'family_archive_output_exists')
        result = verify_archive(args.archive, args.source_root)
        raw = C.encode(result)
        with output.open('xb') as stream:
            created = True
            stream.write(raw)
        print('next_reference_family_archive_check_ok')
        return 0
    except (ValueError, KeyError, TypeError, OSError, UnicodeError) as exc:
        if created:
            output.unlink(missing_ok=True)
        code = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        print('next_reference_family_archive_check_failed: ' + code, file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
