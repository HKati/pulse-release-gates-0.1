#!/usr/bin/env python3
"""Synthetic full-protocol regressions; no model, wheels, network or systemd.

The host, installation and tokenizer are explicit test doubles. The complete
real 354-call source constructor, preserved qualification ZIP, closed evidence
tree, external bindings, every frame and every observation use real validators.
Production exposes no switch to replace those native execution boundaries.
"""
from __future__ import annotations

import ast
import base64
import copy
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('_next_full_checker_test_v0',
                                             ROOT / 'tools/check_next_reference_full_workload_v0.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
C = M.C
F = M.F
N = M.N


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    path.chmod(0o644)


def sandbox(stage='captureworker', index=1):
    seconds = {'installer': 480, 'installcheck': 300, 'decodecheck': 180, 'captureworker': 900}[stage]
    return {'stage': stage, 'unit': f'pulse-q2-{index:024x}-{stage}.service',
            'pid': 1000 + index, 'host_netns': 'net:[1]', 'child_netns': 'net:[2]',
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
            }, **({'capture_runtime_seconds': seconds} if stage == 'captureworker' else {})}


def cleanup(unit):
    return {'unit': unit, 'properties': {'LoadState': 'not-found', 'ActiveState': 'inactive',
                                       'ControlGroup': ''},
            'cgroup_empty_or_removed': True, 'client_reaped': True}


def resources():
    return {'memory_peak_bytes': 3 * 1024**3,
            'memory_events': {'low': 0, 'high': 0, 'max': 0, 'oom': 0, 'oom_kill': 0, 'oom_group_kill': 0},
            'cpu_stat': {'usage_usec': 2000, 'user_usec': 1500, 'system_usec': 500,
                         'nr_periods': 2, 'nr_throttled': 1, 'throttled_usec': 100,
                         'core_sched.force_idle_usec': 0}}


def prompt_tokens(messages):
    return [151644, 100 + int(C.digest(C.encode(messages))[:6], 16) % 100000, 151645]


def decoded(ids):
    return '  ' + ''.join(chr(945 + token % 23) for token in ids if token not in (151645, 151643)) + '\n'


def full_generation(occurrence):
    return {**N.GENERATION, 'max_new_tokens': occurrence['max_new_tokens'],
            'synthetic_full_configuration_field': 'must-be-preserved'}


class ResponseAndObservationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workload = F.construct_workload(ROOT)

    def setUp(self):
        self.occurrences = self.workload['occurrences'][:30]
        self.occurrence = self.occurrences[0]
        self.binding = {key: str(i) * 64 for i, key in enumerate(
            ('prelaunch_sha256', 'profile_sha256', 'workload_sha256', 'installation_sha256'), 1)}

    def response(self, occurrence=None, ids=None):
        occurrence = occurrence or self.occurrence
        ids = ids if ids is not None else [7, 151645]
        text = decoded(ids)
        return {'record_type': 'next_reference_full_response_v0', 'binding': self.binding,
                'worker_index': occurrence['worker_index'], 'pid': 1000 + occurrence['worker_index'],
                **{key: occurrence[key] for key in ('ordinal', 'occurrence_id', 'input_id', 'component',
                    'repeat_index', 'request_sha256', 'messages_sha256', 'max_new_tokens')},
                'input_ids': prompt_tokens(occurrence['messages']), 'new_token_ids': ids,
                'text': text, 'text_utf8_base64': base64.b64encode(text.encode()).decode('ascii'),
                'stop_reason': 'eos' if ids and ids[-1] in (151645, 151643) else 'token_limit',
                'effective_generation_before': full_generation(occurrence),
                'effective_generation_after': full_generation(occurrence), 'scored': False}

    def validate(self, value, occurrence=None):
        occurrence = occurrence or self.occurrence
        M.validate_response(value, occurrence, prompt_tokens(occurrence['messages']), decoded,
                            full_generation(occurrence), self.binding, occurrence['worker_index'],
                            1000 + occurrence['worker_index'])

    def test_complete_text_bytes_either_eos_and_full_budget(self):
        for eos in (151645, 151643):
            self.validate(self.response(ids=[7, eos]))
        for occurrence in (self.occurrence, self.workload['occurrences'][150]):
            self.validate(self.response(occurrence, [7] * occurrence['max_new_tokens']), occurrence)

    def test_response_identity_types_old_response_and_config_drift_rejected(self):
        mutations = [
            ('record_type', 'next_reference_native_probe_response_v0'), ('ordinal', True),
            ('ordinal', 2), ('occurrence_id', self.occurrences[1]['occurrence_id']),
            ('input_id', 'q2fx-002'), ('component', 'q3_grounded_response'), ('repeat_index', 2),
            ('request_sha256', '0' * 64), ('messages_sha256', '0' * 64), ('max_new_tokens', True),
            ('worker_index', True), ('worker_index', 2), ('pid', 1002), ('scored', 0),
            ('binding', {**self.binding, 'prelaunch_sha256': '0' * 64}),
            ('binding', {**self.binding, 'workload_sha256': '0' * 64}),
            ('input_ids', [151644, 12, 151645]), ('new_token_ids', [True, 151645]),
            ('new_token_ids', [-1, 151645]), ('new_token_ids', [151936, 151645]),
            ('new_token_ids', []), ('new_token_ids', [7]), ('new_token_ids', [7] * 33),
            ('new_token_ids', [151645, 7]), ('new_token_ids', [151645, 151643]),
            ('stop_reason', 'token_limit'), ('text_utf8_base64', ''),
            ('effective_generation_before', N.GENERATION),
            ('effective_generation_after', {**full_generation(self.occurrence), 'do_sample': True}),
        ]
        for key, value in mutations:
            changed = copy.deepcopy(self.response())
            changed[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.validate(changed)
        changed = self.response()
        changed['unexpected'] = True
        with self.assertRaisesRegex(ValueError, 'full_response_fields'):
            self.validate(changed)

    def test_reencoded_trimmed_or_substituted_text_is_not_accepted(self):
        changed = self.response()
        changed['text'] = changed['text'].strip()
        changed['text_utf8_base64'] = base64.b64encode(changed['text'].encode()).decode('ascii')
        with self.assertRaisesRegex(ValueError, 'full_independent_decoding_mismatch'):
            self.validate(changed)

    def test_ready_exact_membership_model_runtime_and_complete_config(self):
        generations = {row['occurrence_id']: full_generation(row) for row in self.occurrences}
        ready = {'record_type': 'next_reference_full_ready_v0', 'binding': self.binding,
                 'worker_index': 1, 'pid': 1001, 'occurrence_ids': [r['occurrence_id'] for r in self.occurrences],
                 'runtime': M.D.EXPECTED_RUNTIME, 'model': M.D.EXPECTED_MODEL,
                 'tokenizer': M.D.EXPECTED_TOKENIZER, 'effective_generation': generations, 'scored': False}
        M.validate_ready(ready, self.binding, 1, 1001, self.occurrences, generations)
        mutations = [('occurrence_ids', ready['occurrence_ids'][1:]),
                     ('occurrence_ids', list(reversed(ready['occurrence_ids']))),
                     ('runtime', {**M.D.EXPECTED_RUNTIME, 'dtype': 'float16'}),
                     ('model', {**M.D.EXPECTED_MODEL, 'parameter_count': 1}),
                     ('tokenizer', {**M.D.EXPECTED_TOKENIZER, 'chat_template_sha256': '0' * 64}),
                     ('effective_generation', {}), ('scored', True)]
        for key, value in mutations:
            changed = copy.deepcopy(ready)
            changed[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                M.validate_ready(changed, self.binding, 1, 1001, self.occurrences, generations)

    def test_checker_import_graph_has_no_worker_or_supervisor_import(self):
        source = (ROOT / 'tools/check_next_reference_full_workload_v0.py').read_text()
        ast.parse(source)
        for name in ('run_next_reference_full_subject_v0.py', 'run_next_reference_subject_v0.py',
                     'execute_next_reference_full_workload_v0.py', 'qualify_next_reference_native_runtime_v0.py'):
            self.assertNotIn(name, source)


class SyntheticFullIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.selected = F.construct_workload(ROOT)
        cls.qualification = F.verify_qualification_archive(ROOT / F.QUALIFICATION_ARCHIVE_PATH)
        cls.selected_source_bytes = {path: (ROOT / path).read_bytes()
                                     for path in C.load_selection(ROOT)['source_paths']}
        cls.archive = (ROOT / F.QUALIFICATION_ARCHIVE_PATH).read_bytes()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='synthetic-qwen-full-check-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sources = self.root / 'source'
        self.bundle = self.root / 'bundle'
        self.venv = self.root / 'venv'
        self.evidence = self.root / 'evidence'
        for path in (self.sources, self.bundle / 'source', self.venv, self.evidence):
            path.mkdir(parents=True)
        for path, raw in self.selected_source_bytes.items():
            put(self.bundle / 'source' / path, raw)
        self.workload = copy.deepcopy(self.selected)
        put(self.evidence / 'workload.json', C.encode(self.workload))
        for name in M.PREREQUISITE_FILES:
            if not (self.evidence / name).exists():
                put(self.evidence / name, b'SYNTHETIC DIAGNOSTIC\n')
        put(self.evidence / 'bootstrap.json', b'[]\n')
        put(self.evidence / 'pip-report.json', b'{}\n')
        self.installation = {'record_type': 'synthetic_installation_for_full_protocol_test', 'inventory': [],
                             'bootstrap_inventory_sha256': C.digest(b'[]\n'),
                             'pip_report_sha256': C.digest(b'{}\n')}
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
        put(self.evidence / 'qualification-check.json', C.encode(self.qualification))
        self.rows = []
        for path in F.SOURCE_PATHS:
            raw = (F.PROFILE_BYTES if path == F.PROFILE_PATH else self.archive
                   if path == F.QUALIFICATION_ARCHIVE_PATH else b'SYNTHETIC SOURCE SNAPSHOT\n')
            self.rows.append({'path': path, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
            put(self.sources / path, raw)
            put(self.evidence / 'source' / path, raw)
        self.context = {'repository': C.REPOSITORY, 'source_commit': 'a' * 40, 'workflow_sha': 'a' * 40,
            'run_id': '90000000001', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1'}
        self.pre = {'record_type': 'next_reference_full_prelaunch_v0', 'context': self.context,
            'source_files': self.rows, 'preparation_anchor': F.PREPARATION_ANCHOR,
            'preparation_receipt_sha256': C.digest(C.encode(self.preparation_receipt)),
            'qualification_anchor': F.QUALIFICATION_ANCHOR,
            'qualification_receipt_sha256': C.digest(C.encode(self.qualification)),
            'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(self.workload)),
            'installation_sha256': C.digest(C.encode(self.installation)),
            'environment_inventory_sha256': C.digest(C.encode([])), 'limits': F.LIMITS, 'state': F.STATE}
        self.write_prelaunch()
        for stage in ('installer', 'installcheck'):
            observed = sandbox(stage)
            put(self.evidence / (stage + '-sandbox.json'), C.encode(observed))
            put(self.evidence / (stage + '-cleanup.json'), C.encode(cleanup(observed['unit'])))
        for index in range(1, F.WORKER_COUNT + 1):
            self.make_worker(index)
        fixture = self

        class FakeTokenizer:
            def apply_chat_template(self, messages, **kwargs):
                fixture.assertEqual(kwargs, {'tokenize': False, 'add_generation_prompt': True, 'tools': None})
                return C.encode(messages).decode('utf-8')
            def __call__(self, rendered, **kwargs):
                fixture.assertEqual(kwargs, {'add_special_tokens': False, 'truncation': False, 'padding': False})
                fixture.tokenize_count += 1
                return {'input_ids': prompt_tokens(C.strict_json(rendered.encode('utf-8')))}
            def decode(self, ids, **kwargs):
                fixture.assertEqual(kwargs, {'skip_special_tokens': True, 'clean_up_tokenization_spaces': False})
                fixture.decode_count += 1
                return decoded(ids)

        class FakeGeneration:
            def __init__(self, **kwargs):
                self.value = {**kwargs, 'synthetic_full_configuration_field': 'must-be-preserved'}
            def to_dict(self):
                return copy.deepcopy(self.value)

        self.tokenize_count = 0
        self.decode_count = 0
        self.fake_tokenizer = FakeTokenizer()
        self.fake_generation = FakeGeneration
        patches = [mock.patch.object(M, 'native_target', return_value=None),
                   mock.patch.object(M, 'sys', SimpleNamespace(flags=SimpleNamespace(isolated=1),
                       prefix=str(self.venv), base_prefix='/synthetic-base')),
                   mock.patch.object(M, 'frozen_owner', return_value=None),
                   mock.patch.object(M, 'verify_bundle_bytes', return_value=None),
                   mock.patch.object(M, 'verify_installation', return_value=self.installation),
                   mock.patch.object(M, 'independent_tokenizer',
                                     return_value=(self.fake_tokenizer, self.fake_generation))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def write_prelaunch(self):
        raw = C.encode(self.pre)
        put(self.evidence / 'prelaunch.json', raw)
        self.pre_sha = C.digest(raw)
        self.binding = F.binding(raw)

    def make_worker(self, index, changed_ordinal=None):
        rows = [row for row in self.workload['occurrences'] if row['worker_index'] == index]
        tag = f'worker-{index:02d}'
        pid = 1000 + index
        ready = {'record_type': 'next_reference_full_ready_v0', 'binding': self.binding,
                 'worker_index': index, 'pid': pid, 'occurrence_ids': [row['occurrence_id'] for row in rows],
                 'runtime': M.D.EXPECTED_RUNTIME, 'model': M.D.EXPECTED_MODEL,
                 'tokenizer': M.D.EXPECTED_TOKENIZER,
                 'effective_generation': {row['occurrence_id']: full_generation(row) for row in rows},
                 'scored': False}
        ready_raw = C.encode(ready)
        put(self.evidence / (tag + '-ready.json'), ready_raw)
        put(self.evidence / (tag + '.log'), b'SYNTHETIC WORKER DIAGNOSTIC\n')
        begin = 10**12 + (index - 1) * 100 * 10**9
        ready_ns = begin + 10**9
        calls = []
        for local_index, occurrence in enumerate(rows):
            ids = [8 if occurrence['ordinal'] == changed_ordinal else 7, 151645]
            text = decoded(ids)
            response = {'record_type': 'next_reference_full_response_v0', 'binding': self.binding,
                'worker_index': index, 'pid': pid,
                **{key: occurrence[key] for key in ('ordinal', 'occurrence_id', 'input_id', 'component',
                    'repeat_index', 'request_sha256', 'messages_sha256', 'max_new_tokens')},
                'input_ids': prompt_tokens(occurrence['messages']), 'new_token_ids': ids, 'text': text,
                'text_utf8_base64': base64.b64encode(text.encode()).decode('ascii'), 'stop_reason': 'eos',
                'effective_generation_before': full_generation(occurrence),
                'effective_generation_after': full_generation(occurrence), 'scored': False}
            raw = C.encode(response)
            put(self.evidence / f"{tag}-call-{occurrence['ordinal']:03d}.json", raw)
            start = ready_ns + local_index * 3 * 10**9 + 1
            calls.append({'ordinal': occurrence['ordinal'], 'occurrence_id': occurrence['occurrence_id'],
                          'authorization_ns': start, 'completed_ns': start + 2 * 10**9,
                          'elapsed_ns': 2 * 10**9, 'response_sha256': C.digest(raw)})
        sb = sandbox(index=index)
        stopped = calls[-1]['completed_ns'] + 10**9
        observed = {'record_type': 'next_reference_full_worker_observation_v0', 'binding': self.binding,
            'worker_index': index, 'pid': pid, 'sandbox': sb, 'started_ns': begin, 'ready_ns': ready_ns,
            'stopped_ns': stopped, 'completed_ns': stopped + 10**9, 'load_elapsed_ns': 10**9,
            'calls': calls, 'ready_sha256': C.digest(ready_raw), 'resources': resources(),
            'cleanup': cleanup(sb['unit']), 'worker_exit_code': 0, 'stdout_tail_empty': True}
        put(self.evidence / (tag + '-observation.json'), C.encode(observed))

    def value(self, name):
        return C.strict_json((self.evidence / name).read_bytes())

    def change(self, name, mutate):
        value = self.value(name)
        mutate(value)
        raw = C.encode(value)
        put(self.evidence / name, raw)
        return raw

    def change_response(self, ordinal, mutate):
        occurrence = self.workload['occurrences'][ordinal - 1]
        index = occurrence['worker_index']
        raw = self.change(f'worker-{index:02d}-call-{ordinal:03d}.json', mutate)
        self.change(f'worker-{index:02d}-observation.json', lambda value:
            next(row for row in value['calls'] if row['ordinal'] == ordinal).update(response_sha256=C.digest(raw)))

    def verify(self, **overrides):
        args = {'expected_prelaunch_sha256': self.pre_sha,
                'expected_source_sha': self.context['source_commit'], 'expected_run_id': self.context['run_id'],
                'expected_source_inventory_sha256': C.digest(C.encode(self.rows))}
        args.update(overrides)
        return M.verify_workload(self.sources, self.bundle / 'source', self.bundle, self.venv,
            self.evidence / 'prelaunch.json', self.evidence / 'workload.json',
            self.evidence / 'installation.json', self.evidence, **args)

    def test_all_354_calls_and_real_prerequisite_check_without_metric_authority(self):
        result = self.verify()
        self.assertTrue(result['full_workload_completed'])
        self.assertEqual((result['fresh_worker_count'], result['unscored_call_count'], result['scored_call_count']),
                         (22, 354, 0))
        self.assertEqual((result['q2_unique_input_count'], result['q2_call_count'], result['q3_call_count']),
                         (50, 150, 204))
        self.assertEqual(self.tokenize_count, 254)
        self.assertEqual(self.decode_count, 354)
        self.assertTrue(result['observed_q2_repeatability'])
        self.assertEqual(len(result['q2_repeatability']), 50)
        self.assertEqual(len(result['workers']), 22)
        self.assertEqual(sum(len(row['calls']) for row in result['workers']), 354)
        self.assertEqual(M.verify_installation.call_count, 2)
        self.assertIn('Q3P2-098-L', [row['input_id'] for row in self.workload['occurrences']])
        for key, value in F.STATE.items():
            self.assertEqual(result[key], value)

    def test_q2_disagreement_remains_visible_and_does_not_change_success_or_authority(self):
        self.make_worker(1, changed_ordinal=2)
        result = self.verify()
        self.assertTrue(result['full_workload_completed'])
        self.assertFalse(result['observed_q2_repeatability'])
        self.assertFalse(result['q2_repeatability'][0]['observed_agreement'])
        self.assertEqual(sum(not row['observed_agreement'] for row in result['q2_repeatability']), 1)
        self.assertFalse(result['capture_authorized'])
        self.assertFalse(result['production_gate_eligible'])
        self.assertIsNone(result['metric_result'])

    def test_external_run_source_prelaunch_and_inventory_anchors_required(self):
        for key, value in (('expected_prelaunch_sha256', '0' * 64),
                           ('expected_source_sha', 'b' * 40), ('expected_run_id', '90000000002'),
                           ('expected_source_inventory_sha256', '0' * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify(**{key: value})

    def test_missing_098_l_cannot_be_accepted_as_203_q3(self):
        occurrence = next(row for row in self.workload['occurrences'] if row['input_id'] == 'Q3P2-098-L')
        (self.evidence / f"worker-{occurrence['worker_index']:02d}-call-{occurrence['ordinal']:03d}.json").unlink()
        with self.assertRaisesRegex(ValueError, 'full_evidence_missing_file'):
            self.verify()

    def test_short_duplicated_or_reordered_workload_fails_even_with_recomputed_prelaunch(self):
        original = copy.deepcopy(self.workload)
        mutations = [lambda rows: rows.pop(), lambda rows: rows.__setitem__(1, copy.deepcopy(rows[0])),
                     lambda rows: rows.__setitem__(slice(0, 3), [rows[1], rows[0], rows[2]]),
                     lambda rows: rows.__setitem__(slice(150, 152), [rows[151], rows[150]])]
        for mutate in mutations:
            self.workload = copy.deepcopy(original)
            mutate(self.workload['occurrences'])
            raw = C.encode(self.workload)
            put(self.evidence / 'workload.json', raw)
            self.pre['workload_sha256'] = C.digest(raw)
            self.write_prelaunch()
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                self.verify()

    def test_independent_reconstruction_rejects_rehashed_changed_prompt(self):
        value = copy.deepcopy(self.workload)
        row = value['occurrences'][150]
        row['messages'][1]['content'] += '\nSUBSTITUTED QUESTION'
        row['messages_sha256'] = C.digest(C.encode(row['messages']))
        row['request_sha256'] = F.request_digest(row)
        F.validate_workload(value)
        raw = C.encode(value)
        put(self.evidence / 'workload.json', raw)
        self.pre['workload_sha256'] = C.digest(raw)
        self.write_prelaunch()
        with self.assertRaisesRegex(ValueError, 'full_independent_workload_reconstruction'):
            self.verify()

    def test_final_partial_response_wrong_membership_or_old_probe_rejected(self):
        for ordinal, mutate, code in (
            (354, lambda row: row.update(new_token_ids=[7], stop_reason='token_limit'), 'full_incomplete_generation'),
            (2, lambda row: row.update(occurrence_id=self.workload['occurrences'][0]['occurrence_id']), 'full_response_request'),
            (151, lambda row: row.update(record_type='next_reference_native_probe_response_v0'), 'full_response_occurrence')):
            index = self.workload['occurrences'][ordinal - 1]['worker_index']
            self.make_worker(index)
            self.change_response(ordinal, mutate)
            with self.subTest(ordinal=ordinal), self.assertRaisesRegex(ValueError, code):
                self.verify()
            self.make_worker(index)

    def test_duplicate_pid_or_unit_across_workers_rejected(self):
        name = 'worker-02-observation.json'
        self.change(name, lambda row: (row.update(pid=1001), row['sandbox'].update(pid=1001)))
        with self.assertRaisesRegex(ValueError, 'full_fresh_worker_identity_reused'):
            self.verify()
        self.make_worker(2)
        unit = self.value('worker-01-observation.json')['sandbox']['unit']
        self.change(name, lambda row: (row['sandbox'].update(unit=unit), row['cleanup'].update(unit=unit)))
        with self.assertRaisesRegex(ValueError, 'full_fresh_worker_identity_reused'):
            self.verify()

    def test_extra_frame_failure_record_directory_and_alias_are_rejected(self):
        for name in ('worker-01-call-000.json', 'worker-01-failure.json', 'old-response.json'):
            path = self.evidence / name
            put(path, b'{}\n')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'full_evidence_extra_file'):
                self.verify()
            path.unlink()
        extra = self.evidence / 'unexpected'
        extra.mkdir()
        with self.assertRaisesRegex(ValueError, 'full_evidence_extra_directory'):
            self.verify()
        extra.rmdir()
        path = self.evidence / 'worker-01-call-001.json'
        raw = path.read_bytes()
        path.unlink()
        path.symlink_to(self.evidence / 'worker-01-call-002.json')
        with self.assertRaisesRegex(ValueError, 'full_evidence_symlink'):
            self.verify()
        path.unlink()
        put(path, raw)
        linked = self.root / 'hardlink.json'
        os.link(path, linked)
        with self.assertRaisesRegex(ValueError, 'full_evidence_regular_single_link'):
            self.verify()

    def test_noncanonical_record_and_duplicate_json_key_rejected(self):
        path = self.evidence / 'worker-01-ready.json'
        original = path.read_bytes()
        for raw in (original + b' ', original[:-2] + b',"scored":false}\n'):
            put(path, raw)
            with self.subTest(raw=raw[-30:]), self.assertRaises(ValueError):
                self.verify()

    def test_early_exit_tail_cleanup_oom_and_bounds_stop_acceptance(self):
        mutations = [
            (lambda row: row.update(worker_exit_code=1), 'full_worker_exit_failure'),
            (lambda row: row.update(stdout_tail_empty=False), 'full_worker_extra_stdout'),
            (lambda row: row['cleanup'].update(client_reaped=False), 'cleanup_incomplete'),
            (lambda row: row['cleanup'].update(cgroup_empty_or_removed=False), 'cleanup_incomplete'),
            (lambda row: row['resources']['memory_events'].update(oom_kill=1), 'memory_oom_observed'),
            (lambda row: row['resources'].update(memory_peak_bytes=F.LIMITS['memory_bytes'] + 1), 'memory_peak_bound'),
            (lambda row: row['calls'].pop(), 'full_observed_call_count'),
            (lambda row: row['calls'][1].update(ordinal=1), 'full_observed_call_order'),
            (lambda row: row['calls'][0].update(response_sha256='0' * 64), 'full_response_observation_binding'),
        ]
        for mutate, code in mutations:
            self.make_worker(1)
            self.change('worker-01-observation.json', mutate)
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, code):
                self.verify()

    def test_monotonic_load_call_service_cleanup_and_global_windows_enforced(self):
        mutations = [
            (lambda row: row.update(load_elapsed_ns=180 * 10**9 + 1), 'full_model_load_deadline'),
            (lambda row: row['calls'][0].update(authorization_ns=row['ready_ns']), 'full_external_call_clock'),
            (lambda row: row['calls'][1].update(authorization_ns=row['calls'][0]['completed_ns']),
             'full_external_call_clock'),
            (lambda row: row['calls'][-1].update(elapsed_ns=120 * 10**9 + 1), 'full_external_call_deadline'),
            (lambda row: row.update(stopped_ns=row['started_ns'] + 901 * 10**9,
                                   completed_ns=row['started_ns'] + 902 * 10**9), 'full_worker_service_deadline'),
            (lambda row: row.update(completed_ns=row['stopped_ns'] - 1), 'full_worker_clock'),
        ]
        for mutate, code in mutations:
            self.make_worker(1)
            self.change('worker-01-observation.json', mutate)
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, code):
                self.verify()
        self.make_worker(1)
        first = self.value('worker-01-observation.json')
        second = self.value('worker-02-observation.json')
        delta = second['started_ns'] - first['completed_ns'] + 1
        self.shift_worker_clock(2, -delta)
        with self.assertRaisesRegex(ValueError, 'full_workers_overlap_or_reorder'):
            self.verify()
        self.make_worker(2)
        self.shift_worker_clock(22, 18000 * 10**9)
        with self.assertRaisesRegex(ValueError, 'full_workload_span_deadline'):
            self.verify()

    def test_service_harness_rounding_down_is_accepted_without_widening_bound(self):
        def limits(seconds, property_seconds):
            self.change('worker-01-observation.json', lambda row:
                (row['sandbox'].update(capture_runtime_seconds=seconds),
                 row['sandbox']['properties'].update(RuntimeMaxUSec=f'{property_seconds}s')))
        limits(899, 899)
        self.assertTrue(self.verify()['full_workload_completed'])
        for seconds, property_seconds in ((901, 901), (899, 900)):
            limits(seconds, property_seconds)
            with self.subTest(seconds=seconds, property_seconds=property_seconds), \
                    self.assertRaisesRegex(ValueError, 'service_runtime_limit'):
                self.verify()

    def shift_worker_clock(self, index, delta):
        def mutate(row):
            for key in ('started_ns', 'ready_ns', 'stopped_ns', 'completed_ns'):
                row[key] += delta
            for call in row['calls']:
                call['authorization_ns'] += delta
                call['completed_ns'] += delta
        self.change(f'worker-{index:02d}-observation.json', mutate)

    def test_source_and_preserved_source_copy_rechecked_after_tokenizer(self):
        for root in (self.sources, self.evidence / 'source'):
            path = root / self.rows[0]['path']
            original = path.read_bytes()
            def changed(_bundle):
                put(path, original + b'CHANGED DURING TOKENIZER\n')
                return self.fake_tokenizer, self.fake_generation
            with mock.patch.object(M, 'independent_tokenizer', side_effect=changed), \
                    self.subTest(root=root), self.assertRaisesRegex(ValueError, 'full_source_bytes'):
                self.verify()
            put(path, original)

    def test_installation_receipt_rechecked_after_tokenizer(self):
        changed = copy.deepcopy(self.installation)
        changed['inventory'] = [{'path': 'injected.py', 'sha256': '0' * 64, 'size': 1, 'mode': 0o644}]
        with mock.patch.object(M, 'verify_installation', side_effect=[self.installation, changed]), \
                self.assertRaisesRegex(ValueError, 'full_installation_changed_during_check'):
            self.verify()

    def test_changed_qualification_preparation_and_installation_receipts_rejected(self):
        for name, mutate, code in (
            ('qualification-check.json', lambda row: row.update(native_execution_repeated=True),
             'full_qualification_receipt_binding'),
            ('preparation-check.json', lambda row: row.update(check_mode='native_dependency_resolution'),
             'preparation_receipt_external_binding'),
            ('installation.json', lambda row: row.update(inventory=[{}]), 'full_prelaunch_installation_binding')):
            path = self.evidence / name
            raw = path.read_bytes()
            self.change(name, mutate)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, code):
                self.verify()
            put(path, raw)

    def test_installer_cleanup_and_independent_prompt_tokens_remain_required(self):
        self.change('installer-cleanup.json', lambda row: row.update(client_reaped=False))
        with self.assertRaisesRegex(ValueError, 'cleanup_incomplete'):
            self.verify()
        put(self.evidence / 'installer-cleanup.json', C.encode(cleanup(sandbox('installer')['unit'])))
        self.change_response(151, lambda row: row.update(input_ids=[151644, 12, 151645]))
        with self.assertRaisesRegex(ValueError, 'full_input_tokens_changed'):
            self.verify()


if __name__ == '__main__':
    unittest.main()
