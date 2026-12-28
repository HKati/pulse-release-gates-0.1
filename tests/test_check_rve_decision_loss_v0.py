"""Recount all ordered states and test the RVE loss and Q5 evidence replay."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/check_rve_decision_loss_v0.py"
spec = importlib.util.spec_from_file_location("rve_decision_loss", SCRIPT)
subject = importlib.util.module_from_spec(spec)
spec.loader.exec_module(subject)
DATA = ROOT / subject.DATA


def direct_counts():
    """An independent pass over all labeled states with no orbit weights."""
    triples = tuple(mask for mask in range(64) if mask.bit_count() == 3)
    pairs = tuple((1 << i) | (1 << j) for i, j in combinations(range(6), 2))
    # Each nibble holds a count of at most 5. Degrees occupy the first six.
    col = {x: sum(1 << (4 * i) for i in range(6) if x & (1 << i)) for x in triples}
    gram = {x: col[x] + sum(1 << (24 + 4*j) for j, p in enumerate(pairs) if x & p == p)
            for x in triples}
    twos = 0x222222
    degrees_ok = {twos + col[x] for x in triples}
    full, active, fixed = Counter(), Counter(), Counter()
    sum_only_fp = repaired_errors = 0
    for a in triples:
        # The A block itself is part of every measurement.
        tables = [defaultdict(lambda: [0, 0]) for _ in range(3)]
        for b, c, d, e in product(triples, repeat=4):
            h = gram[a] + gram[b] + gram[c] + gram[d] + gram[e]
            diag = h & 0xFFFFFF
            m = diag - col[a] == twos
            q = diag - col[b] == twos
            overlap = (a & b).bit_count()
            bit = (overlap + 3 + (c & b).bit_count() + (d & b).bit_count()
                   + (e & b).bit_count()) == 9
            sum_only_fp += bit and not q
            repaired_errors += ((diag in degrees_ok and bit) != q)
            key = h, m, overlap
            tables[0][key][q] += 1
            if m or q or diag-col[c] == twos or diag-col[d] == twos or diag-col[e] == twos:
                tables[1][key][q] += 1
            tables[2][h, m, bit][q] += 1
        for counts, table in zip((full, active, fixed), tables):
            counts.update((y, n) for n, y in table.values())
    return full, active, fixed, sum_only_fp, repaired_errors


class DecisionLossTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads((DATA / "verification.json").read_bytes())
        cls.model = cls.record["model"]
        cls.all_states = cls.model["all"]
        cls.main = cls.all_states["R_overlap_AB"]

    def test_independent_labeled_enumeration(self):
        full, active, fixed, fp, wrong = direct_counts()
        reduced, live = subject.histograms()
        self.assertEqual(full, reduced["R_overlap_AB"])
        self.assertEqual(active, live)
        self.assertEqual(fixed, reduced["R_B_sum_bit"])
        self.assertEqual((fp, wrong), (905760, 0))

    def test_agrees_with_scope_transfer_aggregate_counts(self):
        previous = ROOT / "preservation/rve_scope_transfer_v0/verification.json"
        raw = previous.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),
                         "1256bb85d7c5d765e7f0b67efe5d905fb6183fe6e06fafccc0af9afd29420f79")
        baseline = json.loads(raw)["by_observation"]
        self.assertEqual(set(self.all_states), set(baseline))
        for key, counts in baseline.items():
            self.assertEqual({name: self.all_states[key][name] for name in counts}, counts)

    def test_mixed_groups_and_loss(self):
        d = self.main
        self.assertEqual(d["mixed_groups"], [
            {"yes": 6, "no": 6, "readouts": 3240},
            {"yes": 6, "no": 18, "readouts": 720},
        ])
        self.assertEqual(d["unordered_pairs"], 3240*36 + 720*108)
        self.assertEqual(d["minimum_binary_errors"], 23760)
        self.assertEqual(Fraction(d["maximum_binary_correct"], d["states"]),
                         Fraction(39703, 40000))

    def test_equal_accuracy_different_false_permissions(self):
        d = self.main
        self.assertEqual(d["majority_ties_no"], {"false_yes": 0, "false_no": 23760})
        self.assertEqual(d["majority_ties_yes"], {"false_yes": 19440, "false_no": 4320})
        self.assertEqual(sum(d["majority_ties_no"].values()), sum(d["majority_ties_yes"].values()))

    def test_safe_and_partial_decisions(self):
        d = self.main
        safe = d["binary_zero_false_yes"]
        self.assertEqual(safe["maximum_true_yes"], 13440)
        self.assertEqual(Fraction(safe["minimum_false_no"], d["true_yes"]), Fraction(99, 155))
        self.assertEqual(d["exact_partial"], {
            "no": 3130400, "yes": 13440, "minimum_unknown": 56160,
            "unknown_true_yes": 23760, "unknown_true_no": 32400,
        })
        for row in self.all_states.values():
            part = row["exact_partial"]
            self.assertEqual(part["yes"] + part["no"] + part["minimum_unknown"], row["states"])
            self.assertEqual(part["unknown_true_yes"] + part["unknown_true_no"],
                             row["ambiguous_states"])

    def test_population_change_preserves_mixed_groups(self):
        active = self.model["active_only_R_overlap_AB"]
        self.assertEqual(active["mixed_groups"], self.main["mixed_groups"])
        self.assertEqual((active["states"], active["true_yes"]), (167600, 37200))
        self.assertEqual(active["maximum_binary_correct"], 143840)
        self.assertEqual(self.main["maximum_binary_correct"] - 143840, 3032400)

    def test_positive_majority_is_not_safe_on_a_mixed_group(self):
        # Exhaust the eight actions on three mixed groups, including a tie.
        bins = [(1, 4), (2, 2), (3, 1)]
        results = [(sum(n for (_, n), a in zip(bins, rule) if a),
                    sum(y for (y, _), a in zip(bins, rule) if not a))
                   for rule in product((False, True), repeat=3)]
        summary = subject.summarize(Counter(bins))
        self.assertEqual(summary["minimum_binary_errors"], min(fp+fn for fp, fn in results))
        self.assertEqual(summary["binary_zero_false_yes"]["minimum_false_no"],
                         min(fn for fp, fn in results if not fp))
        self.assertEqual(summary["exact_partial"]["minimum_unknown"], 13)
        self.assertEqual(self.all_states["R"]["minimum_binary_errors"], 37160)
        self.assertEqual(self.all_states["R"]["binary_zero_false_yes"]["maximum_true_yes"], 0)

    def test_collision_and_repair_are_target_specific(self):
        def measure(cols):
            return subject.measurements(tuple(frozenset(int(c)-1 for c in col) for col in cols))
        x, qx, live_x = measure(("124", "123", "146", "356", "235"))
        y, qy, live_y = measure(("124", "146", "123", "356", "235"))
        self.assertTrue(live_x and live_y)
        self.assertEqual(x[2], y[2])
        self.assertEqual((qx, qy), (True, False))
        self.assertEqual((x[3][1], y[3][1]), (True, False))
        bad, q, _ = measure(("145", "145", "123", "123", "123"))
        self.assertTrue(bad[3][1])
        self.assertFalse(q)
        fixed = self.all_states["R_B_sum_bit"]
        self.assertEqual(fixed["minimum_binary_errors"], 0)
        self.assertEqual(fixed["exact_partial"]["minimum_unknown"], 0)
        self.assertEqual(fixed["binary_zero_false_yes"]["maximum_true_yes"], 37200)


class WaitWitnessTests(unittest.TestCase):
    def test_wait_targets_and_pair_identities(self):
        report = subject.wait_report()
        self.assertEqual(report["run"], "52278846971/1")
        self.assertEqual(report["event_count"], 23)
        self.assertEqual([(w["seq"], w["waited_pid"], w["after_state"],
                           w["pid_fields_retired"]) for w in report["waits"]],
                         [(14, 2164, "Z", False), (16, 2164, None, True),
                          (17, 2163, "Z", False), (19, 2162, None, True),
                          (20, 2163, None, True)])
        self.assertEqual(report["groups_by_seq"]["rich"], [[14, 16], [17, 20], [19]])
        self.assertEqual(report["opposite_target_pairs"]["rich"], [[14, 16], [17, 20]])

    def test_poll_partition_of_five_observed_waits(self):
        report = subject.wait_report()
        self.assertEqual({(w["status"], w["after_peek_errno"]) for w in report["waits"]},
                         {(9, 10)})
        self.assertEqual(report["groups_by_seq"]["narrow"], [[14, 16, 17, 19, 20]])
        self.assertEqual(report["groups_by_seq"]["narrow_with_poll_bit"], [[14, 17], [16, 19, 20]])
        self.assertEqual(len(report["opposite_target_pairs"]["narrow"]), 6)
        self.assertEqual(report["opposite_target_pairs"]["narrow_with_poll_bit"], [])

    def test_projection_keeps_target_independent_of_poll(self):
        fd = {"device": 6, "inode": 101, "pid": 42, "ns_pid": 42}
        after = {"peek": {"errno": 10}, "poll": 17, "pidfd": fd}
        value = {"status": 9, "waited_pid": 42, "offered": {"pid": 42}, "after": after}
        narrow, rich, _, _ = subject.wait_projection(value)
        for pid, ns_pid in ((42, 42), (-1, 42), (42, -1), (-1, -1)):
            fd.update(pid=pid, ns_pid=ns_pid)
            for poll in (1, 17):
                after["poll"] = poll
                self.assertEqual(subject.wait_projection(value),
                                 (narrow, rich, poll == 17, (pid, ns_pid) == (-1, -1)))

    def test_changed_archive_rejected_before_decompression(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / subject.ARCHIVE
            archive.parent.mkdir(parents=True)
            data = (subject.ROOT / subject.ARCHIVE).read_bytes()
            archive.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            with mock.patch.object(subject, "ZipFile") as reader:
                with self.assertRaisesRegex(ValueError, "Q5 archive identity"):
                    subject.wait_report(Path(tmp))
                reader.assert_not_called()


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / subject.DATA
        shutil.copytree(DATA, self.folder)
        self.saved = self.folder / "verification.json"
        self.inventory = self.folder / "SHA256SUMS"

    def test_verified_cli_emits_only_the_saved_record(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT)],
                                cwd=self.root, capture_output=True, check=True)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, self.saved.read_bytes())
        self.assertEqual(json.loads(result.stdout)["authority_effect"], "none")
        self.assertIsNone(json.loads(result.stdout)["metric_pass"])

    def test_cli_has_no_reference_update_mode(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), "--update"],
                                cwd=self.root, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_rewritten_digest_does_not_authorize_a_new_record(self):
        self.saved.write_bytes(b"{}\n")
        with self.assertRaisesRegex(ValueError, "reference digest"):
            subject.verify(self.root)
        digest = sha256(self.saved.read_bytes()).hexdigest()
        self.inventory.write_bytes((digest + "  verification.json\n").encode())
        with self.assertRaisesRegex(ValueError, "inventory identity"):
            subject.verify(self.root)

    def test_extra_and_missing_files(self):
        (self.folder / "old.json").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "reference file set"):
            subject.verify(self.root)
        (self.folder / "old.json").unlink()
        self.saved.unlink()
        with self.assertRaisesRegex(ValueError, "reference file set"):
            subject.verify(self.root)

    def test_original_q5_input_required(self):
        with self.assertRaisesRegex(ValueError, "file type or size"):
            subject.verify(self.root)
        archive = self.root / subject.ARCHIVE
        archive.parent.mkdir(parents=True)
        archive.write_bytes((ROOT / subject.ARCHIVE).read_bytes() + b"x")
        with self.assertRaisesRegex(ValueError, "file type or size"):
            subject.verify(self.root)

    def test_symlink_to_right_bytes_is_rejected(self):
        self.saved.unlink()
        try:
            self.saved.symlink_to(DATA / "verification.json")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "symlink"):
            subject.verify(self.root)

    def test_recomputation_is_mandatory(self):
        with mock.patch.object(subject, "build", return_value={"authority_effect": "none"}):
            with self.assertRaisesRegex(ValueError, "calculation differs"):
                subject.verify(self.root)


if __name__ == "__main__":
    unittest.main()
