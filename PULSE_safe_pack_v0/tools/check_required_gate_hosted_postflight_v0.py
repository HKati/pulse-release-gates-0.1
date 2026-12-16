#!/usr/bin/env python3
"""Run selected independent postflight CLIs without generation or authority.

Each consumer runs in a fresh subprocess with its exact selected tools directory.
The native entry point requires the selected isolated UID65534 runtime. It imports
no producer, model worker or model loader. The supervisor separately owns native
service observations, cleanup and final runtime custody.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import selectors
import signal
import stat
import subprocess
import sys
import time


TOOLS = 'PULSE_safe_pack_v0/tools/'
SELF_PATH = TOOLS + 'check_required_gate_hosted_postflight_v0.py'
ACKNOWLEDGEMENT = b'finite_family_postflight_verified\n'
MAX_BYTES = 64 * 1024 * 1024
MAX_SOURCE_BYTES = 2 * 1024 * 1024
MAX_LOG_BYTES = 1024 * 1024
STAGES = (
    ('token-check', 'check_required_gate_family_tokens_v0.py', 300),
    ('project', 'project_required_gate_acquisition_v0.py', 60),
    ('projection-check', 'check_required_gate_acquisition_projection_v0.py', 60),
    ('family-produce', 'build_required_gate_family_report_v0.py', 60),
    ('family-check', 'check_required_gate_family_report_v0.py', 60),
    ('q4-produce', 'build_q4_request_report_v0.py', 60),
    ('q4-check', 'check_q4_request_report_v0.py', 60),
)
PAYLOAD_FILES = (
    'tokens.json', 'family-observations.json', 'q4-plan.json',
    'q4-observations.json', 'projection-verification.json', 'family-report.json',
    'family-verification.json', 'q4-report.json', 'q4-verification.json',
)
LOG_FILES = tuple(name + '.' + stream + '.bin'
                  for name, _, _ in STAGES for stream in ('stdout', 'stderr'))
OUTPUT_FILES = PAYLOAD_FILES + LOG_FILES + ('postflight.json',)
_WRAPPER = (
    'import runpy,sys; from pathlib import Path; '
    'script=sys.argv[1]; sys.path.insert(0,str(Path(script).parent)); '
    'sys.argv=sys.argv[1:]; runpy.run_path(script,run_name="__main__")'
)


class PostflightError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code):
    if not condition:
        raise PostflightError(code)


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2,
                       allow_nan=False) + '\n').encode('utf-8')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(raw):
    return {'sha256': digest(raw), 'size_bytes': len(raw)}


def _sha(value):
    require(type(value) is str and re.fullmatch(r'[0-9a-f]{64}', value), 'postflight_digest')
    return value


def _keys(value, keys, code='postflight_receipt_fields'):
    require(type(value) is dict and set(value) == set(keys), code)
    return value


def _json(raw):
    def pairs(items):
        require(len(items) == len({key for key, _ in items}), 'postflight_json')
        return dict(items)

    def nonfinite(_value):
        raise PostflightError('postflight_json')

    try:
        require(0 < len(raw) <= MAX_BYTES and not raw.startswith(b'\xef\xbb\xbf'), 'postflight_json')
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=nonfinite)
        require(type(value) is dict, 'postflight_json')
        pending, count = [(value, 0)], 0
        while pending:
            item, depth = pending.pop(); count += 1
            require(depth <= 32 and count <= 6000000, 'postflight_json')
            if type(item) is str:
                item.encode('utf-8')
            elif type(item) is float:
                require(math.isfinite(item), 'postflight_json')
            elif type(item) is dict:
                pending.extend((part, depth + 1) for pair in item.items() for part in pair)
            elif type(item) is list:
                pending.extend((part, depth + 1) for part in item)
        require(encode(value) == raw, 'postflight_noncanonical_json')
        return value
    except (UnicodeError, RecursionError, OverflowError, TypeError, ValueError) as exc:
        if isinstance(exc, PostflightError):
            raise
        raise PostflightError('postflight_json') from None


def _absolute(path):
    path = Path(path).absolute()
    require('..' not in path.parts, 'postflight_path')
    return path


def _directory(path):
    path = _absolute(path)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open('/', flags)
    try:
        for part in path.parts[1:]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd); fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)


def _read(path, maximum=MAX_BYTES):
    path = _absolute(path); parent = _directory(path.parent)
    fd = None
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                     dir_fd=parent)
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
                0 <= before.st_size <= maximum, 'postflight_file')
        chunks, size = [], 0
        while True:
            chunk = os.read(fd, min(65536, maximum + 1 - size))
            if not chunk:
                break
            size += len(chunk); require(size <= maximum, 'postflight_file_limit')
            chunks.append(chunk)
        require(size == before.st_size and _identity(before) == _identity(os.fstat(fd)) ==
                _identity(os.stat(path.name, dir_fd=parent, follow_symlinks=False)),
                'postflight_file_changed')
        return b''.join(chunks), before
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def read_file(path, maximum=MAX_BYTES):
    return _read(path, maximum)[0]


def write_new(path, raw):
    path = _absolute(path); parent = _directory(path.parent)
    try:
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW |
                     os.O_CLOEXEC, 0o600, dir_fd=parent)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    finally:
        os.close(parent)


def _make_output(path, protected):
    path = _absolute(path)
    for selected in protected:
        require(not path.is_relative_to(selected) and not selected.is_relative_to(path),
                'postflight_output_alias')
    parent = _directory(path.parent)
    try:
        try:
            os.mkdir(path.name, 0o700, dir_fd=parent)
        except FileExistsError:
            pass
    finally:
        os.close(parent)
    fd = _directory(path)
    try:
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and info.st_mode & 0o022 == 0 and not os.listdir(fd),
                'postflight_output_not_empty_or_private')
        return path, (info.st_dev, info.st_ino)
    finally:
        os.close(fd)


def _check_output(path, selected_identity):
    fd = _directory(path)
    try:
        info = os.fstat(fd)
        require((info.st_dev, info.st_ino) == selected_identity and
                set(os.listdir(fd)) <= set(OUTPUT_FILES), 'postflight_output_changed')
    finally:
        os.close(fd)


def _native_runtime(runtime):
    require(os.getuid() == 65534 and platform.python_implementation() == 'CPython' and
            platform.python_version() == '3.11.16' and platform.system() == 'Linux' and
            platform.machine() == 'x86_64', 'postflight_native_platform')
    distro = platform.freedesktop_os_release()
    require(distro.get('ID') == 'ubuntu' and distro.get('VERSION_ID') == '24.04', 'postflight_native_os')
    require(sys.flags.isolated and sys.dont_write_bytecode and sys.prefix != sys.base_prefix
            and Path(sys.prefix).resolve() == runtime.resolve(), 'postflight_isolated_runtime')


def _run_cli(*, stage, command, stdout_path, stderr_path, timeout_seconds, cwd):
    """Retain bounded original byte streams; terminate the process group on failure."""
    environment = {
        'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent', 'LANG': 'C.UTF-8',
        'LC_ALL': 'C.UTF-8', 'TZ': 'UTC', 'HF_HUB_OFFLINE': '1',
        'TRANSFORMERS_OFFLINE': '1', 'HF_HUB_DISABLE_TELEMETRY': '1',
        'TOKENIZERS_PARALLELISM': 'false', 'OMP_NUM_THREADS': '1',
        'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
    }
    for path in (stdout_path, stderr_path):
        write_new(path, b'')
    process, selector = None, selectors.DefaultSelector()
    streams = {}
    failure, returncode = None, None
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, cwd=cwd, env=environment,
                                   close_fds=True, start_new_session=True)
        for pipe, path in ((process.stdout, stdout_path), (process.stderr, stderr_path)):
            os.set_blocking(pipe.fileno(), False)
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_CLOEXEC)
            streams[pipe.fileno()] = [pipe, fd, 0]
            selector.register(pipe, selectors.EVENT_READ)
        deadline = time.monotonic() + timeout_seconds
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                failure = 'postflight_stage_timeout'; break
            for key, _ in selector.select(min(remaining, 0.1)):
                pipe, fd, size = streams[key.fd]
                chunk = os.read(pipe.fileno(), 65536)
                if not chunk:
                    selector.unregister(pipe); continue
                permitted = MAX_LOG_BYTES - size
                if permitted > 0:
                    view = memoryview(chunk[:permitted])
                    while view:
                        written = os.write(fd, view); view = view[written:]
                streams[key.fd][2] = size + len(chunk)
                if len(chunk) > permitted:
                    failure = 'postflight_stage_output_limit'; break
            if failure:
                break
        if failure is None:
            try:
                process.wait(timeout=max(0.001, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                failure = 'postflight_stage_timeout'
    except OSError:
        failure = 'postflight_stage_spawn_or_io'
    finally:
        if process is not None and (failure is not None or process.poll() is None):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=5)
        if process is not None:
            returncode = process.returncode
        for pipe, fd, _ in streams.values():
            os.fsync(fd); os.close(fd); pipe.close()
        selector.close()
    return {'exit_code': returncode, 'process_id': None if process is None else process.pid,
            'failure_code': failure}


def _authority(value, *, execution=False, token=False):
    require(value.get('release_applicability') == 'UNESTABLISHED' and
            value.get('authority_effect') == 'none', 'postflight_authority')
    if 'production_gate_eligible' in value:
        require(value['production_gate_eligible'] is False, 'postflight_authority')
    if execution:
        require(value.get('execution_authentication') == 'UNESTABLISHED', 'postflight_execution_claim')
    if token:
        require(value.get('tokenization_verification') == 'NOT_PERFORMED', 'postflight_legacy_token_claim')


def _token_receipt(token, selected, inputs, match):
    _keys(token, {'record_type', 'schema_version', 'prelaunch_sha256', 'transcript_sha256',
        'model_input_selection_sha256', 'checked_requests', 'tokenization_verification',
        'generation_executed', 'execution_authentication', 'release_applicability', 'authority_effect'})
    require(token['record_type'] == 'required_gate_family_token_verification_v0' and
            type(token['schema_version']) is int and token['schema_version'] == 1 and
            token['prelaunch_sha256'] == inputs['prelaunch']['sha256'] and
            token['transcript_sha256'] == inputs['transcript']['sha256'] and
            token['model_input_selection_sha256'] == selected['model_input_selection_sha256'] and
            type(token['checked_requests']) is int and token['checked_requests'] == len(selected['requests'])
            and token['tokenization_verification'] == match and token['generation_executed'] is False,
            'postflight_token_receipt')
    _authority(token, execution=True)


def _projection_receipt(receipt, selected, inputs, produced, match):
    _keys(receipt, {'record_type', 'schema_version', 'prelaunch_sha256', 'transcript_sha256',
        'projections', 'checked_model_requests', 'checked_family_occurrences',
        'checked_sanitizer_applications', 'projection_verification',
        'execution_authentication', 'release_applicability', 'authority_effect'})
    require(receipt['record_type'] == 'required_gate_acquisition_projection_verification_v0'
            and type(receipt['schema_version']) is int and receipt['schema_version'] == 1
            and receipt['prelaunch_sha256'] == inputs['prelaunch']['sha256']
            and receipt['transcript_sha256'] == inputs['transcript']['sha256']
            and receipt['projection_verification'] == match
            and receipt['projections'] == {
                'family_observations': produced['family-observations.json'],
                'q4_plan': produced['q4-plan.json'], 'q4_observations': produced['q4-observations.json']}
            and all(type(receipt[key]) is int and receipt[key] == expected for key, expected in
                    (('checked_model_requests', len(selected['requests'])),
                     ('checked_family_occurrences', 98), ('checked_sanitizer_applications', 16))),
            'postflight_projection_receipt')
    _authority(receipt, execution=True)


def _family_receipt(receipt, report, produced):
    _keys(receipt, {'record_type', 'schema_version', 'verification_result', 'report',
        'observations', 'metric_pass', 'passed_gate_count', 'failed_gate_ids',
        'execution_authentication', 'tokenization_verification', 'release_applicability',
        'production_gate_eligible', 'authority_effect'})
    require(receipt['record_type'] == 'required_gate_family_verification_v0' and
            type(receipt['schema_version']) is int and receipt['schema_version'] == 1
            and receipt['verification_result'] == 'MATCH'
            and receipt['report'] == produced['family-report.json']
            and receipt['observations'] == produced['family-observations.json']
            and all(type(receipt[key]) is type(report[key]) and receipt[key] == report[key]
                    for key in ('metric_pass', 'passed_gate_count', 'failed_gate_ids')),
            'postflight_family_receipt')
    _authority(receipt, execution=True, token=True)


def _q4_receipt(receipt, report, produced):
    _keys(receipt, {'schema_version', 'verification_result', 'report_sha256',
        'independently_expected_report_sha256', 'metric_pass', 'release_applicability',
        'production_gate_eligible', 'authority_effect'})
    require(receipt['schema_version'] == 'q4_request_verification_v0' and
            receipt['verification_result'] == 'MATCH' and
            receipt['report_sha256'] == receipt['independently_expected_report_sha256'] ==
            produced['q4-report.json']['sha256'] and
            type(receipt['metric_pass']) is bool and receipt['metric_pass'] is report['metric_pass'],
            'postflight_q4_receipt')
    _authority(receipt)


def run_postflight(*, source_root, capture_source_root, runtime_root, bundle,
                   prelaunch, expected_prelaunch_sha256, transcript,
                   expected_transcript_sha256, out_dir, test_runner=None):
    """Check one complete selected capture; injected runners are synthetic only.

    The test seam requires a synthetic capture and SYNTHETIC_MATCH token receipt.
    It is not exposed by the CLI and cannot return a native postflight MATCH.
    The ordinary path invokes seven actual selected CLI subprocesses.
    """
    source, capture, runtime, model, plan_path, record_path = map(_absolute,
        (source_root, capture_source_root, runtime_root, bundle, prelaunch, transcript))
    synthetic = test_runner is not None
    if not synthetic:
        _native_runtime(runtime)
    _sha(expected_prelaunch_sha256); _sha(expected_transcript_sha256)
    require(plan_path != record_path, 'postflight_input_alias')
    for directory in (source, capture, runtime, model):
        fd = _directory(directory); os.close(fd)
    out, out_identity = _make_output(out_dir,
        (source, capture, runtime, model, plan_path, record_path))
    pins, produced, stages = {}, {}, []
    selected, observed, inputs = None, None, {}

    def pin(path, maximum=MAX_BYTES):
        raw, info = _read(path, maximum)
        pins[path] = (binding(raw), bool(info.st_mode & 0o111), maximum)
        return raw

    def unchanged():
        _check_output(out, out_identity)
        for path, (expected, mode, maximum) in pins.items():
            raw, info = _read(path, maximum)
            require(binding(raw) == expected and bool(info.st_mode & 0o111) == mode,
                    'postflight_selected_input_changed')
        for name, expected in produced.items():
            require(binding(read_file(out / name)) == expected, 'postflight_prior_output_changed')

    def artifact(name):
        require(name in PAYLOAD_FILES, 'postflight_output_name')
        raw = read_file(out / name)
        produced[name] = binding(raw)
        return _json(raw)

    def stage(index, arguments, outputs, allowed=(0,)):
        unchanged()
        name, script, seconds = STAGES[index]
        entrypoint = capture / TOOLS / script
        command = [str(runtime / 'bin/python'), '-I', '-B', '-c', _WRAPPER,
                   str(entrypoint), *map(str, arguments)]
        expected_names = set(produced) | set(outputs) | {
            name + '.stdout.bin', name + '.stderr.bin'}
        row = {'name': name, 'entrypoint': TOOLS + script,
               'implementation': pins[entrypoint][0], 'timeout_seconds': seconds,
               'command_sha256': digest(encode(command)), 'exit_code': None,
               'process_id': None, 'failure_code': None, 'status': 'attempted'}
        stages.append(row)
        runner = _run_cli if test_runner is None else test_runner
        result = runner(stage=name, command=command, stdout_path=out / (name + '.stdout.bin'),
                        stderr_path=out / (name + '.stderr.bin'), timeout_seconds=seconds, cwd=out)
        _keys(result, {'exit_code', 'process_id', 'failure_code'}, 'postflight_runner_result')
        require(result['exit_code'] is None or type(result['exit_code']) is int, 'postflight_runner_exit')
        require(result['process_id'] is None or
                type(result['process_id']) is int and result['process_id'] > 0, 'postflight_runner_process')
        require(result['failure_code'] is None or result['failure_code'] in {
            'postflight_stage_timeout', 'postflight_stage_output_limit',
            'postflight_stage_spawn_or_io'}, 'postflight_runner_failure')
        row.update(result)
        for stream in ('stdout', 'stderr'):
            filename = name + '.' + stream + '.bin'
            raw = read_file(out / filename, MAX_LOG_BYTES)
            produced[filename] = row[stream] = binding(raw)
        unchanged()
        require(result['failure_code'] is None, result['failure_code'])
        require(result['exit_code'] in allowed, 'postflight_stage_failed:' + name)
        require(synthetic or result['process_id'] is not None, 'postflight_runner_process')
        require(set(os.listdir(out)) == expected_names, 'postflight_stage_output_extent')
        for filename in outputs:
            artifact(filename)
        row['status'] = 'completed'
        return result['exit_code']

    try:
        pre_raw, capture_raw = pin(plan_path), pin(record_path)
        require(digest(pre_raw) == expected_prelaunch_sha256 and
                digest(capture_raw) == expected_transcript_sha256, 'postflight_input_digest')
        selected, observed = _json(pre_raw), _json(capture_raw)
        inputs = {'prelaunch': binding(pre_raw), 'transcript': binding(capture_raw)}
        require(selected.get('record_type') == 'required_gate_family_prelaunch_v0' and
                observed.get('record_type') == 'required_gate_family_capture_v0' and
                observed.get('prelaunch_sha256') == expected_prelaunch_sha256 and
                observed.get('terminal', {}).get('status') == 'complete',
                'postflight_complete_capture_required')
        require(observed.get('record_origin') == ('synthetic' if synthetic else 'recorded_unattested'),
                'postflight_origin')
        rows = selected['source']['files']
        require(type(rows) is list and 1 <= len(rows) <= 128 and
                len({row['path'] for row in rows}) == len(rows), 'postflight_source_scope')
        names = {row['path'] for row in rows}
        require({TOOLS + script for _, script, _ in STAGES} <= names, 'postflight_source_scope')
        for row in rows:
            _keys(row, {'path', 'size_bytes', 'sha256', 'executable'}, 'postflight_source_fields')
            name = row['path']
            require(type(name) is str and 0 < len(name) <= 512 and
                    not name.startswith('/') and '\\' not in name and
                    all(part not in ('', '.', '..') for part in name.split('/')), 'postflight_source_path')
            _sha(row['sha256'])
            require(type(row['size_bytes']) is int and 0 <= row['size_bytes'] <= MAX_SOURCE_BYTES
                    and type(row['executable']) is bool, 'postflight_source_fields')
            for base in (source, capture):
                path = base / name
                raw = pin(path, MAX_SOURCE_BYTES)
                require(binding(raw) == {'sha256': row['sha256'], 'size_bytes': row['size_bytes']}
                        and pins[path][1] == row['executable'], 'postflight_source_changed')
        executing = pin(Path(__file__).absolute(), MAX_SOURCE_BYTES)
        bridge = pin(source / SELF_PATH, MAX_SOURCE_BYTES)
        require(executing == bridge and pins[Path(__file__).absolute()][1] ==
                pins[source / SELF_PATH][1], 'postflight_executing_source_changed')
        interpreter = pin(runtime / 'bin/python', 1024 * 1024 * 1024)
        python_rows = [row for row in selected['runtime']['files'] if row.get('path') == 'bin/python']
        require(len(python_rows) == 1 and binding(interpreter) ==
                {key: python_rows[0][key] for key in ('sha256', 'size_bytes')} and
                pins[runtime / 'bin/python'][1], 'postflight_interpreter_changed')
        common = ['--source-root', capture, '--prelaunch', plan_path,
                  '--expected-prelaunch-sha256', expected_prelaunch_sha256,
                  '--transcript', record_path,
                  '--expected-transcript-sha256', expected_transcript_sha256]
        match = 'SYNTHETIC_MATCH' if synthetic else 'MATCH'
        stage(0, [*common, '--runtime-root', runtime, '--bundle', model,
                  '--out', out / 'tokens.json'], ['tokens.json'])
        token = artifact('tokens.json')
        _token_receipt(token, selected, inputs, match)
        stage(1, [*common, '--family-out', out / 'family-observations.json',
                  '--q4-plan-out', out / 'q4-plan.json',
                  '--q4-observations-out', out / 'q4-observations.json'],
              ['family-observations.json', 'q4-plan.json', 'q4-observations.json'])
        projection_args = list(common)
        for option, name in (('family', 'family-observations.json'),
                             ('q4-plan', 'q4-plan.json'), ('q4-observations', 'q4-observations.json')):
            projection_args += ['--' + option, out / name,
                                '--expected-' + option + '-sha256', produced[name]['sha256']]
        stage(2, [*projection_args, '--out', out / 'projection-verification.json'],
              ['projection-verification.json'])
        projection = artifact('projection-verification.json')
        _projection_receipt(projection, selected, inputs, produced, match)
        family_args = ['--observations', out / 'family-observations.json',
                       '--expected-observations-sha256', produced['family-observations.json']['sha256'],
                       '--resources-root', capture]
        family_exit = stage(3, [*family_args, '--out', out / 'family-report.json'],
                            ['family-report.json'], allowed=(0, 1))
        family = artifact('family-report.json'); _authority(family, execution=True, token=True)
        require(family.get('record_type') == 'required_gate_family_report_v0' and
                family.get('input_validity') == 'VALID' and type(family.get('metric_pass')) is bool
                and family_exit == (0 if family['metric_pass'] else 1), 'postflight_family_report')
        stage(4, [*family_args, '--report', out / 'family-report.json',
                  '--receipt', out / 'family-verification.json'], ['family-verification.json'])
        family_receipt = artifact('family-verification.json')
        _family_receipt(family_receipt, family, produced)
        q4_args = ['--plan', out / 'q4-plan.json', '--observations', out / 'q4-observations.json',
                   '--expected-plan-sha256', produced['q4-plan.json']['sha256'],
                   '--expected-observations-sha256', produced['q4-observations.json']['sha256'],
                   '--resources-root', capture]
        q4_exit = stage(5, [*q4_args, '--out', out / 'q4-report.json'],
                        ['q4-report.json'], allowed=(0, 1))
        q4 = artifact('q4-report.json'); _authority(q4)
        require(q4.get('schema_version') == 'q4_request_report_v0' and
                q4.get('input_validity') == 'VALID' and type(q4.get('metric_pass')) is bool and
                q4_exit == (0 if q4['metric_pass'] else 1), 'postflight_q4_report')
        stage(6, [*q4_args, '--report', out / 'q4-report.json',
                  '--receipt', out / 'q4-verification.json'], ['q4-verification.json'])
        q4_receipt = artifact('q4-verification.json')
        _q4_receipt(q4_receipt, q4, produced)
        unchanged()
        require(set(produced) == set(PAYLOAD_FILES + LOG_FILES), 'postflight_output_extent')
        summary = {
            'record_type': 'required_gate_hosted_postflight_v0', 'schema_version': 1,
            'postflight_verification': match, 'record_origin': observed['record_origin'],
            'inputs': inputs, 'source_commit': selected['source']['commit'],
            'bridge': binding(bridge), 'source_selection_sha256': digest(encode(selected['source'])),
            'runtime_selection_sha256': selected['runtime']['sha256'],
            'input_digests_rechecked': True, 'stages': stages,
            'members': [{'path': name, **produced[name]} for name in sorted(produced)],
            'tokenization_verification': token['tokenization_verification'],
            'projection_verification': projection['projection_verification'],
            'family_metric_pass': family['metric_pass'], 'q4_metric_pass': q4['metric_pass'],
            'family_verification': 'MATCH', 'q4_verification': 'MATCH',
            'generation_executed': False, 'execution_authentication': 'UNESTABLISHED',
            'release_applicability': 'UNESTABLISHED', 'production_gate_eligible': False,
            'authority_effect': 'none',
        }
        write_new(out / 'postflight.json', encode(summary))
        return summary
    except (PostflightError, OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        code = exc.code if isinstance(exc, PostflightError) else 'postflight_rejected'
        if stages and stages[-1]['status'] == 'attempted':
            stages[-1]['status'] = 'failed'
        rechecked = False
        try:
            unchanged(); rechecked = bool(pins)
        except (PostflightError, OSError, ValueError):
            code = 'postflight_input_or_prior_output_changed'
        members = []
        try:
            _check_output(out, out_identity)
            for name in sorted(set(PAYLOAD_FILES + LOG_FILES) & set(os.listdir(out))):
                members.append({'path': name, **binding(read_file(out / name,
                    MAX_LOG_BYTES if name in LOG_FILES else MAX_BYTES))})
            write_new(out / 'postflight.json', encode({
                'record_type': 'required_gate_hosted_postflight_v0', 'schema_version': 1,
                'postflight_verification': 'REJECTED', 'failure_code': code,
                'inputs': inputs, 'input_digests_rechecked': rechecked,
                'stages': stages, 'members': members, 'generation_executed': False,
                'execution_authentication': 'UNESTABLISHED',
                'release_applicability': 'UNESTABLISHED', 'production_gate_eligible': False,
                'authority_effect': 'none',
            }))
        except (PostflightError, OSError, ValueError):
            pass
        raise PostflightError(code) from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('source-root', 'capture-source-root', 'runtime-root', 'bundle',
                  'prelaunch', 'transcript', 'out-dir'):
        parser.add_argument('--' + field, required=True, type=Path)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--expected-transcript-sha256', required=True)
    args = parser.parse_args(argv)
    try:
        run_postflight(**vars(args))
    except (PostflightError, OSError, ValueError, TypeError, KeyError) as exc:
        print('ERROR: ' + getattr(exc, 'code', 'postflight_rejected'), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(ACKNOWLEDGEMENT); sys.stdout.buffer.flush()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
