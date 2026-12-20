"""Synthetic full-worker protocol and byte-binding tests; no native inference.

Framework doubles come from the existing explicit synthetic worker tests. Only
test fixtures replace their template pin or original preparation selection; the
production entry point has no fixture, alternate model, subset or retry option.
"""
from __future__ import annotations

import base64
import copy
import importlib.util
import io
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
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


M = load('tools/run_next_reference_full_subject_v0.py', '_full_worker_test_v0')
T = load('tests/test_next_reference_native_worker_v0.py', '_full_worker_synthetic_primitives_v0')
G = load('tests/test_next_reference_full_contract_v0.py', '_full_worker_contract_fixtures_v0')
F, C = M.F, M.C
WORKLOAD = F.construct_workload(ROOT)
BINDING = {'prelaunch_sha256': 'a' * 64, 'profile_sha256': F.PROFILE_SHA256,
           'workload_sha256': C.digest(C.encode(WORKLOAD)), 'installation_sha256': 'b' * 64}


def commands(index, stop=b'STOP\n'):
    return b''.join(('GO ' + str(row['ordinal']) + '\n').encode('ascii')
                    for row in F.worker_occurrences(WORKLOAD, index)) + stop


class FullWorkerProtocolTests(unittest.TestCase):
    def setUp(self):
        self.runtime_objects()
        patch = mock.patch.object(M.B, 'TOKENIZER_TEMPLATE_SHA256',
                                  C.digest(self.tokenizer.chat_template.encode()))
        patch.start(); self.addCleanup(patch.stop)
        version = mock.patch.object(M.B.platform, 'python_version', return_value='3.11.16')
        version.start(); self.addCleanup(version.stop)

    def runtime_objects(self):
        self.model, self.tokenizer, self.torch = T.Qwen2ForCausalLM(), T.Qwen2TokenizerFast(), T.SyntheticTorch()
        self.transformers = SimpleNamespace(__version__='4.57.6',
            __file__=str(Path(sys.prefix) / 'lib/synthetic-transformers.py'))
        self.runtime = (self.model, self.tokenizer, self.torch, self.transformers,
                        T.SyntheticGenerationConfig)
        T.SyntheticGenerationConfig.instances = []

    def serve(self, index=1, raw_commands=None, emit=None, workload=None, binding=None):
        frames = []
        M.serve(WORKLOAD if workload is None else workload, BINDING if binding is None else binding,
                index, self.runtime, io.BytesIO(commands(index) if raw_commands is None else raw_commands),
                emit or frames.append)
        return frames

    def test_all_22_fixed_workers_execute_354_fresh_calls_in_exact_global_order(self):
        emitted_ordinals = []; calls = 0
        for index in range(1, 23):
            self.runtime_objects()
            with mock.patch.object(M.os, 'getpid', return_value=10000 + index):
                frames = self.serve(index)
            members = F.worker_occurrences(WORKLOAD, index)
            self.assertEqual(len(frames), len(members) + 1)
            self.assertEqual(frames[0]['record_type'], 'next_reference_full_ready_v0')
            self.assertEqual(frames[0]['occurrence_ids'], [row['occurrence_id'] for row in members])
            self.assertEqual(set(frames[0]['effective_generation']), set(frames[0]['occurrence_ids']))
            self.assertEqual(frames[0]['pid'], 10000 + index)
            self.assertEqual(self.torch.seeds, [1729] * len(members))
            self.assertEqual(len({id(call['input_ids']) for call in self.model.calls}), len(members))
            self.assertEqual(len({id(call['generation_config']) for call in self.model.calls}), len(members))
            for frame, occurrence in zip(frames[1:], members):
                self.assertEqual(frame['record_type'], 'next_reference_full_response_v0')
                self.assertEqual(frame['binding'], BINDING)
                self.assertEqual(frame['worker_index'], index)
                self.assertEqual(frame['pid'], 10000 + index)
                for key in ('ordinal', 'occurrence_id', 'input_id', 'component', 'repeat_index',
                            'request_sha256', 'messages_sha256', 'max_new_tokens'):
                    self.assertEqual(frame[key], occurrence[key])
                self.assertFalse(frame['scored'])
                self.assertNotIn('probe_id', frame)
                emitted_ordinals.append(frame['ordinal'])
            calls += len(self.model.calls)
        self.assertEqual(calls, 354)
        self.assertEqual(emitted_ordinals, list(range(1, 355)))

    def test_complete_text_token_and_config_preservation(self):
        frames = self.serve(index=6)
        for frame in frames[1:]:
            self.assertEqual(frame['text'], '  teljes szöveg\n\t')
            self.assertEqual(base64.b64decode(frame['text_utf8_base64']), frame['text'].encode())
            self.assertEqual(frame['new_token_ids'], [88, 151645])
            self.assertEqual(frame['stop_reason'], 'eos')
            self.assertEqual(frame['effective_generation_before'], frame['effective_generation_after'])
            self.assertEqual(frame['effective_generation_before'],
                             frames[0]['effective_generation'][frame['occurrence_id']])
        self.assertTrue(all(call['use_model_defaults'] is False for call in self.model.calls))
        for _text, options in self.tokenizer.encode_calls:
            self.assertEqual(options, {'add_special_tokens': False, 'truncation': False, 'padding': False})
        for _ids, options in self.tokenizer.decode_calls:
            self.assertEqual(options, {'skip_special_tokens': True, 'clean_up_tokenization_spaces': False})

    def test_global_ordinal_required_before_any_generation(self):
        for command in (b'', b'GO 1\n', b'GO 150\n', b'GO 152\n', b'GO 151\r\n',
                        b'GO 151 \n', b'STOP\n', b'GO 151', b'GO 151' + b' ' * 100 + b'\n'):
            with self.subTest(command=command):
                self.model.calls.clear(); frames = []
                with self.assertRaisesRegex(ValueError, 'full_generation_not_authorized'):
                    self.serve(index=6, raw_commands=command, emit=frames.append)
                self.assertEqual(len(frames), 1)
                self.assertEqual(self.model.calls, [])

    def test_duplicate_go_early_stop_and_missing_stop_fail_at_exact_boundary(self):
        for raw, count, code in ((b'GO 151\nGO 151\n', 1, 'full_generation_not_authorized'),
                                  (b'GO 151\nSTOP\n', 1, 'full_generation_not_authorized'),
                                  (commands(6, b''), 12, 'full_stop_not_authorized'),
                                  (commands(6, b'GO 163\n'), 12, 'full_stop_not_authorized'),
                                  (commands(6, b'STOP\r\n'), 12, 'full_stop_not_authorized')):
            self.model.calls.clear()
            with self.subTest(count=count, code=code), self.assertRaisesRegex(ValueError, code):
                self.serve(index=6, raw_commands=raw)
            self.assertEqual(len(self.model.calls), count)

    def test_parent_has_all_responses_before_stop_is_read(self):
        frames = []; raw = commands(22); stream = io.BytesIO(raw)
        class Commands:
            def readline(inner, maximum):
                self.assertEqual(maximum, 16)
                if stream.tell() == len(raw) - len(b'STOP\n'):
                    self.assertEqual(len(frames), 13)
                    self.assertEqual(frames[-1]['ordinal'], 354)
                return stream.readline(maximum)
        M.serve(WORKLOAD, BINDING, 22, self.runtime, Commands(), frames.append)

    def test_runtime_and_configuration_drift_reject_before_response(self):
        for mutation, code in ((lambda: setattr(self.model, 'change_config', True),
                                 'full_generation_mutated'),
                                (lambda: setattr(self.model, 'after_generate',
                                    lambda: setattr(self.torch, 'threads', 2)),
                                 'effective_thread_configuration')):
            self.runtime_objects(); mutation(); frames = []
            with self.assertRaisesRegex(ValueError, code): self.serve(emit=frames.append)
            self.assertEqual(len(frames), 1)

    def test_invalid_continuation_and_context_overflow_are_not_trimmed(self):
        for continuation in ([], [88], [151645, 88], [88] * 33, [True, 151645]):
            self.model.continuation = continuation
            with self.subTest(continuation=continuation), self.assertRaises(ValueError):
                self.serve()
        self.model.continuation = [88, 151645]
        self.tokenizer.ids = [42] * (8192 - 256 + 1); self.tokenizer.attention = None
        with self.assertRaisesRegex(ValueError, 'prompt_token_bounds'): self.serve(index=6)

    def test_binding_and_membership_substitution_stops_before_ready(self):
        cases = []
        for key in BINDING:
            changed = copy.deepcopy(BINDING); changed[key] = False; cases.append(changed)
        changed = copy.deepcopy(BINDING); changed['workload_sha256'] = '0' * 64; cases.append(changed)
        changed = copy.deepcopy(BINDING); changed['profile_sha256'] = F.N.PROFILE_SHA256; cases.append(changed)
        for changed in cases:
            frames = []
            with self.assertRaises(ValueError): self.serve(binding=changed, emit=frames.append)
            self.assertEqual(frames, [])
        workload = copy.deepcopy(WORKLOAD); workload['occurrences'][0]['text'] = 'retained'
        with self.assertRaises(ValueError): self.serve(workload=workload)


class FullWorkerBindingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='synthetic-next-full-worker-')
        self.addCleanup(temporary.cleanup); self.root = Path(temporary.name)
        self.source, self.bundle = self.root / 'control', self.root / 'bundle'
        rows = []
        for relative in F.SOURCE_PATHS:
            if relative == F.PROFILE_PATH:
                raw = F.PROFILE_BYTES
            elif relative == F.QUALIFICATION_ARCHIVE_PATH:
                raw = (ROOT / relative).read_bytes()
            else:
                raw = ('SYNTHETIC CONTROL ' + relative).encode()
            path = self.source / relative; path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            rows.append({'path': relative, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        historical = self.bundle / 'source/synthetic.txt'; historical.parent.mkdir(parents=True)
        historical.write_bytes(b'SYNTHETIC ORIGINAL SOURCE')
        preparation = {'record_type': 'synthetic_preparation_for_unit_test', 'source_files': [
            {'path': 'synthetic.txt', 'size_bytes': historical.stat().st_size,
             'sha256': C.digest(historical.read_bytes())}]}
        prep_raw = C.encode(preparation); (self.bundle / 'preparation.json').write_bytes(prep_raw)
        anchor = {**F.PREPARATION_ANCHOR, 'preparation_sha256': C.digest(prep_raw)}
        patch = mock.patch.object(F, 'PREPARATION_ANCHOR', anchor)
        patch.start(); self.addCleanup(patch.stop)
        self.selected = {'model_files': []}
        for name in ('config.json', 'generation_config.json', 'merges.txt', 'model.safetensors',
                     'tokenizer.json', 'tokenizer_config.json', 'vocab.json'):
            raw = ('SYNTHETIC MODEL ' + name).encode(); path = self.bundle / 'model' / name
            path.parent.mkdir(exist_ok=True); path.write_bytes(raw)
            self.selected['model_files'].append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        loader = mock.patch.object(C, 'load_selection', return_value=self.selected)
        loader.start(); self.addCleanup(loader.stop)
        builder = mock.patch.object(F, 'construct_workload', return_value=copy.deepcopy(WORKLOAD))
        self.builder = builder.start(); self.addCleanup(builder.stop)
        self.workload_raw = C.encode(WORKLOAD)
        self.pre = G.prelaunch(); self.pre['source_files'] = rows
        self.pre['preparation_anchor'] = anchor
        self.pre['qualification_receipt_sha256'] = C.digest(C.encode(
            F.verify_qualification_archive(self.source / F.QUALIFICATION_ARCHIVE_PATH)))

    def bind(self, *, expected=None, workload_raw=None, prelaunch_raw=None, index=1):
        raw = C.encode(self.pre) if prelaunch_raw is None else prelaunch_raw
        return M.bind_inputs(self.source, self.bundle, raw,
            self.workload_raw if workload_raw is None else workload_raw,
            C.digest(raw) if expected is None else expected, index)

    def test_all_selected_model_bytes_stream_under_one_gib_before_native_imports(self):
        with mock.patch.object(C, 'hash_file', wraps=C.hash_file) as hasher:
            workload, binding = self.bind()
        self.assertEqual(workload, WORKLOAD)
        self.assertEqual(binding, F.binding(C.encode(self.pre)))
        calls = [call for call in hasher.call_args_list if call.args[0].parent == self.bundle / 'model']
        self.assertEqual(len(calls), 7)
        self.assertTrue(all(call.args[1] == 1073741824 for call in calls))
        self.builder.assert_called_once_with(self.bundle / 'source')

    def test_external_digest_strict_canonical_control_and_worker_bounds(self):
        with self.assertRaisesRegex(ValueError, 'full_prelaunch_digest'): self.bind(expected='f' * 64)
        raw = C.encode(self.pre)
        for altered in (raw + b' ', raw.replace(b'{', b'{"record_type":"duplicate",', 1)):
            with self.assertRaises(ValueError): self.bind(prelaunch_raw=altered)
        for index in (0, 23, True, '1'):
            with self.assertRaisesRegex(ValueError, 'full_worker_index'): self.bind(index=index)

    def test_rehashed_prompt_change_is_rejected_by_source_reconstruction(self):
        value = copy.deepcopy(WORKLOAD); row = value['occurrences'][150]
        row['messages'][1]['content'] = 'substituted prompt'
        row['messages_sha256'] = C.digest(C.encode(row['messages']))
        row['request_sha256'] = F.request_digest(row)
        raw = C.encode(value); self.pre['workload_sha256'] = C.digest(raw)
        F.validate_workload(value)
        with self.assertRaisesRegex(ValueError, 'full_reconstructed_workload_changed'):
            self.bind(workload_raw=raw)

    def test_changed_source_prerequisite_preparation_and_model_fail_before_load(self):
        for path in (self.source / M.SELF, self.source / F.PROFILE_PATH,
                     self.source / F.QUALIFICATION_ARCHIVE_PATH, self.bundle / 'preparation.json',
                     self.bundle / 'source/synthetic.txt', self.bundle / 'model/model.safetensors'):
            raw = path.read_bytes(); path.write_bytes(raw + b'changed')
            with self.subTest(path=path.name), self.assertRaises(ValueError): self.bind()
            path.write_bytes(raw)
        self.pre['qualification_receipt_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'full_qualification_receipt_digest'): self.bind()

    def test_symlink_hardlink_extra_model_and_old_response_rejected(self):
        path = self.bundle / 'model/model.safetensors'; raw = path.read_bytes(); path.unlink()
        target = self.root / 'external-weights'; target.write_bytes(raw)
        path.symlink_to(target)
        with self.assertRaises(ValueError): self.bind()
        path.unlink(); path.hardlink_to(target)
        with self.assertRaises(ValueError): self.bind()
        path.unlink(); path.write_bytes(raw)
        extra = self.bundle / 'model/extra.py'; extra.write_bytes(b'unselected')
        with self.assertRaisesRegex(ValueError, 'full_model_directory_scope'): self.bind()
        extra.unlink()
        value = copy.deepcopy(WORKLOAD); value['occurrences'][150]['text'] = 'retained old response'
        raw = C.encode(value); self.pre['workload_sha256'] = C.digest(raw)
        with self.assertRaises(ValueError): self.bind(workload_raw=raw)


class FullWorkerEntryPointTests(unittest.TestCase):
    def test_import_never_resolves_native_model_packages(self):
        script = """
import importlib.abc, importlib.util, pathlib, sys
class NoNative(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split('.')[0] in ('torch', 'transformers', 'tokenizers', 'safetensors'):
            raise AssertionError('forbidden native import: ' + name)
sys.meta_path.insert(0, NoNative())
spec = importlib.util.spec_from_file_location('offline_full_worker', pathlib.Path(sys.argv[1]))
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
assert not any(k.split('.')[0] in ('torch', 'transformers') for k in sys.modules)
print('offline full import accepted')
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-c', script, str(ROOT / M.SELF)],
                                capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, b'offline full import accepted\n')

    def test_cli_has_no_subset_resume_or_limit_override_and_sanitizes_errors(self):
        help_result = subprocess.run([sys.executable, '-I', '-B', str(ROOT / M.SELF), '--help'],
                                     capture_output=True, timeout=30, check=False)
        self.assertEqual(help_result.returncode, 0)
        for option in (b'--resume', b'--subset', b'--limit', b'--fixture'):
            self.assertNotIn(option, help_result.stdout)
        argv = ['--source-root', '/synthetic', '--bundle', '/synthetic/bundle',
                '--prelaunch', '/synthetic/pre', '--workload', '/synthetic/work',
                '--expected-prelaunch-sha256', 'a' * 64, '--worker-index', '1']
        for message in ('sensitive output\ninvalid', 'quiet_secret'):
            with (mock.patch.object(M, 'run', side_effect=RuntimeError(message)),
                  mock.patch.object(M.sys, 'stderr', new_callable=io.StringIO) as error):
                self.assertEqual(M.main(argv), 2)
            self.assertEqual(error.getvalue(), 'next_reference_full_worker_failed:full_runtime_failure\n')


if __name__ == '__main__':
    unittest.main()
