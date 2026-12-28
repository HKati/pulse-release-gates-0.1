"""Offline regression tests for the six-case study of Link check 5291."""
import hashlib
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

CHECK = Path(__file__).resolve().parents[1] / "tools/check_rve_link_check_5291_v0.py"
spec = importlib.util.spec_from_file_location("rve_5291_checker", CHECK)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class Study(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.data = self.work / "study"
        shutil.copytree(checker.DATA, self.data)
        self.inputs = json.loads((self.data / "external_inputs.json").read_bytes())
        self.follow = json.loads((self.data / "follow_up.json").read_bytes())

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", "-S", "-B", str(CHECK), *args],
                              cwd=self.work, capture_output=True, timeout=30)

    def test_isolated_replay(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (self.data / "verification.json").read_bytes())
        self.assertEqual(result.stderr, b"")
        record = json.loads(result.stdout)
        self.assertEqual(record["recorded_conclusion"], "failure")
        self.assertEqual(record["authority_effect"], "none")
        self.assertEqual(record["live_network_state"], "not_tested")
        self.assertEqual(record["historical_public_http_response"], "unestablished")
        self.assertEqual(set(record["paired_cases"]), {"E01", "E06"})
        for pair in record["paired_cases"].values():
            self.assertIs(pair["sufficient"], False)
        self.assertEqual(record["totals"], dict(locations=54, distinct_addresses=46, cached_repeats=8))
        self.assertEqual([(v["locations"], v["distinct_addresses"], v["cached_repeats"])
                          for v in record["cases"].values()],
                         [(43, 40, 3), (5, 1, 4), (2, 1, 1), (1, 1, 0), (1, 1, 0), (2, 2, 0)])

    def test_all_study_files_pinned(self):
        for path in self.data.iterdir():
            original = path.read_bytes()
            with self.subTest(file=path.name):
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    checker.verify(folder=self.data)
                path.write_bytes(original)

    def test_incomplete_paired_evidence(self):
        for label, src in (("left", checker.artifact.DATA), ("right", checker.pages.DATA)):
            folder = self.work / label
            shutil.copytree(src, folder)
            (folder / "verification.json").unlink()
            with self.assertRaisesRegex(ValueError, "file set"):
                checker.verify(**{label: folder})

    def test_unrelated_tar_cannot_produce_a_receipt(self):
        result = self.run_cli("--debian-tar", str(self.data / "external_inputs.json"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"Debian archive", result.stderr)
        self.assertEqual(result.stdout, b"")

    def test_debian_member_identity_after_archive_check(self):
        # A small local fixture exercises the optional reader without redistribution.
        archive = self.work / "test.tar.xz"
        body = b"fixture"
        info = tarfile.TarInfo(self.follow["E04"]["member"]["name"])
        info.size = len(body)
        with tarfile.open(archive, "w:xz") as t:
            t.addfile(info, io.BytesIO(body))
        raw = archive.read_bytes()
        observation = dict(archive=dict(size_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                                        sha1=hashlib.sha1(raw).hexdigest()),
                           member=dict(name=info.name, size_bytes=len(body),
                                       sha256=hashlib.sha256(body).hexdigest()))
        checker.debian(archive, observation)
        observation["member"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "member bytes"):
            checker.debian(archive, observation)

    def reject_join(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            checker.reconstruct(self.inputs, self.follow, checker.artifact.DATA, checker.pages.DATA)

    def test_different_commit(self):
        self.inputs["commit"] = "0" * 40
        self.reject_join("source binding")

    def test_dropped_cached_event(self):
        self.inputs["log_lines"].pop()
        self.reject_join("report/event join")

    def test_cached_event_precedes_request(self):
        lines = self.inputs["log_lines"]
        lines[-1] = "2026-12-28T00:00:00Z " + lines[-1].split(" ", 1)[1]
        self.reject_join("cache order")

    def test_duplicate_location(self):
        lines = self.inputs["log_lines"]
        lines.append(lines[0])
        self.reject_join("duplicate event")

    def test_record_substitution(self):
        self.follow["E02"]["url"] = "unrelated"
        self.reject_join("ORCID identity")

    def test_badge_is_not_doi_destination(self):
        self.follow["E03"]["doi_url"] = self.inputs["log_lines"][0].split()[2]
        self.reject_join("DOI destination")

    def test_changed_source_excerpt(self):
        self.inputs["source_excerpts"][0]["lines"]["54"] = ""
        self.reject_join("source location")


if __name__ == "__main__":
    unittest.main()
