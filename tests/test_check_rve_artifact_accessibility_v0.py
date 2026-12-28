"""Offline regression tests for the fixed artifact-accessibility case."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "tools/check_rve_artifact_accessibility_v0.py"
spec = importlib.util.spec_from_file_location("rve_artifact_accessibility_checker", CHECK)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class ArtifactCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "copy"
        shutil.copytree(checker.DATA, self.folder)

    def test_isolated_cli(self):
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(CHECK)],
            cwd=self.folder, capture_output=True, check=True, timeout=15,
        )
        self.assertEqual(result.stdout, (self.folder / "verification.json").read_bytes())
        self.assertEqual(result.stderr, b"")

    def test_witness_and_counts(self):
        result = json.loads(checker.verify(self.folder))
        rows = {r["artifact_id"]: r for r in result["observations"]}
        self.assertEqual(len(rows), 40)
        self.assertEqual({tuple(r["status_sequence"]) for r in rows.values()}, {(307, 404)})
        self.assertIs(rows[15943218446]["listed"], True)
        self.assertIs(rows[12110163479]["listed"], False)
        self.assertEqual(rows[15943218446]["run_id"], 47545605275)
        self.assertEqual(rows[12110163479]["run_id"], 39057898256)
        self.assertEqual(result["counts"], dict(
            listed_ids=24, unlisted_ids=16, listed_locations=26, unlisted_locations=17))
        self.assertEqual(sum(len(x["cached_locations"]) for x in rows.values()), 3)
        self.assertIs(result["status_sequence_sufficient_for_target"], False)
        self.assertEqual(result["presence_at_http_request_time"], "not_established_by_status")
        self.assertEqual(result["authority_effect"], "none")

    def test_any_changed_input_or_record(self):
        for name in checker.FILES + ("SHA256SUMS",):
            path = self.folder / name
            original = path.read_bytes()
            with self.subTest(name=name):
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    checker.verify(self.folder)
                path.write_bytes(original)

    def test_rewritten_receipt_and_digest(self):
        path = self.folder / "verification.json"
        old = path.read_bytes()
        new = old.replace(b'"authority_effect": "none"', b'"authority_effect": "allow"')
        self.assertNotEqual(old, new)
        path.write_bytes(new)
        manifest = self.folder / "SHA256SUMS"
        manifest.write_text(manifest.read_text().replace(checker.digest(old), checker.digest(new)))
        with self.assertRaisesRegex(ValueError, "manifest identity"):
            checker.verify(self.folder)

    def test_incomplete_packet(self):
        (self.folder / "github_capture.json").unlink()
        with self.assertRaisesRegex(ValueError, "file set"):
            checker.verify(self.folder)

    def test_unexpected_member(self):
        (self.folder / "unrelated.txt").touch()
        with self.assertRaisesRegex(ValueError, "file set"):
            checker.verify(self.folder)

    def test_another_zip_cannot_stand_in_for_the_report(self):
        with self.assertRaisesRegex(ValueError, "original Lychee ZIP identity"):
            checker.verify(self.folder, self.folder / checker.SURVEY)

    def test_no_receipt_printed_on_invalid_report(self):
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(CHECK),
             "--report-zip", str(self.folder / checker.SURVEY)],
            cwd=self.folder, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"ZIP identity", result.stderr)

    # Exercise structural checks directly, in addition to the file identity checks.
    def test_missing_listing_is_not_an_empty_listing(self):
        files = checker.selected_bytes(self.folder)
        capture = json.loads(files["github_capture.json"])
        capture["artifact_lists"] = [
            entry for entry in capture["artifact_lists"] if entry["run_id"] != 39057898256
        ]
        files["github_capture.json"] = checker.encode(capture)
        with self.assertRaisesRegex(ValueError, "listing coverage"):
            checker.reconstruct(files)

    def test_truncated_listing(self):
        capture = json.loads((self.folder / "github_capture.json").read_bytes())
        entry = next(x for x in capture["artifact_lists"] if x["run_id"] == 47545605275)
        entry["response"]["artifacts"].clear()
        with self.assertRaisesRegex(ValueError, "incomplete listing"):
            checker.listing_index(capture)

    def test_cross_run_substitution(self):
        capture = json.loads((self.folder / "github_capture.json").read_bytes())
        entry = next(x for x in capture["artifact_lists"] if x["run_id"] == 47545605275)
        entry["response"]["artifacts"][0]["workflow_run"]["id"] = 39057898256
        with self.assertRaisesRegex(ValueError, "artifact scope"):
            checker.listing_index(capture)

    def test_cached_location_cannot_replace_observation(self):
        files = checker.selected_bytes(self.folder)
        first = checker.url(checker.A)
        log = files["lychee_job_excerpt.txt"].decode()
        altered = "\n".join(line for line in log.splitlines()
                            if first not in line or "cached" in line)
        with self.assertRaisesRegex(ValueError, "orphan cache hit"):
            checker.observations(altered, files["lychee_report_errors.txt"].decode())

    def test_redirect_must_retain_artifact_id(self):
        files = checker.selected_bytes(self.folder)
        log = files["lychee_job_excerpt.txt"].decode().replace(
            "/suites/128565522496/artifacts/15943218446",
            "/suites/128565522496/artifacts/12110163479")
        with self.assertRaisesRegex(ValueError, "redirect identity"):
            checker.observations(log, files["lychee_report_errors.txt"].decode())

    def test_report_and_log_source_locations_must_match(self):
        files = checker.selected_bytes(self.folder)
        report = files["lychee_report_errors.txt"].decode().replace("(at 926:14)", "(at 926:15)")
        with self.assertRaisesRegex(ValueError, "log/report mismatch"):
            checker.observations(files["lychee_job_excerpt.txt"].decode(), report)


if __name__ == "__main__":
    unittest.main()
