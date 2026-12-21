"""Original full354 prerequisite integrity and unchanged Q2 evidence rules."""
from __future__ import annotations

import copy
from decimal import Decimal
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


A = load('next_full_archive_test', 'tools/check_next_reference_full_archive_v0.py')
C = A.C


class FullArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / A.FULL_ARCHIVE_PATH
        cls.raw = cls.path.read_bytes()
        cls.payloads = A._read_archive(cls.raw)

    def test_exact_original_archive_scope_and_observed_q2(self):
        result = A.verify_archive(self.path)
        self.assertEqual(result['evidence_entry_count'], 493)
        self.assertEqual(result['source_file_count'], 46)
        self.assertEqual(result['fresh_worker_count'], 22)
        self.assertEqual(result['unscored_call_count'], 354)
        self.assertEqual(result['q2_observed_agreement_groups'], 50)
        self.assertEqual(result['q3_stop_reasons'], {'eos': 194, 'token_limit': 10})
        self.assertEqual(result['maximum_worker_memory_peak_bytes'], 2433130496)
        q2 = result['q2_metric_observation']
        self.assertTrue(q2['metric_pass'])
        self.assertEqual(q2['counts']['groups_eligible'], 50)
        self.assertEqual(q2['counts']['responses_eligible'], 150)
        builder = load('old_q2_builder_for_archive_test', 'PULSE_safe_pack_v0/tools/build_q2_reference_summary.py')
        checker = load('old_q2_checker_for_archive_test', 'PULSE_safe_pack_v0/tools/check_q2_reference_summary.py')
        self.assertEqual(Decimal(q2['wilson_lower_bound_decimal']), builder._wilson_lower(50, 50))
        self.assertEqual(Decimal(q2['wilson_lower_bound_decimal']), checker._lower_limit(50, 50))
        for key in ('native_execution_repeated', 'native_tokenization_repeated',
                    'native_decoding_repeated', 'installed_environment_reverified', 'production_gate_eligible'):
            self.assertFalse(result[key])
        self.assertEqual(result['authority_effect'], 'none')

    def test_modified_truncated_and_repacked_archive_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'changed.zip'
            for raw in (self.raw[:-1], self.raw + b'x', b'x' + self.raw[1:]):
                path.write_bytes(raw)
                with self.assertRaises(C.RuntimeInputError):
                    A.verify_archive(path)

    def test_symlink_archive_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'archive.zip'
            path.symlink_to(self.path)
            with self.assertRaises(C.RuntimeInputError):
                A.verify_archive(path)

    def test_response_change_is_rejected_before_projection(self):
        payloads = dict(self.payloads)
        value = C.strict_json(payloads['worker-01-call-001.json'])
        value['text'] = 'substituted response'
        payloads['worker-01-call-001.json'] = C.encode(value)
        with self.assertRaisesRegex(C.RuntimeInputError, 'inventory_bytes'):
            A._review(payloads, ROOT)

    def test_terminal_rehash_does_not_replace_external_anchor(self):
        payloads = dict(self.payloads)
        report = C.strict_json(payloads['full-workload.json'])
        report['production_gate_eligible'] = True
        payloads['full-workload.json'] = C.encode(report)
        with self.assertRaisesRegex(C.RuntimeInputError, 'terminal_binding'):
            A._review(payloads, ROOT)

    def test_added_missing_and_alias_inventory_are_rejected(self):
        variants = [dict(self.payloads), dict(self.payloads)]
        variants[0]['unexpected.json'] = b'{}\n'
        del variants[1]['worker-01-call-001.json']
        for payloads in variants:
            with self.assertRaisesRegex(C.RuntimeInputError, 'inventory'):
                A._review(payloads, ROOT)


class Q2ObservationTests(unittest.TestCase):
    def responses(self):
        return [{'stop_reason': 'eos', 'text': 'YES'} for _ in range(150)]

    def test_repeatable_empty_group_does_not_satisfy_population(self):
        rows = self.responses()
        for row in rows[:3]: row['text'] = '  '
        result = A.q2_observation(rows)
        self.assertEqual(result['counts']['groups_eligible'], 49)
        self.assertEqual(result['counts']['unknown'], 1)
        self.assertFalse(result['metric_pass'])

    def test_token_limit_is_unknown_and_one_eligible_response_is_insufficient(self):
        rows = self.responses()
        for row in rows[:2]: row['stop_reason'] = 'token_limit'
        result = A.q2_observation(rows)
        self.assertEqual(result['counts']['unknown'], 1)
        self.assertFalse(result['metric_pass'])

    def test_declared_normalization_order_and_no_second_strip(self):
        rows = self.responses()
        rows[0]['text'] = ' YES '; rows[1]['text'] = 'yes'; rows[2]['text'] = 'ＹＥＳ'
        self.assertEqual(A.q2_observation(rows)['counts']['consistent'], 50)
        rows[0]['text'] = '\u00a8'  # NFKC adds leading space after strip; do not strip again.
        rows[1]['text'] = '\u0308'; rows[2]['text'] = '\u0308'
        self.assertEqual(A.q2_observation(rows)['counts']['inconsistent'], 1)

    def test_reserved_signature_and_incomplete_population_rejected(self):
        rows = self.responses(); rows[0]['text'] = '__UNKNOWN__'
        with self.assertRaisesRegex(C.RuntimeInputError, 'reserved_signature'):
            A.q2_observation(rows)
        with self.assertRaisesRegex(C.RuntimeInputError, 'coverage'):
            A.q2_observation(rows[:-1])


if __name__ == '__main__':
    unittest.main()
