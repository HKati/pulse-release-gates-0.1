#!/usr/bin/env python3
"""Synthetic controller tests: no systemd, model, tokenizer or native execution."""
from __future__ import annotations

import copy
import importlib
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'PULSE_safe_pack_v0/tools'
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
A = importlib.import_module('acquire_required_gate_family_v0')
P = importlib.import_module('prepare_required_gate_family_acquisition_v0')
C = A.C
from test_required_gate_family_projection_v0 import AcquisitionCase


class Clock:
    def __init__(self):
        self.ns = 1000000000

    def monotonic_ns(self):
        return self.ns

    def monotonic(self):
        return self.ns / 1e9

    def advance(self, ns=1000000):
        self.ns += ns


class FakeService:
    def __init__(self, mode, case, clock, deadline, *, bad_response=None, late_response=None,
                 bad_sanitizer=None, late_sanitizer=None):
        self.mode, self.case, self.clock, self.deadline = mode, case, clock, deadline
        self.bad_response, self.late_response = bad_response, late_response
        self.bad_sanitizer, self.late_sanitizer = bad_sanitizer, late_sanitizer
        self.reader = self
        self.process = self
        self.observation = None
        self.buffer = b''
        self.commands, self.queue, self.sanitizer_records = [], [], []
        self.index = 0
        self.pending = None
        self.late_next = False
        self.waited = False
        ready = (case.transcript['model_ready'] if mode == 'model' else
                 {'record_type': 'sanitizer_ready', 'prelaunch_sha256': case.context()['binding']['sha256']})
        self.queue.append(C.encode(ready))

    def send(self, raw):
        self.clock.advance()
        started = self.clock.monotonic_ns()
        self.commands.append(raw)
        words = raw.decode('ascii').strip().split(' ')
        if words[0] == 'PREPARE':
            record = self.case.transcript['model_records'][self.index]
            assert words[1] == record['request_id']
            self.pending = record
            self.queue.append(C.encode(record['ready']))
        elif words[0] == 'GENERATE':
            assert words[1] == self.pending['request_id']
            self.late_next = self.index == self.late_response
            self.queue.append(b'{"invalid-response":\xff\n' if self.index == self.bad_response
                              else C.encode(self.pending['response']))
            self.index += 1
        elif words[0] == 'SANITIZE':
            record = copy.deepcopy(self.case.transcript['sanitizer_records'][self.index])
            assert words[1] == record['application_id']
            record['execution_id'] = words[2]
            self.sanitizer_records.append(record)
            self.late_next = self.index == self.late_sanitizer
            frame = {'record_type': 'sanitizer_response',
                     'prelaunch_sha256': self.case.context()['binding']['sha256'], 'record': record}
            self.queue.append(b'{"invalid-sanitizer":\xff\n' if self.index == self.bad_sanitizer
                              else C.encode(frame))
            self.index += 1
        elif words == ['FINISH']:
            if self.mode == 'model':
                self.queue.append(C.encode(self.case.transcript['session_end']))
            else:
                self.queue.append(C.encode({'record_type': 'sanitizer_session_end',
                    'prelaunch_sha256': self.case.context()['binding']['sha256'],
                    'completed_count': 16, 'records_sha256': C.digest(C.encode(self.sanitizer_records))}))
        else:
            raise AssertionError(words)
        return started

    def line(self, deadline):
        self.clock.advance(16000000000 if self.late_next else 1000000)
        self.late_next = False
        assert self.queue
        return self.queue.pop(0)

    def finish(self, deadline):
        assert not self.queue
        return b''

    def wait(self, timeout):
        assert timeout > 0
        self.waited = True
        return 0


class Lifecycle:
    def __init__(self, complete=True):
        self.services = []
        self.cleanup_details = {'test_double': True}
        self.cleanup_count = 0
        self.complete = complete

    def cleanup(self):
        self.cleanup_count += 1
        return {'cleanup_complete': self.complete,
                'errors': [] if self.complete else ['synthetic_cleanup_failure'],
                'services': [], 'timers': []}


def run_case(case, *, bad_response=None, late_response=None, cleanup=True,
             start_failure=False, after_failure=False, raw_sink=None,
             bad_sanitizer=None, late_sanitizer=None):
    clock, life = Clock(), Lifecycle(cleanup)

    def start(mode, deadline):
        if start_failure:
            raise C.AcquisitionError('synthetic_start_failure')
        svc = FakeService(mode, case, clock, deadline,
                          bad_response=bad_response, late_response=late_response,
                          bad_sanitizer=bad_sanitizer, late_sanitizer=late_sanitizer)
        life.services.append(svc)
        return svc

    def after():
        if after_failure:
            raise C.AcquisitionError('acquisition_runtime_changed')
        return (C.digest(C.encode(case.prelaunch['source'])), case.prelaunch['runtime']['sha256'])

    result = A.Controller(case.context(), start, life, origin='synthetic', clock=clock,
                          verify_after=after, raw_sink=raw_sink,
                          wall_clock=lambda: '2026-12-15T00:00:00Z').run()
    return result, life


def test_complete_finite_driver_preserves_every_selected_request_and_sanitizer():
    case = AcquisitionCase()
    result, life = run_case(case)
    assert result['terminal']['status'] == 'complete', result['terminal']
    assert len(result['model_records']) == 202
    assert len(result['sanitizer_records']) == 16
    assert life.cleanup_count == 1 and all(s.waited for s in life.services)
    assert sum(cmd.startswith(b'GENERATE ') for cmd in life.services[0].commands) == 202
    assert not any(b'RETRY' in cmd for svc in life.services for cmd in svc.commands)
    C.validate_transcript(result, case.context())


def test_raw_invalid_response_preserves_completed_prefix_attempt_and_suffix():
    case = AcquisitionCase()
    saved = {}
    result, life = run_case(case, bad_response=1, raw_sink=lambda name, raw: saved.update({name: raw}))
    assert result['terminal']['status'] == 'incomplete'
    assert len(result['model_records']) == 1
    assert result['terminal']['attempted_request_id'] == case.prelaunch['requests'][1]['request_id']
    assert result['terminal']['unstarted_request_ids'] == [r['request_id'] for r in case.prelaunch['requests'][2:]]
    assert any(b'\xff' in raw for raw in saved.values())
    assert 'invalid-response' in result['observer']['partial_stdout_utf8']
    assert life.cleanup_count == 1 and len(life.services) == 1
    C.validate_transcript(result, case.context(), require_complete=False)


def test_buffered_response_after_fifteen_seconds_still_rejects():
    result, life = run_case(AcquisitionCase(), late_response=0)
    assert result['terminal']['status'] == 'incomplete'
    assert result['terminal']['failure_code'] == 'acquisition_phase_deadline'
    assert result['model_records'] == []
    assert life.cleanup_count == 1


@pytest.mark.parametrize('kind', ['invalid_frame', 'deadline'])
def test_sanitizer_failure_preserves_attempt_separate_from_unstarted_suffix(kind):
    case = AcquisitionCase()
    result, life = run_case(case, bad_sanitizer=1 if kind == 'invalid_frame' else None,
                           late_sanitizer=1 if kind == 'deadline' else None)
    ids = A.sanitizer_ids(case.context())
    assert result['terminal']['status'] == 'incomplete'
    assert len(result['model_records']) == len(case.prelaunch['requests'])
    assert len(result['sanitizer_records']) == 1
    assert result['terminal']['attempted_request_id'] is None
    assert result['terminal']['attempted_sanitizer_id'] == ids[1]
    assert result['terminal']['unstarted_sanitizer_ids'] == ids[2:]
    assert result['observer']['cleanup_diagnostics']['attempted_sanitizer_id'] == ids[1]
    assert life.cleanup_count == 1 and len(life.services) == 2
    assert len([cmd for cmd in life.services[1].commands if cmd.startswith(b'SANITIZE ')]) == 2
    assert b'FINISH\n' not in life.services[1].commands
    C.validate_transcript(result, case.context(), require_complete=False)


@pytest.mark.parametrize('which', ['start', 'cleanup', 'after'])
def test_lifecycle_and_bound_inputs_cannot_promote_incomplete_capture(which):
    case = AcquisitionCase()
    result, life = run_case(case, start_failure=which == 'start',
                           cleanup=which != 'cleanup', after_failure=which == 'after')
    assert result['terminal']['status'] == 'incomplete'
    assert life.cleanup_count == 1
    C.validate_transcript(result, case.context(), require_complete=False)


def test_raw_evidence_write_failure_still_runs_cleanup():
    def fail(_name, _raw):
        raise OSError('synthetic disk failure')
    result, life = run_case(AcquisitionCase(), raw_sink=fail)
    assert result['terminal']['status'] == 'incomplete'
    assert life.cleanup_count == 1


def test_ready_frame_is_validated_before_generation_dispatch():
    case = AcquisitionCase()
    case.transcript['model_records'][0]['ready']['prompt_token_ids'] = [True]
    result, life = run_case(case)
    assert result['terminal']['status'] == 'incomplete'
    assert not any(cmd.startswith(b'GENERATE') for cmd in life.services[0].commands)
    assert life.cleanup_count == 1


def test_timing_ends_at_frame_receipt_before_evidence_persistence():
    case = AcquisitionCase()
    clock, life = Clock(), Lifecycle()
    svc = FakeService('model', case, clock, 1000)
    driver = A.Controller(case.context(), lambda *_args: svc, life, clock=clock,
                          raw_sink=lambda *_args: clock.advance(3000000000))
    driver.frame(svc, 15, 'model_ready', set(case.transcript['model_ready']))
    assert driver.last_frame_received_ns == 1001000000
    assert clock.monotonic_ns() == 4001000000


def test_selected_copy_rejects_changed_bytes_and_hardlinks(tmp_path, monkeypatch):
    monkeypatch.setattr(A.os, 'fchown', lambda *_args: None)
    source, destination = tmp_path / 'input', tmp_path / 'output'
    source.write_bytes(b'changed')
    row = {'size_bytes': 7, 'sha256': C.digest(b'original')}
    with pytest.raises(C.AcquisitionError, match='binding_changed'):
        A.copy_selected(source, destination, row, 0o644)
    hardlink = tmp_path / 'alias'
    A.os.link(source, hardlink)
    row['sha256'] = C.digest(b'changed')
    with pytest.raises(C.AcquisitionError, match='source_rejected'):
        A.copy_selected(source, tmp_path / 'second-output', row, 0o644)


def _cli_args(tmp_path, output):
    return ['--source-root', str(ROOT), '--runtime-root', str(tmp_path / 'runtime'),
            '--bundle', str(tmp_path / 'bundle'), '--prelaunch', str(tmp_path / 'prelaunch.json'),
            '--expected-prelaunch-sha256', 'a' * 64,
            '--workspace', str(tmp_path / 'workspace'), '--out', str(output)]


@pytest.mark.parametrize('kind', ['occupied', 'dangling_link', 'parent_alias'])
def test_output_preflight_refuses_before_acquisition(tmp_path, monkeypatch, kind):
    output = tmp_path / 'capture.json'
    if kind == 'occupied':
        output.write_bytes(b'owner evidence')
    elif kind == 'dangling_link':
        output.symlink_to(tmp_path / 'absent')
    else:
        alias = tmp_path / 'alias'
        alias.symlink_to(tmp_path, target_is_directory=True)
        output = alias / 'capture.json'

    def forbidden(*_args, **_kwargs):
        pytest.fail('acquisition was reached for an occupied or aliased output')

    monkeypatch.setattr(A, 'acquire_native', forbidden)
    assert A.main(_cli_args(tmp_path, output)) == 2
    assert not (tmp_path / 'workspace').exists()
    if kind == 'occupied':
        assert output.read_bytes() == b'owner evidence'


@pytest.mark.parametrize('status', ['complete', 'incomplete'])
def test_publication_failure_preserves_assembled_capture(tmp_path, monkeypatch, capsys, status):
    case = AcquisitionCase()
    assembled = copy.deepcopy(case.transcript)
    assembled['terminal']['status'] = status
    assembled['terminal']['failure_code'] = None if status == 'complete' else 'synthetic_capture_failure'
    prelaunch = tmp_path / 'prelaunch.json'
    prelaunch_raw = C.encode(case.prelaunch)
    prelaunch.write_bytes(prelaunch_raw)
    output = tmp_path / 'published.json'
    args = _cli_args(tmp_path, output)
    args[args.index('--expected-prelaunch-sha256') + 1] = C.digest(prelaunch_raw)
    monkeypatch.setattr(C, 'load_prelaunch', lambda *_args: case.context())
    monkeypatch.setattr(C, 'bind_implementation', lambda *_args, **_kwargs: None)
    calls = []

    def launch_stub(_ctx, **kwargs):
        calls.append(True)
        Path(kwargs['workspace']).mkdir()
        return assembled

    original_write = C.write_new

    def publication_failure(path, raw):
        if Path(path) == output:
            raise C.AcquisitionError('synthetic_publication_failure')
        return original_write(path, raw)

    monkeypatch.setattr(A, 'acquire_native', launch_stub)
    monkeypatch.setattr(C, 'write_new', publication_failure)
    assert A.main(args) == 2
    assert calls == [True]
    retained = tmp_path / 'workspace/capture.json'
    assert retained.read_bytes() == C.encode(assembled)
    assert not output.exists()
    assert str(retained) in capsys.readouterr().err


def test_prepare_requires_explicit_complete_roster_and_pricing(monkeypatch):
    case = AcquisitionCase()
    monkeypatch.setattr(C, 'source_inventory', lambda *_args: case.prelaunch['source']['files'])
    monkeypatch.setattr(C, 'runtime_inventory', lambda *_args: case.prelaunch['runtime']['files'])
    monkeypatch.setattr(C, 'verify_runtime', lambda *_args: None)
    monkeypatch.setattr(C, 'bind_implementation', lambda *_args, **_kwargs: None)
    monkeypatch.setattr(P, 'model_files', lambda *_args: {})
    request = {'record_type': 'required_gate_family_acquisition_request_v0', 'schema_version': 1,
        'acquisition_id': 'synthetic-explicit-request',
        'warmup_requests': [{k: r[k] for k in ('request_id', 'occurrence_id')}
                            for r in case.prelaunch['requests'] if r['kind'] == 'slo_warmup'],
        'slo_requests': [{k: r[k] for k in ('request_id', 'occurrence_id')}
                         for r in case.prelaunch['requests'] if r['kind'] == 'slo_measurement'],
        'measurement': {k: case.prelaunch['measurement'][k]
                        for k in ('measurement_id', 'boundary_id', 'pricing')}}
    def prepare(value):
        return P.prepare(value, source_root=ROOT, source_commit='a' * 40,
                         runtime_root=ROOT, bundle=ROOT)
    result = prepare(request)
    assert len(result['requests']) == 202
    assert result['limits']['per_generation_seconds'] == 15
    assert result['measurement']['pricing'] == request['measurement']['pricing']
    missing = copy.deepcopy(request)
    del missing['measurement']['pricing']
    with pytest.raises(C.AcquisitionError):
        prepare(missing)
    short = copy.deepcopy(request)
    short['slo_requests'].pop()
    with pytest.raises(C.AcquisitionError):
        prepare(short)
    wrong = copy.deepcopy(request)
    wrong['slo_requests'][0]['occurrence_id'] = next(r['occurrence_id'] for r in case.cases['occurrences'] if r['depends_on'])
    with pytest.raises(C.AcquisitionError):
        prepare(wrong)


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
