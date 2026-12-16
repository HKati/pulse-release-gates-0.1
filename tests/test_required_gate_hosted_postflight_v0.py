#!/usr/bin/env python3
"""Real selected postflight CLIs over synthetic capture bytes.

Only the tokenizer CLI uses an explicitly SYNTHETIC_MATCH test seam. No model,
tokenizer, inference, native service or external network is used. The disposable
test venv exposes installed schema dependencies, not a native measurement runtime.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import venv

import pytest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'PULSE_safe_pack_v0/tools'


def load(name, path):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


P = load('hosted_postflight_under_test', TOOLS / 'check_required_gate_hosted_postflight_v0.py')
F = load('hosted_postflight_synthetic_fixtures',
         Path(__file__).with_name('test_required_gate_family_projection_v0.py'))
C = F.C


@pytest.fixture(scope='module')
def test_runtime(tmp_path_factory):
    path = tmp_path_factory.mktemp('postflight-synthetic-runtime') / 'runtime'
    venv.EnvBuilder(with_pip=False, symlinks=False, system_site_packages=True).create(path)
    # A nested venv otherwise sees only the base interpreter's site-packages,
    # not this explicitly selected test installation. This fixture-only path
    # is part of the synthetic runtime inventory and is never a native receipt.
    site = path / ('lib/python%d.%d/site-packages' % sys.version_info[:2])
    (site / 'postflight_test_dependencies.pth').write_text(
        sysconfig.get_path('purelib') + '\n', encoding='utf-8')
    files = C.runtime_inventory(path)
    return path, {'interpreter': 'bin/python', 'files': files, 'sha256': C.digest(C.encode(files))}


class SyntheticRun:
    def __init__(self, path, runtime, *, negative=False):
        self.path = path
        self.capture_source = path / 'capture-source'
        self.bundle = path / 'bundle'; self.bundle.mkdir()
        self.runtime, runtime_descriptor = runtime
        self.case = F.AcquisitionCase(path)
        source_rows = []
        for name in C.selected_source_paths(ROOT):
            original, destination = ROOT / name, self.capture_source / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(original, destination)
            source_rows.append({'path': name, **C.binding(original.read_bytes()),
                                'executable': bool(original.stat().st_mode & 0o111)})
        self.case.prelaunch['source']['files'] = source_rows
        self.case.prelaunch['runtime'] = copy.deepcopy(runtime_descriptor)
        if negative:
            self.case.prelaunch['measurement']['pricing'].update(
                input_usd_per_million_tokens='100000', output_usd_per_million_tokens='100000')
            self.case.responses({'mp-002': 'COMPLETE SYNTHETIC WRONG RESPONSE'})
        self.case.transcript['observer']['source_after_sha256'] = C.digest(
            C.encode(self.case.prelaunch['source']))
        self.case.transcript['observer']['runtime_after_sha256'] = runtime_descriptor['sha256']
        self.case.context()
        self.prelaunch, self.transcript = path / 'prelaunch.json', path / 'capture.json'
        self.prelaunch.write_bytes(C.encode(self.case.prelaunch))
        self.transcript.write_bytes(C.encode(self.case.transcript))
        self.out = path / 'postflight'
        self.called = []

    def arguments(self):
        return {'source_root': ROOT, 'capture_source_root': self.capture_source,
                'runtime_root': self.runtime, 'bundle': self.bundle,
                'prelaunch': self.prelaunch, 'expected_prelaunch_sha256': C.digest(self.prelaunch.read_bytes()),
                'transcript': self.transcript, 'expected_transcript_sha256': C.digest(self.transcript.read_bytes()),
                'out_dir': self.out, 'test_runner': self.runner}

    def token_receipt(self):
        return {'record_type': 'required_gate_family_token_verification_v0', 'schema_version': 1,
                'prelaunch_sha256': C.digest(self.prelaunch.read_bytes()),
                'transcript_sha256': C.digest(self.transcript.read_bytes()),
                'model_input_selection_sha256': self.case.prelaunch['model_input_selection_sha256'],
                'checked_requests': len(self.case.prelaunch['requests']),
                'tokenization_verification': 'SYNTHETIC_MATCH', 'generation_executed': False,
                'execution_authentication': 'UNESTABLISHED',
                'release_applicability': 'UNESTABLISHED', 'authority_effect': 'none'}

    def runner(self, **arguments):
        self.called.append(arguments['stage'])
        if arguments['stage'] != 'token-check':
            return P._run_cli(**arguments)
        command = arguments['command']
        target = Path(command[command.index('--out') + 1])
        P.write_new(target, C.encode(self.token_receipt()))
        P.write_new(arguments['stdout_path'], b'Explicit synthetic token CLI fixture; no tokenizer executed.\n')
        P.write_new(arguments['stderr_path'], b'')
        return {'exit_code': 0, 'process_id': None, 'failure_code': None}


@pytest.mark.parametrize('negative', [False, True])
def test_real_independent_clis_verify_full_synthetic_capture_and_valid_fail(tmp_path, test_runtime, negative):
    fixture = SyntheticRun(tmp_path, test_runtime, negative=negative)
    original = (fixture.prelaunch.read_bytes(), fixture.transcript.read_bytes())
    result = P.run_postflight(**fixture.arguments())
    assert result['postflight_verification'] == 'SYNTHETIC_MATCH'
    assert result['tokenization_verification'] == result['projection_verification'] == 'SYNTHETIC_MATCH'
    assert result['family_metric_pass'] is (not negative)
    assert result['q4_metric_pass'] is (not negative)
    assert result['family_verification'] == result['q4_verification'] == 'MATCH'
    assert result['generation_executed'] is False
    assert result['input_digests_rechecked'] is True
    assert result['production_gate_eligible'] is False
    assert result['execution_authentication'] == result['release_applicability'] == 'UNESTABLISHED'
    assert fixture.called == [row[0] for row in P.STAGES]
    assert set(os.listdir(fixture.out)) == set(P.OUTPUT_FILES)
    assert len(result['members']) == 23 and len(P.OUTPUT_FILES) == 24
    assert result['stages'][0]['process_id'] is None
    process_ids = [row['process_id'] for row in result['stages'][1:]]
    assert len(set(process_ids)) == 6 and all(type(pid) is int and pid > 0 for pid in process_ids)
    assert [row['exit_code'] for row in result['stages']] == (
        [0, 0, 0, 1, 0, 1, 0] if negative else [0] * 7)
    assert all(row['status'] == 'completed' for row in result['stages'])
    assert (fixture.prelaunch.read_bytes(), fixture.transcript.read_bytes()) == original
    for member in result['members']:
        assert C.binding((fixture.out / member['path']).read_bytes()) == {
            key: member[key] for key in ('sha256', 'size_bytes')}
    family = json.loads((fixture.out / 'family-report.json').read_bytes())
    assert family['tokenization_verification'] == 'NOT_PERFORMED'
    assert json.loads((fixture.out / 'q4-report.json').read_bytes())['counts']['n_eligible_requests'] == 200


@pytest.mark.parametrize('fault', ['binding', 'count', 'native-promotion', 'generation', 'authority'])
def test_forged_token_receipt_stops_before_projection(tmp_path, test_runtime, fault):
    fixture = SyntheticRun(tmp_path, test_runtime)
    original = fixture.token_receipt

    def changed():
        value = original()
        if fault == 'binding': value['transcript_sha256'] = '0' * 64
        elif fault == 'count': value['checked_requests'] -= 1
        elif fault == 'native-promotion': value['tokenization_verification'] = 'MATCH'
        elif fault == 'generation': value['generation_executed'] = True
        elif fault == 'authority': value['release_applicability'] = 'ESTABLISHED'
        return value

    fixture.token_receipt = changed
    with pytest.raises(P.PostflightError):
        P.run_postflight(**fixture.arguments())
    failure = json.loads((fixture.out / 'postflight.json').read_bytes())
    assert failure['postflight_verification'] == 'REJECTED'
    assert fixture.called == ['token-check']
    assert not (fixture.out / 'family-observations.json').exists()
    assert (fixture.out / 'tokens.json').exists()


def test_projection_receipt_must_bind_actual_candidate_bytes(tmp_path, test_runtime):
    fixture = SyntheticRun(tmp_path, test_runtime)
    runner = fixture.runner

    def mutate(**arguments):
        result = runner(**arguments)
        if arguments['stage'] == 'projection-check':
            path = fixture.out / 'projection-verification.json'
            value = json.loads(path.read_bytes())
            value['projections']['q4_plan']['sha256'] = '0' * 64
            path.write_bytes(C.encode(value))
        return result

    args = fixture.arguments(); args['test_runner'] = mutate
    with pytest.raises(P.PostflightError, match='postflight_projection_receipt'):
        P.run_postflight(**args)
    assert fixture.called == ['token-check', 'project', 'projection-check']
    assert not (fixture.out / 'family-report.json').exists()


def test_success_exit_without_checker_receipt_is_not_verification(tmp_path, test_runtime):
    fixture = SyntheticRun(tmp_path, test_runtime)
    runner = fixture.runner

    def missing(**arguments):
        result = runner(**arguments)
        if arguments['stage'] == 'projection-check':
            (fixture.out / 'projection-verification.json').unlink()
        return result

    args = fixture.arguments(); args['test_runner'] = missing
    with pytest.raises(P.PostflightError, match='postflight_stage_output_extent'):
        P.run_postflight(**args)
    assert json.loads((fixture.out / 'postflight.json').read_bytes())['stages'][-1]['status'] == 'failed'
    assert not (fixture.out / 'family-report.json').exists()


def test_failed_metric_stage_preserves_prior_verified_reports_and_stops(tmp_path, test_runtime):
    fixture = SyntheticRun(tmp_path, test_runtime)
    runner = fixture.runner

    def fail(**arguments):
        if arguments['stage'] == 'q4-produce':
            fixture.called.append(arguments['stage'])
            P.write_new(arguments['stdout_path'], b'')
            P.write_new(arguments['stderr_path'], b'Explicit synthetic invalid-input refusal.\n')
            return {'exit_code': 2, 'process_id': None, 'failure_code': None}
        return runner(**arguments)

    args = fixture.arguments(); args['test_runner'] = fail
    with pytest.raises(P.PostflightError, match='postflight_stage_failed:q4-produce'):
        P.run_postflight(**args)
    assert fixture.called == [row[0] for row in P.STAGES[:6]]
    assert (fixture.out / 'family-verification.json').is_file()
    assert not (fixture.out / 'q4-verification.json').exists()
    failure = json.loads((fixture.out / 'postflight.json').read_bytes())
    assert failure['stages'][-1]['exit_code'] == 2
    assert failure['postflight_verification'] == 'REJECTED'
    assert failure['input_digests_rechecked'] is True


@pytest.mark.parametrize('target', ['capture', 'source', 'earlier-report'])
def test_inputs_and_previously_checked_outputs_cannot_change_between_stages(tmp_path, test_runtime, target):
    fixture = SyntheticRun(tmp_path, test_runtime)
    runner = fixture.runner

    def mutate(**arguments):
        result = runner(**arguments)
        if target != 'earlier-report' and arguments['stage'] == 'token-check':
            path = (fixture.transcript if target == 'capture' else fixture.capture_source /
                    'PULSE_safe_pack_v0/tools/q4_request_io_v0.py')
            path.write_bytes(path.read_bytes() + b'\n')
        if target == 'earlier-report' and arguments['stage'] == 'family-check':
            path = fixture.out / 'family-report.json'
            value = json.loads(path.read_bytes()); value['metric_pass'] = False
            path.write_bytes(C.encode(value))
        return result

    args = fixture.arguments(); args['test_runner'] = mutate
    with pytest.raises(P.PostflightError, match='postflight_input_or_prior_output_changed'):
        P.run_postflight(**args)
    failure = json.loads((fixture.out / 'postflight.json').read_bytes())
    assert failure['postflight_verification'] == 'REJECTED'
    assert failure['input_digests_rechecked'] is False
    assert 'q4-produce' not in fixture.called


@pytest.mark.parametrize('fault', ['occupied', 'alias', 'symlink'])
def test_output_refusal_happens_before_any_cli_and_preserves_existing_bytes(tmp_path, test_runtime, fault):
    fixture = SyntheticRun(tmp_path, test_runtime)
    if fault == 'occupied':
        fixture.out.mkdir(); (fixture.out / 'keep.txt').write_bytes(b'owner bytes')
    elif fault == 'alias':
        fixture.out = fixture.capture_source / 'postflight'
    else:
        target = tmp_path / 'real-output'; target.mkdir()
        fixture.out.symlink_to(target, target_is_directory=True)
    with pytest.raises((P.PostflightError, OSError)):
        P.run_postflight(**fixture.arguments())
    assert fixture.called == []
    if fault == 'occupied':
        assert (fixture.out / 'keep.txt').read_bytes() == b'owner bytes'


def test_injected_runner_cannot_claim_recorded_native_execution(tmp_path, test_runtime):
    fixture = SyntheticRun(tmp_path, test_runtime)
    value = json.loads(fixture.transcript.read_bytes()); value['record_origin'] = 'recorded_unattested'
    fixture.transcript.write_bytes(C.encode(value))
    with pytest.raises(P.PostflightError, match='postflight_origin'):
        P.run_postflight(**fixture.arguments())
    assert fixture.called == []


def test_real_subprocess_retains_original_non_utf8_stdout_and_stderr(tmp_path):
    result = P._run_cli(stage='byte-test', command=[sys.executable, '-I', '-B', '-c',
        'import os; os.write(1,b"\\x00\\xffstdout"); os.write(2,b"stderr\\n")'],
        stdout_path=tmp_path / 'stdout.bin', stderr_path=tmp_path / 'stderr.bin',
        timeout_seconds=5, cwd=tmp_path)
    assert result['exit_code'] == 0 and result['failure_code'] is None
    assert (tmp_path / 'stdout.bin').read_bytes() == b'\x00\xffstdout'
    assert (tmp_path / 'stderr.bin').read_bytes() == b'stderr\n'


def test_subprocess_log_limit_and_deadline_are_bounded(tmp_path, monkeypatch):
    monkeypatch.setattr(P, 'MAX_LOG_BYTES', 32)
    result = P._run_cli(stage='limit-test', command=[sys.executable, '-I', '-B', '-c',
        'import os; os.write(1,b"x"*1024)'], stdout_path=tmp_path / 'limit-out.bin',
        stderr_path=tmp_path / 'limit-err.bin', timeout_seconds=5, cwd=tmp_path)
    assert result['failure_code'] == 'postflight_stage_output_limit'
    assert (tmp_path / 'limit-out.bin').read_bytes() == b'x' * 32
    result = P._run_cli(stage='timeout-test', command=[sys.executable, '-I', '-B', '-c',
        'import time; time.sleep(2)'], stdout_path=tmp_path / 'time-out.bin',
        stderr_path=tmp_path / 'time-err.bin', timeout_seconds=0.1, cwd=tmp_path)
    assert result['failure_code'] == 'postflight_stage_timeout' and result['exit_code'] != 0


def test_native_cli_refuses_unqualified_test_runtime_without_success_ack(tmp_path):
    command = [sys.executable, '-I', '-B', str(TOOLS / 'check_required_gate_hosted_postflight_v0.py')]
    for option in ('source-root', 'capture-source-root', 'runtime-root', 'bundle',
                   'prelaunch', 'transcript', 'out-dir'):
        command += ['--' + option, str(tmp_path / option)]
    command += ['--expected-prelaunch-sha256', 'a' * 64, '--expected-transcript-sha256', 'b' * 64]
    result = subprocess.run(command, capture_output=True, timeout=5, check=False)
    assert result.returncode == 2 and result.stdout == b''
    assert b'ERROR: postflight_' in result.stderr
    assert not (tmp_path / 'out-dir').exists()


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
