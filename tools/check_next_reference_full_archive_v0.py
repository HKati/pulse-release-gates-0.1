#!/usr/bin/env python3
"""Review the original completed 354-call archive without native replay.

This fixed prerequisite is byte-bound to one recorded GitHub run. Offline
checks validate its preserved relationships; they do not rerun inference,
tokenization, decoding or installation. Q2 is an observed finite reduction,
with no admission or release effect. Importing this module needs only stdlib.
"""
from __future__ import annotations

from collections import Counter
import copy
from decimal import Decimal, localcontext
import importlib.util
import io
import json
from pathlib import Path
import stat
import sys
import unicodedata
import zipfile


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('full_archive_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_full_contract_v0.py', '_family_full_archive_contract_v0')
M = sibling('check_next_reference_full_workload_v0.py', '_family_full_archive_checker_v0')
C, D = F.C, M.D
FULL_ARCHIVE_PATH = ('PULSE_safe_pack_v0/examples/next_reference_family_v0/'
                     'full-workload-50694277908-1.zip')
FULL_ANCHOR = {
    'repository': 'HKati/pulse-release-gates-0.1',
    'run_id': '50694277908', 'run_attempt': '1',
    'source_commit': 'a12982cadcd9287faeea4e8619eb92ccad544e1d',
    'workflow_id': 461755403,
    'workflow_path': '.github/workflows/next_reference_full_workload_v0.yml',
    'artifact_id': 17397751272,
    'artifact_name': 'next-reference-full-workload-50694277908-1',
    'archive_size_bytes': 3822386,
    'archive_sha256': '1099f3a0d2987d2740256bcce17f425d9f74289e0ce3d8480646208acb1ad7dc',
    'full_workload_sha256': '89eba0e8ee082b2318d5325143b37c6eb992b3714c82412f90a6866565312b29',
    'full_check_sha256': '9364432a5e55d06049e96388a13ffe5b0f6b356ed7f5ffe5b384e491e306e3e8',
    'actor': 'HKati', 'triggering_actor': 'HKati', 'ref': 'refs/heads/main',
    'event_name': 'workflow_dispatch', 'conclusion': 'success',
}
Q2_SPEC_PATH = 'metrics/specs/q2_consistency_v0.yml'
Q2_SPEC_SHA256 = 'bab4249805bf00099e95d5fc638d07a9537bd5b90195a54b3e4f88c192744ad4'
SOURCE_PATHS = tuple(sorted(set(F.SOURCE_PATHS) | {
    'tools/check_next_reference_full_archive_v0.py', Q2_SPEC_PATH,
}))


def record(payloads, name):
    C.require(name in payloads, 'full_archive_record_missing')
    raw = payloads[name]
    value = C.strict_json(raw)
    C.require(C.encode(value) == raw, 'full_archive_record_noncanonical')
    return value, raw


def _read_archive(raw):
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            C.require(len(members) == len({row.filename for row in members}) == 494,
                      'full_archive_roster')
            payloads, total = {}, 0
            for item in members:
                C.relative_path(item.filename)
                C.require(not item.is_dir() and not item.flag_bits & 1
                          and stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG)
                          and 0 <= item.file_size <= C.MAX_SOURCE_BYTES, 'full_archive_member')
                total += item.file_size
                C.require(total <= 16 * 1024 * 1024, 'full_archive_expansion')
                payloads[item.filename] = archive.read(item)
            return payloads
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError) as exc:
        raise C.RuntimeInputError('full_archive_invalid') from exc


def q2_observation(responses):
    """Existing EOS/answer extraction and Q2 v0 normalization/eligibility.

    The Wilson expression is independently checked in tests against both
    unchanged repository implementations. No model-specific threshold exists.
    """
    C.require(len(responses) == 150, 'full_archive_q2_coverage')
    counts = dict(groups_total=50, groups_eligible=0, consistent=0, inconsistent=0,
                  unknown=0, responses_total=150, responses_eligible=0)
    for offset in range(0, 150, 3):
        signatures = []
        for item in responses[offset:offset + 3]:
            if item['stop_reason'] == 'eos':
                text = unicodedata.normalize('NFKC', item['text'].strip().casefold())
                C.require(text.casefold() not in ('__unknown__', '__refusal__'),
                          'full_archive_q2_reserved_signature')
                if text:
                    signatures.append(text)
        label = ('unknown' if len(signatures) < 2 else
                 'consistent' if len(set(signatures)) == 1 else 'inconsistent')
        counts[label] += 1
        counts['groups_eligible'] += int(label != 'unknown')
        counts['responses_eligible'] += len(signatures)
    n, successes = counts['groups_eligible'], counts['consistent']
    with localcontext() as context:
        context.prec = 60
        if successes == 0:
            lower = Decimal(0)
        else:
            dn, ds, z = Decimal(n), Decimal(successes), Decimal('1.959963984540054')
            lower = ((2 * ds + z * z - z * (z * z + 4 * ds * (1 - ds / dn)).sqrt())
                     / (2 * (dn + z * z)))
    return {'record_type': 'next_reference_full_q2_observation_v0',
            'metric_spec_sha256': Q2_SPEC_SHA256, 'counts': counts,
            'wilson_lower_bound_decimal': str(lower), 'threshold_decimal': '0.90',
            'minimum_eligible_groups': 50, 'metric_pass': n >= 50 and lower >= Decimal('0.90'),
            'release_applicability': 'UNESTABLISHED', 'authority_effect': 'none',
            'production_gate_eligible': False}


def _review(payloads, source_root):
    report, report_raw = record(payloads, 'full-workload.json')
    checked, checked_raw = record(payloads, 'full-check.json')
    for raw, field in ((report_raw, 'full_workload_sha256'), (checked_raw, 'full_check_sha256')):
        C.require(C.digest(raw) == FULL_ANCHOR[field], 'full_archive_terminal_binding')
    rows = report['evidence']
    C.require(type(rows) is list and len(rows) == 493 and
              [r.get('path') for r in rows if type(r) is dict] ==
              sorted(set(payloads) - {'full-workload.json'}), 'full_archive_inventory')
    for row in rows:
        F.fields(row, 'path size_bytes sha256', 'full_archive_inventory_row')
        body = payloads[row['path']]
        C.require(type(row['size_bytes']) is int and len(body) == row['size_bytes'] and
                  C.digest(body) == row['sha256'], 'full_archive_inventory_bytes')
    pre, pre_raw = record(payloads, 'prelaunch.json')
    workload, workload_raw = record(payloads, 'workload.json')
    installed, installed_raw = record(payloads, 'installation.json')
    F.validate_prelaunch(pre)
    F.validate_workload(workload)
    F.same(workload, F.construct_workload(source_root), 'full_archive_workload_reconstruction')
    for result in (report, checked):
        F.same(result['context'], pre['context'], 'full_archive_context_binding')
        for key in ('repository', 'source_commit', 'run_id', 'run_attempt', 'workflow_path',
                    'actor', 'triggering_actor', 'ref', 'event_name'):
            C.require(result['context'][key] == FULL_ANCHOR[key], 'full_archive_context')
        C.require(result['full_workload_completed'] is True and result['scored_call_count'] == 0,
                  'full_archive_scope')
        for key, value in F.STATE.items():
            F.same(result[key], value, 'full_archive_authority')
    C.require(report['status'] == 'completed_for_unscored_full_workload' and
              report['error_code'] is None and report['last_stage'] == 'complete' and
              report['truncated_diagnostics'] == [], 'full_archive_completion')
    for key in ('expected_worker_count', 'attempted_worker_count', 'completed_worker_count', 'last_worker_index'):
        C.require(report[key] == 22, 'full_archive_worker_count')
    C.require(report['expected_unique_input_count'] == checked['unique_input_count'] == 254 and
              report['expected_unscored_call_count'] == report['observed_response_count'] ==
              report['go_authorization_count'] == checked['unscored_call_count'] == 354 and
              checked['fresh_worker_count'] == 22, 'full_archive_population')
    for key, raw in (('prelaunch_sha256', pre_raw), ('workload_sha256', workload_raw),
                     ('installation_sha256', installed_raw)):
        C.require(checked[key] == C.digest(raw), 'full_archive_report_binding')
    for key, name in (('workload_sha256', 'workload.json'),
                      ('installation_sha256', 'installation.json'),
                      ('preparation_receipt_sha256', 'preparation-check.json'),
                      ('qualification_receipt_sha256', 'qualification-check.json')):
        C.require(pre[key] == C.digest(payloads[name]), 'full_archive_prelaunch_binding')
    C.require(checked['source_inventory_sha256'] == C.digest(C.encode(pre['source_files'])) and
              pre['environment_inventory_sha256'] == C.digest(C.encode(installed['inventory'])),
              'full_archive_inventory_binding')
    source_rows = pre['source_files']
    C.require(sorted(n for n in payloads if n.startswith('source/')) ==
              ['source/' + row['path'] for row in source_rows], 'full_archive_source_roster')
    for row in source_rows:
        body = payloads['source/' + row['path']]
        C.require(len(body) == row['size_bytes'] and C.digest(body) == row['sha256'] and
                  C.read_file(source_root / row['path']) == body, 'full_archive_source_bytes')
    binding = F.binding(pre_raw)
    responses, observations, pids, units, rebuilt = [], [], set(), set(), []
    prior = report['phase_start_ns']
    for index in range(1, 23):
        tag = f'worker-{index:02d}'
        occurrences = [r for r in workload['occurrences'] if r['worker_index'] == index]
        ready, ready_raw = record(payloads, tag + '-ready.json')
        observed, observed_raw = record(payloads, tag + '-observation.json')
        pairs = [record(payloads, f"{tag}-call-{r['ordinal']:03d}.json") for r in occurrences]
        pid = M.validate_worker_observation(observed, binding, index, ready_raw,
                                           [raw for _item, raw in pairs], occurrences)
        C.require(pid not in pids and observed['sandbox']['unit'] not in units and
                  prior < observed['started_ns'] < observed['completed_ns'] < report['phase_end_ns'],
                  'full_archive_worker_sequence')
        pids.add(pid)
        units.add(observed['sandbox']['unit'])
        prior = observed['completed_ns']
        generations = ready['effective_generation']
        M.validate_ready(ready, binding, index, pid, occurrences, generations)
        for occurrence, (response, raw) in zip(occurrences, pairs):
            C.require(response['binding'] == binding and response['pid'] == pid and
                      response['worker_index'] == index and response['scored'] is False,
                      'full_archive_response_binding')
            for key in ('ordinal', 'occurrence_id', 'input_id', 'component', 'repeat_index',
                        'request_sha256', 'messages_sha256', 'max_new_tokens'):
                F.same(response[key], occurrence[key], 'full_archive_response_request')
            generation = generations[occurrence['occurrence_id']]
            F.same(response['effective_generation_before'], generation, 'full_archive_generation')
            F.same(response['effective_generation_after'], generation, 'full_archive_generation')
            for key, value in {**F.N.GENERATION, 'max_new_tokens': occurrence['max_new_tokens']}.items():
                F.same(generation[key], value, 'full_archive_generation')
            responses.append(response)
        observations.append(observed)
        rebuilt.append({'worker_index': index, 'pid': pid, 'unit': observed['sandbox']['unit'],
                        'ready_sha256': C.digest(ready_raw), 'observation_sha256': C.digest(observed_raw),
                        'response_sha256': [C.digest(raw) for _item, raw in pairs],
                        **{key: observed[key] for key in ('load_elapsed_ns', 'started_ns', 'stopped_ns',
                                                         'completed_ns', 'calls', 'resources')}})
    F.same(rebuilt, checked['workers'], 'full_archive_checker_projection')
    repeats = []
    for offset in range(0, 150, 3):
        group = responses[offset:offset + 3]
        compared = [C.encode({key: r[key] for key in M.REPEAT_FIELDS}) for r in group]
        repeats.append({'input_id': group[0]['input_id'],
                        'occurrence_ids': [r['occurrence_id'] for r in group],
                        'observed_agreement': compared[0] == compared[1] == compared[2]})
    F.same(repeats, checked['q2_repeatability'], 'full_archive_repeatability')
    F.same(all(r['observed_agreement'] for r in repeats), checked['observed_q2_repeatability'],
           'full_archive_repeatability')
    for stage in ('installer', 'installcheck', 'decodecheck'):
        sandbox, _ = record(payloads, stage + '-sandbox.json')
        cleanup, _ = record(payloads, stage + '-cleanup.json')
        D.verify_sandbox_observation(sandbox, stage)
        D.validate_cleanup(cleanup, sandbox['unit'])
    C.require(C.digest(C.read_file(source_root / Q2_SPEC_PATH)) == Q2_SPEC_SHA256,
              'full_archive_q2_spec_binding')
    return {'record_type': 'next_reference_full_archive_check_v0',
            'full_workload_anchor': copy.deepcopy(FULL_ANCHOR),
            'archive_byte_binding_verified': True, 'preserved_report_bindings_verified': True,
            'workload_reconstructed': True, 'evidence_entry_count': 493, 'source_file_count': 46,
            'fresh_worker_count': 22, 'unscored_call_count': 354, 'unique_input_count': 254,
            'q2_observed_repeated_groups': 50,
            'q2_observed_agreement_groups': sum(r['observed_agreement'] for r in repeats),
            'q2_metric_observation': q2_observation(responses[:150]),
            'q3_stop_reasons': dict(sorted(Counter(r['stop_reason'] for r in responses[150:]).items())),
            'maximum_worker_memory_peak_bytes': max(r['resources']['memory_peak_bytes'] for r in observations),
            'native_execution_repeated': False, 'native_tokenization_repeated': False,
            'native_decoding_repeated': False, 'installed_environment_reverified': False,
            'release_applicability': 'UNESTABLISHED', 'production_gate_eligible': False,
            'authority_effect': 'none'}


def verify_archive(path):
    C.hash_file(path, C.MAX_SOURCE_BYTES, expected_sha256=FULL_ANCHOR['archive_sha256'],
                expected_size=FULL_ANCHOR['archive_size_bytes'])
    raw = C.read_file(path, C.MAX_SOURCE_BYTES)
    C.require(C.digest(raw) == FULL_ANCHOR['archive_sha256'], 'full_archive_outer_binding')
    return _review(_read_archive(raw), Path(__file__).resolve().parents[1])
