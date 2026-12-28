"""Independent counts and offline replay for the RVE scope-transfer study."""
from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "tools/check_rve_scope_transfer_v0.py"
spec = importlib.util.spec_from_file_location("rve_scope_transfer_checker", CHECK)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
DATA = ROOT / "preservation/rve_scope_transfer_v0"
ROWS = "123456"
TRIPLES = tuple("".join(c) for c in combinations(ROWS, 3))


def gram(columns):
    return tuple(sum(i in c and j in c for c in columns)
                 for i in ROWS for j in ROWS)


def degrees(columns):
    return tuple(sum(i in c for c in columns) for i in ROWS)


class IndependentCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads((DATA / "verification.json").read_bytes())
        cls.counts = cls.result["counts"]

    def test_pooled_observations_by_row_symmetry(self):
        # Fix A to 123. A row permutation takes this block to each of the
        # 20 A choices bijectively. Different A choices never share a readout.
        a = "123"
        groups = [defaultdict(lambda: [0, 0]) for _ in range(4)]
        for b in TRIPLES:
            overlap = len(set(a) & set(b))
            for tail in combinations_with_replacement(TRIPLES, 3):
                # Permuting C,D,E preserves every readout and both guards.
                multiplicity = {1: 1, 2: 3, 3: 6}[len(set(tail))]
                x = (a, b) + tail
                r = (gram(x), degrees(x[1:]) == (2,) * 6)
                q = degrees((a,) + tail) == (2,) * 6
                score = sum(len(set(b) & set(c)) for c in x)
                for table, extra in zip(groups, (None, a == b, overlap, score == 9)):
                    table[r, extra][q] += multiplicity
        names = ("R", "R_equal_AB", "R_overlap_AB", "R_B_sum_bit")
        self.assertEqual(set(self.result["by_observation"]), set(names))
        for name, table in zip(names, groups):
            mixed = [(z, o) for z, o in table.values() if z and o]
            self.assertEqual(sum(sum(pair) for pair in table.values()), 20**4)
            self.assertEqual(self.result["by_observation"][name], {
                "readouts": 20 * len(table),
                "ambiguous_readouts": 20 * len(mixed),
                "ambiguous_states": 20 * sum(z + o for z, o in mixed),
                "unordered_pairs": 20 * sum(z * o for z, o in mixed),
            }, name)

    def test_sum_only_false_positives(self):
        # For fixed B, a triple with overlap k has C(3,k)^2 choices.
        ways = Counter({0: 1})
        for _ in range(4):
            updated = Counter()
            for s, n in ways.items():
                for k in range(4):
                    updated[s + k] += n * comb(3, k)**2
            ways = updated
        # Every row must choose two of the other four columns for B to pass.
        choices = tuple(combinations(range(4), 2))
        good = sum(all(sum(j in pair for pair in rows) == 3 for j in range(4))
                   for rows in product(choices, repeat=6))
        self.assertEqual((ways[6], good), (47148, 1860))
        self.assertEqual(self.counts["sum_9"], 20 * ways[6])
        self.assertEqual(self.counts["q_true"], 20 * good)
        self.assertEqual(self.counts["sum_9_false_positive"], 20 * (ways[6] - good))
        self.assertEqual(self.counts["directed_transitions"], 5 * 20 * good)

    def test_histogram_from_one_marked_available_column(self):
        # Mark one available label, set its content U=123, then reconstruct
        # the remaining four columns from the choice of two labels per row.
        marked = Counter()
        for pairs in product(combinations(range(4), 2), repeat=6):
            cols = ["".join(r for r, pair in zip(ROWS, pairs) if j in pair)
                    for j in range(4)]
            if all(len(c) == 3 for c in cols):
                marked[1 + cols.count("123"), cols.count("456")] += 1
        self.assertEqual(marked, {(1, 0): 1350, (1, 1): 144, (2, 0): 144,
                                  (2, 1): 216, (3, 2): 6})
        # Five choices of label, twenty of U, and a ways to mark each state.
        states = {(a, b): 100*n//a for (a, b), n in marked.items()}
        self.assertEqual(states[1, 1], 2 * states[2, 0])
        histogram = {"2": states[1, 0]//2, "3": states[2, 0],
                     "6": states[2, 1]//6, "10": states[3, 2]//10}
        self.assertEqual(histogram, self.result["active_component_size_histogram"])
        self.assertEqual(sum(states.values()), self.counts["active_states"])
        self.assertEqual(100 * sum(marked.values()), self.counts["directed_transitions"])

    def test_row_sum_without_the_degree_condition(self):
        x = ("145", "145", "123", "123", "123")
        self.assertEqual(degrees(x), (5, 3, 3, 2, 2, 0))
        self.assertEqual(sum(len(set(x[1]) & set(c)) for c in x), 9)
        self.assertNotEqual(degrees(x[:1] + x[2:]), (2,) * 6)

    def test_component_coverage(self):
        histogram = self.result["active_component_size_histogram"]
        self.assertEqual(histogram, {"2": 67500, "3": 7200, "6": 1800, "10": 20})
        active = sum(int(k) * n for k, n in histogram.items())
        self.assertEqual(sum(histogram.values()), self.counts["active_components"])
        self.assertEqual(active, self.counts["active_states"])
        self.assertEqual(active + self.counts["isolated_states"], 20**5)
        self.assertEqual(self.counts["states"], 20**5)
        self.assertEqual(self.counts["mixed_R_overlap_AB_within_components"], 0)
        self.assertEqual(self.counts["mixed_R_overlap_AB_active_only"], 3960)

    def test_ten_state_subset(self):
        states = list(combinations("ABCDE", 3))
        pairs = [(x, y) for x, y in combinations(states, 2)
                 if ("A" in x) == ("A" in y) and ("B" in x) != ("B" in y)]
        self.assertEqual(len(pairs), 12)
        self.assertEqual(len(pairs), self.counts["ten_state_unordered_pairs"])

    def test_cross_component_witness(self):
        x = ("124", "123", "146", "356", "235")
        y = ("124", "146", "123", "356", "235")
        self.assertEqual(gram(x), gram(y))
        for state, expected, score in ((x, (2,) * 6, 9), (y, (2, 3, 3, 1, 2, 1), 7)):
            a, b = state[:2]
            self.assertEqual(a, "124")
            self.assertNotEqual(degrees(state[1:]), (2,) * 6)
            self.assertEqual(len(set(a) & set(b)), 2)
            self.assertEqual(degrees((a,) + state[2:]), expected)
            self.assertEqual(sum(len(set(b) & set(c)) for c in state), score)

    def test_odd_weight_separates_complementary_choices(self):
        for a, u in product(TRIPLES, repeat=2):
            overlap = len(set(a) & set(u))
            self.assertNotEqual(overlap, len(set(a) - set(u)))
        self.assertEqual(len(set("12") & set("13")), len(set("12") & set("24")))

    def test_uniform_omission_in_other_dimensions(self):
        for n, k, w, t in ((4, 3, 2, 1), (4, 5, 2, 2), (3, 4, 1, 1), (3, 4, 2, 2)):
            self.assertEqual((k - 1) * w, n * t)
            possible = tuple(combinations(range(n), w))
            for x in product(possible, repeat=k):
                d = Counter(i for c in x for i in c)
                direct = all(d[i] - (i in x[1]) == t for i in range(n))
                score = sum(len(set(x[1]) & set(c)) for c in x)
                rule = all(d[i] in (t, t + 1) for i in range(n)) and score == w * (t + 1)
                self.assertEqual(rule, direct, x)


class OfflineReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / DATA.name
        shutil.copytree(DATA, self.data)
        self.receipt = self.data / "verification.json"
        self.inventory = self.data / "SHA256SUMS"
        self.raw = self.receipt.read_bytes()

    def test_full_isolated_replay(self):
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(CHECK)], cwd=self.root,
            stdin=subprocess.DEVNULL, capture_output=True, timeout=240, check=True)
        self.assertEqual(result.stdout, self.raw)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(json.loads(result.stdout)["authority_effect"], "none")

    def rejected(self):
        # Exercise record validation without repeating the full enumeration.
        with patch.object(checker, "build", return_value=json.loads(self.raw)):
            with self.assertRaises(ValueError):
                checker.verify(self.data)

    def test_unexpected_and_missing_records(self):
        extra = self.data / "extra"
        extra.touch()
        self.rejected()
        extra.unlink()
        self.receipt.unlink()
        self.rejected()

    def test_symlinked_record(self):
        target = self.receipt.rename(self.root / "elsewhere.json")
        try:
            self.receipt.symlink_to(target)
        except (NotImplementedError, PermissionError):
            self.skipTest("symlinks unavailable on this host")
        self.rejected()

    def test_byte_change(self):
        self.receipt.write_bytes(self.raw + b" ")
        self.rejected()

    def test_rehashed_false_count(self):
        obj = json.loads(self.raw)
        obj["counts"]["mixed_R_overlap_AB_active_only"] = 0
        changed = (json.dumps(obj, indent=2) + "\n").encode()
        self.receipt.write_bytes(changed)
        self.inventory.write_bytes((sha256(changed).hexdigest() + "  verification.json\n").encode())
        self.rejected()

    def test_bad_calculation_with_intact_record(self):
        obj = json.loads(self.raw)
        obj["counts"]["mixed_R_overlap_AB_within_components"] = 1
        with patch.object(checker, "build", return_value=obj):
            with self.assertRaises(ValueError):
                checker.verify(self.data)


if __name__ == "__main__":
    unittest.main()
