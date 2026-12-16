#!/usr/bin/env python3
"""Synthetic restoration tests; no assets, model or native service is executed.

Actual reviewed stdlib helpers supply source selection and phase/cleanup logic.
All archive bodies, installed files, services and host observations are doubles;
their test outputs cannot serve as runtime or model evidence.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import types

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('hosted_runtime_under_test',
    ROOT / 'PULSE_safe_pack_v0/tools/required_gate_hosted_runtime_v0.py')
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def test_source_closure_loads_without_package_initializers(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, 'dont_write_bytecode', True)
    paths = M.source_paths(ROOT)
    assert len(paths) == len(set(paths)) == 20 and paths == sorted(paths)
    assert M.HISTORICAL_IMPORT in paths and M.LOCK in paths
    prep = 'PULSE_safe_pack_v0/examples/q2_runtime_preparation_v0/run_37148637546/'
    assert {prep + name for name in ('preparation.json', 'q2-runtime-preparation-check.json',
        'q2_reference_model_files_v0.json', 'requirements-q2-reference-v0.lock')} <= set(paths)
    for relative in paths:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, destination)
    for relative in ('PULSE_safe_pack_v0/__init__.py',
                     'PULSE_safe_pack_v0/tools/__init__.py', 'tools/__init__.py'):
        (tmp_path / relative).write_text('raise AssertionError("initializer executed")\n')
    contract, transport, checker, _native = [M._load(tmp_path, path, 'closure_' + str(i))
        for i, path in enumerate((M.CONTRACT, M.TRANSPORT, M.CHECKER, M.NATIVE))]
    profile = contract.load_profile(tmp_path)
    contract.verify_fixed_inputs(tmp_path, profile)
    selected = transport.runtime_transport_plan(contract, profile)
    assert selected == checker.runtime_transport_source(tmp_path, with_release_assets=True)[0]
    assert selected['repository'] == 'HKati/pulsemech-q3-runtime-inputs'
    assert selected['release_id'] == 438650666
    assert selected['tag_commit'] == 'd4125baa4bbf7b1b4d2d695a24b1c9bb1fa403b5'


def test_source_selection_never_imports_repository_code(monkeypatch):
    monkeypatch.setattr(M, '_load', lambda *args: pytest.fail('source_paths imported code'))
    assert M.PROFILE in M.source_paths(ROOT)


def test_changed_profile_rejects_before_using_its_paths(tmp_path):
    target = tmp_path / M.PROFILE
    target.parent.mkdir(parents=True)
    value = json.loads((ROOT / M.PROFILE).read_text())
    value['fixed_inputs']['../../unselected.py'] = '0' * 64
    target.write_text(json.dumps(value))
    with pytest.raises(M.RuntimeRestoreError, match='runtime_restore_profile_changed'):
        M.source_paths(tmp_path)


@pytest.mark.parametrize('kind', ['symlink', 'parent-symlink', 'hardlink', 'fifo', 'oversize'])
def test_reader_refuses_aliases_nonregular_files_and_oversize(tmp_path, kind):
    original = tmp_path / 'original'
    original.write_bytes(b'owner bytes')
    candidate = tmp_path / 'candidate'
    if kind == 'symlink':
        candidate.symlink_to(original)
    elif kind == 'parent-symlink':
        (tmp_path / 'directory').mkdir()
        (tmp_path / 'directory/item').write_bytes(b'owner bytes')
        candidate.symlink_to(tmp_path / 'directory', target_is_directory=True)
        candidate = candidate / 'item'
    elif kind == 'hardlink':
        os.link(original, candidate)
    elif kind == 'fifo':
        os.mkfifo(candidate)
    else:
        candidate.write_bytes(b'12345')
    with pytest.raises((M.RuntimeRestoreError, OSError)):
        M._read(candidate, 4 if kind == 'oversize' else 100)
    assert original.read_bytes() == b'owner bytes'


class SyntheticRestore:
    def __init__(self, tmp_path, monkeypatch, fault=None):
        self.fault, self.calls, self.clock = fault, [], 100.0
        self.work, self.evidence, self.logs = (tmp_path / name for name in ('work', 'evidence', 'logs'))
        for directory in (self.work, self.evidence, self.logs):
            directory.mkdir(mode=0o755)
        self.python = Path(sys.executable).resolve()
        self.C, self.A, self.K, self.R = [M._load(ROOT, path, 'synthetic_' + str(i))
            for i, path in enumerate((M.CONTRACT, M.TRANSPORT, M.CHECKER, M.NATIVE))]
        initial = {'synthetic_source.py': {'size_bytes': 3, 'sha256': 'a' * 64, 'mode': 0o644}}
        snapshots = [initial, copy.deepcopy(initial)]
        if fault == 'source-drift':
            snapshots[-1]['synthetic_source.py']['sha256'] = 'b' * 64
        monkeypatch.setattr(M.time, 'monotonic', lambda: self.clock)
        monkeypatch.setattr(M, '_inputs', lambda *paths: tuple(map(Path, paths)))
        monkeypatch.setattr(M, '_snapshot', lambda root: snapshots.pop(0))
        modules = dict(zip((M.CONTRACT, M.TRANSPORT, M.CHECKER, M.NATIVE),
                           (self.C, self.A, self.K, self.R)))
        monkeypatch.setattr(M, '_load', lambda source, relative, role: modules[relative])
        monkeypatch.setattr(M.shutil, 'disk_usage', lambda path:
            types.SimpleNamespace(free=0 if fault == 'disk' else 10 * 1024**3))
        self.R.platform_context = lambda: {'fixture_kind': 'synthetic_platform',
                                          'historical_platform_equivalence': False}
        self.A.download_runtime = self.download
        self.K.verify_archive = self.verify_archive
        if fault == 'selection':
            real_selection = self.K.runtime_transport_source

            def other_selection(*args, **kwargs):
                source, parts, controller, assets = real_selection(*args, **kwargs)
                return {**source, 'release_id': source['release_id'] + 1}, parts, controller, assets
            self.K.runtime_transport_source = other_selection
        self.R.freeze = self.freeze
        self.R.private_directory = self.private_directory
        fixture = self

        class SyntheticService:
            def __init__(self, prefix, stage, command, work, python, log, deadline):
                self.unit = prefix + '-' + stage + '.service'
                self.stage, self.command, self.work = stage, command, work
                self.log_path, self.deadline = log, deadline
                self.observation = self.cleanup = None
                self.cleanup_step, self.cleanup_details = 'not_started', []
                self.cleanup_details_truncated = False
                self.reader = self

            def start(self):
                fixture.calls.append(('start', self.stage, self.command, self.deadline))
                self.log_path.write_bytes(b'synthetic stderr\n')
                if fixture.fault == self.stage + '-start':
                    raise ValueError('synthetic_start_failure')
                self.observation = {'fixture_kind': 'synthetic_service', 'stage': self.stage}
                fixture.materialize(self.stage, self.work)
                return self

            def line(self, deadline):
                assert self.stage == 'installer'
                return b'offline_installation_finished\n'

            def complete(self):
                if fixture.fault == 'interrupt':
                    raise KeyboardInterrupt()
                if fixture.fault == self.stage:
                    raise ValueError('synthetic_' + self.stage + '_failure')
                return 0

            def close(self, deadline):
                if fixture.fault == 'cleanup':
                    self.cleanup_step = 'synthetic_uncertain_cleanup'
                    raise ValueError('synthetic_cleanup_failure')
                if self.cleanup is None:
                    fixture.calls.append(('close', self.stage))
                    self.cleanup = {'unit': self.unit, 'fixture_kind': 'synthetic_cleanup'}
                    self.cleanup_step = 'complete'
                return self.cleanup

        self.R.Service = SyntheticService
        original_lifecycle = self.R.Lifecycle

        def lifecycle():
            self.life = original_lifecycle()
            return self.life
        self.R.Lifecycle = lifecycle

    def private_directory(self, directory, **kwargs):
        self.calls.append(('directory', directory.name, kwargs))
        directory.mkdir(mode=0o700)
        return directory

    def freeze(self, directory):
        self.calls.append(('freeze', directory.name))
        for item in [directory, *directory.rglob('*')]:
            if not item.is_symlink():
                item.chmod(stat.S_IMODE(item.stat().st_mode) & ~0o022)

    def download(self, contract, profile, token, destination, deadline):
        self.calls.append(('download', token, destination.name, deadline))
        assert token == ''
        if self.fault == 'download':
            raise ValueError('synthetic_download_failure')
        destination.write_bytes(b'synthetic archive, never runtime inputs')
        if self.fault == 'deadline':
            self.clock += M.PHASE_SECONDS + 1
        selected = self.A.runtime_transport_plan(contract, profile)
        if self.fault == 'transport-drift':
            selected = {**selected, 'release_id': selected['release_id'] + 1}
        return {'record_type': 'q3_runtime_transport_v1',
                'fixture_kind': 'synthetic_download', 'transport': selected}

    def verify_archive(self, archive, destination, source):
        self.calls.append(('archive', archive.name))
        if self.fault == 'archive':
            raise ValueError('synthetic_archive_failure')
        (destination / 'bundle/model').mkdir(parents=True)
        (destination / 'bundle/wheelhouse').mkdir()
        return {'record_type': 'q3_runtime_input_check_v1', 'fixture_kind': 'synthetic_archive'}

    def materialize(self, stage, work):
        if stage == 'installer':
            (work / 'venv/bin').mkdir(parents=True)
            (work / 'venv/bin/python').write_bytes(b'not an executable interpreter')
            (work / 'venv/bin/python').chmod(0o755)
            for name in ('bootstrap.json', 'pip-report.json'):
                (work / name).write_bytes(b'{"fixture_kind":"synthetic_input"}\n')
            for name in ('bootstrap-pip.log', 'pip-install.log'):
                (work / name).write_bytes(b'synthetic installation log\n')
            if self.fault == 'aliased-pip-report':
                (work / 'pip-report.json').unlink()
                (work / 'pip-report.json').symlink_to(work / 'bootstrap.json')
        else:
            receipt = {'record_type': 'q3_native_installation_check_v1',
                'fixture_kind': 'synthetic_installation_check', 'authority_effect': 'none',
                'production_gate_eligible': False,
                'bootstrap_inventory_sha256': self.C.digest((self.evidence / 'bootstrap.json').read_bytes()),
                'pip_report_sha256': self.C.digest((self.evidence / 'pip-report.json').read_bytes())}
            if self.fault == 'receipt-binding':
                receipt['bootstrap_inventory_sha256'] = '0' * 64
            (work / 'installation.json').write_bytes(self.C.encode(receipt))

    def run(self, deadline=10000.0):
        return M.restore_runtime(source_root=ROOT, work=self.work, evidence=self.evidence,
            logs=self.logs, python=self.python, deadline=deadline)

    def record(self, name):
        return json.loads((self.evidence / name).read_bytes())


def test_synthetic_restore_preserves_order_inputs_cleanup_and_non_authority(tmp_path, monkeypatch):
    case = SyntheticRestore(tmp_path, monkeypatch)
    assert case.run() == {'runtime_root': case.work / 'install/venv',
                          'bundle': case.work / 'staged/bundle'}
    operations = [row[0] if row[0] != 'start' else row[1] for row in case.calls]
    assert operations.index('download') < operations.index('archive') < \
        operations.index('installer') < operations.index('installcheck')
    started = [row for row in case.calls if row[0] == 'start']
    assert [(row[1], row[3]) for row in started] == [('installer', 1300.0), ('installcheck', 1300.0)]
    assert started[0][2][:5] == [case.python, '-I', '-B', '-c', case.R.INSTALLER]
    assert started[0][2][6:8] == [case.work / 'staged/bundle/wheelhouse', ROOT / M.LOCK]
    assert started[1][2][:6] == [case.python, '-I', '-B', ROOT / M.CHECKER,
                                '--phase', 'verify-installation']
    assert not case.life.timers and len(case.life.services) == 2
    assert all(service.cleanup is not None for service in case.life.services)
    result = case.record('runtime-restoration.json')
    assert result['complete'] is True and result['generation_executed'] is False
    assert result['execution_authentication'] == result['release_applicability'] == 'UNESTABLISHED'
    assert result['authority_effect'] == 'none' and result['historical_platform_equivalence'] is False
    assert case.record('runtime-cleanup.json')['cleanup_complete'] is True
    assert set(M.EVIDENCE_FILES) <= {path.name for path in case.evidence.iterdir()}
    assert set(M.LOG_FILES) <= {path.name for path in case.logs.iterdir()}


@pytest.mark.parametrize('fault,expected', [('disk', []), ('selection', []),
    ('download', ['download']), ('transport-drift', ['download']),
    ('deadline', ['download']), ('archive', ['download', 'archive'])])
def test_selection_or_input_failure_never_starts_installation(tmp_path, monkeypatch, fault, expected):
    case = SyntheticRestore(tmp_path, monkeypatch, fault)
    with pytest.raises(ValueError):
        case.run()
    assert [row[0] for row in case.calls] == expected
    assert not case.life.services
    assert case.record('runtime-restoration.json')['complete'] is False
    assert case.record('runtime-cleanup.json')['cleanup_complete'] is True


@pytest.mark.parametrize('fault,count', [('installer-start', 1), ('installer', 1),
    ('installcheck-start', 2), ('installcheck', 2), ('receipt-binding', 2), ('source-drift', 2)])
def test_failed_attempt_cleans_every_registered_service_and_preserves_partial_files(
        tmp_path, monkeypatch, fault, count):
    case = SyntheticRestore(tmp_path, monkeypatch, fault)
    with pytest.raises(ValueError):
        case.run()
    assert len(case.life.services) == count
    assert all(service.cleanup is not None for service in case.life.services)
    assert len(case.record('runtime-services.json')['services']) == count
    assert case.record('runtime-restoration.json')['complete'] is False
    assert case.record('runtime-cleanup.json')['cleanup_complete'] is True
    if fault != 'installer-start':
        assert (case.evidence / 'bootstrap.json').is_file()
        assert (case.evidence / 'pip-report.json').is_file()
        assert (case.logs / 'runtime-bootstrap-pip.log').is_file()
    if fault == 'receipt-binding':
        assert case.record('installation.json')['bootstrap_inventory_sha256'] == '0' * 64


def test_cleanup_failure_cannot_return_runtime(tmp_path, monkeypatch):
    case = SyntheticRestore(tmp_path, monkeypatch, 'cleanup')
    with pytest.raises(ValueError):
        case.run()
    result = case.record('runtime-restoration.json')
    assert result['complete'] is False and result['cleanup_complete'] is False
    assert case.record('runtime-cleanup.json')['errors'] == ['service_cleanup_unverified']
    assert case.record('runtime-cleanup-diagnostics.json')['services']
    assert case.record('runtime-services.json')['services'][0]['cleanup'] is None


def test_interrupted_installer_retains_records_and_cleans_registered_service(tmp_path, monkeypatch):
    case = SyntheticRestore(tmp_path, monkeypatch, 'interrupt')
    with pytest.raises(KeyboardInterrupt):
        case.run()
    result = case.record('runtime-restoration.json')
    assert result['complete'] is False and result['cleanup_complete'] is True
    assert result['error_code'] == 'runtime_restore_interrupted'
    assert case.life.services[0].cleanup is not None
    assert (case.evidence / 'bootstrap.json').is_file()
    assert (case.logs / 'runtime-pip-install.log').is_file()


def test_aliased_child_report_does_not_copy_other_bytes_or_reach_checker(tmp_path, monkeypatch):
    case = SyntheticRestore(tmp_path, monkeypatch, 'aliased-pip-report')
    with pytest.raises(OSError):
        case.run()
    assert len(case.life.services) == 1 and not (case.evidence / 'pip-report.json').exists()
    assert case.record('runtime-restoration.json')['complete'] is False
    assert case.record('runtime-restoration.json')['preservation_errors']
    assert (case.logs / 'runtime-bootstrap-pip.log').is_file()
    assert (case.logs / 'runtime-pip-install.log').is_file()


def test_caller_deadline_is_never_extended(tmp_path, monkeypatch):
    case = SyntheticRestore(tmp_path, monkeypatch)
    case.run(1000.0)
    assert all(row[3] == 1000.0 for row in case.calls if row[0] == 'start')
    assert next(row[3] for row in case.calls if row[0] == 'download') == 1000.0


@pytest.mark.parametrize('deadline', [True, float('nan'), float('inf'), 100.0, 0.0, '1200'])
def test_bad_deadline_rejects_before_restoration(tmp_path, monkeypatch, deadline):
    case = SyntheticRestore(tmp_path, monkeypatch)
    with pytest.raises(M.RuntimeRestoreError, match='runtime_restore_deadline'):
        case.run(deadline)
    assert case.calls == []


@pytest.mark.parametrize('target,symlink', [('runtime.zip', False), ('runtime.zip', True),
    ('staged', False), ('install', False), ('installcheck', False), ('evidence', False)])
def test_occupied_work_or_evidence_rejects_before_import_and_never_replaces(
        tmp_path, monkeypatch, target, symlink):
    work, evidence, logs = (tmp_path / name for name in ('work', 'evidence', 'logs'))
    for directory in (work, evidence, logs):
        directory.mkdir(mode=0o755)
        directory.chmod(0o755)
    candidate = evidence / 'runtime-restoration.json' if target == 'evidence' else work / target
    if symlink:
        candidate.symlink_to(tmp_path / 'absent')
    else:
        candidate.write_bytes(b'keep owner bytes')
    monkeypatch.setattr(M.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(M, '_protected_directory', lambda path, **kwargs: Path(path))
    monkeypatch.setattr(M, '_load', lambda *args: pytest.fail('occupied target reached imports'))
    with pytest.raises(M.RuntimeRestoreError, match='runtime_restore_destination_occupied'):
        M.restore_runtime(source_root=ROOT, work=work, evidence=evidence, logs=logs,
            python=Path(sys.executable).resolve(), deadline=M.time.monotonic() + 1200)
    assert candidate.is_symlink() if symlink else candidate.read_bytes() == b'keep owner bytes'


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
