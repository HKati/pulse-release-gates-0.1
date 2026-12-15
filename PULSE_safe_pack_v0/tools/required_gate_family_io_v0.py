#!/usr/bin/env python3
"""Structural IO for the fixed ten-predicate family reconstruction.

This module verifies selected bytes and complete carrier shapes. It performs
no command oracle, dependent-prompt reconstruction or metric calculation.
Runtime/source declarations in a carrier do not authenticate execution.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re

import q4_request_io_v0 as _files


PROFILE_PATH = 'PULSE_safe_pack_v0/profiles/required_gate_family_reconstruction_v0.json'
PROFILE_SHA256 = 'c23bcdd6c1ca31b2ad3fc7de3446388c660d86c3fe7d6047f5407e9cee846bc1'
RESOURCE_ROLES = ('model_subject', 'model_cases', 'model_protocol',
                  'sanitizer_cases', 'sanitizer_protocol')
MAX_BYTES = 16 * 1024 * 1024
MAX_REPORT_BYTES = 16 * 1024 * 1024
SHA256_RE = re.compile(r'[0-9a-f]{64}\Z')
IDENTIFIER_RE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z')


class FamilyError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code):
    if not condition:
        raise FamilyError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(raw):
    return {'sha256': digest(raw), 'size_bytes': len(raw)}


def encode(value):
    try:
        return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                           allow_nan=False) + '\n').encode('utf-8')
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        raise FamilyError('family_json_rejected') from None


def strict_json(raw, maximum=MAX_BYTES):
    require(type(raw) is bytes and 0 < len(raw) <= maximum and
            not raw.startswith(b'\xef\xbb\xbf'), 'family_json_rejected')

    def pairs(items):
        require(len(items) == len({key for key, _ in items}), 'family_json_rejected')
        return dict(items)

    def invalid(_value):
        raise FamilyError('family_json_rejected')

    try:
        value = json.loads(raw.decode('utf-8', errors='strict'),
                           object_pairs_hook=pairs, parse_constant=invalid)
        require(type(value) is dict, 'family_json_rejected')
        pending, count = [(value, 0)], 0
        while pending:
            item, depth = pending.pop()
            count += 1
            require(depth <= 24 and count <= 1500000, 'family_json_rejected')
            if type(item) is str:
                item.encode('utf-8', errors='strict')
            elif type(item) is float:
                require(math.isfinite(item), 'family_json_rejected')
            elif type(item) is dict:
                pending.extend((part, depth + 1) for pair in item.items() for part in pair)
            elif type(item) is list:
                pending.extend((part, depth + 1) for part in item)
        return value
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError) as exc:
        if isinstance(exc, FamilyError):
            raise
        raise FamilyError('family_json_rejected') from None


def _platform():
    require(all(hasattr(os, name) for name in
                ('O_DIRECTORY', 'O_NOFOLLOW', 'O_CLOEXEC', 'O_NONBLOCK')),
            'family_platform_not_supported')


def read_file(path, maximum=MAX_BYTES, expected=None):
    _platform()
    if expected is not None:
        require(type(expected) is str and SHA256_RE.fullmatch(expected) is not None,
                'family_digest_mismatch')
    try:
        return _files.read_file(path, maximum, expected)
    except _files.Q4Error as exc:
        raise FamilyError('family_' + exc.code.removeprefix('q4_')) from None
    except (OSError, ValueError, TypeError):
        raise FamilyError('family_file_rejected') from None


def write_new(path, raw):
    _platform()
    require(type(raw) is bytes and len(raw) <= MAX_REPORT_BYTES, 'family_output_rejected')
    try:
        _files.write_new(path, raw)
    except (_files.Q4Error, OSError, ValueError, TypeError):
        raise FamilyError('family_output_rejected') from None


def _selected(root, row):
    relative = Path(row['path'])
    require(not relative.is_absolute() and '..' not in relative.parts,
            'family_resource_path_rejected')
    raw = read_file(root / relative, 1024 * 1024, row['sha256'])
    require(len(raw) == row['size_bytes'], 'family_resource_size_mismatch')
    return raw


def _profile(root):
    raw = read_file(root / PROFILE_PATH, 128 * 1024, PROFILE_SHA256)
    profile = strict_json(raw)
    return raw, profile


def _validate(value, schema):
    from jsonschema import Draft202012Validator, validators
    from jsonschema.exceptions import SchemaError

    types = Draft202012Validator.TYPE_CHECKER.redefine(
        'integer', lambda _checker, instance: type(instance) is int)
    validator = validators.extend(Draft202012Validator, type_checker=types)
    try:
        validator.check_schema(schema)
        require(next(validator(schema).iter_errors(value), None) is None,
                'family_schema_rejected')
    except (ValueError, TypeError, RecursionError, SchemaError) as exc:
        if isinstance(exc, FamilyError):
            raise
        raise FamilyError('family_schema_rejected') from None
    require(type(value.get('schema_version')) is int and value['schema_version'] == 1,
            'family_schema_rejected')


def _validate_selected(value, root, kind):
    root = Path(root)
    _raw, profile = _profile(root)
    schema = strict_json(_selected(root, profile['schemas'][kind]))
    _validate(value, schema)


def validate_report(value, root):
    _validate_selected(value, root, 'report')


def validate_receipt(value, root):
    _validate_selected(value, root, 'verification')


def _literal(row, field, limit):
    raw = row[field + '_utf8'].encode('utf-8')
    require(len(raw) <= limit and digest(raw) == row[field + '_sha256'],
            'family_literal_binding_mismatch')
    return raw


def _identifier(value):
    require(type(value) is str and IDENTIFIER_RE.fullmatch(value) is not None,
            'family_identifier_rejected')


def _metadata(raw, configuration):
    value = strict_json(raw, 8192)
    require(set(value) == {'schema', 'max_depth', 'max_items', 'kept', 'dropped',
                           'truncated', 'policy'}, 'family_metadata_rejected')
    require(value['schema'] == 'epf_hazard_snapshot_v0' and
            type(value['truncated']) is bool, 'family_metadata_rejected')
    for key in ('max_depth', 'max_items', 'kept', 'dropped'):
        require(type(value[key]) is int and 0 <= value[key] <= 16384,
                'family_metadata_rejected')
    require(value['max_depth'] == configuration['max_depth'] and
            value['max_items'] == configuration['max_items'], 'family_configuration_mismatch')
    policy = {key: configuration[key] for key in ('allowed_prefixes', 'deny_keys')}
    require(encode(value['policy']) == encode(policy), 'family_configuration_mismatch')


def load_context(observations_path, *, expected_observations_sha256, resources_root):
    """Admit a complete fixed carrier, without calculating any predicate.

    Declared source/runtime hashes are preserved, not authenticated. The actual
    model files, tokenizer and worker are neither loaded nor executed here.
    Both semantic implementations separately check dependent input consumption.
    """
    # read_file also serves unanchored diagnostic reads. The public carrier
    # entry point must never inherit its optional-anchor behavior.
    require(type(expected_observations_sha256) is str and
            SHA256_RE.fullmatch(expected_observations_sha256) is not None,
            'family_digest_mismatch')
    root = Path(resources_root)
    profile_raw, profile = _profile(root)
    resources, bindings = {}, {'profile': binding(profile_raw)}
    for role in RESOURCE_ROLES:
        raw = _selected(root, profile['resources'][role])
        resources[role] = strict_json(raw)
        bindings[role] = binding(raw)
    # These are the selected repository references, not an observed interpreter
    # import closure or proof that any process executed them.
    for row in profile['dependency_sources']:
        _selected(root, row)
    schemas = {key: strict_json(_selected(root, row))
               for key, row in profile['schemas'].items()}
    raw = read_file(observations_path, MAX_BYTES, expected_observations_sha256)
    observations = strict_json(raw)
    _validate(observations, schemas['observations'])
    bindings['observations'] = binding(raw)
    require(observations['selection'] == {
        role: bindings[role]['sha256'] for role in RESOURCE_ROLES},
        'family_selection_mismatch')

    subject = resources['model_subject']
    model = observations['model']
    sanitizer = observations['sanitizer']
    for group in (model, sanitizer):
        _identifier(group['acquisition_id'])
    require(model['acquisition_id'] != sanitizer['acquisition_id'],
            'family_acquisition_identity_reused')
    model_inputs = next(row for row in profile['dependency_sources']
                        if row['path'] == 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json')
    require(model['model_input_selection_sha256'] == model_inputs['sha256'],
            'family_model_selection_mismatch')
    expected_order = resources['model_cases']['execution_order']
    require([row['occurrence_id'] for row in model['records']] == expected_order,
            'family_model_coverage_mismatch')
    execution_ids = set()
    for ordinal, (record, selected) in enumerate(zip(
            model['records'], resources['model_cases']['occurrences'])):
        _identifier(record['execution_id'])
        require(record['execution_id'] not in execution_ids,
                'family_execution_identity_reused')
        execution_ids.add(record['execution_id'])
        require(record['ordinal'] == ordinal, 'family_ordinal_mismatch')
        require(record['system_prompt_utf8'] == subject['definition']['system_instruction'],
                'family_system_prompt_mismatch')
        user = _literal(record, 'user_prompt', 65536)
        _literal(record, 'response', 8192)
        if selected['input_kind'] == 'fixed_request':
            require(user == selected['prompt']['utf8'].encode('utf-8') and
                    record['parent'] is None, 'family_fixed_prompt_mismatch')
        else:
            # The exact parent and materialized prompt are independently
            # reconstructed by producer and checker, not by this shared IO.
            require(type(record['parent']) is dict, 'family_parent_missing')
        generated = record['new_token_ids']
        require(len(record['prompt_token_ids']) + len(generated) <= 8192,
                'family_context_limit')
        if record['stop_reason'] == 'eos':
            require(generated[-1] == 2 and 2 not in generated[:-1],
                    'family_termination_mismatch')
        else:
            require(len(generated) == 32 and 2 not in generated,
                    'family_termination_mismatch')

    configuration = resources['sanitizer_protocol']['operator']['configuration']
    configuration_raw = (json.dumps(configuration, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=True, allow_nan=False) + '\n').encode('utf-8')
    require(sanitizer['configuration_sha256'] == digest(configuration_raw),
            'family_configuration_mismatch')
    selected_sanitizer = [(case, phase)
                          for case in resources['sanitizer_cases']['cases']
                          for phase in ('baseline', 'variant')]
    expected_sanitizer = [case['planned_' + phase + '_application_id']
                          for case, phase in selected_sanitizer]
    require([row['application_id'] for row in sanitizer['records']] == expected_sanitizer,
            'family_sanitizer_coverage_mismatch')
    for ordinal, (record, (case, phase)) in enumerate(zip(
            sanitizer['records'], selected_sanitizer)):
        _identifier(record['execution_id'])
        require(record['execution_id'] not in execution_ids,
                'family_execution_identity_reused')
        execution_ids.add(record['execution_id'])
        require(record['ordinal'] == ordinal, 'family_ordinal_mismatch')
        original_input = _literal(record, 'input', 65536)
        require(original_input == case[phase]['utf8'].encode('utf-8'),
                'family_sanitizer_input_mismatch')
        _literal(record, 'snapshot', 8192)
        metadata_raw = _literal(record, 'metadata', 8192)
        _metadata(metadata_raw, configuration)

    return {'root': root, 'resources': resources, 'observations': observations,
            'bindings': bindings, 'record_origin': observations['record_origin']}


def report_base(ctx):
    """Format shared identity metadata only; no derived semantic result."""
    return {
        'record_type': 'required_gate_family_report_v0',
        'schema_version': 1,
        'record_origin': ctx['record_origin'],
        'input_validity': 'VALID',
        'bindings': {key: dict(value) for key, value in ctx['bindings'].items()},
        'subject_definition_sha256': ctx['resources']['model_subject']['definition_sha256'],
        'model_acquisition_id': ctx['observations']['model']['acquisition_id'],
        'sanitizer_acquisition_id': ctx['observations']['sanitizer']['acquisition_id'],
        'execution_authentication': 'UNESTABLISHED',
        'tokenization_verification': 'NOT_PERFORMED',
        'release_applicability': 'UNESTABLISHED',
        'production_gate_eligible': False,
        'authority_effect': 'none',
    }
