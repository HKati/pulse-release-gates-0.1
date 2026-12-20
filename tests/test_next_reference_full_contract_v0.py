"""Closed full-workload selection and preserved prerequisite, without native work."""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('_next_full_contract_test_v0',
                                             ROOT / 'tools/next_reference_full_contract_v0.py')
F = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = F
SPEC.loader.exec_module(F)
C = F.C
WORKLOAD = F.construct_workload(ROOT)


def prelaunch():
    """Explicit synthetic metadata for structural checks, not execution evidence."""
    return {'record_type': 'next_reference_full_prelaunch_v0',
            'context': {'repository': C.REPOSITORY, 'source_commit': 'a' * 40,
                'run_id': '90000000001', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
                'workflow_sha': 'a' * 40, 'actor': 'HKati', 'triggering_actor': 'HKati',
                'ref': 'refs/heads/main', 'event_name': 'workflow_dispatch',
                'python_version': '3.11.16', 'runner_image_os': 'ubuntu24',
                'runner_image_version': 'synthetic-only'},
            'source_files': [{'path': path, 'size_bytes': 1, 'sha256': 'b' * 64}
                             for path in F.SOURCE_PATHS],
            'preparation_anchor': copy.deepcopy(F.PREPARATION_ANCHOR),
            'preparation_receipt_sha256': 'c' * 64,
            'qualification_anchor': copy.deepcopy(F.QUALIFICATION_ANCHOR),
            'qualification_receipt_sha256': 'd' * 64, 'profile_sha256': F.PROFILE_SHA256,
            'workload_sha256': C.digest(C.encode(WORKLOAD)), 'installation_sha256': 'e' * 64,
            'environment_inventory_sha256': 'f' * 64, 'limits': copy.deepcopy(F.LIMITS),
            'state': copy.deepcopy(F.STATE)}


class FullContractTests(unittest.TestCase):
    def test_exact_expansion_matches_every_original_constructor_message_and_budget(self):
        builder = F.sibling('build_next_reference_workload_v0.py', '_full_expansion_test_builder_v0')
        selected = C.strict_json((ROOT / 'PULSE_safe_pack_v0/profiles/'
                                  'next_reference_cpu_model_v0.json').read_bytes())
        base = builder.construct(ROOT, selected)
        expanded = [row for row in base['requests'] for _repeat in range(row['repeats_per_request'])]
        self.assertEqual(len(expanded), 354)
        self.assertEqual(sum(row['component'] == 'q2_field_extraction' for row in expanded), 150)
        self.assertEqual(sum(row['component'] == 'q3_grounded_response' for row in expanded), 204)
        for observed, original in zip(WORKLOAD['occurrences'], expanded):
            for key in ('input_id', 'component', 'messages', 'messages_sha256', 'max_new_tokens'):
                self.assertEqual(observed[key], original[key])
        self.assertEqual(WORKLOAD['base_workload_sha256'], C.digest(builder.encode(base)))

    def test_entire_fresh_roster_group_order_and_distinct_request_identity(self):
        value = F.construct_workload(ROOT)
        F.validate_workload(value)
        rows = value['occurrences']
        self.assertEqual(len(rows), 354)
        self.assertEqual(len({row['occurrence_id'] for row in rows}), 354)
        self.assertEqual(len({row['input_id'] for row in rows}), 254)
        self.assertEqual([row['ordinal'] for row in rows], list(range(1, 355)))
        self.assertEqual([(row['input_id'], row['repeat_index']) for row in rows[:150]],
                         [(f'q2fx-{i:03d}', repeat) for i in range(1, 51) for repeat in (1, 2, 3)])
        source_order = json.loads((ROOT / 'PULSE_safe_pack_v0/examples/q3_native_capture_v0/'
                                  'TASK_ORDER.json').read_bytes())['task_ids']
        self.assertEqual([row['input_id'] for row in rows[150:]], source_order)
        self.assertEqual(rows[150]['input_id'], 'Q3P2-098-L')
        self.assertEqual(rows[-1]['input_id'], 'Q3P2-063-L')
        original_q2 = json.loads((ROOT / 'PULSE_safe_pack_v0/examples/'
                                  'q2_reference_field_extraction_v0/requests.json').read_bytes())
        for group, original in enumerate(original_q2['groups']):
            repeated = rows[group * 3:group * 3 + 3]
            self.assertEqual(len({row['request_sha256'] for row in repeated}), 1)
            self.assertNotEqual(repeated[0]['request_sha256'], original['request_sha256'])
            self.assertEqual(repeated[0]['messages'], original['request']['messages'])
        self.assertTrue(all(row['messages'][0]['content'] == 'You are a helpful AI assistant.'
                            for row in rows[150:]))
        self.assertTrue(all(not {'text', 'response', 'new_token_ids', 'label', 'probe_id'} & set(row)
                            for row in rows))

    def test_fixed_workers_cover_full_sequence_once_without_split_q2_group(self):
        chunks = [F.worker_occurrences(WORKLOAD, index) for index in range(1, 23)]
        self.assertEqual([len(chunk) for chunk in chunks], [30] * 5 + [12] * 17)
        self.assertEqual([row for chunk in chunks for row in chunk], WORKLOAD['occurrences'])
        for index, chunk in enumerate(chunks[:5], 1):
            self.assertEqual(len({row['input_id'] for row in chunk}), 10)
            self.assertEqual(chunk[0]['repeat_index'], 1)
            self.assertEqual(chunk[-1]['repeat_index'], 3)
        for index in (0, 23, True, 1.0, '1'):
            with self.subTest(index=index), self.assertRaises(ValueError):
                F.worker_occurrences(WORKLOAD, index)

    def test_new_selection_preserves_old_qualification_and_fixed_service_ceiling(self):
        profile = F.load_profile(ROOT)
        self.assertEqual(profile['schedule']['occurrence_count'], 354)
        self.assertEqual(profile['limits']['supervisor_seconds'], 18000)
        self.assertEqual(profile['limits']['worker_service_seconds'], 900)
        self.assertEqual(profile['limits']['fresh_worker_count'], 22)
        self.assertEqual(F.STATE, {'capture_authorized': False, 'production_gate_eligible': False,
                                  'metric_result': None, 'authority_effect': 'none'})
        old = F.N.load_profile(ROOT)
        self.assertEqual(old['limits']['fresh_worker_count'], 2)
        self.assertEqual(old['limits']['probes_per_worker'], 2)
        self.assertFalse(old['state']['full_workload_qualified'])
        self.assertEqual(len(F.SOURCE_PATHS), 46)
        self.assertTrue(set(F.N.SOURCE_PATHS).issubset(F.SOURCE_PATHS))
        self.assertIn(F.QUALIFICATION_ARCHIVE_PATH, F.SOURCE_PATHS)

    def test_missing_extra_duplicate_reordered_and_retained_occurrences_rejected(self):
        cases = []
        for change in (lambda rows: rows.pop(150), lambda rows: rows.append(copy.deepcopy(rows[0])),
                       lambda rows: rows.__setitem__(151, copy.deepcopy(rows[150])),
                       lambda rows: rows.__setitem__(slice(150, 152), list(reversed(rows[150:152])))):
            value = copy.deepcopy(WORKLOAD); change(value['occurrences']); cases.append(value)
        for key, item in (('text', 'historical answer'), ('probe_id', 'q3-long-context'),
                          ('retained_response_sha256', 'a' * 64), ('ordinal', True),
                          ('worker_index', 2), ('max_new_tokens', 256),
                          ('occurrence_id', 'q2fx-001-r01'), ('request_sha256', '0' * 64)):
            value = copy.deepcopy(WORKLOAD); value['occurrences'][0][key] = item; cases.append(value)
        for index, case in enumerate(cases):
            with self.subTest(case=index), self.assertRaises(ValueError):
                F.validate_workload(case)

    def test_relabelled_q3_swap_cannot_change_the_selected_order(self):
        value = copy.deepcopy(WORKLOAD)
        first, second = value['occurrences'][150:152]
        first['input_id'], second['input_id'] = second['input_id'], first['input_id']
        for row in (first, second):
            row['occurrence_id'] = f"qwen2_5_0_5b.full.v0.{row['input_id']}.r01"
            row['request_sha256'] = F.request_digest(row)
        value['workers'] = F.worker_rows(value['occurrences'])
        with self.assertRaisesRegex(ValueError, 'full_occurrence_order'):
            F.validate_workload(value)

    def test_message_digest_and_q2_repeats_are_not_independent_mutable_requests(self):
        value = copy.deepcopy(WORKLOAD)
        value['occurrences'][1]['messages'][1]['content'] += ' changed'
        with self.assertRaisesRegex(ValueError, 'full_messages_digest'):
            F.validate_workload(value)
        row = value['occurrences'][1]
        row['messages_sha256'] = C.digest(C.encode(row['messages']))
        row['request_sha256'] = F.request_digest(row)
        with self.assertRaisesRegex(ValueError, 'full_q2_repeat_request_changed'):
            F.validate_workload(value)

    def test_profile_model_count_and_authority_substitutions_rejected(self):
        for key, item in (('profile_sha256', '0' * 64), ('base_workload_sha256', '0' * 64),
                          ('input_selection_sha256', '0' * 64), ('scored', True),
                          ('occurrence_count', 353), ('worker_count', 23),
                          ('unique_input_count', 253), ('authority_effect', 'release'),
                          ('model', {'repository': 'old', 'revision': 'a' * 40}), ('extra', 1)):
            value = copy.deepcopy(WORKLOAD); value[key] = item
            with self.subTest(key=key), self.assertRaises(ValueError):
                F.validate_workload(value)
        value = copy.deepcopy(WORKLOAD)
        value['workers'][0]['occurrence_ids'].pop()
        with self.assertRaisesRegex(ValueError, 'full_worker_membership'):
            F.validate_workload(value)

    def test_exact_context_and_prelaunch_external_byte_binding(self):
        value = prelaunch(); F.validate_prelaunch(value)
        raw = C.encode(value)
        self.assertEqual(F.binding(raw), {'prelaunch_sha256': C.digest(raw),
            'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(WORKLOAD)),
            'installation_sha256': 'e' * 64})
        for key, item in (('run_attempt', '2'), ('actor', 'other'), ('triggering_actor', 'other'),
                          ('ref', 'refs/heads/feature'), ('workflow_path', F.N.WORKFLOW_PATH),
                          ('workflow_sha', 'b' * 40), ('run_id', F.QUALIFICATION_ANCHOR['run_id']),
                          ('python_version', '3.11'), ('extra', True)):
            changed = copy.deepcopy(value); changed['context'][key] = item
            with self.subTest(key=key), self.assertRaises(ValueError):
                F.validate_prelaunch(changed)
        for raw_changed in (raw + b' ', json.dumps(value, indent=2).encode(),
                             raw.replace(b'"record_type":', b'"record_type":"x","record_type":', 1)):
            with self.assertRaises(ValueError): F.binding(raw_changed)

    def test_profile_source_prerequisite_and_limits_mutation_rejected(self):
        value = prelaunch()
        changes = [lambda v: v['source_files'].pop(),
                   lambda v: v['source_files'][0].update(size_bytes=True),
                   lambda v: v['qualification_anchor'].update(run_attempt='2'),
                   lambda v: v['preparation_anchor'].update(run_id='1'),
                   lambda v: v['limits'].update(worker_service_seconds=1200),
                   lambda v: v['state'].update(capture_authorized=True),
                   lambda v: v.update(qualification_receipt_sha256=None),
                   lambda v: v.update(profile_sha256='0' * 64)]
        for change in changes:
            changed = copy.deepcopy(value); change(changed)
            with self.assertRaises(ValueError): F.validate_prelaunch(changed)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / F.PROFILE_PATH; path.parent.mkdir(parents=True)
            path.write_bytes(F.PROFILE_BYTES + b' ')
            with self.assertRaisesRegex(ValueError, 'full_profile_binding'): F.load_profile(root)


class PreservedQualificationTests(unittest.TestCase):
    def test_original_archive_and_closed_reports_without_claiming_native_replay(self):
        result = F.verify_qualification_archive(ROOT / F.QUALIFICATION_ARCHIVE_PATH)
        self.assertEqual(result['qualification_anchor'], F.QUALIFICATION_ANCHOR)
        self.assertTrue(result['archive_byte_binding_verified'])
        self.assertTrue(result['preserved_report_bindings_verified'])
        self.assertFalse(result['native_execution_repeated'])
        self.assertEqual(result['evidence_entry_count'], 75)
        self.assertEqual(result['source_file_count'], 39)
        self.assertEqual(result['authority_effect'], 'none')

    def test_changed_repacked_and_symlink_archive_rejected(self):
        original = ROOT / F.QUALIFICATION_ARCHIVE_PATH
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            changed = root / 'changed.zip'
            raw = bytearray(original.read_bytes()); raw[-1] ^= 1; changed.write_bytes(raw)
            with self.assertRaises(ValueError): F.verify_qualification_archive(changed)
            repacked = root / 'repacked.zip'
            with zipfile.ZipFile(original) as source, zipfile.ZipFile(repacked, 'w') as destination:
                for name in source.namelist(): destination.writestr(name, source.read(name))
            with self.assertRaises(ValueError): F.verify_qualification_archive(repacked)
            alias = root / 'alias.zip'; alias.symlink_to(original)
            with self.assertRaises(ValueError): F.verify_qualification_archive(alias)


if __name__ == '__main__':
    unittest.main()
