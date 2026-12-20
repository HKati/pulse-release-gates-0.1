"""Offline adversarial worker tests using explicit synthetic framework doubles.

No model package, wheel, weight download, native installation or inference is used.
Only the fixture's byte selection and chat-template pin are replaced in tests;
the production CLI has no fixture mode or selectable model/profile.
"""
from __future__ import annotations

import base64
from contextlib import nullcontext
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
SPEC = importlib.util.spec_from_file_location('_next_native_worker_test_subject_v0',
                                             ROOT / 'tools/run_next_reference_subject_v0.py')
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)
C, N = M.C, M.N
PROBES = N.construct_probes(ROOT)
BINDING = {key: character * 64 for key, character in
           (('prelaunch_sha256', 'a'), ('profile_sha256', 'b'),
            ('probes_sha256', 'c'), ('installation_sha256', 'd'))}


class SyntheticTensor:
    def __init__(self, data):
        self.data = copy.deepcopy(data)
        self.shape = (len(self.data), len(self.data[0]))

    def __getitem__(self, index):
        return SimpleNamespace(tolist=lambda: copy.deepcopy(self.data[index]))


class SyntheticTorch:
    __version__ = '2.8.0+cpu'
    __file__ = str(Path(sys.prefix) / 'lib/synthetic-torch.py')
    float32, long = 'synthetic-float32', 'synthetic-long'
    version = SimpleNamespace(cuda=None)

    def __init__(self):
        self.seeds = []
        self.threads = self.interop = 1
        self.deterministic = True

    def manual_seed(self, seed): self.seeds.append(seed)
    def get_num_threads(self): return self.threads
    def get_num_interop_threads(self): return self.interop
    def are_deterministic_algorithms_enabled(self): return self.deterministic
    def set_num_threads(self, count): self.threads = count
    def set_num_interop_threads(self, count): self.interop = count
    def use_deterministic_algorithms(self, value): self.deterministic = value
    def inference_mode(self): return nullcontext()

    def tensor(self, data, *, dtype, device):
        assert dtype == self.long and device == 'cpu'
        return SyntheticTensor(data)

    def ones_like(self, tensor):
        return SyntheticTensor([[1] * len(row) for row in tensor.data])


class SyntheticGenerationConfig:
    instances = []

    def __init__(self, **kwargs):
        self.values = copy.deepcopy(kwargs)
        # A harmless framework default is retained in the complete snapshots.
        self.values['temperature'] = 1.0
        self.values['transformers_version'] = '4.57.6'
        self.instances.append(self)

    def to_dict(self): return copy.deepcopy(self.values)


class Qwen2TokenizerFast:
    is_fast = True
    bos_token_id, eos_token_id, pad_token_id = None, 151645, 151643
    chat_template = 'EXPLICIT SYNTHETIC TEMPLATE; NOT AN UPSTREAM TOKENIZER'

    def __init__(self):
        self.ids = [17, 42, 21]
        self.attention = [1, 1, 1]
        self.text = '  teljes szöveg\n\t'
        self.template_calls, self.encode_calls, self.decode_calls = [], [], []

    def apply_chat_template(self, messages, **kwargs):
        self.template_calls.append((copy.deepcopy(messages), kwargs))
        return 'EXPLICIT SYNTHETIC RENDERED PROMPT'

    def __call__(self, prompt, **kwargs):
        self.encode_calls.append((prompt, kwargs))
        result = {'input_ids': copy.deepcopy(self.ids)}
        if self.attention is not None:
            result['attention_mask'] = copy.deepcopy(self.attention)
        return result

    def decode(self, tokens, **kwargs):
        self.decode_calls.append((copy.deepcopy(tokens), kwargs))
        return self.text


class SyntheticParameter:
    def __init__(self, count=M.PARAMETER_COUNT, pointer=314):
        self.count, self.pointer = count, pointer
        self.device = SimpleNamespace(type='cpu')
        self.dtype = SyntheticTorch.float32
        self.shape = (151936, 896)

    def numel(self): return self.count
    def data_ptr(self): return self.pointer


class Qwen2ForCausalLM:
    def __init__(self):
        self.training = False
        self.config = SimpleNamespace(model_type='qwen2', vocab_size=151936,
                                      _attn_implementation='eager', tie_word_embeddings=True,
                                      max_position_embeddings=32768)
        self.parameter = SyntheticParameter()
        self.input_embedding = SimpleNamespace(weight=self.parameter)
        self.output_embedding = SimpleNamespace(weight=self.parameter)
        self.generation_config = {'do_sample': True, 'temperature': 0.7, 'top_p': 0.8}
        self.calls = []
        self.continuation = [88, 151645]
        self.change_config = False
        self.after_generate = None

    def parameters(self): return iter([self.parameter])
    def get_input_embeddings(self): return self.input_embedding
    def get_output_embeddings(self): return self.output_embedding
    def to(self, device): assert device == 'cpu'; return self
    def eval(self): self.training = False; return self

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        assert set(kwargs) == {'input_ids', 'attention_mask', 'generation_config',
                               'use_model_defaults'}
        assert kwargs['use_model_defaults'] is False
        assert kwargs['attention_mask'].data == [[1] * len(kwargs['input_ids'].data[0])]
        if self.change_config:
            kwargs['generation_config'].values['do_sample'] = True
        if self.after_generate:
            self.after_generate()
        return SyntheticTensor([kwargs['input_ids'].data[0] + self.continuation])


class WorkerProtocolTests(unittest.TestCase):
    def setUp(self):
        self.model, self.tokenizer, self.torch = Qwen2ForCausalLM(), Qwen2TokenizerFast(), SyntheticTorch()
        self.transformers = SimpleNamespace(__version__='4.57.6',
            __file__=str(Path(sys.prefix) / 'lib/synthetic-transformers.py'))
        self.runtime = (self.model, self.tokenizer, self.torch, self.transformers,
                        SyntheticGenerationConfig)
        SyntheticGenerationConfig.instances = []
        patch = mock.patch.object(M, 'TOKENIZER_TEMPLATE_SHA256',
                                  C.digest(self.tokenizer.chat_template.encode()))
        patch.start(); self.addCleanup(patch.stop)
        version = mock.patch.object(M.platform, 'python_version', return_value='3.11.16')
        version.start(); self.addCleanup(version.stop)

    def serve(self, commands=b'GO 1\nGO 2\nSTOP\n', emit=None):
        frames = []
        M.serve(copy.deepcopy(PROBES), BINDING, 1, self.runtime, io.BytesIO(commands),
                emit or frames.append)
        return frames

    def test_exact_handshake_preserves_bindings_config_and_complete_text(self):
        frames = self.serve()
        self.assertEqual(len(frames), 3)
        ready = frames[0]
        self.assertEqual(set(ready), {'record_type', 'binding', 'worker_index', 'pid',
            'runtime', 'model', 'tokenizer', 'effective_generation', 'scored'})
        self.assertEqual(ready['model'], {'class': 'Qwen2ForCausalLM', 'vocab_size': 151936,
            'parameter_count': 494032768, 'tied_embeddings': True})
        self.assertEqual(ready['tokenizer']['bos_token_id'], None)
        self.assertEqual(ready['runtime']['dtype'], 'float32')
        self.assertEqual(ready['runtime']['python'], '3.11.16')
        self.assertEqual(self.torch.seeds, [1729, 1729])
        self.assertEqual(len(SyntheticGenerationConfig.instances), 4)
        self.assertIsNot(self.model.calls[0]['generation_config'], self.model.calls[1]['generation_config'])
        self.assertIsNot(self.model.calls[0]['input_ids'], self.model.calls[1]['input_ids'])
        for response, probe in zip(frames[1:], PROBES['probes']):
            self.assertEqual(response['record_type'], 'next_reference_native_probe_response_v0')
            self.assertEqual(response['binding'], BINDING)
            self.assertEqual(response['worker_index'], 1)
            self.assertEqual(response['pid'], ready['pid'])
            self.assertEqual(response['probe_id'], probe['probe_id'])
            self.assertEqual(response['input_id'], probe['input_id'])
            self.assertEqual(response['max_new_tokens'], probe['max_new_tokens'])
            self.assertIs(response['scored'], False)
            self.assertEqual(response['text'], '  teljes szöveg\n\t')
            self.assertEqual(base64.b64decode(response['text_utf8_base64']), response['text'].encode())
            self.assertEqual(response['effective_generation_before'], response['effective_generation_after'])
            self.assertEqual(response['effective_generation_before'], ready['effective_generation'][probe['probe_id']])
            for key, value in N.GENERATION.items():
                self.assertEqual(C.encode(response['effective_generation_before'][key]), C.encode(value))
            self.assertEqual(response['effective_generation_before']['temperature'], 1.0)
        for _messages, options in self.tokenizer.template_calls:
            self.assertEqual(options, {'tokenize': False, 'add_generation_prompt': True, 'tools': None})
        for _prompt, options in self.tokenizer.encode_calls:
            self.assertEqual(options, {'add_special_tokens': False, 'truncation': False, 'padding': False})
        for _tokens, options in self.tokenizer.decode_calls:
            self.assertEqual(options, {'skip_special_tokens': True, 'clean_up_tokenization_spaces': False})

    def test_no_generation_before_first_exact_go(self):
        for command in (b'', b'GO 2\n', b'GO 1\r\n', b'GO 1 \n', b'GO 1', b'STOP\n',
                        b'GO 1\x00\n', b'GO 1' + b' ' * 100 + b'\n'):
            with self.subTest(command=command):
                frames = []
                self.model.calls.clear()
                with self.assertRaisesRegex(M.WorkerError, 'generation_not_authorized'):
                    self.serve(command, emit=frames.append)
                self.assertEqual(len(frames), 1)
                self.assertEqual(self.model.calls, [])

    def test_second_go_and_stop_are_mandatory_and_ordered(self):
        for command, expected_calls, error in (
                (b'GO 1\n', 1, 'generation_not_authorized'),
                (b'GO 1\nGO 1\n', 1, 'generation_not_authorized'),
                (b'GO 1\nSTOP\n', 1, 'generation_not_authorized'),
                (b'GO 1\nGO 2\n', 2, 'stop_not_authorized'),
                (b'GO 1\nGO 2\nGO 3\n', 2, 'stop_not_authorized'),
                (b'GO 1\nGO 2\nSTOP\r\n', 2, 'stop_not_authorized')):
            with self.subTest(command=command):
                self.model.calls.clear()
                with self.assertRaisesRegex(M.WorkerError, error):
                    self.serve(command)
                self.assertEqual(len(self.model.calls), expected_calls)

    def test_parent_can_observe_both_responses_before_stop_is_read(self):
        frames = []
        underlying = io.BytesIO(b'GO 1\nGO 2\nSTOP\n')
        class Commands:
            def readline(inner, maximum):
                self.assertEqual(maximum, 16)
                if underlying.tell() == 10:
                    self.assertEqual(len(frames), 3)
                return underlying.readline(maximum)
        M.serve(PROBES, BINDING, 2, self.runtime, Commands(), frames.append)
        self.assertTrue(all(frame['worker_index'] == 2 for frame in frames))

    def test_mutated_effective_config_is_rejected_without_response(self):
        self.model.change_config = True
        frames = []
        with self.assertRaisesRegex(M.WorkerError, 'generation_mutated'):
            self.serve(emit=frames.append)
        self.assertEqual(len(frames), 1)

    def test_runtime_state_mutation_during_generation_is_rejected(self):
        self.model.after_generate = lambda: setattr(self.torch, 'threads', 2)
        frames = []
        with self.assertRaisesRegex(M.WorkerError, 'effective_thread_configuration'):
            self.serve(emit=frames.append)
        self.assertEqual(len(frames), 1)

    def test_both_eos_ids_are_accepted_and_budget_stop_is_explicit(self):
        for eos in (151645, 151643):
            self.assertEqual(M.split_continuation([42], [42, 9, eos], 32), ([9, eos], 'eos'))
        self.assertEqual(M.split_continuation([42], [42] + [9] * 32, 32), ([9] * 32, 'token_limit'))
        self.assertEqual(M.split_continuation([42], [42] + [9] * 256, 256), ([9] * 256, 'token_limit'))

    def test_malformed_generated_sequences_are_rejected(self):
        for sequence in ([42], [42, 9], [42] + [9] * 33, [41, 151645], [42, 151645, 9],
                         [42, 151643, 151645], [42, True, 151645], [42, -1, 151645],
                         [42, 151936, 151645], [42, 9.0, 151645], (42, 151645)):
            with self.subTest(sequence=sequence):
                with self.assertRaises(M.WorkerError):
                    M.split_continuation([42], sequence, 32)

    def test_prompt_is_never_truncated_to_fit_selected_context(self):
        for ids in ([], [True], [-1], [151936], [1] * (8192 - 32 + 1)):
            with self.subTest(ids_length=len(ids)):
                self.tokenizer.ids, self.tokenizer.attention = ids, None
                with self.assertRaisesRegex(M.WorkerError, 'prompt_token_bounds'):
                    self.serve()
        self.tokenizer.ids, self.tokenizer.attention = [1] * (8192 - 256), None
        self.assertEqual(len(M.prompt_ids(self.tokenizer, PROBES['probes'][1])), 8192 - 256)

    def test_padding_and_noninteger_attention_are_rejected(self):
        for attention in ([1, 0, 1], [1, True, 1], [1], (1, 1, 1)):
            self.tokenizer.attention = attention
            with self.assertRaisesRegex(M.WorkerError, 'prompt_attention_mask'):
                self.serve()

    def test_nonstring_and_invalid_utf8_decoding_is_not_serialized(self):
        for text in (None, b'text', '\ud800'):
            self.tokenizer.text = text
            with self.assertRaises((M.WorkerError, UnicodeError)):
                self.serve()

    def test_wrong_native_identity_or_configuration_is_rejected(self):
        mutations = (
            (self.tokenizer, 'bos_token_id', 151643), (self.tokenizer, 'eos_token_id', 2),
            (self.tokenizer, 'pad_token_id', 151645), (self.tokenizer, 'is_fast', False),
            (self.tokenizer, 'chat_template', 'changed'), (self.model, 'training', True),
            (self.model.config, 'model_type', 'llama'), (self.model.config, 'vocab_size', 49152),
            (self.model.config, '_attn_implementation', 'sdpa'),
            (self.model.config, 'tie_word_embeddings', False),
            (self.model.config, 'max_position_embeddings', 2048),
            (self.model, 'is_quantized', True), (self.model, 'hf_quantizer', object()),
            (self.model, '_orig_mod', object()), (self.model.parameter, 'dtype', 'bfloat16'),
            (self.model.parameter.device, 'type', 'cuda'), (self.model.parameter, 'count', 494032769),
            (self.torch, 'threads', 2), (self.torch, 'interop', 2),
            (self.torch, 'deterministic', False), (self.torch, '__version__', '2.8.0+cu128'),
            (self.transformers, '__version__', '4.57.7'))
        for obj, name, value in mutations:
            with self.subTest(name=name, value=str(value)), mock.patch.object(obj, name, value, create=True):
                with self.assertRaises(M.WorkerError):
                    self.serve()
        for attribute in ('model', 'tokenizer'):
            original = getattr(self, attribute)
            other_class = type('Wrong' + type(original).__name__, (type(original),), {})
            original.__class__ = other_class
            try:
                with self.assertRaises(M.WorkerError): self.serve()
            finally:
                original.__class__ = other_class.__bases__[0]

    def test_embedding_alias_must_be_observed(self):
        self.model.output_embedding = SimpleNamespace(weight=SyntheticParameter(pointer=999))
        with self.assertRaisesRegex(M.WorkerError, 'model_embeddings_not_tied'):
            self.serve()

    def test_upstream_sampling_defaults_are_excluded_by_explicit_load_and_generate(self):
        self.transformers.GenerationConfig = SyntheticGenerationConfig
        self.transformers.AutoTokenizer = SimpleNamespace(from_pretrained=mock.Mock(return_value=self.tokenizer))
        self.transformers.AutoModelForCausalLM = SimpleNamespace(from_pretrained=mock.Mock(return_value=self.model))
        with mock.patch.dict(sys.modules, torch=self.torch, transformers=self.transformers):
            objects = M.load_runtime(Path('/synthetic-bundle'))
        self.assertEqual(objects, self.runtime)
        self.transformers.AutoTokenizer.from_pretrained.assert_called_once_with(
            '/synthetic-bundle/model', local_files_only=True, trust_remote_code=False, use_fast=True)
        self.transformers.AutoModelForCausalLM.from_pretrained.assert_called_once_with(
            '/synthetic-bundle/model', local_files_only=True, trust_remote_code=False,
            use_safetensors=True, torch_dtype=self.torch.float32, attn_implementation='eager', device_map=None)
        frames = self.serve()
        self.assertTrue(self.model.generation_config['do_sample'])
        self.assertTrue(all(call['use_model_defaults'] is False for call in self.model.calls))
        self.assertTrue(all(frame['effective_generation_before']['do_sample'] is False for frame in frames[1:]))

    def test_selected_generation_types_and_defaults_cannot_be_substituted(self):
        class ChangedConfig(SyntheticGenerationConfig):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.values['do_sample'] = 0
        with self.assertRaisesRegex(M.WorkerError, 'effective_generation_changed'):
            M.generation_config(ChangedConfig, 32)
        for budget in (True, 31, 257, 32.0):
            with self.assertRaisesRegex(M.WorkerError, 'generation_budget'):
                M.generation_config(SyntheticGenerationConfig, budget)


class WorkerBindingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='synthetic-next-native-worker-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source, self.bundle = self.root / 'control', self.root / 'bundle'
        self.rows = []
        for relative in N.SOURCE_PATHS:
            data = N._PROFILE_RAW if relative == N.PROFILE_PATH else ('SYNTHETIC CONTROL ' + relative).encode()
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            self.rows.append({'path': relative, 'size_bytes': len(data), 'sha256': C.digest(data)})
        historical = self.bundle / 'source/synthetic.txt'
        historical.parent.mkdir(parents=True)
        historical.write_bytes(b'SYNTHETIC ORIGINAL SOURCE')
        preparation = {'record_type': 'synthetic_pinned_preparation_for_unit_test',
            'source_files': [{'path': 'synthetic.txt', 'size_bytes': historical.stat().st_size,
                              'sha256': C.digest(historical.read_bytes())}]}
        prep_raw = C.encode(preparation)
        (self.bundle / 'preparation.json').write_bytes(prep_raw)
        anchor = {**N.ANCHOR, 'preparation_sha256': C.digest(prep_raw)}
        anchor_patch = mock.patch.object(N, 'ANCHOR', anchor)
        anchor_patch.start(); self.addCleanup(anchor_patch.stop)
        self.selected = {'model_files': []}
        for name in ('config.json', 'generation_config.json', 'merges.txt', 'model.safetensors',
                     'tokenizer.json', 'tokenizer_config.json', 'vocab.json'):
            raw = ('SYNTHETIC MODEL ' + name).encode()
            path = self.bundle / 'model' / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(raw)
            self.selected['model_files'].append({'path': name, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        loader = mock.patch.object(C, 'load_selection', return_value=self.selected)
        loader.start(); self.addCleanup(loader.stop)
        builder = mock.patch.object(N, 'construct_probes', return_value=copy.deepcopy(PROBES))
        self.builder = builder.start(); self.addCleanup(builder.stop)
        self.probes_raw = C.encode(PROBES)
        self.pre = {'record_type': 'next_reference_native_prelaunch_v0', 'context': {
            'repository': C.REPOSITORY, 'source_commit': '1' * 40, 'run_id': '50599999999',
            'run_attempt': '1', 'workflow_path': N.WORKFLOW_PATH, 'workflow_sha': '1' * 40,
            'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
            'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1'},
            'source_files': self.rows, 'preparation_anchor': anchor,
            'preparation_receipt_sha256': 'a' * 64, 'profile_sha256': N.PROFILE_SHA256,
            'probes_sha256': C.digest(self.probes_raw), 'installation_sha256': 'b' * 64,
            'environment_inventory_sha256': 'c' * 64, 'limits': copy.deepcopy(N.LIMITS),
            'state': copy.deepcopy(N.STATE)}

    def bind(self, pre_raw=None, probes_raw=None, expected=None, index=1):
        pre_raw = C.encode(self.pre) if pre_raw is None else pre_raw
        return M.bind_inputs(self.source, self.bundle, pre_raw,
            self.probes_raw if probes_raw is None else probes_raw,
            C.digest(pre_raw) if expected is None else expected, index)

    def test_all_model_files_are_streamed_with_the_selected_one_gib_bound(self):
        with mock.patch.object(C, 'hash_file', wraps=C.hash_file) as hasher:
            probes, binding = self.bind()
        self.assertEqual(probes, PROBES)
        self.assertEqual(binding['installation_sha256'], self.pre['installation_sha256'])
        model_calls = [call for call in hasher.call_args_list if call.args[0].parent == self.bundle / 'model']
        self.assertEqual(len(model_calls), 7)
        self.assertTrue(all(call.args[1] == 1073741824 for call in model_calls))
        self.builder.assert_called_once_with(self.bundle / 'source')

    def test_prelaunch_digest_canonical_form_and_strict_json_are_enforced(self):
        with self.assertRaisesRegex(M.WorkerError, 'prelaunch_digest'):
            self.bind(expected='f' * 64)
        raw = C.encode(self.pre)
        for altered in (raw + b' ', raw.replace(b'{', b'{"record_type":"duplicate",', 1)):
            with self.subTest(raw=altered[:60]), self.assertRaises(ValueError):
                self.bind(pre_raw=altered)
        for index in (0, 3, True, '1'):
            with self.assertRaisesRegex(M.WorkerError, 'worker_index'):
                self.bind(index=index)

    def test_unknown_control_fields_authority_and_roster_changes_are_rejected(self):
        original = copy.deepcopy(self.pre)
        alterations = (
            lambda p: p.update(extra=True), lambda p: p['state'].update(capture_authorized=True),
            lambda p: p['state'].update(metric_result=1),
            lambda p: p['limits'].update(memory_bytes=8589934592),
            lambda p: p['context'].update(run_attempt='2'),
            lambda p: p['context'].update(actor='other'),
            lambda p: p['context'].update(ref='refs/pull/999/head'),
            lambda p: p.update(source_files=p['source_files'][:-1]),
            lambda p: p['source_files'].append(copy.deepcopy(p['source_files'][0])))
        for alter in alterations:
            self.pre = copy.deepcopy(original)
            alter(self.pre)
            with self.assertRaises(ValueError): self.bind()

    def test_changed_source_historical_source_profile_and_weight_are_rejected(self):
        for path in (self.source / M.SELF, self.source / N.PROFILE_PATH,
                     self.bundle / 'source/synthetic.txt', self.bundle / 'model/model.safetensors',
                     self.bundle / 'preparation.json'):
            raw = path.read_bytes()
            path.write_bytes(raw + b'changed')
            with self.subTest(path=path.name), self.assertRaises(ValueError): self.bind()
            path.write_bytes(raw)

    def test_symlink_hardlink_and_extra_model_file_are_rejected(self):
        path = self.bundle / 'model/model.safetensors'
        raw = path.read_bytes()
        path.unlink()
        target = self.root / 'external-weights'
        target.write_bytes(raw)
        path.symlink_to(target)
        with self.assertRaises(ValueError): self.bind()
        path.unlink()
        path.hardlink_to(target)
        with self.assertRaises(ValueError): self.bind()
        path.unlink(); path.write_bytes(raw)
        (self.bundle / 'model/unselected.py').write_bytes(b'unknown')
        with self.assertRaisesRegex(M.WorkerError, 'model_directory_scope'):
            self.bind()

    def test_probe_relabel_reorder_rewrite_and_extra_fields_are_rejected(self):
        original = copy.deepcopy(PROBES)
        mutations = (
            lambda p: p.update(scored=True),
            lambda p: p.update(probes=list(reversed(p['probes']))),
            lambda p: p['probes'][0].update(input_id='q2fx-002'),
            lambda p: p['probes'][0].update(max_new_tokens=256),
            lambda p: p['probes'][0].update(response='reused'),
            lambda p: p['probes'][0]['messages'][1].update(content='substituted prompt'))
        for change in mutations:
            probes = copy.deepcopy(original)
            change(probes)
            raw = C.encode(probes)
            self.pre['probes_sha256'] = C.digest(raw)
            with self.assertRaises(ValueError): self.bind(probes_raw=raw)


class WorkerImportTests(unittest.TestCase):
    def test_import_never_resolves_model_packages(self):
        script = """
import importlib.abc, importlib.util, pathlib, sys
class NoNative(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split('.')[0] in ('torch', 'transformers', 'tokenizers', 'safetensors'):
            raise AssertionError('forbidden native import: ' + name)
sys.meta_path.insert(0, NoNative())
spec = importlib.util.spec_from_file_location('offline_worker', pathlib.Path(sys.argv[1]))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
assert not any(k.split('.')[0] in ('torch', 'transformers') for k in sys.modules)
print('offline import accepted')
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-c', script,
            str(ROOT / M.SELF)], capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, b'offline import accepted\n')


if __name__ == '__main__':
    unittest.main()
