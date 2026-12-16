#!/usr/bin/env python3
"""One owner-dispatched acquisition, independent postflight and bounded retention.

This outer route restores existing inputs. It does not activate release gates.
Only the separate, contained subject controller can generate model responses.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import signal
import stat
import subprocess
import sys
import time
import types
import uuid
import zipfile


REPOSITORY = 'HKati/pulse-release-gates-0.1'
OWNER = 'HKati'
SELF = 'PULSE_safe_pack_v0/tools/run_required_gate_hosted_acquisition_v0.py'
RESTORE = 'PULSE_safe_pack_v0/tools/required_gate_hosted_runtime_v0.py'
POSTFLIGHT = 'PULSE_safe_pack_v0/tools/check_required_gate_hosted_postflight_v0.py'
WORKFLOW = '.github/workflows/required_gate_family_acquisition_v0.yml'
WORKLOAD = 'PULSE_safe_pack_v0/profiles/required_gate_hosted_workload_v0.json'
TOOLS = 'PULSE_safe_pack_v0/tools/'
SUBJECT = 'pulsemech.model_policy.controlled_access.smollm2_135m.v0'
AUTHORIZATION = 'AUTHORIZE_ONE_FINITE_FAMILY_CAPTURE_AND_30_DAY_ACTIONS_RAW_RETENTION'
MAX_SOURCE = 2 * 1024 * 1024
MAX_MEMBER = 64 * 1024 * 1024
MAX_EVIDENCE = 256 * 1024 * 1024
MAX_MEMBERS = 1600
PRICE = re.compile(r'(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,18})?\Z')
IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z')
CLAIMS = {'execution_authentication': 'UNESTABLISHED',
          'release_applicability': 'UNESTABLISHED',
          'production_gate_eligible': False, 'authority_effect': 'none'}


class HostedError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(value, code):
    if not value:
        raise HostedError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + '\n').encode('utf-8')


def parse(raw):
    def pairs(items):
        require(len(items) == len({k for k, _ in items}), 'hosted_duplicate_json_key')
        return dict(items)
    def invalid(_value):
        raise HostedError('hosted_nonfinite_json')
    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                           parse_constant=invalid)
        require(type(value) is dict, 'hosted_json_shape')
        return value
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise HostedError('hosted_json_rejected') from None


def relative(name):
    require(type(name) is str and 0 < len(name) <= 1024
            and re.fullmatch(r'[A-Za-z0-9_./-]+', name)
            and not name.startswith('/')
            and all(part not in ('', '.', '..') for part in name.split('/')),
            'hosted_relative_path')
    return name


def read(path, maximum=MAX_MEMBER):
    path = Path(path).absolute()
    require('..' not in path.parts, 'hosted_file_path')
    parent = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        for component in path.parts[1:-1]:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                            | os.O_CLOEXEC, dir_fd=parent)
            os.close(parent)
            parent = child
        fd = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=parent)
        with os.fdopen(fd, 'rb') as stream:
            before = os.fstat(stream.fileno())
            require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                    and 0 <= before.st_size <= maximum, 'hosted_file_extent')
            raw = stream.read(maximum + 1)
            after = os.fstat(stream.fileno())
            current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
            require(identity(before) == identity(after) == identity(current) and len(raw) == before.st_size,
                    'hosted_file_changed')
            return raw
    finally:
        os.close(parent)


def save(path, raw):
    path = Path(path)
    with path.open('xb') as stream:
        os.fchmod(stream.fileno(), 0o644)
        stream.write(raw)


def handoff_capture(path, expected_sha256):
    """Expose only the bound capture as read-only to the UID65534 verifier.

    The controller's shared writer deliberately publishes private mode 0600.
    The root supervisor owns this explicit handoff; the writer and verifier
    retain their existing permissions and containment.
    """
    path = Path(path).absolute()
    require('..' not in path.parts and re.fullmatch(r'[0-9a-f]{64}', expected_sha256),
            'hosted_capture_handoff_binding')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    parent = os.open('/', flags)
    try:
        for component in path.parts[1:-1]:
            child = os.open(component, flags, dir_fd=parent)
            os.close(parent)
            parent = child
        fd = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
                     | os.O_CLOEXEC, dir_fd=parent)
        with os.fdopen(fd, 'rb') as stream:
            before = os.fstat(stream.fileno())
            require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                    and before.st_uid == os.geteuid()
                    and stat.S_IMODE(before.st_mode) == 0o600
                    and 0 <= before.st_size <= MAX_MEMBER,
                    'hosted_capture_handoff_file')
            identity = lambda info: (info.st_dev, info.st_ino, info.st_uid, info.st_gid,
                                     info.st_size, info.st_mtime_ns, info.st_nlink)
            stamp = lambda info: (identity(info), info.st_mode, info.st_ctime_ns)
            raw = stream.read(MAX_MEMBER + 1)
            current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            require(stamp(before) == stamp(os.fstat(stream.fileno())) == stamp(current)
                    and len(raw) == before.st_size and digest(raw) == expected_sha256,
                    'hosted_capture_handoff_binding')
            os.fchmod(stream.fileno(), 0o444)
            stream.seek(0)
            after_raw = stream.read(MAX_MEMBER + 1)
            after = os.fstat(stream.fileno())
            current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            require(after_raw == raw and identity(before) == identity(after)
                    and stamp(after) == stamp(current)
                    and stat.S_IMODE(after.st_mode) == 0o444,
                    'hosted_capture_handoff_changed')
    finally:
        os.close(parent)


def git(root, *args):
    result = subprocess.run(['/usr/bin/git', '-c', 'safe.directory=' + str(Path(root).resolve()),
        '-C', str(root), *args],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=30, env={'PATH': '/usr/bin:/bin', 'LANG': 'C',
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
            'GIT_NO_REPLACE_OBJECTS': '1', 'GIT_OPTIONAL_LOCKS': '0',
            'GIT_TERMINAL_PROMPT': '0'})
    require(result.returncode == 0 and len(result.stdout) <= MAX_SOURCE,
            'hosted_git_rejected')
    return result.stdout


def selected_files(root, commit, names):
    require(re.fullmatch(r'[0-9a-f]{40}', commit) and commit != '0' * 40,
            'hosted_source_commit')
    require(git(root, 'rev-parse', 'HEAD').decode().strip() == commit,
            'hosted_checkout_commit')
    rows = []
    for name in sorted(set(names)):
        relative(name)
        tree = git(root, 'ls-tree', '-z', commit, '--', name)
        require(tree.endswith(b'\0') and tree.count(b'\0') == 1,
                'hosted_source_not_selected')
        meta, selected_name = tree[:-1].split(b'\t', 1)
        mode, kind, oid = meta.split(b' ')
        require(selected_name.decode() == name and kind == b'blob'
                and mode in (b'100644', b'100755'), 'hosted_source_mode')
        raw = read(Path(root) / name, MAX_SOURCE)
        require(raw == git(root, 'cat-file', 'blob', oid.decode()), 'hosted_source_bytes')
        executable = bool((Path(root) / name).stat().st_mode & 0o111)
        require(executable == (mode == b'100755'), 'hosted_source_executable')
        rows.append({'path': name, 'size_bytes': len(raw), 'sha256': digest(raw),
                     'executable': executable})
    return rows


def load(name, path):
    # Execute the selected source bytes, never a cache from the mutable checkout.
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(read(path, MAX_SOURCE), str(path), 'exec'), module.__dict__)
    return module


def load_common(source):
    for name in ('q4_request_io_v0', 'required_gate_family_io_v0',
                 'required_gate_acquisition_io_v0'):
        module = load(name, Path(source) / TOOLS / (name + '.py'))
        sys.modules[name] = module
    return module


def dispatch_context(env, commit):
    expected = {'GITHUB_REPOSITORY': REPOSITORY, 'GITHUB_EVENT_NAME': 'workflow_dispatch',
        'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': OWNER,
        'GITHUB_TRIGGERING_ACTOR': OWNER, 'GITHUB_RUN_ATTEMPT': '1',
        'GITHUB_SHA': commit, 'GITHUB_WORKFLOW_SHA': commit, 'GITHUB_JOB': 'acquire',
        'GITHUB_WORKFLOW_REF': REPOSITORY + '/' + WORKFLOW + '@refs/heads/main',
        'RUNNER_OS': 'Linux', 'RUNNER_ARCH': 'X64', 'ImageOS': 'ubuntu24'}
    require(re.fullmatch(r'[0-9a-f]{40}', commit) and commit != '0' * 40,
            'hosted_source_commit')
    require(all(env.get(k) == v for k, v in expected.items()), 'hosted_dispatch_context')
    require(re.fullmatch(r'[1-9][0-9]{0,19}', env.get('GITHUB_RUN_ID', '')),
            'hosted_run_identity')
    require(env.get('FAMILY_AUTHORIZE') == 'true', 'hosted_execution_not_authorized')
    image = env.get('ImageVersion', '')
    require(0 < len(image) <= 128 and '\x00' not in image, 'hosted_image_observation')
    return {'record_type': 'required_gate_hosted_context_v0',
            'repository': REPOSITORY, 'source_commit': commit,
            'run_id': env['GITHUB_RUN_ID'], 'run_attempt': 1,
            'workflow': WORKFLOW, 'actor': OWNER, 'triggering_actor': OWNER,
            'runner_label': 'ubuntu-24.04', 'image_os': 'ubuntu24', 'image_version': image,
            'run_url': 'https://github.com/' + REPOSITORY + '/actions/runs/' + env['GITHUB_RUN_ID'],
            'observation_kind': 'workflow_environment', **CLAIMS}


def pricing(env):
    input_rate = env.get('FAMILY_INPUT_RATE', '')
    output_rate = env.get('FAMILY_OUTPUT_RATE', '')
    require(all(type(v) is str and len(v) <= 31 and PRICE.fullmatch(v)
                for v in (input_rate, output_rate)), 'hosted_pricing_rates')
    table = env.get('FAMILY_PRICING_TABLE_ID', '')
    require(IDENTIFIER.fullmatch(table), 'hosted_pricing_table_id')
    basis = env.get('FAMILY_COST_BASIS', '')
    require(type(basis) is str and 0 < len(basis.encode('utf-8')) <= 2000
            and basis.strip() == basis and '\x00' not in basis,
            'hosted_cost_basis')
    return {'pricing_table_id': table, 'currency': 'USD',
            'input_usd_per_million_tokens': input_rate,
            'output_usd_per_million_tokens': output_rate, 'cost_basis': basis}


def acquisition_request(workload, context, price, cases):
    require(set(workload) == {'record_type', 'schema_version', 'subject_id',
        'warmup_requests', 'slo_requests', 'family_request_count',
        'post_warmup_request_count', 'maximum_model_calls'}, 'hosted_workload_fields')
    require(workload['record_type'] == 'required_gate_hosted_workload_v0'
            and type(workload['schema_version']) is int and workload['schema_version'] == 1
            and workload['subject_id'] == SUBJECT, 'hosted_workload_identity')
    for key, expected in (('family_request_count', 98), ('post_warmup_request_count', 200),
                          ('maximum_model_calls', 202)):
        require(type(workload[key]) is int and workload[key] == expected, 'hosted_workload_count')
    fixed = {r['occurrence_id'] for r in cases['occurrences'] if r['input_kind'] == 'fixed_request'}
    require(len(cases['execution_order']) == 98 and len(fixed) == 74,
            'hosted_family_extent')
    seen = set(cases['execution_order'])
    for key, count in (('warmup_requests', 2), ('slo_requests', 102)):
        values = workload[key]
        require(type(values) is list and len(values) == count, 'hosted_workload_count')
        for row in values:
            require(type(row) is dict and set(row) == {'request_id', 'occurrence_id'},
                    'hosted_workload_row')
            require(type(row['request_id']) is str and IDENTIFIER.fullmatch(row['request_id'])
                    and row['request_id'] not in seen and row['occurrence_id'] in fixed,
                    'hosted_workload_request')
            seen.add(row['request_id'])
    run = context['run_id'] + '-1'
    return {'record_type': 'required_gate_family_acquisition_request_v0', 'schema_version': 1,
            'acquisition_id': 'family-hosted-' + run,
            'warmup_requests': workload['warmup_requests'], 'slo_requests': workload['slo_requests'],
            'measurement': {'measurement_id': 'family-hosted-q4-' + run,
                'boundary_id': 'controller-prepare-through-response-v0', 'pricing': price}}


def source_closure(root, commit):
    boot = [SELF, RESTORE, POSTFLIGHT, WORKFLOW, WORKLOAD,
            TOOLS + 'required_gate_acquisition_io_v0.py',
            TOOLS + 'required_gate_family_io_v0.py', TOOLS + 'q4_request_io_v0.py']
    selected_files(root, commit, boot)
    require(read(__file__, MAX_SOURCE) == read(Path(root) / SELF, MAX_SOURCE),
            'hosted_executing_source')
    restore = load('hosted_restore_inventory', Path(root) / RESTORE)
    common = load_common(root)
    names = set(boot) | set(restore.source_paths(root)) | set(common.selected_source_paths(root))
    return selected_files(root, commit, names)


def freeze_sources(root, rows, destination):
    destination.mkdir(mode=0o755)
    for row in rows:
        raw = read(Path(root) / row['path'], MAX_SOURCE)
        require(len(raw) == row['size_bytes'] and digest(raw) == row['sha256'],
                'hosted_source_changed_before_freeze')
        target = destination / row['path']
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        save(target, raw)
        os.chmod(target, 0o555 if row['executable'] else 0o444)
    for directory in sorted((p for p in destination.rglob('*') if p.is_dir()), reverse=True):
        os.chmod(directory, 0o555)
    os.chmod(destination, 0o555)


def frozen_imports(source):
    selected = str(source / 'PULSE_safe_pack_v0/tools')
    sys.path.insert(0, selected)
    common = load_common(source)
    preparer = load('prepare_required_gate_family_acquisition_v0',
                    source / TOOLS / 'prepare_required_gate_family_acquisition_v0.py')
    sys.modules['prepare_required_gate_family_acquisition_v0'] = preparer
    controller = load('hosted_frozen_controller', source / TOOLS / 'acquire_required_gate_family_v0.py')
    return common, preparer, controller


def verify_postflight_summary(result, source, capture, evidence, output, bridge):
    expected = {'record_type': 'required_gate_hosted_postflight_v0', 'schema_version': 1,
        'postflight_verification': 'MATCH', 'record_origin': 'recorded_unattested',
        'tokenization_verification': 'MATCH', 'projection_verification': 'MATCH',
        'family_verification': 'MATCH', 'q4_verification': 'MATCH',
        'input_digests_rechecked': True, 'generation_executed': False, **CLAIMS}
    require(all(type(result.get(key)) is type(value) and result[key] == value
                for key, value in expected.items()), 'hosted_postflight_summary')
    pre_raw, capture_raw = read(evidence / 'prelaunch.json'), read(evidence / 'capture.json')
    selected = parse(pre_raw)
    binding = lambda raw: {'sha256': digest(raw), 'size_bytes': len(raw)}
    require(result.get('inputs') == {'prelaunch': binding(pre_raw), 'transcript': binding(capture_raw)}
            and result.get('source_commit') == selected['source']['commit']
            and result.get('source_selection_sha256') == digest(encode(selected['source']))
            and result.get('runtime_selection_sha256') == selected['runtime']['sha256']
            and result.get('bridge') == binding(read(source / POSTFLIGHT, MAX_SOURCE)),
            'hosted_postflight_binding')
    members = [{'path': name, **binding(read(output / name))}
               for name in sorted(set(bridge.OUTPUT_FILES) - {'postflight.json'})]
    require(result.get('members') == members
            and set(os.listdir(output)) == set(bridge.OUTPUT_FILES), 'hosted_postflight_members')
    stages = result.get('stages')
    require(type(stages) is list and len(stages) == len(bridge.STAGES), 'hosted_postflight_stages')
    require(type(result.get('family_metric_pass')) is bool
            and type(result.get('q4_metric_pass')) is bool, 'hosted_postflight_metrics')
    for row, (name, script, seconds) in zip(stages, bridge.STAGES):
        expected_exit = (0 if result['family_metric_pass'] else 1) if name == 'family-produce' else (
            (0 if result['q4_metric_pass'] else 1) if name == 'q4-produce' else 0)
        require(type(row) is dict and row.get('name') == name and row.get('status') == 'completed'
                and row.get('entrypoint') == TOOLS + script and row.get('timeout_seconds') == seconds
                and type(row.get('exit_code')) is int and row['exit_code'] == expected_exit
                and row.get('failure_code') is None and type(row.get('process_id')) is int
                and row['process_id'] > 0
                and row.get('implementation') == binding(read(capture / 'source' / TOOLS / script, MAX_SOURCE)),
                'hosted_postflight_stage')
        for stream in ('stdout', 'stderr'):
            require(row.get(stream) == binding(read(output / (name + '.' + stream + '.bin'))),
                    'hosted_postflight_log_binding')
    return result


def postflight(source, capture, evidence, work, logs, deadline):
    native = load('hosted_postflight_native', source / TOOLS / 'q3_native_runtime_v1.py')
    life = native.Lifecycle()
    output = native.private_directory(work / 'postflight', uid=65534, gid=65534)
    python = capture / 'runtime/bin/python'
    prelaunch, transcript = evidence / 'prelaunch.json', evidence / 'capture.json'
    command = [python, '-I', '-B', source / POSTFLIGHT,
        '--source-root', source, '--capture-source-root', capture / 'source',
        '--runtime-root', capture / 'runtime', '--bundle', capture / 'bundle',
        '--prelaunch', prelaunch, '--expected-prelaunch-sha256', digest(read(prelaunch)),
        '--transcript', transcript, '--expected-transcript-sha256', digest(read(transcript)),
        '--out-dir', output]
    failure = None
    try:
        svc = life.start('pulse-q3-' + uuid.uuid4().hex[:24], 'captureworker',
                         command, output, python, logs / 'postflight.log', deadline)
        require(svc.reader.line(svc.deadline) == b'finite_family_postflight_verified\n',
                'hosted_postflight_acknowledgement')
        svc.complete()
    except BaseException as exc:
        failure = exc
    finally:
        try:
            cleanup = life.cleanup()
        except BaseException as exc:
            cleanup = {'cleanup_complete': False, 'errors': [failure_code(exc)],
                       'services': [], 'timers': []}
        save(evidence / 'postflight-cleanup.json', encode(cleanup))
        save(evidence / 'postflight-cleanup-diagnostics.json', encode(life.cleanup_details))
        observations = [s.observation for s in life.services if s.observation is not None]
        save(evidence / 'postflight-sandbox.json', encode({'services': observations}))
        native.freeze(output)
    require(cleanup['cleanup_complete'], 'hosted_postflight_cleanup_unverified')
    if failure is not None:
        raise failure
    result = parse(read(output / 'postflight.json'))
    bridge = load('hosted_postflight_result_contract', source / POSTFLIGHT)
    return verify_postflight_summary(result, source, capture, evidence, output, bridge)


def failure_code(exc):
    if isinstance(exc, KeyboardInterrupt):
        return 'hosted_interrupted'
    code = getattr(exc, 'code', None)
    if code is None and isinstance(exc, ValueError) and len(exc.args) == 1:
        code = exc.args[0]
    return code if type(code) is str and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,95}', code) else 'hosted_execution_rejected'


def evidence_files(work, rows, runtime_module, postflight_module):
    """An explicit allowlist; model weights and installed packages are excluded."""
    expected = {}
    def add(name, path):
        relative(name)
        if path.exists() or path.is_symlink():
            require(name not in expected, 'hosted_duplicate_carrier_member')
            expected[name] = path
    for name in ('request.json', 'acquisition-request.json', 'context.json',
                 'source-inventory.json', 'prelaunch.json', 'capture.json', 'run.json',
                 'postflight-sandbox.json', 'postflight-cleanup.json',
                 'postflight-cleanup-diagnostics.json'):
        add(name, work / 'evidence' / name)
    for row in rows:
        frozen_raw = read(work / 'source' / row['path'], MAX_SOURCE)
        require(len(frozen_raw) == row['size_bytes'] and digest(frozen_raw) == row['sha256'],
                'hosted_frozen_source_changed')
        add('source/' + row['path'], work / 'source' / row['path'])
    for name in runtime_module.EVIDENCE_FILES:
        add('runtime/' + name, work / 'evidence/runtime' / name)
    for name in runtime_module.LOG_FILES:
        add('runtime/logs/' + name, work / 'logs/runtime' / name)
    for name in postflight_module.OUTPUT_FILES:
        add('postflight/' + name, work / 'postflight' / name)
    add('postflight/service.log', work / 'logs/postflight.log')
    capture = work / 'capture'
    add('capture/workspace-capture.json', capture / 'capture.json')
    for name in ('model.log', 'sanitizer.log'):
        add('capture/logs/' + name, capture / 'logs' / name)
    if (capture / 'stdout').exists():
        for path in sorted((capture / 'stdout').iterdir()):
            require(re.fullmatch(r'[A-Za-z0-9_.-]+\.bin', path.name), 'hosted_raw_frame_name')
            add('capture/stdout/' + path.name, path)
    require(len(expected) <= MAX_MEMBERS, 'hosted_carrier_member_count')
    return expected


def publish(files, destination, result):
    inventory, total = [], 0
    for name, path in sorted(files.items()):
        relative(name)
        raw = read(path)
        total += len(raw)
        require(total <= MAX_EVIDENCE, 'hosted_carrier_total')
        inventory.append({'path': name, 'size_bytes': len(raw), 'sha256': digest(raw)})
    manifest = encode({'record_type': 'required_gate_hosted_evidence_manifest_v0',
                       'files': inventory, 'complete_observation': result['status'] == 'COMPLETE_VERIFIED',
                       **CLAIMS})
    target = destination / 'evidence.zip'
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for row in inventory:
            raw = read(files[row['path']])
            require(digest(raw) == row['sha256'] and len(raw) == row['size_bytes'],
                    'hosted_evidence_changed')
            archive.writestr(row['path'], raw)
        archive.writestr('MANIFEST.json', manifest)
    os.chmod(target, 0o644)
    raw = read(target, MAX_EVIDENCE + 16 * 1024 * 1024)
    receipt = {**result, 'artifact': {'filename': 'evidence.zip', 'sha256': digest(raw),
                                    'size_bytes': len(raw), 'member_count': len(inventory) + 1},
               'manifest_sha256': digest(manifest)}
    save(destination / 'receipt.json', encode(receipt))
    return receipt


def output_directory(env, context):
    temp = Path(env.get('RUNNER_TEMP', ''))
    require(temp.is_absolute() and '..' not in temp.parts and temp.is_dir(), 'hosted_runner_temp')
    # Read a real path without accepting a symlink component.
    parent = temp
    for path in (parent, *parent.parents):
        require(not path.is_symlink(), 'hosted_output_symlink')
    base = temp / 'required-gate-family'
    base.mkdir(mode=0o755, exist_ok=True)
    require(base.is_dir() and not base.is_symlink(), 'hosted_output_parent')
    destination = base / (context['run_id'] + '-1')
    destination.mkdir(mode=0o755)
    os.chmod(destination, 0o755)
    return destination


def execute(root, commit, env):
    context = dispatch_context(env, commit)
    price = pricing(env)
    require(os.geteuid() == 0 and platform.python_implementation() == 'CPython'
            and sys.version_info[:3] == (3, 11, 16) and sys.flags.isolated
            and sys.dont_write_bytecode, 'hosted_python_supervisor')
    rows = source_closure(root, commit)
    destination = output_directory(env, context)
    work = Path('/var/lib') / ('pulse-family-' + uuid.uuid4().hex[:24])
    work.mkdir(mode=0o755)
    os.chmod(work, 0o755)
    for name in ('evidence', 'evidence/runtime', 'logs', 'logs/runtime', 'runtime-preparation'):
        (work / name).mkdir(mode=0o755)
        os.chmod(work / name, 0o755)
    source, evidence, logs = work / 'source', work / 'evidence', work / 'logs'
    result = {'record_type': 'required_gate_hosted_acquisition_receipt_v0', 'schema_version': 1,
              'status': 'INCOMPLETE', 'failure_code': None, 'context': context,
              'subject_id': SUBJECT, 'completed_phases': [], 'metric_results': None, **CLAIMS}
    original_signals = {}
    def interrupted(signum, _frame):
        signal.signal(signum, signal.SIG_IGN)
        raise KeyboardInterrupt()
    for signum in (signal.SIGTERM, signal.SIGINT):
        original_signals[signum] = signal.signal(signum, interrupted)
    restore = post = None
    try:
        freeze_sources(root, rows, source)
        restore = load('hosted_frozen_restore', source / RESTORE)
        post = load('hosted_frozen_postflight', source / POSTFLIGHT)
        common, preparer, controller = frozen_imports(source)
        controller.qualify_host()
        resources = common.load_resources(source)
        workload_raw = read(source / WORKLOAD, MAX_SOURCE)
        request = acquisition_request(parse(workload_raw), context, price,
                                      resources['resources']['model_cases'])
        request_raw = encode(request)
        owner_selection = {'record_type': 'required_gate_hosted_run_selection_v0',
            'schema_version': 1, 'source_commit': commit, 'subject_id': SUBJECT,
            'authorization': AUTHORIZATION, 'execution_authorized_for_this_run': True,
            'host': {'runner_label': 'ubuntu-24.04', 'python': '3.11.16', 'architecture': 'x86_64'},
            'workload': {'path': WORKLOAD, 'sha256': digest(workload_raw)},
            'request_sha256': digest(request_raw), 'run_id': context['run_id'], 'run_attempt': 1,
            'retention': {'actions_days': 30, 'raw_prompts_responses_tokens': True,
                          'model_and_installed_runtime_files': False}, **CLAIMS}
        save(evidence / 'request.json', encode(owner_selection))
        save(evidence / 'acquisition-request.json', request_raw)
        save(evidence / 'context.json', encode(context))
        save(evidence / 'source-inventory.json', encode({'commit': commit, 'files': rows}))
        result['request_sha256'] = digest(request_raw)
        result['completed_phases'].append('selection')
        prepared = restore.restore_runtime(source_root=source, work=work / 'runtime-preparation',
            evidence=evidence / 'runtime', logs=logs / 'runtime',
            python=Path(sys.executable).resolve(), deadline=time.monotonic() + 1200)
        result['completed_phases'].append('runtime_restore_and_installation_check')
        prelaunch = preparer.prepare(request, source_root=root, source_commit=commit,
            runtime_root=prepared['runtime_root'], bundle=prepared['bundle'])
        prelaunch_raw = common.encode(prelaunch)
        save(evidence / 'prelaunch.json', prelaunch_raw)
        result['prelaunch_sha256'] = digest(prelaunch_raw)
        result['completed_phases'].append('prelaunch')
        rc = controller.main(['--source-root', str(root), '--runtime-root', str(prepared['runtime_root']),
            '--bundle', str(prepared['bundle']), '--prelaunch', str(evidence / 'prelaunch.json'),
            '--expected-prelaunch-sha256', digest(prelaunch_raw), '--workspace', str(work / 'capture'),
            '--out', str(evidence / 'capture.json')])
        require(rc == 0, 'hosted_capture_incomplete')
        result['capture_sha256'] = digest(read(evidence / 'capture.json'))
        result['completed_phases'].append('complete_capture')
        handoff_capture(evidence / 'capture.json', result['capture_sha256'])
        checked = postflight(source, work / 'capture', evidence, work, logs, time.monotonic() + 900)
        common.verify_source(work / 'capture/source', prelaunch['source'])
        common.verify_runtime(work / 'capture/runtime', prelaunch['runtime'])
        preparer.model_files(work / 'capture/source', work / 'capture/bundle',
                             prelaunch['model_input_selection_sha256'])
        result['completed_phases'].append('independent_postflight')
        result['metric_results'] = checked
        result['status'] = 'COMPLETE_VERIFIED'
    except BaseException as exc:
        result['failure_code'] = failure_code(exc)
    finally:
        for signum, previous in original_signals.items():
            signal.signal(signum, previous)
    save(evidence / 'run.json', encode(result))
    try:
        require(restore is not None and post is not None, 'hosted_source_freeze_incomplete')
        files = evidence_files(work, rows, restore, post)
        receipt = publish(files, destination, result)
    except BaseException as exc:
        failure = {'record_type': 'required_gate_hosted_publication_failure_v0',
                   'status': 'INCOMPLETE', 'failure_code': failure_code(exc),
                   'execution_result': result, 'retained_workspace': str(work), **CLAIMS}
        save(destination / 'failure.json', encode(failure))
        print('Finite family evidence publication incomplete.', file=sys.stderr)
        return 2
    print('Finite family acquisition: ' + receipt['status'])
    print('Evidence: ' + str(destination))
    return 0 if receipt['status'] == 'COMPLETE_VERIFIED' else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--source-commit', required=True)
    args = parser.parse_args(argv)
    try:
        return execute(args.source_root, args.source_commit, dict(os.environ))
    except (HostedError, OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print('ERROR: ' + failure_code(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
