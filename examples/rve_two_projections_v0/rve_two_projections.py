"""Verify what the two Gram matrices determine in the model of PR #3085.

Run with Python 3.10+ using: python rve_two_projections.py
Requires only the standard library. The output is deterministic JSON.
"""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations
from math import factorial, prod
import json
import sys


ROWS = tuple(1 << i for i in range(6))
FULL = sum(ROWS)
TRIPLES = tuple(sum(t) for t in combinations(ROWS, 3))
SLOTS = range(5)
D, E = 3, 4
PAIRS = tuple(combinations(SLOTS, 2))
OMIT = tuple(tuple(i for i, pair in enumerate(PAIRS) if j not in pair) for j in SLOTS)
DE = PAIRS.index((D, E))


def direct_enabled(columns):
    degrees = [sum(bool(c & row) for c in columns) for row in ROWS]
    return tuple(j for j, c in enumerate(columns)
                 if all(d - bool(c & row) == 2 for d, row in zip(degrees, ROWS)))


def first_gram(columns):
    row_masks = [sum((1 << j) for j, c in enumerate(columns) if c & row) for row in ROWS]
    return tuple((a & b).bit_count() for a, b in combinations_with_replacement(row_masks, 2))


def second_gram(columns):
    # All diagonal entries are 3, so only the ten unordered distinct pairs vary.
    return tuple((columns[i] & columns[j]).bit_count() for i, j in PAIRS)


def gram_enabled(overlap):
    return tuple(j for j in SLOTS if sum(overlap[i] for i in OMIT[j]) == 6)


def step(columns, h):
    return tuple(c if j == h else FULL ^ c for j, c in enumerate(columns))


def gram_step(overlap, h):
    return tuple(3 - n if h in pair else n for n, pair in zip(overlap, PAIRS))


def fiber_summary(answers, name):
    return {
        question: {
            f"observed_{name}_values": len(fibers),
            f"{name}_values_with_conflicting_answers": sum(
                len(values) > 1 for values in fibers.values()
            ),
        }
        for question, fibers in answers.items()
    }


def named_witness():
    cases = {"original": ("124", "135", "236", "456", "123"),
             "C_and_D_exchanged": ("124", "135", "456", "236", "123")}
    record = {}
    for name, triples in cases.items():
        state = tuple(sum(ROWS[int(digit) - 1] for digit in triple) for triple in triples)
        record[name] = {
            "columns_A_to_E": triples,
            "first_gram_upper_triangle": first_gram(state),
            "shared_partners_D_E": second_gram(state)[DE],
            "enabled_before": ["ABCDE"[j] for j in direct_enabled(state)],
            "enabled_after_E": ["ABCDE"[j] for j in direct_enabled(step(state, E))],
        }
    return record


def audit():
    if not __debug__:
        raise RuntimeError("Run without -O so all verification assertions are active.")
    questions = ("any", "count", "D_now", "D_after_valid_E")
    c_answers = {q: defaultdict(set) for q in questions}
    g_answers = {q: defaultdict(set) for q in questions}
    counts = Counter()
    pair_index = {pair: i for i, pair in enumerate(PAIRS)}
    gram_permutations = [
        tuple(pair_index[tuple(sorted((p[i], p[j])))] for i, j in PAIRS)
        for p in permutations(SLOTS)
    ]
    inactive_grams = set()
    for columns in combinations_with_replacement(TRIPLES, 5):
        counts["unlabeled_states"] += 1
        ways = factorial(5) // prod(factorial(n) for n in Counter(columns).values())
        counts["labeled_states"] += ways
        enabled = direct_enabled(columns)
        projection = first_gram(columns)
        overlap = second_gram(columns)
        assert gram_enabled(overlap) == enabled
        c_answers["any"][projection].add(bool(enabled))
        c_answers["count"][projection].add(len(enabled))
        if not enabled:
            c_answers["D_now"][projection].add(False)
            # Every labeling is inactive. Record its distinct G values with
            # direct answers without expanding repeated identical orbits.
            if overlap not in inactive_grams:
                orbit = {tuple(overlap[i] for i in p) for p in gram_permutations}
                for named_gram in orbit:
                    assert not gram_enabled(named_gram)
                    g_answers["any"][named_gram].add(False)
                    g_answers["count"][named_gram].add(0)
                    g_answers["D_now"][named_gram].add(False)
                inactive_grams.update(orbit)
            continue
        ordered_states = set(permutations(columns))
        assert len(ordered_states) == ways
        counts["active_labeled_states"] += ways
        for ordered in ordered_states:
            before = direct_enabled(ordered)
            overlap = second_gram(ordered)
            assert gram_enabled(overlap) == before
            c_answers["D_now"][projection].add(D in before)
            g_answers["any"][overlap].add(bool(before))
            g_answers["count"][overlap].add(len(before))
            g_answers["D_now"][overlap].add(D in before)
            for h in before:
                target = step(ordered, h)
                after = direct_enabled(target)
                predicted = gram_step(overlap, h)
                assert predicted == second_gram(target)
                assert gram_enabled(predicted) == after
                assert h in after and step(target, h) == ordered
                assert gram_step(predicted, h) == overlap
                counts["valid_labeled_steps"] += 1
                if h == E:
                    answer = D in after
                    assert answer == (overlap[DE] == 0)
                    c_answers["D_after_valid_E"][projection].add(answer)
                    g_answers["D_after_valid_E"][overlap].add(answer)
                    counts["E_valid_states"] += 1
                    counts["D_valid_after_E_states"] += answer
    assert counts["labeled_states"] == len(TRIPLES) ** len(SLOTS)
    with_E = g_answers["D_after_valid_E"]
    return {
        "model": "HKati/pulse-release-gates-0.1#3085",
        "model_merge_commit": "b3d2872822e43013a21d598bd339a3b9f644f8f8",
        "authority_effect": "none",
        "counts": dict(counts),
        "C_fiber_audit": fiber_summary(c_answers, "C"),
        "G_fiber_audit": fiber_summary(g_answers, "G"),
        "distinct_named_G": len(g_answers["any"]),
        "distinct_named_G_with_valid_E": len(with_E),
        "distinct_named_G_with_valid_E_then_D": sum(True in values for values in with_E.values()),
        "second_gram_matches_direct_validity_on_all_multisets": True,
        "second_gram_update_matches_every_valid_labeled_step": True,
        "zero_DE_overlap_equivalent_to_D_after_E_on_E_valid_domain": True,
        "domain_for_D_after_valid_E": "labeled states in which E is valid",
        "witness": named_witness(),
    }


if __name__ == "__main__":
    sys.stdout.buffer.write((json.dumps(audit(), indent=2, sort_keys=True) + "\n").encode("utf-8"))
