"""Regression tests for the pinned, data-only three-system transfer replay."""
from itertools import product
import gzip
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/check_rve_three_system_transfer_v0.py"
spec = importlib.util.spec_from_file_location("rve_transfer_pilot", SCRIPT)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)
DATA = ROOT / study.DATA


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = study.unpack((DATA / study.ARCHIVE).read_bytes())
        cls.rows = json.loads(gzip.decompress(cls.parts["observations.json.gz"]))
        cls.design = json.loads(cls.parts["design.json"])
        cls.challenge = json.loads(cls.parts["challenge.json"])
        cls.report = study.replay(cls.parts)

    def test_match_reference_and_trial_populations(self):
        self.assertEqual(study.formatted(self.report), (DATA / "verification.json").read_bytes())
        self.assertEqual(self.report["all_operations"], 8184 + 20364)
        totals = self.report["challenge_totals"]
        self.assertEqual((totals["old_scope"], totals["old_errors"]), (11117, 0))
        self.assertEqual((totals["extended_scope"], totals["extension_errors"]), (9247, 184))
        self.assertEqual(totals["repaired_errors"], 0)
        self.assertEqual(self.report["authority_effect"], "none")
        self.assertIsNone(self.report["metric_pass"])

    def test_group_counts_are_separate_from_errors(self):
        totals = self.report["challenge_totals"]
        self.assertEqual(totals["readings"], 7884)
        self.assertEqual(totals["shared"], 1438 + 446)
        self.assertEqual(totals["mixed"], 1 + 8 + 437)
        self.assertEqual(totals["mixed_new"], 445)
        self.assertEqual(totals["unavoidable_base_errors"], 12 + 8 + 437)
        self.assertEqual(totals["extension_errors"], 12 + 4 + 168)

    def test_pipe_repetition_and_last_writer(self):
        rows = self.rows["challenge"]["pipe"]
        empty = [r for r in rows if r["available"] == 0]
        self.assertEqual(len(empty), 4*3*4)
        self.assertEqual({r["mode"] for r in empty if r["kind"] == "eof"}, {"neither"})
        self.assertEqual(sum(r["mode"] == "duplicate" and r["kind"] == "again"
                             for r in empty), 12)
        self.assertTrue(any(r["hup"] and r["kind"] == "data" for r in rows))
        self.assertEqual(self.report["challenge"]["pipe"]["minimal_sensors"],
                         [["hup"], ["duplicate", "original"]])

    def test_sql_witnesses_need_three_policy_symbols(self):
        rows = self.rows["challenge"]["sql"]

        def accepted(a, b):
            return {r["mode"] for r in rows if (r["a"], r["b"]) == (a, b) and r["rows"] == 2}

        self.assertEqual(accepted("Harmat", "harmat"), {"BINARY", "RTRIM"})
        self.assertEqual(accepted("zseb ", "zseb   "), {"BINARY", "NOCASE"})
        self.assertEqual(accepted("ÁR", "ár"), {"BINARY", "NOCASE", "RTRIM"})
        self.assertEqual(self.report["challenge"]["sql"]["alphabet"], 3)
        self.assertEqual(self.report["challenge"]["sql"]["minimal_sensors"],
                         [["nocase", "rtrim"]])

    def test_fold_formula_and_agreeing_shared_controls(self):
        challenge = self.report["challenge"]
        same = 0
        for window, width in (("Budapest_fall", 60), ("Lord_Howe_fall", 30), ("Moscow_fall", 60)):
            counts = challenge[window]
            self.assertEqual(counts["mixed"], sum(min(width, d) for d in (11, 37, 61, 108)))
            same += counts["shared"] - counts["mixed"]
        self.assertEqual(same, 163)
        for window in ("Budapest_spring", "UTC_control"):
            self.assertEqual(challenge[window]["shared"], 0)
            self.assertEqual(challenge[window]["alphabet"], 1)

    def test_moscow_repeated_clock_and_identical_dst_flag(self):
        rows = [r for r in self.rows["challenge"]["Moscow_fall"]
                if r["d"] == 37 and r["t"] in (-20, 40)]
        self.assertEqual(len({(r["start"], r["dst"]) for r in rows}), 1)
        self.assertEqual([(r["offset"], r["delta"]) for r in rows], [(240, -23), (180, 37)])
        self.assertEqual(self.report["challenge"]["Moscow_fall"]["minimal_sensors"],
                         [["offset"]])

    def test_directed_conflict_counts_ignore_repeated_effects(self):
        entries = [("r", "x", 1), ("r", "y", 0), ("s", "x", 0), ("s", "y", 0)]
        info = study.incidence(entries * 4)
        self.assertEqual(info["cross"], [[0, 1], [1, 0]])
        self.assertEqual(info["message"]["bits"], 1)

    def test_within_context_disagreement_blocks_all_context_codes(self):
        conflict = study.incidence([("r", "x", 1), ("r", "x", 0)])
        self.assertEqual(conflict["cross"], [[2]])
        self.assertIsNone(conflict["message"])
        forecast = json.loads(self.parts["forecast.json"])["challenge"]
        for name in ("pipe", "sql", "Budapest_fall", "Moscow_fall"):
            self.assertIsNone(forecast[name]["coarsened"]["message"])

    def test_independent_minimum_by_exhausting_shorter_codes(self):
        results = json.loads(self.parts["result.json"])["batches"]["challenge"]
        for row in results.values():
            k = row["alphabet"]
            matrix = row["cross"]
            for assignment in product(range(k-1), repeat=len(matrix)):
                self.assertTrue(any(n and assignment[i] == assignment[j]
                                    for i, line in enumerate(matrix) for j, n in enumerate(line)))

    def test_retrospective_is_counted_separately(self):
        bridge = self.report["retrospective"]
        self.assertEqual(bridge["active_states"], 167600)
        self.assertEqual(bridge["readings"], 18260)
        self.assertEqual(bridge["cross"], [[0, 3960], [3960, 0]])
        self.assertEqual((bridge["minimum_context_bits"], bridge["decoder_errors"]), (1, 0))

    def test_full_grid_and_strict_effect_types(self):
        for batch, domains in self.rows.items():
            for name, rows in domains.items():
                with self.subTest(batch=batch, domain=name):
                    for altered in ([dict(rows[0], q=bool(rows[0]["q"]))] + rows[1:],
                                    rows[1:], rows + rows[:1], rows[::-1]):
                        with self.assertRaises(ValueError):
                            study.reconstruct(batch, name, altered, self.design, self.challenge)

    def test_reject_changed_forecast_and_result_after_unpacking(self):
        for key in ("forecast.json", "result.json"):
            with self.assertRaisesRegex(ValueError, "mismatch"):
                study.replay({**self.parts, key: b"{}\n"})


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / study.DATA
        shutil.copytree(DATA, self.folder)

    def test_cli_emits_only_verified_json(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT)],
                                cwd=self.root, capture_output=True, check=True)
        self.assertEqual(result.stdout, (self.folder / "verification.json").read_bytes())
        self.assertEqual(result.stderr, b"")

    def test_cli_cannot_launch_live_acquisition(self):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), "--live"],
                                cwd=self.root, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_reject_changed_archive_before_decoding(self):
        path = self.folder / study.ARCHIVE
        changed = path.read_bytes()[:-1] + b"x"
        with patch.object(study, "ZipFile") as reader:
            with self.assertRaisesRegex(ValueError, "archive identity"):
                study.unpack(changed)
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "study file digest"):
                study.verify(self.root)
            reader.assert_not_called()

    def test_rewritten_reference_and_its_manifest_are_rejected(self):
        (self.folder / "verification.json").write_bytes(b"{}\n")
        with self.assertRaisesRegex(ValueError, "study file digest"):
            study.verify(self.root)
        items = {name: (self.folder / name).read_bytes()
                 for name in (study.ARCHIVE, "verification.json")}
        (self.folder / "SHA256SUMS").write_bytes(study.inventory(items, items))
        with self.assertRaisesRegex(ValueError, "study manifest identity"):
            study.verify(self.root)

    def test_extra_missing_and_linked_members(self):
        extra = self.folder / "extra"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "study file set"):
            study.verify(self.root)
        extra.unlink()
        archive = self.folder / study.ARCHIVE
        archive.unlink()
        with self.assertRaisesRegex(ValueError, "study file set"):
            study.verify(self.root)
        try:
            archive.symlink_to(DATA / study.ARCHIVE)
        except (NotImplementedError, OSError):
            self.skipTest("symlinks unavailable")
        with self.assertRaisesRegex(ValueError, "regular file"):
            study.verify(self.root)


if __name__ == "__main__":
    unittest.main()
