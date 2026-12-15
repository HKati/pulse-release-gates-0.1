#!/usr/bin/env python3
"""Closed acquisition IO controls; all observations and runtimes are synthetic.

The only subprocesses create and inspect a disposable local Git fixture. No
model, tokenizer, runtime interpreter, sanitizer, service or network is run.
Git membership is checked during preparation; frozen capture replay then checks
the selected bytes without requiring a copied .git database.
"""
from __future__ import annotations

import copy
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


_spec = importlib.util.spec_from_file_location('family_acquisition_io_fixtures',
    Path(__file__).with_name('test_required_gate_family_projection_v0.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
C, ROOT = F.C, F.ROOT


def _reindex(prelaunch):
    for ordinal, row in enumerate(prelaunch['requests']):
        row['ordinal'] = ordinal


@pytest.mark.parametrize('fault', [
    'unknown_field', 'bool_version', 'bool_warmup', 'bool_ordinal', 'bool_source_mode',
    'selection_hash', 'model_manifest_hash', 'missing_family', 'changed_family_id',
    'family_order', 'repeated_request', 'derived_slo', 'nonleading_warmup',
    'too_few_requests', 'too_many_requests', 'joint_call_limit', 'token_budget', 'retry',
    'bool_attempts', 'negative_rate', 'numeric_rate', 'price_precision', 'price_integer_width',
    'blank_cost_basis', 'currency', 'clock', 'token_units', 'conversion',
    'source_missing', 'source_extra', 'source_duplicate', 'source_parent_path',
])
def test_prelaunch_rejects_changed_closed_selection_before_execution(fault):
    case = F.AcquisitionCase(); value = case.prelaunch; rows = value['requests']
    pricing = value['measurement']['pricing']
    if fault == 'unknown_field': value['execution_authenticated'] = True
    elif fault == 'bool_version': value['schema_version'] = True
    elif fault == 'bool_warmup': value['warmup_n'] = True
    elif fault == 'bool_ordinal': rows[0]['ordinal'] = False
    elif fault == 'bool_source_mode': value['source']['files'][0]['executable'] = 0
    elif fault == 'selection_hash': value['selection']['model_cases'] = '0' * 64
    elif fault == 'model_manifest_hash': value['model_input_selection_sha256'] = '0' * 64
    elif fault == 'missing_family': rows.pop(10); _reindex(value)
    elif fault == 'changed_family_id': rows[2]['occurrence_id'] = 'mp-002'
    elif fault == 'family_order': rows[2], rows[3] = rows[3], rows[2]; _reindex(value)
    elif fault == 'repeated_request': rows[-1]['request_id'] = rows[-2]['request_id']
    elif fault == 'derived_slo': rows[-1]['occurrence_id'] = 'mp-041'
    elif fault == 'nonleading_warmup': rows[0]['kind'], rows[-1]['kind'] = rows[-1]['kind'], rows[0]['kind']
    elif fault == 'too_few_requests': rows.pop(); _reindex(value)
    elif fault == 'too_many_requests':
        for index in range(201):
            rows.append({'request_id': 'synthetic-excess-%03d' % index,
                         'kind': 'slo_measurement', 'occurrence_id': 'mp-001', 'ordinal': len(rows)})
    elif fault == 'joint_call_limit': value['limits']['maximum_model_calls'] = 98
    elif fault == 'token_budget': value['limits']['maximum_generated_tokens'] = 3136
    elif fault == 'retry': value['limits']['retries'] = 1
    elif fault == 'bool_attempts': value['limits']['attempts'] = True
    elif fault == 'negative_rate': pricing['input_usd_per_million_tokens'] = '-0.1'
    elif fault == 'numeric_rate': pricing['input_usd_per_million_tokens'] = 1.25
    elif fault == 'price_precision': pricing['input_usd_per_million_tokens'] = '0.0000000000000000001'
    elif fault == 'price_integer_width': pricing['output_usd_per_million_tokens'] = '1000000000000'
    elif fault == 'blank_cost_basis': pricing['cost_basis'] = ' \n\t'
    elif fault == 'currency': pricing['currency'] = 'EUR'
    elif fault == 'clock': value['measurement']['clock'] = 'wall_clock_ns'
    elif fault == 'token_units': value['measurement']['output_token_count'] = 'decoded_text_tokens_without_eos'
    elif fault == 'conversion': value['measurement']['conversion'] = 'round_nearest_ms'
    elif fault == 'source_missing': value['source']['files'].pop()
    elif fault == 'source_extra': value['source']['files'].append({
        'path': 'not-selected.py', 'size_bytes': 0, 'sha256': C.digest(b''), 'executable': False})
    elif fault == 'source_duplicate': value['source']['files'].append(copy.deepcopy(value['source']['files'][-1]))
    elif fault == 'source_parent_path': value['source']['files'][0]['path'] = '../other.py'
    with pytest.raises(C.AcquisitionError):
        C.validate_prelaunch(value, ROOT)


@pytest.mark.parametrize('warmup,slo_count', [(0, 102), (8, 302)])
def test_explicit_workload_boundaries_preserve_exact_family_and_fixed_extras(warmup, slo_count):
    case = F.AcquisitionCase(warmup_n=warmup, slo_n=slo_count)
    ctx = case.context(); C.validate_transcript(case.transcript, ctx)
    rows = ctx['prelaunch']['requests']
    assert [r['occurrence_id'] for r in rows[warmup:warmup + 98]] == case.cases['execution_order']
    assert [r['request_id'] for r in rows[warmup:warmup + 98]] == case.cases['execution_order']
    assert sum(r['kind'] == 'family' for r in rows) == 98
    assert len(rows) - warmup in (200, 400)
    assert all(not case.catalog[r['occurrence_id']]['depends_on']
               for r in rows if r['kind'] != 'family')
    assert case.prelaunch['limits']['maximum_generated_tokens'] == 32 * len(rows)


def test_selected_decimal_price_bounds_match_the_existing_q4_consumer():
    case = F.AcquisitionCase()
    case.prelaunch['measurement']['pricing'].update(
        input_usd_per_million_tokens='999999999999.999999999999999999',
        output_usd_per_million_tokens='0.000000000000000001')
    ctx = case.context()
    projection = F.P.project(ctx)
    Q = __import__('q4_request_io_v0')
    Q.validate(projection['q4_plan'], ROOT / Q.PLAN_SCHEMA_PATH)
    assert projection['q4_plan']['pricing'] == case.prelaunch['measurement']['pricing']


def _runtime_fixture(tmp_path):
    root = tmp_path / 'synthetic-runtime'
    (root / 'bin').mkdir(parents=True)
    (root / 'lib').mkdir()
    (root / 'bin/python').write_bytes(b'SYNTHETIC non-executed interpreter bytes\n')
    (root / 'bin/python').chmod(0o755)
    (root / 'lib/module.py').write_bytes(b'# Synthetic module; never imported.\n')
    (root / 'lib/module.py').chmod(0o644)
    (root / 'lib64').symlink_to('lib', target_is_directory=True)
    files = C.runtime_inventory(root)
    return root, {'interpreter': 'bin/python', 'files': files, 'sha256': C.digest(C.encode(files))}


def test_runtime_inventory_records_only_allowed_alias_without_executing_it(tmp_path):
    root, descriptor = _runtime_fixture(tmp_path)
    assert [row['path'] for row in descriptor['files']] == ['bin/python', 'lib/module.py', 'lib64']
    assert descriptor['files'][-1] == {'path': 'lib64', 'symlink': 'lib'}
    assert C.verify_runtime(root, descriptor) == descriptor['sha256']


@pytest.mark.parametrize('fault', ['python_alias', 'fifo', 'hardlink', 'writable_file',
    'writable_directory', 'root_alias', 'wrong_digest', 'added_file', 'duplicate_path',
    'bool_mode', 'nonexecutable_interpreter'])
def test_runtime_inventory_rejects_aliases_nonregular_files_and_changed_modes(tmp_path, fault):
    root, descriptor = _runtime_fixture(tmp_path)
    if fault == 'python_alias':
        (root / 'bin/python').unlink(); (root / 'bin/python').symlink_to('../lib/module.py')
    elif fault == 'fifo':
        (root / 'lib/module.py').unlink(); os.mkfifo(root / 'lib/module.py', 0o600)
    elif fault == 'hardlink': os.link(root / 'lib/module.py', tmp_path / 'external-alias')
    elif fault == 'writable_file': (root / 'lib/module.py').chmod(0o666)
    elif fault == 'writable_directory': (root / 'lib').chmod(0o777)
    elif fault == 'root_alias':
        alias = tmp_path / 'runtime-alias'; alias.symlink_to(root, target_is_directory=True); root = alias
    elif fault == 'wrong_digest': descriptor['sha256'] = '0' * 64
    elif fault == 'added_file': (root / 'lib/extra.py').write_bytes(b'# unselected\n')
    elif fault == 'duplicate_path':
        descriptor['files'].append(copy.deepcopy(descriptor['files'][0]))
        descriptor['sha256'] = C.digest(C.encode(descriptor['files']))
    elif fault == 'bool_mode':
        descriptor['files'][0]['mode'] = True
        descriptor['sha256'] = C.digest(C.encode(descriptor['files']))
    elif fault == 'nonexecutable_interpreter': (root / 'bin/python').chmod(0o644)
    with pytest.raises(C.AcquisitionError):
        C.verify_runtime(root, descriptor)


@pytest.mark.parametrize('fault', ['extra_field', 'bool_timestamp', 'overlap', 'reversed',
    'prepare_deadline', 'generate_deadline', 'identity', 'execution_reused', 'eos_missing',
    'eos_before_end', 'token_limit_short', 'context_overflow', 'missing_end', 'wall_iso',
    'wall_order', 'native_without_observer'])
def test_capture_rejects_contradictory_observations_after_outer_rebinding(fault):
    case = F.AcquisitionCase(); capture = case.transcript; row = case.model('mp-001')
    if fault == 'extra_field': capture['trusted'] = True
    elif fault == 'bool_timestamp': row['t_start_ns'] = True
    elif fault == 'overlap': row['t_start_ns'] = capture['model_records'][1]['t_end_ns'] - 1
    elif fault == 'reversed': row['t_end_ns'] = row['t_generate_ns'] - 1
    elif fault == 'prepare_deadline':
        row['t_generate_ns'] = row['t_start_ns'] + 15000000001
        row['t_end_ns'] = row['t_generate_ns']
    elif fault == 'generate_deadline': row['t_end_ns'] = row['t_generate_ns'] + 15000000001
    elif fault == 'identity': row['response']['request_id'] = 'different-request'
    elif fault == 'execution_reused': case.model('mp-002')['execution_id'] = row['execution_id']
    elif fault == 'eos_missing': row['response']['new_token_ids'] = [17, 18]
    elif fault == 'eos_before_end': row['response']['new_token_ids'] = [2, 17, 2]
    elif fault == 'token_limit_short':
        row['response']['stop_reason'] = 'token_limit'; row['response']['new_token_ids'] = [17]
    elif fault == 'context_overflow': row['ready']['prompt_token_ids'] = [1] * 8192
    elif fault == 'missing_end': capture['session_end'] = None
    elif fault == 'wall_iso': capture['observer']['started_at_utc'] = '2026-02-30T00:00:00Z'
    elif fault == 'wall_order': capture['observer']['finished_at_utc'] = '2026-12-14T00:00:00Z'
    elif fault == 'native_without_observer':
        capture['record_origin'] = 'recorded_unattested'
        capture['observer']['stderr_sha256'] = C.digest(b'')
    ctx = case.context()
    with pytest.raises(C.AcquisitionError):
        C.validate_transcript(capture, ctx)


def _partial_case(completed=3, attempted=True):
    case = F.AcquisitionCase(); capture = case.transcript
    capture['model_records'] = capture['model_records'][:completed]
    capture['session_end'] = None; capture['sanitizer_records'] = []
    planned = case.prelaunch['requests']
    capture['terminal'] = {'status': 'incomplete', 'failure_code': 'synthetic_timeout',
        'attempted_sanitizer_id': None,
        'attempted_request_id': planned[completed]['request_id'] if attempted else None,
        'unstarted_request_ids': [r['request_id'] for r in planned[completed + int(attempted):]],
        'unstarted_sanitizer_ids': [r[0] for r in C.sanitizer_selections(case.context())]}
    capture['observer']['partial_stdout_utf8'] = '{"record_type":"response","partial":'
    capture['observer']['cleanup'] = {'cleanup_complete': False, 'errors': ['synthetic cleanup error']}
    capture['observer']['cleanup_diagnostics'] = {'error': 'synthetic observer interruption'}
    return case


def test_partial_capture_preserves_complete_prefix_attempt_suffix_and_cleanup_error():
    case = _partial_case(); ctx = case.context(); before = C.encode(case.transcript)
    assert C.validate_transcript(case.transcript, ctx, require_complete=False) is case.transcript
    assert C.encode(case.transcript) == before
    assert len(case.transcript['model_records']) == 3
    assert case.transcript['terminal']['attempted_request_id'] == case.prelaunch['requests'][3]['request_id']
    assert case.transcript['observer']['cleanup']['cleanup_complete'] is False
    with pytest.raises(C.AcquisitionError, match='acquisition_incomplete'):
        C.validate_transcript(case.transcript, ctx, require_complete=True)


def test_partial_sanitizer_prefix_keeps_completed_model_session_without_projection():
    case = F.AcquisitionCase(); capture = case.transcript
    capture['sanitizer_records'] = capture['sanitizer_records'][:7]
    capture['terminal'].update(status='incomplete', failure_code='synthetic_sanitizer_interrupted',
        unstarted_sanitizer_ids=[r[0] for r in C.sanitizer_selections(case.context())][7:])
    assert C.validate_transcript(capture, case.context(), require_complete=False) is capture
    assert len(capture['model_records']) == 202 and capture['session_end'] is not None
    with pytest.raises(C.AcquisitionError, match='acquisition_incomplete'):
        C.validate_transcript(capture, case.context(), require_complete=True)


@pytest.mark.parametrize('fault', ['wrong_attempt', 'omitted_unstarted', 'reordered_unstarted',
                                  'missing_sanitizer_suffix', 'missing_failure_code'])
def test_partial_capture_requires_exact_remainder_accounting(fault):
    case = _partial_case(); terminal = case.transcript['terminal']
    if fault == 'wrong_attempt': terminal['attempted_request_id'] = case.prelaunch['requests'][2]['request_id']
    elif fault == 'omitted_unstarted': terminal['unstarted_request_ids'].pop()
    elif fault == 'reordered_unstarted': terminal['unstarted_request_ids'].reverse()
    elif fault == 'missing_sanitizer_suffix': terminal['unstarted_sanitizer_ids'].pop()
    elif fault == 'missing_failure_code': terminal['failure_code'] = None
    with pytest.raises(C.AcquisitionError):
        C.validate_transcript(case.transcript, case.context(), require_complete=False)


def _git(directory, *arguments):
    result = subprocess.run(['/usr/bin/git', '-C', str(directory),
        '-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgsign=false', *arguments],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=30, check=False, env={
            'PATH': '/usr/bin:/bin', 'LANG': 'C', 'GIT_CONFIG_NOSYSTEM': '1',
            'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_NO_REPLACE_OBJECTS': '1',
            'GIT_AUTHOR_NAME': 'Synthetic Fixture', 'GIT_COMMITTER_NAME': 'Synthetic Fixture',
            'GIT_AUTHOR_EMAIL': 'fixture@example.invalid', 'GIT_COMMITTER_EMAIL': 'fixture@example.invalid',
            'GIT_AUTHOR_DATE': '2026-12-15T00:00:00+00:00',
            'GIT_COMMITTER_DATE': '2026-12-15T00:00:00+00:00',
        })
    assert result.returncode == 0, result.stderr.decode('utf-8', errors='replace')
    return result.stdout


@pytest.fixture(scope='module')
def frozen_source(tmp_path_factory):
    """Prepare one disposable Git selection, then replay its frozen bytes."""
    directory = tmp_path_factory.mktemp('synthetic-acquisition-source')
    paths = C.selected_source_paths(ROOT)
    assert len(paths) == 39
    for relative in paths:
        destination = directory / relative; destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    _git(directory, 'init', '-q')
    _git(directory, 'add', '--', *paths)
    _git(directory, 'commit', '-q', '-m',
         'test: synthetic acquisition source snapshot\n\nSigned-off-by: Synthetic Fixture <fixture@example.invalid>')
    commit = _git(directory, 'rev-parse', 'HEAD').decode('ascii').strip()
    inventory = C.source_inventory(directory, commit)
    assert [row['path'] for row in inventory] == paths
    assert all(row['sha256'] == C.digest((directory / row['path']).read_bytes()) for row in inventory)
    # Only this disposable test repository loses Git metadata. Working-tree
    # history is never read, changed, committed, or used to manufacture a pin.
    shutil.rmtree(directory / '.git')
    return directory, {'commit': commit, 'files': inventory}


def _bound_case(frozen_source, tmp_path):
    directory, descriptor = frozen_source
    case = F.AcquisitionCase(tmp_path); case.root = directory
    case.prelaunch['source'] = copy.deepcopy(descriptor)
    case.transcript['observer']['source_after_sha256'] = C.digest(C.encode(descriptor))
    ctx = case.context()
    prelaunch_path, transcript_path = tmp_path / 'prelaunch.json', tmp_path / 'capture.json'
    prelaunch_raw, transcript_raw = C.encode(case.prelaunch), C.encode(case.transcript)
    prelaunch_path.write_bytes(prelaunch_raw); transcript_path.write_bytes(transcript_raw)
    return case, ctx, prelaunch_path, transcript_path


def test_git_verified_selection_replays_exact_bytes_without_git_database(frozen_source, tmp_path):
    case, ctx, prelaunch_path, transcript_path = _bound_case(frozen_source, tmp_path)
    assert not (case.root / '.git').exists()
    loaded = C.load_prelaunch(case.root, prelaunch_path.read_bytes(), ctx['binding']['sha256'])
    assert loaded['prelaunch']['source'] == frozen_source[1]
    capture = C.load_capture(case.root, prelaunch_path, ctx['binding']['sha256'],
                             transcript_path, ctx['transcript_binding']['sha256'])
    assert capture['transcript'] == case.transcript
    assert capture['transcript']['record_origin'] == 'synthetic'


@pytest.mark.parametrize('fault', ['bytes', 'mode', 'missing'])
def test_frozen_source_mutation_is_rejected_after_git_has_been_removed(frozen_source, tmp_path, fault):
    directory, descriptor = frozen_source
    changed = tmp_path / 'changed-source'; shutil.copytree(directory, changed, copy_function=shutil.copy2)
    target = changed / 'PULSE_safe_pack_v0/tools/project_required_gate_acquisition_v0.py'
    if fault == 'bytes': target.write_bytes(target.read_bytes() + b'\n# changed synthetic selection\n')
    elif fault == 'mode': target.chmod(target.stat().st_mode ^ 0o111)
    else: target.unlink()
    case = F.AcquisitionCase(); case.prelaunch['source'] = copy.deepcopy(descriptor)
    raw = C.encode(case.prelaunch)
    with pytest.raises(C.AcquisitionError):
        C.load_prelaunch(changed, raw, C.digest(raw))


@pytest.mark.parametrize('bad_digest', [None, False, '', '0' * 64])
def test_external_digest_is_mandatory_for_prelaunch_and_each_capture_input(
        frozen_source, tmp_path, bad_digest):
    case, ctx, prelaunch_path, transcript_path = _bound_case(frozen_source, tmp_path)
    with pytest.raises(C.AcquisitionError):
        C.load_prelaunch(case.root, prelaunch_path.read_bytes(), bad_digest)
    with pytest.raises(C.AcquisitionError):
        C.load_capture(case.root, prelaunch_path, bad_digest,
                       transcript_path, ctx['transcript_binding']['sha256'])
    with pytest.raises(C.AcquisitionError):
        C.load_capture(case.root, prelaunch_path, ctx['binding']['sha256'],
                       transcript_path, bad_digest)


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
