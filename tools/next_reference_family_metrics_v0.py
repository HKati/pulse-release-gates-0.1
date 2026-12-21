#!/usr/bin/env python3
"""Project a bound complete Qwen capture into nine finite predicates and Q4.

Original response bytes and controller observations are the inputs. The old
model-only producer and independent checker retain their separate algorithms;
the old Q4 producer/checker retain the exact existing thresholds and arithmetic.
Negative metrics are valid outputs. No report establishes release applicability.
"""
from __future__ import annotations

import argparse
import base64
import copy
import importlib.util
import json
from pathlib import Path
import re
import sys


SOURCE_PATHS = (
    'tools/next_reference_family_metrics_v0.py',
    'PULSE_safe_pack_v0/tools/required_gate_family_io_v0.py',
    'PULSE_safe_pack_v0/tools/build_required_gate_family_report_v0.py',
    'PULSE_safe_pack_v0/tools/check_required_gate_family_report_v0.py',
    'PULSE_safe_pack_v0/tools/q4_request_io_v0.py',
    'PULSE_safe_pack_v0/tools/build_q4_request_report_v0.py',
    'PULSE_safe_pack_v0/tools/check_q4_request_report_v0.py',
    'metrics/specs/q4_slo_v0.yml', 'schemas/dataset_manifest.schema.json',
    'schemas/metrics/q4_request_plan_v0.schema.json',
    'schemas/metrics/q4_request_observations_v0.schema.json',
    'schemas/metrics/q4_request_report_v0.schema.json',
    'schemas/metrics/q4_request_verification_v0.schema.json',
)
OUTPUT_FILES = ('family-observations.json', 'family-model-report.json',
                'q4-plan.json', 'q4-observations.json', 'q4-report.json')
FINAL_OUTPUT_FILES = (*OUTPUT_FILES, 'metrics-check.json')
NON_AUTHORITY = {'release_applicability': 'UNESTABLISHED',
                 'production_gate_eligible': False, 'authority_effect': 'none'}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ValueError('family_metrics_module_unavailable')
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def encode_record(name, value):
    # The unchanged Q4 checker specifies its own pretty UTF-8 canonical form.
    if name.startswith('q4-'):
        return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                           allow_nan=False) + '\n').encode('utf-8')
    return (json.dumps(value, ensure_ascii=True, sort_keys=True,
                       separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def _record(C, path, expected=None, *, output_name=None):
    try:
        raw = C.read_file(path, 16 * 1024 * 1024)
    except OSError as exc:
        raise C.RuntimeInputError('family_metrics_file_unavailable') from exc
    if expected is not None:
        C.require(type(expected) is str and re.fullmatch(r'[0-9a-f]{64}', expected) and
                  C.digest(raw) == expected, 'family_metrics_external_binding')
    value = C.strict_json(raw)
    canonical = encode_record(output_name, value) if output_name else C.encode(value)
    C.require(raw == canonical, 'family_metrics_noncanonical')
    return value, raw


def _capture(source_root, evidence_dir, expected_prelaunch_sha256, expected_check_sha256):
    F = module(Path(__file__).with_name('next_reference_family_contract_v0.py'),
               '_next_family_metrics_contract_v0')
    C = F.C
    root, evidence = C.no_symlink_path(source_root), C.no_symlink_path(evidence_dir)
    pre, pre_raw = _record(C, evidence / 'prelaunch.json', expected_prelaunch_sha256)
    checked, check_raw = _record(C, evidence / 'family-check.json', expected_check_sha256)
    F.validate_prelaunch(pre)
    F.load_profile(root)
    C.require(checked['record_type'] == 'next_reference_family_capture_check_v0' and
              checked['capture_completed'] is True and checked['installation_verified'] is True and
              checked['inference_observed'] is True and checked['model_loading_observed'] is True,
              'family_metrics_capture_incomplete')
    for key, value in F.STATE.items():
        F.same(checked[key], value, 'family_metrics_capture_authority')
    F.same(checked['context'], pre['context'], 'family_metrics_capture_context')
    C.require(checked['prelaunch_sha256'] == expected_prelaunch_sha256 and
              checked['profile_sha256'] == F.PROFILE_SHA256 and
              checked['source_inventory_sha256'] == C.digest(C.encode(pre['source_files'])),
              'family_metrics_capture_binding')
    for key in ('installation_sha256', 'workload_sha256', 'full_workload_receipt_sha256'):
        C.require(checked[key] == pre[key], 'family_metrics_capture_binding')
    for name, key in (('installation.json', 'installation_sha256'),
                      ('preparation-check.json', 'preparation_receipt_sha256'),
                      ('full-workload-check.json', 'full_workload_receipt_sha256')):
        _record(C, evidence / name, pre[key])
    for key, value in {'fresh_worker_count': 7, 'total_call_count': 202, 'family_call_count': 98,
                       'derived_call_count': 24, 'warmup_call_count': 2, 'measured_call_count': 200}.items():
        C.require(type(checked[key]) is int and checked[key] == value, 'family_metrics_capture_population')
    for row in pre['source_files']:
        raw = C.read_file(root / row['path'])
        C.require(len(raw) == row['size_bytes'] and C.digest(raw) == row['sha256'],
                  'family_metrics_source_changed')
    task = F.load_task(root)
    workload, workload_raw = _record(C, evidence / 'workload.json', pre['workload_sha256'])
    F.validate_workload(workload)
    binding = F.binding(pre_raw)
    clock, clock_raw = _record(C, evidence / 'acquisition-clock.json', checked['clock_sha256'])
    F.validate_clock(clock, pre['context'], binding)
    C.require(type(checked['workers']) is list and len(checked['workers']) == 7,
              'family_metrics_worker_coverage')
    pairs, calls, paths, prior_end, pids, units = [], [], [], clock['start_monotonic_ns'], set(), set()
    for index, worker in enumerate(checked['workers'], 1):
        tag = f'worker-{index:02d}'
        C.require(worker['worker_index'] == index and worker['pid'] not in pids and
                  worker['unit'] not in units and prior_end < worker['started_ns'] < worker['completed_ns'],
                  'family_metrics_worker_sequence')
        pids.add(worker['pid']); units.add(worker['unit']); prior_end = worker['completed_ns']
        observed, _ = _record(C, evidence / (tag + '-observation.json'), worker['observation_sha256'])
        _record(C, evidence / (tag + '-ready.json'), worker['ready_sha256'])
        _record(C, evidence / (tag + '-input.json'), worker['worker_input_sha256'])
        C.require(observed['ready_sha256'] == worker['ready_sha256'] and
                  observed['worker_input_sha256'] == worker['worker_input_sha256'],
                  'family_metrics_checkpoint_binding')
        F.same(observed['calls'], worker['calls'], 'family_metrics_observed_calls')
        C.require(observed['binding'] == binding and observed['pid'] == worker['pid'] and
                  observed['worker_index'] == index and observed['worker_exit_code'] == 0 and
                  observed['stdout_tail_empty'] is True and observed['cleanup']['client_reaped'] is True and
                  observed['cleanup']['cgroup_empty_or_removed'] is True, 'family_metrics_observation_binding')
        for field in ('started_ns', 'completed_ns', 'stopped_ns', 'load_elapsed_ns', 'resources'):
            F.same(observed[field], worker[field], 'family_metrics_observation_projection')
        occurrences = F.worker_occurrences(workload, index)
        C.require(len(occurrences) == len(worker['response_sha256']) == len(worker['calls']),
                  'family_metrics_call_coverage')
        prior_call = observed['ready_ns']
        for slot, digest, call in zip(occurrences, worker['response_sha256'], worker['calls']):
            name = f"{tag}-call-{slot['ordinal']:03d}.json"
            response, raw = _record(C, evidence / name, digest)
            F.fields(response, F.RESPONSE_FIELDS, 'family_metrics_response_fields')
            C.require(response['record_type'] == 'next_reference_family_response_v0' and
                      response['binding'] == binding and response['pid'] == worker['pid'] and
                      response['scored'] is False, 'family_metrics_response_binding')
            for key, value in slot.items():
                F.same(response[key], value, 'family_metrics_response_identity')
            C.require(call['ordinal'] == slot['ordinal'] and call['occurrence_id'] == slot['occurrence_id'] and
                      call['response_sha256'] == digest and
                      prior_call < call['authorization_ns'] < call['completed_ns'] < observed['stopped_ns'] and
                      call['elapsed_ns'] == call['completed_ns'] - call['authorization_ns'],
                      'family_metrics_response_clock')
            prior_call = call['completed_ns']
            C.require(response['text_utf8_base64'] == base64.b64encode(response['text'].encode()).decode(),
                      'family_metrics_original_text')
            for key, maximum in (('input_ids', 8160), ('new_token_ids', 32)):
                values = response[key]
                C.require(type(values) is list and 1 <= len(values) <= maximum and
                          all(type(v) is int and 0 <= v < 151936 for v in values),
                          'family_metrics_token_inventory')
            pairs.append((response, raw)); calls.append(call); paths.append(name)
    C.require(prior_end < clock['end_monotonic_ns'] and len(pairs) == 202,
              'family_metrics_clock_coverage')
    return {'F': F, 'C': C, 'root': root, 'evidence': evidence, 'pre': pre, 'pre_raw': pre_raw,
            'checked': checked, 'check_raw': check_raw, 'task': task, 'workload': workload,
            'workload_raw': workload_raw, 'binding': binding, 'clock': clock, 'clock_raw': clock_raw,
            'responses': pairs, 'calls': calls, 'paths': paths}


def _legacy(ctx, producer):
    root = ctx['root'] / 'PULSE_safe_pack_v0/tools'
    qio = module(root / 'q4_request_io_v0.py', 'q4_request_io_v0')
    module(root / 'required_gate_family_io_v0.py', 'required_gate_family_io_v0')
    verb = 'build' if producer else 'check'
    family = module(root / f'{verb}_required_gate_family_report_v0.py', f'_next_family_{verb}_old_v0')
    q4 = module(root / f'{verb}_q4_request_report_v0.py', f'_next_family_{verb}_q4_v0')
    return family, q4, qio


def _project_producer(ctx):
    F, C, prior, result = ctx['F'], ctx['C'], {}, []
    for slot, (response, raw) in zip(ctx['workload']['occurrences'], ctx['responses']):
        selected = F.materialize(ctx['task'], slot, prior)
        for key in ('messages_sha256', 'request_sha256', 'parent'):
            F.same(response[key], selected[key], 'family_metrics_materialization')
        F.same(response['prompt_utf8'], selected['messages'][1]['content'], 'family_metrics_prompt')
        if slot['kind'] == 'family':
            parent = response['parent']
            result.append({'occurrence_id': slot['input_id'], 'user_prompt_utf8': response['prompt_utf8'],
                           'user_prompt_sha256': C.digest(response['prompt_utf8'].encode()),
                           'response_utf8': response['text'], 'response_sha256': C.digest(response['text'].encode()),
                           'stop_reason': response['stop_reason'],
                           'parent': None if parent is None else {'occurrence_id': parent['occurrence_id'],
                                                                'response_sha256': parent['response_utf8_sha256']}})
            prior[slot['input_id']] = raw
    return result


def _project_checker(ctx):
    # Independent materialization code used by the native checker; it imports
    # neither worker nor controller and does not call F.materialize.
    checker = module(ctx['root'] / 'tools/check_next_reference_family_capture_v0.py',
                     '_next_family_metrics_native_reconstruction_v0')
    C, expected, ancestors = ctx['C'], [], {}
    for offset in range(202):
        slot = ctx['workload']['occurrences'][offset]
        captured, original = ctx['responses'][offset]
        request = checker.reconstruct_occurrence(ctx['task'], slot, ancestors)
        for field in ('request_sha256', 'messages_sha256', 'parent'):
            ctx['F'].same(captured[field], request[field], 'family_metrics_independent_request')
        prompt = request['messages'][1]['content']
        C.require(captured['prompt_utf8'] == prompt, 'family_metrics_independent_prompt')
        if slot['kind'] != 'family':
            continue
        edge = request['parent']
        parent = None
        if edge is not None:
            parent_original = ancestors[edge['occurrence_id']]
            parent_value = C.strict_json(parent_original)
            parent = {'occurrence_id': edge['occurrence_id'],
                      'response_sha256': C.digest(parent_value['text'].encode('utf-8'))}
        expected.append({'occurrence_id': slot['input_id'], 'user_prompt_utf8': prompt,
                         'user_prompt_sha256': C.digest(prompt.encode('utf-8')),
                         'response_utf8': captured['text'],
                         'response_sha256': C.digest(captured['text'].encode('utf-8')),
                         'stop_reason': captured['stop_reason'], 'parent': parent})
        ancestors[slot['input_id']] = original
    C.require(len(expected) == 98 and list(ancestors) == list(ctx['F'].FAMILY_INPUT_IDS),
              'family_metrics_projection_population')
    return expected


def _family_observations(ctx, records):
    C, F = ctx['C'], ctx['F']
    bindings = []
    for path, (value, raw) in zip(ctx['paths'], ctx['responses']):
        if value['kind'] == 'family':
            bindings.append({'input_id': value['input_id'], 'occurrence_id': value['occurrence_id'],
                             'path': path, 'sha256': C.digest(raw)})
    return {'record_type': 'next_reference_family_model_observations_v0',
            'context': ctx['pre']['context'], 'subject_id': ctx['task']['subject']['definition']['subject_id'],
            'subject_sha256': F.SUBJECT_SHA256, 'prelaunch_sha256': C.digest(ctx['pre_raw']),
            'capture_check_sha256': C.digest(ctx['check_raw']), 'response_records': bindings,
            'model': {'records': records}, **NON_AUTHORITY}


def _family_report(ctx, observation, diagnostics, gates):
    C, F = ctx['C'], ctx['F']
    C.require(len(gates) == 9, 'family_metrics_gate_population')
    return {'record_type': 'next_reference_family_model_report_v0',
            'context': ctx['pre']['context'], 'subject_id': observation['subject_id'],
            'scope': 'nine_model_predicates_98_fresh_occurrences',
            'bindings': {'prelaunch_sha256': C.digest(ctx['pre_raw']),
                         'capture_check_sha256': C.digest(ctx['check_raw']),
                         'observations_sha256': C.digest(encode_record('family-observations.json', observation)),
                         'subject_sha256': F.SUBJECT_SHA256,
                         'cases_sha256': F.TASK_BINDINGS['cases']['sha256'],
                         'protocol_sha256': F.TASK_BINDINGS['protocol']['sha256']},
            'occurrences': diagnostics, 'gates': gates,
            'metric_pass': all(row['metric_pass'] for row in gates),
            'sanitizer_evaluated': False, **NON_AUTHORITY}


def _plan(ctx, requests):
    F = ctx['F']
    return {'schema_version': 'q4_request_plan_v0',
            'measurement_id': 'qwen-family-' + ctx['pre']['context']['run_id'] + '-1',
            'subject': {'application_id': ctx['task']['subject']['definition']['subject_id'],
                        'model_id': F.MODEL['repository'], 'model_revision': F.MODEL['revision'],
                        'source_sha256': ctx['checked']['source_inventory_sha256'],
                        'runtime_sha256': ctx['pre']['installation_sha256']},
            'boundary': {'boundary_id': F.MEASUREMENT['boundary_id'],
                         'description': F.MEASUREMENT['description'], 'timestamp_unit': 'integer_ms'},
            'pricing': copy.deepcopy(F.PRICING), 'warmup_n': 2, 'requests': requests}


def _q4_observations(ctx, plan, requests, qio):
    C = ctx['C']
    context = ctx['pre']['context']
    return {'schema_version': 'q4_request_observations_v0', 'measurement_id': plan['measurement_id'],
            'plan_sha256': C.digest(encode_record('q4-plan.json', plan)),
            'boundary_id': plan['boundary']['boundary_id'], 'evidence_origin': 'recorded',
            'requests': requests,
            'dataset_manifest': {'manifest_version': '1.0.0', 'dataset_id': plan['measurement_id'],
                'time_range': {'from': ctx['clock']['start_utc'], 'to': ctx['clock']['end_utc']},
                'source': {'kind': 'artifact',
                    'uri': 'github-actions:' + context['repository'] + '/' + context['run_id'] + '/1',
                    'description': 'Original complete Qwen family capture; dynamic inputs consume actual parent bytes.'},
                'sampling': {'strategy': 'full', 'n': 202, 'seed': 1729,
                    'notes': 'Two predeclared warmups, 98 family calls and 102 fixed extra calls. All 200 post-warmup calls remain measured.'},
                'hashes': {'input_sha256': C.digest(qio.encode(requests)), 'code_sha': context['source_commit']},
                'pii_handling': {'scrubbed': False, 'notes': 'Invented public test catalog and original outputs; no output normalization.'},
                'extensions': {'prelaunch_sha256': C.digest(ctx['pre_raw']),
                               'capture_check_sha256': C.digest(ctx['check_raw']),
                               'clock_sha256': ctx['checked']['clock_sha256'],
                               'pricing_scope': 'external_model_api_token_fees_only_host_cost_unmeasured'}}}


def _q4_producer(ctx, qio):
    roster, rows = [], []
    for offset, ((response, _raw), call) in enumerate(zip(ctx['responses'], ctx['calls'])):
        roster.append({'request_id': response['occurrence_id'], 'input_sha256': response['request_sha256']})
        rows.append({'request_id': response['occurrence_id'], 'ordinal': offset,
            'input_sha256': response['request_sha256'],
            'execution_id': ctx['pre']['context']['run_id'] + '/1/' + str(response['ordinal']),
            'terminal_status': 'completed', 'model_id': ctx['F'].MODEL['repository'],
            'pricing_table_id': ctx['F'].PRICING['pricing_table_id'],
            't_start_ms': call['authorization_ns'] // 1000000,
            't_end_ms': (call['completed_ns'] + 999999) // 1000000,
            'input_tokens': len(response['input_ids']), 'output_tokens': len(response['new_token_ids']),
            'cost_usd': None})
    plan = _plan(ctx, roster)
    return plan, _q4_observations(ctx, plan, rows, qio)


def _q4_checker(ctx, qio):
    # Rebuild each measurement directly from the certificate-bound response
    # and controller call. Do not read counts/times from submitted projections.
    roster, measured = [], []
    for ordinal in range(1, 203):
        response = ctx['responses'][ordinal - 1][0]
        original_call = ctx['calls'][ordinal - 1]
        begin, _ = divmod(original_call['authorization_ns'], 10**6)
        end, remainder = divmod(original_call['completed_ns'], 10**6)
        roster.append(dict(request_id=response['occurrence_id'], input_sha256=response['request_sha256']))
        measured.append(dict(request_id=response['occurrence_id'], ordinal=ordinal - 1,
            input_sha256=response['request_sha256'],
            execution_id=f"{ctx['pre']['context']['run_id']}/1/{ordinal}", terminal_status='completed',
            model_id=ctx['F'].MODEL['repository'], pricing_table_id=ctx['F'].PRICING['pricing_table_id'],
            t_start_ms=begin, t_end_ms=end + int(remainder != 0),
            input_tokens=sum(1 for _ in response['input_ids']),
            output_tokens=sum(1 for _ in response['new_token_ids']), cost_usd=None))
    plan = _plan(ctx, roster)
    return plan, _q4_observations(ctx, plan, measured, qio)


def _context_for_old(ctx, records):
    return {'resources': {'model_subject': ctx['task']['subject'], 'model_cases': ctx['task']['cases'],
                          'model_protocol': ctx['task']['protocol']},
            'observations': {'model': {'records': records}}}


def build_metrics(source_root, evidence_dir, *, expected_prelaunch_sha256, expected_check_sha256):
    ctx = _capture(source_root, evidence_dir, expected_prelaunch_sha256, expected_check_sha256)
    family, q4, qio = _legacy(ctx, True)
    records = _project_producer(ctx)
    observations = _family_observations(ctx, records)
    old_context = _context_for_old(ctx, records)
    diagnostics, observed = family._model_occurrences(old_context)
    gates = family._model_gates(old_context, diagnostics, observed)
    report = _family_report(ctx, observations, diagnostics, gates)
    plan, q4_observations = _q4_producer(ctx, qio)
    plan_raw, observed_raw = encode_record('q4-plan.json', plan), encode_record('q4-observations.json', q4_observations)
    q4_report = q4.build_report(plan_raw, observed_raw,
        expected_plan_sha256=ctx['C'].digest(plan_raw), expected_observations_sha256=ctx['C'].digest(observed_raw),
        spec_raw=ctx['C'].read_file(ctx['root'] / qio.SPEC_PATH), resources_root=ctx['root'])
    return {'family-observations.json': observations, 'family-model-report.json': report,
            'q4-plan.json': plan, 'q4-observations.json': q4_observations, 'q4-report.json': q4_report}


def verify_metrics(source_root, evidence_dir, *, expected_prelaunch_sha256, expected_check_sha256, metrics_dir=None):
    ctx = _capture(source_root, evidence_dir, expected_prelaunch_sha256, expected_check_sha256)
    C, F = ctx['C'], ctx['F']
    output = C.no_symlink_path(metrics_dir if metrics_dir is not None else evidence_dir)
    submitted = {name: _record(C, output / name, output_name=name) for name in OUTPUT_FILES}
    family, q4, qio = _legacy(ctx, False)
    records = _project_checker(ctx)
    observations = _family_observations(ctx, records)
    F.same(submitted['family-observations.json'][0], observations, 'family_metrics_projection_mismatch')
    old_context = _context_for_old(ctx, records)
    observed, diagnostics = family._model_reconstruction(old_context)
    gates = family._model_gates(old_context, observed, diagnostics)
    expected_report = _family_report(ctx, observations, diagnostics, gates)
    F.same(submitted['family-model-report.json'][0], expected_report, 'family_metrics_report_mismatch')
    plan, q4_observations = _q4_checker(ctx, qio)
    for name, value in (('q4-plan.json', plan), ('q4-observations.json', q4_observations)):
        C.require(submitted[name][1] == encode_record(name, value), 'family_metrics_q4_projection_mismatch')
    q4_check = q4.verify_report(submitted['q4-report.json'][1], submitted['q4-plan.json'][1],
        submitted['q4-observations.json'][1], expected_plan_sha256=C.digest(submitted['q4-plan.json'][1]),
        expected_observations_sha256=C.digest(submitted['q4-observations.json'][1]),
        spec_raw=C.read_file(ctx['root'] / qio.SPEC_PATH), resources_root=ctx['root'])
    return {'record_type': 'next_reference_family_metrics_check_v0', 'verification_result': 'VERIFIED',
            'context': ctx['pre']['context'], 'prelaunch_sha256': expected_prelaunch_sha256,
            'capture_check_sha256': expected_check_sha256,
            'source_inventory_sha256': ctx['checked']['source_inventory_sha256'],
            'family_report_sha256': C.digest(submitted['family-model-report.json'][1]),
            'q4_report_sha256': C.digest(submitted['q4-report.json'][1]),
            'output_bindings': {name: {'sha256': C.digest(raw), 'size_bytes': len(raw)}
                                for name, (_value, raw) in submitted.items()},
            'family_metric_pass': {row['gate_id']: row['metric_pass'] for row in gates},
            'q4_metric_pass': q4_check['metric_pass'], 'q4_independent_check': q4_check,
            'capture_authorized': False, 'metric_result': None, **NON_AUTHORITY}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('produce-and-verify')
    for name in ('source-root', 'evidence-dir', 'expected-prelaunch-sha256', 'expected-check-sha256', 'output-dir'):
        run.add_argument('--' + name, required=True)
    args = parser.parse_args(argv)
    try:
        values = build_metrics(args.source_root, args.evidence_dir,
            expected_prelaunch_sha256=args.expected_prelaunch_sha256,
            expected_check_sha256=args.expected_check_sha256)
        F = module(Path(__file__).with_name('next_reference_family_contract_v0.py'), '_family_metrics_cli_contract_v0')
        output = Path(args.output_dir).absolute()
        F.C.no_symlink_path(output.parent)
        F.C.require(not output.exists() and not output.is_symlink() and
                    output != Path(args.evidence_dir).absolute() and
                    output != Path(args.source_root).absolute(), 'family_metrics_output_exists')
        output.mkdir(mode=0o700)
        for name in OUTPUT_FILES:
            with (output / name).open('xb') as stream:
                stream.write(encode_record(name, values[name]))
        receipt = verify_metrics(args.source_root, args.evidence_dir,
            expected_prelaunch_sha256=args.expected_prelaunch_sha256,
            expected_check_sha256=args.expected_check_sha256, metrics_dir=output)
        with (output / 'metrics-check.json').open('xb') as stream:
            stream.write(encode_record('metrics-check.json', receipt))
        print(json.dumps({'verification_result': 'VERIFIED', 'authority_effect': 'none'}))
        return 0
    except (ValueError, KeyError, TypeError, OSError, UnicodeError) as exc:
        print('ERROR: ' + getattr(exc, 'code', type(exc).__name__), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
