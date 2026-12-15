#!/usr/bin/env python3
"""Finite offline native CPU acquisition with exact selected input snapshots.

Uses unchanged Q3 Service/Lifecycle containment and cleanup. The Q3 65-second
watchdog is not armed: controller deadlines enforce each 15-second generation
under the kernel-enforced service lifetime. Local receipts are not release
eligibility or independent execution authentication.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import os
from pathlib import Path
import platform
import re
import stat
import sys
import time
import uuid

import required_gate_acquisition_io_v0 as C
from prepare_required_gate_family_acquisition_v0 import model_files

WORKER = 'PULSE_safe_pack_v0/tools/run_required_gate_family_subject_v0.py'
MAX_RAW = 1024 * 1024
READY_FIELDS = {'record_type', 'prelaunch_sha256', 'request_id', 'ordinal',
                'occurrence_id', 'system_prompt_utf8', 'user_prompt_utf8',
                'user_prompt_sha256', 'prompt_token_ids', 'parent'}
RESPONSE_FIELDS = {'record_type', 'prelaunch_sha256', 'request_id', 'ordinal',
                   'occurrence_id', 'user_prompt_sha256', 'new_token_ids',
                   'response_utf8', 'response_sha256', 'stop_reason'}


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='microseconds').replace('+00:00', 'Z')


def failure_code(exc):
    code = getattr(exc, 'code', None)
    if code is None and len(exc.args) == 1:
        code = exc.args[0]
    if type(code) is str and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,95}', code):
        return code
    if isinstance(exc, KeyboardInterrupt):
        return 'acquisition_interrupted'
    return 'acquisition_operation_failed'


def sanitizer_ids(ctx):
    return [case['planned_' + side + '_application_id']
            for case in ctx['resources']['sanitizer_cases']['cases']
            for side in ('baseline', 'variant')]


def empty_transcript(ctx, origin, wall_clock=utc_now):
    C.require(origin in ('synthetic', 'recorded_unattested'), 'acquisition_origin')
    now = wall_clock()
    return {
        'record_type': 'required_gate_family_capture_v0', 'schema_version': 1,
        'prelaunch_sha256': ctx['binding']['sha256'],
        'acquisition_id': ctx['prelaunch']['acquisition_id'],
        'record_origin': origin, 'clock': 'controller_monotonic_ns',
        'model_ready': None, 'model_records': [], 'session_end': None,
        'sanitizer_records': [],
        'terminal': {'status': 'incomplete', 'failure_code': 'acquisition_not_finished',
                     'attempted_request_id': None,
                     'attempted_sanitizer_id': None,
                     'unstarted_request_ids': [r['request_id'] for r in ctx['prelaunch']['requests']],
                     'unstarted_sanitizer_ids': sanitizer_ids(ctx)},
        'observer': {'service': {'model': None, 'sanitizer': None}, 'cleanup': None,
                     'cleanup_diagnostics': {}, 'partial_stdout_utf8': '',
                     'stderr_sha256': None, 'source_after_sha256': None,
                     'runtime_after_sha256': None,
                     'started_at_utc': now, 'finished_at_utc': now},
    }


class Controller:
    """Finite protocol driver. Test doubles are explicitly synthetic."""

    def __init__(self, ctx, start_service, lifecycle, *, origin='synthetic',
                 clock=time, wall_clock=utc_now, raw_sink=None, verify_after=None,
                 stderr_binding=None):
        self.ctx = ctx
        self.pre = ctx['prelaunch']
        self.start_service = start_service
        self.lifecycle = lifecycle
        self.clock = clock
        self.wall_clock = wall_clock
        self.raw_sink = raw_sink
        self.verify_after = verify_after
        self.stderr_binding = stderr_binding
        self.result = empty_transcript(ctx, origin, wall_clock)
        self.deadline = clock.monotonic() + self.pre['limits']['capture_seconds']
        self.services = []
        self.current_raw = bytearray()
        self.raw_bindings = []
        self.raw_sequence = 0
        self.current_stage = 'model'
        self.last_frame_received_ns = None

    def bound(self, seconds):
        return min(self.deadline, self.clock.monotonic() + seconds)

    def retain_raw(self, raw):
        if not raw:
            return
        C.require(type(raw) is bytes, 'acquisition_stdout_type')
        self.raw_sequence += 1
        name = f'{self.current_stage}-{self.raw_sequence:06d}.bin'
        if self.raw_sink is not None:
            self.raw_sink(name, raw)
        self.raw_bindings.append({'path': 'stdout/' + name, 'size_bytes': len(raw),
                                  'sha256': C.digest(raw)})
        self.current_raw.extend(raw[:max(0, MAX_RAW - len(self.current_raw))])

    def frame(self, svc, deadline, kind, names):
        deadline = min(deadline, svc.deadline, self.deadline)
        C.require(self.clock.monotonic() < deadline, 'acquisition_phase_deadline')
        raw = svc.reader.line(deadline)
        received_ns = self.clock.monotonic_ns()
        self.last_frame_received_ns = received_ns
        self.retain_raw(raw)
        C.require(received_ns <= int(deadline * 1e9), 'acquisition_phase_deadline')
        value = C.strict_json(raw)
        C.fields(value, names, 'acquisition_frame_fields')
        C.require(value['record_type'] == kind
                  and value['prelaunch_sha256'] == self.ctx['binding']['sha256'],
                  'acquisition_frame_identity')
        return value

    def identity(self, frame, selected):
        C.require(all(frame[key] == selected[key]
                      for key in ('request_id', 'ordinal', 'occurrence_id')),
                  'acquisition_slot_identity')

    def finish_service(self, svc):
        deadline = min(svc.deadline, self.bound(15))
        tail = svc.reader.finish(deadline)
        self.retain_raw(tail)
        C.require(not tail, 'acquisition_extra_worker_output')
        remaining = deadline - self.clock.monotonic()
        C.require(remaining > 0, 'acquisition_phase_deadline')
        C.require(svc.process.wait(timeout=remaining) == 0, 'acquisition_worker_failed')

    def model(self):
        svc = self.start_service('model', self.deadline)
        self.services.append(svc)
        ready = self.frame(svc, self.bound(self.pre['limits']['load_seconds']), 'model_ready',
                           {'record_type', 'prelaunch_sha256', 'model_revision',
                            'model_input_selection_sha256', 'effective_generation',
                            'runtime', 'fixed_token_map'})
        self.result['model_ready'] = ready
        try:
            C.validate_transcript(self.result, self.ctx, require_complete=False)
        except BaseException:
            self.result['model_ready'] = None
            raise
        self.current_raw.clear()
        responses = []
        for selected in self.pre['requests']:
            request_id = selected['request_id']
            terminal = self.result['terminal']
            terminal['attempted_request_id'] = request_id
            terminal['unstarted_request_ids'] = [r['request_id'] for r in
                                                 self.pre['requests'][selected['ordinal'] + 1:]]
            start = svc.send(('PREPARE ' + request_id + '\n').encode('ascii'))
            ready = self.frame(svc, min(self.deadline, start / 1e9 + self.pre['limits']['prepare_seconds']),
                               'slot_ready', READY_FIELDS)
            self.identity(ready, selected)
            C.validate_ready(ready, selected, self.ctx)
            C.require(self.clock.monotonic_ns() - start <= 15 * 10**9,
                      'acquisition_prepare_deadline')
            generated = svc.send(('GENERATE ' + request_id + '\n').encode('ascii'))
            response = self.frame(svc, min(self.deadline, generated / 1e9 +
                                          self.pre['limits']['per_generation_seconds']),
                                  'response', RESPONSE_FIELDS)
            ended = self.last_frame_received_ns
            self.identity(response, selected)
            C.require(response['user_prompt_sha256'] == ready['user_prompt_sha256'],
                      'acquisition_response_prompt_mismatch')
            record = {'request_id': request_id, 'ordinal': selected['ordinal'],
                      'execution_id': self.pre['acquisition_id'] + '.model.' + str(selected['ordinal']),
                      'terminal_status': 'completed', 't_start_ns': start,
                      't_generate_ns': generated, 't_end_ns': ended,
                      'ready': ready, 'response': response}
            self.result['model_records'].append(record)
            terminal['attempted_request_id'] = None
            try:
                C.validate_transcript(self.result, self.ctx, require_complete=False)
            except BaseException:
                self.result['model_records'].pop()
                terminal['attempted_request_id'] = request_id
                raise
            responses.append(response)
            self.current_raw.clear()
        svc.send(b'FINISH\n')
        end = self.frame(svc, self.bound(15), 'session_end',
                         {'record_type', 'prelaunch_sha256', 'completed_count', 'response_frames_sha256'})
        C.require(type(end['completed_count']) is int
                  and end['completed_count'] == len(responses)
                  and end['response_frames_sha256'] == C.digest(C.encode(responses)),
                  'acquisition_session_end_mismatch')
        self.result['session_end'] = end
        self.finish_service(svc)
        self.current_raw.clear()

    def sanitizer(self):
        self.current_stage = 'sanitizer'
        svc = self.start_service('sanitizer', self.deadline)
        self.services.append(svc)
        self.frame(svc, self.bound(self.pre['limits']['load_seconds']), 'sanitizer_ready',
                   {'record_type', 'prelaunch_sha256'})
        self.current_raw.clear()
        ids = sanitizer_ids(self.ctx)
        for ordinal, application_id in enumerate(ids):
            terminal = self.result['terminal']
            terminal['attempted_sanitizer_id'] = application_id
            terminal['unstarted_sanitizer_ids'] = ids[ordinal + 1:]
            execution_id = self.pre['acquisition_id'] + '.sanitizer.' + str(ordinal)
            started = svc.send(('SANITIZE ' + application_id + ' ' + execution_id + '\n').encode('ascii'))
            value = self.frame(svc, min(self.deadline, started / 1e9 + 15), 'sanitizer_response',
                               {'record_type', 'prelaunch_sha256', 'record'})
            record = value['record']
            C.require(type(record) is dict and record.get('application_id') == application_id
                      and record.get('execution_id') == execution_id,
                      'acquisition_sanitizer_identity')
            self.result['sanitizer_records'].append(record)
            terminal['attempted_sanitizer_id'] = None
            try:
                C.validate_transcript(self.result, self.ctx, require_complete=False)
            except BaseException:
                self.result['sanitizer_records'].pop()
                terminal['attempted_sanitizer_id'] = application_id
                raise
            self.current_raw.clear()
        svc.send(b'FINISH\n')
        end = self.frame(svc, self.bound(15), 'sanitizer_session_end',
                         {'record_type', 'prelaunch_sha256', 'completed_count', 'records_sha256'})
        C.require(type(end['completed_count']) is int and end['completed_count'] == 16
                  and end['records_sha256'] == C.digest(C.encode(self.result['sanitizer_records'])),
                  'acquisition_sanitizer_end_mismatch')
        self.finish_service(svc)
        self.current_raw.clear()

    def run(self):
        failed = None
        try:
            self.model()
            self.sanitizer()
        except BaseException as exc:
            failed = failure_code(exc)
        finally:
            services = getattr(self.lifecycle, 'services', self.services)
            observations = [svc.observation for svc in services if svc.observation is not None]
            self.result['observer']['service'] = {
                'model': observations[0] if observations else None,
                'sanitizer': observations[1] if len(observations) > 1 else None}
            for svc in services:
                reader = getattr(svc, 'reader', None)
                pending = getattr(reader, 'buffer', b'')
                if pending:
                    try:
                        self.retain_raw(pending)
                    except BaseException as exc:
                        failed = failed or failure_code(exc)
            try:
                cleanup = self.lifecycle.cleanup()
                self.result['observer']['cleanup'] = cleanup
                if cleanup.get('cleanup_complete') is not True:
                    failed = failed or 'acquisition_cleanup_unverified'
            except BaseException as exc:
                failed = failed or 'acquisition_cleanup_unverified'
                self.result['observer']['cleanup'] = {'cleanup_complete': False,
                                                       'errors': [failure_code(exc)]}
            self.result['observer']['cleanup_diagnostics'] = {
                'lifecycle': getattr(self.lifecycle, 'cleanup_details', {}),
                'raw_stdout': self.raw_bindings,
                'attempted_sanitizer_id': self.result['terminal']['attempted_sanitizer_id'],
            }
            if self.verify_after is not None:
                try:
                    source_sha, runtime_sha = self.verify_after()
                    self.result['observer']['source_after_sha256'] = source_sha
                    self.result['observer']['runtime_after_sha256'] = runtime_sha
                except BaseException as exc:
                    failed = failed or failure_code(exc)
            if self.stderr_binding is not None:
                try:
                    self.result['observer']['stderr_sha256'] = self.stderr_binding()
                except BaseException as exc:
                    failed = failed or failure_code(exc)
            raw_diagnostic = bytes(self.current_raw).decode('utf-8', errors='backslashreplace')
            self.result['observer']['partial_stdout_utf8'] = raw_diagnostic.encode('utf-8')[:MAX_RAW].decode('utf-8', errors='ignore')
            self.result['observer']['finished_at_utc'] = self.wall_clock()
        self.result['terminal']['failure_code'] = failed
        self.result['terminal']['status'] = 'incomplete' if failed else 'complete'
        try:
            C.validate_transcript(self.result, self.ctx, require_complete=failed is None)
        except BaseException as exc:
            self.result['terminal']['status'] = 'incomplete'
            self.result['terminal']['failure_code'] = failed or failure_code(exc)
        return self.result


def protected_ancestors(path):
    path = Path(path).absolute()
    for parent in (path, *path.parents):
        st = parent.lstat()
        C.require(stat.S_ISDIR(st.st_mode) and st.st_uid == 0 and st.st_gid == 0
                  and stat.S_IMODE(st.st_mode) & 0o022 == 0 and st.st_mode & 0o001,
                  'acquisition_workspace_parent_not_protected')
    C.require(not any(str(path) == prefix or str(path).startswith(prefix + '/')
                      for prefix in ('/tmp', '/var/tmp', '/home', '/root', '/run')),
              'acquisition_workspace_hidden_in_service')
    return path


def copy_selected(source, target, row, mode):
    """Copy one regular selected file without following its final symlink."""
    C.require(mode & 0o022 == 0 and mode & 0o004, 'acquisition_input_permissions')
    missing = []
    parent = target.parent
    while not parent.exists():
        missing.append(parent)
        parent = parent.parent
    for parent in reversed(missing):
        parent.mkdir(mode=0o755)
        os.chmod(parent, 0o755)
        os.chown(parent, 0, 0)
    source_fd = os.open(source, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    target_fd = None
    try:
        before = os.fstat(source_fd)
        expected_size = row.get('size_bytes', row.get('size'))
        C.require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                  and before.st_size == expected_size, 'acquisition_copy_source_rejected')
        target_fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW, mode)
        digest = hashlib.sha256()
        total = 0
        while True:
            chunk = os.read(source_fd, 1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            C.require(total <= expected_size, 'acquisition_copy_source_grew')
            digest.update(chunk)
            view = memoryview(chunk)
            while view:
                written = os.write(target_fd, view)
                C.require(written > 0, 'acquisition_copy_write_failed')
                view = view[written:]
        after = os.fstat(source_fd)
        names = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
        current = Path(source).lstat()
        C.require(all(getattr(before, k) == getattr(after, k) == getattr(current, k) for k in names)
                  and total == expected_size and digest.hexdigest() == row['sha256'],
                  'acquisition_copy_binding_changed')
        os.fchmod(target_fd, mode)
        os.fchown(target_fd, 0, 0)
        os.fsync(target_fd)
    finally:
        if target_fd is not None:
            os.close(target_fd)
        os.close(source_fd)


def qualify_host():
    C.require(os.geteuid() == 0, 'acquisition_root_supervisor_required')
    C.require(platform.system() == 'Linux' and platform.machine() == 'x86_64',
              'acquisition_machine_target')
    release = platform.freedesktop_os_release()
    C.require(release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04',
              'acquisition_os_target')
    C.require(Path('/proc/1/comm').read_text().strip() == 'systemd'
              and Path('/sys/fs/cgroup/cgroup.controllers').is_file(),
              'acquisition_systemd_cgroup_required')


def stage_inputs(ctx, *, source_root, runtime_root, bundle, workspace, prelaunch_raw):
    pre = ctx['prelaunch']
    C.require(C.source_inventory(source_root, pre['source']['commit']) == pre['source']['files'],
              'acquisition_selected_git_source_changed')
    C.verify_runtime(runtime_root, pre['runtime'])
    manifest = model_files(source_root, bundle, pre['model_input_selection_sha256'])
    workspace = Path(workspace).absolute()
    C.require(re.fullmatch(r'/[A-Za-z0-9_./-]+', str(workspace)) is not None
              and '..' not in workspace.parts, 'acquisition_workspace_path')
    protected_ancestors(workspace.parent)
    C.require(all(workspace != Path(root).absolute()
                  and Path(root).absolute() not in workspace.parents
                  for root in (source_root, runtime_root, bundle)),
              'acquisition_workspace_overlaps_input')
    workspace.mkdir(mode=0o755)
    os.chmod(workspace, 0o755)
    os.chown(workspace, 0, 0)
    staged_source, staged_runtime, staged_bundle = (workspace / name for name in ('source', 'runtime', 'bundle'))
    for directory in (staged_source, staged_runtime, staged_bundle, workspace / 'logs', workspace / 'stdout'):
        directory.mkdir(mode=0o755)
        os.chmod(directory, 0o755)
        os.chown(directory, 0, 0)
    for row in pre['source']['files']:
        copy_selected(Path(source_root) / row['path'], staged_source / row['path'],
                      row, 0o755 if row['executable'] else 0o644)
    for row in pre['runtime']['files']:
        destination = staged_runtime / row['path']
        if 'symlink' in row:
            C.require(row == {'path': 'lib64', 'symlink': 'lib'}, 'acquisition_runtime_symlink')
            destination.symlink_to('lib')
            os.lchown(destination, 0, 0)
        else:
            copy_selected(Path(runtime_root) / row['path'], destination, row, row['mode'])
    for row in manifest['files']:
        copy_selected(Path(bundle) / row['path'], staged_bundle / row['path'], row, 0o644)
    prelaunch_path = workspace / 'prelaunch.json'
    C.write_new(prelaunch_path, prelaunch_raw)
    os.chmod(prelaunch_path, 0o644)
    for mode in ('model', 'sanitizer'):
        work = workspace / (mode + '-work')
        work.mkdir(mode=0o700)
        os.chown(work, 65534, 65534)
    C.verify_source(staged_source, pre['source'])
    C.verify_runtime(staged_runtime, pre['runtime'])
    model_files(staged_source, staged_bundle, pre['model_input_selection_sha256'])
    return staged_source, staged_runtime, staged_bundle, prelaunch_path


def acquire_native(ctx, *, source_root, runtime_root, bundle, workspace, prelaunch_raw):
    qualify_host()
    staged_source, staged_runtime, staged_bundle, prelaunch_path = stage_inputs(
        ctx, source_root=source_root, runtime_root=runtime_root, bundle=bundle,
        workspace=workspace, prelaunch_raw=prelaunch_raw)
    workspace = Path(workspace).absolute()
    native_spec = importlib.util.spec_from_file_location('required_gate_bound_native_runtime_v1',
        staged_source / 'PULSE_safe_pack_v0/tools/q3_native_runtime_v1.py')
    native = importlib.util.module_from_spec(native_spec)
    native_spec.loader.exec_module(native)
    lifecycle = native.Lifecycle()

    def start(mode, deadline):
        python = staged_runtime / ctx['prelaunch']['runtime']['interpreter']
        command = [str(python), '-I', '-B', str(staged_source / WORKER),
                   '--mode', mode, '--source-root', str(staged_source),
                   '--runtime-root', str(staged_runtime), '--bundle', str(staged_bundle),
                   '--prelaunch', str(prelaunch_path), '--expected-prelaunch-sha256',
                   ctx['binding']['sha256']]
        return lifecycle.start('pulse-q3-' + uuid.uuid4().hex[:24], 'captureworker',
                               command, workspace / (mode + '-work'), python,
                               workspace / 'logs' / (mode + '.log'), deadline)

    def sink(name, raw):
        C.write_new(workspace / 'stdout' / name, raw)

    def verify_after():
        C.verify_source(staged_source, ctx['prelaunch']['source'])
        C.verify_runtime(staged_runtime, ctx['prelaunch']['runtime'])
        model_files(staged_source, staged_bundle, ctx['prelaunch']['model_input_selection_sha256'])
        return (C.digest(C.encode(ctx['prelaunch']['source'])),
                ctx['prelaunch']['runtime']['sha256'])

    def stderr_binding():
        bindings = []
        for name in ('model.log', 'sanitizer.log'):
            path = workspace / 'logs' / name
            if path.exists():
                raw = C.read_file(path, maximum=512 * 1024 * 1024)
                bindings.append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        return C.digest(C.encode(bindings))

    return Controller(ctx, start, lifecycle, origin='recorded_unattested',
                      raw_sink=sink, verify_after=verify_after,
                      stderr_binding=stderr_binding).run()


def preflight_publication(output_path, workspace):
    """Reject occupied/aliased targets before any worker can be launched.

    Exclusive final publication still detects a concurrent later occupant. The
    completed or partial capture is saved inside the fresh protected workspace
    before that publication, so a later publication failure cannot lose it.
    """
    path = Path(output_path).absolute()
    workspace = Path(workspace).absolute()
    C.require('..' not in path.parts and path != workspace and workspace not in path.parents,
              'acquisition_output_path')
    for parent in (path.parent, *path.parent.parents):
        C.require(stat.S_ISDIR(parent.lstat().st_mode), 'acquisition_output_parent_rejected')
    C.require(os.access(path.parent, os.W_OK | os.X_OK), 'acquisition_output_parent_not_writable')
    try:
        path.lstat()
    except FileNotFoundError:
        return path
    raise C.AcquisitionError('acquisition_output_already_exists')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', required=True, type=Path)
    parser.add_argument('--runtime-root', required=True, type=Path)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--prelaunch', required=True, type=Path)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--workspace', required=True, type=Path,
                        help='New directory below a root-owned protected parent, outside /tmp, /home and /run.')
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(argv)
    preserved_capture = None
    try:
        destination = preflight_publication(args.out, args.workspace)
        raw = C.read_file(args.prelaunch, expected=args.expected_prelaunch_sha256)
        ctx = C.load_prelaunch(args.source_root, raw, args.expected_prelaunch_sha256)
        C.bind_implementation(ctx, __file__, helpers=(model_files.__code__.co_filename,))
        result = acquire_native(ctx, source_root=args.source_root, runtime_root=args.runtime_root,
                                bundle=args.bundle, workspace=args.workspace, prelaunch_raw=raw)
        output = C.encode(result)
        capture_path = Path(args.workspace).absolute() / 'capture.json'
        C.write_new(capture_path, output)
        preserved_capture = capture_path
        C.write_new(destination, output)
        print(C.digest(output))
        return 0 if result['terminal']['status'] == 'complete' else 2
    except (C.AcquisitionError, OSError, ValueError, TypeError, KeyError) as exc:
        print('ERROR: ' + failure_code(exc), file=sys.stderr)
        if preserved_capture is not None:
            print('Preserved capture: ' + str(preserved_capture), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
