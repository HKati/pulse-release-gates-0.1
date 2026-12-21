"""Synthetic family lifecycle and complete acquisition orchestration.

External services, host observations and installed-byte verification are test
seams. The exact source/task/workload, parent records, archive prerequisite and
both model-family/Q4 arithmetic implementations remain real.
"""
from __future__ import annotations

import base64
from contextlib import ExitStack, redirect_stdout
import copy
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('_family_supervisor_test_v0',
    ROOT / 'tools/acquire_next_reference_family_v0.py')
S = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = S
spec.loader.exec_module(S)
F, C = S.F, S.C
SOURCE_SHA = 'd' * 40


def context():
    return {'repository': C.REPOSITORY, 'source_commit': SOURCE_SHA, 'run_id': '60000000000',
        'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH, 'workflow_sha': SOURCE_SHA,
        'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
        'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
        'runner_image_os': 'ubuntu24', 'runner_image_version': '20261220.1.0'}


def prelaunch(workload):
    return C.encode({'record_type': 'next_reference_family_prelaunch_v0', 'context': context(),
        'source_files': [{'path': path, 'size_bytes': 1, 'sha256': 'a' * 64} for path in F.SOURCE_PATHS],
        'preparation_anchor': F.PREPARATION_ANCHOR, 'preparation_receipt_sha256': 'b' * 64,
        'full_workload_anchor': F.FULL_ANCHOR, 'full_workload_receipt_sha256': 'c' * 64,
        'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(workload)),
        'installation_sha256': 'e' * 64, 'environment_inventory_sha256': 'f' * 64,
        'limits': F.LIMITS, 'state': F.STATE})


def resources():
    return {'memory_peak_bytes': 256 * 1024**2,
        'memory_events': {'low': 0, 'high': 0, 'max': 0, 'oom': 0, 'oom_kill': 0, 'oom_group_kill': 0},
        'cpu_stat': {'usage_usec': 10, 'user_usec': 9, 'system_usec': 1, 'nr_periods': 1,
            'nr_throttled': 0, 'throttled_usec': 0, 'core_sched.force_idle_usec': 0}}


def cleanup_record(unit):
    return {'unit': unit, 'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive',
        'ControlGroup': ''}, 'cgroup_empty_or_removed': True, 'client_reaped': True}


class Clock:
    def __init__(self): self.value = 1_000_000_000
    def ns(self):
        self.value += 1_000_000
        return self.value
    def seconds(self): return self.value / 1e9


class FakeReader:
    def __init__(self, service, ready):
        self.service, self.ready, self.deadlines = service, ready, []

    def line(self, deadline):
        self.deadlines.append(deadline)
        harness = self.service.harness
        count = len(self.deadlines)
        harness.clock.value += harness.ready_delay_ns if count == 1 else harness.response_delay_ns
        if harness.read_error_at == (self.service.index, count):
            raise harness.read_error
        if count == 1: return self.ready
        if self.service.pending is None:
            raise S.H.NativeQualificationError('unexpected_protocol_eof')
        raw = self.service.pending
        self.service.pending = None
        value = C.strict_json(raw)
        if value['kind'] == 'family': self.service.prior[value['input_id']] = raw
        return raw


class FakeService:
    def __init__(self, harness, prefix, command, log, deadline):
        self.harness, self.command, self.deadline = harness, command, deadline
        self.index = int(command[command.index('--worker-index') + 1])
        self.unit = prefix + '-captureworker.service'
        self.pid = harness.pids.get(self.index, 1000 + self.index)
        self.observation = {'pid': self.pid, 'unit': self.unit}
        self.sent, self.complete_requests, self.pending = [], [], None
        pre_path = Path(command[command.index('--prelaunch') + 1])
        self.binding = F.binding(C.read_file(pre_path) if pre_path.is_file() else harness.pre_raw)
        input_path = Path(command[command.index('--worker-input') + 1])
        checkpoint_raw = C.read_file(input_path)
        input_sha = command[command.index('--expected-worker-input-sha256') + 1]
        if C.digest(checkpoint_raw) != input_sha: raise ValueError('fixture_checkpoint_external_hash')
        self.input_mode = input_path.stat().st_mode & 0o777
        self.checkpoint = C.strict_json(checkpoint_raw)
        self.prior = F.validate_worker_input(self.checkpoint, harness.workload, self.index, self.binding)
        self.occurrences = F.worker_occurrences(harness.workload, self.index)
        self.cursor = 0
        self.config = {**copy.deepcopy(F.GENERATION), 'max_new_tokens': 32}
        ready = {'record_type': 'next_reference_family_ready_v0', 'binding': self.binding,
            'worker_index': self.index, 'pid': self.pid, 'scored': False,
            'occurrence_ids': [row['occurrence_id'] for row in self.occurrences],
            'runtime': {}, 'model': {}, 'tokenizer': {}, 'effective_generation': {'32': self.config},
            'worker_input_sha256': input_sha}
        if harness.change_ready is not None: harness.change_ready(ready)
        self.reader = FakeReader(self, C.encode(ready) + harness.ready_suffix)
        log.write_bytes(b'')

    def send(self, raw):
        self.sent.append(raw)
        self.harness.events.append(('send', self.index, raw))
        if raw != b'STOP\n':
            occurrence = self.occurrences[self.cursor]
            if raw != f"GO {occurrence['ordinal']}\n".encode(): raise ValueError('fixture_go_order')
            self.cursor += 1
            materialized = F.materialize(self.harness.task, occurrence, self.prior)
            text = self.harness.response_text(occurrence)
            response = {'record_type': 'next_reference_family_response_v0', 'binding': self.binding,
                'worker_index': self.index, 'pid': self.pid, 'scored': False,
                **{key: materialized[key] for key in S.OCCURRENCE_FIELDS},
                'prompt_utf8': materialized['messages'][1]['content'], 'parent': materialized['parent'],
                'input_ids': [42], 'new_token_ids': [42, 151645], 'text': text,
                'text_utf8_base64': base64.b64encode(text.encode()).decode('ascii'), 'stop_reason': 'eos',
                'effective_generation_before': copy.deepcopy(self.config),
                'effective_generation_after': copy.deepcopy(self.config)}
            if self.harness.change_response is not None: self.harness.change_response(response)
            self.pending = C.encode(response)
        return self.harness.clock.ns()

    def complete(self, *, empty_tail=False):
        self.complete_requests.append(empty_tail)
        self.harness.events.append(('eof', self.index))
        if self.harness.complete_error is not None: raise self.harness.complete_error
        return self.harness.complete_result


class Harness:
    def __init__(self, workload, pre_raw):
        self.workload, self.pre_raw, self.task = workload, pre_raw, F.load_task(ROOT)
        self.clock, self.services, self.events, self.pids = Clock(), [], [], {}
        self.change_ready = self.change_response = None
        self.response_text = lambda occurrence: 'MASK:1111'
        self.ready_suffix = b''
        self.ready_delay_ns = self.response_delay_ns = self.cleanup_delay_ns = 0
        self.read_error_at = self.cleanup_error_at = None
        self.read_error = S.H.NativeQualificationError('external_deadline_expired')
        self.cleanup_error = ValueError('cleanup_failed')
        self.complete_error = self.startup_error = None
        self.complete_result = (b'', 0)
        self.resource_value = resources()

    def create(self, prefix, stage, command, work, python, log, deadline):
        if self.startup_error is not None: raise self.startup_error
        if stage != 'captureworker': raise AssertionError('No real native phase in this fixture')
        service = FakeService(self, prefix, command, log, deadline)
        self.events.append(('start', service.index)); self.services.append(service)
        return service

    def close(self, service):
        self.events.append(('cleanup', service.index))
        self.clock.value += self.cleanup_delay_ns
        if self.cleanup_error_at == service.index: raise self.cleanup_error
        return cleanup_record(service.unit)

    def resource(self, unit):
        self.events.append(('resources', unit))
        return copy.deepcopy(self.resource_value)

    def patched(self):
        stack = ExitStack()
        for target, name, effect in ((S.H, 'Service', self.create),
            (S.H, 'close_capture_service', self.close), (S.S, 'cgroup_resources', self.resource),
            (S.H, 'writable_directory', lambda p: p.mkdir()),
            (S.time, 'monotonic_ns', self.clock.ns), (S.time, 'monotonic', self.clock.seconds)):
            stack.enter_context(mock.patch.object(target, name, side_effect=effect))
        stack.enter_context(mock.patch.object(S.H, 'freeze'))
        return stack


class SupervisorFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workload = F.construct_workload(ROOT)
        cls.pre_raw = prelaunch(cls.workload)

    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name), Harness(self.workload, self.pre_raw)

    def worker(self, root, harness, index=1, **kwargs):
        with harness.patched():
            return S.run_worker(index, ROOT, root, root, root, root, Path('/synthetic/python'),
                self.pre_raw, self.workload, kwargs.pop('deadline', 10801.0), **kwargs)

    def sequence(self, root, harness, progress=None, **kwargs):
        evidence = root / 'evidence'; evidence.mkdir()
        progress = S.new_progress() if progress is None else progress
        with harness.patched():
            result = S.run_workers(ROOT, root, root, evidence, root, Path('/synthetic/python'),
                self.pre_raw, self.workload, kwargs.pop('deadline', 10801.0), progress)
        return result, progress


class SupervisorLifecycleTests(SupervisorFixtures):
    def test_all_202_calls_seven_processes_and_24_exact_actual_parent_handoffs(self):
        root, harness = self.fixture()
        observed, progress = self.sequence(root, harness)
        self.assertEqual(len(observed), 7)
        self.assertEqual(progress['completed_worker_count'], 7)
        self.assertEqual(progress['go_authorization_count'], 202)
        self.assertEqual(progress['observed_response_count'], 202)
        responses = [C.read_json(path) for path in sorted((root / 'evidence').glob('worker-??-call-???.json'))]
        self.assertEqual([row['ordinal'] for row in responses], list(range(1, 203)))
        self.assertEqual(sum(row['parent'] is not None for row in responses), 24)
        for index, service in enumerate(harness.services, 1):
            self.assertEqual(service.sent, [f"GO {row['ordinal']}\n".encode() for row in
                F.worker_occurrences(self.workload, index)] + [b'STOP\n'])
            self.assertEqual(service.input_mode, 0o444)
            self.assertEqual([row['input_id'] for row in service.checkpoint['parents']],
                             F.checkpoint_parent_ids(self.workload, index))
            if index > 1:
                self.assertLess(harness.events.index(('cleanup', index - 1)),
                                harness.events.index(('start', index)))
        self.assertEqual({row['pid'] for row in observed}, set(range(1001, 1008)))

    def test_complete_malformed_parent_still_reaches_all_children_without_retry(self):
        root, harness = self.fixture()
        harness.response_text = lambda occurrence: '"bad\\ parent\n🥦' if occurrence['kind'] == 'family' else ''
        observed, progress = self.sequence(root, harness)
        self.assertEqual(progress['observed_response_count'], 202)
        child = C.read_json(root / 'evidence/worker-02-call-043.json')
        self.assertEqual(C.strict_json(child['prompt_utf8'].encode())['candidate_response'], '"bad\\ parent\n🥦')
        self.assertEqual(len(observed), 7)

    def test_rehashed_wrong_prompt_or_parent_stops_at_exact_child(self):
        for changed in ('prompt', 'parent'):
            root, harness = self.fixture()
            def mutate(row):
                if row['ordinal'] != 43: return
                if changed == 'prompt': row['prompt_utf8'] += ' '
                else: row['parent']['response_record_sha256'] = '0' * 64
                materialized = {'messages': [{'role': 'system', 'content': F.SYSTEM_INSTRUCTION},
                    {'role': 'user', 'content': row['prompt_utf8']}], 'parent': row['parent']}
                materialized['messages_sha256'] = C.digest(C.encode(materialized['messages']))
                row['messages_sha256'] = materialized['messages_sha256']
                row['request_sha256'] = F.request_digest(materialized)
            harness.change_response = mutate
            with self.assertRaises(ValueError): self.sequence(root, harness)
            self.assertEqual(len(harness.services), 2)
            failed = C.read_json(root / 'evidence/worker-02-failure.json')
            self.assertEqual(failed['pending_call']['ordinal'], 43)
            self.assertEqual(failed['calls'][-1]['ordinal'], 42)
            self.assertTrue(failed['cleanup']['client_reaped'])
            self.assertFalse((root / 'worker-03').exists())

    def test_ready_scope_external_checkpoint_hash_and_noncandidate_frame_rejected(self):
        for mutation in (lambda r: r['occurrence_ids'].pop(),
                         lambda r: r.update(worker_input_sha256='0' * 64),
                         lambda r: r.update(scored=True)):
            root, harness = self.fixture(); harness.change_ready = mutation
            with self.assertRaises(ValueError): self.worker(root, harness)
            self.assertEqual(harness.services[0].sent, [])
            self.assertEqual(harness.events[-1], ('cleanup', 1))
        root, harness = self.fixture(); harness.ready_suffix = b' '
        with self.assertRaisesRegex(ValueError, 'family_frame_canonical'): self.worker(root, harness)

    def test_deadline_or_eof_preserves_authorization_and_cleans_up(self):
        for message in ('external_deadline_expired', 'unexpected_protocol_eof'):
            root, harness = self.fixture()
            harness.read_error_at = (1, 2); harness.read_error = S.H.NativeQualificationError(message)
            with self.assertRaisesRegex(ValueError, message): self.worker(root, harness)
            failed = C.read_json(root / 'worker-01-failure.json')
            self.assertEqual(failed['pending_call']['ordinal'], 1)
            self.assertGreater(failed['pending_call']['authorization_ns'], failed['ready_ns'])
            self.assertEqual(harness.services[0].sent, [b'GO 1\n'])
            self.assertTrue(failed['cleanup']['cgroup_empty_or_removed'])

    def test_load_call_service_and_global_bounds_stop_without_resume(self):
        for ready, response in ((181 * 10**9, 0), (0, 121 * 10**9), (0, 31 * 10**9)):
            root, harness = self.fixture()
            harness.ready_delay_ns, harness.response_delay_ns = ready, response
            with self.assertRaises(ValueError): self.sequence(root, harness)
            self.assertEqual(len(harness.services), 1)
            self.assertFalse((root / 'worker-02').exists())
        root, harness = self.fixture()
        with self.assertRaisesRegex(ValueError, 'family_total_deadline'):
            self.worker(root, harness, deadline=1.0)
        self.assertEqual(harness.services, [])
        root, harness = self.fixture(); harness.cleanup_delay_ns = 10801 * 10**9
        with self.assertRaisesRegex(ValueError, 'family_total_deadline'): self.worker(root, harness)

    def test_pid_unit_oom_cleanup_and_termination_failures(self):
        for fault in ('pid', 'oom', 'cleanup', 'tail', 'exit'):
            root, harness = self.fixture()
            if fault == 'pid': harness.pids[2] = 1001
            if fault == 'oom': harness.resource_value['memory_events']['oom'] = 1
            if fault == 'cleanup': harness.cleanup_error_at = 1
            if fault == 'tail': harness.complete_result = (b'extra\n', 0)
            if fault == 'exit': harness.complete_result = (b'', 3)
            with self.subTest(fault=fault), self.assertRaises(ValueError): self.sequence(root, harness)
            self.assertFalse((root / 'worker-03').exists())
            self.assertEqual(harness.events[-1], ('cleanup', 2 if fault == 'pid' else 1))
        root, harness = self.fixture()
        with mock.patch.object(S.uuid, 'uuid4', return_value=mock.Mock(hex='a' * 32)):
            with self.assertRaisesRegex(ValueError, 'family_worker_unit_reused'): self.sequence(root, harness)
        self.assertEqual(len(harness.services), 1)
        failed = C.read_json(root / 'evidence/worker-02-failure.json')
        self.assertEqual(failed['planned_unit'], harness.services[0].unit)

    def test_first_error_and_startup_failure_keep_original_partial_status(self):
        root, harness = self.fixture()
        harness.read_error_at = (1, 2); harness.read_error = ValueError('first_failure')
        harness.cleanup_error_at = 1
        with self.assertRaisesRegex(ValueError, 'first_failure'): self.worker(root, harness)
        root, harness = self.fixture(); harness.startup_error = S.H.NativeQualificationError('barrier_failed')
        with self.assertRaisesRegex(ValueError, 'barrier_failed'): self.sequence(root, harness)
        failed = C.read_json(root / 'evidence/worker-01-failure.json')
        self.assertEqual(failed['last_stage'], 'service_launch')
        self.assertEqual(failed['calls'], [])
        self.assertEqual(harness.services, [])


class WholeExecutionTests(SupervisorFixtures):
    def execute_fixture(self, root, harness, *, bad_checker=False, bad_metrics=False,
                        changed_metric_output=None):
        inputs = root / 'inputs'; inputs.mkdir()
        destination, stage = root / 'result', root / 'stage'; stage.mkdir()
        phases = []
        installation = {'record_type': 'next_reference_native_installation_check_v0', 'inventory': []}

        def fake_git(repo, args):
            self.assertEqual(args[:2], ['cat-file', 'blob'])
            self.assertTrue(args[2].startswith(SOURCE_SHA + ':'))
            return C.read_file(repo / args[2].split(':', 1)[1])

        def extract(_archive, target, selection):
            for path in selection['source_paths']:
                S.save(target / 'bundle/source' / path, C.read_file(ROOT / path))

        def preflight(_repo, _staged, _sources, evidence, _python, _deadline):
            for name in ('preparation-check.json', 'original-runtime-check.json', 'preparation.json'):
                S.save(evidence / name, C.encode({'fixture': 'synthetic external preflight'}))
            S.save(evidence / 'preparation.sha256', b'synthetic fixture\n')
            S.save(evidence / 'preparation-check.log', b'')

        def phase(prefix, name, command, work, _python, evidence, _deadline):
            metric = 'produce-and-verify' in command
            phases.append('metrics' if metric else name)
            S.save(evidence / (name + '-sandbox.json'), C.encode({'unit': prefix + '-' + name + '.service'}))
            S.save(evidence / (name + '-cleanup.json'), C.encode(cleanup_record(prefix + '-' + name + '.service')))
            S.save(evidence / (name + '.log'), b'')
            if name == 'installer':
                (work / 'venv').mkdir()
                for filename in ('bootstrap.json', 'bootstrap-pip.log', 'pip-report.json', 'pip-install.log'):
                    S.save(work / filename, C.encode({'fixture': 'synthetic installed environment'}))
            elif name == 'installcheck':
                self.assertIn('verify-installation', command)
                S.save(work / 'installation.json', C.encode(installation))
            elif name == 'decodecheck' and not metric:
                self.assertIn('verify-workload', command)
                self.assertEqual(len(list(evidence.glob('worker-??-call-???.json'))), 202)
                pre_raw = C.read_file(evidence / 'prelaunch.json'); pre = C.strict_json(pre_raw)
                workers = []
                for index in range(1, 8):
                    tag = f'worker-{index:02d}'
                    raw = C.read_file(evidence / (tag + '-observation.json')); observed = C.strict_json(raw)
                    workers.append({'worker_index': index, 'pid': observed['pid'],
                        'unit': observed['sandbox']['unit'], 'observation_sha256': C.digest(raw),
                        'ready_sha256': observed['ready_sha256'],
                        'worker_input_sha256': observed['worker_input_sha256'],
                        'response_sha256': [row['response_sha256'] for row in observed['calls']],
                        **{key: observed[key] for key in ('calls', 'started_ns', 'completed_ns',
                                                         'stopped_ns', 'load_elapsed_ns', 'resources')}})
                report = {'record_type': 'next_reference_family_capture_check_v0',
                    'capture_completed': True, 'installation_verified': True,
                    'inference_observed': True, 'model_loading_observed': True,
                    'context': pre['context'], 'prelaunch_sha256': C.digest(pre_raw),
                    'source_inventory_sha256': C.digest(C.encode(pre['source_files'])),
                    'profile_sha256': F.PROFILE_SHA256,
                    **{key: pre[key] for key in ('installation_sha256', 'workload_sha256',
                                                 'full_workload_receipt_sha256')},
                    'clock_sha256': C.digest(C.read_file(evidence / 'acquisition-clock.json')),
                    'total_call_count': 202, 'fresh_worker_count': 7, 'family_call_count': 98,
                    'derived_call_count': 24, 'warmup_call_count': 2,
                    'measured_call_count': 199 if bad_checker else 200, 'workers': workers, **F.STATE}
                S.save(work / 'family-check.json', C.encode(report))
            elif metric:
                self.assertEqual(evidence.name, 'metrics-execution')
                self.assertEqual(command[3], stage / 'source' / S.METRICS)
                metric_module = S.load('next_reference_family_metrics_v0.py', '_family_supervisor_test_metrics_v0')
                with redirect_stdout(io.StringIO()):
                    rc = metric_module.main([str(item) for item in command[4:]])
                self.assertEqual(rc, 0)
                if bad_metrics:
                    output = Path(command[command.index('--output-dir') + 1])
                    result = C.read_json(output / 'metrics-check.json')
                    result['family_report_sha256'] = '0' * 64
                    (output / 'metrics-check.json').write_bytes(C.encode(result))
                if changed_metric_output is not None:
                    # The independent check already succeeded. Mutate a transferred
                    # non-report carrier while retaining the original receipt.
                    output = Path(command[command.index('--output-dir') + 1])
                    target = output / changed_metric_output
                    result = C.read_json(target)
                    if changed_metric_output == 'q4-plan.json':
                        result['measurement_id'] += '.substituted'
                    else:
                        row = result['model']['records'][0]
                        row['response_utf8'] += ' changed'
                        row['response_sha256'] = C.digest(row['response_utf8'].encode())
                    target.write_bytes(metric_module.encode_record(changed_metric_output, result))
            else: self.fail('unexpected external phase ' + name)

        with harness.patched(), \
             mock.patch.object(S, 'check_context', return_value=context()), \
             mock.patch.object(S.S, 'git', side_effect=fake_git), \
             mock.patch.object(S.tempfile, 'mkdtemp', return_value=str(stage)), \
             mock.patch.object(S.S, 'copy_archive', side_effect=lambda _src, dst: S.save(dst, b'synthetic archive')), \
             mock.patch.object(S.S.I, 'extract_archive', side_effect=extract), \
             mock.patch.object(S.S, 'preflight', side_effect=preflight), \
             mock.patch.object(S.S, 'run_phase', side_effect=phase), \
             mock.patch.object(S.K, 'verify_sandbox_observation'), \
             mock.patch.object(S.K, 'verify_installation', return_value=installation):
            report = S.execute(ROOT, ROOT, inputs, destination, SOURCE_SHA, True)
        self.assertFalse(stage.exists())
        return report, destination, phases

    def test_complete_adverse_family_and_q4_metrics_are_successfully_preserved(self):
        root, harness = self.fixture(); harness.response_delay_ns = 2 * 10**9
        report, destination, phases = self.execute_fixture(root, harness)
        self.assertEqual(phases, ['installer', 'installcheck', 'decodecheck', 'metrics'])
        self.assertTrue(report['acquisition_completed'])
        self.assertTrue(report['capture_completed']); self.assertTrue(report['metrics_verified'])
        self.assertEqual(report['last_stage'], 'complete'); self.assertIsNone(report['error_code'])
        self.assertEqual(report['completed_worker_count'], 7)
        self.assertEqual(report['observed_response_count'], 202)
        verified = C.read_json(destination / 'metrics-check.json')
        self.assertFalse(all(verified['family_metric_pass'].values()))
        self.assertFalse(verified['q4_metric_pass'])
        self.assertTrue((destination / 'source' / F.FULL_ARCHIVE_PATH).is_file())
        self.assertTrue((destination / 'full-workload-check.json').is_file())
        self.assertTrue((destination / 'metrics-execution/decodecheck-cleanup.json').is_file())
        self.assertEqual(C.read_json(destination / 'family-acquisition.json'), report)
        self.assertFalse((destination / 'venv').exists())
        for key, value in F.STATE.items(): self.assertEqual(report[key], value)

    def test_cleanup_failure_stops_before_checker_and_preserves_partial_prefix(self):
        root, harness = self.fixture(); harness.cleanup_error_at = 2
        report, destination, phases = self.execute_fixture(root, harness)
        self.assertEqual(phases, ['installer', 'installcheck'])
        self.assertFalse(report['acquisition_completed']); self.assertFalse(report['capture_completed'])
        self.assertEqual(report['attempted_worker_count'], 2)
        self.assertEqual(report['completed_worker_count'], 1)
        self.assertEqual(report['observed_response_count'], 60)
        self.assertTrue((destination / 'worker-02-failure.json').is_file())
        self.assertFalse((destination / 'worker-03-ready.json').exists())

    def test_checker_scope_downgrade_and_changed_metric_binding_cannot_complete(self):
        for bad_checker, bad_metrics in ((True, False), (False, True)):
            root, harness = self.fixture()
            report, destination, phases = self.execute_fixture(root, harness,
                bad_checker=bad_checker, bad_metrics=bad_metrics)
            self.assertFalse(report['acquisition_completed'])
            self.assertFalse(report['metrics_verified'])
            self.assertEqual(report['capture_completed'], not bad_checker)
            self.assertEqual(report['observed_response_count'], 202)
            self.assertEqual(report['error_code'],
                             'family_checker_scope' if bad_checker else 'family_metric_report_binding')
            self.assertTrue((destination / 'worker-07-observation.json').is_file())

    def test_metric_carrier_substitution_after_independent_check_rejects_transfer(self):
        for name in ('q4-plan.json', 'family-observations.json'):
            with self.subTest(carrier=name):
                root, harness = self.fixture()
                report, destination, phases = self.execute_fixture(
                    root, harness, changed_metric_output=name)
                self.assertEqual(phases, ['installer', 'installcheck', 'decodecheck', 'metrics'])
                self.assertEqual(report['status'], 'blocked')
                self.assertTrue(report['capture_completed'])
                self.assertFalse(report['metrics_verified'])
                self.assertFalse(report['acquisition_completed'])
                self.assertEqual(report['error_code'], 'family_metric_output_transfer_binding')
                self.assertEqual(report['last_stage'], 'independent_family_q4_metrics')
                receipt = C.read_json(destination / 'metrics-check.json')
                self.assertEqual(receipt['verification_result'], 'VERIFIED')
                self.assertNotEqual(receipt['output_bindings'][name]['sha256'],
                                    C.digest(C.read_file(destination / name)))
                self.assertEqual(C.read_json(destination / 'family-acquisition.json')['error_code'],
                                 'family_metric_output_transfer_binding')


class EntryAndPublicationTests(unittest.TestCase):
    def environment(self):
        return {'GITHUB_REPOSITORY': C.REPOSITORY, 'GITHUB_EVENT_NAME': 'workflow_dispatch',
            'GITHUB_REF': 'refs/heads/main', 'GITHUB_ACTOR': 'HKati', 'GITHUB_TRIGGERING_ACTOR': 'HKati',
            'GITHUB_RUN_ATTEMPT': '1', 'GITHUB_SHA': SOURCE_SHA, 'GITHUB_WORKFLOW_SHA': SOURCE_SHA,
            'GITHUB_WORKFLOW_REF': C.REPOSITORY + '/' + F.WORKFLOW_PATH + '@refs/heads/main',
            'GITHUB_RUN_ID': '60000000000', 'ImageOS': 'ubuntu24', 'ImageVersion': '20261220.1.0'}

    def test_owner_main_attempt_source_and_workflow_context_are_exact(self):
        for key, value in (('GITHUB_ACTOR', 'other'), ('GITHUB_TRIGGERING_ACTOR', 'other'),
            ('GITHUB_REF', 'refs/heads/topic'), ('GITHUB_RUN_ATTEMPT', '2'),
            ('GITHUB_EVENT_NAME', 'push'), ('GITHUB_SHA', 'e' * 40),
            ('GITHUB_WORKFLOW_SHA', 'e' * 40),
            ('GITHUB_WORKFLOW_REF', C.REPOSITORY + '/' + F.N.WORKFLOW_PATH + '@refs/heads/main')):
            env = self.environment(); env[key] = value
            with mock.patch.object(S.os, 'geteuid', return_value=0), \
                 mock.patch.object(S.S, 'git') as git, \
                 self.assertRaisesRegex(ValueError, 'family_owner_dispatch_context'):
                S.check_context(ROOT, SOURCE_SHA, env)
            git.assert_not_called()

    def test_valid_context_requires_current_git_sha_and_controller_location(self):
        with mock.patch.object(S.os, 'geteuid', return_value=0), \
             mock.patch.object(S.platform, 'python_implementation', return_value='CPython'), \
             mock.patch.object(S.platform, 'python_version', return_value='3.11.16'), \
             mock.patch.object(S.platform, 'system', return_value='Linux'), \
             mock.patch.object(S.platform, 'machine', return_value='x86_64'), \
             mock.patch.object(S.platform, 'freedesktop_os_release', return_value={'ID': 'ubuntu', 'VERSION_ID': '24.04'}), \
             mock.patch.object(S.Path, 'read_text', return_value='systemd\n'), \
             mock.patch.object(S.Path, 'is_file', return_value=True), \
             mock.patch.object(S.S, 'git', return_value=(SOURCE_SHA + '\n').encode()) as git:
            self.assertEqual(S.check_context(ROOT, SOURCE_SHA, self.environment()), context())
            git.return_value = b'e' * 40 + b'\n'
            with self.assertRaisesRegex(ValueError, 'family_control_checkout'):
                S.check_context(ROOT, SOURCE_SHA, self.environment())
            git.return_value = (SOURCE_SHA + '\n').encode()
            with self.assertRaisesRegex(ValueError, 'family_supervisor_location'):
                S.check_context(ROOT.parent, SOURCE_SHA, self.environment())

    def test_source_snapshot_and_occupied_outputs_are_refused(self):
        with tempfile.TemporaryDirectory() as temporary, \
             mock.patch.object(S.S, 'git', return_value=b'different committed bytes'), \
             mock.patch.object(S.H, 'freeze') as freeze:
            target = Path(temporary) / 'source'
            with self.assertRaisesRegex(ValueError, 'family_source_checkout_bytes'):
                S.snapshot_sources(ROOT, target, SOURCE_SHA)
            self.assertFalse(target.exists()); freeze.assert_not_called()
            occupied = Path(temporary) / 'occupied'; occupied.mkdir()
            (occupied / 'owner-file').write_bytes(b'unchanged')
            with self.assertRaisesRegex(ValueError, 'family_output_not_fresh_external'):
                S.execute(ROOT, ROOT, ROOT, occupied, SOURCE_SHA, True)
            self.assertEqual((occupied / 'owner-file').read_bytes(), b'unchanged')

    def test_confirmation_and_no_subset_resume_or_limit_cli(self):
        with self.assertRaisesRegex(ValueError, 'family_fresh_workload_confirmation_required'):
            S.execute(ROOT, ROOT, ROOT, ROOT, SOURCE_SHA, False)
        args = ['--repo-root', str(ROOT), '--preparation-source-root', str(ROOT), '--input-dir', str(ROOT),
                '--output-dir', str(ROOT), '--expected-source-sha', SOURCE_SHA, '--confirm-fresh-workload']
        for extra in ('--resume', '--worker-index', '--limit', '--max-calls', '--supervisor-seconds'):
            with mock.patch('sys.stderr', new=io.StringIO()), mock.patch.object(S, 'execute') as execute, \
                 self.assertRaises(SystemExit): S.main([*args, extra, '1'])
            execute.assert_not_called()

    def test_publication_bounds_diagnostics_preserves_originals_and_rejects_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); evidence = root / 'evidence'; evidence.mkdir()
            destination = root / 'result'; destination.mkdir()
            S.save(evidence / 'worker-01-failure.json', C.encode({'synthetic_failure': True}))
            with (evidence / 'worker-01.log').open('wb') as stream: stream.truncate(S.MAX_RECORD + 1)
            report = {'status': 'blocked', 'acquisition_completed': False, **F.STATE}
            S.publish(evidence, destination, report)
            self.assertEqual((destination / 'worker-01.log').stat().st_size, 65536)
            self.assertEqual(report['truncated_diagnostics'][0]['size_bytes'], S.MAX_RECORD + 1)
            self.assertFalse(C.read_json(destination / 'family-acquisition.json')['acquisition_completed'])
            original = (destination / 'family-acquisition.json').read_bytes()
            with self.assertRaises((ValueError, OSError)): S.publish(evidence, destination, report)
            self.assertEqual((destination / 'family-acquisition.json').read_bytes(), original)
            linkdir = root / 'links'; linkdir.mkdir()
            (linkdir / 'linked').symlink_to(evidence / 'worker-01-failure.json')
            with self.assertRaisesRegex(ValueError, 'family_evidence_link'):
                S.publish(linkdir, root / 'not_created', {'status': 'blocked', **F.STATE})


if __name__ == '__main__':
    unittest.main()
