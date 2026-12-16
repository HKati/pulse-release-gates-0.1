#!/usr/bin/env python3
"""Restore the selected CPU runtime for one owner-triggered hosted acquisition.

Only reviewed repository helpers are imported by the supervisor. Model files and
wheel payloads are inspected as data; installation and its independent check run
in separate unchanged Q3 native services. This module never executes a model.
The caller binds the complete source closure, owns signals and publishes the
retained evidence after this function returns or raises.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import time
import types
import uuid

PACK = 'PULSE_safe_pack_v0/'
PROFILE = PACK + 'profiles/q3_native_capture_v1.json'
PROFILE_SHA256 = '9140a74472328d4bac49da1258575cbe200e0ded3b930212e03ec44243ac86af'
CONTRACT = PACK + 'tools/q3_native_capture_contract_v1.py'
TRANSPORT = PACK + 'tools/acquire_q3_reference_inputs_v1.py'
CHECKER = PACK + 'tools/check_q3_native_capture_v1.py'
NATIVE = PACK + 'tools/q3_native_runtime_v1.py'
HISTORICAL_IMPORT = 'tools/check_q3_historical_observation_v1.py'
LOCK = PACK + 'requirements-q2-reference-v0.lock'
MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_RECORD_BYTES = 16 * 1024 * 1024
PHASE_SECONDS = 1200
CLEANUP_SECONDS = 180
MINIMUM_FREE_BYTES = 6 * 1024**3
EVIDENCE_FILES = (
    'runtime-platform.json', 'runtime-transport.json', 'runtime-input-check.json',
    'bootstrap.json', 'pip-report.json', 'installation.json',
    'installer-sandbox.json', 'installer-cleanup.json',
    'installcheck-sandbox.json', 'installcheck-cleanup.json',
    'runtime-services.json', 'runtime-cleanup.json',
    'runtime-cleanup-diagnostics.json', 'runtime-restoration.json',
)
LOG_FILES = ('installer.log', 'installcheck.log',
             'runtime-bootstrap-pip.log', 'runtime-pip-install.log')


class RuntimeRestoreError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _need(value, code):
    if not value:
        raise RuntimeRestoreError(code)


def _read(path, maximum=MAX_RECORD_BYTES):
    """Read a bounded regular file without following any path component."""
    path = Path(os.path.abspath(path))
    parent = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    item = None
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW |
                            os.O_CLOEXEC, dir_fd=parent)
            os.close(parent)
            parent = child
        item = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW |
                       os.O_CLOEXEC, dir_fd=parent)
        before = os.fstat(item)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              before.st_size <= maximum, 'runtime_restore_file_bound')
        pieces, size = [], 0
        while True:
            block = os.read(item, min(65536, maximum + 1 - size))
            if not block:
                break
            pieces.append(block)
            size += len(block)
            _need(size <= maximum, 'runtime_restore_file_bound')
        after = os.fstat(item)
        current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        keys = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns', 'st_nlink')
        _need(size == before.st_size and all(getattr(before, key) ==
              getattr(after, key) == getattr(current, key) for key in keys),
              'runtime_restore_file_changed')
        return b''.join(pieces)
    finally:
        if item is not None:
            os.close(item)
        os.close(parent)


def _json(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            _need(key not in result, 'runtime_restore_duplicate_json_key')
            result[key] = value
        return result

    def invalid(_value):
        raise RuntimeRestoreError('runtime_restore_nonfinite_json')

    return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                      parse_constant=invalid)


def source_paths(source_root: Path) -> list[str]:
    """Return the additional restore closure without importing repository code."""
    root = Path(source_root)
    raw = _read(root / PROFILE, MAX_SOURCE_BYTES)
    _need(hashlib.sha256(raw).hexdigest() == PROFILE_SHA256,
          'runtime_restore_profile_changed')
    profile = _json(raw)
    fixed = profile.get('fixed_inputs')
    _need(type(fixed) is dict and len(fixed) == 14, 'runtime_restore_fixed_inputs')
    for name, digest in fixed.items():
        _need(type(name) is str and re.fullmatch(
            r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*', name) is not None and
            all(part not in ('.', '..') for part in name.split('/')) and
            type(digest) is str and re.fullmatch(r'[a-f0-9]{64}', digest) is not None,
            'runtime_restore_fixed_input_path')
    return sorted({PROFILE, CONTRACT, TRANSPORT, CHECKER, NATIVE,
                   HISTORICAL_IMPORT, *fixed})


def _load(source_root, relative, role):
    """Load only an absolute selected file, without package initializers."""
    path = Path(source_root) / relative
    module = types.ModuleType('required_gate_hosted_runtime_' + role)
    module.__file__ = str(path)
    exec(compile(_read(path, MAX_SOURCE_BYTES), str(path), 'exec'), module.__dict__)
    return module


def _protected_directory(path, *, traversable=True):
    path = Path(path).absolute()
    _need('..' not in path.parts, 'runtime_restore_directory_path')
    for directory in (path, *path.parents):
        info = directory.lstat()
        _need(stat.S_ISDIR(info.st_mode) and info.st_uid == info.st_gid == 0 and
              info.st_mode & 0o022 == 0, 'runtime_restore_directory_not_protected')
        if traversable:
            _need(info.st_mode & 0o001, 'runtime_restore_directory_not_traversable')
    _need(not any(str(path) == prefix or str(path).startswith(prefix + '/')
                  for prefix in ('/tmp', '/var/tmp', '/home', '/root', '/run')),
          'runtime_restore_directory_hidden')
    return path


def _inputs(source_root, work, evidence, logs, python):
    _need(os.geteuid() == 0, 'runtime_restore_root_required')
    source_root = _protected_directory(source_root)
    work = _protected_directory(work)
    evidence = _protected_directory(evidence)
    logs = _protected_directory(logs, traversable=False)
    _need(stat.S_IMODE(work.stat().st_mode) == 0o755, 'runtime_restore_work_mode')
    _need(work != source_root and work not in source_root.parents and
          source_root not in work.parents, 'runtime_restore_source_overlap')
    _need(evidence != logs and evidence != work and logs != work,
          'runtime_restore_output_overlap')
    python = Path(python).absolute()
    _need(python == python.resolve() == Path(sys.executable).resolve() and
          stat.S_ISREG(python.lstat().st_mode) and python.stat().st_mode & 0o001,
          'runtime_restore_interpreter_selection')
    targets = [work / name for name in ('runtime.zip', 'staged', 'install', 'installcheck')]
    targets += [evidence / name for name in EVIDENCE_FILES]
    targets += [logs / name for name in LOG_FILES]
    _need(all(not path.exists() and not path.is_symlink() for path in targets),
          'runtime_restore_destination_occupied')
    return source_root, work, evidence, logs, python


def _snapshot(source_root):
    result = {}
    for name in source_paths(source_root):
        path = source_root / name
        raw = _read(path, MAX_SOURCE_BYTES)
        info = path.lstat()
        _need(info.st_uid == info.st_gid == 0 and info.st_mode & 0o022 == 0 and
              info.st_mode & 0o004, 'runtime_restore_source_permissions')
        result[name] = {'sha256': hashlib.sha256(raw).hexdigest(),
                        'size_bytes': len(raw), 'mode': stat.S_IMODE(info.st_mode)}
    return result


def _code(exc):
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 'runtime_restore_interrupted'
    value = getattr(exc, 'code', None)
    if value is None and isinstance(exc, ValueError):
        value = str(exc)
    return value if type(value) is str and re.fullmatch(r'[A-Za-z0-9_]{1,128}', value) \
        else 'runtime_restore_failed'


def restore_runtime(*, source_root: Path, work: Path, evidence: Path, logs: Path,
                    python: Path, deadline: float) -> dict[str, Path]:
    """Restore and verify inputs within 1,200 seconds plus shared cleanup grace.

    ``source_root`` is the caller's frozen complete Git-bound outer closure.
    ``work`` is a fresh root-owned 0755 directory on a protected service-visible
    path; evidence and logs already exist. The selected Python is the real
    CPython 3.11.16 interpreter running this supervisor. No provider credentials
    are sent for restoration. The result contains only ``runtime_root`` and
    ``bundle`` Paths. A failure retains partial evidence and raises; no retry or
    alternative runtime is attempted.
    """
    started = time.monotonic()
    _need(type(deadline) in (float, int) and math.isfinite(deadline) and deadline > started,
          'runtime_restore_deadline')
    end = min(float(deadline), started + PHASE_SECONDS)
    source_root, work, evidence, logs, python = _inputs(
        source_root, work, evidence, logs, python)
    initial = _snapshot(source_root)
    C = _load(source_root, CONTRACT, 'contract')
    A = _load(source_root, TRANSPORT, 'transport')
    K = _load(source_root, CHECKER, 'checker')
    R = _load(source_root, NATIVE, 'native')
    life = R.Lifecycle()
    prefix = 'pulse-q3-' + uuid.uuid4().hex[:24]
    failure = None
    cleanup = None
    preservation_errors = []
    install = work / 'install'
    checking = work / 'installcheck'

    def within():
        _need(time.monotonic() < end, 'runtime_restore_deadline')

    def save(path, raw, *, mode=0o644):
        _need(type(raw) is bytes and len(raw) <= MAX_RECORD_BYTES,
              'runtime_restore_evidence_bound')
        C.write_new(path, raw, mode)

    def record(name, value):
        save(evidence / name, C.encode(value))

    def preserve_file(origin, target, *, mode=0o644):
        if not origin.exists() and not origin.is_symlink():
            return
        raw = _read(origin)
        if target.exists() or target.is_symlink():
            _need(_read(target) == raw, 'runtime_restore_preserved_bytes_changed')
        else:
            save(target, raw, mode=mode)

    def installer_evidence():
        for origin, target, mode in installer_files:
            preserve_file(origin, target, mode=mode)

    installer_files = [
        (install / name, evidence / name, 0o644)
        for name in ('bootstrap.json', 'pip-report.json')]
    installer_files += [
        (install / name, logs / ('runtime-' + name), 0o600)
        for name in ('bootstrap-pip.log', 'pip-install.log')]

    try:
        within()
        record('runtime-platform.json', R.platform_context())
        _need(shutil.disk_usage(work).free >= MINIMUM_FREE_BYTES,
              'runtime_restore_insufficient_disk')
        profile = C.load_profile(source_root)
        C.verify_fixed_inputs(source_root, profile)
        selected = A.runtime_transport_plan(C, profile)
        _need(selected['kind'] == 'github-release-assets-v0',
              'runtime_restore_release_required')
        independent, _parts, _controller, _assets = K.runtime_transport_source(
            source_root, with_release_assets=True)
        _need(C.encode(independent) == C.encode(selected),
              'runtime_restore_transport_selection')
        within()
        archive = work / 'runtime.zip'
        transport = A.download_runtime(C, profile, '', archive, end)
        _need(transport.get('transport') == selected,
              'runtime_restore_transport_changed')
        record('runtime-transport.json', transport)
        within()
        checked = K.verify_archive(archive, work / 'staged', source_root)
        record('runtime-input-check.json', checked)
        within()
        bundle = work / 'staged/bundle'
        R.freeze(work / 'staged')
        os.chmod(work / 'staged', 0o755)
        os.chmod(bundle, 0o755)
        R.private_directory(install, uid=65534, gid=65534)
        R.phase(life, prefix, 'installer',
                [python, '-I', '-B', '-c', R.INSTALLER, install,
                 bundle / 'wheelhouse', source_root / LOCK, install],
                install, python, logs, end, evidence)
        within()
        R.freeze(install)
        os.chmod(install, 0o755)
        installer_evidence()
        venv = install / 'venv'
        R.private_directory(checking, uid=65534, gid=65534)
        R.phase(life, prefix, 'installcheck',
                [python, '-I', '-B', source_root / CHECKER, '--phase',
                 'verify-installation', '--source-root', source_root, '--venv', venv,
                 '--bundle', bundle, '--bootstrap-inventory', evidence / 'bootstrap.json',
                 '--pip-report', evidence / 'pip-report.json', '--output',
                 checking / 'installation.json'],
                checking, python, logs, end, evidence)
        within()
        R.freeze(checking)
        raw = _read(checking / 'installation.json')
        verification = C.strict_json(raw)
        _need(verification.get('record_type') == 'q3_native_installation_check_v1' and
              verification.get('authority_effect') == 'none' and
              verification.get('production_gate_eligible') is False and
              verification.get('bootstrap_inventory_sha256') ==
              C.digest(_read(evidence / 'bootstrap.json')) and
              verification.get('pip_report_sha256') ==
              C.digest(_read(evidence / 'pip-report.json')),
              'runtime_restore_installation_receipt')
        save(evidence / 'installation.json', raw)
        within()
    except BaseException as exc:
        failure = exc
    finally:
        # All services were registered by Lifecycle.start before launch. The
        # unchanged lifecycle gives the whole cleanup one shared 180s grace.
        try:
            cleanup = life.cleanup()
        except BaseException as exc:
            cleanup = {'cleanup_complete': False, 'errors': [_code(exc)],
                       'services': [], 'timers': []}
        if cleanup.get('cleanup_complete') is not True:
            if failure is None:
                failure = RuntimeRestoreError('runtime_restore_cleanup_unverified')
        actions = [
            lambda origin=origin, target=target, mode=mode:
                preserve_file(origin, target, mode=mode)
            for origin, target, mode in installer_files]
        actions += [
            lambda: preserve_file(checking / 'installation.json', evidence / 'installation.json'),
            lambda: record('runtime-services.json', {
                'services': [{'unit': service.unit, 'stage': service.stage,
                              'observation': service.observation,
                              'cleanup': service.cleanup}
                             for service in life.services]}),
            lambda: record('runtime-cleanup.json', cleanup),
            lambda: record('runtime-cleanup-diagnostics.json', life.cleanup_details),
        ]
        for action in actions:
            try:
                action()
            except BaseException as exc:
                preservation_errors.append(_code(exc))
                if failure is None:
                    failure = exc
        try:
            _need(_snapshot(source_root) == initial, 'runtime_restore_source_changed')
        except BaseException as exc:
            if failure is None:
                failure = exc
        record('runtime-restoration.json', {
            'record_type': 'required_gate_hosted_runtime_restoration_v0',
            'schema_version': 1, 'complete': failure is None,
            'error_code': _code(failure) if failure is not None else None,
            'cleanup_complete': cleanup.get('cleanup_complete') is True,
            'preservation_errors': preservation_errors,
            'phase_budget_seconds': PHASE_SECONDS,
            'cleanup_grace_seconds': CLEANUP_SECONDS,
            'source_files': initial,
            'generation_executed': False, 'historical_platform_equivalence': False,
            'execution_authentication': 'UNESTABLISHED',
            'release_applicability': 'UNESTABLISHED',
            'authority_effect': 'none', 'production_gate_eligible': False,
        })
    if failure is not None:
        raise failure
    _need(cleanup.get('cleanup_complete') is True, 'runtime_restore_cleanup_unverified')
    return {'runtime_root': install / 'venv', 'bundle': work / 'staged/bundle'}
