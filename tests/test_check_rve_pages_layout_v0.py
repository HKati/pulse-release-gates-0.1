"""Regression tests for the two E06 link witnesses. No network access."""
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "tools/check_rve_pages_layout_v0.py"
spec = importlib.util.spec_from_file_location("rve_pages_layout_checker", CHECK)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PagesLayout(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "copy"
        shutil.copytree(checker.DATA, self.folder)
        self.files = checker.selected_bytes(self.folder)
        self.record = json.loads(self.files["observation.json"])

    def test_isolated_cli(self):
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(CHECK)],
            cwd=self.folder, capture_output=True, check=True, timeout=15,
        )
        self.assertEqual(proc.stdout, self.files["verification.json"])
        self.assertEqual(proc.stderr, b"")

    def test_preserved_witnesses(self):
        result = json.loads(checker.verify(self.folder))
        self.assertEqual(result["authority_effect"], "none")
        self.assertEqual(result["historical_public_http_response"], "unestablished")
        self.assertIs(result["representation_sufficient_for_target"], False)
        self.assertIs(result["html_identical_across_builds"], True)
        self.assertIs(result["source_and_published_landing_identical"], True)
        first, second = result["publications"]
        self.assertNotEqual(first["zip_sha256"], second["zip_sha256"])
        self.assertNotEqual(first["source_commit"], result["source_commit"])
        self.assertEqual(second["source_tree"], result["source_tree"])
        self.assertEqual(second["source_commit"], result["source_commit"])
        self.assertEqual([o["href"] for o in result["witnesses"]],
                         ["diagnostics/", "paradox/core/v0/"])
        for row in result["witnesses"]:
            self.assertIs(row["source_exists"], False)
            self.assertIs(row["published_exists"], True)
        self.assertEqual({name: row["size_bytes"] for name, row in result["html"].items()},
                         {"./index.html": 8260, "./diagnostics/index.html": 1406,
                          "./paradox/core/v0/index.html": 481})

    def test_changed_evidence(self):
        for name in checker.FILES + ("SHA256SUMS",):
            path = self.folder / name
            original = path.read_bytes()
            with self.subTest(name=name):
                path.write_bytes(original[:-1])
                with self.assertRaises(ValueError):
                    checker.verify(self.folder)
                path.write_bytes(original)

    def test_missing_and_unexpected_files(self):
        extra = self.folder / "extra"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "file set"):
            checker.verify(self.folder)
        extra.unlink()
        (self.folder / "18046817927.zip").unlink()
        with self.assertRaisesRegex(ValueError, "file set"):
            checker.verify(self.folder)

    def test_rewritten_receipt_and_digest(self):
        old = self.files["verification.json"]
        new = old.replace(b'"none"', b'"allow"')
        self.assertNotEqual(old, new)
        (self.folder / "verification.json").write_bytes(new)
        manifest = self.folder / "SHA256SUMS"
        manifest.write_text(manifest.read_text().replace(checker.digest(old), checker.digest(new)))
        with self.assertRaisesRegex(ValueError, "manifest identity"):
            checker.verify(self.folder)

    def reject_modified_record(self, reason):
        self.files["observation.json"] = checker.encode(self.record)
        with self.assertRaisesRegex(ValueError, reason):
            checker.reconstruct(self.files)

    def test_incomplete_listing(self):
        self.record["trees"][1]["truncated"] = True
        self.reject_modified_record("incomplete Git tree")

    def test_tree_omission(self):
        self.record["trees"][1]["entries"].pop()
        self.reject_modified_record("Git tree identity")

    def test_source_html_change(self):
        self.files[checker.LANDING + ".txt"] += b" "
        with self.assertRaisesRegex(ValueError, "landing blob"):
            checker.reconstruct(self.files)

    def test_wrong_deployment(self):
        self.record["publications"][0]["job_excerpt"].pop()
        self.reject_modified_record("deploy selection")

    def test_failed_deployment(self):
        self.record["publications"][0]["job"]["steps"][-1]["conclusion"] = "failure"
        self.reject_modified_record("publication steps")

    def test_wrong_source_commit(self):
        self.record["link_check"]["commit"] = self.record["publications"][0]["commit"]
        self.reject_modified_record("commit binding")

    def test_missing_log_event(self):
        self.record["link_check"]["lines"].pop()
        self.reject_modified_record("link check log coverage")

    def test_wrong_build_zip(self):
        self.files["18046817927.zip"] = self.files["18019645823.zip"]
        with self.assertRaisesRegex(ValueError, "ZIP length"):
            checker.reconstruct(self.files)

    def test_malformed_tar(self):
        cases = [
            (["./index.html"], tarfile.REGTYPE, "missing TAR evidence"),
            (["./index.html"] * 2, tarfile.REGTYPE, "duplicate TAR member"),
            (["./index.html"], tarfile.SYMTYPE, "TAR member type"),
            (["./../index.html"], tarfile.REGTYPE, "TAR path"),
            (["./diagnostics//index.html"], tarfile.REGTYPE, "TAR path"),
        ]
        for names, kind, reason in cases:
            with self.subTest(names=names, reason=reason):
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w") as archive:
                    for name in names:
                        entry = tarfile.TarInfo(name)
                        entry.type = kind
                        entry.size = 1 if kind == tarfile.REGTYPE else 0
                        archive.addfile(entry, io.BytesIO(b"x"))
                with self.assertRaisesRegex(ValueError, reason):
                    checker.read_tar(buf.getvalue())


if __name__ == "__main__":
    unittest.main()
