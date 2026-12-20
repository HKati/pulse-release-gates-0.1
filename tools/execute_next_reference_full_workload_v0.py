#!/usr/bin/env python3
"""Owner-dispatched execution of all 354 fresh, unscored Qwen occurrences.

Twenty-two services execute one fixed, sequential schedule. Every service must
finish its assigned calls, send no extra output and be observed fully cleaned
up before another service can start. Failures retain the partial evidence and
never authorize a retry, a resumed schedule, a score or a release decision.
"""
from __future__ import annotations

import argparse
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
        raise ValueError('full_control_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = load('next_reference_full_contract_v0.py', '_full_supervisor_contract_v0')
C = F.C
S = load('qualify_next_reference_native_runtime_v0.py', '_full_base_supervisor_v0')
K = load('check_next_reference_native_runtime_v0.py', '_full_resource_checker_v0')
H = S.H
SELF = 'tools/execute_next_reference_full_workload_v0.py'
CHECKER = 'tools/check_next_reference_full_workload_v0.py'
INSTALLATION_CHECKER = 'tools/check_next_reference_native_runtime_v0.py'
WORKER = 'tools/run_next_reference_full_subject_v0.py'
MAX_RECORD = 16 * 1024 * 1024
READY_FIELDS = ('record_type binding worker_index pid occurrence_ids runtime model '
                'tokenizer effective_generation scored')
RESPONSE_FIELDS = ('record_type binding worker_index pid ordinal occurrence_id input_id '
                   'component repeat_index request_sha256 messages_sha256 max_new_tokens '
                   'input_ids new_token_ids text text_utf8_base64 stop_reason '
                   'effective_generation_before effective_generation_after scored')
OCCURRENCE_FIELDS = ('ordinal', 'occurrence_id', 'input_id', 'component', 'repeat_index',
                     'request_sha256', 'messages_sha256', 'max_new_tokens')
INPUT_ERRORS = (C.RuntimeInputError, S.C.RuntimeInputError, S.I.C.RuntimeInputError,
                K.C.RuntimeInputError, H.NativeQualificationError)


def save(path, raw):
    """Use the unchanged exclusive-create, readable evidence writer."""
    S.save(path, raw)


def check_context(repo, expected, env):
    C.require(os.geteuid() == 0, 'full_supervisor_requires_root')
    C.require(type(expected) is str and re.fullmatch(r'[a-f0-9]{40}', expected),
              'full_source_sha')
    fixed = {'GITHUB_REPOSITORY': C.REPOSITORY, 'GITHUB_EVENT_NAME': 'workflow_dispatch',
             'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': 'HKati',
             'GITHUB_TRIGGERING_ACTOR': 'HKati', 'GITHUB_RUN_ATTEMPT': '1',
             'GITHUB_SHA': expected, 'GITHUB_WORKFLOW_SHA': expected,
             'GITHUB_WORKFLOW_REF': C.REPOSITORY + '/' + F.WORKFLOW_PATH + '@refs/heads/main',
             'ImageOS': 'ubuntu24'}
    C.require(all(env.get(key) == value for key, value in fixed.items()),
              'full_owner_dispatch_context')
    C.require(platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16', 'full_python_required')
    C.require(platform.system() == 'Linux' and platform.machine() == 'x86_64',
              'full_platform_required')
    release = platform.freedesktop_os_release()
    C.require(release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04',
              'full_os_required')
    C.require(Path('/proc/1/comm').read_text().strip() == 'systemd' and
              Path('/sys/fs/cgroup/cgroup.controllers').is_file(), 'full_systemd_cgroup_required')
    C.require(S.git(repo, ['rev-parse', '--verify', 'HEAD']).decode('ascii').strip() == expected,
              'full_control_checkout')
    C.require(Path(__file__).resolve() == repo / SELF, 'full_supervisor_location')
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
                  'full_source_checkout_bytes')
        save(destination / path, raw)
        rows.append({'path': path, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
    F.validate_source_rows(rows)
    H.freeze(destination)
    return rows


def frame(raw, expected_type, binding, index, pid):
    value = C.strict_json(raw)
    C.require(C.encode(value) == raw, 'full_frame_canonical')
    fields = READY_FIELDS if expected_type == 'next_reference_full_ready_v0' else RESPONSE_FIELDS
    C.require(expected_type in ('next_reference_full_ready_v0', 'next_reference_full_response_v0'),
              'full_frame_type')
    F.fields(value, fields, 'full_frame_fields')
    C.require(value['record_type'] == expected_type and type(value['worker_index']) is int
              and value['worker_index'] == index and type(value['pid']) is int
              and value['pid'] == pid and value['scored'] is False, 'full_frame_identity')
    F.same(value['binding'], binding, 'full_frame_binding')
    return value


def new_progress():
    return {'attempted_worker_count': 0, 'completed_worker_count': 0,
            'go_authorization_count': 0, 'observed_response_count': 0, 'last_worker_index': None}


def run_worker(index, sources, bundle, venv, evidence, work, python, pre_raw, workload,
               deadline, *, seen_pids=None, seen_units=None, progress=None):
    """Execute exactly one preassigned block; cleanup is mandatory on every path."""
    binding = F.binding(pre_raw)
    occurrences = F.worker_occurrences(workload, index)
    C.require(C.digest(C.encode(workload)) == binding['workload_sha256'], 'full_workload_binding')
    seen_pids = set() if seen_pids is None else seen_pids
    seen_units = set() if seen_units is None else seen_units
    progress = new_progress() if progress is None else progress
    begin = time.monotonic_ns()
    C.require(begin / 1e9 < deadline, 'full_total_deadline')
    worker_deadline = min(deadline, begin / 1e9 + F.LIMITS['worker_service_seconds'])
    prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
    unit = prefix + '-captureworker.service'
    tag = f'worker-{index:02d}'
    partial = {'binding': binding, 'worker_index': index, 'started_ns': begin, 'calls': []}
    service = None
    error = None
    stage = 'service_launch'
    progress['attempted_worker_count'] += 1
    progress['last_worker_index'] = index
    try:
        C.require(unit not in seen_units, 'full_worker_unit_reused')
        seen_units.add(unit)
        service = H.Service(prefix, 'captureworker',
            [venv / 'bin/python', '-I', '-B', sources / WORKER,
             '--source-root', sources, '--bundle', bundle,
             '--prelaunch', evidence / 'prelaunch.json', '--workload', evidence / 'workload.json',
             '--expected-prelaunch-sha256', binding['prelaunch_sha256'], '--worker-index', str(index)],
            work, python, evidence / (tag + '.log'), worker_deadline)
        partial['sandbox'] = service.observation
        pid = service.observation['pid']
        partial['pid'] = pid
        C.require(type(pid) is int and pid > 0 and pid not in seen_pids, 'full_worker_pid_reused')
        C.require(service.unit == unit and service.observation['unit'] == unit, 'full_worker_unit_binding')
        seen_pids.add(pid)
        stage = 'model_ready'
        ready_raw = service.reader.line(min(service.deadline, worker_deadline,
            begin / 1e9 + F.LIMITS['model_load_seconds']))
        loaded = time.monotonic_ns()
        save(evidence / (tag + '-ready.json'), ready_raw)
        partial.update(ready_ns=loaded, load_elapsed_ns=loaded - begin,
                       ready_sha256=C.digest(ready_raw))
        C.require(0 < loaded - begin <= F.LIMITS['model_load_seconds'] * 10**9
                  and loaded / 1e9 < worker_deadline, 'full_model_load_deadline')
        ready = frame(ready_raw, 'next_reference_full_ready_v0', binding, index, pid)
        F.same(ready['occurrence_ids'], [row['occurrence_id'] for row in occurrences],
               'full_ready_membership')
        prior = loaded
        for occurrence in occurrences:
            stage = 'call_' + str(occurrence['ordinal'])
            C.require(time.monotonic() < min(service.deadline, worker_deadline), 'full_total_deadline')
            partial['pending_call'] = {'ordinal': occurrence['ordinal'],
                                       'occurrence_id': occurrence['occurrence_id']}
            start = service.send(('GO ' + str(occurrence['ordinal']) + '\n').encode('ascii'))
            partial['pending_call']['authorization_ns'] = start
            progress['go_authorization_count'] += 1
            C.require(type(start) is int and start > prior, 'full_call_authorization_clock')
            seconds = F.LIMITS['call_seconds'][occurrence['component']]
            raw = service.reader.line(min(service.deadline, worker_deadline, start / 1e9 + seconds))
            end = time.monotonic_ns()
            save(evidence / f"{tag}-call-{occurrence['ordinal']:03d}.json", raw)
            C.require(0 < end - start <= seconds * 10**9 and end / 1e9 < worker_deadline,
                      'full_call_deadline')
            response = frame(raw, 'next_reference_full_response_v0', binding, index, pid)
            F.same({key: response[key] for key in OCCURRENCE_FIELDS},
                   {key: occurrence[key] for key in OCCURRENCE_FIELDS}, 'full_response_occurrence')
            partial['calls'].append({'ordinal': occurrence['ordinal'],
                'occurrence_id': occurrence['occurrence_id'], 'authorization_ns': start,
                'completed_ns': end, 'elapsed_ns': end - start, 'response_sha256': C.digest(raw)})
            del partial['pending_call']
            progress['observed_response_count'] += 1
            prior = end
        stage = 'resources_and_stop'
        partial['resources'] = S.cgroup_resources(service.unit)
        K.validate_resources(partial['resources'])
        service.send(b'STOP\n')
        tail, rc = service.complete(empty_tail=True)
        stopped = time.monotonic_ns()
        partial.update(worker_exit_code=rc, stdout_tail_empty=(tail == b''), stopped_ns=stopped)
        C.require(type(rc) is int and rc == 0 and tail == b'', 'full_worker_termination')
        C.require(prior < stopped and 0 < stopped - begin <= F.LIMITS['worker_service_seconds'] * 10**9
                  and stopped / 1e9 < deadline, 'full_worker_service_deadline')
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
            C.require(completed / 1e9 < deadline, 'full_total_deadline')
        except BaseException as exc:
            error = exc
    if error is not None:
        save(evidence / (tag + '-failure.json'), C.encode({
            'record_type': 'next_reference_full_worker_failure_v0', **partial,
            'last_stage': stage, 'planned_unit': unit, 'failure_type': type(error).__name__,
            'failure_code': str(error) if isinstance(error, INPUT_ERRORS) else type(error).__name__,
            **F.STATE}))
        raise error
    observation = {'record_type': 'next_reference_full_worker_observation_v0', **partial}
    save(evidence / (tag + '-observation.json'), C.encode(observation))
    progress['completed_worker_count'] += 1
    return observation


def run_workers(sources, bundle, venv, evidence, stage_root, python, pre_raw, workload,
                deadline, progress):
    """There is one finite schedule and no continuation after an exception."""
    F.validate_workload(workload)
    F.binding(pre_raw)
    observations = []
    seen_pids = set()
    seen_units = set()
    previous_end = 0
    for index in range(1, F.WORKER_COUNT + 1):
        C.require(time.monotonic() < deadline, 'full_total_deadline')
        work = stage_root / f'worker-{index:02d}'
        H.writable_directory(work)
        observed = run_worker(index, sources, bundle, venv, evidence, work, python,
                              pre_raw, workload, deadline, seen_pids=seen_pids,
                              seen_units=seen_units, progress=progress)
        C.require(observed['started_ns'] > previous_end, 'full_workers_not_sequential')
        previous_end = observed['completed_ns']
        observations.append(observed)
        H.freeze(work)
    C.require(len(seen_pids) == len(seen_units) == F.WORKER_COUNT, 'full_fresh_worker_count')
    return observations


def publish(evidence, destination, report):
    """Publish the evidence only, including any partial failure records."""
    inventory = []
    truncated = []
    for source in sorted(evidence.rglob('*')):
        C.require(not source.is_symlink(), 'full_evidence_link')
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
    save(destination / 'full-workload.json', C.encode(report))


def execute(repo, original_repo, inputs, destination, expected, confirmed):
    C.require(confirmed is True, 'full_fresh_workload_confirmation_required')
    repo = C.no_symlink_path(repo)
    original_repo = C.no_symlink_path(original_repo)
    inputs = C.no_symlink_path(inputs)
    destination = C.no_symlink_path(destination)
    C.require(not destination.exists() and destination.parent.is_dir() and
              all(destination != root and root not in destination.parents
                  for root in (repo, original_repo, inputs)), 'full_output_not_fresh_external')
    context = check_context(repo, expected, dict(os.environ))
    F.load_profile(repo)
    destination.mkdir(mode=0o755)
    stage_root = Path(tempfile.mkdtemp(prefix='pulse-next-full-', dir='/var/tmp'))
    stage_root.chmod(0o755)
    evidence = stage_root / 'evidence'
    evidence.mkdir(mode=0o755)
    start = time.monotonic_ns()
    deadline = start / 1e9 + F.LIMITS['supervisor_seconds']
    python = Path(sys.executable).resolve(strict=True)
    completed = False
    error_code = 'full_incomplete'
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
        current_stage = 'qualification_prerequisite'
        qualification = F.verify_qualification_archive(sources / F.QUALIFICATION_ARCHIVE_PATH)
        qualification_raw = C.encode(qualification)
        save(evidence / 'qualification-check.json', qualification_raw)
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
        workload = F.construct_workload(bundle / 'source')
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
                  'next_reference_native_installation_check_v0', 'full_installation_receipt')
        H.freeze(checking)
        pre = {'record_type': 'next_reference_full_prelaunch_v0', 'context': context,
               'source_files': rows, 'preparation_anchor': F.PREPARATION_ANCHOR,
               'preparation_receipt_sha256': C.digest(C.read_file(evidence / 'preparation-check.json')),
               'qualification_anchor': F.QUALIFICATION_ANCHOR,
               'qualification_receipt_sha256': C.digest(qualification_raw),
               'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(workload_raw),
               'installation_sha256': C.digest(installation_raw),
               'environment_inventory_sha256': C.digest(C.encode(installation['inventory'])),
               'limits': F.LIMITS, 'state': F.STATE}
        F.validate_prelaunch(pre)
        pre_raw = C.encode(pre)
        save(evidence / 'prelaunch.json', pre_raw)
        current_stage = 'full_workload_execution'
        run_workers(sources, bundle, venv, evidence, stage_root, python, pre_raw, workload,
                    deadline, progress)
        current_stage = 'independent_full_workload_check'
        decode = stage_root / 'decodecheck'
        H.writable_directory(decode)
        S.run_phase(prefix, 'decodecheck', [venv / 'bin/python', '-I', '-B', sources / CHECKER,
            'verify-workload', '--source-root', sources, '--preparation-source-root', bundle / 'source',
            '--bundle', bundle, '--venv', venv, '--prelaunch', evidence / 'prelaunch.json',
            '--workload', evidence / 'workload.json', '--installation', evidence / 'installation.json',
            '--evidence-dir', evidence, '--output', decode / 'full-check.json',
            '--expected-prelaunch-sha256', C.digest(pre_raw), '--expected-source-sha', expected,
            '--expected-run-id', context['run_id'],
            '--expected-source-inventory-sha256', C.digest(C.encode(rows))],
            decode, python, evidence, deadline)
        checked_raw = C.read_file(decode / 'full-check.json', MAX_RECORD)
        save(evidence / 'full-check.json', checked_raw)
        checked = C.strict_json(checked_raw)
        C.require(C.encode(checked) == checked_raw and type(checked) is dict and
                  checked.get('record_type') == 'next_reference_full_workload_check_v0' and
                  checked.get('full_workload_completed') is True and
                  checked.get('prelaunch_sha256') == C.digest(pre_raw), 'full_checker_rejected')
        for key, value in F.STATE.items():
            F.same(checked.get(key), value, 'full_checker_authority')
        for key, value in {'unscored_call_count': F.TOTAL_CALLS, 'scored_call_count': 0,
                           'fresh_worker_count': F.WORKER_COUNT, 'q2_unique_input_count': 50,
                           'q2_call_count': 150, 'q3_call_count': 204}.items():
            F.same(checked.get(key), value, 'full_checker_scope')
        C.require(time.monotonic() < deadline, 'full_total_deadline')
        completed = True
        error_code = None
        current_stage = 'complete'
    except INPUT_ERRORS as exc:
        error_code = str(exc)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        error_code = type(exc).__name__
    finally:
        report = {'record_type': 'next_reference_full_workload_execution_v0',
                  'status': 'completed_for_unscored_full_workload' if completed else 'blocked',
                  'full_workload_completed': completed, 'execution_scope': F.PROFILE['scope'],
                  'context': context, 'preparation_anchor': F.PREPARATION_ANCHOR,
                  'qualification_anchor': F.QUALIFICATION_ANCHOR, 'profile_sha256': F.PROFILE_SHA256,
                  'limits': F.LIMITS, 'error_code': error_code, 'last_stage': current_stage,
                  'phase_start_ns': start, 'phase_end_ns': time.monotonic_ns(),
                  'expected_unique_input_count': 254, 'expected_unscored_call_count': F.TOTAL_CALLS,
                  'expected_worker_count': F.WORKER_COUNT, **progress, 'scored_call_count': 0,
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
        raise H.NativeQualificationError('full_interrupted')

    signal.signal(signal.SIGTERM, terminated)
    signal.signal(signal.SIGINT, terminated)
    try:
        result = execute(args.repo_root, args.preparation_source_root, args.input_dir,
                         args.output_dir, args.expected_source_sha, args.confirm_fresh_workload)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        code = str(exc) if isinstance(exc, INPUT_ERRORS) else type(exc).__name__
        print('next_reference_full_workload_failed: ' + code, file=sys.stderr)
        return 2
    print(C.encode({'status': result['status'], 'last_stage': result['last_stage'],
                    'error_code': result['error_code'],
                    'full_workload_completed': result['full_workload_completed'], **F.STATE}).decode(), end='')
    return 0 if result['full_workload_completed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
