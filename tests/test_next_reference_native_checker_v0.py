#!/usr/bin/env python3
"""Adversarial Qwen checker regressions with synthetic files and protocol frames.

No model, selected wheel, systemd service, or native qualification is executed.
Only selected_inputs and fixture ownership are replaced for tiny wheel tests;
production CLIs provide no corresponding fixture mode or selectable model.
"""
from __future__ import annotations

import base64
import copy
import csv
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('_next_native_checker_test_v0',
                                             ROOT / 'tools/check_next_reference_native_runtime_v0.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
C = M.C
N = M.N


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data); path.chmod(0o644)


def sandbox(stage='captureworker', index=1):
    seconds = {'installer': 480, 'installcheck': 300, 'decodecheck': 180, 'captureworker': 900}[stage]
    result = {
        'stage': stage, 'unit': 'pulse-q2-' + str(index) * 24 + '-' + stage + '.service',
        'pid': 100 + index, 'host_netns': 'net:[1]', 'child_netns': 'net:[2]',
        'uid': 65534, 'no_new_privs': True, 'capabilities': '0000000000000000',
        'ipv4_blocked': True, 'ipv6_blocked': True, 'memory_max': '4294967296',
        'memory_swap_max': '0', 'pids_max': '64', 'cpu_max': '100000 100000',
        'properties': {'PrivateNetwork': 'yes', 'NoNewPrivileges': 'yes', 'ProtectSystem': 'strict',
                       'ProtectHome': 'yes', 'KillMode': 'control-group', 'SendSIGKILL': 'yes',
                       'User': '65534', 'Group': '65534', 'CapabilityBoundingSet': '',
                       'RestrictAddressFamilies': 'AF_UNIX', 'RuntimeMaxUSec': str(seconds) + 's'},
        'run_mount': {
            'host_namespace': 'mnt:[1]', 'child_namespace': 'mnt:[2]',
            'host_mountinfo': '10 1 0:20 / /run rw,nosuid,nodev - tmpfs tmpfs rw\n',
            'child_mountinfo': '20 1 0:30 / /run rw,nosuid,nodev,noexec - tmpfs tmpfs rw,size=16384k\n',
            'mount_stats': {'/run': {'device': '0:30', 'inode': 1, 'uid': 0, 'gid': 0, 'mode': 0o40755}},
        },
    }
    if stage == 'captureworker':
        result['capture_runtime_seconds'] = seconds
    return result


def resource_record():
    return {'memory_peak_bytes': 3 * 1024**3,
            'memory_events': {'low': 0, 'high': 0, 'max': 0, 'oom': 0, 'oom_kill': 0, 'oom_group_kill': 0},
            'cpu_stat': {'usage_usec': 2000, 'user_usec': 1500, 'system_usec': 500,
                         'nr_periods': 2, 'nr_throttled': 1, 'throttled_usec': 100}}


def observation(index, ready, responses, probes):
    sb = sandbox(index=index)
    return {'record_type': 'next_reference_native_worker_observation_v0', 'worker_index': index,
            'sandbox': sb, 'load_elapsed_ns': 1000000000, 'ready_sha256': C.digest(ready),
            'calls': [{'probe_id': probe['probe_id'], 'authorization_ns': 10**12 + order * 10**10,
                       'completed_ns': 10**12 + order * 10**10 + 2 * 10**9, 'elapsed_ns': 2 * 10**9,
                       'response_sha256': C.digest(raw)}
                      for order, (probe, raw) in enumerate(zip(probes, responses))],
            'resources': resource_record(),
            'cleanup': {'unit': sb['unit'],
                        'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive', 'ControlGroup': ''},
                        'cgroup_empty_or_removed': True, 'client_reaped': True},
            'worker_exit_code': 0}


class CgroupResourceChecks(unittest.TestCase):
    """Synthetic resource receipts preserve kernel keys and mandatory limits."""

    def test_kernel_dotted_cpu_counter_is_accepted_without_dropping_it(self):
        for count in (0, 17):
            with self.subTest(count=count):
                value = resource_record()
                value['cpu_stat']['core_sched.force_idle_usec'] = count
                original = copy.deepcopy(value)
                M.validate_resources(value)
                self.assertEqual(value, original)

    def test_malformed_counter_names_and_values_are_rejected(self):
        for key in ('', '.force_idle_usec', 'core_sched.', 'core_sched..force_idle_usec',
                    'core-sched.force_idle_usec', 'Core_sched.force_idle_usec',
                    'core_sched/force_idle_usec', '1counter', 1):
            value = resource_record(); value['cpu_stat'][key] = 0
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'cgroup_counter_shape'):
                M.validate_resources(value)
        for count in (-1, True, 1.0, '0', None):
            value = resource_record(); value['cpu_stat']['core_sched.force_idle_usec'] = count
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, 'cgroup_counter_shape'):
                M.validate_resources(value)

    def test_every_mandatory_counter_remains_required(self):
        for field, code in (('memory_events', 'memory_counter_missing'), ('cpu_stat', 'cpu_counter_missing')):
            for key in resource_record()[field]:
                value = resource_record(); del value[field][key]
                with self.subTest(field=field, key=key), self.assertRaisesRegex(ValueError, code):
                    M.validate_resources(value)

    def test_oom_cpu_usage_and_peak_limits_remain_enforced(self):
        for key in ('oom', 'oom_kill', 'oom_group_kill'):
            value = resource_record(); value['memory_events'][key] = 1
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'memory_oom_observed'):
                M.validate_resources(value)
        value = resource_record(); value['cpu_stat']['usage_usec'] = 0
        with self.assertRaisesRegex(ValueError, 'cpu_usage_missing'): M.validate_resources(value)
        for peak in (0, True, N.LIMITS['memory_bytes'] + 1):
            value = resource_record(); value['memory_peak_bytes'] = peak
            with self.subTest(peak=peak), self.assertRaisesRegex(ValueError, 'memory_peak_bound'):
                M.validate_resources(value)

    def test_counter_count_remains_bounded(self):
        for field in ('memory_events', 'cpu_stat'):
            value = resource_record(); value[field] = {}
            with self.subTest(field=field, count=0), self.assertRaisesRegex(ValueError, 'cgroup_counter_shape'):
                M.validate_resources(value)
            value = resource_record()
            for i in range(65 - len(value[field])):
                value[field]['counter_' + chr(97 + i // 26) + chr(97 + i % 26)] = 0
            with self.subTest(field=field, count=65), self.assertRaisesRegex(ValueError, 'cgroup_counter_shape'):
                M.validate_resources(value)


class InstallationFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='synthetic-qwen-installed-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.venv = self.root / 'venv'; self.bundle = self.root / 'bundle'
        self.venv.mkdir(); self.bundle.mkdir()
        self.dist = 'fixturepkg-1.0.dist-info'
        self.files = {
            'fixturepkg/__init__.py': b'# synthetic wheel payload\nVALUE = 1\n',
            self.dist + '/METADATA': b'Metadata-Version: 2.1\nName: fixturepkg\nVersion: 1.0\n',
            self.dist + '/WHEEL': b'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n',
            self.dist + '/entry_points.txt': b'[console_scripts]\nfixture = fixturepkg:main\n',
        }
        self.wheel = self.bundle / 'wheelhouse/fixturepkg-1.0-py3-none-any.whl'
        self.make_wheel()
        for path, data in self.files.items():
            put(self.venv / M.SITE / path, data)
        put(self.venv / M.SITE / self.dist / 'INSTALLER', b'pip\n')
        put(self.venv / M.SITE / self.dist / 'REQUESTED', b'')
        put(self.venv / 'bin/fixture', b'#!/synthetic/venv/python\n# generated, never executed\n')
        put(self.venv / 'bin/python', b'SYNTHETIC BOOTSTRAP INTERPRETER\n')
        put(self.venv / 'pyvenv.cfg', b'include-system-site-packages = false\n')
        bootstrap = []
        for path in ('bin/python', 'pyvenv.cfg'):
            raw = (self.venv / path).read_bytes()
            bootstrap.append({'path': path, 'size': len(raw), 'sha256': C.digest(raw), 'mode': 0o644})
        self.bootstrap = self.root / 'bootstrap.json'; put(self.bootstrap, C.encode(bootstrap))
        self.report = self.root / 'pip-report.json'
        self.report_value = {'version': '1', 'install': [{
            'metadata': {'name': 'fixturepkg', 'version': '1.0'}, 'is_yanked': False,
            'download_info': {'url': self.wheel.as_uri(), 'archive_info': {'hashes': {'sha256': self.row['sha256']}}},
        }]}
        put(self.report, C.encode(self.report_value))
        self.record = self.venv / M.SITE / self.dist / 'RECORD'
        self.rehash_record()
        self.selection_patch = mock.patch.object(M, 'selected_inputs', return_value=({}, [self.row], {}))
        self.selection_patch.start(); self.addCleanup(self.selection_patch.stop)
        # CI executes synthetic fixtures as an unprivileged user. Only ownership
        # is simulated; all path, write-mode, hardlink, byte and RECORD checks run.
        self.owner_patch = mock.patch.object(M, 'frozen_owner', return_value=None)
        self.owner_patch.start(); self.addCleanup(self.owner_patch.stop)

    def make_wheel(self, extra=None):
        self.wheel.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(self.wheel, 'w') as archive:
            for name, data in self.files.items(): archive.writestr(name, data)
            archive.writestr(self.dist + '/RECORD', '')
            if extra is not None: archive.writestr(extra, b'EXTRA SYNTHETIC MEMBER')
        raw = self.wheel.read_bytes()
        self.row = {'name': 'fixturepkg', 'version': '1.0', 'path': 'wheelhouse/' + self.wheel.name,
                    'size_bytes': len(raw), 'sha256': C.digest(raw)}

    def rehash_record(self, extra=None):
        files = [self.venv / M.SITE / path for path in self.files]
        files += [self.venv / M.SITE / self.dist / suffix for suffix in ('INSTALLER', 'REQUESTED')]
        files += [self.venv / 'bin/fixture']
        if extra: files.append(extra)
        output = io.StringIO(); writer = csv.writer(output, lineterminator='\n')
        for path in files:
            raw = path.read_bytes()
            writer.writerow([os.path.relpath(path, self.venv / M.SITE),
                             'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b'=').decode(),
                             str(len(raw))])
        writer.writerow([self.dist + '/RECORD', '', ''])
        put(self.record, output.getvalue().encode())

    def verify(self, **kwargs):
        return M.verify_installation(self.venv, self.bundle, self.bootstrap, self.report, **kwargs)

    def test_exact_payload_and_generated_metadata_are_accepted(self):
        result = self.verify(expected_bootstrap_sha256=C.digest(self.bootstrap.read_bytes()),
                             expected_pip_report_sha256=C.digest(self.report.read_bytes()))
        self.assertEqual(result['distributions'], {'fixturepkg': {'version': '1.0',
                         'metadata': M.SITE + self.dist + '/METADATA'}})
        self.assertEqual(result['wheel_payload_file_count'], 4)
        self.assertFalse(result['production_gate_eligible'])

    def test_rehashed_installed_payload_is_rejected(self):
        put(self.venv / M.SITE / 'fixturepkg/__init__.py', b'REPLACED\n')
        self.rehash_record()
        with self.assertRaisesRegex(ValueError, 'installed_payload_mismatch'): self.verify()

    def test_rehashed_added_importable_file_is_rejected(self):
        extra = self.venv / M.SITE / 'injected.py'; put(extra, b'EXTRA\n')
        self.rehash_record(extra)
        with self.assertRaisesRegex(ValueError, 'unowned_installed_file'): self.verify()

    def test_missing_original_payload_is_rejected(self):
        (self.venv / M.SITE / 'fixturepkg/__init__.py').unlink()
        with self.assertRaisesRegex(ValueError, 'installed_payload_mismatch'): self.verify()

    def test_changed_bootstrap_is_rejected(self):
        put(self.venv / 'bin/python', b'REPLACED INTERPRETER\n')
        with self.assertRaisesRegex(ValueError, 'bootstrap_runtime_changed'): self.verify()

    def test_hash_anchors_are_external(self):
        for key in ('expected_bootstrap_sha256', 'expected_pip_report_sha256'):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'external_binding'):
                self.verify(**{key: '0' * 64})

    def test_report_closure_and_remote_url_rejected(self):
        for mutate in (lambda r: r['install'].append(copy.deepcopy(r['install'][0])),
                       lambda r: r['install'][0]['metadata'].update(version='2.0'),
                       lambda r: r['install'][0]['download_info'].update(url='https://invalid/wheel'),
                       lambda r: r['install'][0].update(is_yanked=True)):
            value = copy.deepcopy(self.report_value); mutate(value); put(self.report, C.encode(value))
            with self.subTest(value=value), self.assertRaises(ValueError): self.verify()

    def test_changed_wheel_bytes_rejected(self):
        with self.wheel.open('ab') as stream: stream.write(b'extra')
        with self.assertRaises(ValueError): self.verify()

    def test_unfrozen_writable_payload_rejected(self):
        (self.venv / M.SITE / 'fixturepkg/__init__.py').chmod(0o666)
        with self.assertRaisesRegex(ValueError, 'environment_file_writable'): self.verify()

    def test_unfrozen_writable_environment_root_rejected(self):
        self.venv.chmod(0o777)
        with self.assertRaisesRegex(ValueError, 'environment_root_writable'): self.verify()

    def test_linked_payloads_rejected(self):
        path = self.venv / M.SITE / 'fixturepkg/__init__.py'
        raw = path.read_bytes(); outside = self.root / 'outside'; put(outside, raw)
        for link in ('symlink', 'hardlink'):
            path.unlink()
            if link == 'symlink': path.symlink_to(outside)
            else: os.link(outside, path)
            with self.subTest(link=link), self.assertRaises(ValueError): self.verify()
        path.unlink(); put(path, raw)

    def test_missing_record_rejected(self):
        self.record.unlink()
        with self.assertRaisesRegex(ValueError, 'installed_record_missing'): self.verify()

    def test_incomplete_duplicate_or_escape_record_rejected(self):
        original = self.record.read_bytes()
        for raw in (b'\n'.join(original.split(b'\n')[1:]),
                    original + original.split(b'\n')[0] + b'\n',
                    original + b'../../../../../../escape,,\n'):
            put(self.record, raw)
            with self.subTest(record=raw), self.assertRaises(ValueError): self.verify()

    def test_missing_launcher_rejected(self):
        (self.venv / 'bin/fixture').unlink()
        with self.assertRaisesRegex(ValueError, 'entrypoint_launcher_missing'): self.verify()


class CheckerProtocol(unittest.TestCase):
    def setUp(self):
        self.probes = N.construct_probes(ROOT)['probes']
        self.binding = {key: str(i) * 64 for i, key in enumerate(
            ('prelaunch_sha256', 'profile_sha256', 'probes_sha256', 'installation_sha256'), 1)}
        self.generations = {p['probe_id']: {**N.GENERATION, 'max_new_tokens': p['max_new_tokens'],
                                           'synthetic_full_config_marker': True} for p in self.probes}
        self.ready = {'record_type': 'next_reference_native_ready_v0', 'binding': self.binding,
                      'worker_index': 1, 'pid': 101, 'runtime': M.EXPECTED_RUNTIME,
                      'model': M.EXPECTED_MODEL, 'tokenizer': M.EXPECTED_TOKENIZER,
                      'effective_generation': self.generations, 'scored': False}
        self.text = '  exact continuation\n'

    def response(self, probe=None, ids=None):
        probe = probe or self.probes[0]
        return {'record_type': 'next_reference_native_probe_response_v0', 'binding': self.binding,
                'worker_index': 1, 'pid': 101, 'probe_id': probe['probe_id'], 'input_id': probe['input_id'],
                'max_new_tokens': probe['max_new_tokens'], 'input_ids': [151644, 12, 151645],
                'new_token_ids': ids if ids is not None else [7, 151645], 'text': self.text,
                'text_utf8_base64': base64.b64encode(self.text.encode()).decode(), 'stop_reason': 'eos',
                'effective_generation_before': self.generations[probe['probe_id']],
                'effective_generation_after': self.generations[probe['probe_id']], 'scored': False}

    def validate(self, value, probe=None):
        probe = probe or self.probes[0]
        M.validate_response(value, probe, [151644, 12, 151645], lambda _ids: self.text,
                            self.generations[probe['probe_id']], self.binding, 1, 101)

    def test_complete_response_preserves_whitespace_and_either_eos(self):
        for stop in (151645, 151643): self.validate(self.response(ids=[7, stop]))
        M.validate_ready(self.ready, self.binding, 1, 101, self.generations)

    def test_full_token_budget_stop_is_explicit(self):
        for probe in self.probes:
            value = self.response(probe, [7] * probe['max_new_tokens']); value['stop_reason'] = 'token_limit'
            self.validate(value, probe)

    def test_response_adversarial_mutations(self):
        changes = [
            ('input_ids', [151644, 13, 151645]), ('new_token_ids', [True, 151645]),
            ('new_token_ids', [-1, 151645]), ('new_token_ids', [151936, 151645]),
            ('new_token_ids', [151645, 7]), ('new_token_ids', [151645, 151643]),
            ('new_token_ids', [7]), ('new_token_ids', [7] * 33), ('new_token_ids', []),
            ('stop_reason', 'token_limit'), ('text', self.text.strip()),
            ('text_utf8_base64', ''), ('scored', 0), ('worker_index', True),
            ('worker_index', 2), ('pid', 102), ('input_id', 'q2fx-002'),
            ('max_new_tokens', True), ('binding', {**self.binding, 'prelaunch_sha256': '0' * 64}),
        ]
        for key, changed in changes:
            value = copy.deepcopy(self.response()); value[key] = changed
            with self.subTest(key=key, changed=changed), self.assertRaises(ValueError): self.validate(value)

    def test_reencoded_trimmed_text_is_rejected_by_independent_decode(self):
        value = self.response(); value['text'] = self.text.strip()
        value['text_utf8_base64'] = base64.b64encode(value['text'].encode()).decode()
        with self.assertRaisesRegex(ValueError, 'independent_decoding_mismatch'): self.validate(value)

    def test_full_generation_config_drift_rejected(self):
        for phase in ('effective_generation_before', 'effective_generation_after'):
            for key, changed in (('do_sample', True), ('disable_compile', False), ('top_p', 0.9),
                                 ('bos_token_id', None), ('eos_token_id', [151645])):
                value = copy.deepcopy(self.response()); value[phase][key] = changed
                with self.subTest(phase=phase, key=key), self.assertRaises(ValueError): self.validate(value)

    def test_ready_runtime_and_model_false_claims_rejected(self):
        for group, key, changed in (('runtime', 'compile', True), ('runtime', 'dtype', 'bfloat16'),
                                    ('runtime', 'intraop_threads', True), ('model', 'vocab_size', 49152),
                                    ('model', 'tied_embeddings', False), ('tokenizer', 'bos_token_id', 151643)):
            value = copy.deepcopy(self.ready); value[group][key] = changed
            with self.subTest(group=group, key=key), self.assertRaises(ValueError):
                M.validate_ready(value, self.binding, 1, 101, self.generations)

    def test_all_selected_sandbox_stages_and_closed_cleanup_pass(self):
        for stage in ('installer', 'installcheck', 'decodecheck', 'captureworker'):
            M.verify_sandbox_observation(sandbox(stage), stage)
        ready_raw = C.encode(self.ready)
        responses = [C.encode(self.response(p)) for p in self.probes]
        value = observation(1, ready_raw, responses, self.probes)
        self.assertEqual(M.validate_worker_observation(value, 1, ready_raw, responses, self.probes), 101)

    def test_sandbox_cannot_be_weakened_or_self_declared(self):
        mutations = [('uid', 0), ('no_new_privs', 1), ('ipv4_blocked', False), ('memory_max', 'max'),
                     ('memory_swap_max', '1'), ('pids_max', '65'), ('cpu_max', '200000 100000'),
                     ('host_netns', 'net:[2]'), ('capture_runtime_seconds', 901), ('pid', True)]
        for key, changed in mutations:
            value = sandbox(); value[key] = changed
            with self.subTest(key=key), self.assertRaises(ValueError): M.verify_sandbox_observation(value, 'captureworker')
        for props in ({'RuntimeMaxUSec': 'infinity'}, {'PrivateNetwork': 'no'}, {'ProtectSystem': 'full'}):
            value = sandbox(); value['properties'].update(props)
            with self.subTest(props=props), self.assertRaises(ValueError): M.verify_sandbox_observation(value, 'captureworker')

    def test_real_mount_parser_rejects_replaced_host_run(self):
        value = sandbox()
        value['run_mount']['child_mountinfo'] = value['run_mount']['host_mountinfo']
        with self.assertRaises(ValueError): M.verify_sandbox_observation(value, 'captureworker')

    def test_observation_deadlines_digest_order_cleanup_and_oom_rejected(self):
        ready_raw = C.encode(self.ready); responses = [C.encode(self.response(p)) for p in self.probes]
        mutations = [lambda v: v.update(load_elapsed_ns=181 * 10**9),
                     lambda v: v.update(worker_exit_code=True),
                     lambda v: v.update(ready_sha256='0' * 64),
                     lambda v: v['calls'].reverse(),
                     lambda v: v['calls'][0].update(elapsed_ns=121 * 10**9),
                     lambda v: v['calls'][0].update(elapsed_ns=True),
                     lambda v: v['calls'][1].update(authorization_ns=1),
                     lambda v: v['calls'][0].update(response_sha256='0' * 64),
                     lambda v: v['resources'].update(memory_peak_bytes=4294967297),
                     lambda v: v['resources']['memory_events'].update(oom_kill=1),
                     lambda v: v['cleanup'].update(client_reaped=False),
                     lambda v: v['cleanup']['properties'].update(ActiveState='active')]
        for mutate in mutations:
            value = observation(1, ready_raw, responses, self.probes); mutate(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                M.validate_worker_observation(value, 1, ready_raw, responses, self.probes)

    def test_source_roster_or_external_anchor_cannot_be_dropped(self):
        with self.assertRaisesRegex(ValueError, 'native_source_roster'):
            M.check_source_snapshot(ROOT, [], '0' * 64)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'preparation.json'; path.write_bytes(b'{}\n')
            with self.assertRaisesRegex(ValueError, 'installation_preparation_not_fixed'):
                M.selected_inputs(Path(folder))

    def test_noncanonical_or_duplicate_key_record_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'record.json'
            for raw in (b'{"a":1,"a":2}\n', b'{ "a" : 1 }\n', b'{"a":NaN}\n'):
                path.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError): M.record(path)

    def test_frozen_owner_check_and_float_duration_fail_closed(self):
        M.frozen_owner(SimpleNamespace(st_uid=0, st_gid=0))
        for uid, gid in ((1, 0), (0, 1), (65534, 65534)):
            with self.subTest(uid=uid, gid=gid), self.assertRaises(ValueError):
                M.frozen_owner(SimpleNamespace(st_uid=uid, st_gid=gid))
        for value in ('1.5s', 'infinity', '', True, '900'):
            with self.subTest(value=value), self.assertRaises(ValueError): M.duration_microseconds(value)

    def test_unprivileged_environment_root_owner_rejected_before_traversal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            original_lstat = Path.lstat
            def changed_root_owner(path, *args, **kwargs):
                result = original_lstat(path, *args, **kwargs)
                if path == root:
                    return SimpleNamespace(st_mode=result.st_mode, st_uid=65534, st_gid=65534)
                return result
            with mock.patch.object(Path, 'lstat', changed_root_owner):
                with self.assertRaisesRegex(ValueError, 'environment_not_frozen'):
                    M.tree_inventory(root)


class SyntheticNativeIntegration(unittest.TestCase):
    """Exercise the whole native receipt path while substituting only execution.

    The native host, installed environment and tokenizer are deliberate doubles;
    schema, external bindings, each frame, native observations and final claims
    pass through the production validators.
    """
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='synthetic-qwen-native-check-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.sources = self.root / 'source'
        self.bundle = self.root / 'bundle'; self.venv = self.root / 'venv'; self.evidence = self.root / 'evidence'
        for path in (self.sources, self.bundle / 'source', self.venv, self.evidence):
            path.mkdir(parents=True)
        self.probe_set = N.construct_probes(ROOT)
        self.probes = self.probe_set['probes']; self.text = ' synthetic decoded continuation\n'
        put(self.evidence / 'probes.json', C.encode(self.probe_set))
        put(self.evidence / 'bootstrap.json', b'[]\n'); put(self.evidence / 'pip-report.json', b'{}\n')
        self.installation = {'record_type': 'synthetic_installation_for_protocol_test', 'inventory': [],
            'bootstrap_inventory_sha256': C.digest(b'[]\n'), 'pip_report_sha256': C.digest(b'{}\n')}
        put(self.evidence / 'installation.json', C.encode(self.installation))
        original_context = {'origin': 'github_actions', 'repository': C.REPOSITORY,
            'source_commit': N.ANCHOR['source_commit'], 'workflow_sha': N.ANCHOR['source_commit'],
            'run_id': N.ANCHOR['run_id'], 'run_attempt': 1, 'workflow_path': C.WORKFLOW_PATH,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'platform_system': 'Linux', 'platform_machine': 'x86_64',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1'}
        self.preparation_receipt = {'record_type': 'next_reference_runtime_check_v0',
            'check_mode': 'metadata_only', 'preparation_sha256': N.ANCHOR['preparation_sha256'],
            'selection_sha256': C.PROFILE_SHA256, 'input_selection_sha256': C.INPUT_SHA256,
            'context': original_context, 'source_commit_bound': True,
            'full_wheel_sha256_verified': True, 'native_dependency_resolution_checked': False,
            'native_dependency_resolution': None, 'state': C.STATE}
        put(self.evidence / 'preparation-check.json', C.encode(self.preparation_receipt))
        self.rows = [{'path': path, 'size_bytes': 1, 'sha256': C.digest(b'x')} for path in N.SOURCE_PATHS]
        for row in self.rows: put(self.sources / row['path'], b'x')
        self.context = {'repository': C.REPOSITORY, 'source_commit': 'a' * 40, 'workflow_sha': 'a' * 40,
            'run_id': '90000000001', 'run_attempt': '1', 'workflow_path': N.WORKFLOW_PATH,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1'}
        self.pre = {'record_type': 'next_reference_native_prelaunch_v0', 'context': self.context,
            'source_files': self.rows, 'preparation_anchor': N.ANCHOR,
            'preparation_receipt_sha256': C.digest(C.encode(self.preparation_receipt)),
            'profile_sha256': N.PROFILE_SHA256, 'probes_sha256': C.digest(C.encode(self.probe_set)),
            'installation_sha256': C.digest(C.encode(self.installation)),
            'environment_inventory_sha256': C.digest(C.encode([])), 'limits': N.LIMITS, 'state': N.STATE}
        put(self.evidence / 'prelaunch.json', C.encode(self.pre))
        self.pre_sha = C.digest(C.encode(self.pre))
        self.binding = {'prelaunch_sha256': self.pre_sha,
                        **{k: self.pre[k] for k in ('profile_sha256', 'probes_sha256', 'installation_sha256')}}
        self.generations = {p['probe_id']: {**N.GENERATION, 'max_new_tokens': p['max_new_tokens']}
                            for p in self.probes}
        for stage in ('installer', 'installcheck'):
            observed = sandbox(stage)
            put(self.evidence / (stage + '-sandbox.json'), C.encode(observed))
            put(self.evidence / (stage + '-cleanup.json'), C.encode({
                'unit': observed['unit'], 'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive', 'ControlGroup': ''},
                'cgroup_empty_or_removed': True, 'client_reaped': True}))
        for index in (1, 2): self.make_worker(index)
        fake_tokenizer = SimpleNamespace(
            apply_chat_template=lambda *_args, **_kwargs: 'SYNTHETIC PROMPT',
            decode=lambda _ids, **_kwargs: self.text)
        class FakeTokenizer:
            apply_chat_template = staticmethod(fake_tokenizer.apply_chat_template)
            decode = staticmethod(fake_tokenizer.decode)
            def __call__(self, _prompt, **_kwargs): return {'input_ids': [151644, 12, 151645]}
        class FakeGeneration:
            def __init__(self, **kwargs): self.value = kwargs
            def to_dict(self): return copy.deepcopy(self.value)
        patches = [mock.patch.object(M, 'native_target', return_value=None),
                   mock.patch.object(M, 'sys', SimpleNamespace(flags=SimpleNamespace(isolated=1),
                       prefix=str(self.venv), base_prefix='/synthetic-base')),
                   mock.patch.object(N, 'load_profile', return_value=N.PROFILE),
                   mock.patch.object(M, 'verify_bundle_bytes', return_value=None),
                   mock.patch.object(N, 'construct_probes', return_value=self.probe_set),
                   mock.patch.object(M, 'verify_installation', return_value=self.installation),
                   mock.patch.object(M, 'independent_tokenizer', return_value=(FakeTokenizer(), FakeGeneration))]
        for patch in patches: patch.start(); self.addCleanup(patch.stop)

    def make_worker(self, index, changed_tokens=False, reused_pid=False):
        pid = 101 if reused_pid else 100 + index
        ready = {'record_type': 'next_reference_native_ready_v0', 'binding': self.binding,
                 'worker_index': index, 'pid': pid, 'runtime': M.EXPECTED_RUNTIME, 'model': M.EXPECTED_MODEL,
                 'tokenizer': M.EXPECTED_TOKENIZER, 'effective_generation': self.generations, 'scored': False}
        ready_raw = C.encode(ready); put(self.evidence / f'worker-{index}-ready.json', ready_raw)
        raws = []
        for number, probe in enumerate(self.probes, 1):
            response = {'record_type': 'next_reference_native_probe_response_v0', 'binding': self.binding,
                'worker_index': index, 'pid': pid, 'probe_id': probe['probe_id'], 'input_id': probe['input_id'],
                'max_new_tokens': probe['max_new_tokens'], 'input_ids': [151644, 12, 151645],
                'new_token_ids': [8 if changed_tokens else 7, 151645], 'text': self.text,
                'text_utf8_base64': base64.b64encode(self.text.encode()).decode(), 'stop_reason': 'eos',
                'effective_generation_before': self.generations[probe['probe_id']],
                'effective_generation_after': self.generations[probe['probe_id']], 'scored': False}
            raw = C.encode(response); raws.append(raw)
            put(self.evidence / f'worker-{index}-response-{number}.json', raw)
        observed = observation(index, ready_raw, raws, self.probes)
        observed['sandbox']['pid'] = pid
        put(self.evidence / f'worker-{index}-observation.json', C.encode(observed))

    def verify(self, **overrides):
        args = {'expected_prelaunch_sha256': self.pre_sha, 'expected_source_sha': self.context['source_commit'],
                'expected_run_id': self.context['run_id'], 'expected_source_inventory_sha256': C.digest(C.encode(self.rows))}
        args.update(overrides)
        return M.verify_probes(self.sources, self.bundle / 'source', self.bundle, self.venv,
            self.evidence / 'prelaunch.json', self.evidence / 'probes.json', self.evidence / 'installation.json',
            self.evidence, **args)

    def test_whole_synthetic_protocol_checks_four_unscored_responses(self):
        result = self.verify()
        self.assertTrue(result['native_runtime_qualified'])
        self.assertTrue(result['observed_repeatability'])
        self.assertEqual(result['unscored_call_count'], 4)
        self.assertEqual(result['scored_call_count'], 0)
        for key, value in N.STATE.items(): self.assertEqual(result[key], value)

    def test_repeatability_is_observation_and_never_promotes_capture(self):
        self.make_worker(2, changed_tokens=True)
        result = self.verify()
        self.assertFalse(result['observed_repeatability'])
        self.assertFalse(result['full_workload_qualified'])
        self.assertFalse(result['capture_authorized'])

    def test_reused_process_or_missing_second_response_rejected(self):
        self.make_worker(2, reused_pid=True)
        with self.assertRaisesRegex(ValueError, 'fresh_worker_identity_reused'): self.verify()
        self.make_worker(2)
        (self.evidence / 'worker-2-response-2.json').unlink()
        with self.assertRaises(OSError): self.verify()

    def test_external_context_and_source_digests_are_required(self):
        for name, value in (('expected_prelaunch_sha256', '0' * 64), ('expected_source_sha', 'b' * 40),
                            ('expected_run_id', '90000000002'), ('expected_source_inventory_sha256', '0' * 64)):
            with self.subTest(name=name), self.assertRaises(ValueError): self.verify(**{name: value})

    def test_changed_source_and_preparation_receipts_rejected(self):
        path = self.sources / self.rows[0]['path']; put(path, b'y')
        with self.assertRaisesRegex(ValueError, 'native_source_bytes'): self.verify()
        put(path, b'x')
        changed = copy.deepcopy(self.preparation_receipt); changed['state']['capture_authorized'] = True
        # A digest recomputed beside the changed report cannot replace the
        # external prelaunch digest selected before worker execution.
        put(self.evidence / 'preparation-check.json', C.encode(changed))
        with self.assertRaisesRegex(ValueError, 'preparation_receipt_external_binding'): self.verify()

    def test_installer_cleanup_must_be_observed(self):
        path = self.evidence / 'installer-cleanup.json'
        value = C.strict_json(path.read_bytes()); value['client_reaped'] = False; put(path, C.encode(value))
        with self.assertRaisesRegex(ValueError, 'cleanup_incomplete'): self.verify()


if __name__ == '__main__':
    unittest.main()
