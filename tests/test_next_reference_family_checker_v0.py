"""Independent 202-call capture checks using explicit synthetic native seams.

Source/task selection, original prerequisite ZIP, dependency reconstruction,
closed inventories and all observation checks are real. Host, installation and
tokenizer objects are synthetic; these tests do not claim native inference.
"""
from __future__ import annotations

import ast
import base64
import copy
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


M = load('tools/check_next_reference_family_capture_v0.py', '_family_checker_test_v0')
T = load('tests/test_next_reference_full_checker_v0.py', '_family_observation_doubles_v0')
C, F, N = M.C, M.F, M.N


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    path.chmod(0o644)


def generation():
    return {**F.GENERATION, 'max_new_tokens': 32,
            'synthetic_full_configuration_field': 'must-be-preserved'}


def response(occurrence, binding, ids=None):
    ids = [7, 151645] if ids is None else ids
    text = T.decoded(ids)
    return {'record_type': 'next_reference_family_response_v0', 'binding': binding,
            'worker_index': occurrence['worker_index'], 'pid': 1000 + occurrence['worker_index'],
            **{key: occurrence[key] for key in M.IDENTITY_FIELDS},
            'prompt_utf8': occurrence['messages'][1]['content'], 'parent': occurrence['parent'],
            'input_ids': T.prompt_tokens(occurrence['messages']), 'new_token_ids': ids,
            'text': text, 'text_utf8_base64': base64.b64encode(text.encode()).decode('ascii'),
            'stop_reason': 'eos' if ids and ids[-1] in (151645, 151643) else 'token_limit',
            'effective_generation_before': generation(), 'effective_generation_after': generation(),
            'scored': False}


class FamilyResponseChecks(unittest.TestCase):
    def setUp(self):
        self.task = F.load_task(ROOT)
        self.workload = F.construct_workload(ROOT)
        self.binding = {'prelaunch_sha256': 'a' * 64, 'profile_sha256': F.PROFILE_SHA256,
                        'workload_sha256': C.digest(C.encode(self.workload)), 'installation_sha256': 'b' * 64}
        self.occurrence = F.materialize(self.task, self.workload['occurrences'][0], {})

    def check_response(self, value):
        M.validate_response(value, self.occurrence, T.prompt_tokens(self.occurrence['messages']),
                            T.decoded, generation(), self.binding, 1, 1001)

    def test_both_eos_ids_and_complete_token_limit_are_accepted(self):
        for ids in ([7, 151645], [7, 151643], [7] * 32):
            with self.subTest(ids=ids):
                self.check_response(response(self.occurrence, self.binding, ids))

    def test_fields_tokens_rawtext_config_and_request_cannot_be_substituted(self):
        good = response(self.occurrence, self.binding)
        changes = [('record_type', 'next_reference_full_response_v0'), ('ordinal', True),
                   ('kind', 'family'), ('input_id', 'mp-002'), ('worker_index', True), ('pid', 1002),
                   ('repeat_index', 2), ('max_new_tokens', 256), ('scored', 0),
                   ('request_sha256', '0' * 64), ('messages_sha256', '0' * 64),
                   ('prompt_utf8', good['prompt_utf8'] + ' '), ('parent', {}),
                   ('input_ids', [151644, 99, 151645]), ('new_token_ids', [True, 151645]),
                   ('new_token_ids', [151936, 151645]), ('new_token_ids', [7]),
                   ('new_token_ids', [151645, 7]), ('new_token_ids', [7] * 33),
                   ('text_utf8_base64', ''), ('stop_reason', 'token_limit'),
                   ('effective_generation_before', F.GENERATION),
                   ('effective_generation_after', {**generation(), 'do_sample': True})]
        for key, value in changes:
            bad = copy.deepcopy(good)
            bad[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.check_response(bad)
        bad = copy.deepcopy(good)
        bad['text'] = bad['text'].strip()
        bad['text_utf8_base64'] = base64.b64encode(bad['text'].encode()).decode('ascii')
        with self.assertRaisesRegex(ValueError, 'family_independent_decoding_mismatch'):
            self.check_response(bad)

    def test_checker_has_no_worker_controller_or_worker_materializer_import(self):
        source = (ROOT / 'tools/check_next_reference_family_capture_v0.py').read_text()
        ast.parse(source)
        for forbidden in ('run_next_reference_family_subject_v0.py', 'run_next_reference_subject_v0.py',
                          'acquire_next_reference_family_v0.py', 'qualify_next_reference_native_runtime_v0.py',
                          'F.materialize(', 'F.build_worker_input('):
            self.assertNotIn(forbidden, source)


class SyntheticFamilyCapture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task = F.load_task(ROOT)
        cls.workload = F.construct_workload(ROOT)
        cls.prerequisite = F.verify_full_workload_archive(ROOT / F.FULL_ARCHIVE_PATH)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='synthetic-qwen-family-check-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.sources, self.bundle = self.root / 'source', self.root / 'bundle'
        self.venv, self.evidence = self.root / 'venv', self.root / 'evidence'
        for directory in (self.sources, self.bundle / 'source', self.venv, self.evidence):
            directory.mkdir(parents=True)
        self.rows = []
        for name in F.SOURCE_PATHS:
            path = ROOT / name
            raw = path.read_bytes() if path.is_file() else b'EXPLICIT SYNTHETIC SOURCE SNAPSHOT\n'
            self.rows.append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
            put(self.sources / name, raw)
            put(self.evidence / 'source' / name, raw)
        for name in M.PREREQUISITE_FILES:
            put(self.evidence / name, b'EXPLICIT SYNTHETIC DIAGNOSTIC\n')
        put(self.evidence / 'workload.json', C.encode(self.workload))
        put(self.evidence / 'bootstrap.json', b'[]\n')
        put(self.evidence / 'pip-report.json', b'{}\n')
        self.installation = {'record_type': 'synthetic_installation_for_family_protocol_test', 'inventory': [],
            'bootstrap_inventory_sha256': C.digest(b'[]\n'), 'pip_report_sha256': C.digest(b'{}\n')}
        put(self.evidence / 'installation.json', C.encode(self.installation))
        prep_context = {'origin': 'github_actions', 'repository': C.REPOSITORY,
            'source_commit': N.ANCHOR['source_commit'], 'workflow_sha': N.ANCHOR['source_commit'],
            'run_id': N.ANCHOR['run_id'], 'run_attempt': 1, 'workflow_path': C.WORKFLOW_PATH,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'platform_system': 'Linux', 'platform_machine': 'x86_64',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1'}
        self.preparation = {'record_type': 'next_reference_runtime_check_v0', 'check_mode': 'metadata_only',
            'preparation_sha256': N.ANCHOR['preparation_sha256'], 'selection_sha256': C.PROFILE_SHA256,
            'input_selection_sha256': C.INPUT_SHA256, 'context': prep_context, 'source_commit_bound': True,
            'full_wheel_sha256_verified': True, 'native_dependency_resolution_checked': False,
            'native_dependency_resolution': None, 'state': C.STATE}
        put(self.evidence / 'preparation-check.json', C.encode(self.preparation))
        put(self.evidence / 'full-workload-check.json', C.encode(self.prerequisite))
        self.context = {'repository': C.REPOSITORY, 'source_commit': 'a' * 40, 'workflow_sha': 'a' * 40,
            'run_id': '90000000001', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261221.1'}
        self.pre = {'record_type': 'next_reference_family_prelaunch_v0', 'context': self.context,
            'source_files': self.rows, 'preparation_anchor': F.PREPARATION_ANCHOR,
            'preparation_receipt_sha256': C.digest(C.encode(self.preparation)),
            'full_workload_anchor': F.FULL_ANCHOR,
            'full_workload_receipt_sha256': C.digest(C.encode(self.prerequisite)),
            'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(self.workload)),
            'installation_sha256': C.digest(C.encode(self.installation)),
            'environment_inventory_sha256': C.digest(C.encode([])), 'limits': F.LIMITS, 'state': F.STATE}
        self.write_prelaunch()
        for stage in ('installer', 'installcheck'):
            sandbox = T.sandbox(stage)
            put(self.evidence / (stage + '-sandbox.json'), C.encode(sandbox))
            put(self.evidence / (stage + '-cleanup.json'), C.encode(T.cleanup(sandbox['unit'])))
        self.make_workers()
        self.clock = {'record_type': 'next_reference_family_clock_v0', 'context': self.context,
            'binding': self.binding, 'start_utc': '2026-12-21T12:00:00.000000Z',
            'end_utc': '2026-12-21T12:20:00.000000Z',
            'start_monotonic_ns': 10**12 - 1, 'end_monotonic_ns': 10**12 + 700 * 10**9}
        put(self.evidence / 'acquisition-clock.json', C.encode(self.clock))
        fixture = self

        class FakeTokenizer:
            def apply_chat_template(inner, messages, **kwargs):
                fixture.assertEqual(kwargs, {'tokenize': False, 'add_generation_prompt': True, 'tools': None})
                return C.encode(messages).decode('utf-8')
            def __call__(inner, rendered, **kwargs):
                fixture.assertEqual(kwargs, {'add_special_tokens': False, 'truncation': False, 'padding': False})
                fixture.tokenize_count += 1
                ids = T.prompt_tokens(C.strict_json(rendered.encode()))
                return {'input_ids': ids, 'attention_mask': [1] * len(ids)}
            def decode(inner, ids, **kwargs):
                fixture.assertEqual(kwargs, {'skip_special_tokens': True, 'clean_up_tokenization_spaces': False})
                fixture.decode_count += 1
                return T.decoded(ids)

        class FakeGeneration:
            def __init__(inner, **kwargs):
                inner.value = {**kwargs, 'synthetic_full_configuration_field': 'must-be-preserved'}
            def to_dict(inner):
                return copy.deepcopy(inner.value)

        self.tokenize_count = self.decode_count = 0
        self.tokenizer, self.generation_class = FakeTokenizer(), FakeGeneration
        patches = [mock.patch.object(M, 'native_target', return_value=None),
            mock.patch.object(M, 'sys', SimpleNamespace(flags=SimpleNamespace(isolated=1),
                                                       prefix=str(self.venv), base_prefix='/synthetic-base')),
            mock.patch.object(M, 'frozen_owner', return_value=None),
            mock.patch.object(M, 'verify_bundle_bytes', return_value=None),
            mock.patch.object(M, 'verify_installation', return_value=self.installation),
            mock.patch.object(M, 'independent_tokenizer', return_value=(self.tokenizer, self.generation_class))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def write_prelaunch(self):
        raw = C.encode(self.pre)
        put(self.evidence / 'prelaunch.json', raw)
        self.pre_sha = C.digest(raw)
        self.binding = F.binding(raw)

    def make_workers(self):
        prior = {}
        for index in range(1, F.WORKER_COUNT + 1):
            rows = F.worker_occurrences(self.workload, index)
            tag = f'worker-{index:02d}'
            checkpoint = F.build_worker_input(self.workload, index, prior, self.binding)
            checkpoint_raw = C.encode(checkpoint)
            put(self.evidence / (tag + '-input.json'), checkpoint_raw)
            ready = {'record_type': 'next_reference_family_ready_v0', 'binding': self.binding,
                'worker_index': index, 'pid': 1000 + index, 'worker_input_sha256': C.digest(checkpoint_raw),
                'occurrence_ids': [row['occurrence_id'] for row in rows], 'runtime': M.D.EXPECTED_RUNTIME,
                'model': M.D.EXPECTED_MODEL, 'tokenizer': M.D.EXPECTED_TOKENIZER,
                'effective_generation': {'32': generation()}, 'scored': False}
            ready_raw = C.encode(ready)
            put(self.evidence / (tag + '-ready.json'), ready_raw)
            put(self.evidence / (tag + '.log'), b'EXPLICIT SYNTHETIC DIAGNOSTIC\n')
            begin = 10**12 + (index - 1) * 100 * 10**9
            ready_ns, calls = begin + 10**9, []
            for position, slot in enumerate(rows):
                materialized = F.materialize(self.task, slot, prior)
                value = response(materialized, self.binding)
                raw = C.encode(value)
                put(self.evidence / f"{tag}-call-{slot['ordinal']:03d}.json", raw)
                started = ready_ns + position * 3 * 10**9 + 1
                calls.append({'ordinal': slot['ordinal'], 'occurrence_id': slot['occurrence_id'],
                    'authorization_ns': started, 'completed_ns': started + 2 * 10**9,
                    'elapsed_ns': 2 * 10**9, 'response_sha256': C.digest(raw)})
                if slot['kind'] == 'family':
                    prior[slot['input_id']] = raw
            sandbox = T.sandbox(index=index)
            stopped = calls[-1]['completed_ns'] + 10**9
            observed = {'record_type': 'next_reference_family_worker_observation_v0',
                'binding': self.binding, 'worker_index': index, 'pid': 1000 + index, 'sandbox': sandbox,
                'started_ns': begin, 'ready_ns': ready_ns, 'stopped_ns': stopped,
                'completed_ns': stopped + 10**9, 'load_elapsed_ns': 10**9,
                'calls': calls, 'ready_sha256': C.digest(ready_raw),
                'worker_input_sha256': C.digest(checkpoint_raw), 'resources': T.resources(),
                'cleanup': T.cleanup(sandbox['unit']), 'worker_exit_code': 0, 'stdout_tail_empty': True}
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
        index = (ordinal - 1) // 30 + 1
        raw = self.change(f'worker-{index:02d}-call-{ordinal:03d}.json', mutate)
        self.change(f'worker-{index:02d}-observation.json', lambda value:
            next(row for row in value['calls'] if row['ordinal'] == ordinal).update(response_sha256=C.digest(raw)))

    def verify(self, **overrides):
        expected = {'expected_prelaunch_sha256': self.pre_sha,
                    'expected_source_sha': self.context['source_commit'], 'expected_run_id': self.context['run_id'],
                    'expected_source_inventory_sha256': C.digest(C.encode(self.rows))}
        expected.update(overrides)
        return M.verify_workload(self.sources, self.bundle / 'source', self.bundle, self.venv,
            self.evidence / 'prelaunch.json', self.evidence / 'workload.json',
            self.evidence / 'installation.json', self.evidence, **expected)

    def test_all_202_calls_24_dependencies_and_seven_lifecycles_checked(self):
        result = self.verify()
        self.assertTrue(result['capture_completed'])
        self.assertEqual((result['total_call_count'], result['family_call_count'], result['derived_call_count'],
                          result['warmup_call_count'], result['measured_call_count']), (202, 98, 24, 2, 200))
        self.assertEqual(self.tokenize_count, 202)
        self.assertEqual(self.decode_count, 202)
        self.assertEqual(len(result['workers']), 7)
        self.assertEqual([len(worker['calls']) for worker in result['workers']], [30] * 6 + [22])
        self.assertEqual(M.verify_installation.call_count, 2)
        self.assertEqual(result['clock_sha256'], C.digest(C.encode(self.clock)))
        for key, expected in F.STATE.items():
            self.assertEqual(result[key], expected)

    def test_external_source_run_inventory_and_prelaunch_anchors_required(self):
        for key, changed in (('expected_prelaunch_sha256', '0' * 64),
                             ('expected_source_sha', 'b' * 40), ('expected_run_id', '90000000002'),
                             ('expected_source_inventory_sha256', '0' * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify(**{key: changed})

    def test_coherently_rehashed_checkpoint_substitution_is_not_actual_parent(self):
        value = self.value('worker-02-input.json')
        item = value['parents'][0]
        item['response']['text'] = 'substituted but locally consistent'
        item['response']['text_utf8_base64'] = base64.b64encode(item['response']['text'].encode()).decode()
        item['response_record_sha256'] = C.digest(C.encode(item['response']))
        F.validate_worker_input(value, self.workload, 2, self.binding)
        raw = C.encode(value)
        put(self.evidence / 'worker-02-input.json', raw)
        ready_raw = self.change('worker-02-ready.json', lambda row: row.update(worker_input_sha256=C.digest(raw)))
        self.change('worker-02-observation.json', lambda row:
            row.update(worker_input_sha256=C.digest(raw), ready_sha256=C.digest(ready_raw)))
        with self.assertRaisesRegex(ValueError, 'family_checkpoint_not_actual_predecessors'):
            self.verify()

    def test_child_cannot_replace_actual_malformed_parent_with_expected_answer(self):
        def mutate(row):
            user = json.loads(row['prompt_utf8'])
            user['candidate_response'] = 'MASK:1010'
            row['prompt_utf8'] = json.dumps(user, separators=(',', ':'))
            messages = [{'role': 'system', 'content': self.task['subject']['definition']['system_instruction']},
                        {'role': 'user', 'content': row['prompt_utf8']}]
            row['messages_sha256'] = C.digest(C.encode(messages))
            row['request_sha256'] = F.request_digest({**row, 'messages': messages})
            row['input_ids'] = T.prompt_tokens(messages)
        self.change_response(43, mutate)  # mp-041 consumes cross-worker actual mp-002.
        with self.assertRaisesRegex(ValueError, 'family_response_request'):
            self.verify()

    def test_same_worker_parent_digest_and_complete_bytes_are_required(self):
        self.change_response(44, lambda row: row['parent'].update(response_record_sha256='0' * 64))
        with self.assertRaisesRegex(ValueError, 'family_response_parent'):
            self.verify()

    def test_missing_extra_reordered_or_noncanonical_records_are_rejected(self):
        missing = self.evidence / 'worker-07-call-202.json'
        original = missing.read_bytes()
        missing.unlink()
        with self.assertRaisesRegex(ValueError, 'family_evidence_missing_file'):
            self.verify()
        put(missing, original)
        for name in ('worker-01-failure.json', 'retained-old-response.json', 'family-check.json'):
            put(self.evidence / name, b'{}\n')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'family_evidence_extra_file'):
                self.verify()
            (self.evidence / name).unlink()
        path = self.evidence / 'worker-01-ready.json'
        raw = path.read_bytes()
        for changed in (raw + b' ', raw[:-2] + b',"scored":false}\n'):
            put(path, changed)
            with self.assertRaises(ValueError):
                self.verify()
        put(path, raw)
        self.change_response(31, lambda row: row.update(ordinal=30))
        with self.assertRaisesRegex(ValueError, 'family_response_request'):
            self.verify()

    def test_closed_tree_rejects_directory_symlink_hardlink_and_writable_file(self):
        extra = self.evidence / 'unexpected'
        extra.mkdir()
        with self.assertRaisesRegex(ValueError, 'family_evidence_extra_directory'):
            self.verify()
        extra.rmdir()
        path = self.evidence / 'worker-01-call-001.json'
        raw = path.read_bytes()
        path.unlink()
        path.symlink_to(self.evidence / 'worker-01-call-002.json')
        with self.assertRaisesRegex(ValueError, 'family_evidence_symlink'):
            self.verify()
        path.unlink()
        put(path, raw)
        linked = self.root / 'hardlink.json'
        os.link(path, linked)
        with self.assertRaisesRegex(ValueError, 'family_evidence_regular_single_link'):
            self.verify()
        linked.unlink()
        path.chmod(0o666)
        with self.assertRaisesRegex(ValueError, 'family_evidence_writable'):
            self.verify()

    def test_pid_unit_exit_cleanup_tail_and_resource_failure_cannot_pass(self):
        mutations = [
            (lambda row: row.update(worker_exit_code=1), 'family_worker_exit_failure'),
            (lambda row: row.update(stdout_tail_empty=False), 'family_worker_extra_stdout'),
            (lambda row: row['cleanup'].update(client_reaped=False), 'cleanup_incomplete'),
            (lambda row: row['resources']['memory_events'].update(oom_kill=1), 'memory_oom_observed'),
            (lambda row: row['resources'].update(memory_peak_bytes=F.LIMITS['memory_bytes'] + 1), 'memory_peak_bound'),
            (lambda row: row['calls'].pop(), 'family_observed_call_count'),
            (lambda row: row['calls'][0].update(response_sha256='0' * 64), 'family_response_observation_binding')]
        path = self.evidence / 'worker-01-observation.json'
        original = path.read_bytes()
        for mutate, code in mutations:
            put(path, original)
            self.change(path.name, mutate)
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, code):
                self.verify()
        put(path, original)
        self.change('worker-02-observation.json', lambda row:
                    (row.update(pid=1001), row['sandbox'].update(pid=1001)))
        with self.assertRaisesRegex(ValueError, 'family_fresh_worker_identity_reused'):
            self.verify()

    def test_call_order_load_service_deadlines_and_harness_rounding(self):
        path = self.evidence / 'worker-01-observation.json'
        original = path.read_bytes()
        mutations = [
            (lambda row: row.update(load_elapsed_ns=180 * 10**9 + 1), 'family_model_load_deadline'),
            (lambda row: row['calls'][0].update(authorization_ns=row['ready_ns']), 'family_external_call_clock'),
            (lambda row: row['calls'][1].update(authorization_ns=row['calls'][0]['completed_ns']),
             'family_external_call_clock'),
            (lambda row: row['calls'][0].update(elapsed_ns=120 * 10**9 + 1), 'family_external_call_deadline'),
            (lambda row: row.update(stopped_ns=row['started_ns'] + 901 * 10**9,
                                   completed_ns=row['started_ns'] + 902 * 10**9), 'family_worker_service_deadline')]
        for mutate, code in mutations:
            put(path, original)
            self.change(path.name, mutate)
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, code):
                self.verify()
        put(path, original)
        self.change(path.name, lambda row:
            (row['sandbox'].update(capture_runtime_seconds=899),
             row['sandbox']['properties'].update(RuntimeMaxUSec='899s')))
        self.assertTrue(self.verify()['capture_completed'])
        self.change(path.name, lambda row: row['sandbox']['properties'].update(RuntimeMaxUSec='900s'))
        with self.assertRaisesRegex(ValueError, 'service_runtime_limit'):
            self.verify()

    def test_root_clock_context_utc_and_full_monotonic_span_are_required(self):
        path = self.evidence / 'acquisition-clock.json'
        original = path.read_bytes()
        mutations = [lambda row: row.update(start_utc='2026-12-21T12:00:00'),
                     lambda row: row.update(start_utc='2026-99-21T12:00:00Z'),
                     lambda row: row.update(end_utc='2026-12-20T12:00:00Z'),
                     lambda row: row.update(start_monotonic_ns=True),
                     lambda row: row.update(start_monotonic_ns=10**12 + 1),
                     lambda row: row.update(end_monotonic_ns=10**12 + 1),
                     lambda row: row.update(end_monotonic_ns=10**12 + 10801 * 10**9),
                     lambda row: row['binding'].update(prelaunch_sha256='0' * 64),
                     lambda row: row['context'].update(run_id='90000000002')]
        for mutate in mutations:
            put(path, original)
            self.change(path.name, mutate)
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                self.verify()

    def test_root_clock_strictly_surrounds_worker_start_and_final_cleanup(self):
        path = self.evidence / 'acquisition-clock.json'
        first_started = self.value('worker-01-observation.json')['started_ns']
        last_completed = self.value('worker-07-observation.json')['completed_ns']
        for field, endpoint in (('start_monotonic_ns', first_started),
                                ('end_monotonic_ns', last_completed)):
            clock = copy.deepcopy(self.clock)
            clock[field] = endpoint
            put(path, C.encode(clock))
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'family_clock_monotonic_span'):
                self.verify()
        clock = {**self.clock, 'start_monotonic_ns': first_started - 1,
                 'end_monotonic_ns': last_completed + 1}
        put(path, C.encode(clock))
        self.assertTrue(self.verify()['capture_completed'])

    def test_source_and_installation_bytes_rechecked_after_native_tokenizer(self):
        for directory in (self.sources, self.evidence / 'source'):
            path = directory / self.rows[0]['path']
            original = path.read_bytes()
            def mutate(_bundle):
                put(path, original + b' altered during tokenizer check')
                return self.tokenizer, self.generation_class
            with mock.patch.object(M, 'independent_tokenizer', side_effect=mutate), \
                    self.subTest(directory=directory), self.assertRaisesRegex(ValueError, 'family_source_bytes'):
                self.verify()
            put(path, original)
        altered = copy.deepcopy(self.installation)
        altered['inventory'] = [{'path': 'injected.py', 'sha256': '0' * 64, 'size': 1, 'mode': 0o644}]
        with mock.patch.object(M, 'verify_installation', side_effect=[self.installation, altered]), \
                self.assertRaisesRegex(ValueError, 'family_installation_changed_during_check'):
            self.verify()

    def test_prerequisite_preparation_installation_and_installer_cleanup_are_bound(self):
        for name, mutate, code in (
            ('full-workload-check.json', lambda row: row.update(native_execution_repeated=True),
             'family_full_workload_receipt_binding'),
            ('preparation-check.json', lambda row: row.update(check_mode='native_dependency_resolution'),
             'preparation_receipt_external_binding'),
            ('installation.json', lambda row: row.update(inventory=[{}]), 'family_prelaunch_installation_binding'),
            ('installer-cleanup.json', lambda row: row.update(client_reaped=False), 'cleanup_incomplete')):
            path = self.evidence / name
            raw = path.read_bytes()
            self.change(name, mutate)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, code):
                self.verify()
            put(path, raw)


if __name__ == '__main__':
    unittest.main()
