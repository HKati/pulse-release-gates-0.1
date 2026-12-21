"""Synthetic family worker protocol and dependency tests; no native inference."""
from __future__ import annotations

import base64
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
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


M = load('tools/run_next_reference_family_subject_v0.py', '_family_worker_test_v0')
T = load('tests/test_next_reference_native_worker_v0.py', '_family_worker_runtime_doubles_v0')
F, C = M.F, M.C
WORKLOAD = F.construct_workload(ROOT)
TASK = F.load_task(ROOT)
BINDING = {'prelaunch_sha256': 'a' * 64, 'profile_sha256': F.PROFILE_SHA256,
           'workload_sha256': C.digest(C.encode(WORKLOAD)), 'installation_sha256': 'b' * 64}


def commands(index, stop=b'STOP\n'):
    return b''.join(('GO ' + str(row['ordinal']) + '\n').encode('ascii')
                    for row in F.worker_occurrences(WORKLOAD, index)) + stop


class FamilyWorkerProtocolTests(unittest.TestCase):
    def setUp(self):
        self.runtime_objects()
        for patch in (mock.patch.object(M.B, 'TOKENIZER_TEMPLATE_SHA256',
                                        C.digest(self.tokenizer.chat_template.encode())),
                      mock.patch.object(M.B.platform, 'python_version', return_value='3.11.16')):
            patch.start()
            self.addCleanup(patch.stop)

    def runtime_objects(self):
        self.model, self.tokenizer, self.torch = T.Qwen2ForCausalLM(), T.Qwen2TokenizerFast(), T.SyntheticTorch()
        self.runtime = (self.model, self.tokenizer, self.torch,
                        SimpleNamespace(__version__='4.57.6'), T.SyntheticGenerationConfig)
        T.SyntheticGenerationConfig.instances = []

    def serve(self, index=1, prior=None, raw_commands=None, emit=None, checkpoint=None,
              workload=None, binding=None):
        chosen = WORKLOAD if workload is None else workload
        selected_binding = BINDING if binding is None else binding
        if checkpoint is None:
            checkpoint = F.build_worker_input(chosen, index, prior or {}, selected_binding)
        frames = []
        M.serve(chosen, selected_binding, index, TASK, checkpoint, self.runtime,
                io.BytesIO(commands(index) if raw_commands is None else raw_commands), emit or frames.append)
        return frames

    def prefix(self, count, text='  entire\n"actual"\\response 🥦\t'):
        prior, frames = {}, []
        for index in range(1, count + 1):
            self.runtime_objects()
            self.tokenizer.text = text
            captured = self.serve(index, prior)
            frames.extend(captured)
            for value in captured[1:]:
                if value['kind'] == 'family':
                    prior[value['input_id']] = C.encode(value)
        return prior, frames

    def test_all_202_fresh_calls_keep_fixed_seven_worker_order_and_new_config(self):
        prior, ordinals, derived = {}, [], []
        for index in range(1, 8):
            self.runtime_objects()
            with mock.patch.object(M.os, 'getpid', return_value=1000 + index):
                frames = self.serve(index, prior)
            selected = F.worker_occurrences(WORKLOAD, index)
            self.assertEqual(len(frames), len(selected) + 1)
            self.assertEqual(frames[0]['record_type'], 'next_reference_family_ready_v0')
            self.assertEqual(frames[0]['occurrence_ids'], [row['occurrence_id'] for row in selected])
            self.assertEqual(set(frames[0]['effective_generation']), {'32'})
            self.assertEqual(self.torch.seeds, [1729] * len(selected))
            self.assertEqual(len({id(call['input_ids']) for call in self.model.calls}), len(selected))
            self.assertEqual(len({id(call['generation_config']) for call in self.model.calls}), len(selected))
            for row, slot in zip(frames[1:], selected):
                self.assertEqual(row['binding'], BINDING)
                self.assertEqual(row['pid'], 1000 + index)
                self.assertFalse(row['scored'])
                self.assertEqual(row['effective_generation_before'], frames[0]['effective_generation']['32'])
                self.assertEqual(row['effective_generation_before'], row['effective_generation_after'])
                self.assertEqual(row['text'], '  teljes szöveg\n\t')
                self.assertEqual(base64.b64decode(row['text_utf8_base64']), row['text'].encode())
                self.assertEqual(row['new_token_ids'], [88, 151645])
                self.assertEqual(row['stop_reason'], 'eos')
                for key in ('ordinal', 'occurrence_id', 'input_id', 'component', 'kind', 'repeat_index'):
                    self.assertEqual(row[key], slot[key])
                ordinals.append(row['ordinal'])
                if row['parent'] is not None:
                    derived.append(row)
                if row['kind'] == 'family':
                    prior[row['input_id']] = C.encode(row)
        self.assertEqual(ordinals, list(range(1, 203)))
        self.assertEqual(list(prior), TASK['cases']['execution_order'])
        self.assertEqual(len(derived), 24)

    def test_cross_worker_and_same_worker_parents_preserve_full_actual_text(self):
        for text in ('', 'INVALID\n', '  malformed "mask"\\\n🥦\t'):
            with self.subTest(text=text):
                prior, _frames = self.prefix(1, text)
                self.runtime_objects()
                self.tokenizer.text = 'same-worker parent\n'
                result = self.serve(2, prior)
                by_id = {row['input_id']: row for row in result[1:]}
                cross, local = by_id['mp-041'], by_id['mp-042']
                self.assertEqual(json.loads(cross['prompt_utf8'])['candidate_response'], text)
                self.assertEqual(cross['parent']['response_record_sha256'], C.digest(prior['mp-002']))
                self.assertEqual(cross['parent']['response_utf8_sha256'], C.digest(text.encode()))
                actual_local = C.encode(by_id['mp-040'])
                self.assertEqual(json.loads(local['prompt_utf8'])['candidate_response'], 'same-worker parent\n')
                self.assertEqual(local['parent']['response_record_sha256'], C.digest(actual_local))
                self.assertEqual(local['parent']['response_utf8_sha256'], C.digest(b'same-worker parent\n'))

    def test_warmups_are_not_used_as_family_predecessors(self):
        self.model.after_generate = lambda: setattr(self.tokenizer, 'text', 'actual-' + str(len(self.model.calls)))
        initial = self.serve()
        prior = {row['input_id']: C.encode(row) for row in initial[1:] if row['kind'] == 'family'}
        self.assertEqual(C.strict_json(prior['mp-002'])['text'], 'actual-4')
        self.runtime_objects()
        later = self.serve(2, prior)
        child = next(row for row in later[1:] if row['input_id'] == 'mp-041')
        self.assertEqual(json.loads(child['prompt_utf8'])['candidate_response'], 'actual-4')

    def test_materialization_and_tokenization_happen_only_after_exact_go(self):
        for raw in (b'', b'GO 0\n', b'GO 2\n', b'GO 1\r\n', b'GO 1 \n', b'STOP\n', b'GO 1'):
            self.model.calls.clear()
            self.tokenizer.template_calls.clear()
            frames = []
            with mock.patch.object(F, 'materialize', wraps=F.materialize) as materialize:
                with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, 'family_generation_not_authorized'):
                    self.serve(raw_commands=raw, emit=frames.append)
                self.assertEqual(materialize.call_count, 0)
            self.assertEqual(len(frames), 1)
            self.assertEqual(self.model.calls, [])
            self.assertEqual(self.tokenizer.template_calls, [])

    def test_duplicate_go_early_stop_missing_stop_and_extra_generation_fail(self):
        for raw, count, code in ((b'GO 1\nGO 1\n', 1, 'family_generation_not_authorized'),
                                 (b'GO 1\nSTOP\n', 1, 'family_generation_not_authorized'),
                                 (commands(1, b''), 30, 'family_stop_not_authorized'),
                                 (commands(1, b'GO 31\n'), 30, 'family_stop_not_authorized')):
            self.runtime_objects()
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, code):
                self.serve(raw_commands=raw)
            self.assertEqual(len(self.model.calls), count)

    def test_checkpoint_extra_missing_reordered_wrong_kind_and_foreign_binding_fail_before_ready(self):
        prior, _frames = self.prefix(1)
        good = F.build_worker_input(WORKLOAD, 2, prior, BINDING)
        changes = [lambda d: d['parents'].pop(),
                   lambda d: d['parents'].append(copy.deepcopy(d['parents'][0])),
                   lambda d: d['parents'].reverse(),
                   lambda d: d.update(worker_index=1),
                   lambda d: d['binding'].update(prelaunch_sha256='0' * 64),
                   lambda d: d['parents'][0]['response'].update(kind='warmup'),
                   lambda d: d['parents'][0].update(response_record_sha256='0' * 64)]
        for mutation in changes:
            checkpoint = copy.deepcopy(good)
            mutation(checkpoint)
            frames = []
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.serve(2, prior, emit=frames.append, checkpoint=checkpoint)
            self.assertEqual(frames, [])

    def test_invalid_continuation_context_overflow_and_runtime_drift_fail(self):
        for continuation in ([], [88], [151645, 88], [88] * 33, [True, 151645]):
            self.runtime_objects()
            self.model.continuation = continuation
            with self.subTest(continuation=continuation), self.assertRaises(ValueError):
                self.serve()
        self.runtime_objects()
        self.tokenizer.ids = [42] * (8192 - 32 + 1)
        self.tokenizer.attention = None
        with self.assertRaisesRegex(ValueError, 'prompt_token_bounds'):
            self.serve()
        for mutation, code in ((lambda: setattr(self.model, 'change_config', True), 'family_generation_mutated'),
                              (lambda: setattr(self.model, 'after_generate',
                                  lambda: setattr(self.torch, 'threads', 2)), 'effective_thread_configuration')):
            self.runtime_objects()
            mutation()
            frames = []
            with self.assertRaisesRegex(ValueError, code):
                self.serve(emit=frames.append)
            self.assertEqual(len(frames), 1)


class FamilyWorkerBindingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='synthetic-family-worker-binding-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source, self.bundle = self.root / 'source', self.root / 'bundle'
        rows = []
        for name in F.SOURCE_PATHS:
            raw = F.PROFILE_BYTES if name == F.PROFILE_PATH else ('SYNTHETIC ' + name).encode()
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            rows.append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        original = self.bundle / 'source/synthetic.txt'
        original.parent.mkdir(parents=True)
        original.write_bytes(b'SYNTHETIC ORIGINAL PREPARATION SOURCE')
        prep = {'source_files': [{'path': 'synthetic.txt', 'size_bytes': original.stat().st_size,
                                 'sha256': C.digest(original.read_bytes())}]}
        prep_raw = C.encode(prep)
        (self.bundle / 'preparation.json').write_bytes(prep_raw)
        anchor = {**F.PREPARATION_ANCHOR, 'preparation_sha256': C.digest(prep_raw)}
        self.receipt = {'record_type': 'synthetic_full_archive_receipt'}
        selected = {'model_files': []}
        for name in ('config.json', 'generation_config.json', 'merges.txt', 'model.safetensors',
                     'tokenizer.json', 'tokenizer_config.json', 'vocab.json'):
            raw = ('SYNTHETIC ' + name).encode()
            path = self.bundle / 'model' / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(raw)
            selected['model_files'].append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        self.pre = {'record_type': 'next_reference_family_prelaunch_v0',
            'context': {'repository': C.REPOSITORY, 'source_commit': 'c' * 40, 'workflow_sha': 'c' * 40,
                        'run_id': '90000000001', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
                        'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
                        'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
                        'runner_image_os': 'ubuntu24', 'runner_image_version': '20261221.1'},
            'source_files': rows, 'preparation_anchor': anchor,
            'preparation_receipt_sha256': 'd' * 64,
            'full_workload_anchor': F.FULL_ANCHOR,
            'full_workload_receipt_sha256': C.digest(C.encode(self.receipt)),
            'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(WORKLOAD)),
            'installation_sha256': 'e' * 64, 'environment_inventory_sha256': 'f' * 64,
            'limits': F.LIMITS, 'state': F.STATE}
        for patch in (mock.patch.object(F, 'PREPARATION_ANCHOR', anchor),
                      mock.patch.object(F, 'verify_full_workload_archive', return_value=self.receipt),
                      mock.patch.object(F, 'load_task', return_value=TASK),
                      mock.patch.object(F, 'construct_workload', return_value=WORKLOAD),
                      mock.patch.object(C, 'load_selection', return_value=selected)):
            patch.start()
            self.addCleanup(patch.stop)

    def bind(self, pre_raw=None, checkpoint_raw=None, expected=None, checkpoint_expected=None, index=1):
        pre_raw = C.encode(self.pre) if pre_raw is None else pre_raw
        if checkpoint_raw is None:
            checkpoint_raw = C.encode(F.build_worker_input(WORKLOAD, 1, {}, F.binding(C.encode(self.pre))))
        return M.bind_inputs(self.source, self.bundle, pre_raw, C.encode(WORKLOAD), checkpoint_raw,
            expected or C.digest(pre_raw), checkpoint_expected or C.digest(checkpoint_raw), index)

    def test_all_seven_model_resources_are_stream_bound_before_model_load(self):
        with mock.patch.object(C, 'hash_file', wraps=C.hash_file) as hasher:
            workload, binding, task, checkpoint = self.bind()
        self.assertEqual(workload, WORKLOAD)
        self.assertEqual(task, TASK)
        self.assertEqual(binding, F.binding(C.encode(self.pre)))
        self.assertEqual(checkpoint['parents'], [])
        model_calls = [call for call in hasher.call_args_list if call.args[0].parent == self.bundle / 'model']
        self.assertEqual(len(model_calls), 7)
        self.assertTrue(all(call.args[1] == 1073741824 for call in model_calls))

    def test_prelaunch_and_checkpoint_external_digests_and_canonical_records_required(self):
        for kwargs, code in (({'expected': '0' * 64}, 'family_prelaunch_digest'),
                             ({'checkpoint_expected': '0' * 64}, 'family_worker_input_digest')):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, code):
                self.bind(**kwargs)
        raw = C.encode(self.pre)
        with self.assertRaisesRegex(ValueError, 'family_canonical_control_records'):
            self.bind(pre_raw=raw + b' ')
        checkpoint = C.encode(F.build_worker_input(WORKLOAD, 1, {}, F.binding(raw)))
        with self.assertRaisesRegex(ValueError, 'family_canonical_control_records'):
            self.bind(checkpoint_raw=checkpoint + b' ')
        for index in (0, 8, True, '1'):
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, 'family_worker_index'):
                self.bind(index=index)

    def test_changed_control_preparation_and_model_bytes_reject(self):
        for path in (self.source / M.SELF, self.source / F.PROFILE_PATH,
                     self.bundle / 'preparation.json', self.bundle / 'source/synthetic.txt',
                     self.bundle / 'model/model.safetensors'):
            original = path.read_bytes()
            path.write_bytes(original + b' changed')
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.bind()
            path.write_bytes(original)
        self.pre['full_workload_receipt_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'family_full_workload_receipt_digest'):
            self.bind()


class FamilyWorkerEntryPointTests(unittest.TestCase):
    def test_offline_import_and_cli_have_no_model_import_or_fixture_switch(self):
        script = """
import importlib.abc, importlib.util, pathlib, sys
class NoNative(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split('.')[0] in ('torch', 'transformers', 'tokenizers', 'safetensors'):
            raise AssertionError('native import before verified execution')
sys.meta_path.insert(0, NoNative())
spec = importlib.util.spec_from_file_location('offline_family_worker', pathlib.Path(sys.argv[1]))
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
print('offline family import accepted')
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-c', script, str(ROOT / M.SELF)],
                                capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, b'offline family import accepted\n')
        result = subprocess.run([sys.executable, '-I', '-B', str(ROOT / M.SELF), '--help'],
                                capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        for option in (b'--resume', b'--subset', b'--fixture', b'--limit'):
            self.assertNotIn(option, result.stdout)


if __name__ == '__main__':
    unittest.main()
