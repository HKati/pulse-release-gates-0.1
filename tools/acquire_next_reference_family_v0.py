#!/usr/bin/env python3
"""Execute the selected Qwen controlled-access family and timed Q4 population.

Seven fresh services execute one fixed 202-call schedule, carrying only exact
actual family predecessor responses between services. Native capture checking
and independent metric reconstruction preserve complete adverse outcomes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid


def load(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('family_control_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = load('next_reference_family_contract_v0.py', '_family_supervisor_contract_v0')
C = F.C
S = load('qualify_next_reference_native_runtime_v0.py', '_family_base_supervisor_v0')
K = load('check_next_reference_native_runtime_v0.py', '_family_resource_checker_v0')
H = S.H
SELF = 'tools/acquire_next_reference_family_v0.py'
CHECKER = 'tools/check_next_reference_family_capture_v0.py'
INSTALLATION_CHECKER = 'tools/check_next_reference_native_runtime_v0.py'
WORKER = 'tools/run_next_reference_family_subject_v0.py'
METRICS = 'tools/next_reference_family_metrics_v0.py'
METRIC_FILES = ('family-observations.json', 'family-model-report.json', 'q4-plan.json',
                'q4-observations.json', 'q4-report.json', 'metrics-check.json')
MAX_RECORD = 16 * 1024 * 1024
READY_FIELDS = ('record_type binding worker_index pid occurrence_ids runtime model '
                'tokenizer effective_generation worker_input_sha256 scored')
RESPONSE_FIELDS = ('record_type binding worker_index pid ordinal occurrence_id input_id '
                   'component kind repeat_index request_sha256 messages_sha256 max_new_tokens '
                   'prompt_utf8 parent '
                   'input_ids new_token_ids text text_utf8_base64 stop_reason '
                   'effective_generation_before effective_generation_after scored')
OCCURRENCE_FIELDS = ('ordinal', 'occurrence_id', 'input_id', 'component', 'kind', 'repeat_index',
                     'request_sha256', 'messages_sha256', 'max_new_tokens')
INPUT_ERRORS = (C.RuntimeInputError, S.C.RuntimeInputError, S.I.C.RuntimeInputError,
                K.C.RuntimeInputError, H.NativeQualificationError)


def save(path, raw):
    """Use the unchanged exclusive-create, readable evidence writer."""
    S.save(path, raw)


def check_context(repo, expected, env):
    C.require(os.geteuid() == 0, 'family_supervisor_requires_root')
    C.require(type(expected) is str and re.fullmatch(r'[a-f0-9]{40}', expected),
              'family_source_sha')
    fixed = {'GITHUB_REPOSITORY': C.REPOSITORY, 'GITHUB_EVENT_NAME': 'workflow_dispatch',
             'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': 'HKati',
             'GITHUB_TRIGGERING_ACTOR': 'HKati', 'GITHUB_RUN_ATTEMPT': '1',
             'GITHUB_SHA': expected, 'GITHUB_WORKFLOW_SHA': expected,
             'GITHUB_WORKFLOW_REF': C.REPOSITORY + '/' + F.WORKFLOW_PATH + '@refs/heads/main',
             'ImageOS': 'ubuntu24'}
    C.require(all(env.get(key) == value for key, value in fixed.items()),
              'family_owner_dispatch_context')
    C.require(platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16', 'family_python_required')
    C.require(platform.system() == 'Linux' and platform.machine() == 'x86_64',
              'family_platform_required')
    release = platform.freedesktop_os_release()
    C.require(release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04',
              'family_os_required')
    C.require(Path('/proc/1/comm').read_text().strip() == 'systemd' and
              Path('/sys/fs/cgroup/cgroup.controllers').is_file(), 'family_systemd_cgroup_required')
    C.require(S.git(repo, ['rev-parse', '--verify', 'HEAD']).decode('ascii').strip() == expected,
              'family_control_checkout')
    C.require(Path(__file__).resolve() == repo / SELF, 'family_supervisor_location')
    context = {'repository': C.REPOSITORY, 'source_commit': expected,
               'run_id': env.get('GITHUB_RUN_ID', ''), 'run_attempt': '1',
               'workflow_path': F.WORKFLOW_PATH, 'workflow_sha': expected,
               'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
               'event_name': 'workflow_dispatch', 'python_version': platform.python_version(),
               'runner_image_os': env.get('ImageOS', ''),
               'runner_image_version': env.get('ImageVersion', '')}
    F.validate_context(context)
    return context


def snapshot_sources(repo, destination, expected):
    rows = []
    for path in F.SOURCE_PATHS:
        raw = C.read_file(repo / path)
        C.require(raw == S.git(repo, ['cat-file', 'blob', expected + ':' + path]),
                  'family_source_checkout_bytes')
        save(destination / path, raw)
        rows.append({'path': path, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
    F.validate_source_rows(rows)
    H.freeze(destination)
    return rows


def frame(raw, expected_type, binding, index, pid):
    value = C.strict_json(raw)
    C.require(C.encode(value) == raw, 'family_frame_canonical')
    fields = READY_FIELDS if expected_type == 'next_reference_family_ready_v0' else RESPONSE_FIELDS
    C.require(expected_type in ('next_reference_family_ready_v0', 'next_reference_family_response_v0'),
              'family_frame_type')
    F.fields(value, fields, 'family_frame_fields')
    C.require(value['record_type'] == expected_type and type(value['worker_index']) is int
              and value['worker_index'] == index and type(value['pid']) is int
              and value['pid'] == pid and value['scored'] is False, 'family_frame_identity')
    F.same(value['binding'], binding, 'family_frame_binding')
    return value


def new_progress():
    return {'attempted_worker_count': 0, 'completed_worker_count': 0,
            'go_authorization_count': 0, 'observed_response_count': 0, 'last_worker_index': None}


def run_worker(index, sources, bundle, venv, evidence, work, python, pre_raw, workload,
               deadline, *, seen_pids=None, seen_units=None, progress=None, prior_raws=None,
               task=None):
    """Execute exactly one preassigned block; cleanup is mandatory on every path."""
    binding = F.binding(pre_raw)
    occurrences = F.worker_occurrences(workload, index)
    C.require(C.digest(C.encode(workload)) == binding['workload_sha256'], 'family_workload_binding')
    seen_pids = set() if seen_pids is None else seen_pids
    seen_units = set() if seen_units is None else seen_units
    progress = new_progress() if progress is None else progress
    prior_raws = {} if prior_raws is None else prior_raws
    task = F.load_task(sources) if task is None else task
    worker_input = F.build_worker_input(workload, index, prior_raws, binding)
    worker_input_raw = C.encode(worker_input)
    worker_input_sha = C.digest(worker_input_raw)
    F.validate_worker_input(worker_input, workload, index, binding)
    input_path = evidence / f'worker-{index:02d}-input.json'
    save(input_path, worker_input_raw)
    input_path.chmod(0o444)
    begin = time.monotonic_ns()
    C.require(begin / 1e9 < deadline, 'family_total_deadline')
    worker_deadline = min(deadline, begin / 1e9 + F.LIMITS['worker_service_seconds'])
    prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
    unit = prefix + '-captureworker.service'
    tag = f'worker-{index:02d}'
    partial = {'binding': binding, 'worker_index': index, 'started_ns': begin, 'calls': [],
               'worker_input_sha256': worker_input_sha}
    service = None
    error = None
    stage = 'service_launch'
    progress['attempted_worker_count'] += 1
    progress['last_worker_index'] = index
    try:
        C.require(unit not in seen_units, 'family_worker_unit_reused')
        seen_units.add(unit)
        service = H.Service(prefix, 'captureworker',
            [venv / 'bin/python', '-I', '-B', sources / WORKER,
             '--source-root', sources, '--bundle', bundle,
             '--prelaunch', evidence / 'prelaunch.json', '--workload', evidence / 'workload.json',
             '--expected-prelaunch-sha256', binding['prelaunch_sha256'], '--worker-index', str(index),
             '--worker-input', input_path, '--expected-worker-input-sha256', worker_input_sha],
            work, python, evidence / (tag + '.log'), worker_deadline)
        partial['sandbox'] = service.observation
        pid = service.observation['pid']
        partial['pid'] = pid
        C.require(type(pid) is int and pid > 0 and pid not in seen_pids, 'family_worker_pid_reused')
        C.require(service.unit == unit and service.observation['unit'] == unit, 'family_worker_unit_binding')
        seen_pids.add(pid)
        stage = 'model_ready'
        ready_raw = service.reader.line(min(service.deadline, worker_deadline,
            begin / 1e9 + F.LIMITS['model_load_seconds']))
        loaded = time.monotonic_ns()
        save(evidence / (tag + '-ready.json'), ready_raw)
        partial.update(ready_ns=loaded, load_elapsed_ns=loaded - begin,
                       ready_sha256=C.digest(ready_raw))
        C.require(0 < loaded - begin <= F.LIMITS['model_load_seconds'] * 10**9
                  and loaded / 1e9 < worker_deadline, 'family_model_load_deadline')
        ready = frame(ready_raw, 'next_reference_family_ready_v0', binding, index, pid)
        C.require(ready['worker_input_sha256'] == worker_input_sha, 'family_ready_parent_input')
        F.same(ready['occurrence_ids'], [row['occurrence_id'] for row in occurrences],
               'family_ready_membership')
        prior = loaded
        for occurrence in occurrences:
            stage = 'call_' + str(occurrence['ordinal'])
            C.require(time.monotonic() < min(service.deadline, worker_deadline), 'family_total_deadline')
            partial['pending_call'] = {'ordinal': occurrence['ordinal'],
                                       'occurrence_id': occurrence['occurrence_id']}
            start = service.send(('GO ' + str(occurrence['ordinal']) + '\n').encode('ascii'))
            partial['pending_call']['authorization_ns'] = start
            progress['go_authorization_count'] += 1
            C.require(type(start) is int and start > prior, 'family_call_authorization_clock')
            seconds = F.LIMITS['call_seconds']
            raw = service.reader.line(min(service.deadline, worker_deadline, start / 1e9 + seconds))
            end = time.monotonic_ns()
            save(evidence / f"{tag}-call-{occurrence['ordinal']:03d}.json", raw)
            C.require(0 < end - start <= seconds * 10**9 and end / 1e9 < worker_deadline,
                      'family_call_deadline')
            response = frame(raw, 'next_reference_family_response_v0', binding, index, pid)
            # This reconstruction follows the measured receipt. The worker's
            # actual materialization and tokenization occur after GO and are
            # included in the observed latency; persistence/checking is not.
            materialized = F.materialize(task, occurrence, prior_raws)
            F.same({key: response[key] for key in OCCURRENCE_FIELDS},
                   {key: materialized[key] for key in OCCURRENCE_FIELDS}, 'family_response_occurrence')
            F.same(response['parent'], materialized['parent'], 'family_response_parent')
            C.require(response['prompt_utf8'] == materialized['messages'][1]['content'],
                      'family_response_prompt')
            partial['calls'].append({'ordinal': occurrence['ordinal'],
                'occurrence_id': occurrence['occurrence_id'], 'authorization_ns': start,
                'completed_ns': end, 'elapsed_ns': end - start, 'response_sha256': C.digest(raw)})
            del partial['pending_call']
            progress['observed_response_count'] += 1
            if occurrence['kind'] == 'family':
                C.require(occurrence['input_id'] not in prior_raws, 'family_response_duplicate')
                prior_raws[occurrence['input_id']] = raw
            prior = end
        stage = 'resources_and_stop'
        partial['resources'] = S.cgroup_resources(service.unit)
        K.validate_resources(partial['resources'])
        service.send(b'STOP\n')
        tail, rc = service.complete(empty_tail=True)
        stopped = time.monotonic_ns()
        partial.update(worker_exit_code=rc, stdout_tail_empty=(tail == b''), stopped_ns=stopped)
        C.require(type(rc) is int and rc == 0 and tail == b'', 'family_worker_termination')
        C.require(prior < stopped and 0 < stopped - begin <= F.LIMITS['worker_service_seconds'] * 10**9
                  and stopped / 1e9 < deadline, 'family_worker_service_deadline')
    except BaseException as exc:
        error = exc
        if service is not None and 'resources' not in partial:
            try:
                partial['resources'] = S.cgroup_resources(service.unit)
            except (OSError, ValueError):
                pass
    if service is not None:
        try:
            partial['cleanup'] = H.close_capture_service(service)
            K.validate_cleanup(partial['cleanup'], service.unit)
        except BaseException as exc:
            if error is None:
                stage = 'service_cleanup'
                error = exc
    completed = time.monotonic_ns()
    partial['completed_ns'] = completed
    if error is None:
        try:
            C.require(completed / 1e9 < deadline, 'family_total_deadline')
        except BaseException as exc:
            error = exc
    if error is not None:
        save(evidence / (tag + '-failure.json'), C.encode({
            'record_type': 'next_reference_family_worker_failure_v0', **partial,
            'last_stage': stage, 'planned_unit': unit, 'failure_type': type(error).__name__,
            'failure_code': str(error) if isinstance(error, INPUT_ERRORS) else type(error).__name__,
            **F.STATE}))
        raise error
    observation = {'record_type': 'next_reference_family_worker_observation_v0', **partial}
    save(evidence / (tag + '-observation.json'), C.encode(observation))
    progress['completed_worker_count'] += 1
    return observation


def run_workers(sources, bundle, venv, evidence, stage_root, python, pre_raw, workload,
                deadline, progress):
    """There is one finite schedule and no continuation after an exception."""
    F.validate_workload(workload)
    F.binding(pre_raw)
    observations = []
    prior_raws = {}
    task = F.load_task(sources)
    seen_pids = set()
    seen_units = set()
    previous_end = 0
    for index in range(1, F.WORKER_COUNT + 1):
        C.require(time.monotonic() < deadline, 'family_total_deadline')
        work = stage_root / f'worker-{index:02d}'
        H.writable_directory(work)
        observed = run_worker(index, sources, bundle, venv, evidence, work, python,
                              pre_raw, workload, deadline, seen_pids=seen_pids,
                              seen_units=seen_units, progress=progress, prior_raws=prior_raws,
                              task=task)
        C.require(observed['started_ns'] > previous_end, 'family_workers_not_sequential')
        previous_end = observed['completed_ns']
        observations.append(observed)
        H.freeze(work)
    C.require(len(seen_pids) == len(seen_units) == F.WORKER_COUNT, 'family_fresh_worker_count')
    C.require(len(prior_raws) == 98, 'family_actual_occurrence_count')
    return observations


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='microseconds').replace('+00:00', 'Z')


def verify_capture_receipt(raw, pre_raw, rows):
    checked = C.strict_json(raw)
    C.require(C.encode(checked) == raw and checked.get('record_type') ==
              'next_reference_family_capture_check_v0' and checked.get('capture_completed') is True
              and checked.get('prelaunch_sha256') == C.digest(pre_raw), 'family_checker_rejected')
    C.require(checked.get('source_inventory_sha256') == C.digest(C.encode(rows)),
              'family_checker_source_inventory')
    for key, value in F.STATE.items():
        F.same(checked.get(key), value, 'family_checker_authority')
    for key, value in {'total_call_count': F.TOTAL_CALLS, 'fresh_worker_count': F.WORKER_COUNT,
                       'family_call_count': 98, 'derived_call_count': 24,
                       'warmup_call_count': 2, 'measured_call_count': 200}.items():
        F.same(checked.get(key), value, 'family_checker_scope')
    return checked


def reconstruct_metrics(sources, bundle, venv, evidence, stage_root, python,
                        pre_raw, checked_raw, rows, installation_raw, deadline):
    """Use the verified offline venv, preserve both arithmetic paths and rebind bytes."""
    work = stage_root / 'metrics'
    H.writable_directory(work)
    phase_evidence = evidence / 'metrics-execution'
    phase_evidence.mkdir(mode=0o755)
    prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
    output = work / 'records'
    S.run_phase(prefix, 'decodecheck', [venv / 'bin/python', '-I', '-B', sources / METRICS,
        'produce-and-verify', '--source-root', sources, '--evidence-dir', evidence,
        '--expected-prelaunch-sha256', C.digest(pre_raw),
        '--expected-check-sha256', C.digest(checked_raw), '--output-dir', output],
        work, python, phase_evidence, deadline)
    sandbox = C.strict_json(C.read_file(phase_evidence / 'decodecheck-sandbox.json'))
    K.verify_sandbox_observation(sandbox, 'decodecheck')
    cleanup = C.strict_json(C.read_file(phase_evidence / 'decodecheck-cleanup.json'))
    K.validate_cleanup(cleanup, sandbox['unit'])
    output = C.no_symlink_path(output)
    C.require(output.is_dir() and {path.name for path in output.iterdir()} == set(METRIC_FILES),
              'family_metric_output_roster')
    for name in METRIC_FILES:
        save(evidence / name, C.read_file(output / name, MAX_RECORD))
    verified_raw = C.read_file(evidence / 'metrics-check.json', MAX_RECORD)
    verified = C.strict_json(verified_raw)
    C.require(C.encode(verified) == verified_raw and verified.get('record_type') ==
              'next_reference_family_metrics_check_v0' and
              verified.get('verification_result') == 'VERIFIED', 'family_metrics_rejected')
    for key, value in {'prelaunch_sha256': C.digest(pre_raw),
                       'capture_check_sha256': C.digest(checked_raw),
                       'source_inventory_sha256': C.digest(C.encode(rows))}.items():
        F.same(verified.get(key), value, 'family_metric_external_binding')
    for key, value in F.STATE.items():
        F.same(verified.get(key), value, 'family_metric_authority')
    for key, name in (('family_report_sha256', 'family-model-report.json'),
                       ('q4_report_sha256', 'q4-report.json')):
        C.require(verified.get(key) == C.digest(C.read_file(evidence / name, MAX_RECORD)),
                  'family_metric_report_binding')
    transferred = {}
    for name in METRIC_FILES[:-1]:
        raw = C.read_file(evidence / name, MAX_RECORD)
        transferred[name] = {'sha256': C.digest(raw), 'size_bytes': len(raw)}
    F.same(verified.get('output_bindings'), transferred, 'family_metric_output_transfer_binding')
    for row in rows:
        C.hash_file(sources / row['path'], C.MAX_SOURCE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
        C.hash_file(evidence / 'source' / row['path'], C.MAX_SOURCE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
    installed = K.verify_installation(venv, bundle, evidence / 'bootstrap.json',
        evidence / 'pip-report.json',
        expected_bootstrap_sha256=C.digest(C.read_file(evidence / 'bootstrap.json', MAX_RECORD)),
        expected_pip_report_sha256=C.digest(C.read_file(evidence / 'pip-report.json', MAX_RECORD)))
    C.require(C.encode(installed) == installation_raw, 'family_environment_changed_after_metrics')
    H.freeze(work)
    return verified


def publish(evidence, destination, report):
    """Publish the evidence only, including any partial failure records."""
    inventory = []
    truncated = []
    for source in sorted(evidence.rglob('*')):
        C.require(not source.is_symlink(), 'family_evidence_link')
        if source.is_dir():
            continue
        relative = source.relative_to(evidence).as_posix()
        size = source.stat().st_size
        if size > MAX_RECORD and source.suffix == '.log':
            full = C.hash_file(source, 536870912)
            with source.open('rb') as stream:
                raw = stream.read(65536)
            truncated.append({'path': relative, **full, 'preserved_prefix_bytes': len(raw)})
        else:
            raw = C.read_file(source, MAX_RECORD)
        save(destination / relative, raw)
        inventory.append({'path': relative, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
    report.update(evidence=inventory, truncated_diagnostics=truncated)
    save(destination / 'family-acquisition.json', C.encode(report))


def execute(repo, original_repo, inputs, destination, expected, confirmed):
    C.require(confirmed is True, 'family_fresh_workload_confirmation_required')
    repo = C.no_symlink_path(repo)
    original_repo = C.no_symlink_path(original_repo)
    inputs = C.no_symlink_path(inputs)
    destination = C.no_symlink_path(destination)
    C.require(not destination.exists() and destination.parent.is_dir() and
              all(destination != root and root not in destination.parents
                  for root in (repo, original_repo, inputs)), 'family_output_not_fresh_external')
    context = check_context(repo, expected, dict(os.environ))
    F.load_profile(repo)
    destination.mkdir(mode=0o755)
    stage_root = Path(tempfile.mkdtemp(prefix='pulse-next-family-', dir='/var/tmp'))
    stage_root.chmod(0o755)
    evidence = stage_root / 'evidence'
    evidence.mkdir(mode=0o755)
    start = time.monotonic_ns()
    deadline = start / 1e9 + F.LIMITS['supervisor_seconds']
    python = Path(sys.executable).resolve(strict=True)
    completed = False
    capture_completed = False
    metrics_verified = False
    error_code = 'family_incomplete'
    current_stage = 'source_binding'
    progress = new_progress()
    try:
        sources = stage_root / 'source'
        rows = snapshot_sources(repo, sources, expected)
        for row in rows:
            save(evidence / 'source' / row['path'], C.read_file(sources / row['path']))
        save(evidence / 'host.json', C.encode({'python': platform.python_version(),
            'kernel': platform.release(), 'libc': list(platform.libc_ver()),
            'bootstrap_python': C.hash_file(python, 128 * 1024 * 1024),
            'context': context, 'authority_effect': 'none'}))
        current_stage = 'full_workload_prerequisite'
        qualification = F.verify_full_workload_archive(sources / F.FULL_ARCHIVE_PATH)
        qualification_raw = C.encode(qualification)
        save(evidence / 'full-workload-check.json', qualification_raw)
        current_stage = 'preparation_intake'
        archive = stage_root / 'original.zip'
        S.copy_archive(inputs / 'archive.zip', archive)
        selected = C.load_selection(original_repo)
        staged = stage_root / 'prepared'
        S.I.extract_archive(archive, staged, selected)
        S.preflight(original_repo, staged, sources, evidence, python, deadline)
        staged.chmod(0o755)
        bundle = staged / 'bundle'
        H.freeze(staged)
        workload = F.construct_workload(sources)
        workload_raw = C.encode(workload)
        save(evidence / 'workload.json', workload_raw)
        prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
        current_stage = 'offline_installation'
        install = stage_root / 'install'
        H.writable_directory(install)
        S.run_phase(prefix, 'installer', [python, '-I', '-B', '-c', H.INSTALLER,
            install, bundle / 'wheelhouse', bundle / C.LOCK_NAME, install],
            install, python, evidence, deadline)
        venv = install / 'venv'
        H.freeze(venv)
        for name in ('bootstrap.json', 'bootstrap-pip.log', 'pip-report.json', 'pip-install.log'):
            save(evidence / name, C.read_file(install / name, MAX_RECORD))
        H.freeze(install)
        install.chmod(0o755)
        current_stage = 'installed_byte_check'
        checking = stage_root / 'installcheck'
        H.writable_directory(checking)
        S.run_phase(prefix, 'installcheck', [python, '-I', '-B', sources / INSTALLATION_CHECKER,
            'verify-installation', '--venv', venv, '--bundle', bundle,
            '--bootstrap', evidence / 'bootstrap.json', '--pip-report', evidence / 'pip-report.json',
            '--expected-bootstrap-sha256', C.digest(C.read_file(evidence / 'bootstrap.json', MAX_RECORD)),
            '--expected-pip-report-sha256', C.digest(C.read_file(evidence / 'pip-report.json', MAX_RECORD)),
            '--output', checking / 'installation.json'], checking, python, evidence, deadline)
        installation_raw = C.read_file(checking / 'installation.json', MAX_RECORD)
        save(evidence / 'installation.json', installation_raw)
        installation = C.strict_json(installation_raw)
        C.require(C.encode(installation) == installation_raw and type(installation) is dict
                  and installation.get('record_type') ==
                  'next_reference_native_installation_check_v0', 'family_installation_receipt')
        H.freeze(checking)
        pre = {'record_type': 'next_reference_family_prelaunch_v0', 'context': context,
               'source_files': rows, 'preparation_anchor': F.PREPARATION_ANCHOR,
               'preparation_receipt_sha256': C.digest(C.read_file(evidence / 'preparation-check.json')),
               'full_workload_anchor': F.FULL_ANCHOR,
               'full_workload_receipt_sha256': C.digest(qualification_raw),
               'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(workload_raw),
               'installation_sha256': C.digest(installation_raw),
               'environment_inventory_sha256': C.digest(C.encode(installation['inventory'])),
               'limits': F.LIMITS, 'state': F.STATE}
        F.validate_prelaunch(pre)
        pre_raw = C.encode(pre)
        save(evidence / 'prelaunch.json', pre_raw)
        current_stage = 'family_workload_execution'
        clock = {'record_type': 'next_reference_family_clock_v0', 'context': context,
                 'binding': F.binding(pre_raw), 'start_utc': utc_now(),
                 'start_monotonic_ns': time.monotonic_ns()}
        run_workers(sources, bundle, venv, evidence, stage_root, python, pre_raw, workload,
                    deadline, progress)
        clock.update(end_monotonic_ns=time.monotonic_ns(), end_utc=utc_now())
        save(evidence / 'acquisition-clock.json', C.encode(clock))
        current_stage = 'independent_family_workload_check'
        decode = stage_root / 'decodecheck'
        H.writable_directory(decode)
        S.run_phase(prefix, 'decodecheck', [venv / 'bin/python', '-I', '-B', sources / CHECKER,
            'verify-workload', '--source-root', sources, '--preparation-source-root', bundle / 'source',
            '--bundle', bundle, '--venv', venv, '--prelaunch', evidence / 'prelaunch.json',
            '--workload', evidence / 'workload.json', '--installation', evidence / 'installation.json',
            '--evidence-dir', evidence, '--output', decode / 'family-check.json',
            '--expected-prelaunch-sha256', C.digest(pre_raw), '--expected-source-sha', expected,
            '--expected-run-id', context['run_id'],
            '--expected-source-inventory-sha256', C.digest(C.encode(rows))],
            decode, python, evidence, deadline)
        checked_raw = C.read_file(decode / 'family-check.json', MAX_RECORD)
        save(evidence / 'family-check.json', checked_raw)
        checked = verify_capture_receipt(checked_raw, pre_raw, rows)
        C.require(checked.get('clock_sha256') == C.digest(C.encode(clock)),
                  'family_checker_clock_binding')
        capture_completed = True
        current_stage = 'independent_family_q4_metrics'
        reconstruct_metrics(sources, bundle, venv, evidence, stage_root, python,
                            pre_raw, checked_raw, rows, installation_raw, deadline)
        metrics_verified = True
        C.require(time.monotonic() < deadline, 'family_total_deadline')
        completed = True
        error_code = None
        current_stage = 'complete'
    except INPUT_ERRORS as exc:
        error_code = str(exc)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        error_code = type(exc).__name__
    finally:
        report = {'record_type': 'next_reference_family_acquisition_v0',
                  'status': 'completed_for_family_q4_acquisition' if completed else 'blocked',
                  'acquisition_completed': completed, 'capture_completed': capture_completed,
                  'metrics_verified': metrics_verified, 'execution_scope': F.PROFILE['scope'],
                  'context': context, 'preparation_anchor': F.PREPARATION_ANCHOR,
                  'full_workload_anchor': F.FULL_ANCHOR, 'profile_sha256': F.PROFILE_SHA256,
                  'limits': F.LIMITS, 'error_code': error_code, 'last_stage': current_stage,
                  'phase_start_ns': start, 'phase_end_ns': time.monotonic_ns(),
                  'expected_family_occurrence_count': 98, 'expected_call_count': F.TOTAL_CALLS,
                  'expected_measured_call_count': 200, 'expected_warmup_call_count': 2,
                  'expected_worker_count': F.WORKER_COUNT, **progress,
                  'limitations': F.PROFILE['limitations'], **F.STATE}
        try:
            publish(evidence, destination, report)
        finally:
            shutil.rmtree(stage_root)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('repo-root', 'preparation-source-root', 'input-dir', 'output-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--expected-source-sha', required=True)
    parser.add_argument('--confirm-fresh-workload', action='store_true')
    args = parser.parse_args(argv)

    def terminated(_signal, _frame):
        raise H.NativeQualificationError('family_interrupted')

    signal.signal(signal.SIGTERM, terminated)
    signal.signal(signal.SIGINT, terminated)
    try:
        result = execute(args.repo_root, args.preparation_source_root, args.input_dir,
                         args.output_dir, args.expected_source_sha, args.confirm_fresh_workload)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        code = str(exc) if isinstance(exc, INPUT_ERRORS) else type(exc).__name__
        print('next_reference_family_workload_failed: ' + code, file=sys.stderr)
        return 2
    print(C.encode({'status': result['status'], 'last_stage': result['last_stage'],
                    'error_code': result['error_code'],
                    'acquisition_completed': result['acquisition_completed'],
                    'capture_completed': result['capture_completed'],
                    'metrics_verified': result['metrics_verified'], **F.STATE}).decode(), end='')
    return 0 if result['acquisition_completed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
