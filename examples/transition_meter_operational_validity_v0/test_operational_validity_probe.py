"""Regression and exhaustive checks for the operational-validity witness."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import operational_validity_probe as p


class OperationalValidityProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.analysis = p.exhaustive_analysis()
        cls.witness = p.witness_report()

    def test_exact_unlabeled_universe_size(self):
        self.assertEqual(len(p.TRIPLES), 20)
        self.assertEqual(len(p.universe()), 42504)
        self.assertEqual(self.analysis["unlabeled_state_count"], 42504)

    def test_closed_form_eligibility_matches_direct_removal_check_for_every_state(self):
        for state in p.universe():
            direct = p.direct_valid_positions(state)
            self.assertEqual(len(direct), p.eligible_identity_multiplicity(state))
            if direct:
                high_index = p.eligible_triple_index(state)
                self.assertIsNotNone(high_index)
                self.assertTrue(all(state[position] == high_index for position in direct))
            else:
                self.assertIsNone(p.eligible_triple_index(state))

    def test_every_valid_operation_is_involutive_and_preserves_pairwise_projection(self):
        checked = 0
        for state in p.universe():
            target = p.apply_unlabeled_operation(state)
            if target is None:
                continue
            checked += 1
            self.assertEqual(p.pairwise_projection(state), p.pairwise_projection(target))
            self.assertEqual(p.apply_unlabeled_operation(target), state)
        self.assertEqual(checked, 1700)

    def test_exact_pairwise_projection_fiber_structure(self):
        self.assertEqual(self.analysis["distinct_pairwise_projection_count"], 42204)
        self.assertEqual(self.analysis["pairwise_projection_fiber_sizes"], {"1": 41904, "2": 300})
        self.assertEqual(self.analysis["noninjective_projection_pair_count"], 300)

    def test_every_noninjective_fiber_is_exactly_one_nontrivial_operation_pair(self):
        self.assertTrue(self.analysis["all_noninjective_pairs_are_exactly_nontrivial_operation_pairs"])
        self.assertEqual(self.analysis["nontrivial_operation_pair_count"], 300)
        self.assertEqual(self.analysis["nontrivial_operation_state_count"], 600)

    def test_exact_operation_capability_counts(self):
        self.assertEqual(self.analysis["operation_capable_state_count"], 1700)
        self.assertEqual(
            self.analysis["state_count_by_eligible_identity_multiplicity"],
            {"1": 1380, "2": 300, "3": 20},
        )
        self.assertEqual(self.analysis["unlabeled_self_map_state_count"], 1100)

    def test_two_first_sheet_relabeling_orbits(self):
        orbits = self.analysis["first_sheet_relabeling_orbits"]
        self.assertEqual(len(orbits), 2)
        self.assertEqual(sorted(row["pair_count"] for row in orbits), [120, 180])
        signatures = {
            tuple(row["eligible_identity_multiplicity_signature"]): row["pair_count"]
            for row in orbits
        }
        self.assertEqual(signatures, {(1, 1): 180, (1, 2): 120})

    def test_identity_bound_witness_states_and_validity_sets(self):
        self.assertEqual(
            self.witness["states"]["U_E"],
            {"A": "124", "B": "135", "C": "236", "D": "456", "E": "123"},
        )
        self.assertEqual(
            self.witness["states"]["V_DE"],
            {"A": "356", "B": "246", "C": "145", "D": "123", "E": "123"},
        )
        self.assertEqual(
            self.witness["states"]["U_D"],
            {"A": "124", "B": "135", "C": "236", "D": "123", "E": "456"},
        )
        self.assertEqual(self.witness["validity_sets"], {"U_E": ["E"], "V_DE": ["D", "E"], "U_D": ["D"]})

    def test_witness_opens_and_closes_identity_bound_operations(self):
        transitions = {
            (row["source"], row["operation"], row["target"]): (row["opened"], row["closed"])
            for row in self.witness["transitions"]
        }
        self.assertEqual(transitions[("U_E", "E", "V_DE")], (["D"], []))
        self.assertEqual(transitions[("V_DE", "D", "U_D")], ([], ["E"]))
        self.assertEqual(transitions[("U_D", "D", "V_DE")], (["E"], []))

    def test_witness_retains_fifteen_or_nine_identity_bound_edges(self):
        self.assertEqual(self.witness["identity_bound_relation_count"], 15)
        self.assertEqual(
            self.witness["retained_identity_bound_edges_relative_to_U_E"],
            {"E_then_E": 15, "E_then_D": 9},
        )

    def test_unlabeled_projection_loses_identity_bound_validity(self):
        projection = self.witness["unlabeled_projection"]
        self.assertTrue(projection["U_E_equals_U_D"])
        self.assertFalse(projection["U_E_equals_V_DE"])
        self.assertNotEqual(self.witness["validity_sets"]["U_E"], self.witness["validity_sets"]["U_D"])

    def test_pairwise_projection_loses_higher_order_and_operation_validity(self):
        projection = self.witness["pairwise_projection"]
        self.assertTrue(projection["U_E_equals_V_DE"])
        self.assertTrue(projection["U_E_equals_U_D"])
        self.assertNotEqual(self.witness["validity_sets"]["U_E"], self.witness["validity_sets"]["V_DE"])

    def test_local_order_is_state_relative_not_global_irreversibility(self):
        order = self.witness["local_order"]
        self.assertEqual(order["at_U_E"], "E_precedes_D")
        self.assertEqual(order["at_U_D"], "D_precedes_E")
        self.assertFalse(order["global_irreversible_order_established"])
        self.assertTrue(all(self.witness["involution_checks"].values()))

    def test_report_is_deterministic_and_non_authoritative(self):
        first = json.dumps(p.make_report(), ensure_ascii=False, sort_keys=True)
        second = json.dumps(p.make_report(), ensure_ascii=False, sort_keys=True)
        self.assertEqual(first, second)
        report = p.make_report()
        self.assertEqual(report["authority_effect"], "none")
        self.assertEqual(report["physical_validation_status"], "not_performed")
        self.assertEqual(report["extraparadoxon_direction_status"], "not_established")
        self.assertEqual(report["global_irreversible_direction_status"], "not_established")

    def test_cli_style_output_roundtrip_is_strict_json(self):
        report = p.make_report()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.json"
            path.write_bytes((json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8"))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), report)
            self.assertTrue(path.read_bytes().endswith(b"\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
