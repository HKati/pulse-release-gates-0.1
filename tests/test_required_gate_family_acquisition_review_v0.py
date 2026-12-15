#!/usr/bin/env python3
"""Regressions for contradictory native-shaped records and executing sources.

Every service observation below is fabricated test data. No service, model,
tokenizer, sanitizer, runtime interpreter or copied source file is executed.
The recorded_unattested enum is selected only to exercise its strict parser.
"""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import shutil
import stat

import pytest

_spec = importlib.util.spec_from_file_location('family_acquisition_review_fixtures',
    Path(__file__).with_name('test_required_gate_family_projection_v0.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
C, ROOT = F.C, F.ROOT


def native_shaped_case():
    """Complete synthetic carrier with mutually consistent native-shaped data."""
    case = F.AcquisitionCase()
    capture = case.transcript
    capture['record_origin'] = 'recorded_unattested'
    services = {}
    lifetime = case.prelaunch['limits']['capture_seconds']
    for index, role in enumerate(('model', 'sanitizer'), 1):
        unit = 'pulse-q3-' + str(index) * 24 + '-captureworker.service'
        services[role] = {
            'stage': 'captureworker', 'unit': unit, 'pid': 100 + index,
            'host_netns': 'net:[100]', 'child_netns': 'net:[%d]' % (200 + index),
            'uid': 65534, 'no_new_privs': True,
            'capabilities': '0000000000000000', 'ipv4_blocked': True,
            'ipv6_blocked': True, 'memory_max': '4294967296',
            'memory_swap_max': '0', 'pids_max': '64', 'cpu_max': '100000 100000',
            'capture_runtime_seconds': lifetime,
            'properties': {
                'PrivateNetwork': 'yes', 'NoNewPrivileges': 'yes',
                'ProtectSystem': 'strict', 'ProtectHome': 'yes',
                'KillMode': 'control-group', 'SendSIGKILL': 'yes',
                'User': '65534', 'Group': '65534', 'CapabilityBoundingSet': '',
                'RestrictAddressFamilies': 'AF_UNIX', 'RuntimeMaxUSec': str(lifetime) + 's',
            },
            # Same minimal valid /run layout as the established Q3 unit tests.
            'run_mount': {
                'host_namespace': 'mnt:[100]',
                'child_namespace': 'mnt:[%d]' % (100 + index),
                'host_mountinfo': '1 2 0:1 / /run rw,nosuid,nodev - tmpfs tmpfs rw,size=16384k\n',
                'child_mountinfo': '1 2 0:2 / /run rw,nosuid,nodev,noexec - tmpfs tmpfs rw,size=16384k\n',
                'mount_stats': {'/run': {'device': '0:2', 'inode': 2,
                                       'uid': 0, 'gid': 0, 'mode': stat.S_IFDIR | 0o755}},
            },
        }
    capture['observer']['service'] = services
    capture['observer']['stderr_sha256'] = C.digest(b'synthetic empty service logs')
    capture['observer']['cleanup'] = {
        'cleanup_complete': True, 'errors': [], 'timers': [],
        'services': [{
            'unit': observed['unit'], 'launch_attempted': True,
            'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive', 'ControlGroup': ''},
            'cgroup_empty_or_removed': True, 'client_reaped': True,
        } for observed in services.values()],
    }
    return case


def test_consistent_native_shaped_observations_preserve_the_projection_boundary():
    case = native_shaped_case()
    ctx = case.context()
    assert C.validate_transcript(case.transcript, ctx) is case.transcript
    receipt = F.V.verify(ctx, F.P.project(ctx))
    assert receipt['projection_verification'] == 'MATCH'
    assert receipt['execution_authentication'] == 'UNESTABLISHED'
    assert receipt['release_applicability'] == 'UNESTABLISHED'
    assert receipt['authority_effect'] == 'none'


@pytest.mark.parametrize('role', ['model', 'sanitizer'])
@pytest.mark.parametrize('fault', ['no_new_privileges', 'private_network',
    'runtime_display', 'empty_mount', 'writable_run_flags', 'shared_mount_namespace'])
def test_rehashed_native_observer_contradictions_reject(role, fault):
    case = native_shaped_case()
    observed = case.transcript['observer']['service'][role]
    if fault == 'no_new_privileges':
        observed['properties']['NoNewPrivileges'] = 'no'
    elif fault == 'private_network':
        observed['properties']['PrivateNetwork'] = 'no'
    elif fault == 'runtime_display':
        observed['properties']['RuntimeMaxUSec'] = '1s'
    elif fault == 'empty_mount':
        observed['run_mount'] = {}
    elif fault == 'writable_run_flags':
        observed['run_mount']['child_mountinfo'] = observed['run_mount']['child_mountinfo'].replace(',noexec', ',exec')
    else:
        observed['run_mount']['child_namespace'] = observed['run_mount']['host_namespace']
    ctx = case.context()  # Select new outer bytes; internal contradictions must still reject.
    with pytest.raises(C.AcquisitionError):
        C.validate_transcript(case.transcript, ctx)
    with pytest.raises(C.AcquisitionError):
        F.V.reconstruct(ctx)


def test_consistent_one_second_lifetime_cannot_cover_longer_model_request_span():
    case = native_shaped_case()
    observed = case.transcript['observer']['service']['model']
    observed['capture_runtime_seconds'] = 1
    observed['properties']['RuntimeMaxUSec'] = '1s'
    rows = case.transcript['model_records']
    assert rows[-1]['t_end_ns'] - rows[0]['t_start_ns'] > 200 * 10**9
    with pytest.raises(C.AcquisitionError):
        C.validate_transcript(case.transcript, case.context())


@pytest.fixture(scope='module')
def selected_source(tmp_path_factory):
    """Copy a complete declared source B; do not execute or commit the copy."""
    directory = tmp_path_factory.mktemp('synthetic-selected-source-b')
    rows = []
    for relative in C.selected_source_paths(ROOT):
        source, target = ROOT / relative, directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        raw = target.read_bytes()
        rows.append({'path': relative, 'size_bytes': len(raw),
                     'sha256': C.digest(raw), 'executable': bool(target.stat().st_mode & 0o111)})
    return directory, {'commit': 'b' * 40, 'files': rows}


def implementation_context(selected_source):
    directory, descriptor = selected_source
    case = F.AcquisitionCase()
    case.root = directory
    case.prelaunch['source'] = copy.deepcopy(descriptor)
    case.transcript['observer']['source_after_sha256'] = C.digest(C.encode(descriptor))
    context = case.context()
    assert C.verify_source(directory, descriptor) == C.digest(C.encode(descriptor))
    return context


def test_selected_executing_entrypoint_and_helper_bytes_are_accepted(selected_source):
    ctx = implementation_context(selected_source)
    entry = ctx['root'] / 'PULSE_safe_pack_v0/tools/acquire_required_gate_family_v0.py'
    helper = ctx['root'] / 'PULSE_safe_pack_v0/tools/prepare_required_gate_family_acquisition_v0.py'
    C.bind_implementation(ctx, entry, helpers=(helper,))


@pytest.mark.parametrize('role', ['entrypoint', 'helper'])
@pytest.mark.parametrize('fault', ['bytes', 'mode'])
def test_valid_selected_source_b_does_not_bind_different_executing_copy_a(
        selected_source, tmp_path, role, fault):
    ctx = implementation_context(selected_source)
    entry = ctx['root'] / 'PULSE_safe_pack_v0/tools/acquire_required_gate_family_v0.py'
    helper = ctx['root'] / 'PULSE_safe_pack_v0/tools/prepare_required_gate_family_acquisition_v0.py'
    original = entry if role == 'entrypoint' else helper
    copy_a = tmp_path / 'executing-copy-a' / 'PULSE_safe_pack_v0/tools' / original.name
    copy_a.parent.mkdir(parents=True)
    shutil.copy2(original, copy_a)
    # A separate checkout is allowed when the executing bytes/mode really match.
    C.bind_implementation(ctx, copy_a if role == 'entrypoint' else entry,
                          helpers=(copy_a if role == 'helper' else helper,))
    if fault == 'bytes':
        copy_a.write_bytes(copy_a.read_bytes() + b'\n# Different synthetic executing implementation.\n')
    else:
        copy_a.chmod(copy_a.stat().st_mode ^ 0o111)
    # B remains an intact selected source even though the executing role is A.
    C.verify_source(ctx['root'], ctx['prelaunch']['source'])
    with pytest.raises(C.AcquisitionError):
        C.bind_implementation(ctx, copy_a if role == 'entrypoint' else entry,
                              helpers=(copy_a if role == 'helper' else helper,))


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
