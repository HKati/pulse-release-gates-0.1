#!/usr/bin/env python3
"""Owner-dispatched bounded native Qwen qualification; four unscored probes.

Selected code runs only in externally observed, network-isolated systemd
services. The unchanged generic Q2 service barrier/installer is reused, while
the Qwen source, preparation, worker, checker and results have separate bindings.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import uuid


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ValueError('native_control_module_unavailable')
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


N = load(Path(__file__).with_name('next_reference_native_contract_v0.py'), '_next_supervisor_contract_v0')
C = N.C
ROOT = Path(__file__).resolve().parents[1]
H = load(ROOT / 'PULSE_safe_pack_v0/tools/qualify_q2_reference_runtime_v0.py', '_next_generic_service_v0')
I = load(Path(__file__).with_name('intake_next_reference_preparation_v0.py'), '_next_supervisor_intake_v0')
SELF = 'tools/qualify_next_reference_native_runtime_v0.py'
CHECKER = 'tools/check_next_reference_native_runtime_v0.py'
WORKER = 'tools/run_next_reference_subject_v0.py'
MAX_RECORD = 16 * 1024 * 1024


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
    with path.open('xb') as stream: stream.write(raw)
    path.chmod(0o644)


def git(repo, args):
    result = subprocess.run(['/usr/bin/git', '--no-replace-objects', '-c',
        'safe.directory=' + str(repo), '-c', 'core.hooksPath=/dev/null',
        '-c', 'protocol.allow=never', '-C', str(repo), *args],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
        env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'GIT_CONFIG_NOSYSTEM': '1',
             'GIT_CONFIG_GLOBAL': '/dev/null'})
    C.require(result.returncode == 0 and len(result.stdout) <= C.MAX_SOURCE_BYTES,
              'native_git_source_read')
    return result.stdout


def check_context(repo, expected, env):
    C.require(os.geteuid() == 0, 'native_supervisor_requires_root')
    C.require(type(expected) is str and re.fullmatch(r'[a-f0-9]{40}', expected), 'native_source_sha')
    fixed = {'GITHUB_REPOSITORY': C.REPOSITORY, 'GITHUB_EVENT_NAME': 'workflow_dispatch',
             'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': 'HKati',
             'GITHUB_TRIGGERING_ACTOR': 'HKati', 'GITHUB_RUN_ATTEMPT': '1',
             'GITHUB_SHA': expected, 'GITHUB_WORKFLOW_SHA': expected,
             'GITHUB_WORKFLOW_REF': C.REPOSITORY + '/' + N.WORKFLOW_PATH + '@refs/heads/main',
             'ImageOS': 'ubuntu24'}
    C.require(all(env.get(k) == v for k, v in fixed.items()), 'native_owner_dispatch_context')
    C.require(platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16', 'native_python_required')
    C.require(platform.system() == 'Linux' and platform.machine() == 'x86_64', 'native_platform_required')
    release = platform.freedesktop_os_release()
    C.require(release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04', 'native_os_required')
    C.require(Path('/proc/1/comm').read_text().strip() == 'systemd' and
              Path('/sys/fs/cgroup/cgroup.controllers').is_file(), 'native_systemd_cgroup_required')
    C.require(git(repo, ['rev-parse', '--verify', 'HEAD']).decode('ascii').strip() == expected,
              'native_control_checkout')
    C.require(Path(__file__).resolve() == repo / SELF, 'native_supervisor_location')
    context = {'repository': C.REPOSITORY, 'source_commit': expected,
               'run_id': env.get('GITHUB_RUN_ID', ''), 'run_attempt': '1',
               'workflow_path': N.WORKFLOW_PATH, 'workflow_sha': expected,
               'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
               'event_name': 'workflow_dispatch', 'python_version': platform.python_version(),
               'runner_image_os': env.get('ImageOS', ''),
               'runner_image_version': env.get('ImageVersion', '')}
    N.validate_context(context)
    return context


def snapshot_sources(repo, destination, expected):
    rows = []
    for path in N.SOURCE_PATHS:
        raw = C.read_file(repo / path)
        C.require(raw == git(repo, ['cat-file', 'blob', expected + ':' + path]),
                  'native_source_checkout_bytes')
        save(destination / path, raw)
        rows.append({'path': path, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
    N.validate_source_rows(rows); H.freeze(destination)
    return rows


def copy_archive(original, target):
    a = N.ANCHOR
    C.hash_file(original, a['archive_size_bytes'], a['archive_sha256'], a['archive_size_bytes'])
    with original.open('rb') as source, target.open('xb') as destination:
        shutil.copyfileobj(source, destination, C.CHUNK_BYTES)
    target.chmod(0o644); H.freeze(target)
    C.hash_file(target, a['archive_size_bytes'], a['archive_sha256'], a['archive_size_bytes'])


def verify_original_receipt(original, checked, selection):
    C.require(type(original) is dict and type(checked) is dict and
              set(original) == set(checked), 'native_original_receipt_fields')
    skipped = {'check_mode', 'native_dependency_resolution_checked', 'native_dependency_resolution'}
    N.same({k: v for k, v in original.items() if k not in skipped},
           {k: v for k, v in checked.items() if k not in skipped}, 'native_original_receipt_binding')
    C.require(original['check_mode'] == 'native_dependency_resolution' and
              original['native_dependency_resolution_checked'] is True, 'native_original_resolution_missing')
    resolved = original['native_dependency_resolution']
    C.require(type(resolved) is dict and resolved.get('record_type') ==
              'next_reference_native_dependency_resolution_v0' and resolved.get('wheel_count') == 30,
              'native_original_resolution_shape')
    for key in ('offline', 'hashes_required', 'dry_run'):
        C.require(resolved.get(key) is True, 'native_original_resolution_scope')
    for key in ('installation_performed', 'model_loaded', 'inference_executed',
                'native_runtime_qualified', 'production_gate_eligible'):
        C.require(resolved.get(key) is False, 'native_original_resolution_authority')
    C.require(resolved.get('authority_effect') == 'none', 'native_original_resolution_authority')
    rows = [{'distribution': re.sub('[-_.]+', '-', row['distribution']).lower(),
             'version': row['version'], 'filename': row['filename'], 'sha256': row['sha256']}
            for row in selection['wheels']]
    N.same(resolved.get('wheels'), sorted(rows, key=lambda r: r['distribution']),
           'native_original_resolution_closure')


def preflight(original_repo, staged, sources, evidence, python, deadline):
    selection = C.load_selection(original_repo)
    C.require(git(original_repo, ['rev-parse', '--verify', 'HEAD']).decode('ascii').strip() ==
              N.ANCHOR['source_commit'], 'original_preparation_checkout')
    # Bind the original checker and its complete source roster before execution.
    for row in C.source_inventory(original_repo, selection):
        C.require(C.read_file(original_repo / row['path']) == git(original_repo,
            ['cat-file', 'blob', N.ANCHOR['source_commit'] + ':' + row['path']]),
            'original_preparation_source_bytes')
    checker = original_repo / 'tools/check_next_reference_runtime_v0.py'
    command = [str(python), '-I', '-B', str(checker), '--input-dir', str(staged / 'bundle'),
        '--repo-root', str(original_repo), '--expected-preparation-sha256', N.ANCHOR['preparation_sha256'],
        '--expected-source-sha', N.ANCHOR['source_commit'], '--expected-run-id', N.ANCHOR['run_id'],
        '--metadata-only', '--output', str(evidence / 'preparation-check.json')]
    remaining = min(180.0, deadline - time.monotonic())
    C.require(remaining > 0, 'native_preflight_deadline')
    # The old source verifier uses git without a safe.directory argument.
    # A controlled per-process entry permits this exact owner checkout under sudo.
    environment = {**H.clean_env(evidence), 'GIT_CONFIG_NOSYSTEM': '1',
                   'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_COUNT': '1',
                   'GIT_NO_REPLACE_OBJECTS': '1',
                   'GIT_CONFIG_KEY_0': 'safe.directory', 'GIT_CONFIG_VALUE_0': str(original_repo)}
    with (evidence / 'preparation-check.log').open('xb') as log:
        done = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                              env=environment, timeout=remaining)
    C.require(done.returncode == 0, 'native_preparation_checker_rejected')
    (evidence / 'preparation-check.json').chmod(0o644)
    checked = C.read_json(evidence / 'preparation-check.json')
    original_raw = C.read_file(staged / 'runtime-check.json')
    verify_original_receipt(C.strict_json(original_raw), checked, selection)
    save(evidence / 'original-runtime-check.json', original_raw)
    save(evidence / 'preparation.json', C.read_file(staged / 'bundle/preparation.json'))
    save(evidence / 'preparation.sha256', C.read_file(staged / 'preparation.sha256', 200))
    return selection


def run_phase(prefix, stage, command, work, python, evidence, deadline):
    service = H.Service(prefix, stage, command, work, python, evidence / (stage + '.log'), deadline)
    error = None; tail = b''; cleanup = None
    try:
        tail, _rc = service.complete()
    except BaseException as exc:
        error = exc
    try:
        cleanup = H.close_capture_service(service)
    except BaseException as exc:
        if error is None: error = exc
    save(evidence / (stage + '-sandbox.json'), C.encode(service.observation))
    if tail: save(evidence / (stage + '-stdout.txt'), tail)
    if cleanup is not None: save(evidence / (stage + '-cleanup.json'), C.encode(cleanup))
    if error is not None: raise error
    return service.observation


def cgroup_resources(unit):
    C.require(re.fullmatch(r'pulse-q2-[a-f0-9]{24}-captureworker\.service', unit),
              'native_resource_unit')
    root = Path('/sys/fs/cgroup/system.slice') / unit
    def content(name):
        value = (root / name).read_text(encoding='ascii')
        C.require(len(value) <= 8192, 'native_cgroup_read_bound')
        return value
    peak = content('memory.peak').strip()
    C.require(re.fullmatch(r'[1-9][0-9]{0,19}', peak), 'native_memory_peak')
    counters = {}
    for file in ('memory.events', 'cpu.stat'):
        result = {}
        for line in content(file).splitlines():
            # Linux cpu.stat can include core_sched.force_idle_usec.
            match = re.fullmatch(r'([a-z_]+(?:\.[a-z_]+)*) ([0-9]{1,20})', line)
            C.require(match and match[1] not in result, 'native_cgroup_counter')
            result[match[1]] = int(match[2])
        C.require(1 <= len(result) <= 64, 'native_cgroup_counter_count')
        counters[file] = result
    return {'memory_peak_bytes': int(peak), 'memory_events': counters['memory.events'],
            'cpu_stat': counters['cpu.stat']}


def frame(raw, expected_type, binding, index, pid):
    value = C.strict_json(raw)
    C.require(C.encode(value) == raw, 'native_frame_canonical')
    C.require(type(value) is dict and value.get('record_type') == expected_type and
              type(value.get('worker_index')) is int and value['worker_index'] == index and
              type(value.get('pid')) is int and value['pid'] == pid and value.get('scored') is False,
              'native_frame_identity')
    N.same(value.get('binding'), binding, 'native_frame_binding')
    return value


def run_worker(index, sources, bundle, venv, evidence, work, python, pre_raw, probes, deadline):
    prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
    tag = 'worker-' + str(index)
    pre = C.strict_json(pre_raw)
    binding = {key: pre[key] for key in ('profile_sha256', 'probes_sha256', 'installation_sha256')}
    binding['prelaunch_sha256'] = C.digest(pre_raw)
    begin = time.monotonic_ns()
    service = H.Service(prefix, 'captureworker', [venv / 'bin/python', '-I', '-B', sources / WORKER,
        '--source-root', sources, '--bundle', bundle, '--prelaunch', evidence / 'prelaunch.json',
        '--probes', evidence / 'probes.json', '--expected-prelaunch-sha256', C.digest(pre_raw),
        '--worker-index', str(index)], work, python, evidence / (tag + '.log'),
        min(deadline, time.monotonic() + N.LIMITS['worker_service_seconds']))
    error = None; observation = None; partial = {'worker_index': index, 'sandbox': service.observation}
    try:
        pid = service.observation['pid']
        ready_raw = service.reader.line(min(service.deadline,
            begin / 1e9 + N.LIMITS['model_load_seconds']))
        loaded = time.monotonic_ns()
        C.require(loaded - begin <= N.LIMITS['model_load_seconds'] * 10**9, 'native_model_load_deadline')
        frame(ready_raw, 'next_reference_native_ready_v0', binding, index, pid)
        save(evidence / (tag + '-ready.json'), ready_raw)
        partial.update(load_elapsed_ns=loaded - begin, ready_sha256=C.digest(ready_raw), calls=[])
        for number, probe in enumerate(probes['probes'], 1):
            start = service.send(('GO ' + str(number) + '\n').encode('ascii'))
            seconds = N.LIMITS['probe_seconds'][probe['probe_id']]
            raw = service.reader.line(min(service.deadline, start / 1e9 + seconds))
            end = time.monotonic_ns()
            C.require(0 < end - start <= seconds * 10**9, 'native_probe_deadline')
            response = frame(raw, 'next_reference_native_probe_response_v0', binding, index, pid)
            N.same({key: response.get(key) for key in ('probe_id', 'input_id', 'max_new_tokens')},
                   {key: probe[key] for key in ('probe_id', 'input_id', 'max_new_tokens')},
                   'native_response_occurrence')
            save(evidence / (tag + '-response-' + str(number) + '.json'), raw)
            partial['calls'].append({'probe_id': probe['probe_id'], 'authorization_ns': start,
                'completed_ns': end, 'elapsed_ns': end - start, 'response_sha256': C.digest(raw)})
        partial['resources'] = cgroup_resources(service.unit)
        service.send(b'STOP\n')
        _tail, rc = service.complete(empty_tail=True)
        partial['worker_exit_code'] = rc
    except BaseException as exc:
        error = exc
        if 'resources' not in partial:
            try: partial['resources'] = cgroup_resources(service.unit)
            except (OSError, ValueError): pass
    try:
        partial['cleanup'] = H.close_capture_service(service)
    except BaseException as exc:
        if error is None: error = exc
    if error is None:
        observation = {'record_type': 'next_reference_native_worker_observation_v0', **partial}
        save(evidence / (tag + '-observation.json'), C.encode(observation))
    else:
        save(evidence / (tag + '-failure.json'), C.encode({
            'record_type': 'next_reference_native_worker_failure_v0', **partial,
            'failure_type': type(error).__name__, **N.STATE}))
        raise error
    return observation


def publish(evidence, destination, report):
    inventory = []; truncated = []
    for source in sorted(evidence.rglob('*')):
        C.require(not source.is_symlink(), 'native_evidence_link')
        if source.is_dir(): continue
        relative = source.relative_to(evidence).as_posix()
        size = source.stat().st_size
        if size > MAX_RECORD and source.suffix == '.log':
            # Large stderr is diagnostic only; keep a bounded prefix and bind
            # the full observed file, never turn truncation into acceptance.
            full = C.hash_file(source, 536870912)
            with source.open('rb') as stream: raw = stream.read(65536)
            truncated.append({'path': relative, **full, 'preserved_prefix_bytes': len(raw)})
        else:
            raw = C.read_file(source, MAX_RECORD)
        save(destination / relative, raw)
        inventory.append({'path': relative, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
    report.update(evidence=inventory, truncated_diagnostics=truncated)
    save(destination / 'qualification.json', C.encode(report))


def qualify(repo, original_repo, inputs, destination, expected, confirmed):
    C.require(confirmed is True, 'native_unscored_probes_confirmation_required')
    repo = C.no_symlink_path(repo); original_repo = C.no_symlink_path(original_repo)
    inputs = C.no_symlink_path(inputs); destination = C.no_symlink_path(destination)
    C.require(not destination.exists() and destination.parent.is_dir() and
              destination != repo and repo not in destination.parents and
              destination != inputs and inputs not in destination.parents, 'native_output_not_fresh_external')
    context = check_context(repo, expected, dict(os.environ)); N.load_profile(repo)
    destination.mkdir(mode=0o755)
    stage_root = Path(tempfile.mkdtemp(prefix='pulse-next-native-', dir='/var/tmp'))
    stage_root.chmod(0o755)
    evidence = stage_root / 'evidence'; evidence.mkdir(mode=0o755)
    start = time.monotonic_ns(); deadline = time.monotonic() + N.LIMITS['supervisor_seconds']
    python = Path(sys.executable).resolve(strict=True)
    qualified = False; error_code = 'native_incomplete'; current_stage = 'source_binding'
    try:
        sources = stage_root / 'source'; rows = snapshot_sources(repo, sources, expected)
        for row in rows: save(evidence / 'source' / row['path'], C.read_file(sources / row['path']))
        save(evidence / 'host.json', C.encode({'python': platform.python_version(),
            'kernel': platform.release(), 'libc': list(platform.libc_ver()),
            'bootstrap_python': C.hash_file(python, 128 * 1024 * 1024),
            'context': context, 'authority_effect': 'none'}))
        current_stage = 'preparation_intake'
        archive = stage_root / 'original.zip'; copy_archive(inputs / 'archive.zip', archive)
        selected = C.load_selection(original_repo)
        staged = stage_root / 'prepared'; I.extract_archive(archive, staged, selected)
        preflight(original_repo, staged, sources, evidence, python, deadline)
        staged.chmod(0o755); bundle = staged / 'bundle'; H.freeze(staged)
        probes = N.construct_probes(bundle / 'source'); probes_raw = C.encode(probes)
        save(evidence / 'probes.json', probes_raw)
        prefix = 'pulse-q2-' + uuid.uuid4().hex[:24]
        current_stage = 'offline_installation'
        install = stage_root / 'install'; H.writable_directory(install)
        run_phase(prefix, 'installer', [python, '-I', '-B', '-c', H.INSTALLER,
            install, bundle / 'wheelhouse', bundle / C.LOCK_NAME, install],
            install, python, evidence, deadline)
        venv = install / 'venv'; H.freeze(venv)
        for name in ('bootstrap.json', 'bootstrap-pip.log', 'pip-report.json', 'pip-install.log'):
            save(evidence / name, C.read_file(install / name, MAX_RECORD))
        H.freeze(install); install.chmod(0o755)
        current_stage = 'installed_byte_check'
        checking = stage_root / 'installcheck'; H.writable_directory(checking)
        run_phase(prefix, 'installcheck', [python, '-I', '-B', sources / CHECKER, 'verify-installation',
            '--venv', venv, '--bundle', bundle, '--bootstrap', evidence / 'bootstrap.json',
            '--pip-report', evidence / 'pip-report.json',
            '--expected-bootstrap-sha256', C.digest(C.read_file(evidence / 'bootstrap.json', MAX_RECORD)),
            '--expected-pip-report-sha256', C.digest(C.read_file(evidence / 'pip-report.json', MAX_RECORD)),
            '--output', checking / 'installation.json'], checking, python, evidence, deadline)
        installation_raw = C.read_file(checking / 'installation.json', MAX_RECORD)
        installation = C.strict_json(installation_raw)
        C.require(C.encode(installation) == installation_raw and installation.get('record_type') ==
                  'next_reference_native_installation_check_v0', 'native_installation_receipt')
        save(evidence / 'installation.json', installation_raw); H.freeze(checking)
        pre = {'record_type': 'next_reference_native_prelaunch_v0', 'context': context,
               'source_files': rows, 'preparation_anchor': N.ANCHOR,
               'preparation_receipt_sha256': C.digest(C.read_file(evidence / 'preparation-check.json')),
               'profile_sha256': N.PROFILE_SHA256, 'probes_sha256': C.digest(probes_raw),
               'installation_sha256': C.digest(installation_raw),
               'environment_inventory_sha256': C.digest(C.encode(installation['inventory'])),
               'limits': N.LIMITS, 'state': N.STATE}
        N.validate_prelaunch(pre); pre_raw = C.encode(pre)
        save(evidence / 'prelaunch.json', pre_raw)
        observations = []
        for index in (1, 2):
            current_stage = 'worker_' + str(index)
            work = stage_root / ('worker-' + str(index)); H.writable_directory(work)
            observations.append(run_worker(index, sources, bundle, venv, evidence, work,
                                            python, pre_raw, probes, deadline))
            H.freeze(work)
        C.require(observations[0]['sandbox']['pid'] != observations[1]['sandbox']['pid'],
                  'native_worker_pid_reused')
        current_stage = 'independent_probe_check'
        decode = stage_root / 'decodecheck'; H.writable_directory(decode)
        run_phase(prefix, 'decodecheck', [venv / 'bin/python', '-I', '-B', sources / CHECKER,
            'verify-probes', '--source-root', sources, '--preparation-source-root', bundle / 'source',
            '--bundle', bundle, '--venv', venv, '--prelaunch', evidence / 'prelaunch.json',
            '--probes', evidence / 'probes.json', '--installation', evidence / 'installation.json',
            '--evidence-dir', evidence, '--output', decode / 'native-check.json',
            '--expected-prelaunch-sha256', C.digest(pre_raw), '--expected-source-sha', expected,
            '--expected-run-id', context['run_id'],
            '--expected-source-inventory-sha256', C.digest(C.encode(rows))],
            decode, python, evidence, deadline)
        checked_raw = C.read_file(decode / 'native-check.json', MAX_RECORD)
        checked = C.strict_json(checked_raw)
        C.require(C.encode(checked) == checked_raw and checked.get('native_runtime_qualified') is True
                  and checked.get('prelaunch_sha256') == C.digest(pre_raw), 'native_probe_checker_rejected')
        for key, value in N.STATE.items(): N.same(checked.get(key), value, 'native_checker_authority')
        save(evidence / 'native-check.json', checked_raw)
        C.require(time.monotonic() < deadline, 'native_total_deadline')
        qualified = True; error_code = None; current_stage = 'complete'
    except (C.RuntimeInputError, H.NativeQualificationError) as exc:
        error_code = str(exc)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        error_code = type(exc).__name__
    finally:
        report = {'record_type': 'next_reference_native_qualification_v0',
                  'status': 'qualified_for_bounded_probes' if qualified else 'blocked',
                  'native_runtime_qualified': qualified,
                  'qualification_scope': N.PROFILE['scope'], 'context': context,
                  'preparation_anchor': N.ANCHOR, 'profile_sha256': N.PROFILE_SHA256,
                  'limits': N.LIMITS, 'error_code': error_code, 'last_stage': current_stage,
                  'phase_start_ns': start, 'phase_end_ns': time.monotonic_ns(),
                  'scored_call_count': 0, 'limitations': N.PROFILE['limitations'], **N.STATE}
        try:
            publish(evidence, destination, report)
        finally:
            shutil.rmtree(stage_root)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo-root', 'preparation-source-root', 'input-dir', 'output-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--expected-source-sha', required=True)
    parser.add_argument('--confirm-unscored-probes', action='store_true')
    args = parser.parse_args(argv)
    def terminated(_signal, _frame):
        raise H.NativeQualificationError('native_interrupted')
    signal.signal(signal.SIGTERM, terminated); signal.signal(signal.SIGINT, terminated)
    try:
        result = qualify(args.repo_root, args.preparation_source_root, args.input_dir,
                         args.output_dir, args.expected_source_sha, args.confirm_unscored_probes)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        code = str(exc) if isinstance(exc, (C.RuntimeInputError, H.NativeQualificationError)) else type(exc).__name__
        print('next_reference_native_qualification_failed: ' + code, file=sys.stderr)
        return 2
    print(C.encode({'status': result['status'], 'last_stage': result['last_stage'],
                    'error_code': result['error_code'], **N.STATE}).decode(), end='')
    return 0 if result['native_runtime_qualified'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
