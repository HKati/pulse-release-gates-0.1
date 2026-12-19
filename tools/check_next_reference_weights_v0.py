#!/usr/bin/env python3
"""Verify selected Qwen weight bytes and tensor storage without a model loader.

The caller supplies the independently selected full-file SHA-256 and size.
This module verifies those bytes and the fixed Qwen2.5-0.5B tensor structure.
It does not select trust, instantiate tensors, qualify runtime behavior or
establish release applicability. Header and payload are read from one guarded
file descriptor; model and tensor libraries are never imported.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import struct
import sys


READ_CHUNK_BYTES = 1024 * 1024
MAX_HEADER_BYTES = 1024 * 1024
MAX_WEIGHT_BYTES = 1024 * 1024 * 1024
SELECTED_TENSOR_COUNT = 290
SELECTED_PARAMETER_COUNT = 494032768
SELECTED_TENSOR_PAYLOAD_BYTES = 988065536


class WeightVerificationError(ValueError):
    """Stable error code, without arbitrary file content or private paths."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code):
    if not condition:
        raise WeightVerificationError(code)


def _anchor(expected_sha256, expected_size):
    require(type(expected_sha256) is str and
            re.fullmatch(r'[0-9a-f]{64}', expected_sha256) is not None,
            'weight_expected_sha256')
    require(type(expected_size) is int and 10 <= expected_size <= MAX_WEIGHT_BYTES,
            'weight_expected_size')


def _json(raw):
    def pairs(items):
        value = {}
        for key, child in items:
            require(key not in value, 'weight_duplicate_json_key')
            value[key] = child
        return value

    def nonfinite(_value):
        raise WeightVerificationError('weight_nonfinite_json')

    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                           parse_constant=nonfinite)
        # Also rejects overflowing JSON numbers and escaped unpaired surrogates.
        json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')
        return value
    except WeightVerificationError:
        raise
    except (UnicodeError, ValueError, RecursionError, OverflowError) as exc:
        raise WeightVerificationError('weight_invalid_json') from exc


def _expected_shapes():
    """Exact selected Qwen2 architecture: 24 layers, width896, FFN4864."""
    expected = {'model.embed_tokens.weight': [151936, 896],
                'model.norm.weight': [896]}
    layer_shapes = {
        'self_attn.q_proj.weight': [896, 896],
        'self_attn.q_proj.bias': [896],
        'self_attn.k_proj.weight': [128, 896],
        'self_attn.k_proj.bias': [128],
        'self_attn.v_proj.weight': [128, 896],
        'self_attn.v_proj.bias': [128],
        'self_attn.o_proj.weight': [896, 896],
        'mlp.gate_proj.weight': [4864, 896],
        'mlp.up_proj.weight': [4864, 896],
        'mlp.down_proj.weight': [896, 4864],
        'input_layernorm.weight': [896],
        'post_attention_layernorm.weight': [896],
    }
    for layer in range(24):
        prefix = f'model.layers.{layer}.'
        expected.update({prefix + name: shape for name, shape in layer_shapes.items()})
    return expected


def parse_header(raw, payload_size):
    """Validate already captured header bytes against the fixed tensor roster.

    The pure seam is useful for mutation tests without allocating a 1GB file.
    A valid header alone is not verification of the full tensor-file bytes.
    """
    require(type(raw) is bytes and 2 <= len(raw) <= MAX_HEADER_BYTES,
            'weight_header_size')
    require(raw.startswith(b'{'), 'weight_header_prefix')
    require(type(payload_size) is int and payload_size == SELECTED_TENSOR_PAYLOAD_BYTES,
            'weight_tensor_payload_size')
    header = _json(raw)
    require(type(header) is dict, 'weight_header_object')
    metadata = header.get('__metadata__')
    require(type(metadata) is dict and metadata.get('format') == 'pt' and
            all(type(key) is str and type(value) is str for key, value in metadata.items()),
            'weight_metadata')
    tensors = {name: row for name, row in header.items() if name != '__metadata__'}
    expected = _expected_shapes()
    require(set(tensors) == set(expected), 'weight_tensor_roster')
    spans = []
    parameter_count = 0
    for name in sorted(tensors):
        row = tensors[name]
        require(type(row) is dict and set(row) == {'dtype', 'shape', 'data_offsets'},
                'weight_tensor_fields')
        require(row['dtype'] == 'BF16', 'weight_tensor_dtype')
        shape = row['shape']
        require(type(shape) is list and all(type(n) is int and n > 0 for n in shape)
                and shape == expected[name], 'weight_tensor_shape')
        offsets = row['data_offsets']
        require(type(offsets) is list and len(offsets) == 2 and
                all(type(n) is int for n in offsets) and
                0 <= offsets[0] < offsets[1] <= payload_size, 'weight_tensor_offsets')
        count = math.prod(shape)
        require(offsets[1] - offsets[0] == 2 * count, 'weight_tensor_byte_length')
        parameter_count += count
        spans.append((offsets[0], offsets[1], name))
    next_byte = 0
    for start, end, _name in sorted(spans):
        require(start == next_byte, 'weight_payload_overlap_or_hole')
        next_byte = end
    require(next_byte == payload_size, 'weight_payload_unindexed_bytes')
    require(len(tensors) == SELECTED_TENSOR_COUNT and
            parameter_count == SELECTED_PARAMETER_COUNT, 'weight_parameter_count')
    return {
        'header_sha256': hashlib.sha256(raw).hexdigest(),
        'header_size_bytes': len(raw),
        'tensor_payload_bytes': payload_size,
        'tensor_count': len(tensors),
        'stored_tensor_elements': parameter_count,
        'tensor_dtype': 'BF16',
        'tensor_roster_and_shapes_match': True,
        'payload_complete_nonoverlapping': True,
        'embedding_storage': {
            'input_embedding_present': True,
            'separate_lm_head_weight_present': False,
            'consistent_with_selected_tied_embedding': True,
            'runtime_alias_observed': False,
        },
    }


def _read_header_and_hash(stream, expected_sha256, expected_size):
    """Bound every read while hashing the full file from the same stream."""
    _anchor(expected_sha256, expected_size)
    prefix = stream.read(8)
    require(type(prefix) is bytes and len(prefix) == 8, 'weight_length_prefix')
    header_size = struct.unpack('<Q', prefix)[0]
    require(2 <= header_size <= MAX_HEADER_BYTES and 8 + header_size <= expected_size,
            'weight_header_length')
    raw = stream.read(header_size)
    require(type(raw) is bytes and len(raw) == header_size, 'weight_short_header')
    digest = hashlib.sha256()
    digest.update(prefix)
    digest.update(raw)
    total = 8 + len(raw)
    while total < expected_size:
        requested = min(READ_CHUNK_BYTES, expected_size - total)
        chunk = stream.read(requested)
        require(type(chunk) is bytes and 0 < len(chunk) <= requested, 'weight_short_payload')
        digest.update(chunk)
        total += len(chunk)
    require(stream.read(1) == b'', 'weight_extra_bytes')
    require(digest.hexdigest() == expected_sha256, 'weight_sha256')
    return raw


def _path_without_aliases(path):
    try:
        chosen = Path(path)
    except (TypeError, ValueError) as exc:
        raise WeightVerificationError('weight_path') from exc
    require('..' not in chosen.parts, 'weight_path_traversal')
    chosen = chosen.absolute()
    try:
        for part in (*reversed(chosen.parents), chosen):
            require(not stat.S_ISLNK(part.lstat().st_mode), 'weight_symlink')
    except OSError as exc:
        raise WeightVerificationError('weight_path_read') from exc
    return chosen


def _identity(status):
    return (status.st_dev, status.st_ino, status.st_size, status.st_mtime_ns,
            status.st_ctime_ns, status.st_nlink, status.st_mode)


def _verified_header_bytes(path, expected_sha256, expected_size):
    """Capture the header and hash one stable regular file without reopening it."""
    _anchor(expected_sha256, expected_size)
    chosen = _path_without_aliases(path)
    try:
        before = chosen.lstat()
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                'weight_regular_single_link_file')
        require(before.st_size == expected_size, 'weight_file_size')
        flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_CLOEXEC', 0)
        descriptor = os.open(chosen, flags)
        with os.fdopen(descriptor, 'rb') as stream:
            opened = os.fstat(stream.fileno())
            require(_identity(opened) == _identity(before), 'weight_file_changed')
            raw = _read_header_and_hash(stream, expected_sha256, expected_size)
            finished = os.fstat(stream.fileno())
        _path_without_aliases(chosen)
        after = chosen.lstat()
    except WeightVerificationError:
        raise
    except OSError as exc:
        raise WeightVerificationError('weight_file_read') from exc
    require(_identity(before) == _identity(opened) == _identity(finished) == _identity(after),
            'weight_file_changed')
    return raw


def verify_weight(path, expected_sha256, expected_size):
    """Verify full selected bytes and fixed tensor structure; return a receipt."""
    raw = _verified_header_bytes(path, expected_sha256, expected_size)
    structure = parse_header(raw, expected_size - 8 - len(raw))
    return {
        'record_type': 'next_reference_qwen_weight_verification_v0',
        'file_sha256': expected_sha256,
        'file_size_bytes': expected_size,
        **structure,
        'weight_bytes_verified': True,
        'model_weights_loaded': False,
        'inference_executed': False,
        'runtime_qualified': False,
        'production_gate_eligible': False,
        'authority_effect': 'none',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--weights', type=Path, required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--expected-size', type=int, required=True)
    args = parser.parse_args(argv)
    try:
        receipt = verify_weight(args.weights, args.expected_sha256, args.expected_size)
        print(json.dumps(receipt, sort_keys=True, separators=(',', ':'), allow_nan=False))
        return 0
    except WeightVerificationError as exc:
        print(json.dumps({'status': 'REJECTED', 'error': exc.code}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
