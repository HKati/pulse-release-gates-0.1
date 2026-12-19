#!/usr/bin/env python3
"""Offline rejection tests. Synthetic tokenizer seams never load a model."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/check_next_reference_cpu_model_v0.py'
spec = importlib.util.spec_from_file_location('reference_cpu_preflight_under_test', TOOL)
assert spec is not None and spec.loader is not None
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def selected():
    return C.load_selection(ROOT)


def synthetic_requests():
    return [
        {'input_id': f'explicit-synthetic-{i:03d}',
         'component': 'q2_field_extraction' if i < 50 else 'q3_grounded_response',
         'max_new_tokens': 32 if i < 50 else 256,
         'messages': [{'role': 'system', 'content': 'Synthetic test instruction.'},
                      {'role': 'user', 'content': 'Synthetic input.'}]}
        for i in range(254)
    ]


class CPUPreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='reference-cpu-test-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.model = self.root / 'metadata'
        self.model.mkdir()
        self.selection = selected()
        self.fixture_template = 'EXPLICIT_SYNTHETIC_TEMPLATE_NOT_EXECUTED'
        self.selection['tokenizer']['chat_template_sha256'] = C.digest(self.fixture_template.encode())
        files = {
            'config.json': {'architectures': ['Qwen2ForCausalLM'], 'model_type': 'qwen2',
                            'vocab_size': 151936, 'max_position_embeddings': 32768,
                            'bos_token_id': 151643, 'eos_token_id': 151645},
            'generation_config.json': {'eos_token_id': [151645, 151643], 'pad_token_id': 151643},
            'tokenizer_config.json': {'chat_template': self.fixture_template, 'add_bos_token': False,
                                      'bos_token': None, 'eos_token': '<|im_end|>',
                                      'pad_token': '<|endoftext|>'},
            'tokenizer.json': {'truncation': None, 'padding': None, 'added_tokens': [
                {'content': token, 'id': number, 'special': True}
                for token, number in selected()['tokenizer']['special_tokens'].items()]},
            'vocab.json': {'synthetic': 1},
        }
        for name in C.METADATA_NAMES:
            raw = b'# synthetic merges\n' if name == 'merges.txt' else C.encode(files[name])
            (self.model / name).write_bytes(raw)
            self.repin_fixture(name)

    def repin_fixture(self, name):
        """Only a synthetic test selection; the production profile pin is fixed."""
        raw = (self.model / name).read_bytes()
        row = next(r for r in self.selection['model']['files'] if r['path'] == name)
        row.update(sha256=C.digest(raw), size_bytes=len(raw),
                   upstream_git_blob_sha1=hashlib.sha1(
                       b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

    def mutate_json(self, name, mutate):
        path = self.model / name
        data = json.loads(path.read_bytes())
        mutate(data)
        path.write_bytes(C.encode(data))
        self.repin_fixture(name)

    def test_selected_profile_is_fixed_and_weight_status_is_unverified(self):
        profile = selected()
        self.assertEqual(profile['model']['repository'], C.MODEL_ID)
        self.assertEqual(profile['model']['revision'], C.MODEL_REVISION)
        self.assertFalse(profile['model']['weights_bytes_verified'])
        self.assertFalse(profile['readiness']['production_gate_eligible'])
        self.assertFalse(profile['runtime_target']['host_memory_and_latency_qualified'])
        self.assertEqual(len(profile['model']['files']), 7)
        self.assertNotIn('model.safetensors', C.METADATA_NAMES)

    def test_coherently_rehashed_profile_cannot_change_selection(self):
        path = self.root / C.SELECTION_REL
        path.parent.mkdir(parents=True)
        changed = selected()
        changed['tokenizer']['chat_template_sha256'] = self.selection['tokenizer']['chat_template_sha256']
        changed['model']['files'] = self.selection['model']['files']
        path.write_bytes(C.encode(changed))
        with self.assertRaisesRegex(C.PreflightError, '^selection_digest_mismatch$'):
            C.load_selection(self.root)

    def test_exact_metadata_roster_is_verified_without_dependencies(self):
        with mock.patch.object(C, 'load_backend', side_effect=AssertionError('no backend')):
            checked = C.verify_metadata(self.model, self.selection)
        self.assertEqual({row['path'] for row in checked['verified_files']}, C.METADATA_NAMES)
        self.assertEqual(checked['chat_template'], self.fixture_template)

    def test_changed_metadata_bytes_are_rejected(self):
        with (self.model / 'merges.txt').open('ab') as stream:
            stream.write(b'changed\n')
        with self.assertRaisesRegex(C.PreflightError, '^metadata_digest_mismatch$'):
            C.verify_metadata(self.model, self.selection)

    def test_backend_uses_verified_bytes_after_disk_file_is_replaced(self):
        checked = C.verify_metadata(self.model, self.selection)
        original = (self.model / 'tokenizer.json').read_text(encoding='utf-8')
        (self.model / 'tokenizer.json').write_text('UNVERIFIED REPLACEMENT', encoding='utf-8')
        backend = mock.Mock()
        backend.Tokenizer.from_file.side_effect = AssertionError('must not reopen a path')
        sentinel = object()
        backend.Tokenizer.from_str.return_value = sentinel
        self.assertIs(C.instantiate_verified_tokenizer(backend, checked['tokenizer_json']), sentinel)
        backend.Tokenizer.from_str.assert_called_once_with(original)
        backend.Tokenizer.from_file.assert_not_called()

    def test_extra_and_missing_files_are_rejected(self):
        extra = self.model / 'model.safetensors'
        extra.write_bytes(b'not a weight file')
        with self.assertRaisesRegex(C.PreflightError, '^metadata_directory_roster$'):
            C.verify_metadata(self.model, self.selection)
        extra.unlink()
        (self.model / 'merges.txt').unlink()
        with self.assertRaisesRegex(C.PreflightError, '^metadata_directory_roster$'):
            C.verify_metadata(self.model, self.selection)

    def test_file_symlink_directory_symlink_and_hardlink_reject(self):
        path = self.model / 'merges.txt'
        target = self.root / 'original-merges.txt'
        path.rename(target)
        path.symlink_to(target)
        with self.assertRaisesRegex(C.PreflightError, '^symlink_path$'):
            C.verify_metadata(self.model, self.selection)
        path.unlink()
        target.rename(path)
        alias = self.root / 'metadata-link'
        alias.symlink_to(self.model, target_is_directory=True)
        with self.assertRaisesRegex(C.PreflightError, '^symlink_path$'):
            C.verify_metadata(alias, self.selection)
        os.link(path, self.root / 'hardlink-merges')
        with self.assertRaisesRegex(C.PreflightError, '^regular_single_link_file_required$'):
            C.verify_metadata(self.model, self.selection)

    def test_rehashed_wrong_architecture_vocab_or_context_rejects(self):
        for key, value in (('architectures', ['LlamaForCausalLM']), ('vocab_size', 49152),
                           ('max_position_embeddings', 131072)):
            with self.subTest(key=key):
                before = (self.model / 'config.json').read_bytes()
                self.mutate_json('config.json', lambda d: d.update({key: value}))
                with self.assertRaisesRegex(C.PreflightError, '^model_config_mismatch$'):
                    C.verify_metadata(self.model, self.selection)
                (self.model / 'config.json').write_bytes(before)
                self.repin_fixture('config.json')

    def test_rehashed_old_stop_ids_reject(self):
        self.mutate_json('generation_config.json', lambda d: d.update(eos_token_id=2, pad_token_id=2))
        with self.assertRaisesRegex(C.PreflightError, '^upstream_stop_tokens_mismatch$'):
            C.verify_metadata(self.model, self.selection)

    def test_rehashed_changed_template_rejects_original_template_pin(self):
        self.mutate_json('tokenizer_config.json', lambda d: d.update(chat_template='SUBSTITUTE'))
        with self.assertRaisesRegex(C.PreflightError, '^chat_template_mismatch$'):
            C.verify_metadata(self.model, self.selection)

    def test_rehashed_wrong_special_token_or_implicit_truncation_reject(self):
        original = (self.model / 'tokenizer.json').read_bytes()
        self.mutate_json('tokenizer.json', lambda d: d['added_tokens'][0].update(id=2))
        with self.assertRaisesRegex(C.PreflightError, '^special_token_identity$'):
            C.verify_metadata(self.model, self.selection)
        (self.model / 'tokenizer.json').write_bytes(original)
        self.mutate_json('tokenizer.json', lambda d: d.update(truncation={'max_length': 32}))
        with self.assertRaisesRegex(C.PreflightError, '^tokenizer_implicit_length_change$'):
            C.verify_metadata(self.model, self.selection)

    def test_all_rows_reserve_their_full_component_budget(self):
        profile = selected()
        profile['tokenizer']['selected_context_limit_tokens'] = 288
        rows, summary = C.measure_requests(synthetic_requests(), profile, C.manual_render,
                                           lambda _: [1] * 32)
        self.assertTrue(all(row['context_fit'] for row in rows))
        self.assertEqual(summary['q3_grounded_response']['max_prompt_plus_generation_tokens'], 288)
        rows, _ = C.measure_requests(synthetic_requests(), profile, C.manual_render,
                                     lambda _: [1] * 33)
        self.assertTrue(all(row['context_fit'] for row in rows[:50]))
        self.assertFalse(any(row['context_fit'] for row in rows[50:]))

    def test_different_template_render_is_rejected(self):
        with self.assertRaisesRegex(C.PreflightError, '^template_render_disagreement$'):
            C.measure_requests(synthetic_requests(), selected(),
                               lambda messages: C.manual_render(messages) + '\n', lambda _: [1])

    def test_missing_duplicate_or_wrong_budget_is_rejected(self):
        requests = synthetic_requests()
        with self.assertRaisesRegex(C.PreflightError, '^request_count$'):
            C.measure_requests(requests[:-1], selected(), C.manual_render, lambda _: [1])
        changed = copy.deepcopy(requests)
        changed[-1]['input_id'] = changed[0]['input_id']
        with self.assertRaisesRegex(C.PreflightError, '^duplicate_input_id$'):
            C.measure_requests(changed, selected(), C.manual_render, lambda _: [1])
        changed = copy.deepcopy(requests)
        changed[50]['max_new_tokens'] = 32
        with self.assertRaisesRegex(C.PreflightError, '^component_generation_budget$'):
            C.measure_requests(changed, selected(), C.manual_render, lambda _: [1])

    def test_invalid_token_ids_and_boolean_are_rejected(self):
        for ids in ([], [True], [-1], [151936], [1.0]):
            with self.subTest(ids=ids):
                with self.assertRaisesRegex(C.PreflightError, '^token_id_bounds$'):
                    C.measure_requests(synthetic_requests(), selected(), C.manual_render, lambda _: ids)

    def test_report_never_promotes_input_fit_to_runtime_or_gate_pass(self):
        with mock.patch.object(C, 'load_selection', return_value=selected()), \
             mock.patch.object(C, 'verify_metadata', return_value={'verified_files': [], 'chat_template': '', 'tokenizer_json': ''}), \
             mock.patch.object(C, 'load_workload', return_value={'requests': synthetic_requests()}), \
             mock.patch.object(C, 'load_backend', return_value=(C.manual_render, lambda _: [1])):
            report = C.run_preflight(ROOT, self.model, self.root)
        self.assertEqual(report['status'], 'INPUT_COMPATIBLE')
        for field in ('inference_executed', 'model_weights_loaded', 'model_weights_bytes_verified',
                      'runtime_memory_qualified', 'latency_measured', 'capture_authorized',
                      'release_applicability_established', 'production_gate_eligible'):
            self.assertIs(report[field], False)
        self.assertIsNone(report['metric_result'])
        self.assertEqual(report['authority_effect'], 'none')

    def test_cli_rejects_bad_selection_before_backend_and_preserves_output(self):
        profile = self.root / C.SELECTION_REL
        profile.parent.mkdir(parents=True)
        profile.write_bytes(b'{}\n')
        output = self.root / 'preflight.json'
        command = [sys.executable, '-I', str(TOOL), 'preflight', '--repo-root', str(self.root),
                   '--model-dir', str(self.model), '--dependency-dir', str(self.root), '--output', str(output)]
        result = subprocess.run(command, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'selection_digest_mismatch', result.stderr)
        self.assertFalse(output.exists())
        output.write_bytes(b'preserve this file')
        result = subprocess.run(command, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_bytes(), b'preserve this file')

    def test_strict_json_rejects_ambiguous_values(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":"\\ud800"}', b'\xef\xbb\xbf{}'):
            with self.subTest(raw=raw):
                with self.assertRaises(C.PreflightError):
                    C.strict_json(raw)

    def test_fetch_cannot_overwrite_and_has_no_weight_target(self):
        with mock.patch.object(C, 'urlopen', side_effect=AssertionError('network forbidden')):
            with self.assertRaisesRegex(C.PreflightError, '^output_exists$'):
                C.fetch_metadata(ROOT, self.model)
        self.assertEqual({r['path'] for r in C.metadata_rows(selected())}, C.METADATA_NAMES)
        self.assertNotIn('model.safetensors', C.METADATA_NAMES)


if __name__ == '__main__':
    unittest.main()
