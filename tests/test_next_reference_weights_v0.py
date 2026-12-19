#!/usr/bin/env python3
"""Offline selected-header mutations and bounded-stream/file regressions."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/check_next_reference_weights_v0.py'
FIXTURE = ROOT / 'tests/fixtures/next_reference_runtime_v0/qwen_safetensors_header.json'
HEADER_SHA256 = 'bd808652be103f0e4e29786b9aa8829e0f38607880486926c7246ee2de577a76'
WEIGHT_SHA256 = 'fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe'
WEIGHT_SIZE = 988097824
spec = importlib.util.spec_from_file_location('next_reference_weight_under_test', TOOL)
assert spec is not None and spec.loader is not None
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)


def encoded(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False).encode('utf-8')


def synthetic_file(payload=b'explicit synthetic payload'):
    header = b'{}'
    return struct.pack('<Q', len(header)) + header + payload


class WeightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header_raw = FIXTURE.read_bytes()
        assert len(cls.header_raw) == 32280
        assert hashlib.sha256(cls.header_raw).hexdigest() == HEADER_SHA256
        cls.header = json.loads(cls.header_raw)

    def mutated(self):
        return copy.deepcopy(self.header)

    def reject_header(self, value, code):
        with self.assertRaisesRegex(W.WeightVerificationError, '^' + code + '$'):
            W.parse_header(encoded(value), W.SELECTED_TENSOR_PAYLOAD_BYTES)

    def test_exact_recorded_header_and_complete_tensor_storage(self):
        result = W.parse_header(self.header_raw, W.SELECTED_TENSOR_PAYLOAD_BYTES)
        self.assertEqual(result['header_sha256'], HEADER_SHA256)
        self.assertEqual(result['header_size_bytes'], 32280)
        self.assertEqual(result['tensor_count'], 290)
        self.assertEqual(result['stored_tensor_elements'], 494032768)
        self.assertEqual(result['tensor_payload_bytes'], 988065536)
        self.assertEqual(result['tensor_dtype'], 'BF16')
        self.assertTrue(result['payload_complete_nonoverlapping'])
        self.assertFalse(result['embedding_storage']['separate_lm_head_weight_present'])
        self.assertFalse(result['embedding_storage']['runtime_alias_observed'])
        self.assertNotIn('weight_bytes_verified', result)

    def test_missing_bias_unexpected_head_and_extra_tensor_reject(self):
        missing = self.mutated()
        del missing['model.layers.0.self_attn.q_proj.bias']
        self.reject_header(missing, 'weight_tensor_roster')
        for name in ('lm_head.weight', 'unselected_tensor'):
            with self.subTest(name=name):
                extra = self.mutated()
                extra[name] = copy.deepcopy(extra['model.embed_tokens.weight'])
                self.reject_header(extra, 'weight_tensor_roster')

    def test_same_element_count_wrong_matrix_shape_rejects(self):
        changed = self.mutated()
        changed['model.layers.0.self_attn.q_proj.weight']['shape'] = [448, 1792]
        self.reject_header(changed, 'weight_tensor_shape')

    def test_wrong_dtype_and_extra_tensor_field_reject(self):
        changed = self.mutated()
        changed['model.norm.weight']['dtype'] = 'F16'
        self.reject_header(changed, 'weight_tensor_dtype')
        changed = self.mutated()
        changed['model.norm.weight']['source'] = 'unselected'
        self.reject_header(changed, 'weight_tensor_fields')

    def test_boolean_float_and_negative_dimensions_reject(self):
        for shape in ([True], [896.0], [-896]):
            with self.subTest(shape=shape):
                changed = self.mutated()
                changed['model.norm.weight']['shape'] = shape
                self.reject_header(changed, 'weight_tensor_shape')

    def test_boolean_negative_reversed_and_out_of_bounds_offsets_reject(self):
        for offsets in ([False, 1792], [-2, 1790], [1792, 0],
                        [W.SELECTED_TENSOR_PAYLOAD_BYTES, W.SELECTED_TENSOR_PAYLOAD_BYTES + 1792]):
            with self.subTest(offsets=offsets):
                changed = self.mutated()
                changed['model.norm.weight']['data_offsets'] = offsets
                self.reject_header(changed, 'weight_tensor_offsets')

    def test_wrong_byte_length_rejects(self):
        changed = self.mutated()
        changed['model.norm.weight']['data_offsets'][1] -= 2
        self.reject_header(changed, 'weight_tensor_byte_length')

    def test_holes_and_overlaps_reject_even_with_correct_tensor_lengths(self):
        ordered = sorted((row['data_offsets'][0], name) for name, row in self.header.items()
                         if name != '__metadata__')
        name = ordered[1][1]
        for delta in (-2, 2):
            with self.subTest(delta=delta):
                changed = self.mutated()
                changed[name]['data_offsets'] = [x + delta for x in changed[name]['data_offsets']]
                self.reject_header(changed, 'weight_payload_overlap_or_hole')

    def test_metadata_requires_torch_format_and_string_values(self):
        for metadata in ({'format': 'tf'}, {'format': 'pt', 'unselected': 1}, None):
            with self.subTest(metadata=metadata):
                changed = self.mutated()
                changed['__metadata__'] = metadata
                self.reject_header(changed, 'weight_metadata')

    def test_header_size_prefix_and_payload_bounds(self):
        vectors = [(b'', W.SELECTED_TENSOR_PAYLOAD_BYTES, 'weight_header_size'),
                   (b'{' + b' ' * W.MAX_HEADER_BYTES, W.SELECTED_TENSOR_PAYLOAD_BYTES, 'weight_header_size'),
                   (b'\xef\xbb\xbf{}', W.SELECTED_TENSOR_PAYLOAD_BYTES, 'weight_header_prefix'),
                   (self.header_raw, True, 'weight_tensor_payload_size'),
                   (self.header_raw, W.SELECTED_TENSOR_PAYLOAD_BYTES + 1, 'weight_tensor_payload_size')]
        for raw, size, code in vectors:
            with self.subTest(code=code):
                with self.assertRaisesRegex(W.WeightVerificationError, '^' + code + '$'):
                    W.parse_header(raw, size)

    def test_duplicate_nonfinite_surrogate_and_invalid_utf8_json_reject(self):
        vectors = [(b'{"a":1,"a":2}', 'weight_duplicate_json_key'),
                   (b'{"a":NaN}', 'weight_nonfinite_json'),
                   (b'{"a":1e9999}', 'weight_invalid_json'),
                   (b'{"a":"\\ud800"}', 'weight_invalid_json'),
                   (b'{"a":"\xff"}', 'weight_invalid_json')]
        for raw, code in vectors:
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(W.WeightVerificationError, '^' + code + '$'):
                    W.parse_header(raw, W.SELECTED_TENSOR_PAYLOAD_BYTES)

    def test_stream_hash_reads_no_more_than_one_mib(self):
        raw = synthetic_file(b'x' * (2 * W.READ_CHUNK_BYTES + 37))
        class ObservedStream(io.BytesIO):
            def __init__(self, value):
                super().__init__(value)
                self.requested = []
            def read(self, size=-1):
                self.requested.append(size)
                if not 0 <= size <= W.READ_CHUNK_BYTES:
                    raise AssertionError('unbounded read')
                return super().read(size)
        stream = ObservedStream(raw)
        header = W._read_header_and_hash(stream, hashlib.sha256(raw).hexdigest(), len(raw))
        self.assertEqual(header, b'{}')
        self.assertGreaterEqual(stream.requested.count(W.READ_CHUNK_BYTES), 2)

    def test_large_header_length_rejects_before_allocation(self):
        raw = struct.pack('<Q', W.MAX_HEADER_BYTES + 1) + b'{}'
        with self.assertRaisesRegex(W.WeightVerificationError, '^weight_header_length$'):
            W._read_header_and_hash(io.BytesIO(raw), hashlib.sha256(raw).hexdigest(), len(raw))

    def test_short_prefix_short_payload_extra_byte_and_wrong_digest_reject(self):
        raw = synthetic_file()
        sha = hashlib.sha256(raw).hexdigest()
        vectors = [(raw[:7], sha, len(raw), 'weight_length_prefix'),
                   (raw[:-1], sha, len(raw), 'weight_short_payload'),
                   (raw + b'X', sha, len(raw), 'weight_extra_bytes'),
                   (raw, '0' * 64, len(raw), 'weight_sha256')]
        for data, expected, size, code in vectors:
            with self.subTest(code=code):
                with self.assertRaisesRegex(W.WeightVerificationError, '^' + code + '$'):
                    W._read_header_and_hash(io.BytesIO(data), expected, size)

    def test_external_anchors_are_required_and_bounded(self):
        for sha, size, code in ((None, 10, 'weight_expected_sha256'),
                                ('A' * 64, 10, 'weight_expected_sha256'),
                                ('0' * 64, True, 'weight_expected_size'),
                                ('0' * 64, W.MAX_WEIGHT_BYTES + 1, 'weight_expected_size')):
            with self.subTest(code=code, size=size):
                with self.assertRaisesRegex(W.WeightVerificationError, '^' + code + '$'):
                    W._read_header_and_hash(io.BytesIO(b''), sha, size)

    def test_real_file_guards_reject_aliases_and_wrong_size(self):
        with tempfile.TemporaryDirectory(prefix='qwen-weight-file-') as name:
            directory = Path(name)
            path = directory / 'synthetic.bin'
            raw = synthetic_file()
            path.write_bytes(raw)
            sha = hashlib.sha256(raw).hexdigest()
            self.assertEqual(W._verified_header_bytes(path, sha, len(raw)), b'{}')
            with self.assertRaisesRegex(W.WeightVerificationError, '^weight_file_size$'):
                W._verified_header_bytes(path, sha, len(raw) + 1)
            alias = directory / 'alias.bin'
            alias.symlink_to(path)
            with self.assertRaisesRegex(W.WeightVerificationError, '^weight_symlink$'):
                W._verified_header_bytes(alias, sha, len(raw))
            parent_alias = directory / 'linked-directory'
            parent_alias.symlink_to(directory, target_is_directory=True)
            with self.assertRaisesRegex(W.WeightVerificationError, '^weight_symlink$'):
                W._verified_header_bytes(parent_alias / path.name, sha, len(raw))
            hardlink = directory / 'hardlink.bin'
            os.link(path, hardlink)
            with self.assertRaisesRegex(W.WeightVerificationError, '^weight_regular_single_link_file$'):
                W._verified_header_bytes(path, sha, len(raw))

    def test_file_change_after_hashing_cannot_publish_verification(self):
        with tempfile.TemporaryDirectory(prefix='qwen-weight-change-') as name:
            path = Path(name) / 'synthetic.bin'
            raw = synthetic_file()
            path.write_bytes(raw)
            original_reader = W._read_header_and_hash
            def change_after_hash(stream, sha, size):
                result = original_reader(stream, sha, size)
                with path.open('ab') as changed:
                    changed.write(b'X')
                return result
            with mock.patch.object(W, '_read_header_and_hash', side_effect=change_after_hash):
                with self.assertRaisesRegex(W.WeightVerificationError, '^weight_file_changed$'):
                    W._verified_header_bytes(path, hashlib.sha256(raw).hexdigest(), len(raw))

    def test_complete_receipt_does_not_promote_bytes_to_runtime_or_authority(self):
        # Explicit test double for the expensive full-file read. Header is actual.
        with mock.patch.object(W, '_verified_header_bytes', return_value=self.header_raw) as reading:
            receipt = W.verify_weight('synthetic-file-seam', WEIGHT_SHA256, WEIGHT_SIZE)
        reading.assert_called_once_with('synthetic-file-seam', WEIGHT_SHA256, WEIGHT_SIZE)
        self.assertTrue(receipt['weight_bytes_verified'])
        self.assertEqual(receipt['file_sha256'], WEIGHT_SHA256)
        for field in ('model_weights_loaded', 'inference_executed', 'runtime_qualified',
                      'production_gate_eligible'):
            self.assertIs(receipt[field], False)
        self.assertEqual(receipt['authority_effect'], 'none')

    def test_cli_rejects_tiny_hash_matching_file_as_qwen(self):
        with tempfile.TemporaryDirectory(prefix='qwen-weight-cli-') as name:
            path = Path(name) / 'synthetic.bin'
            raw = synthetic_file()
            path.write_bytes(raw)
            result = subprocess.run([sys.executable, '-I', str(TOOL), '--weights', str(path),
                                     '--expected-sha256', hashlib.sha256(raw).hexdigest(),
                                     '--expected-size', str(len(raw))],
                                    capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b'')
            self.assertEqual(json.loads(result.stderr)['error'], 'weight_tensor_payload_size')


if __name__ == '__main__':
    unittest.main()
