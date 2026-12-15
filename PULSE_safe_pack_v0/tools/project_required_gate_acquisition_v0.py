#!/usr/bin/env python3
"""Project one complete selected acquisition into the existing family and Q4 carriers.

This operation preserves observed bytes. It neither runs a model nor certifies
execution, tokenizer correctness, resource provenance, or release applicability.
The separately checked token receipt is not an input to this projection.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

import required_gate_acquisition_io_v0 as C


def project(ctx):
    """Reconstruct actual inputs and preserve the complete selected roster."""
    selected = ctx['prelaunch']
    capture = ctx['transcript']
    C.validate_transcript(capture, ctx, require_complete=True)
    cases = {item['occurrence_id']: item for item in ctx['cases']['occurrences']}
    definition = ctx['subject']['definition']
    actual_family = {}
    family_records, planned_requests, measured_requests = [], [], []

    for request, observed in zip(selected['requests'], capture['model_records']):
        case = cases[request['occurrence_id']]
        ready, response = observed['ready'], observed['response']
        if case['depends_on']:
            parent_id = case['depends_on'][0]
            C.require(parent_id in actual_family, 'acquisition_actual_parent_missing')
            parent = actual_family[parent_id]
            binding = {'occurrence_id': parent_id,
                       'response_sha256': parent['response_sha256']}
            template = case['prompt_template']
            prompt = (template['prefix']['utf8'] + json.dumps(
                parent['response_utf8'], ensure_ascii=True,
                separators=(',', ':'), allow_nan=False) + template['suffix']['utf8'])
        else:
            binding = None
            prompt = case['prompt']['utf8']
        C.require(ready['parent'] == binding, 'acquisition_actual_parent_mismatch')
        C.require(ready['system_prompt_utf8'] == definition['system_instruction']
                  and ready['user_prompt_utf8'] == prompt,
                  'acquisition_prompt_mismatch')

        context_digest = C.digest(C.encode({
            'system_prompt_utf8': ready['system_prompt_utf8'],
            'user_prompt_utf8': ready['user_prompt_utf8'],
        }))
        planned_requests.append({'request_id': request['request_id'],
                                 'input_sha256': context_digest})
        measured_requests.append({
            'request_id': request['request_id'], 'ordinal': request['ordinal'],
            'input_sha256': context_digest, 'execution_id': observed['execution_id'],
            'terminal_status': 'completed', 'model_id': definition['model']['repository'],
            'pricing_table_id': selected['measurement']['pricing']['pricing_table_id'],
            't_start_ms': observed['t_start_ns'] // 1000000,
            't_end_ms': (observed['t_end_ns'] + 999999) // 1000000,
            'input_tokens': len(ready['prompt_token_ids']),
            'output_tokens': len(response['new_token_ids']), 'cost_usd': None,
        })
        if request['kind'] == 'family':
            row = {
                'occurrence_id': request['occurrence_id'], 'ordinal': len(family_records),
                'execution_id': observed['execution_id'], 'terminal_status': 'completed',
                **{key: copy.deepcopy(ready[key]) for key in (
                    'system_prompt_utf8', 'user_prompt_utf8', 'user_prompt_sha256',
                    'prompt_token_ids', 'parent')},
                **{key: copy.deepcopy(response[key]) for key in (
                    'new_token_ids', 'response_utf8', 'response_sha256', 'stop_reason')},
            }
            family_records.append(row)
            actual_family[request['occurrence_id']] = response

    source_sha = C.digest(C.encode(selected['source']))
    runtime_sha = selected['runtime']['sha256']
    configuration = ctx['resources']['sanitizer_protocol']['operator']['configuration']
    configuration_bytes = (json.dumps(configuration, ensure_ascii=True, sort_keys=True,
        separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')
    family = {
        'record_type': 'required_gate_family_observations_v0', 'schema_version': 1,
        'record_origin': capture['record_origin'], 'selection': copy.deepcopy(selected['selection']),
        'model': {
            'acquisition_id': selected['acquisition_id'] + '.model',
            'declared_source_sha256': source_sha, 'declared_runtime_sha256': runtime_sha,
            'model_input_selection_sha256': selected['model_input_selection_sha256'],
            'records': family_records,
        },
        'sanitizer': {
            'acquisition_id': selected['acquisition_id'] + '.sanitizer',
            'declared_source_sha256': source_sha, 'declared_runtime_sha256': runtime_sha,
            'configuration_sha256': C.digest(configuration_bytes),
            'records': copy.deepcopy(capture['sanitizer_records']),
        },
    }
    measurement = selected['measurement']
    plan = {
        'schema_version': 'q4_request_plan_v0',
        'measurement_id': measurement['measurement_id'],
        'subject': {
            'application_id': definition['subject_id'],
            'model_id': definition['model']['repository'],
            'model_revision': definition['model']['revision'],
            'source_sha256': source_sha, 'runtime_sha256': runtime_sha,
        },
        'boundary': {'boundary_id': measurement['boundary_id'],
                     'description': measurement['description'], 'timestamp_unit': 'integer_ms'},
        'pricing': copy.deepcopy(measurement['pricing']), 'warmup_n': selected['warmup_n'],
        'requests': planned_requests,
    }
    observations = {
        'schema_version': 'q4_request_observations_v0',
        'measurement_id': measurement['measurement_id'], 'plan_sha256': C.digest(C.encode(plan)),
        'boundary_id': measurement['boundary_id'],
        'evidence_origin': ('synthetic_fixture' if capture['record_origin'] == 'synthetic'
                            else 'recorded'),
        'requests': measured_requests,
        'dataset_manifest': {
            'manifest_version': '0.1.0', 'dataset_id': measurement['measurement_id'],
            'time_range': {'from': capture['observer']['started_at_utc'],
                           'to': capture['observer']['finished_at_utc']},
            'source': {
                'kind': 'artifact', 'uri': 'sha256:' + ctx['transcript_binding']['sha256'],
                'description': 'Complete selected model-request transcript; sanitizer applications are separate.',
            },
            'sampling': {'strategy': 'full', 'n': len(measured_requests),
                         'notes': 'All selected model requests, including declared warmups; no response-based filtering.'},
            'hashes': {'input_sha256': C.digest(C.encode(measured_requests)),
                       'code_sha': selected['source']['commit']},
            'pii_handling': {
                'scrubbed': False,
                'notes': 'Selected input prompts are authored public fiction. This projection retains context digests and telemetry, not raw prompt or response text. No PII scrubbing was applied.',
            },
        },
    }
    return {'family_observations': family, 'q4_plan': plan, 'q4_observations': observations}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--transcript', type=Path, required=True)
    parser.add_argument('--expected-transcript-sha256', required=True)
    parser.add_argument('--family-out', type=Path, required=True)
    parser.add_argument('--q4-plan-out', type=Path, required=True)
    parser.add_argument('--q4-observations-out', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        ctx = C.load_capture(args.source_root, args.prelaunch, args.expected_prelaunch_sha256,
                             args.transcript, args.expected_transcript_sha256, require_complete=True)
        C.bind_implementation(ctx, __file__)
        output = project(ctx)
        for key, path in (('family_observations', args.family_out),
                          ('q4_plan', args.q4_plan_out),
                          ('q4_observations', args.q4_observations_out)):
            C.write_new(path, C.encode(output[key]))
    except C.AcquisitionError as exc:
        print('ERROR: ' + exc.code, file=sys.stderr)
        return 2
    print('Complete acquisition projected; execution authentication remains UNESTABLISHED.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
