#!/usr/bin/env python3
"""Exhaustive finite probe for identity-bound operational validity.

The model has six first-sheet elements and five second-sheet identities. Each
second-sheet identity is linked to exactly three first-sheet elements. The
unlabeled quotient therefore contains C(20+5-1, 5) = 42,504 states.

The probe verifies:

* the exact validity rule for the four-column complement operation;
* preservation of the pairwise projection C = M M^T;
* the complete fiber structure of that projection over all 42,504 states;
* the identity-bound U_E -> V_DE -> U_D witness;
* local path-opening order without claiming a global irreversible direction.

Python standard library only. Run:

    python operational_validity_probe.py --output results.json

This is a finite synthetic research witness. It is not physical validation,
release authority, a production gate, or proof of the extraparadoxon direction.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
import json
from pathlib import Path
from typing import Iterable, Sequence

SCHEMA_VERSION = "transition_meter_operational_validity_probe_v0"
ALGORITHM_ID = "six_by_five_triple_multiset_complement_probe_v0"
AUTHORITY_EFFECT = "none"
FIRST_SHEET = tuple(range(1, 7))
SECOND_SHEET = ("A", "B", "C", "D", "E")
TRIPLES = tuple(combinations(FIRST_SHEET, 3))
TRIPLE_TO_INDEX = {triple: index for index, triple in enumerate(TRIPLES)}
COMPLEMENT_INDEX = {
    index: TRIPLE_TO_INDEX[tuple(sorted(set(FIRST_SHEET) - set(triple)))]
    for index, triple in enumerate(TRIPLES)
}
FIRST_SHEET_PERMUTATIONS = tuple(permutations(FIRST_SHEET))
PERMUTED_TRIPLE_INDEX = tuple(
    tuple(
        TRIPLE_TO_INDEX[tuple(sorted(permutation[value - 1] for value in triple))]
        for triple in TRIPLES
    )
    for permutation in FIRST_SHEET_PERMUTATIONS
)

State = tuple[int, ...]
Triple = tuple[int, int, int]
LabeledState = tuple[Triple, ...]


def strict_state(state: Sequence[int]) -> State:
    normalized = tuple(state)
    if len(normalized) != 5:
        raise ValueError("An unlabeled state must contain exactly five columns.")
    if any(type(index) is not int or not 0 <= index < len(TRIPLES) for index in normalized):
        raise ValueError("State members must be exact triple indexes.")
    if normalized != tuple(sorted(normalized)):
        raise ValueError("An unlabeled state must use canonical sorted order.")
    return normalized


def strict_labeled_state(state: Sequence[Sequence[int]]) -> LabeledState:
    normalized = tuple(tuple(column) for column in state)
    if len(normalized) != len(SECOND_SHEET):
        raise ValueError("A labeled state must contain A..E in that order.")
    for column in normalized:
        if len(column) != 3 or column != tuple(sorted(column)):
            raise ValueError("Each column must be one sorted triple.")
        if column not in TRIPLE_TO_INDEX:
            raise ValueError("Each column must contain three distinct values from 1..6.")
    return normalized  # type: ignore[return-value]


def parse_labeled_state(columns: Sequence[str]) -> LabeledState:
    parsed: list[Triple] = []
    for text in columns:
        if not isinstance(text, str) or len(text) != 3 or any(ch not in "123456" for ch in text):
            raise ValueError("Columns must be three-character strings over 1..6.")
        values = tuple(sorted(int(ch) for ch in text))
        if len(set(values)) != 3:
            raise ValueError("Columns must contain three distinct first-sheet identities.")
        parsed.append(values)  # type: ignore[arg-type]
    return strict_labeled_state(parsed)


def state_from_labeled(state: LabeledState) -> State:
    state = strict_labeled_state(state)
    return tuple(sorted(TRIPLE_TO_INDEX[column] for column in state))


def format_state(state: State) -> tuple[str, ...]:
    state = strict_state(state)
    return tuple("".join(str(value) for value in TRIPLES[index]) for index in state)


def format_labeled_state(state: LabeledState) -> dict[str, str]:
    state = strict_labeled_state(state)
    return {
        identity: "".join(str(value) for value in column)
        for identity, column in zip(SECOND_SHEET, state)
    }


def degree_vector(state: State) -> tuple[int, ...]:
    state = strict_state(state)
    degrees = [0] * len(FIRST_SHEET)
    for index in state:
        for value in TRIPLES[index]:
            degrees[value - 1] += 1
    return tuple(degrees)


def direct_valid_positions(state: State) -> tuple[int, ...]:
    """Return column positions whose removal leaves degree two everywhere."""
    state = strict_state(state)
    degrees = degree_vector(state)
    valid = []
    for position, index in enumerate(state):
        column = set(TRIPLES[index])
        if all(degrees[value - 1] - (1 if value in column else 0) == 2 for value in FIRST_SHEET):
            valid.append(position)
    return tuple(valid)


def eligible_triple_index(state: State) -> int | None:
    """Return H={i:d_i=3} exactly when the operation is valid for an H column."""
    state = strict_state(state)
    degrees = degree_vector(state)
    if any(value not in (2, 3) for value in degrees):
        return None
    high = tuple(index + 1 for index, value in enumerate(degrees) if value == 3)
    if len(high) != 3:
        return None
    high_index = TRIPLE_TO_INDEX[high]
    if high_index not in state:
        return None
    return high_index


def eligible_identity_multiplicity(state: State) -> int:
    state = strict_state(state)
    high_index = eligible_triple_index(state)
    return 0 if high_index is None else state.count(high_index)


def apply_unlabeled_operation(state: State) -> State | None:
    """Keep one eligible H column and complement the other four columns."""
    state = strict_state(state)
    high_index = eligible_triple_index(state)
    if high_index is None:
        return None
    remaining = list(state)
    remaining.remove(high_index)
    return tuple(sorted((high_index, *(COMPLEMENT_INDEX[index] for index in remaining))))


def pairwise_projection(state: State) -> tuple[int, ...]:
    """Return the upper triangle of C=M M^T, including the diagonal."""
    state = strict_state(state)
    matrix = [[0] * len(FIRST_SHEET) for _ in FIRST_SHEET]
    for index in state:
        column = TRIPLES[index]
        for left in column:
            matrix[left - 1][left - 1] += 1
        for left, right in combinations(column, 2):
            matrix[left - 1][right - 1] += 1
            matrix[right - 1][left - 1] += 1
    return tuple(
        matrix[row][column]
        for row in range(len(FIRST_SHEET))
        for column in range(row, len(FIRST_SHEET))
    )


def projection_matrix(state: State) -> tuple[tuple[int, ...], ...]:
    upper = iter(pairwise_projection(state))
    matrix = [[0] * len(FIRST_SHEET) for _ in FIRST_SHEET]
    for row in range(len(FIRST_SHEET)):
        for column in range(row, len(FIRST_SHEET)):
            value = next(upper)
            matrix[row][column] = value
            matrix[column][row] = value
    return tuple(tuple(row) for row in matrix)


def labeled_validity_set(state: LabeledState) -> tuple[str, ...]:
    state = strict_labeled_state(state)
    degrees = [0] * len(FIRST_SHEET)
    for column in state:
        for value in column:
            degrees[value - 1] += 1
    valid = []
    for identity, column in zip(SECOND_SHEET, state):
        column_set = set(column)
        if all(degrees[value - 1] - (1 if value in column_set else 0) == 2 for value in FIRST_SHEET):
            valid.append(identity)
    return tuple(valid)


def apply_labeled_operation(state: LabeledState, identity: str) -> LabeledState | None:
    state = strict_labeled_state(state)
    if identity not in SECOND_SHEET:
        raise ValueError("Operation identity must be one of A..E.")
    if identity not in labeled_validity_set(state):
        return None
    selected = SECOND_SHEET.index(identity)
    transformed = []
    for index, column in enumerate(state):
        if index == selected:
            transformed.append(column)
        else:
            transformed.append(tuple(sorted(set(FIRST_SHEET) - set(column))))
    return strict_labeled_state(transformed)


def identity_bound_edges(state: LabeledState) -> frozenset[tuple[str, int]]:
    state = strict_labeled_state(state)
    return frozenset(
        (identity, value)
        for identity, column in zip(SECOND_SHEET, state)
        for value in column
    )


def retained_identity_bound_edges(source: LabeledState, target: LabeledState) -> int:
    return len(identity_bound_edges(source) & identity_bound_edges(target))


def permute_state(state: State, permutation_index: int) -> State:
    state = strict_state(state)
    if type(permutation_index) is not int or not 0 <= permutation_index < len(PERMUTED_TRIPLE_INDEX):
        raise ValueError("Invalid first-sheet permutation index.")
    mapping = PERMUTED_TRIPLE_INDEX[permutation_index]
    return tuple(sorted(mapping[index] for index in state))


def canonical_pair(pair: tuple[State, State]) -> tuple[State, State]:
    left, right = pair
    left = strict_state(left)
    right = strict_state(right)
    best: tuple[State, State] | None = None
    for permutation_index in range(len(PERMUTED_TRIPLE_INDEX)):
        transformed = tuple(sorted((permute_state(left, permutation_index), permute_state(right, permutation_index))))
        if best is None or transformed < best:
            best = transformed
    if best is None:  # pragma: no cover - impossible because S6 is nonempty
        raise AssertionError("No canonical representative was produced.")
    return best


@lru_cache(maxsize=1)
def universe() -> tuple[State, ...]:
    return tuple(combinations_with_replacement(range(len(TRIPLES)), len(SECOND_SHEET)))


def _pair_key(left: State, right: State) -> tuple[State, State]:
    return tuple(sorted((left, right)))  # type: ignore[return-value]


@lru_cache(maxsize=1)
def exhaustive_analysis() -> dict:
    fibers: dict[tuple[int, ...], list[State]] = defaultdict(list)
    eligible_counts: Counter[int] = Counter()
    operation_pairs: set[tuple[State, State]] = set()
    self_maps = 0
    nontrivial_operation_states = 0

    for state in universe():
        fibers[pairwise_projection(state)].append(state)
        multiplicity = eligible_identity_multiplicity(state)
        if multiplicity:
            eligible_counts[multiplicity] += 1
            target = apply_unlabeled_operation(state)
            if target is None:  # pragma: no cover - guarded by multiplicity
                raise AssertionError("Eligible state did not produce a target.")
            if target == state:
                self_maps += 1
            else:
                nontrivial_operation_states += 1
                operation_pairs.add(_pair_key(state, target))

    fiber_sizes = Counter(len(members) for members in fibers.values())
    collision_pairs = {
        _pair_key(members[0], members[1])
        for members in fibers.values()
        if len(members) == 2
    }
    if any(len(members) > 2 for members in fibers.values()):
        raise AssertionError("Unexpected projection fiber larger than two.")
    if collision_pairs != operation_pairs:
        raise AssertionError("Nontrivial operation pairs and non-injective fibers differ.")

    orbit_counts: Counter[tuple[State, State]] = Counter(canonical_pair(pair) for pair in collision_pairs)
    orbit_rows = []
    for representative, count in sorted(orbit_counts.items()):
        left, right = representative
        signature = tuple(sorted((eligible_identity_multiplicity(left), eligible_identity_multiplicity(right))))
        orbit_rows.append({
            "pair_count": count,
            "eligible_identity_multiplicity_signature": list(signature),
            "representative": [list(format_state(left)), list(format_state(right))],
        })

    report = {
        "unlabeled_state_count": len(universe()),
        "distinct_pairwise_projection_count": len(fibers),
        "pairwise_projection_fiber_sizes": {str(size): count for size, count in sorted(fiber_sizes.items())},
        "operation_capable_state_count": sum(eligible_counts.values()),
        "state_count_by_eligible_identity_multiplicity": {
            str(multiplicity): count for multiplicity, count in sorted(eligible_counts.items())
        },
        "unlabeled_self_map_state_count": self_maps,
        "nontrivial_operation_state_count": nontrivial_operation_states,
        "nontrivial_operation_pair_count": len(operation_pairs),
        "noninjective_projection_pair_count": len(collision_pairs),
        "all_noninjective_pairs_are_exactly_nontrivial_operation_pairs": collision_pairs == operation_pairs,
        "first_sheet_relabeling_orbits": orbit_rows,
    }
    return report


def witness_report() -> dict:
    u_e = parse_labeled_state(("124", "135", "236", "456", "123"))
    v_de = apply_labeled_operation(u_e, "E")
    if v_de is None:
        raise AssertionError("The E operation must be valid at U_E.")
    u_d = apply_labeled_operation(v_de, "D")
    back_to_u_e = apply_labeled_operation(v_de, "E")
    if u_d is None or back_to_u_e is None:
        raise AssertionError("Both D and E must be valid at V_DE.")

    u_e_unlabeled = state_from_labeled(u_e)
    v_de_unlabeled = state_from_labeled(v_de)
    u_d_unlabeled = state_from_labeled(u_d)

    return {
        "states": {
            "U_E": format_labeled_state(u_e),
            "V_DE": format_labeled_state(v_de),
            "U_D": format_labeled_state(u_d),
        },
        "validity_sets": {
            "U_E": list(labeled_validity_set(u_e)),
            "V_DE": list(labeled_validity_set(v_de)),
            "U_D": list(labeled_validity_set(u_d)),
        },
        "transitions": [
            {"source": "U_E", "operation": "E", "target": "V_DE", "opened": ["D"], "closed": []},
            {"source": "V_DE", "operation": "E", "target": "U_E", "opened": [], "closed": ["D"]},
            {"source": "V_DE", "operation": "D", "target": "U_D", "opened": [], "closed": ["E"]},
            {"source": "U_D", "operation": "D", "target": "V_DE", "opened": ["E"], "closed": []},
        ],
        "local_order": {
            "at_U_E": "E_precedes_D",
            "at_U_D": "D_precedes_E",
            "global_irreversible_order_established": False,
        },
        "identity_bound_relation_count": 15,
        "retained_identity_bound_edges_relative_to_U_E": {
            "E_then_E": retained_identity_bound_edges(u_e, back_to_u_e),
            "E_then_D": retained_identity_bound_edges(u_e, u_d),
        },
        "unlabeled_projection": {
            "U_E": list(format_state(u_e_unlabeled)),
            "V_DE": list(format_state(v_de_unlabeled)),
            "U_D": list(format_state(u_d_unlabeled)),
            "U_E_equals_U_D": u_e_unlabeled == u_d_unlabeled,
            "U_E_equals_V_DE": u_e_unlabeled == v_de_unlabeled,
        },
        "pairwise_projection": {
            "matrix": [list(row) for row in projection_matrix(u_e_unlabeled)],
            "U_E_equals_V_DE": pairwise_projection(u_e_unlabeled) == pairwise_projection(v_de_unlabeled),
            "U_E_equals_U_D": pairwise_projection(u_e_unlabeled) == pairwise_projection(u_d_unlabeled),
        },
        "involution_checks": {
            "E_squared_at_U_E": back_to_u_e == u_e,
            "D_squared_at_U_D": apply_labeled_operation(u_d, "D") == v_de,
        },
    }


def make_report() -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "algorithm_id": ALGORITHM_ID,
        "artifact_role": "finite_synthetic_research_probe",
        "authority_effect": AUTHORITY_EFFECT,
        "physical_validation_status": "not_performed",
        "extraparadoxon_direction_status": "not_established",
        "local_operational_direction_status": "established_in_finite_model",
        "global_irreversible_direction_status": "not_established",
        "model": {
            "first_sheet_element_count": len(FIRST_SHEET),
            "second_sheet_identity_count": len(SECOND_SHEET),
            "ones_per_incidence_column": 3,
            "available_column_types": len(TRIPLES),
            "unlabeled_state_formula": "C(20+5-1,5)=C(24,5)",
            "pairwise_projection": "C=M M^T",
            "operation": "keep one valid H column; complement the other four columns",
        },
        "exhaustive_result": exhaustive_analysis(),
        "identity_bound_witness": witness_report(),
        "claim_boundary": {
            "established": [
                "the exact finite projection and operation counts",
                "pairwise-projection preservation by every valid operation",
                "identity-bound opening of a previously invalid operation in the U_E witness",
                "state-relative operational order in the finite model",
            ],
            "not_established": [
                "physical correspondence",
                "causal necessity or sufficiency",
                "a global irreversible arrow",
                "the physical extraparadoxon direction",
                "release authority or gate eligibility",
            ],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results.json"))
    args = parser.parse_args()
    report = make_report()
    encoded = (json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    args.output.write_bytes(encoded)
    print(json.dumps({
        "unlabeled_state_count": report["exhaustive_result"]["unlabeled_state_count"],
        "distinct_pairwise_projection_count": report["exhaustive_result"]["distinct_pairwise_projection_count"],
        "nontrivial_operation_pair_count": report["exhaustive_result"]["nontrivial_operation_pair_count"],
        "output": str(args.output),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
