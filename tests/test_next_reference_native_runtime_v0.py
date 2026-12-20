"""Synthetic adversarial intake/supervisor tests; no native inference or network.

Small fixture archives replace only the external anchor and expected roster in
tests. Production exposes no alternate anchor, cap increase or fixture mode.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest import mock
import warnings
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


I = load('tools/intake_next_reference_preparation_v0.py', '_native_intake_test_v0')
S = load('tools/qualify_next_reference_native_runtime_v0.py', '_native_supervisor_test_v0')
N = S.N; C = N.C


class ContractTests(unittest.TestCase):
    def test_pinned_profile_and_closed_four_probe_scope(self):
        value = N.load_profile(ROOT)
        self.assertEqual(value['preparation_anchor']['run_id'], '50543158826')
        self.assertEqual(value['limits']['fresh_worker_count'], 2)
        self.assertEqual(value['limits']['probes_per_worker'], 2)
        self.assertEqual(value['limits']['memory_bytes'], 4 * 1024**3)
        self.assertEqual(value['state'], N.STATE)
        probes = N.construct_probes(ROOT)
        self.assertEqual([(r['input_id'], r['max_new_tokens']) for r in probes['probes']],
                         [('q2fx-001', 32), ('Q3P2-017-A', 256)])
        self.assertFalse(probes['scored'])
        self.assertTrue(all('response' not in row for row in probes['probes']))

    def test_changed_profile_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / N.PROFILE_PATH; p.parent.mkdir(parents=True)
            p.write_bytes(N._PROFILE_RAW + b' ')
            with self.assertRaises(ValueError): N.load_profile(Path(d))

    def test_worker_count_budget_and_scope_substitutions_rejected(self):
        probes = N.construct_probes(ROOT)
        cases = []
        for key, value in (('scored', True), ('authority_effect', 'allow'), ('extra', 1)):
            case = copy.deepcopy(probes); case[key] = value; cases.append(case)
        for key, value in (('max_new_tokens', 257), ('input_id', 'q2fx-002'),
                           ('max_new_tokens', True), ('probe_id', 'q3-long-context')):
            case = copy.deepcopy(probes); case['probes'][0][key] = value; cases.append(case)
        for case in cases:
            with self.subTest(case=case.keys()), self.assertRaises(ValueError): N.validate_probes(case)


class SyntheticArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(); self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.preparation = b'{"fixture":"synthetic-only"}\n'
        self.digest = hashlib.sha256(self.preparation).hexdigest()
        self.members = {
            'bundle/preparation.json': self.preparation,
            'preparation.sha256': (self.digest + '  bundle/preparation.json\n').encode(),
            'runtime-check.json': b'{"fixture":"synthetic-only"}\n',
            'bundle/model/test.bin': b'fixed synthetic model bytes\n',
        }
        self.roster = {name: (len(raw), len(raw), hashlib.sha256(raw).hexdigest())
                       for name, raw in self.members.items()}
        self.selection = {'limits': {'max_total_bytes': 4096}}

    def archive(self, changes=None, extra=(), duplicate=None, special=None):
        path = self.root / ('archive-' + str(len(list(self.root.glob('*.zip')))) + '.zip')
        members = {**self.members, **(changes or {})}
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(path, 'w') as archive:
                for name, raw in members.items():
                    if raw is not None: archive.writestr(name, raw)
                for name, raw in extra: archive.writestr(name, raw)
                if duplicate: archive.writestr(duplicate, self.members[duplicate])
                if special:
                    item = zipfile.ZipInfo(special); item.external_attr = (stat.S_IFLNK | 0o777) << 16
                    archive.writestr(item, b'target')
        anchor = {**N.ANCHOR, 'archive_size_bytes': path.stat().st_size,
                  'archive_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                  'preparation_sha256': self.digest}
        return path, anchor

    def extract(self, path, anchor):
        with mock.patch.object(I.N, 'ANCHOR', anchor), mock.patch.object(I, 'expected_members', return_value=self.roster):
            return I.extract_archive(path, self.root / 'extracted', self.selection)

    def test_exact_closed_archive(self):
        path, anchor = self.archive()
        result = self.extract(path, anchor)
        self.assertEqual(result['extracted_files'], 4)
        self.assertEqual((self.root / 'extracted/bundle/model/test.bin').read_bytes(), self.members['bundle/model/test.bin'])

    def test_wrong_external_zip_digest_stops_before_extract(self):
        path, anchor = self.archive(); anchor['archive_sha256'] = '0' * 64
        with self.assertRaises(ValueError): self.extract(path, anchor)
        self.assertFalse((self.root / 'extracted').exists())

    def test_missing_extra_duplicate_alias_traversal_and_link(self):
        variants = [dict(changes={'bundle/model/test.bin': None}),
                    dict(extra=[('extra.txt', b'bad')]),
                    dict(duplicate='runtime-check.json'),
                    dict(extra=[('bundle/./model/test.bin', b'alias')]),
                    dict(extra=[('../outside', b'escape')]),
                    dict(extra=[('empty/', b'')]),
                    dict(special='link')]
        for args in variants:
            with self.subTest(args=args):
                path, anchor = self.archive(**args)
                with self.assertRaises(ValueError): self.extract(path, anchor)
                self.assertFalse((self.root / 'extracted').exists())

    def test_rehashed_zip_does_not_authorize_payload_change(self):
        path, anchor = self.archive(changes={'bundle/model/test.bin': b'Z' * len(self.members['bundle/model/test.bin'])})
        with self.assertRaises(ValueError): self.extract(path, anchor)
        self.assertFalse((self.root / 'extracted').exists())

    def test_oversized_member_is_rejected(self):
        path, anchor = self.archive(changes={'runtime-check.json': b'x' * 9000})
        with self.assertRaises(ValueError): self.extract(path, anchor)

    def test_archive_symlink_and_existing_destination_rejected(self):
        path, anchor = self.archive(); link = self.root / 'alias.zip'; link.symlink_to(path)
        with self.assertRaises(ValueError): self.extract(link, anchor)
        (self.root / 'extracted').mkdir()
        with self.assertRaises(ValueError): self.extract(path, anchor)

    def test_external_preparation_anchor_is_checked_after_zip(self):
        path, anchor = self.archive(); anchor['preparation_sha256'] = 'f' * 64
        with self.assertRaises(ValueError): self.extract(path, anchor)


class RemoteBindingTests(unittest.TestCase):
    def records(self):
        a = N.ANCHOR
        run = {'id': int(a['run_id']), 'run_attempt': 1, 'workflow_id': a['workflow_id'],
               'head_sha': a['source_commit'], 'head_branch': 'main', 'event': 'workflow_dispatch',
               'status': 'completed', 'conclusion': 'success', 'path': a['workflow_path'],
               'actor': {'login': 'HKati'}, 'triggering_actor': {'login': 'HKati'},
               'repository': {'full_name': a['repository']}}
        art = {'id': a['artifact_id'], 'name': a['artifact_name'],
               'size_in_bytes': a['archive_size_bytes'], 'expired': False,
               'digest': 'sha256:' + a['archive_sha256'],
               'workflow_run': {'id': int(a['run_id']), 'head_sha': a['source_commit'], 'head_branch': 'main'}}
        return run, art

    def test_exact_run_artifact_relation(self):
        I.verify_remote_metadata(*self.records())

    def test_substituted_run_source_actor_attempt_digest_size_and_expiry(self):
        cases = [('run', 'id', 99), ('run', 'run_attempt', 2), ('run', 'run_attempt', True),
                 ('run', 'head_sha', 'a' * 40), ('run', 'head_branch', 'other'),
                 ('run', 'event', 'pull_request'), ('run', 'conclusion', 'failure'),
                 ('run', 'actor', {'login': 'other'}), ('run', 'triggering_actor', {'login': 'other'}),
                 ('artifact', 'digest', 'sha256:' + 'f' * 64), ('artifact', 'expired', True),
                 ('artifact', 'id', 99), ('artifact', 'size_in_bytes', 1),
                 ('artifact', 'workflow_run', {'id': 99})]
        for kind, key, value in cases:
            run, artifact = self.records(); (run if kind == 'run' else artifact)[key] = value
            with self.subTest(kind=kind, key=key), self.assertRaises(ValueError):
                I.verify_remote_metadata(run, artifact)

    def test_api_environment_drops_other_credentials_and_host_overrides(self):
        with mock.patch.dict(os.environ, {'GH_TOKEN': 'synthetic-test-token', 'GH_HOST': 'untrusted.invalid',
                    'GITHUB_TOKEN': 'other-synthetic-token', 'PYTHONPATH': '/untrusted'}, clear=True):
            env = I._gh_environment()
        self.assertEqual(env['GH_HOST'], 'github.com')
        self.assertNotIn('GITHUB_TOKEN', env); self.assertNotIn('PYTHONPATH', env)

    def test_missing_download_token_does_not_attempt_network(self):
        with mock.patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError): I._gh_environment()


class CgroupResourceTests(unittest.TestCase):
    """Synthetic cgroup files exercise the real collector, without systemd."""

    unit = 'pulse-q2-' + 'a' * 24 + '-captureworker.service'
    memory_events = 'low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\noom_group_kill 0\n'
    cpu_stat = ('usage_usec 2000\nuser_usec 1500\nsystem_usec 500\n'
                'nr_periods 2\nnr_throttled 1\nthrottled_usec 100\n')

    def collect(self, *, memory_events=None, cpu_stat=None, peak='3221225472\n'):
        with tempfile.TemporaryDirectory(prefix='synthetic-qwen-cgroup-') as tmp:
            root = Path(tmp); group = root / self.unit; group.mkdir()
            for name, raw in (('memory.peak', peak),
                              ('memory.events', self.memory_events if memory_events is None else memory_events),
                              ('cpu.stat', self.cpu_stat if cpu_stat is None else cpu_stat)):
                (group / name).write_text(raw, encoding='ascii')
            with mock.patch.object(S, 'Path', return_value=root) as redirected_root:
                result = S.cgroup_resources(self.unit)
                redirected_root.assert_called_once_with('/sys/fs/cgroup/system.slice')
                return result

    def test_existing_counter_values_are_preserved(self):
        result = self.collect()
        self.assertEqual(result['memory_peak_bytes'], 3 * 1024**3)
        self.assertEqual(result['memory_events'],
                         {'low': 0, 'high': 0, 'max': 0, 'oom': 0, 'oom_kill': 0, 'oom_group_kill': 0})
        self.assertEqual(result['cpu_stat'],
                         {'usage_usec': 2000, 'user_usec': 1500, 'system_usec': 500,
                          'nr_periods': 2, 'nr_throttled': 1, 'throttled_usec': 100})

    def test_kernel_dotted_cpu_counter_is_preserved(self):
        # Kernel-format fixture, not a recovered counter from the failed run.
        for value in (0, 17):
            with self.subTest(value=value):
                result = self.collect(cpu_stat=self.cpu_stat + f'core_sched.force_idle_usec {value}\n')
                self.assertEqual(result['cpu_stat']['core_sched.force_idle_usec'], value)
                self.assertEqual(result['cpu_stat']['usage_usec'], 2000)
                self.assertEqual(len(result['cpu_stat']), 7)

    def test_duplicate_plain_or_dotted_counter_is_rejected(self):
        for file, raw in (('memory_events', self.memory_events + 'oom 0\n'),
                          ('cpu_stat', self.cpu_stat + 'usage_usec 2000\n'),
                          ('cpu_stat', self.cpu_stat + 'core_sched.force_idle_usec 0\n' * 2)):
            with self.subTest(file=file, raw=raw), self.assertRaisesRegex(ValueError, 'native_cgroup_counter'):
                self.collect(**{file: raw})

    def test_malformed_counter_names_values_and_separators_are_rejected(self):
        lines = [f'{key} 0' for key in ('', '.force_idle_usec', 'core_sched.',
                 'core_sched..force_idle_usec', 'core-sched.force_idle_usec', 'Core_sched.force_idle_usec',
                 'core_sched/force_idle_usec', '1counter')]
        lines += [f'core_sched.force_idle_usec {value}'
                  for value in ('', '-1', '+1', '1.0', 'true', '1e3', '1 2', '1' * 21)]
        lines += [' core_sched.force_idle_usec 0', 'core_sched.force_idle_usec 0 ',
                  'core_sched.force_idle_usec  0', 'core_sched.force_idle_usec\t0', '']
        for line in lines:
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'native_cgroup_counter'):
                self.collect(cpu_stat=self.cpu_stat + line + '\n')

    def test_counter_count_and_read_size_remain_bounded(self):
        names = ['counter_' + chr(97 + i // 26) + chr(97 + i % 26) for i in range(65)]
        raw = ''.join(name + ' 0\n' for name in names)
        at_limit = ''.join(name + ' 0\n' for name in names[:64])
        self.assertEqual(len(self.collect(cpu_stat=at_limit)['cpu_stat']), 64)
        for file in ('memory_events', 'cpu_stat'):
            for content in ('', raw):
                with self.subTest(file=file, size=len(content)), self.assertRaisesRegex(
                        ValueError, 'native_cgroup_counter_count'):
                    self.collect(**{file: content})
            with self.subTest(file=file), self.assertRaisesRegex(ValueError, 'native_cgroup_read_bound'):
                self.collect(**{file: 'x' * 8193})


class SupervisorLifecycleTests(unittest.TestCase):
    def fixture(self, index=1):
        pre = {'profile_sha256': N.PROFILE_SHA256, 'probes_sha256': 'b' * 64,
               'installation_sha256': 'c' * 64}
        raw = C.encode(pre); binding = {**pre, 'prelaunch_sha256': C.digest(raw)}
        probes = {'probes': [{'probe_id': 'q2-budget', 'input_id': 'q2fx-001', 'max_new_tokens': 32},
                             {'probe_id': 'q3-long-context', 'input_id': 'Q3P2-017-A', 'max_new_tokens': 256}]}
        base = {'binding': binding, 'worker_index': index, 'pid': 321, 'scored': False}
        lines = [C.encode({'record_type': 'next_reference_native_ready_v0', **base})]
        lines += [C.encode({'record_type': 'next_reference_native_probe_response_v0', **base, **p})
                  for p in probes['probes']]
        service = mock.Mock()
        service.unit = 'pulse-q2-' + 'a' * 24 + '-captureworker.service'
        service.observation = {'pid': 321, 'unit': service.unit}
        service.deadline = 10000000.0
        service.reader.line.side_effect = lines
        service.send.side_effect = [3_000_000_000, 5_000_000_000, 7_000_000_000]
        service.complete.return_value = (b'', 0)
        return service, raw, probes, lines

    def execute(self, directory, service, raw, probes, cleanup_error=None):
        with mock.patch.object(S.H, 'Service', return_value=service), \
             mock.patch.object(S.H, 'close_capture_service', side_effect=cleanup_error,
                               return_value={'fixture_cleanup': True}) as cleanup, \
             mock.patch.object(S, 'cgroup_resources', return_value={'fixture_resources': True}), \
             mock.patch.object(S.time, 'monotonic_ns', side_effect=[1_000_000_000,2_000_000_000,4_000_000_000,6_000_000_000]), \
             mock.patch.object(S.time, 'monotonic', return_value=1.0):
            try:
                result = S.run_worker(1, directory, directory, directory, directory, directory,
                                      Path('/synthetic/python'), raw, probes, 10000000.0)
            finally:
                self.assertEqual(cleanup.call_count, 1)
        return result

    def test_only_two_ordered_go_commands_then_stop(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, _ = self.fixture()
            result = self.execute(Path(tmp), service, raw, probes)
            self.assertEqual([x.args[0] for x in service.send.call_args_list], [b'GO 1\n', b'GO 2\n', b'STOP\n'])
            self.assertEqual([x['elapsed_ns'] for x in result['calls']], [1_000_000_000] * 2)
            self.assertEqual(result['worker_exit_code'], 0)
            self.assertTrue((Path(tmp) / 'worker-1-observation.json').is_file())
            service.complete.assert_called_once_with(empty_tail=True)

    def test_wrong_ready_pid_stops_before_go_and_preserves_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, lines = self.fixture()
            value = C.strict_json(lines[0]); value['pid'] = 999
            service.reader.line.side_effect = [C.encode(value)]
            with self.assertRaises(ValueError): self.execute(Path(tmp), service, raw, probes)
            service.send.assert_not_called()
            self.assertTrue((Path(tmp) / 'worker-1-failure.json').is_file())
            self.assertFalse((Path(tmp) / 'worker-1-observation.json').exists())

    def test_wrong_first_response_occurrence_prevents_second_go(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, lines = self.fixture()
            value = C.strict_json(lines[1]); value['probe_id'] = 'q3-long-context'
            service.reader.line.side_effect = [lines[0], C.encode(value)]
            with self.assertRaises(ValueError): self.execute(Path(tmp), service, raw, probes)
            self.assertEqual([x.args[0] for x in service.send.call_args_list], [b'GO 1\n'])

    def test_deadline_failure_cleans_entire_service_and_never_advances(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, lines = self.fixture()
            service.reader.line.side_effect = [lines[0], S.H.NativeQualificationError('external_deadline_expired')]
            with self.assertRaises(ValueError): self.execute(Path(tmp), service, raw, probes)
            self.assertEqual(service.send.call_count, 1)
            self.assertTrue((Path(tmp) / 'worker-1-failure.json').exists())

    def test_cleanup_failure_cannot_create_success_observation(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, _ = self.fixture()
            with self.assertRaises(ValueError):
                self.execute(Path(tmp), service, raw, probes, ValueError('cleanup_failed'))
            self.assertFalse((Path(tmp) / 'worker-1-observation.json').exists())

    def test_original_failure_is_preserved_if_cleanup_also_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            service, raw, probes, lines = self.fixture()
            service.reader.line.side_effect = [lines[0], ValueError('first_failure')]
            with self.assertRaisesRegex(ValueError, 'first_failure'):
                self.execute(Path(tmp), service, raw, probes, ValueError('cleanup_failure'))

    def test_stdout_prefix_replay_and_wrong_type_rejected(self):
        service, raw, _probes, lines = self.fixture()
        ready = C.strict_json(lines[0]); binding = ready['binding']
        for key, value in (('worker_index', True), ('worker_index', 2), ('scored', True), ('pid', True)):
            bad = {**ready, key: value}
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                S.frame(C.encode(bad), ready['record_type'], binding, 1, 321)
        with self.assertRaises(ValueError): S.frame(lines[0] + b' ', ready['record_type'], binding, 1, 321)

    def test_publication_is_readable_and_does_not_copy_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); evidence = root / 'evidence'; evidence.mkdir(); destination = root / 'result'; destination.mkdir()
            S.save(evidence / 'source/.github/workflows/test.yml', b'synthetic workflow\n')
            S.save(evidence / 'receipt.json', b'{"fixture":true}\n')
            (root / 'venv').mkdir(); (root / 'venv/secret').write_text('not evidence')
            report = dict(N.STATE); S.publish(evidence, destination, report)
            self.assertTrue((destination / 'source/.github/workflows/test.yml').exists())
            self.assertFalse((destination / 'venv').exists())
            self.assertEqual((destination / 'qualification.json').stat().st_mode & 0o777, 0o644)
            self.assertEqual(len(report['evidence']), 2)


if __name__ == '__main__':
    unittest.main()
