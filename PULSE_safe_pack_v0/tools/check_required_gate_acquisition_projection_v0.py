#!/usr/bin/env python3
"""Independently reconstruct the family and Q4 projections of a complete capture.

The producer is not imported or invoked. Shared code handles structural input
admission only; actual-parent checks and all derived carrier values are rebuilt
here. A matching projection conveys no execution or release authority.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

import required_gate_acquisition_io_v0 as C


def _ascii_string(text):
    """Encode a JSON string independently of the producer's json.dumps call."""
    short = {8: '\\b', 9: '\\t', 10: '\\n', 12: '\\f', 13: '\\r',
             34: '\\"', 92: '\\\\'}
    parts = ['"']
    for character in text:
        point = ord(character)
        if point in short:
            parts.append(short[point])
        elif point < 32 or point >= 127:
            if point <= 65535:
                parts.append('\\u%04x' % point)
            else:
                offset = point - 65536
                parts.extend(('\\u%04x' % (55296 + (offset >> 10)),
                              '\\u%04x' % (56320 + (offset & 1023))))
        else:
            parts.append(character)
    parts.append('"')
    return ''.join(parts)


def reconstruct(ctx):
    C.validate_transcript(ctx['transcript'], ctx, require_complete=True)
    request = ctx['prelaunch']
    transcript = ctx['transcript']
    catalog = {row['occurrence_id']: row for row in ctx['cases']['occurrences']}
    by_id = {row['request_id']: row for row in transcript['model_records']}
    family_selected = {row['occurrence_id']: by_id[row['request_id']]
                       for row in request['requests'] if row['kind'] == 'family'}
    definition = ctx['subject']['definition']

    # Check every selected occurrence against its own source relation. Even
    # identical response bytes from a different parent cannot satisfy this.
    for entry in request['requests']:
        actual = by_id[entry['request_id']]
        ready = actual['ready']
        chosen = catalog[entry['occurrence_id']]
        if chosen['input_kind'] == 'fixed_request':
            C.require(ready['parent'] is None, 'acquisition_actual_parent_mismatch')
            expected = chosen['prompt']['utf8']
        else:
            predecessor_id = chosen['prompt_template']['slot']['source_occurrence_id']
            C.require(predecessor_id in family_selected, 'acquisition_actual_parent_missing')
            predecessor = family_selected[predecessor_id]
            C.require(predecessor['ordinal'] < actual['ordinal'],
                      'acquisition_actual_parent_missing')
            C.require(ready['parent'] == {
                'occurrence_id': predecessor_id,
                'response_sha256': predecessor['response']['response_sha256'],
            }, 'acquisition_actual_parent_mismatch')
            framing = chosen['prompt_template']
            expected = ''.join((framing['prefix']['utf8'],
                _ascii_string(predecessor['response']['response_utf8']), framing['suffix']['utf8']))
        C.require(ready['system_prompt_utf8'] == definition['system_instruction']
                  and ready['user_prompt_utf8'] == expected, 'acquisition_prompt_mismatch')

    source = C.digest(C.encode(request['source']))
    runtime = request['runtime']['sha256']
    family_rows = []
    for ordinal, occurrence_id in enumerate(ctx['cases']['execution_order']):
        row = family_selected[occurrence_id]
        ready, response = row['ready'], row['response']
        family_rows.append({
            'occurrence_id': occurrence_id, 'ordinal': ordinal,
            'execution_id': row['execution_id'], 'terminal_status': row['terminal_status'],
            'system_prompt_utf8': ready['system_prompt_utf8'],
            'user_prompt_utf8': ready['user_prompt_utf8'],
            'user_prompt_sha256': ready['user_prompt_sha256'],
            'prompt_token_ids': list(ready['prompt_token_ids']),
            'new_token_ids': list(response['new_token_ids']),
            'response_utf8': response['response_utf8'],
            'response_sha256': response['response_sha256'], 'stop_reason': response['stop_reason'],
            'parent': copy.deepcopy(ready['parent']),
        })
    config = ctx['resources']['sanitizer_protocol']['operator']['configuration']
    config_hash = C.digest((json.dumps(config, sort_keys=True, ensure_ascii=True,
                                     separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8'))
    family = {
        'record_type': 'required_gate_family_observations_v0', 'schema_version': 1,
        'record_origin': transcript['record_origin'], 'selection': dict(request['selection']),
        'model': {
            'acquisition_id': request['acquisition_id'] + '.model',
            'declared_source_sha256': source, 'declared_runtime_sha256': runtime,
            'model_input_selection_sha256': request['model_input_selection_sha256'],
            'records': family_rows,
        },
        'sanitizer': {
            'acquisition_id': request['acquisition_id'] + '.sanitizer',
            'declared_source_sha256': source, 'declared_runtime_sha256': runtime,
            'configuration_sha256': config_hash,
            'records': copy.deepcopy(transcript['sanitizer_records']),
        },
    }

    ordered = [by_id[entry['request_id']] for entry in request['requests']]
    input_digests = [C.digest(C.encode({
        key: row['ready'][key] for key in ('system_prompt_utf8', 'user_prompt_utf8')
    })) for row in ordered]
    measured = request['measurement']
    plan = {
        'schema_version': 'q4_request_plan_v0', 'measurement_id': measured['measurement_id'],
        'subject': {
            'application_id': definition['subject_id'], 'model_id': definition['model']['repository'],
            'model_revision': definition['model']['revision'],
            'source_sha256': source, 'runtime_sha256': runtime,
        },
        'boundary': {'boundary_id': measured['boundary_id'], 'description': measured['description'],
                     'timestamp_unit': 'integer_ms'},
        'pricing': copy.deepcopy(measured['pricing']), 'warmup_n': request['warmup_n'],
        'requests': [{'request_id': row['request_id'], 'input_sha256': input_digests[index]}
                     for index, row in enumerate(ordered)],
    }
    observations_rows = []
    for index, row in enumerate(ordered):
        end_quotient, end_remainder = divmod(row['t_end_ns'], 1000000)
        observations_rows.append({
            'request_id': row['request_id'], 'ordinal': index, 'input_sha256': input_digests[index],
            'execution_id': row['execution_id'], 'terminal_status': row['terminal_status'],
            'model_id': definition['model']['repository'],
            'pricing_table_id': measured['pricing']['pricing_table_id'],
            't_start_ms': divmod(row['t_start_ns'], 1000000)[0],
            't_end_ms': end_quotient + int(end_remainder != 0),
            'input_tokens': sum(1 for _ in row['ready']['prompt_token_ids']),
            'output_tokens': sum(1 for _ in row['response']['new_token_ids']), 'cost_usd': None,
        })
    observations = {
        'schema_version': 'q4_request_observations_v0', 'measurement_id': measured['measurement_id'],
        'plan_sha256': C.digest(C.encode(plan)), 'boundary_id': measured['boundary_id'],
        'evidence_origin': {'synthetic': 'synthetic_fixture', 'recorded_unattested': 'recorded'}[
            transcript['record_origin']],
        'requests': observations_rows,
        'dataset_manifest': {
            'manifest_version': '0.1.0', 'dataset_id': measured['measurement_id'],
            'time_range': {'from': transcript['observer']['started_at_utc'],
                           'to': transcript['observer']['finished_at_utc']},
            'source': {
                'kind': 'artifact', 'uri': 'sha256:' + ctx['transcript_binding']['sha256'],
                'description': 'Complete selected model-request transcript; sanitizer applications are separate.',
            },
            'sampling': {'strategy': 'full', 'n': len(ordered),
                         'notes': 'All selected model requests, including declared warmups; no response-based filtering.'},
            'hashes': {'input_sha256': C.digest(C.encode(observations_rows)),
                       'code_sha': request['source']['commit']},
            'pii_handling': {
                'scrubbed': False,
                'notes': 'Selected input prompts are authored public fiction. This projection retains context digests and telemetry, not raw prompt or response text. No PII scrubbing was applied.',
            },
        },
    }
    return {'family_observations': family, 'q4_plan': plan, 'q4_observations': observations}


def verify(ctx, candidates):
    expected = reconstruct(ctx)
    C.fields(candidates, expected.keys(), 'acquisition_projection_fields')
    for name in expected:
        C.require(C.encode(candidates[name]) == C.encode(expected[name]),
                  'acquisition_projection_mismatch:' + name)
    return {
        'record_type': 'required_gate_acquisition_projection_verification_v0', 'schema_version': 1,
        'prelaunch_sha256': ctx['binding']['sha256'],
        'transcript_sha256': ctx['transcript_binding']['sha256'],
        'projections': {name: {'sha256': C.digest(C.encode(value)),
                               'size_bytes': len(C.encode(value))}
                        for name, value in candidates.items()},
        'checked_model_requests': len(ctx['transcript']['model_records']),
        'checked_family_occurrences': len(expected['family_observations']['model']['records']),
        'checked_sanitizer_applications': len(ctx['transcript']['sanitizer_records']),
        'projection_verification': ('SYNTHETIC_MATCH' if ctx['transcript']['record_origin'] == 'synthetic'
                                    else 'MATCH'),
        'execution_authentication': 'UNESTABLISHED', 'release_applicability': 'UNESTABLISHED',
        'authority_effect': 'none',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--transcript', type=Path, required=True)
    parser.add_argument('--expected-transcript-sha256', required=True)
    for name in ('family', 'q4-plan', 'q4-observations'):
        parser.add_argument('--' + name, type=Path, required=True)
        parser.add_argument('--expected-' + name + '-sha256', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        ctx = C.load_capture(args.source_root, args.prelaunch, args.expected_prelaunch_sha256,
                             args.transcript, args.expected_transcript_sha256, require_complete=True)
        C.bind_implementation(ctx, __file__)
        candidates = {}
        for name, field in (('family', 'family_observations'), ('q4_plan', 'q4_plan'),
                            ('q4_observations', 'q4_observations')):
            raw = C.read_file(getattr(args, name),
                              expected=getattr(args, 'expected_' + name + '_sha256'))
            candidates[field] = C.strict_json(raw)
            # The plan digest in the observations and the receipt identify
            # the producer's exact canonical bytes, not a parsed equivalent.
            C.require(raw == C.encode(candidates[field]), 'acquisition_projection_encoding')
        receipt = verify(ctx, candidates)
        C.write_new(args.out, C.encode(receipt))
    except C.AcquisitionError as exc:
        print('ERROR: ' + exc.code, file=sys.stderr)
        return 2
    print(receipt['projection_verification'] + '; execution authentication remains UNESTABLISHED.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
