"""Synthetic controller lifecycle checks; no native services, model or network.

The protocol fixture deliberately does not pretend to be a tokenizer/model.
Only external services and host facilities are replaced here. The real closed
354-occurrence plan, its byte bindings and the complete parent loop are used.
"""
from __future__ import annotations

from contextlib import ExitStack
import copy
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('_full_supervisor_test_v0',
    ROOT / 'tools/execute_next_reference_full_workload_v0.py')
S = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = S
spec.loader.exec_module(S)
F = S.F
C = S.C
SOURCE_SHA = 'd' * 40


def context():
    return {'repository': C.REPOSITORY, 'source_commit': SOURCE_SHA, 'run_id': '60000000000',
            'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH, 'workflow_sha': SOURCE_SHA,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261220.1.0'}


def prelaunch(workload):
    return C.encode({'record_type': 'next_reference_full_prelaunch_v0', 'context': context(),
        'source_files': [{'path': path, 'size_bytes': 1, 'sha256': 'a' * 64}
                         for path in F.SOURCE_PATHS],
        'preparation_anchor': F.PREPARATION_ANCHOR, 'preparation_receipt_sha256': 'b' * 64,
        'qualification_anchor': F.QUALIFICATION_ANCHOR, 'qualification_receipt_sha256': 'c' * 64,
        'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(workload)),
        'installation_sha256': 'e' * 64, 'environment_inventory_sha256': 'f' * 64,
        'limits': F.LIMITS, 'state': F.STATE})


def resources():
    return {'memory_peak_bytes': 256 * 1024**2,
            'memory_events': {'low': 0, 'high': 0, 'max': 0, 'oom': 0, 'oom_kill': 0,
                              'oom_group_kill': 0},
            'cpu_stat': {'usage_usec': 10, 'user_usec': 9, 'system_usec': 1, 'nr_periods': 1,
                         'nr_throttled': 0, 'throttled_usec': 0, 'core_sched.force_idle_usec': 0}}


def cleanup_record(unit):
    return {'unit': unit, 'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive',
                                        'ControlGroup': ''},
            'cgroup_empty_or_removed': True, 'client_reaped': True}


class Clock:
    def __init__(self):
        self.value = 1_000_000_000

    def ns(self):
        self.value += 1_000_000
        return self.value

    def seconds(self):
        return self.value / 1e9


class FakeReader:
    def __init__(self, service, lines):
        self.service = service
        self.lines = list(lines)
        self.deadlines = []

    def line(self, deadline):
        self.deadlines.append(deadline)
        harness = self.service.harness
        count = len(self.deadlines)
        harness.clock.value += harness.ready_delay_ns if count == 1 else harness.response_delay_ns
        if harness.read_error_at == (self.service.index, count):
            raise harness.read_error
        if not self.lines:
            raise S.H.NativeQualificationError('unexpected_protocol_eof')
        return self.lines.pop(0)


class FakeService:
    def __init__(self, harness, prefix, command, log, deadline):
        self.harness = harness
        self.index = int(command[command.index('--worker-index') + 1])
        self.command = command
        self.unit = prefix + '-captureworker.service'
        self.pid = harness.pids.get(self.index, 1000 + self.index)
        self.observation = {'pid': self.pid, 'unit': self.unit}
        self.deadline = deadline
        self.sent = []
        self.complete_requests = []
        # execute() creates a fresh bound prelaunch after installation. Reading
        # that exact record here exercises the same command handoff as a child.
        pre_path = command[command.index('--prelaunch') + 1]
        raw = C.read_file(pre_path) if pre_path.is_file() else harness.pre_raw
        binding = F.binding(raw)
        occurrences = F.worker_occurrences(harness.workload, self.index)
        common = {'binding': binding, 'worker_index': self.index, 'pid': self.pid, 'scored': False}
        ready = {'record_type': 'next_reference_full_ready_v0', **common,
                 'occurrence_ids': [row['occurrence_id'] for row in occurrences],
                 'runtime': {}, 'model': {}, 'tokenizer': {}, 'effective_generation': {}}
        if harness.change_ready is not None:
            harness.change_ready(ready)
        lines = [C.encode(ready) + harness.ready_suffix]
        for occurrence in occurrences:
            response = {'record_type': 'next_reference_full_response_v0', **common,
                **{key: occurrence[key] for key in S.OCCURRENCE_FIELDS},
                'input_ids': [42], 'new_token_ids': [151645], 'text': '',
                'text_utf8_base64': '', 'stop_reason': 'eos',
                'effective_generation_before': {}, 'effective_generation_after': {}}
            if harness.change_response is not None:
                harness.change_response(response)
            lines.append(C.encode(response))
        self.reader = FakeReader(self, lines)
        log.write_bytes(b'')

    def send(self, raw):
        self.sent.append(raw)
        self.harness.events.append(('send', self.index, raw))
        return self.harness.clock.ns()

    def complete(self, *, empty_tail=False):
        self.complete_requests.append(empty_tail)
        self.harness.events.append(('eof', self.index))
        if self.harness.complete_error is not None:
            raise self.harness.complete_error
        return self.harness.complete_result


class Harness:
    def __init__(self, workload, pre_raw):
        self.workload = workload
        self.pre_raw = pre_raw
        self.clock = Clock()
        self.services = []
        self.events = []
        self.pids = {}
        self.change_ready = None
        self.change_response = None
        self.ready_suffix = b''
        self.ready_delay_ns = 0
        self.response_delay_ns = 0
        self.read_error_at = None
        self.read_error = S.H.NativeQualificationError('external_deadline_expired')
        self.complete_error = None
        self.complete_result = (b'', 0)
        self.cleanup_error_at = None
        self.cleanup_delay_ns = 0
        self.cleanup_error = ValueError('cleanup_failed')
        self.resource_value = resources()
        self.startup_error = None

    def create(self, prefix, stage, command, work, python, log, deadline):
        if self.startup_error is not None:
            raise self.startup_error
        if stage != 'captureworker':
            raise AssertionError('The fixture must never launch a native phase')
        service = FakeService(self, prefix, command, log, deadline)
        self.events.append(('start', service.index))
        self.services.append(service)
        return service

    def close(self, service):
        self.events.append(('cleanup', service.index))
        self.clock.value += self.cleanup_delay_ns
        if self.cleanup_error_at == service.index:
            raise self.cleanup_error
        return cleanup_record(service.unit)

    def resource(self, unit):
        self.events.append(('resources', unit))
        return copy.deepcopy(self.resource_value)

    def patched(self):
        stack = ExitStack()
        stack.enter_context(mock.patch.object(S.H, 'Service', side_effect=self.create))
        stack.enter_context(mock.patch.object(S.H, 'close_capture_service', side_effect=self.close))
        stack.enter_context(mock.patch.object(S.S, 'cgroup_resources', side_effect=self.resource))
        stack.enter_context(mock.patch.object(S.H, 'writable_directory', side_effect=lambda p: p.mkdir()))
        stack.enter_context(mock.patch.object(S.H, 'freeze'))
        stack.enter_context(mock.patch.object(S.time, 'monotonic_ns', side_effect=self.clock.ns))
        stack.enter_context(mock.patch.object(S.time, 'monotonic', side_effect=self.clock.seconds))
        return stack


class SupervisorFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workload = F.construct_workload(ROOT)
        cls.pre_raw = prelaunch(cls.workload)

    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return Path(temp.name), Harness(self.workload, self.pre_raw)

    def worker(self, root, harness, index=1, **kwargs):
        with harness.patched():
            return S.run_worker(index, root, root, root, root, root, Path('/synthetic/python'),
                                self.pre_raw, self.workload, kwargs.pop('deadline', 18001.0), **kwargs)

    def sequence(self, root, harness, progress=None, **kwargs):
        evidence = root / 'evidence'
        evidence.mkdir()
        progress = S.new_progress() if progress is None else progress
        with harness.patched():
            result = S.run_workers(root, root, root, evidence, root, Path('/synthetic/python'),
                                  self.pre_raw, self.workload, kwargs.pop('deadline', 18001.0), progress)
        return result, progress


class SupervisorLifecycleTests(SupervisorFixtures):
    def test_fixed_q2_and_q3_workers_use_global_ordinals_then_stop(self):
        for index, first, last in ((1, 1, 30), (6, 151, 162), (22, 343, 354)):
            with self.subTest(worker=index):
                root, harness = self.fixture()
                observed = self.worker(root, harness, index)
                service = harness.services[0]
                self.assertEqual(service.sent, [f'GO {n}\n'.encode() for n in range(first, last + 1)] + [b'STOP\n'])
                self.assertEqual(service.complete_requests, [True])
                self.assertTrue(observed['stdout_tail_empty'])
                self.assertEqual(observed['worker_exit_code'], 0)
                self.assertLess(observed['stopped_ns'], observed['completed_ns'])
                self.assertEqual(observed['calls'][0]['ordinal'], first)
                self.assertEqual(observed['calls'][-1]['ordinal'], last)
                self.assertTrue((root / f'worker-{index:02d}-observation.json').is_file())
                self.assertEqual(harness.events[-1], ('cleanup', index))

    def test_complete_plan_is_22_sequential_distinct_services_and_354_calls(self):
        root, harness = self.fixture()
        observed, progress = self.sequence(root, harness)
        commands = [raw for service in harness.services for raw in service.sent if raw.startswith(b'GO ')]
        self.assertEqual(commands, [f'GO {n}\n'.encode() for n in range(1, 355)])
        self.assertEqual([len(row['calls']) for row in observed], [30] * 5 + [12] * 17)
        self.assertEqual(len({s.pid for s in harness.services}), 22)
        self.assertEqual(len({s.unit for s in harness.services}), 22)
        for index in range(1, 22):
            self.assertLess(harness.events.index(('cleanup', index)), harness.events.index(('start', index + 1)))
            self.assertLess(observed[index - 1]['completed_ns'], observed[index]['started_ns'])
        self.assertEqual(progress, {'attempted_worker_count': 22, 'completed_worker_count': 22,
            'go_authorization_count': 354, 'observed_response_count': 354, 'last_worker_index': 22})

    def test_ready_wrong_identity_binding_or_membership_stops_before_go(self):
        mutations = [lambda r: r.update(pid=True), lambda r: r.update(worker_index=2),
            lambda r: r.update(scored=True), lambda r: r.update(extra=True),
            lambda r: r['binding'].update(workload_sha256='0' * 64),
            lambda r: r['occurrence_ids'].pop(), lambda r: r['occurrence_ids'].reverse()]
        for change in mutations:
            with self.subTest(change=mutations.index(change)):
                root, harness = self.fixture()
                harness.change_ready = change
                with self.assertRaises(ValueError):
                    self.worker(root, harness)
                self.assertEqual(harness.services[0].sent, [])
                self.assertTrue((root / 'worker-01-ready.json').is_file())
                self.assertTrue((root / 'worker-01-failure.json').is_file())
                self.assertFalse((root / 'worker-01-observation.json').exists())
                self.assertEqual(harness.events[-1], ('cleanup', 1))

    def test_noncanonical_ready_is_preserved_and_rejected_before_go(self):
        root, harness = self.fixture()
        harness.ready_suffix = b' '
        with self.assertRaisesRegex(ValueError, 'full_frame_canonical'):
            self.worker(root, harness)
        self.assertTrue((root / 'worker-01-ready.json').read_bytes().endswith(b' '))
        self.assertEqual(harness.services[0].sent, [])

    def test_wrong_response_occurrence_stops_before_second_go(self):
        for key, value in (('ordinal', 2), ('ordinal', True), ('occurrence_id', 'old_probe'),
                           ('input_id', 'q2fx-002'), ('repeat_index', 2), ('worker_index', 2),
                           ('request_sha256', '0' * 64), ('messages_sha256', '0' * 64),
                           ('max_new_tokens', 256)):
            with self.subTest(key=key, value=value):
                root, harness = self.fixture()
                harness.change_response = lambda r, k=key, v=value: r.update({k: v})
                with self.assertRaises(ValueError):
                    self.worker(root, harness)
                self.assertEqual(harness.services[0].sent, [b'GO 1\n'])
                self.assertTrue((root / 'worker-01-call-001.json').is_file())
                failed = C.read_json(root / 'worker-01-failure.json')
                self.assertEqual(failed['pending_call']['ordinal'], 1)
                self.assertEqual(failed['calls'], [])

    def test_pid_reuse_blocks_new_go_and_all_later_workers(self):
        root, harness = self.fixture()
        harness.pids = {1: 321, 2: 321}
        with self.assertRaisesRegex(ValueError, 'full_worker_pid_reused'):
            self.sequence(root, harness)
        self.assertEqual(len(harness.services), 2)
        self.assertEqual(harness.services[1].sent, [])
        self.assertTrue((root / 'evidence/worker-02-failure.json').is_file())
        self.assertFalse((root / 'worker-03').exists())

    def test_unit_reuse_blocks_second_service_launch(self):
        root, harness = self.fixture()
        with mock.patch.object(S.uuid, 'uuid4', return_value=mock.Mock(hex='a' * 32)):
            with self.assertRaisesRegex(ValueError, 'full_worker_unit_reused'):
                self.sequence(root, harness)
        self.assertEqual(len(harness.services), 1)
        failed = C.read_json(root / 'evidence/worker-02-failure.json')
        self.assertEqual(failed['planned_unit'], harness.services[0].unit)
        self.assertEqual(failed['failure_code'], 'full_worker_unit_reused')

    def test_read_deadline_or_eof_preserves_authorization_and_cleans_up(self):
        for message in ('external_deadline_expired', 'unexpected_protocol_eof'):
            with self.subTest(message=message):
                root, harness = self.fixture()
                harness.read_error_at = (1, 2)
                harness.read_error = S.H.NativeQualificationError(message)
                with self.assertRaisesRegex(ValueError, message):
                    self.worker(root, harness)
                self.assertEqual(harness.services[0].sent, [b'GO 1\n'])
                failed = C.read_json(root / 'worker-01-failure.json')
                self.assertGreater(failed['pending_call']['authorization_ns'], failed['ready_ns'])
                self.assertTrue(failed['cleanup']['cgroup_empty_or_removed'])
                self.assertFalse((root / 'worker-01-observation.json').exists())

    def test_load_and_call_windows_are_individually_enforced(self):
        for ready_delay, response_delay, expected_commands in (
                (181 * 10**9, 0, []), (0, 121 * 10**9, [b'GO 1\n'])):
            with self.subTest(ready=ready_delay, response=response_delay):
                root, harness = self.fixture()
                harness.ready_delay_ns = ready_delay
                harness.response_delay_ns = response_delay
                with self.assertRaises(ValueError):
                    self.worker(root, harness)
                self.assertEqual(harness.services[0].sent, expected_commands)
                self.assertTrue((root / 'worker-01-failure.json').is_file())

    def test_worker_limit_can_stop_before_sum_of_valid_call_maxima(self):
        root, harness = self.fixture()
        harness.response_delay_ns = 31 * 10**9
        with self.assertRaisesRegex(ValueError, 'full_call_deadline'):
            self.sequence(root, harness)
        self.assertEqual(len(harness.services), 1)
        self.assertEqual(len(harness.services[0].sent), 30)
        self.assertNotIn(b'STOP\n', harness.services[0].sent)
        self.assertFalse((root / 'worker-02').exists())

    def test_global_deadline_prevents_launch_and_expired_cleanup_prevents_success(self):
        root, harness = self.fixture()
        with self.assertRaisesRegex(ValueError, 'full_total_deadline'):
            self.worker(root, harness, deadline=1.0)
        self.assertEqual(harness.services, [])
        root, harness = self.fixture()
        harness.cleanup_delay_ns = 18001 * 10**9
        with self.assertRaisesRegex(ValueError, 'full_total_deadline'):
            self.worker(root, harness)
        self.assertTrue((root / 'worker-01-failure.json').is_file())
        self.assertFalse((root / 'worker-01-observation.json').exists())

    def test_oom_or_cleanup_fault_prevents_next_worker(self):
        for kind in ('oom', 'cleanup'):
            with self.subTest(kind=kind):
                root, harness = self.fixture()
                if kind == 'oom':
                    harness.resource_value['memory_events']['oom'] = 1
                else:
                    harness.cleanup_error_at = 1
                with self.assertRaises(ValueError):
                    self.sequence(root, harness)
                self.assertEqual(len(harness.services), 1)
                self.assertFalse((root / 'worker-02').exists())
                self.assertFalse((root / 'evidence/worker-01-observation.json').exists())
                self.assertTrue((root / 'evidence/worker-01-failure.json').is_file())

    def test_extra_tail_nonzero_exit_and_stop_failure_cannot_succeed(self):
        for result, error in (((b'extra\n', 0), None), ((b'', 3), None),
                               ((b'', 0), S.H.NativeQualificationError('extra_worker_output'))):
            with self.subTest(result=result, error=error):
                root, harness = self.fixture()
                harness.complete_result = result
                harness.complete_error = error
                with self.assertRaises(ValueError):
                    self.worker(root, harness)
                self.assertEqual(harness.services[0].sent[-1], b'STOP\n')
                self.assertEqual(harness.services[0].complete_requests, [True])
                self.assertEqual(harness.events[-1], ('cleanup', 1))
                self.assertFalse((root / 'worker-01-observation.json').exists())

    def test_first_failure_is_retained_when_cleanup_also_fails(self):
        root, harness = self.fixture()
        harness.read_error_at = (1, 2)
        harness.read_error = ValueError('first_failure')
        harness.cleanup_error_at = 1
        with self.assertRaisesRegex(ValueError, 'first_failure'):
            self.worker(root, harness)
        self.assertEqual(harness.events[-1], ('cleanup', 1))

    def test_startup_failure_has_own_partial_record_and_never_resumes(self):
        root, harness = self.fixture()
        harness.startup_error = S.H.NativeQualificationError('barrier_failed')
        with self.assertRaisesRegex(ValueError, 'barrier_failed'):
            self.sequence(root, harness)
        failed = C.read_json(root / 'evidence/worker-01-failure.json')
        self.assertEqual(failed['last_stage'], 'service_launch')
        self.assertEqual(failed['calls'], [])
        self.assertEqual(harness.services, [])
        self.assertFalse((root / 'worker-02').exists())


class WholeExecutionTests(SupervisorFixtures):
    """Exercise execute(), including real source/qualification/workload bindings."""

    def execute_fixture(self, root, harness, *, bad_checker=False):
        inputs = root / 'inputs'
        inputs.mkdir()
        destination = root / 'result'
        stage = root / 'stage'
        stage.mkdir()
        phases = []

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

        def phase(_prefix, name, command, work, _python, evidence, _deadline):
            phases.append(name)
            for suffix in ('-sandbox.json', '-cleanup.json'):
                S.save(evidence / (name + suffix), C.encode({'fixture': 'synthetic phase observation'}))
            S.save(evidence / (name + '.log'), b'')
            if name == 'installer':
                (work / 'venv').mkdir()
                for filename in ('bootstrap.json', 'bootstrap-pip.log', 'pip-report.json', 'pip-install.log'):
                    S.save(work / filename, C.encode({'fixture': 'synthetic installed environment'}))
            elif name == 'installcheck':
                self.assertIn('verify-installation', command)
                self.assertEqual(command[3], stage / 'source' / S.INSTALLATION_CHECKER)
                S.save(work / 'installation.json', C.encode({
                    'record_type': 'next_reference_native_installation_check_v0', 'inventory': []}))
            elif name == 'decodecheck':
                self.assertIn('verify-workload', command)
                self.assertEqual(len(list(evidence.glob('worker-??-call-???.json'))), 354)
                self.assertEqual(len(list(evidence.glob('worker-??-observation.json'))), 22)
                self.assertEqual(harness.events[-1], ('cleanup', 22))
                report = {'record_type': 'next_reference_full_workload_check_v0',
                    'full_workload_completed': True,
                    'prelaunch_sha256': C.digest(C.read_file(evidence / 'prelaunch.json')),
                    'unscored_call_count': 354, 'scored_call_count': 0, 'fresh_worker_count': 22,
                    'q2_unique_input_count': 50, 'q2_call_count': 150,
                    'q3_call_count': 203 if bad_checker else 204, **F.STATE}
                S.save(work / 'full-check.json', C.encode(report))
            else:
                self.fail('unexpected external phase ' + name)

        with harness.patched(), \
             mock.patch.object(S, 'check_context', return_value=context()), \
             mock.patch.object(S.S, 'git', side_effect=fake_git), \
             mock.patch.object(S.tempfile, 'mkdtemp', return_value=str(stage)), \
             mock.patch.object(S.S, 'copy_archive', side_effect=lambda _src, dst: S.save(dst, b'synthetic archive')), \
             mock.patch.object(S.S.I, 'extract_archive', side_effect=extract), \
             mock.patch.object(S.S, 'preflight', side_effect=preflight), \
             mock.patch.object(S.S, 'run_phase', side_effect=phase):
            report = S.execute(ROOT, ROOT, inputs, destination, SOURCE_SHA, True)
        self.assertFalse(stage.exists())
        return report, destination, phases

    def test_execute_full_happy_path_publishes_all_evidence_and_no_authority(self):
        root, harness = self.fixture()
        report, destination, phases = self.execute_fixture(root, harness)
        self.assertEqual(phases, ['installer', 'installcheck', 'decodecheck'])
        self.assertTrue(report['full_workload_completed'])
        self.assertEqual(report['last_stage'], 'complete')
        self.assertIsNone(report['error_code'])
        self.assertEqual(report['completed_worker_count'], 22)
        self.assertEqual(report['observed_response_count'], 354)
        self.assertEqual(report['go_authorization_count'], 354)
        self.assertEqual(report['expected_unique_input_count'], 254)
        self.assertEqual(report['scored_call_count'], 0)
        self.assertTrue((destination / 'qualification-check.json').is_file())
        self.assertTrue((destination / 'full-check.json').is_file())
        self.assertTrue((destination / 'source' / F.QUALIFICATION_ARCHIVE_PATH).is_file())
        self.assertFalse((destination / 'install').exists())
        self.assertFalse((destination / 'venv').exists())
        self.assertEqual(C.read_json(destination / 'full-workload.json'), report)
        self.assertEqual((destination / 'full-workload.json').stat().st_mode & 0o777, 0o644)
        for key, value in F.STATE.items():
            self.assertEqual(report[key], value)

    def test_execute_cleanup_failure_publishes_partial_evidence_without_decode(self):
        root, harness = self.fixture()
        harness.cleanup_error_at = 2
        report, destination, phases = self.execute_fixture(root, harness)
        self.assertEqual(phases, ['installer', 'installcheck'])
        self.assertFalse(report['full_workload_completed'])
        self.assertEqual(report['status'], 'blocked')
        self.assertEqual(report['attempted_worker_count'], 2)
        self.assertEqual(report['completed_worker_count'], 1)
        self.assertEqual(report['observed_response_count'], 60)
        self.assertTrue((destination / 'worker-02-failure.json').is_file())
        self.assertTrue((destination / 'worker-01-observation.json').is_file())
        self.assertFalse((destination / 'worker-03-ready.json').exists())
        self.assertFalse((destination / 'full-check.json').exists())

    def test_execute_deadline_retains_first_authorized_call_and_failed_status(self):
        root, harness = self.fixture()
        harness.read_error_at = (1, 2)
        report, destination, phases = self.execute_fixture(root, harness)
        self.assertEqual(phases, ['installer', 'installcheck'])
        self.assertEqual(report['error_code'], 'external_deadline_expired')
        self.assertEqual(report['completed_worker_count'], 0)
        self.assertEqual(report['go_authorization_count'], 1)
        self.assertEqual(report['observed_response_count'], 0)
        failed = C.read_json(destination / 'worker-01-failure.json')
        self.assertEqual(failed['pending_call']['ordinal'], 1)
        self.assertTrue(failed['cleanup']['client_reaped'])

    def test_execute_rejects_checker_scope_downgrade_after_all_responses(self):
        root, harness = self.fixture()
        report, destination, phases = self.execute_fixture(root, harness, bad_checker=True)
        self.assertEqual(phases[-1], 'decodecheck')
        self.assertEqual(report['observed_response_count'], 354)
        self.assertFalse(report['full_workload_completed'])
        self.assertEqual(report['error_code'], 'full_checker_scope')
        self.assertTrue((destination / 'worker-22-observation.json').is_file())
        self.assertEqual(C.read_json(destination / 'full-check.json')['q3_call_count'], 203)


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
            with self.subTest(key=key):
                env = self.environment()
                env[key] = value
                with mock.patch.object(S.os, 'geteuid', return_value=0), \
                     mock.patch.object(S.S, 'git') as git, \
                     self.assertRaisesRegex(ValueError, 'full_owner_dispatch_context'):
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
            with self.assertRaisesRegex(ValueError, 'full_control_checkout'):
                S.check_context(ROOT, SOURCE_SHA, self.environment())
            git.return_value = (SOURCE_SHA + '\n').encode()
            with self.assertRaisesRegex(ValueError, 'full_supervisor_location'):
                S.check_context(ROOT.parent, SOURCE_SHA, self.environment())

    def test_source_snapshot_rejects_worktree_bytes_not_in_pinned_commit(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(S.S, 'git', return_value=b'different committed bytes'), \
             mock.patch.object(S.H, 'freeze') as freeze:
            destination = Path(tmp) / 'source'
            with self.assertRaisesRegex(ValueError, 'full_source_checkout_bytes'):
                S.snapshot_sources(ROOT, destination, SOURCE_SHA)
            self.assertFalse(destination.exists())
            freeze.assert_not_called()

    def test_confirmation_and_no_subset_resume_or_limit_cli(self):
        with self.assertRaisesRegex(ValueError, 'full_fresh_workload_confirmation_required'):
            S.execute(ROOT, ROOT, ROOT, ROOT, SOURCE_SHA, False)
        args = ['--repo-root', str(ROOT), '--preparation-source-root', str(ROOT),
                '--input-dir', str(ROOT), '--output-dir', str(ROOT), '--expected-source-sha', SOURCE_SHA,
                '--confirm-fresh-workload']
        for extra in ('--resume', '--worker-index', '--limit', '--max-calls', '--supervisor-seconds'):
            with self.subTest(extra=extra), mock.patch('sys.stderr', new=io.StringIO()), \
                 mock.patch.object(S, 'execute') as execute, self.assertRaises(SystemExit):
                S.main([*args, extra, '1'])
            execute.assert_not_called()

    def test_publication_preserves_partial_files_and_bounds_large_diagnostics(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = root / 'evidence'
            evidence.mkdir()
            destination = root / 'result'
            destination.mkdir()
            S.save(evidence / 'worker-01-failure.json', C.encode({'synthetic_failure': True}))
            S.save(evidence / 'source/.github/workflows/test.yml', b'synthetic\n')
            log = evidence / 'worker-01.log'
            with log.open('wb') as stream:
                stream.truncate(S.MAX_RECORD + 1)
            (root / 'venv').mkdir()
            (root / 'venv/private').write_bytes(b'do not publish')
            report = {'status': 'blocked', 'full_workload_completed': False, **F.STATE}
            S.publish(evidence, destination, report)
            self.assertEqual(len(report['evidence']), 3)
            self.assertEqual((destination / 'worker-01.log').stat().st_size, 65536)
            self.assertEqual(report['truncated_diagnostics'][0]['size_bytes'], S.MAX_RECORD + 1)
            self.assertFalse((destination / 'venv').exists())
            self.assertFalse(C.read_json(destination / 'full-workload.json')['full_workload_completed'])

    def test_publication_rejects_symlink_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = root / 'evidence'
            evidence.mkdir()
            destination = root / 'result'
            destination.mkdir()
            secret = root / 'outside'
            secret.write_bytes(b'outside evidence')
            (evidence / 'linked').symlink_to(secret)
            with self.assertRaisesRegex(ValueError, 'full_evidence_link'):
                S.publish(evidence, destination, {'status': 'blocked', **F.STATE})
            self.assertFalse((destination / 'linked').exists())


if __name__ == '__main__':
    unittest.main()
