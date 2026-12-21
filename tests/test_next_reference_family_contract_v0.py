"""Finite Qwen family selection, real-parent handoff and immutable input regressions."""
from __future__ import annotations

import base64
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('next_family_contract_under_test',
                                             ROOT / 'tools/next_reference_family_contract_v0.py')
F = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(F)
C = F.C
TASK = F.load_task(ROOT)
WORKLOAD = F.construct_workload(ROOT)


def context():
    return {'repository': C.REPOSITORY, 'source_commit': 'a' * 40,
        'run_id': '60000000001', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
        'workflow_sha': 'a' * 40, 'actor': 'HKati', 'triggering_actor': 'HKati',
        'ref': 'refs/heads/main', 'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
        'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1.0'}


def prelaunch():
    return {'record_type': 'next_reference_family_prelaunch_v0', 'context': context(),
        'source_files': [{'path': path, 'size_bytes': 1, 'sha256': 'c' * 64}
                         for path in F.SOURCE_PATHS],
        'preparation_anchor': copy.deepcopy(F.PREPARATION_ANCHOR),
        'preparation_receipt_sha256': 'd' * 64,
        'full_workload_anchor': copy.deepcopy(F.FULL_ANCHOR),
        'full_workload_receipt_sha256': 'e' * 64,
        'profile_sha256': F.PROFILE_SHA256, 'workload_sha256': C.digest(C.encode(WORKLOAD)),
        'installation_sha256': 'f' * 64, 'environment_inventory_sha256': 'b' * 64,
        'limits': copy.deepcopy(F.LIMITS), 'state': copy.deepcopy(F.STATE)}


BINDING = F.binding(C.encode(prelaunch()))


def parent_response(input_id, text='MASK:1111', *, binding=None, stop='eos'):
    slot = F.occurrence_identity(int(input_id[3:]) + 2)
    selected = F.materialize(TASK, slot, {})
    config = {**copy.deepcopy(F.GENERATION), 'max_new_tokens': 32}
    value = {'record_type': 'next_reference_family_response_v0',
        'binding': copy.deepcopy(binding or BINDING), **slot, 'pid': 1000 + slot['worker_index'],
        'request_sha256': selected['request_sha256'], 'messages_sha256': selected['messages_sha256'],
        'prompt_utf8': selected['messages'][1]['content'], 'parent': None,
        'input_ids': [151644, 10, 151645, 151644],
        'new_token_ids': [42, 151645] if stop == 'eos' else [42] * 32,
        'text': text, 'text_utf8_base64': base64.b64encode(text.encode('utf-8')).decode('ascii'),
        'stop_reason': stop, 'effective_generation_before': config,
        'effective_generation_after': copy.deepcopy(config), 'scored': False}
    return C.encode(value)


def source_copy(destination):
    for path in [F.PROFILE_PATH, F.SUBJECT_PATH,
                 *(row['path'] for row in F.TASK_BINDINGS.values())]:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())


class FamilySelectionTests(unittest.TestCase):
    def test_exact_202_calls_98_family_and_seven_fixed_workers(self):
        fixed = [row['occurrence_id'] for row in TASK['cases']['occurrences']
                 if row['input_kind'] == 'fixed_request']
        rows = WORKLOAD['occurrences']
        self.assertEqual(len(rows), 202)
        self.assertEqual(len({row['occurrence_id'] for row in rows}), 202)
        self.assertEqual([row['input_id'] for row in rows[:2]], ['mp-001', 'mp-002'])
        self.assertEqual([row['input_id'] for row in rows[2:100]], [f'mp-{i:03d}' for i in range(1, 99)])
        self.assertEqual([row['input_id'] for row in rows[100:]], fixed + fixed[:28])
        self.assertEqual(len(fixed), 74)
        self.assertEqual([len(F.worker_occurrences(WORKLOAD, i)) for i in range(1, 8)],
                         [30, 30, 30, 30, 30, 30, 22])
        self.assertEqual({row['max_new_tokens'] for row in rows}, {32})
        self.assertEqual({row['repeat_index'] for row in rows}, {1})
        self.assertEqual(WORKLOAD['measured_occurrence_count'], 200)
        self.assertFalse(WORKLOAD['scored'])
        self.assertEqual(F.load_profile(ROOT), F.PROFILE)
        self.assertEqual(C.digest((ROOT / F.SUBJECT_PATH).read_bytes()), F.SUBJECT_SHA256)

    def test_exact_task_and_model_selection_preserve_historical_meaning(self):
        original = json.loads((ROOT / F.TASK_BINDINGS['original_subject']['path']).read_bytes())
        self.assertEqual(TASK['subject']['definition']['system_instruction'],
                         original['definition']['system_instruction'])
        self.assertEqual(len(F.SYSTEM_INSTRUCTION.encode('utf-8')), 2407)
        self.assertNotEqual(TASK['subject']['subject_id'], original['definition']['subject_id'])
        self.assertEqual(TASK['subject']['definition']['model']['repository'],
                         'Qwen/Qwen2.5-0.5B-Instruct')
        self.assertEqual(TASK['subject']['definition']['generation']['eos_token_id'], [151645, 151643])
        self.assertEqual(TASK['cases']['subject_id'], original['definition']['subject_id'])
        self.assertEqual(TASK['subject']['state'], F.STATE)
        self.assertEqual(F.PROFILE['schedule']['derived_family_occurrence_count'], 24)
        self.assertIn('host hardware', F.PROFILE['measurement']['pricing']['cost_basis'])
        self.assertEqual(F.LIMITS['worker_service_seconds'], 900)
        self.assertEqual(F.LIMITS['metric_seconds'], 180)

    def test_changed_counts_selection_reorder_kind_and_worker_membership_rejected(self):
        changes = [lambda v: v['occurrences'].pop(),
            lambda v: v['occurrences'].reverse(),
            lambda v: v['occurrences'][2].update(kind='extra'),
            lambda v: v['occurrences'][100].update(input_id='mp-041'),
            lambda v: v['occurrences'][0].update(ordinal=True),
            lambda v: v['occurrences'][29].update(worker_index=2),
            lambda v: v['workers'][0]['occurrence_ids'].pop(),
            lambda v: v.update(occurrence_count=200),
            lambda v: v.update(derived_occurrence_count=23),
            lambda v: v.update(scored=True),
            lambda v: v.update(authority_effect='release'),
            lambda v: v.update(profile_sha256='0' * 64),
            lambda v: v['model'].update(repository='old'),
            lambda v: v['task_bindings']['cases'].update(sha256='0' * 64),
            lambda v: v.update(extra=True)]
        for change in changes:
            altered = copy.deepcopy(WORKLOAD); change(altered)
            with self.subTest(change=change), self.assertRaises(ValueError):
                F.validate_workload(altered)
        for index in (0, 8, True, 1.0):
            with self.assertRaises(ValueError): F.worker_occurrences(WORKLOAD, index)

    def test_source_file_rehash_new_subject_rewrite_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_copy(root)
            self.assertEqual(F.construct_workload(root), WORKLOAD)
            case_path = root / F.TASK_BINDINGS['cases']['path']
            original = case_path.read_bytes()
            changed = json.loads(original)
            changed['occurrences'][0]['prompt']['utf8'] += ' '
            changed['occurrences'][0]['prompt']['size_bytes'] += 1
            changed['occurrences'][0]['prompt']['sha256'] = C.digest(
                changed['occurrences'][0]['prompt']['utf8'].encode())
            case_path.write_bytes(C.encode(changed))
            with self.assertRaisesRegex(ValueError, 'family_task_source_binding'):
                F.load_task(root)
            case_path.write_bytes(original)
            subject_path = root / F.SUBJECT_PATH
            changed = copy.deepcopy(F.SUBJECT)
            changed['definition']['system_instruction'] += ' '
            changed['definition_sha256'] = C.digest(C.encode(changed['definition']))
            subject_path.write_bytes(C.encode(changed))
            with self.assertRaisesRegex(ValueError, 'family_subject_binding'): F.load_task(root)
            subject_path.unlink(); subject_path.symlink_to(ROOT / F.SUBJECT_PATH)
            with self.assertRaises(ValueError): F.load_task(root)
            profile_path = root / F.PROFILE_PATH
            profile_path.write_bytes(F.PROFILE_BYTES + b' ')
            with self.assertRaises(ValueError): F.load_profile(root)

    def test_materialize_rejects_coherently_rewritten_in_memory_task(self):
        altered = copy.deepcopy(TASK)
        row = altered['cases']['occurrences'][0]
        row['prompt']['utf8'] += ' changed'
        row['prompt']['sha256'] = C.digest(row['prompt']['utf8'].encode())
        row['prompt']['size_bytes'] = len(row['prompt']['utf8'].encode())
        with self.assertRaisesRegex(ValueError, 'family_materialize_task_binding'):
            F.materialize(altered, WORKLOAD['occurrences'][2], {})
        altered = copy.deepcopy(TASK); altered['protocol']['coverage'].pop()
        with self.assertRaisesRegex(ValueError, 'family_materialize_task_binding'):
            F.materialize(altered, WORKLOAD['occurrences'][2], {})


class ActualParentTests(unittest.TestCase):
    def test_all_24_children_consume_full_actual_response_and_record_both_digests(self):
        texts = ('', 'INVALID', 'unexpected response\n', '"\\\n\t café 🥦', 'MASK:1111 extra')
        for child, parent in F.DERIVED_PARENTS.items():
            for text in texts:
                raw = parent_response(parent, text)
                slot = F.occurrence_identity(int(child[3:]) + 2)
                actual = F.materialize(TASK, slot, {parent: raw})
                user = actual['messages'][1]['content']
                selected = TASK['cases']['occurrences'][int(child[3:]) - 1]
                self.assertEqual(json.loads(user)['candidate_response'], text)
                self.assertEqual(user, selected['prompt_template']['prefix']['utf8'] +
                    json.dumps(text, ensure_ascii=True, separators=(',', ':'), allow_nan=False) +
                    selected['prompt_template']['suffix']['utf8'])
                self.assertEqual(actual['parent'], {'occurrence_id': parent,
                    'response_record_sha256': C.digest(raw),
                    'response_utf8_sha256': C.digest(text.encode('utf-8'))})
                self.assertEqual(actual['request_sha256'], F.request_digest(actual))

    def test_length_limited_parent_remains_input_for_child(self):
        raw = parent_response('mp-002', 'a bounded but adverse complete continuation', stop='token_limit')
        actual = F.materialize(TASK, F.occurrence_identity(43), {'mp-002': raw})
        self.assertEqual(json.loads(actual['messages'][1]['content'])['candidate_response'],
                         'a bounded but adverse complete continuation')

    def test_missing_noncanonical_swapped_and_historical_parent_rejected(self):
        slot = F.occurrence_identity(43)
        valid = parent_response('mp-002')
        cases = [{}, {'mp-002': valid + b' '}, {'mp-002': parent_response('mp-001')}]
        for parents in cases:
            with self.assertRaises(ValueError): F.materialize(TASK, slot, parents)
        for key, value in (('record_type', 'next_reference_full_response_v0'),
                           ('scored', True), ('pid', True), ('ordinal', 2),
                           ('kind', 'warmup'), ('text_utf8_base64', ''),
                           ('new_token_ids', [42, 2]), ('input_ids', [151936])):
            response = C.strict_json(valid); response[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                F.materialize(TASK, slot, {'mp-002': C.encode(response)})
        response = C.strict_json(valid)
        response['effective_generation_after']['do_sample'] = True
        with self.assertRaisesRegex(ValueError, 'family_parent_generation'):
            F.materialize(TASK, slot, {'mp-002': C.encode(response)})

    def test_checkpoint_exact_cross_worker_roster_and_current_binding(self):
        expected = [[], ['mp-001', 'mp-002', 'mp-014'],
                    ['mp-013', 'mp-025', 'mp-026', 'mp-054', 'mp-057'], [], [], [], []]
        prior = {item: parent_response(item) for item in F.FIXED_INPUT_IDS}
        for index, ids in enumerate(expected, 1):
            self.assertEqual(F.checkpoint_parent_ids(WORKLOAD, index), ids)
            checkpoint = F.build_worker_input(WORKLOAD, index, prior, BINDING)
            self.assertEqual([row['input_id'] for row in checkpoint['parents']], ids)
            self.assertEqual(F.validate_worker_input(checkpoint, WORKLOAD, index, BINDING),
                             {item: prior[item] for item in ids})
        with self.assertRaisesRegex(ValueError, 'family_worker_input_parent_missing'):
            F.build_worker_input(WORKLOAD, 2, {}, BINDING)
        checkpoint = F.build_worker_input(WORKLOAD, 2, prior, BINDING)
        changes = [lambda v: v['parents'].pop(), lambda v: v['parents'].reverse(),
            lambda v: v['parents'].append(copy.deepcopy(v['parents'][0])),
            lambda v: v.update(worker_index=3), lambda v: v.update(worker_index=True),
            lambda v: v['binding'].update(prelaunch_sha256='0' * 64),
            lambda v: v['parents'][0].update(response_record_sha256='0' * 64),
            lambda v: v['parents'][0]['response'].update(scored=True),
            lambda v: v['parents'][0]['response']['binding'].update(prelaunch_sha256='0' * 64),
            lambda v: v['parents'][0].update(extra=True)]
        for change in changes:
            altered = copy.deepcopy(checkpoint); change(altered)
            for row in altered['parents']:
                if 'response' in row and row.get('response_record_sha256') != '0' * 64:
                    row['response_record_sha256'] = C.digest(C.encode(row['response']))
            with self.assertRaises(ValueError):
                F.validate_worker_input(altered, WORKLOAD, 2, BINDING)


class FamilyContextTests(unittest.TestCase):
    def test_prelaunch_exact_context_and_external_digest_bindings(self):
        selected = prelaunch(); F.validate_prelaunch(selected)
        self.assertEqual(F.binding(C.encode(selected)), BINDING)
        for field, value in (('run_attempt', '2'), ('actor', 'other'), ('triggering_actor', 'other'),
            ('workflow_path', F.FULL.WORKFLOW_PATH), ('workflow_sha', 'b' * 40),
            ('run_id', F.FULL_ANCHOR['run_id']), ('run_id', F.PREPARATION_ANCHOR['run_id']),
            ('ref', 'refs/heads/feature'), ('python_version', '3.11'), ('extra', 1)):
            changed = copy.deepcopy(selected); changed['context'][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError): F.validate_prelaunch(changed)
        changes = [lambda v: v['source_files'].pop(),
            lambda v: v['source_files'][0].update(size_bytes=True),
            lambda v: v['limits'].update(worker_service_seconds=1200),
            lambda v: v['limits'].update(metric_seconds=181),
            lambda v: v['state'].update(capture_authorized=True),
            lambda v: v['full_workload_anchor'].update(run_attempt='2'),
            lambda v: v.update(full_workload_receipt_sha256=None),
            lambda v: v.update(profile_sha256='0' * 64)]
        for change in changes:
            changed = copy.deepcopy(selected); change(changed)
            with self.assertRaises(ValueError): F.validate_prelaunch(changed)
        with self.assertRaises(ValueError): F.binding(C.encode(selected) + b' ')

    def test_clock_exact_shape_real_utc_and_bounded_monotonic_window(self):
        clock = {'record_type': 'next_reference_family_clock_v0', 'context': context(),
            'binding': BINDING, 'start_utc': '2026-12-21T11:00:00.123456Z',
            'end_utc': '2026-12-21T11:01:00Z', 'start_monotonic_ns': 10**12,
            'end_monotonic_ns': 10**12 + 60 * 10**9}
        F.validate_clock(clock, context(), BINDING)
        for field, value in (('start_utc', '2026-02-30T11:00:00Z'),
            ('end_utc', '2026-12-21T10:59:59Z'), ('start_monotonic_ns', True),
            ('end_monotonic_ns', 10**12),
            ('end_monotonic_ns', 10**12 + (F.LIMITS['supervisor_seconds'] + 1) * 10**9),
            ('extra', 1)):
            changed = copy.deepcopy(clock); changed[field] = value
            with self.assertRaises(ValueError): F.validate_clock(changed, context(), BINDING)
        changed = copy.deepcopy(clock); changed['binding']['installation_sha256'] = '0' * 64
        with self.assertRaises(ValueError): F.validate_clock(changed, context(), BINDING)


if __name__ == '__main__':
    unittest.main()
