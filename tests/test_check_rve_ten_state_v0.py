"""Cross-check the incidence calculation using only three-element label sets."""
from collections import Counter
import hashlib
import importlib.util
from itertools import combinations, permutations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "tools/check_rve_ten_state_v0.py"
spec = importlib.util.spec_from_file_location("rve_ten_state_checker", CHECK)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

LABELS = "ABCDE"
STATES = tuple("".join(s) for s in combinations(LABELS, 3))


class SubsetOracle(unittest.TestCase):
    def setUp(self):
        self.result = checker.build()

    def test_graph_by_singleton_intersections(self):
        observed = self.result["states"]
        self.assertEqual(set(observed), set(STATES))
        for x in STATES:
            # Adjacent triples share exactly the label of the executed operation.
            moves = {h: y for h in x for y in STATES if set(x) & set(y) == {h}}
            self.assertEqual(observed[x]["moves"], moves, x)
            self.assertEqual(observed[x]["m"], int("A" in x), x)
            self.assertEqual(observed[x]["q"], int("B" in x), x)
        self.assertEqual(sum(len(s["moves"]) for s in observed.values()), 30)

    def test_gram_and_readout_multiplicities(self):
        self.assertEqual(self.result["gram"],
                         [[3, 3, 3, 0, 0, 0]] * 3 + [[0, 0, 0, 2, 2, 2]] * 3)
        counts = Counter((s["m"], s["q"]) for s in self.result["states"].values())
        self.assertEqual(counts, {(0, 0): 1, (0, 1): 3, (1, 0): 3, (1, 1): 3})

    def test_all_ordered_label_pairs(self):
        observed = self.result["ordered_label_pairs"]
        self.assertEqual(set(observed), {"".join(pair) for pair in permutations(LABELS, 2)})
        for measured, target in permutations(LABELS, 2):
            # For each m, choose one state from each of the two q groups.
            bins = Counter((measured in s, target in s) for s in STATES)
            zero = bins[False, False] * bins[False, True]
            one = bins[True, False] * bins[True, True]
            self.assertEqual((zero, one), (3, 9))
            row = observed[measured + target]
            self.assertEqual((row["at_m_zero"], row["at_m_one"], row["different_q_pairs"]),
                             (zero, one, zero + one), measured + target)

    def test_ab_witnesses_are_complete_and_unordered(self):
        expected = {(x, y) for x, y in combinations(STATES, 2)
                    if ("A" in x) == ("A" in y) and ("B" in x) != ("B" in y)}
        pairs = self.result["ab_unordered_witnesses"]
        self.assertEqual(len(pairs), 12)
        self.assertEqual({tuple(sorted(pair)) for pair in pairs}, expected)
        self.assertEqual({pair for pair in expected if "A" not in pair[0]},
                         {("BCD", "CDE"), ("BCE", "CDE"), ("BDE", "CDE")})

    def test_paths_and_observed_histories(self):
        paths = self.result["paths"]
        for first, second in (("B", "C"), ("CEB", "CEE")):
            for word in (first, second):
                path = paths[word]
                self.assertEqual(path[0], "ABC")
                self.assertEqual(len(path), len(word) + 1)
                for x, h, y in zip(path[:-1], word, path[1:], strict=True):
                    self.assertIn(y, STATES)
                    self.assertEqual(set(x) & set(y), {h})
            self.assertEqual(["A" in x for x in paths[first]], ["A" in x for x in paths[second]])
            self.assertIn("B", paths[first][-1])
            self.assertNotIn("B", paths[second][-1])
            self.assertNotIn("A", paths[first][-1])
        self.assertEqual(paths["CEE"], ["ABC", "CDE", "ABE", "CDE"])


class TenStateReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "preservation" / checker.DATA.name
        shutil.copytree(checker.DATA, self.data)
        self.receipt = self.data / "verification.json"
        self.inventory = self.data / "SHA256SUMS"

    def test_saved_result_matches_calculation(self):
        raw = checker.verify(self.data)
        self.assertEqual(raw, self.receipt.read_bytes())
        self.assertEqual(json.loads(raw), checker.build())
        self.assertEqual(json.loads(raw)["authority_effect"], "none")

    def test_isolated_cli(self):
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(CHECK)],
                              cwd=self.root, stdin=subprocess.DEVNULL,
                              capture_output=True, check=True, timeout=15)
        self.assertEqual(proc.stdout, self.receipt.read_bytes())
        self.assertEqual(proc.stderr, b"")

    def test_invalid_receipt_cannot_be_replaced_from_stdin(self):
        tools = self.root / "tools"
        tools.mkdir()
        script = shutil.copyfile(CHECK, tools / CHECK.name)
        original = self.receipt.read_bytes()
        self.receipt.write_bytes(original + b" ")
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(script)],
                              cwd=self.root, input=original, capture_output=True, timeout=15)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, b"")

    def test_missing_and_unexpected_files(self):
        extra = self.data / "unexpected.txt"
        extra.touch()
        with self.assertRaises(ValueError):
            checker.verify(self.data)
        extra.unlink()
        self.receipt.unlink()
        with self.assertRaises(ValueError):
            checker.verify(self.data)

    def test_receipt_and_inventory_tampering(self):
        for path in (self.receipt, self.inventory):
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                checker.verify(self.data)
            path.write_bytes(original)

    def test_rehashed_false_count(self):
        original = self.receipt.read_bytes()
        result = json.loads(original)
        result["ordered_label_pairs"]["AB"]["at_m_zero"] = 0
        changed = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
        self.receipt.write_bytes(changed)
        before = hashlib.sha256(original).hexdigest().encode()
        after = hashlib.sha256(changed).hexdigest().encode()
        self.assertIn(before, self.inventory.read_bytes())
        self.inventory.write_bytes(self.inventory.read_bytes().replace(before, after))
        with self.assertRaises(ValueError):
            checker.verify(self.data)


if __name__ == "__main__":
    unittest.main()
