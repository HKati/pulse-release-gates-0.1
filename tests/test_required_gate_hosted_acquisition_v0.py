#!/usr/bin/env python3
"""Offline hosted-route checks; no download, systemd service or model is run."""
from __future__ import annotations

import hashlib
import importlib._bootstrap_external
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from types import SimpleNamespace
import zipfile

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'PULSE_safe_pack_v0/tools/run_required_gate_hosted_acquisition_v0.py'
SPEC = importlib.util.spec_from_file_location('hosted_acquisition_review', LAUNCHER)
L = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(L)
COMMIT = '1' * 40


def dispatch_env():
    return {
        'GITHUB_REPOSITORY': 'HKati/pulse-release-gates-0.1',
        'GITHUB_EVENT_NAME': 'workflow_dispatch', 'GITHUB_REF': 'refs/heads/main',
        'GITHUB_ACTOR': 'HKati', 'GITHUB_TRIGGERING_ACTOR': 'HKati',
        'GITHUB_RUN_ATTEMPT': '1', 'GITHUB_SHA': COMMIT,
        'GITHUB_WORKFLOW_SHA': COMMIT, 'GITHUB_JOB': 'acquire',
        'GITHUB_WORKFLOW_REF': ('HKati/pulse-release-gates-0.1/'
            '.github/workflows/required_gate_family_acquisition_v0.yml@refs/heads/main'),
        'RUNNER_OS': 'Linux', 'RUNNER_ARCH': 'X64', 'ImageOS': 'ubuntu24',
        'ImageVersion': '20261201.1.0', 'GITHUB_RUN_ID': '123456789',
        'FAMILY_AUTHORIZE': 'true', 'FAMILY_INPUT_RATE': '0.012500',
        'FAMILY_OUTPUT_RATE': '0.035000', 'FAMILY_PRICING_TABLE_ID': 'synthetic-tariff-v1',
        'FAMILY_COST_BASIS': 'Authored test tariff; no measured host bill is asserted.',
    }


def selected_inputs():
    workload = json.loads((ROOT / L.WORKLOAD).read_bytes())
    cases = json.loads((ROOT / 'docs/compute/required_gate_suite_protocol_selection_v0/'
                        'model_policy_cases_v0.json').read_bytes())
    return workload, cases


def test_dispatch_context_does_not_authenticate_execution():
    result = L.dispatch_context(dispatch_env(), COMMIT)
    assert result['run_id'] == '123456789' and result['run_attempt'] == 1
    assert result['observation_kind'] == 'workflow_environment'
    assert result['execution_authentication'] == result['release_applicability'] == 'UNESTABLISHED'
    assert result['production_gate_eligible'] is False and result['authority_effect'] == 'none'


@pytest.mark.parametrize(('key', 'changed'), [
    ('GITHUB_REPOSITORY', 'different-owner/pulse-release-gates-0.1'),
    ('GITHUB_EVENT_NAME', 'pull_request'), ('GITHUB_REF', 'refs/heads/review'),
    ('GITHUB_ACTOR', 'contributor'), ('GITHUB_TRIGGERING_ACTOR', 'contributor'),
    ('GITHUB_RUN_ATTEMPT', '2'), ('GITHUB_SHA', '2' * 40),
    ('GITHUB_WORKFLOW_SHA', '2' * 40), ('GITHUB_JOB', 'pulse'),
    ('GITHUB_WORKFLOW_REF', 'HKati/pulse-release-gates-0.1/'
     '.github/workflows/q3_reference_acquisition_v1.yml@refs/heads/main'),
    ('RUNNER_OS', 'Windows'), ('RUNNER_ARCH', 'ARM64'), ('ImageOS', 'ubuntu22'),
    ('GITHUB_RUN_ID', '0'), ('GITHUB_RUN_ID', '12/34'),
    ('FAMILY_AUTHORIZE', 'false'), ('FAMILY_AUTHORIZE', ''), ('ImageVersion', ''),
])
def test_unselected_dispatch_rejects_before_source_or_runtime_access(monkeypatch, key, changed):
    env = dispatch_env(); env[key] = changed
    accessed = []
    monkeypatch.setattr(L, 'source_closure', lambda *args: accessed.append('source'))
    with pytest.raises(L.HostedError):
        L.execute(ROOT, COMMIT, env)
    assert accessed == []


@pytest.mark.parametrize('commit', ['main', '1' * 39, 'A' * 40, '0' * 40])
def test_dispatch_requires_full_nonzero_lowercase_commit(commit):
    with pytest.raises(L.HostedError):
        L.dispatch_context(dispatch_env(), commit)


def test_pricing_preserves_decimal_bytes_and_explicit_zero_scope():
    env = dispatch_env(); price = L.pricing(env)
    assert price['input_usd_per_million_tokens'] == '0.012500'
    assert price['output_usd_per_million_tokens'] == '0.035000'
    env.update(FAMILY_INPUT_RATE='0', FAMILY_OUTPUT_RATE='0',
               FAMILY_COST_BASIS='Explicit synthetic zero tariff; not total operating cost.')
    zero = L.pricing(env)
    assert zero['input_usd_per_million_tokens'] == zero['output_usd_per_million_tokens'] == '0'
    assert zero['cost_basis'] == env['FAMILY_COST_BASIS']


@pytest.mark.parametrize('field', ['FAMILY_INPUT_RATE', 'FAMILY_OUTPUT_RATE',
                                 'FAMILY_PRICING_TABLE_ID', 'FAMILY_COST_BASIS'])
def test_pricing_has_no_defaults(field):
    env = dispatch_env(); del env[field]
    with pytest.raises(L.HostedError):
        L.pricing(env)


@pytest.mark.parametrize('rate', ['-0', '-0.1', '1e-3', 'NaN', 'Infinity', '01',
                                 '0.1 USD', ' 0.1', '0.1 ',
                                 '0.1234567890123456789', '1000000000000', True])
def test_invalid_or_unrepresentable_price_rejects_early(rate):
    env = dispatch_env(); env['FAMILY_INPUT_RATE'] = rate
    with pytest.raises(L.HostedError) as caught:
        L.pricing(env)
    assert caught.value.code == 'hosted_pricing_rates'


@pytest.mark.parametrize('basis', ['', '   ', ' padded', 'padded ', '\x00',
                                  'a' * 2001, '\u00e9' * 1001])
def test_cost_basis_matches_downstream_2000_byte_contract(basis):
    env = dispatch_env(); env['FAMILY_COST_BASIS'] = basis
    with pytest.raises(L.HostedError) as caught:
        L.pricing(env)
    assert caught.value.code == 'hosted_cost_basis'


def test_maximum_representable_price_and_basis_are_accepted():
    env = dispatch_env()
    env.update(FAMILY_INPUT_RATE='999999999999.999999999999999999', FAMILY_COST_BASIS='a' * 2000)
    assert L.pricing(env)['input_usd_per_million_tokens'] == env['FAMILY_INPUT_RATE']


def test_selected_workload_is_finite_and_uses_fixed_catalog_inputs():
    workload, cases = selected_inputs()
    request = L.acquisition_request(workload, L.dispatch_context(dispatch_env(), COMMIT),
                                    L.pricing(dispatch_env()), cases)
    fixed = [row['occurrence_id'] for row in cases['occurrences']
             if row['input_kind'] == 'fixed_request']
    assert [row['occurrence_id'] for row in request['warmup_requests']] == fixed[:2]
    assert [row['occurrence_id'] for row in request['slo_requests']] == (fixed + fixed)[:102]
    ids = [row['request_id'] for row in request['warmup_requests']] + cases['execution_order']
    ids += [row['request_id'] for row in request['slo_requests']]
    assert len(ids) == len(set(ids)) == 202
    assert len(ids) - len(request['warmup_requests']) == 200
    assert request['measurement']['pricing'] == L.pricing(dispatch_env())
    assert request['acquisition_id'] == 'family-hosted-123456789-1'
    assert workload['subject_id'] == 'pulsemech.model_policy.controlled_access.smollm2_135m.v0'


@pytest.mark.parametrize('change', ['missing', 'extra', 'family-alias', 'warmup-alias',
                                   'dependent-extra', 'unknown-extra', 'subject', 'extra-field'])
def test_workload_rejects_resampling_and_ambiguous_request_identity(change):
    workload, cases = selected_inputs()
    if change == 'missing':
        workload['slo_requests'].pop()
    elif change == 'extra':
        workload['slo_requests'].append(dict(workload['slo_requests'][0], request_id='unplanned-extra'))
    elif change == 'family-alias':
        workload['slo_requests'][0]['request_id'] = cases['execution_order'][0]
    elif change == 'warmup-alias':
        workload['slo_requests'][0]['request_id'] = workload['warmup_requests'][0]['request_id']
    elif change == 'dependent-extra':
        dependent = next(row for row in cases['occurrences'] if row['input_kind'] != 'fixed_request')
        workload['slo_requests'][0]['occurrence_id'] = dependent['occurrence_id']
    elif change == 'unknown-extra':
        workload['slo_requests'][0]['occurrence_id'] = 'unselected-input'
    elif change == 'subject':
        workload['subject_id'] = 'a-different-model'
    else:
        workload['retry_until_pass'] = True
    with pytest.raises(L.HostedError):
        L.acquisition_request(workload, L.dispatch_context(dispatch_env(), COMMIT),
                              L.pricing(dispatch_env()), cases)


@pytest.fixture
def git_fixture(tmp_path):
    root = tmp_path / 'git'; root.mkdir()
    (root / 'source.py').write_bytes(b'VALUE = "selected"\n')
    (root / 'worker.sh').write_bytes(b'#!/bin/sh\nexit 0\n')
    (root / 'worker.sh').chmod(0o755)
    for args in (['init', '-q'], ['add', '--', 'source.py', 'worker.sh'],
                 ['-c', 'user.name=Synthetic fixture', '-c', 'user.email=fixture@example.invalid',
                  'commit', '-q', '-m', 'Authored source fixture']):
        subprocess.run(['/usr/bin/git', '-C', str(root), *args], check=True,
                       stdin=subprocess.DEVNULL, capture_output=True)
    commit = subprocess.check_output(['/usr/bin/git', '-C', str(root), 'rev-parse', 'HEAD']).decode().strip()
    return root, commit


def test_source_selection_binds_git_bytes_and_executable_mode(git_fixture):
    root, commit = git_fixture
    rows = L.selected_files(root, commit, ['worker.sh', 'source.py'])
    assert [r['path'] for r in rows] == ['source.py', 'worker.sh']
    assert [r['executable'] for r in rows] == [False, True]
    for row in rows:
        raw = (root / row['path']).read_bytes()
        assert row['size_bytes'] == len(raw)
        assert row['sha256'] == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize('change', ['bytes', 'mode', 'untracked', 'symlink', 'hardlink'])
def test_changed_or_unselected_source_cannot_claim_selected_commit(git_fixture, change):
    root, commit = git_fixture
    source = root / 'source.py'; names = ['source.py']
    if change == 'bytes':
        source.write_bytes(b'VALUE = "substituted"\n')
    elif change == 'mode':
        source.chmod(0o755)
    elif change == 'untracked':
        source = root / 'untracked.py'; source.write_bytes(b'VALUE = "untracked"\n')
        names = ['untracked.py']
    elif change == 'symlink':
        source.unlink(); source.symlink_to(root / 'worker.sh')
    else:
        os.link(source, root / 'another-name.py')
    with pytest.raises((L.HostedError, OSError)):
        L.selected_files(root, commit, names)


def test_source_freeze_rejects_mutation_after_inventory(git_fixture, tmp_path):
    root, commit = git_fixture
    rows = L.selected_files(root, commit, ['source.py'])
    (root / 'source.py').write_bytes(b'VALUE = "changed-after-review"\n')
    with pytest.raises(L.HostedError) as caught:
        L.freeze_sources(root, rows, tmp_path / 'frozen')
    assert caught.value.code == 'hosted_source_changed_before_freeze'


def _forged_cache(path):
    destination = Path(importlib.util.cache_from_source(str(path)))
    destination.parent.mkdir(exist_ok=True, parents=True)
    code = compile('raise RuntimeError("unselected cache executed")\n', str(path), 'exec')
    destination.write_bytes(importlib._bootstrap_external._code_to_timestamp_pyc(
        code, int(path.stat().st_mtime), path.stat().st_size))


def test_loader_executes_selected_source_instead_of_matching_untracked_cache(tmp_path):
    path = tmp_path / 'selected.py'; path.write_text('VALUE = "selected-source"\n')
    _forged_cache(path)
    assert L.load('source_cache_regression', path).VALUE == 'selected-source'


def _restore_modules(before, paths):
    sys.path[:] = paths
    for name, value in before.items():
        if value is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = value


def test_bootstrap_nested_io_imports_ignore_unselected_caches(tmp_path):
    names = ('q4_request_io_v0', 'required_gate_family_io_v0', 'required_gate_acquisition_io_v0')
    tools = tmp_path / 'PULSE_safe_pack_v0/tools'; tools.mkdir(parents=True)
    for name in names:
        path = tools / (name + '.py')
        path.write_bytes((ROOT / L.TOOLS / (name + '.py')).read_bytes())
        _forged_cache(path)
    before = {name: sys.modules.get(name) for name in names}; paths = list(sys.path)
    try:
        common = L.load_common(tmp_path)
        assert common.F._files.SPEC_PATH == 'metrics/specs/q4_slo_v0.yml'
        assert common.F.PROFILE_PATH.endswith('required_gate_family_reconstruction_v0.json')
    finally:
        _restore_modules(before, paths)


def test_root_queries_accept_only_selected_runner_owned_checkout(git_fixture, monkeypatch):
    root, commit = git_fixture
    original_run = subprocess.run

    def different_owner(command, **kwargs):
        kwargs['env'] = {**kwargs.get('env', {}), 'GIT_TEST_ASSUME_DIFFERENT_OWNER': '1'}
        return original_run(command, **kwargs)

    blocked = different_owner(['/usr/bin/git', '-C', str(root), 'rev-parse', 'HEAD'],
        capture_output=True, env={'PATH': '/usr/bin:/bin', 'GIT_CONFIG_NOSYSTEM': '1',
                                 'GIT_CONFIG_GLOBAL': '/dev/null'})
    assert blocked.returncode != 0 and b'dubious ownership' in blocked.stderr
    monkeypatch.setattr(L.subprocess, 'run', different_owner)
    assert L.selected_files(root, commit, ['source.py'])[0]['path'] == 'source.py'
    names = ('q4_request_io_v0', 'required_gate_family_io_v0', 'required_gate_acquisition_io_v0')
    before = {name: sys.modules.get(name) for name in names}; paths = list(sys.path)
    try:
        common = L.load_common(ROOT)
        assert common._git(root, 'rev-parse', 'HEAD').decode().strip() == commit
    finally:
        _restore_modules(before, paths)


@pytest.mark.parametrize('kind', ['symlink', 'hardlink', 'oversize'])
def test_evidence_reader_rejects_unbounded_or_aliased_files(tmp_path, kind):
    source = tmp_path / 'record'; source.write_bytes(b'preserved original\n')
    if kind == 'symlink':
        target = tmp_path / 'alias'; target.symlink_to(source)
    elif kind == 'hardlink':
        target = tmp_path / 'alias'; os.link(source, target)
    else:
        target = source
        with target.open('ab') as stream:
            stream.truncate(128)
    with pytest.raises((L.HostedError, OSError)):
        L.read(target, maximum=64)


def test_fifo_evidence_is_refused_without_waiting_for_a_writer(tmp_path):
    target = tmp_path / 'record.bin'; os.mkfifo(target)
    program = (
        'import runpy,sys; m=runpy.run_path(sys.argv[1]);\n'
        'try: m["read"](sys.argv[2])\n'
        'except (OSError,ValueError): sys.exit(0)\n'
        'sys.exit(1)\n'
    )
    completed = subprocess.run([sys.executable, '-I', '-B', '-c', program,
        str(LAUNCHER), str(target)], stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
    assert completed.returncode == 0


def test_capture_handoff_preserves_bytes_and_private_writer_default(tmp_path):
    writer = L.load('handoff_private_writer', ROOT / L.TOOLS / 'q4_request_io_v0.py')
    capture = tmp_path / 'capture.json'
    raw = b'{"record_origin":"synthetic","terminal":{"status":"complete"}}\n'
    writer.write_new(capture, raw)
    before = capture.stat()
    assert stat.S_IMODE(before.st_mode) == 0o600

    L.handoff_capture(capture, L.digest(raw))

    after = capture.stat()
    assert stat.S_IMODE(after.st_mode) == 0o444
    assert (after.st_dev, after.st_ino, after.st_uid, after.st_gid, after.st_mtime_ns) == (
        before.st_dev, before.st_ino, before.st_uid, before.st_gid, before.st_mtime_ns)
    assert capture.read_bytes() == raw
    another = tmp_path / 'unrelated.json'; writer.write_new(another, raw)
    assert stat.S_IMODE(another.stat().st_mode) == 0o600


@pytest.mark.parametrize('change', ['digest', 'symlink', 'parent-symlink', 'hardlink',
                                  'owner', 'mode', 'oversize'])
def test_capture_handoff_rejects_before_granting_read_access(tmp_path, monkeypatch, change):
    writer = L.load('handoff_rejected_private_writer', ROOT / L.TOOLS / 'q4_request_io_v0.py')
    directory = tmp_path / 'selected'; directory.mkdir()
    capture = directory / 'capture.json'; raw = b'authored private capture\n'
    writer.write_new(capture, raw)
    target, expected = capture, L.digest(raw)
    if change == 'digest':
        expected = '0' * 64
    elif change == 'symlink':
        target = tmp_path / 'alias.json'; target.symlink_to(capture)
    elif change == 'parent-symlink':
        alias = tmp_path / 'alias'; alias.symlink_to(directory, target_is_directory=True)
        target = alias / capture.name
    elif change == 'hardlink':
        target = tmp_path / 'alias.json'; os.link(capture, target)
    elif change == 'owner':
        owner = capture.stat().st_uid
        monkeypatch.setattr(L.os, 'geteuid', lambda: owner + 1)
    elif change == 'mode':
        capture.chmod(0o644)
    else:
        monkeypatch.setattr(L, 'MAX_MEMBER', len(raw) - 1)
    before = capture.stat()
    changed_modes = []
    real_chmod = os.fchmod

    def chmod(fd, mode):
        changed_modes.append(mode); real_chmod(fd, mode)

    monkeypatch.setattr(L.os, 'fchmod', chmod)
    with pytest.raises((L.HostedError, OSError)):
        L.handoff_capture(target, expected)
    assert changed_modes == []
    assert capture.read_bytes() == raw and capture.stat().st_mode == before.st_mode


def test_uid65534_reads_handed_capture_but_cannot_write_or_replace_it():
    """Use actual DAC and the actual reader; no service, model or network is run."""
    if sys.platform != 'linux' or not hasattr(os, 'fork'):
        pytest.skip('The hosted reader identity requires Linux UID transitions.')
    prefix = []
    if os.geteuid() != 0:
        sudo = shutil.which('sudo')
        if sudo is None:
            pytest.skip('Root or passwordless sudo is required for the UID65534 regression.')
        permitted = subprocess.run([sudo, '-n', 'true'], stdin=subprocess.DEVNULL,
                                   capture_output=True, timeout=5)
        if permitted.returncode:
            pytest.skip('Passwordless sudo is unavailable for the UID65534 regression.')
        prefix = [sudo, '-n', '--']
    program = r'''
import json, os, runpy, stat, sys, tempfile
from pathlib import Path
launcher, writer, checker = (runpy.run_path(path) for path in sys.argv[1:])
assert os.geteuid() == 0
os.umask(0o077)
raw = b'{"record_origin":"synthetic","private_capture":true}\n'

def probe(path):
    read_fd, write_fd = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(read_fd)
        result = {}
        try:
            os.setgroups([]); os.setgid(65534); os.setuid(65534)
            result.update(uid=os.geteuid(), gid=os.getegid())
            try:
                result['bytes'] = checker['_read'](path)[0].hex()
            except PermissionError:
                result['read_denied'] = True
            try:
                fd = os.open(path, os.O_WRONLY | os.O_NOFOLLOW); os.close(fd)
                result['write_denied'] = False
            except PermissionError:
                result['write_denied'] = True
            with tempfile.TemporaryDirectory(prefix='pulse-handoff-child-', dir='/tmp') as name:
                replacement = Path(name) / 'replacement'
                replacement.write_bytes(b'authored replacement')
                try:
                    os.replace(replacement, path); result['replace_denied'] = False
                except PermissionError:
                    result['replace_denied'] = True
        except BaseException as exc:
            result['error'] = repr(exc)
        os.write(write_fd, json.dumps(result).encode()); os.close(write_fd)
        os._exit(0)
    os.close(write_fd)
    with os.fdopen(read_fd, 'rb') as stream:
        result = json.loads(stream.read())
    assert os.waitpid(pid, 0)[1] == 0
    assert 'error' not in result, result
    return result

with tempfile.TemporaryDirectory(prefix='pulse-handoff-root-', dir='/tmp') as name:
    directory = Path(name); directory.chmod(0o755)
    capture = directory / 'capture.json'; writer['write_new'](capture, raw)
    assert capture.stat().st_uid == 0 and stat.S_IMODE(capture.stat().st_mode) == 0o600
    before = probe(capture)
    assert before == {'uid':65534, 'gid':65534, 'read_denied':True,
                      'write_denied':True, 'replace_denied':True}, before
    launcher['handoff_capture'](capture, launcher['digest'](raw))
    after = probe(capture)
    assert after == {'uid':65534, 'gid':65534, 'bytes':raw.hex(),
                     'write_denied':True, 'replace_denied':True}, after
    assert capture.read_bytes() == raw and capture.stat().st_uid == 0
    assert stat.S_IMODE(capture.stat().st_mode) == 0o444
    print('UID65534 read-only capture handoff verified')
'''
    result = subprocess.run([*prefix, sys.executable, '-I', '-B', '-c', program,
        str(LAUNCHER), str(ROOT / L.TOOLS / 'q4_request_io_v0.py'),
        str(ROOT / L.POSTFLIGHT)], stdin=subprocess.DEVNULL,
        capture_output=True, timeout=20)
    assert result.returncode == 0, (result.stdout + result.stderr).decode(errors='replace')
    assert result.stdout == b'UID65534 read-only capture handoff verified\n'


def _put(path, raw=b'authored test data\n'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


def test_carrier_allowlist_preserves_partial_observations_without_runtime_payloads(tmp_path):
    work = tmp_path / 'work'; work.mkdir()
    _put(work / 'evidence/run.json', L.encode({'status': 'INCOMPLETE'}))
    _put(work / 'evidence/capture.json', b'{"terminal":{"status":"incomplete"}}\n')
    _put(work / 'capture/stdout/model-000001.bin', b'{"raw":"prefix"}\n')
    _put(work / 'capture/logs/model.log')
    _put(work / 'evidence/runtime/installation.json')
    _put(work / 'postflight/tokens.json')
    _put(work / 'capture/bundle/model/model.safetensors', b'not-for-upload')
    _put(work / 'capture/runtime/bin/python', b'not-for-upload')
    _put(work / 'runtime-preparation/runtime.zip', b'not-for-upload')
    _put(work / 'private-unselected.txt', b'not-for-upload')
    _put(work / 'postflight/extra-unselected.json', b'not-for-upload')
    runtime = SimpleNamespace(EVIDENCE_FILES=('installation.json',), LOG_FILES=())
    post = SimpleNamespace(OUTPUT_FILES=('tokens.json',))
    files = L.evidence_files(work, [], runtime, post)
    assert set(files) == {'run.json', 'capture.json', 'runtime/installation.json',
                         'postflight/tokens.json', 'capture/logs/model.log',
                         'capture/stdout/model-000001.bin'}
    destination = tmp_path / 'published'; destination.mkdir()
    receipt = L.publish(files, destination, {'status': 'INCOMPLETE', **L.CLAIMS})
    with zipfile.ZipFile(destination / 'evidence.zip') as archive:
        assert set(archive.namelist()) == set(files) | {'MANIFEST.json'}
        manifest = json.loads(archive.read('MANIFEST.json'))
        assert manifest['complete_observation'] is False
        assert archive.read('capture/stdout/model-000001.bin') == b'{"raw":"prefix"}\n'
        for row in manifest['files']:
            assert row['sha256'] == hashlib.sha256(archive.read(row['path'])).hexdigest()
    assert receipt['artifact']['sha256'] == hashlib.sha256((destination / 'evidence.zip').read_bytes()).hexdigest()
    assert receipt['production_gate_eligible'] is False


def test_publication_detects_changed_original_between_inventory_and_zip(tmp_path, monkeypatch):
    source = _put(tmp_path / 'capture.json', b'original capture\n')
    destination = tmp_path / 'out'; destination.mkdir()
    original_read = L.read; calls = 0

    def change_after_inventory(path, *args, **kwargs):
        nonlocal calls
        raw = original_read(path, *args, **kwargs)
        if Path(path) == source:
            calls += 1
            if calls == 1:
                source.write_bytes(b'substituted capture\n')
        return raw

    monkeypatch.setattr(L, 'read', change_after_inventory)
    with pytest.raises(L.HostedError) as caught:
        L.publish({'capture.json': source}, destination, {'status': 'INCOMPLETE'})
    assert caught.value.code == 'hosted_evidence_changed'
    assert not (destination / 'receipt.json').exists()


def test_publication_refuses_oversized_aggregate_before_creating_zip(tmp_path, monkeypatch):
    first = _put(tmp_path / 'one.bin', b'123456')
    second = _put(tmp_path / 'two.bin', b'789012')
    destination = tmp_path / 'out'; destination.mkdir()
    monkeypatch.setattr(L, 'MAX_EVIDENCE', 10)
    with pytest.raises(L.HostedError) as caught:
        L.publish({'one.bin': first, 'two.bin': second}, destination, {'status': 'INCOMPLETE'})
    assert caught.value.code == 'hosted_carrier_total'
    assert not list(destination.iterdir())


def test_published_evidence_cannot_be_overwritten(tmp_path):
    source = _put(tmp_path / 'capture.json', b'original capture\n')
    destination = tmp_path / 'out'; destination.mkdir()
    L.publish({'capture.json': source}, destination, {'status': 'INCOMPLETE', **L.CLAIMS})
    previous = {p.name: p.read_bytes() for p in destination.iterdir()}
    with pytest.raises(FileExistsError):
        L.publish({'capture.json': source}, destination, {'status': 'INCOMPLETE', **L.CLAIMS})
    assert {p.name: p.read_bytes() for p in destination.iterdir()} == previous


def test_output_refuses_duplicate_attempt_and_symlink_parent(tmp_path):
    env = dispatch_env(); env['RUNNER_TEMP'] = str(tmp_path)
    context = L.dispatch_context(env, COMMIT)
    output = L.output_directory(env, context); _put(output / 'original.bin')
    with pytest.raises(FileExistsError):
        L.output_directory(env, context)
    assert (output / 'original.bin').read_bytes() == b'authored test data\n'
    linked = tmp_path / 'linked'; linked.symlink_to(tmp_path, target_is_directory=True)
    env['RUNNER_TEMP'] = str(linked)
    with pytest.raises(L.HostedError):
        L.output_directory(env, context)


@pytest.mark.parametrize('failure', ['acknowledgement', 'start', 'process', 'cleanup'])
def test_postflight_failure_always_cleans_and_retains_native_diagnostics(tmp_path, monkeypatch, failure):
    work = tmp_path / 'work'; work.mkdir()
    evidence = work / 'evidence'; evidence.mkdir()
    logs = work / 'logs'; logs.mkdir()
    _put(evidence / 'prelaunch.json', b'{}\n'); _put(evidence / 'capture.json', b'{}\n')
    service = SimpleNamespace(observation={'record_origin': 'synthetic'}, deadline=10)
    service.reader = SimpleNamespace(line=lambda deadline:
        b'unexpected\n' if failure == 'acknowledgement' else b'finite_family_postflight_verified\n')
    closed = []

    def complete():
        if failure == 'process':
            raise L.HostedError('synthetic_process_failure')

    service.complete = complete
    life = SimpleNamespace(services=[], cleanup_details={'record_origin': 'synthetic'})

    def start(*args):
        life.services.append(service)
        if failure == 'start':
            raise L.HostedError('synthetic_start_failure')
        return service

    def cleanup():
        closed.append(True)
        return {'cleanup_complete': failure != 'cleanup', 'services': [],
                'errors': ['synthetic_cleanup_failure'] if failure == 'cleanup' else []}

    life.start, life.cleanup = start, cleanup
    frozen = []

    def directory(path, **kwargs):
        path.mkdir(); return path

    native = SimpleNamespace(Lifecycle=lambda: life, private_directory=directory,
                             freeze=lambda path: frozen.append(path))
    monkeypatch.setattr(L, 'load', lambda *args: native)
    with pytest.raises(L.HostedError):
        L.postflight(tmp_path / 'source', tmp_path / 'capture', evidence, work, logs, 10)
    assert closed == [True] and frozen == [work / 'postflight']
    cleanup_record = json.loads((evidence / 'postflight-cleanup.json').read_bytes())
    assert cleanup_record['cleanup_complete'] is (failure != 'cleanup')
    assert (evidence / 'postflight-cleanup-diagnostics.json').is_file()
    assert (evidence / 'postflight-sandbox.json').is_file()


def test_manual_workflow_never_captures_on_push_or_pull_request():
    workflow = yaml.load((ROOT / L.WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    assert set(workflow['on']) == {'workflow_dispatch'}
    inputs = workflow['on']['workflow_dispatch']['inputs']
    assert inputs['authorize']['type'] == 'boolean' and inputs['authorize']['default'] == 'false'
    assert set(inputs) == {'source_commit', 'input_usd_per_million_tokens',
                          'output_usd_per_million_tokens', 'pricing_table_id', 'cost_basis', 'authorize'}
    for name in set(inputs) - {'authorize'}:
        assert inputs[name]['required'] == 'true' and 'default' not in inputs[name]
    assert set(workflow['permissions'].values()) == {'read'}
    job = workflow['jobs']['acquire']
    assert job['runs-on'] == 'ubuntu-24.04' and 1 <= int(job['timeout-minutes']) <= 165
    assert workflow['concurrency']['cancel-in-progress'] == 'false'
    for step in job['steps']:
        if 'uses' in step:
            assert re.fullmatch(r'actions/[A-Za-z0-9_-]+@[0-9a-f]{40}', step['uses'])
    setup = next(step for step in job['steps'] if step.get('uses', '').startswith('actions/setup-python@'))
    assert setup['with']['python-version'] == '3.11.16'


def test_workflow_retains_only_bounded_publication_after_failure_or_interrupt():
    workflow = yaml.load((ROOT / L.WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    job = workflow['jobs']['acquire']
    capture = next(step for step in job['steps'] if step.get('id') == 'capture')
    assert '/usr/bin/timeout' in capture['run'] and ' -I -B ' in capture['run']
    assert '--kill-after=' in capture['run']
    upload = next(step for step in job['steps'] if step.get('uses', '').startswith('actions/upload-artifact@'))
    assert 'always()' in upload['if']
    assert "'cancelled'" in upload['if'] or "!= 'skipped'" in upload['if']
    paths = upload['with']['path'].splitlines()
    assert len(paths) == 3 and {p.rsplit('/', 1)[-1] for p in paths} == {'evidence.zip', 'receipt.json', 'failure.json'}
    assert all('**' not in path and 'github.workspace' not in path for path in paths)
    assert upload['with']['retention-days'] == '30' and upload['with']['overwrite'] == 'false'


def authored_postflight_summary(tmp_path):
    """Author a parent-validation candidate; this is not executed evidence."""
    source, capture, evidence, output = (tmp_path / name for name in ('source', 'capture', 'evidence', 'output'))
    for path in (source, capture, evidence, output):
        path.mkdir()
    bridge_raw = (ROOT / L.POSTFLIGHT).read_bytes()
    _put(source / L.POSTFLIGHT, bridge_raw)
    bridge = L.load('authored_postflight_contract', ROOT / L.POSTFLIGHT)
    binding = lambda raw: {'sha256': L.digest(raw), 'size_bytes': len(raw)}
    selected = {'source': {'commit': COMMIT, 'files': []}, 'runtime': {'sha256': 'e' * 64}}
    pre_raw, capture_raw = L.encode(selected), b'{"authored_parent_validation_candidate":true}\n'
    _put(evidence / 'prelaunch.json', pre_raw); _put(evidence / 'capture.json', capture_raw)
    for name in bridge.OUTPUT_FILES:
        _put(output / name, (name + '\n').encode())
    stages = []
    for index, (name, script, seconds) in enumerate(bridge.STAGES):
        implementation = (ROOT / L.TOOLS / script).read_bytes()
        _put(capture / 'source' / L.TOOLS / script, implementation)
        stages.append({'name': name, 'entrypoint': L.TOOLS + script, 'status': 'completed',
            'implementation': binding(implementation), 'timeout_seconds': seconds,
            'exit_code': 1 if name in ('family-produce', 'q4-produce') else 0,
            'process_id': index + 100, 'failure_code': None,
            'stdout': binding((output / (name + '.stdout.bin')).read_bytes()),
            'stderr': binding((output / (name + '.stderr.bin')).read_bytes())})
    summary = {
        'record_type': 'required_gate_hosted_postflight_v0', 'schema_version': 1,
        'postflight_verification': 'MATCH', 'record_origin': 'recorded_unattested',
        'tokenization_verification': 'MATCH', 'projection_verification': 'MATCH',
        'family_verification': 'MATCH', 'q4_verification': 'MATCH',
        'input_digests_rechecked': True, 'generation_executed': False, **L.CLAIMS,
        'inputs': {'prelaunch': binding(pre_raw), 'transcript': binding(capture_raw)},
        'source_commit': COMMIT, 'source_selection_sha256': L.digest(L.encode(selected['source'])),
        'runtime_selection_sha256': selected['runtime']['sha256'], 'bridge': binding(bridge_raw),
        'family_metric_pass': False, 'q4_metric_pass': False, 'stages': stages,
        'members': [{'path': name, **binding((output / name).read_bytes())}
                    for name in sorted(set(bridge.OUTPUT_FILES) - {'postflight.json'})],
    }
    (output / 'postflight.json').write_bytes(L.encode(summary))
    return summary, source, capture, evidence, output, bridge


def test_parent_guard_accepts_complete_checked_metric_fail(tmp_path):
    arguments = authored_postflight_summary(tmp_path)
    checked = L.verify_postflight_summary(*arguments)
    assert checked['postflight_verification'] == 'MATCH'
    assert checked['family_metric_pass'] is checked['q4_metric_pass'] is False
    assert checked['production_gate_eligible'] is False


@pytest.mark.parametrize('change', ['missing-summary', 'synthetic', 'changed-input',
                                   'missing-member', 'missing-stage', 'missing-process',
                                   'promoted-negative', 'authority', 'log-change'])
def test_parent_guard_rejects_missing_or_contradictory_postflight_evidence(tmp_path, change):
    args = list(authored_postflight_summary(tmp_path)); summary, _, _, evidence, output, _ = args
    if change == 'missing-summary':
        args[0] = {}
    elif change == 'synthetic':
        summary['postflight_verification'] = 'SYNTHETIC_MATCH'
        summary['record_origin'] = 'synthetic'
    elif change == 'changed-input':
        (evidence / 'capture.json').write_bytes(b'{"changed":true}\n')
    elif change == 'missing-member':
        summary['members'].pop()
    elif change == 'missing-stage':
        summary['stages'].pop()
    elif change == 'missing-process':
        summary['stages'][0]['process_id'] = None
    elif change == 'promoted-negative':
        summary['family_metric_pass'] = True
    elif change == 'authority':
        summary['production_gate_eligible'] = True
    else:
        (output / 'token-check.stdout.bin').write_bytes(b'changed-checker-output\n')
    with pytest.raises(L.HostedError):
        L.verify_postflight_summary(*args)


def test_orchestration_preserves_incomplete_capture_without_projection(tmp_path, monkeypatch):
    """Exercise the real outer failure/publication path with synthetic phase doubles."""
    workload, cases = selected_inputs()
    root = tmp_path / 'selected'; root.mkdir()
    workload_raw = L.encode(workload); _put(root / L.WORKLOAD, workload_raw)
    rows = [{'path': L.WORKLOAD, 'size_bytes': len(workload_raw),
             'sha256': L.digest(workload_raw), 'executable': False}]
    varlib, runner_temp = tmp_path / 'varlib', tmp_path / 'runner-temp'
    varlib.mkdir(); runner_temp.mkdir()
    env = dispatch_env(); env['RUNNER_TEMP'] = str(runner_temp)
    monkeypatch.setattr(L, 'Path', lambda value: varlib if str(value) == '/var/lib' else Path(value))
    monkeypatch.setattr(L.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(L, 'sys', SimpleNamespace(version_info=(3, 11, 16),
        flags=SimpleNamespace(isolated=1), dont_write_bytecode=True,
        executable=sys.executable, stderr=sys.stderr))
    monkeypatch.setattr(L, 'source_closure', lambda *args: rows)
    restore = SimpleNamespace(EVIDENCE_FILES=(), LOG_FILES=(), restore_runtime=lambda **kwargs:
        {'runtime_root': tmp_path / 'synthetic-runtime', 'bundle': tmp_path / 'synthetic-model'})
    post = SimpleNamespace(OUTPUT_FILES=())
    monkeypatch.setattr(L, 'load', lambda name, path: restore if name == 'hosted_frozen_restore' else post)
    common = SimpleNamespace(load_resources=lambda root: {'resources': {'model_cases': cases}}, encode=L.encode)
    preparer = SimpleNamespace(prepare=lambda *args, **kwargs:
        {'record_type': 'synthetic_prelaunch', 'request': args[0]})
    raw_prefix = b'partial-frame:\xff\n'
    incomplete = L.encode({'record_origin': 'synthetic', 'terminal': {'status': 'incomplete'}})

    def rejected_controller(arguments):
        out = Path(arguments[arguments.index('--out') + 1])
        capture = Path(arguments[arguments.index('--workspace') + 1])
        _put(out, incomplete); _put(capture / 'capture.json', incomplete)
        _put(capture / 'stdout/model-000001.bin', raw_prefix)
        return 2

    controller = SimpleNamespace(qualify_host=lambda: None, main=rejected_controller)
    monkeypatch.setattr(L, 'frozen_imports', lambda source: (common, preparer, controller))
    postflight_calls = []
    monkeypatch.setattr(L, 'postflight', lambda *args: postflight_calls.append(True))
    try:
        assert L.execute(root, COMMIT, env) == 2
        destination = runner_temp / 'required-gate-family/123456789-1'
        receipt = json.loads((destination / 'receipt.json').read_bytes())
        assert receipt['status'] == 'INCOMPLETE' and receipt['failure_code'] == 'hosted_capture_incomplete'
        assert receipt['metric_results'] is None and postflight_calls == []
        assert 'independent_postflight' not in receipt['completed_phases']
        with zipfile.ZipFile(destination / 'evidence.zip') as archive:
            assert archive.read('capture.json') == incomplete
            assert archive.read('capture/stdout/model-000001.bin') == raw_prefix
            assert not any(name.startswith('postflight/') for name in archive.namelist())
            assert json.loads(archive.read('MANIFEST.json'))['complete_observation'] is False
    finally:
        for path in sorted(tmp_path.rglob('*'), key=lambda p: len(p.parts)):
            if not path.is_symlink():
                path.chmod(0o755 if path.is_dir() else 0o644)


@pytest.mark.parametrize('failure', ['handoff', 'postflight'])
def test_completed_capture_is_handed_off_before_postflight_and_failure_stays_incomplete(
        tmp_path, monkeypatch, failure):
    """The real supervisor preserves the capture when either later boundary fails."""
    writer = L.load('handoff_orchestration_writer', ROOT / L.TOOLS / 'q4_request_io_v0.py')
    real_handoff, owner = L.handoff_capture, os.geteuid()
    workload, cases = selected_inputs()
    root = tmp_path / 'selected'; root.mkdir()
    workload_raw = L.encode(workload); _put(root / L.WORKLOAD, workload_raw)
    rows = [{'path': L.WORKLOAD, 'size_bytes': len(workload_raw),
             'sha256': L.digest(workload_raw), 'executable': False}]
    varlib, runner_temp = tmp_path / 'varlib', tmp_path / 'runner-temp'
    varlib.mkdir(); runner_temp.mkdir()
    env = dispatch_env(); env['RUNNER_TEMP'] = str(runner_temp)
    monkeypatch.setattr(L, 'Path', lambda value: varlib if str(value) == '/var/lib' else Path(value))
    monkeypatch.setattr(L.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(L, 'sys', SimpleNamespace(version_info=(3, 11, 16),
        flags=SimpleNamespace(isolated=1), dont_write_bytecode=True,
        executable=sys.executable, stderr=sys.stderr))
    monkeypatch.setattr(L, 'source_closure', lambda *args: rows)
    restore = SimpleNamespace(EVIDENCE_FILES=(), LOG_FILES=(), restore_runtime=lambda **kwargs:
        {'runtime_root': tmp_path / 'synthetic-runtime', 'bundle': tmp_path / 'synthetic-model'})
    post = SimpleNamespace(OUTPUT_FILES=())
    monkeypatch.setattr(L, 'load', lambda name, path: restore if name == 'hosted_frozen_restore' else post)
    common = SimpleNamespace(load_resources=lambda root: {'resources': {'model_cases': cases}}, encode=L.encode)
    preparer = SimpleNamespace(prepare=lambda *args, **kwargs:
        {'record_type': 'synthetic_prelaunch', 'request': args[0]})
    raw = L.encode({'record_origin': 'synthetic', 'terminal': {'status': 'complete'}})
    events = []

    def controller(arguments):
        events.append('capture')
        out = Path(arguments[arguments.index('--out') + 1])
        workspace = Path(arguments[arguments.index('--workspace') + 1]); workspace.mkdir()
        writer.write_new(out, raw); writer.write_new(workspace / 'capture.json', raw)
        return 0

    def handoff(path, expected):
        assert events == ['capture'] and expected == L.digest(raw)
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        events.append('handoff')
        # The synthetic fixture belongs to the test process, not native root.
        with monkeypatch.context() as local:
            local.setattr(L.os, 'geteuid', lambda: owner + (failure == 'handoff'))
            real_handoff(path, expected)

    def postflight(_source, _capture, evidence, *_args):
        assert events == ['capture', 'handoff']
        assert (evidence / 'capture.json').read_bytes() == raw
        assert stat.S_IMODE((evidence / 'capture.json').stat().st_mode) == 0o444
        events.append('postflight')
        raise L.HostedError('synthetic_postflight_failure')

    monkeypatch.setattr(L, 'frozen_imports', lambda source:
        (common, preparer, SimpleNamespace(qualify_host=lambda: None, main=controller)))
    monkeypatch.setattr(L, 'handoff_capture', handoff)
    monkeypatch.setattr(L, 'postflight', postflight)
    try:
        assert L.execute(root, COMMIT, env) == 2
        assert events == (['capture', 'handoff'] if failure == 'handoff'
                          else ['capture', 'handoff', 'postflight'])
        destination = runner_temp / 'required-gate-family/123456789-1'
        receipt = json.loads((destination / 'receipt.json').read_bytes())
        assert receipt['status'] == 'INCOMPLETE' and receipt['metric_results'] is None
        assert receipt['capture_sha256'] == L.digest(raw)
        assert receipt['completed_phases'][-1] == 'complete_capture'
        assert receipt['failure_code'] == ('hosted_capture_handoff_file' if failure == 'handoff'
                                           else 'synthetic_postflight_failure')
        assert receipt['production_gate_eligible'] is False
        with zipfile.ZipFile(destination / 'evidence.zip') as archive:
            assert archive.read('capture.json') == archive.read('capture/workspace-capture.json') == raw
            assert json.loads(archive.read('MANIFEST.json'))['complete_observation'] is False
    finally:
        for path in sorted(tmp_path.rglob('*'), key=lambda p: len(p.parts)):
            if not path.is_symlink():
                path.chmod(0o755 if path.is_dir() else 0o644)


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
