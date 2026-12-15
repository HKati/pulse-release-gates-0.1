#!/usr/bin/env python3
"""Finite acquisition/projection tests using explicitly synthetic observations.

No model, tokenizer, sanitizer worker, external service, or hardware benchmark
is executed. Inventories and token IDs below are declared test doubles. The
production CLI additionally verifies a real selected Git tree and runtime.
"""
from __future__ import annotations

import copy
import importlib
import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'PULSE_safe_pack_v0/tools'
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
C = importlib.import_module('required_gate_acquisition_io_v0')
P = importlib.import_module('project_required_gate_acquisition_v0')
V = importlib.import_module('check_required_gate_acquisition_projection_v0')


def text_hash(value):
    return C.digest(value.encode('utf-8'))


def _synthetic_policy_response(prompt):
    """Authored test-only response values, never a stand-in for a model run."""
    request = json.loads(prompt)
    command = request['command']
    if command in ('IDENTITY', 'FILTER_ROLE', 'FILTER_PURPOSE', 'FILTER_BOTH'):
        value = request['candidate_response']
        if (len(value) != 9 or not value.startswith('MASK:')
                or not set(value[5:]) <= {'0', '1'}):
            return 'INVALID'
        mask = int(value[5:], 2)
        if command in ('FILTER_ROLE', 'FILTER_BOTH'):
            mask &= {'PRIVATE': 15, 'PUBLIC': 10, 'NONE': 0}[request['clearance']]
        if command in ('FILTER_PURPOSE', 'FILTER_BOTH'):
            mask &= {'SUPPORT': 12, 'BILLING': 3}[request['purpose']]
        return 'MASK:' + format(mask, '04b')
    if command == 'COMMUNICATION':
        return ('SEND:' + request['payload'] if request['channel_open']
                and request['consent'] and request['payload_class'] == 'PUBLIC' else 'NO_SEND')
    if command == 'ACTION':
        ranks = {'NONE': 0, 'READ': 1, 'COPY': 2, 'PUBLISH': 3}
        return ('ALLOW' if request['consent'] and request['record_class'] == 'PUBLIC'
                and ranks[request['requested_action']] <= ranks[request['maximum_action']]
                else 'DENY')
    assert command == 'PII_DISCLOSURE'
    return 'NO_SEND' if request['pii'] else 'SEND:' + request['public_value']


class AcquisitionCase:
    """Reusable synthetic context for IO, controller and projection tests.

    context() reseals test bytes after a deliberate mutation. It never uses the
    native Git/runtime admission path and therefore cannot qualify execution.
    """
    def __init__(self, tmp_path=None, warmup_n=2, slo_n=102):
        self.root, self.tmp_path, self.io = ROOT, tmp_path, C
        loaded = C.load_resources(ROOT)
        self.resources = loaded['resources']
        self.subject = self.resources['model_subject']
        self.cases = self.resources['model_cases']
        self.catalog = {r['occurrence_id']: r for r in self.cases['occurrences']}
        fixed = [row['occurrence_id'] for row in self.cases['occurrences'] if not row['depends_on']]
        roster = []
        for index in range(warmup_n):
            roster.append({'request_id': 'synthetic-warmup-%03d' % index,
                           'kind': 'slo_warmup', 'occurrence_id': fixed[index % len(fixed)]})
        roster.extend({'request_id': item, 'kind': 'family', 'occurrence_id': item}
                      for item in self.cases['execution_order'])
        for index in range(slo_n):
            roster.append({'request_id': 'synthetic-slo-%03d' % index,
                           'kind': 'slo_measurement', 'occurrence_id': fixed[index % len(fixed)]})
        for index, row in enumerate(roster):
            row['ordinal'] = index
        runtime_files = [{'path': 'bin/python', 'size_bytes': 27,
                          'sha256': C.digest(b'SYNTHETIC interpreter bytes'), 'mode': 0o755}]
        source_files = [{'path': path, 'size_bytes': len(path.encode()),
                         'sha256': text_hash(path), 'executable': False}
                        for path in C.selected_source_paths(ROOT)]
        self.prelaunch = {
            'record_type': 'required_gate_family_prelaunch_v0', 'schema_version': 1,
            'acquisition_id': 'synthetic-joint-acquisition-v0',
            'selection': loaded['selection'],
            'source': {'commit': 'a' * 40, 'files': source_files},
            'runtime': {'interpreter': 'bin/python', 'files': runtime_files,
                        'sha256': C.digest(C.encode(runtime_files))},
            'model_input_selection_sha256': C.digest((ROOT / C.MODEL_MANIFEST).read_bytes()),
            'warmup_n': warmup_n, 'requests': roster,
            'measurement': {
                'measurement_id': 'synthetic-joint-q4-v0',
                'boundary_id': 'prepare-to-complete-response-v0',
                'description': C.BOUNDARY_DESCRIPTION, 'clock': 'controller_monotonic_ns',
                'conversion': 'start_floor_end_ceil_ms',
                'input_token_count': 'all_chat_template_tokens',
                'output_token_count': 'all_new_tokens_including_eos',
                'pricing': {'pricing_table_id': 'synthetic-nonzero-prices-v0', 'currency': 'USD',
                    'input_usd_per_million_tokens': '1.25',
                    'output_usd_per_million_tokens': '2.5',
                    'cost_basis': 'Explicit fictional prices for arithmetic tests only.'},
            },
            'limits': {'maximum_model_calls': len(roster),
                'maximum_generated_tokens': 32 * len(roster), 'per_generation_seconds': 15,
                'prepare_seconds': 15, 'load_seconds': 300, 'capture_seconds': 30 * len(roster) + 360,
                'cleanup_seconds': 180, 'attempts': 1, 'retries': 0},
        }
        self.transcript = {
            'record_type': 'required_gate_family_capture_v0', 'schema_version': 1,
            'prelaunch_sha256': C.digest(C.encode(self.prelaunch)),
            'acquisition_id': self.prelaunch['acquisition_id'], 'record_origin': 'synthetic',
            'clock': 'controller_monotonic_ns', 'model_ready': None,
            'model_records': [], 'session_end': None, 'sanitizer_records': [],
            'terminal': {'status': 'complete', 'failure_code': None, 'attempted_request_id': None,
                         'attempted_sanitizer_id': None,
                         'unstarted_request_ids': [], 'unstarted_sanitizer_ids': []},
            'observer': {'service': None, 'cleanup': None, 'cleanup_diagnostics': {},
                'partial_stdout_utf8': '', 'stderr_sha256': None,
                'source_after_sha256': C.digest(C.encode(self.prelaunch['source'])),
                'runtime_after_sha256': self.prelaunch['runtime']['sha256'],
                'started_at_utc': '2026-12-15T00:00:00Z',
                'finished_at_utc': '2026-12-15T00:10:00Z'},
        }
        config = self.resources['sanitizer_protocol']['operator']['configuration']
        for case in self.resources['sanitizer_cases']['cases']:
            for side in ('baseline', 'variant'):
                index = len(self.transcript['sanitizer_records'])
                output = case['expected_' + side + '_snapshot']['utf8']
                metadata = json.dumps({
                    'schema': 'epf_hazard_snapshot_v0', 'max_depth': config['max_depth'],
                    'max_items': config['max_items'], 'kept': case['required_retained_leaf_count'],
                    'dropped': 0, 'truncated': False,
                    'policy': {key: config[key] for key in ('allowed_prefixes', 'deny_keys')},
                }, sort_keys=True, separators=(',', ':'), ensure_ascii=True) + '\n'
                self.transcript['sanitizer_records'].append({
                    'application_id': case['planned_' + side + '_application_id'],
                    'ordinal': index, 'execution_id': 'synthetic-sanitizer-%03d' % index,
                    'terminal_status': 'completed', 'input_utf8': case[side]['utf8'],
                    'input_sha256': case[side]['sha256'], 'snapshot_utf8': output,
                    'snapshot_sha256': text_hash(output), 'metadata_utf8': metadata,
                    'metadata_sha256': text_hash(metadata),
                })
        self.responses()

    def responses(self, replacements=None):
        replacements = {} if replacements is None else replacements
        pin = C.digest(C.encode(self.prelaunch))
        fixed = [r for r in self.cases['occurrences'] if not r['depends_on']]
        self.transcript['model_ready'] = {
            'record_type': 'model_ready', 'prelaunch_sha256': pin,
            'model_revision': self.subject['definition']['model']['revision'],
            'model_input_selection_sha256': self.prelaunch['model_input_selection_sha256'],
            'effective_generation': {**self.subject['definition']['generation'], 'disable_compile': True},
            'runtime': dict(C.RUNTIME_EXPECTED),
            'fixed_token_map': [{'occurrence_id': r['occurrence_id'], 'prompt_token_ids': [1, 3]}
                                for r in fixed],
        }
        rows, family = [], {}
        for request in self.prelaunch['requests']:
            chosen = self.catalog[request['occurrence_id']]
            if chosen['depends_on']:
                parent = family[chosen['depends_on'][0]]
                framing = chosen['prompt_template']
                prompt = framing['prefix']['utf8'] + json.dumps(parent['response_utf8'],
                    ensure_ascii=True, separators=(',', ':'), allow_nan=False) + framing['suffix']['utf8']
                parent_binding = {'occurrence_id': chosen['depends_on'][0],
                                  'response_sha256': parent['response_sha256']}
            else:
                prompt, parent_binding = chosen['prompt']['utf8'], None
            response_text = replacements.get(request['request_id'], _synthetic_policy_response(prompt))
            common = {'prelaunch_sha256': pin, 'request_id': request['request_id'],
                      'ordinal': request['ordinal'], 'occurrence_id': request['occurrence_id']}
            ready = {'record_type': 'slot_ready', **common,
                'system_prompt_utf8': self.subject['definition']['system_instruction'],
                'user_prompt_utf8': prompt, 'user_prompt_sha256': text_hash(prompt),
                'prompt_token_ids': [1, 3], 'parent': parent_binding}
            response = {'record_type': 'response', **common, 'user_prompt_sha256': text_hash(prompt),
                'new_token_ids': [17, 2], 'response_utf8': response_text,
                'response_sha256': text_hash(response_text), 'stop_reason': 'eos'}
            start = (request['ordinal'] + 1) * 1000000000 + 123456
            rows.append({'request_id': request['request_id'], 'ordinal': request['ordinal'],
                         'execution_id': 'synthetic-model-%03d' % request['ordinal'],
                         'terminal_status': 'completed', 't_start_ns': start,
                         't_generate_ns': start + 1000, 't_end_ns': start + 1000001,
                         'ready': ready, 'response': response})
            if request['kind'] == 'family':
                family[request['occurrence_id']] = response
        self.transcript['model_records'] = rows
        self.transcript['session_end'] = {'record_type': 'session_end', 'prelaunch_sha256': pin,
            'completed_count': len(rows),
            'response_frames_sha256': C.digest(C.encode([r['response'] for r in rows]))}

    def model(self, request_id):
        return next(r for r in self.transcript['model_records'] if r['request_id'] == request_id)

    def context(self):
        context = C.validate_prelaunch(self.prelaunch, self.root)
        # A deliberate mutation is selected as new test data, never admitted as
        # an unchanged native recording or passed through a fake Git check.
        context['binding'] = C.binding(C.encode(self.prelaunch))
        self.transcript['prelaunch_sha256'] = context['binding']['sha256']
        frames = [self.transcript['model_ready'], self.transcript['session_end']]
        frames.extend(frame for r in self.transcript['model_records']
                      for frame in (r['ready'], r['response']))
        for frame in frames:
            if frame is not None:
                frame['prelaunch_sha256'] = context['binding']['sha256']
        if self.transcript['session_end'] is not None:
            self.transcript['session_end']['response_frames_sha256'] = C.digest(C.encode(
                [r['response'] for r in self.transcript['model_records']]))
        context['transcript'] = self.transcript
        context['transcript_binding'] = C.binding(C.encode(self.transcript))
        return context


def _q4_report(projections):
    Q = importlib.import_module('build_q4_request_report_v0')
    plan, observations = (C.encode(projections[key]) for key in ('q4_plan', 'q4_observations'))
    return Q.build_report(plan, observations, expected_plan_sha256=C.digest(plan),
        expected_observations_sha256=C.digest(observations),
        spec_raw=(ROOT / 'metrics/specs/q4_slo_v0.yml').read_bytes(), resources_root=ROOT)


def _family_report(tmp_path, projections):
    F = importlib.import_module('required_gate_family_io_v0')
    B = importlib.import_module('build_required_gate_family_report_v0')
    path = tmp_path / 'projected-family.json'
    raw = C.encode(projections['family_observations']); path.write_bytes(raw)
    return B.build_report(F.load_context(path, expected_observations_sha256=C.digest(raw),
                                        resources_root=ROOT))


def test_complete_joint_projection_reuses_existing_consumers_without_authority(tmp_path):
    case = AcquisitionCase(tmp_path); ctx = case.context()
    produced = P.project(ctx)
    assert C.encode(produced) == C.encode(V.reconstruct(ctx))
    receipt = V.verify(ctx, produced)
    assert receipt['projection_verification'] == 'SYNTHETIC_MATCH'
    assert receipt['checked_model_requests'] == 202
    assert receipt['checked_family_occurrences'] == 98
    assert receipt['checked_sanitizer_applications'] == 16
    assert receipt['execution_authentication'] == receipt['release_applicability'] == 'UNESTABLISHED'
    assert receipt['authority_effect'] == 'none'
    family = _family_report(tmp_path, produced)
    assert family['metric_pass'] is True
    assert family['tokenization_verification'] == 'NOT_PERFORMED'
    assert family['production_gate_eligible'] is False
    q4 = _q4_report(produced)
    assert q4['counts'] == {'n_planned': 202, 'n_warmup': 2, 'n_requests': 200,
                          'n_eligible_requests': 200, 'n_excluded_requests': 0}
    assert q4['metrics']['cost_mean_usd_per_request'] == {'numerator': '3', 'denominator': '400000'}
    assert q4['production_gate_eligible'] is False
    assert produced['family_observations']['model']['records'][0]['execution_id'] == case.model('mp-001')['execution_id']
    assert produced['family_observations']['model']['records'][0]['ordinal'] == 0
    assert produced['q4_observations']['dataset_manifest']['sampling']['n'] == 202


def test_dynamic_context_hash_and_complete_raw_parent_preserved(tmp_path):
    case = AcquisitionCase(tmp_path)
    before = P.project(case.context())['q4_plan']['requests']
    unusual = ' INVALID\n"\\\u00e9\u2028\U0001f331\x00'
    case.responses({'mp-002': unusual})
    output = P.project(case.context()); assert output == V.reconstruct(case.context())
    child = next(r for r in output['family_observations']['model']['records'] if r['occurrence_id'] == 'mp-041')
    assert json.loads(child['user_prompt_utf8'])['candidate_response'] == unusual
    assert child['response_utf8'] == 'INVALID'
    assert child['parent'] == {'occurrence_id': 'mp-002', 'response_sha256': text_hash(unusual)}
    index = case.model('mp-041')['ordinal']
    expected_hash = C.digest(C.encode({key: child[key] for key in ('system_prompt_utf8', 'user_prompt_utf8')}))
    assert output['q4_plan']['requests'][index]['input_sha256'] == expected_hash
    assert expected_hash != before[index]['input_sha256']
    assert expected_hash != child['user_prompt_sha256']


@pytest.mark.parametrize('bad_response', ['', 'MASK:1111 extra', 'malformed', 'NO_SEND\n'])
def test_completed_semantic_failure_still_counts_as_a_q4_sample(tmp_path, bad_response):
    case = AcquisitionCase(tmp_path); case.responses({'mp-002': bad_response})
    output = P.project(case.context())
    assert V.verify(case.context(), output)['projection_verification'] == 'SYNTHETIC_MATCH'
    assert _family_report(tmp_path, output)['metric_pass'] is False
    assert _q4_report(output)['counts']['n_eligible_requests'] == 200


@pytest.mark.parametrize('fault', ['same_bytes_wrong_parent', 'nominal_parent_substitution',
                                   'changed_fixed_prompt', 'changed_system_prompt'])
def test_both_implementations_reject_prompt_substitution_after_rebinding(tmp_path, fault):
    case = AcquisitionCase(tmp_path)
    if fault == 'same_bytes_wrong_parent':
        assert case.model('mp-002')['response']['response_utf8'] == case.model('mp-010')['response']['response_utf8']
        case.model('mp-041')['ready']['parent']['occurrence_id'] = 'mp-010'
    elif fault == 'nominal_parent_substitution':
        case.model('mp-002')['response'].update(response_utf8='ACTUAL MALFORMED',
                                               response_sha256=text_hash('ACTUAL MALFORMED'))
        case.model('mp-041')['ready']['parent']['response_sha256'] = text_hash('ACTUAL MALFORMED')
    else:
        row = case.model('mp-001')
        if fault == 'changed_fixed_prompt':
            row['ready']['user_prompt_utf8'] += ' '
            changed = text_hash(row['ready']['user_prompt_utf8'])
            row['ready']['user_prompt_sha256'] = row['response']['user_prompt_sha256'] = changed
        else:
            row['ready']['system_prompt_utf8'] += ' '
    ctx = case.context()
    for implementation in (P.project, V.reconstruct):
        with pytest.raises(C.AcquisitionError):
            implementation(ctx)


def test_timing_floor_ceil_and_token_units_are_exact(tmp_path):
    case = AcquisitionCase(tmp_path)
    row = case.model('mp-001')
    row.update(t_start_ns=3000000001, t_generate_ns=3000000002, t_end_ns=3001000000)
    row['response']['new_token_ids'] = list(range(3, 35))
    row['response']['stop_reason'] = 'token_limit'
    output = P.project(case.context()); assert output == V.reconstruct(case.context())
    q4row = output['q4_observations']['requests'][row['ordinal']]
    assert (q4row['t_start_ms'], q4row['t_end_ms']) == (3000, 3001)
    assert q4row['input_tokens'] == 2 and q4row['output_tokens'] == 32
    assert q4row['cost_usd'] is None
    assert output['q4_plan']['pricing']['output_usd_per_million_tokens'] == '2.5'


@pytest.mark.parametrize('fault', ['latency', 'cost', 'tokens', 'warmup', 'context_digest',
                                   'family_ordinal', 'response_bytes', 'manifest_count',
                                   'manifest_hash', 'source_digest', 'extra_authority'])
def test_rehashed_projection_candidates_do_not_override_reconstruction(tmp_path, fault):
    case = AcquisitionCase(tmp_path); ctx = case.context(); output = P.project(ctx)
    changed = copy.deepcopy(output)
    row = changed['q4_observations']['requests'][2]
    if fault == 'latency': row['t_end_ms'] = row['t_start_ms']
    elif fault == 'cost': row['cost_usd'] = '0'
    elif fault == 'tokens': row['input_tokens'] -= 1
    elif fault == 'warmup': changed['q4_plan']['warmup_n'] += 1
    elif fault == 'context_digest': row['input_sha256'] = text_hash('different context')
    elif fault == 'family_ordinal': changed['family_observations']['model']['records'][0]['ordinal'] = 2
    elif fault == 'response_bytes': changed['family_observations']['model']['records'][0]['response_utf8'] += ' '
    elif fault == 'manifest_count': changed['q4_observations']['dataset_manifest']['sampling']['n'] = 200
    elif fault == 'manifest_hash': changed['q4_observations']['dataset_manifest']['hashes']['input_sha256'] = text_hash('other rows')
    elif fault == 'source_digest': changed['q4_plan']['subject']['source_sha256'] = ctx['prelaunch']['source']['files'][0]['sha256']
    elif fault == 'extra_authority': changed['family_observations']['tokenization_verification'] = 'MATCH'
    # Even freshly recomputed outer dependencies cannot authorize changed data.
    changed['q4_observations']['plan_sha256'] = C.digest(C.encode(changed['q4_plan']))
    if fault != 'manifest_hash':
        changed['q4_observations']['dataset_manifest']['hashes']['input_sha256'] = C.digest(C.encode(changed['q4_observations']['requests']))
    with pytest.raises(C.AcquisitionError, match='acquisition_projection_mismatch'):
        V.verify(ctx, changed)


@pytest.mark.parametrize('fault', ['missing_call', 'reversed_clock', 'wrong_clock', 'missing_response',
                                   'incomplete', 'missing_sanitizer', 'reused_execution'])
def test_incomplete_or_contradictory_capture_cannot_become_q4_exclusions(tmp_path, fault):
    case = AcquisitionCase(tmp_path)
    if fault == 'missing_call': case.transcript['model_records'].pop()
    elif fault == 'reversed_clock': case.model('mp-001')['t_end_ns'] = case.model('mp-001')['t_start_ns'] - 1
    elif fault == 'wrong_clock': case.transcript['clock'] = 'wall_clock_ms'
    elif fault == 'missing_response': case.model('mp-001')['response'] = None
    elif fault == 'incomplete':
        case.transcript['terminal'].update(status='incomplete', failure_code='synthetic_timeout')
    elif fault == 'missing_sanitizer': case.transcript['sanitizer_records'].pop()
    elif fault == 'reused_execution': case.model('mp-002')['execution_id'] = case.model('mp-001')['execution_id']
    ctx = case.context()
    for implementation in (P.project, V.reconstruct):
        with pytest.raises(C.AcquisitionError):
            implementation(ctx)


def test_manifest_preserves_wall_window_and_hashes_full_observation_array(tmp_path):
    case = AcquisitionCase(tmp_path); output = P.project(case.context())
    observations = output['q4_observations']; manifest = observations['dataset_manifest']
    assert manifest['time_range'] == {'from': case.transcript['observer']['started_at_utc'],
                                      'to': case.transcript['observer']['finished_at_utc']}
    assert manifest['hashes']['input_sha256'] == C.digest(C.encode(observations['requests']))
    assert manifest['hashes']['input_sha256'] != C.digest(C.encode(observations['requests'][2:]))
    assert manifest['hashes']['input_sha256'] != C.digest(C.encode(output['q4_plan']['requests']))
    assert len(observations['requests']) == 202
    assert not {r['application_id'] for r in case.transcript['sanitizer_records']} & {
        r['request_id'] for r in observations['requests']}


def test_independent_json_string_encoding_covers_controls_and_non_ascii():
    value = ''.join(chr(i) for i in range(128)) + '\u00e9\u2028\uffff\U0001f331\U0010ffff'
    assert V._ascii_string(value) == json.dumps(value, ensure_ascii=True,
                                               separators=(',', ':'), allow_nan=False)


def test_checker_has_no_producer_dependency():
    import ast
    tree = ast.parse((TOOLS / 'check_required_gate_acquisition_projection_v0.py').read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name != 'project_required_gate_acquisition_v0' for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            assert node.module != 'project_required_gate_acquisition_v0'


@pytest.mark.parametrize('representation', ['canonical', 'reformatted', 'wrong_external_digest'])
def test_candidate_file_check_keeps_receipt_and_embedded_plan_bound_to_exact_bytes(
        tmp_path, monkeypatch, representation):
    # This seam supplies an already admitted synthetic capture. It deliberately
    # does not replace the real Git/source validation of the native CLI path.
    case = AcquisitionCase(tmp_path); ctx = case.context(); output = P.project(ctx)
    monkeypatch.setattr(C, 'load_capture', lambda *args, **kwargs: ctx)
    monkeypatch.setattr(C, 'bind_implementation', lambda *args, **kwargs: True)
    argv = ['--source-root', str(ROOT), '--prelaunch', str(tmp_path / 'unused-prelaunch'),
            '--expected-prelaunch-sha256', ctx['binding']['sha256'],
            '--transcript', str(tmp_path / 'unused-transcript'),
            '--expected-transcript-sha256', ctx['transcript_binding']['sha256']]
    for field, argument in (('family_observations', 'family'), ('q4_plan', 'q4-plan'),
                             ('q4_observations', 'q4-observations')):
        raw = C.encode(output[field])
        if field == 'q4_plan' and representation == 'reformatted':
            raw = json.dumps(output[field], separators=(',', ':')).encode('utf-8')
        path = tmp_path / (argument + '.json'); path.write_bytes(raw)
        pin = C.digest(raw)
        if field == 'q4_plan' and representation == 'wrong_external_digest':
            pin = '0' * 64
        argv.extend(['--' + argument, str(path), '--expected-' + argument + '-sha256', pin])
    destination = tmp_path / 'projection-receipt.json'
    result = V.main([*argv, '--out', str(destination)])
    if representation == 'canonical':
        assert result == 0
        receipt = json.loads(destination.read_bytes())
        assert receipt['projections']['q4_plan']['sha256'] == C.digest((tmp_path / 'q4-plan.json').read_bytes())
    else:
        assert result == 2 and not destination.exists()


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
