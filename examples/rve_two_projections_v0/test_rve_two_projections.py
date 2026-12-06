"""Regression tests for the two-sheet RVE probe. Run with unittest or directly."""

from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import unittest

import rve_two_projections as probe


HERE = Path(__file__).resolve().parent


def encode(triples):
    return tuple(sum(1 << (int(n) - 1) for n in triple) for triple in triples)


ORIGINAL = encode(("124", "135", "236", "456", "123"))
SWAPPED = encode(("124", "135", "456", "236", "123"))


class TwoProjectionTests(unittest.TestCase):
    def test_first_sheet_and_present_validity_agree_before_continuations_split(self):
        self.assertEqual(sorted(ORIGINAL), sorted(SWAPPED))
        self.assertEqual(probe.first_gram(ORIGINAL), probe.first_gram(SWAPPED))
        for state in (ORIGINAL, SWAPPED):
            self.assertEqual(probe.direct_enabled(state), (probe.E,))
        self.assertEqual(probe.second_gram(ORIGINAL)[probe.DE], 0)
        self.assertEqual(probe.second_gram(SWAPPED)[probe.DE], 2)
        self.assertEqual(probe.direct_enabled(probe.step(ORIGINAL, probe.E)), (probe.D, probe.E))
        self.assertEqual(probe.direct_enabled(probe.step(SWAPPED, probe.E)), (2, probe.E))

    def test_disjoint_columns_alone_do_not_establish_the_conditional_domain(self):
        # Exchange D and E: the two triples stay disjoint but only D can run.
        state = encode(("124", "135", "236", "123", "456"))
        self.assertEqual(probe.second_gram(state)[probe.DE], 0)
        self.assertEqual(probe.direct_enabled(state), (probe.D,))
        self.assertNotIn(probe.E, probe.gram_enabled(probe.second_gram(state)))

    def test_squared_degree_deviation_gives_the_overlap_criterion(self):
        all_equal = encode(("123",) * 5)
        for state in (ORIGINAL, SWAPPED, probe.step(ORIGINAL, probe.E), all_equal):
            gram = probe.second_gram(state)
            for h in range(5):
                with self.subTest(state=state, h=h):
                    others = [col for j, col in enumerate(state) if j != h]
                    row_counts = [sum(1 for c in others if c & row) for row in probe.ROWS]
                    overlap_sum = sum((a & b).bit_count() for a, b in combinations(others, 2))
                    self.assertEqual(2 * (overlap_sum - 6), sum((r - 2) ** 2 for r in row_counts))
                    self.assertEqual(h in probe.gram_enabled(gram), overlap_sum == 6)
                    self.assertEqual(h in probe.direct_enabled(state), overlap_sum == 6)

    def test_named_gram_update_and_its_reverse(self):
        # The intermediate state allows both D and E; exercise both branches.
        state = probe.step(ORIGINAL, probe.E)
        gram = probe.second_gram(state)
        for h in (probe.D, probe.E):
            with self.subTest(h=h):
                target = probe.step(state, h)
                updated = probe.gram_step(gram, h)
                self.assertEqual(updated, probe.second_gram(target))
                self.assertEqual(probe.gram_enabled(updated), probe.direct_enabled(target))
                self.assertIn(h, probe.gram_enabled(updated))
                self.assertEqual(probe.gram_step(updated, h), gram)
                self.assertEqual(probe.step(target, h), state)

    def test_gram_walk_checks_each_named_operation_in_order(self):
        # E,D,D,E returns to the original state; another D is unavailable.
        state = ORIGINAL
        gram = probe.second_gram(state)
        for h in (probe.E, probe.D, probe.D, probe.E):
            self.assertIn(h, probe.gram_enabled(gram))
            state = probe.step(state, h)
            gram = probe.gram_step(gram, h)
            self.assertEqual(gram, probe.second_gram(state))
        self.assertEqual(state, ORIGINAL)
        self.assertNotIn(probe.D, probe.gram_enabled(gram))


class FullAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run = subprocess.run(
            [sys.executable, str(HERE / "rve_two_projections.py")],
            check=True,
            capture_output=True,
        )
        cls.output = run.stdout
        cls.report = json.loads(cls.output)

    def test_cli_reproduces_complete_reference_record(self):
        self.assertEqual(self.output, (HERE / "results.json").read_bytes())

    def test_reference_witness_records_the_two_observations_and_their_domain(self):
        self.assertEqual(self.report["authority_effect"], "none")
        witness = self.report["witness"]
        common_projection = [
            3, 2, 2, 1, 1, 0,  # row 1, columns 1..6
            3, 2, 1, 0, 1,     # row 2, columns 2..6
            3, 0, 1, 1,        # row 3, columns 3..6
            2, 1, 1,           # row 4, columns 4..6
            2, 1,              # row 5, columns 5..6
            2,
        ]
        cases = (
            ("original", ["124", "135", "236", "456", "123"], ["D", "E"], 0),
            ("C_and_D_exchanged", ["124", "135", "456", "236", "123"], ["C", "E"], 2),
        )
        for label, columns, enabled_after, overlap in cases:
            with self.subTest(label=label):
                row = witness[label]
                self.assertEqual(row["columns_A_to_E"], columns)
                self.assertEqual(row["first_gram_upper_triangle"], common_projection)
                self.assertEqual(row["enabled_before"], ["E"])
                self.assertEqual(row["enabled_after_E"], enabled_after)
                self.assertEqual(row["shared_partners_D_E"], overlap)
                after = probe.step(encode(columns), probe.E)
                self.assertEqual(list(probe.first_gram(after)), common_projection)

    def test_full_named_domain_and_conditional_subdomain(self):
        counts = self.report["counts"]
        self.assertEqual(counts["unlabeled_states"], 42_504)
        self.assertEqual(counts["labeled_states"], 20 ** 5)
        self.assertEqual(counts["active_labeled_states"], 167_600)
        self.assertEqual(counts["valid_labeled_steps"], 186_000)
        self.assertEqual(counts["E_valid_states"], 37_200)
        self.assertEqual(counts["D_valid_after_E_states"], 1_860)

    def test_ambiguous_and_observed_first_sheet_measurements(self):
        expected = {
            "any": (0, 42_204),
            "count": (120, 42_204),
            "D_now": (1_400, 42_204),
            "D_after_valid_E": (320, 1_400),
        }
        audit = self.report["C_fiber_audit"]
        self.assertEqual(set(audit), set(expected))
        for question, counts in expected.items():
            with self.subTest(question=question):
                row = audit[question]
                self.assertEqual((row["C_values_with_conflicting_answers"], row["observed_C_values"]), counts)

    def test_named_second_sheet_fibers(self):
        audit = self.report["G_fiber_audit"]
        self.assertEqual(set(audit), {"any", "count", "D_now", "D_after_valid_E"})
        for question, row in audit.items():
            with self.subTest(question=question):
                self.assertEqual(row["G_values_with_conflicting_answers"], 0)
                expected = 74 if question == "D_after_valid_E" else 3_008
                self.assertEqual(row["observed_G_values"], expected)
        self.assertEqual(self.report["distinct_named_G_with_valid_E_then_D"], 10)


if __name__ == "__main__":
    unittest.main()
