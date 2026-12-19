#!/usr/bin/env python3
"""Source substitution and complete-frame regressions for the new workload."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools/build_next_reference_workload_v0.py"
spec = importlib.util.spec_from_file_location("next_reference_workload_under_test", TOOL)
assert spec is not None and spec.loader is not None
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def selection():
    return {
        "selection_id": "pulsemech.next-reference.qwen2_5_0_5b.v0",
        "model": {"repository": B.MODEL_REPOSITORY, "revision": B.MODEL_REVISION},
        "workload": {
            "source_bindings_path": B.SOURCE_BINDINGS_PATH,
            "source_bindings_sha256": B.SOURCE_BINDINGS_SHA256,
            "q2": {"unique_request_count": 50, "repeats_per_request": 3, "max_new_tokens": 32},
            "q3": {"request_count": 204, "max_new_tokens": 256,
                   "system_message": "You are a helpful AI assistant."},
        },
    }


class WorkloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = tempfile.TemporaryDirectory(prefix="next-reference-sources-")
        cls.source_root = Path(cls.template.name)
        # Allows the same tests to run against a patch overlay during preparation.
        # In repository CI every source is read from REPO.
        original_root = Path(os.environ.get("NEXT_REFERENCE_TEST_SOURCE_ROOT", str(REPO)))
        inventory_path = REPO / B.SOURCE_BINDINGS_PATH
        raw = inventory_path.read_bytes()
        manifest = json.loads(raw)
        destination = cls.source_root / B.SOURCE_BINDINGS_PATH
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        for entry in manifest["files"]:
            source = REPO / entry["local_path"]
            if not source.is_file():
                source = original_root / entry["local_path"]
            destination = cls.source_root / entry["local_path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
        cls.manifest = manifest

    @classmethod
    def tearDownClass(cls):
        cls.template.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="next-reference-workload-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(self.source_root, self.root, dirs_exist_ok=True)

    def source(self, source_id):
        entry = next(x for x in self.manifest["files"] if x["source_id"] == source_id)
        return self.root / entry["local_path"]

    def reject(self, expected, chosen=None):
        with self.assertRaisesRegex(B.WorkloadError, "^" + expected + "$"):
            B.construct(self.root, selection() if chosen is None else chosen)

    def test_all_original_inputs_new_envelope_and_full_fresh_frame(self):
        result = B.construct(self.root, selection())
        rows = result["requests"]
        self.assertEqual(len(rows), 254)
        self.assertEqual(len({x["input_id"] for x in rows}), 254)
        q2 = [x for x in rows if x["component"] == "q2_field_extraction"]
        q3 = [x for x in rows if x["component"] == "q3_grounded_response"]
        self.assertEqual((len(q2), len(q3)), (50, 204))
        self.assertEqual(result["counts"]["planned_fresh_calls"], 354)
        original_q2 = json.loads(self.source("q2_requests").read_bytes())
        for new, original in zip(q2, original_q2["groups"]):
            self.assertEqual(new["messages"], original["request"]["messages"])
            self.assertEqual(new["original_provenance"]["request_sha256"],
                             original["request_sha256"])
            self.assertEqual((new["max_new_tokens"], new["repeats_per_request"]), (32, 3))
        original_order = json.loads(self.source("q3_order").read_bytes())["task_ids"]
        original_tasks = {row["task_id"]: row for row in
                          (json.loads(line) for line in self.source("q3_tasks").read_bytes().splitlines())}
        self.assertEqual([x["input_id"] for x in q3], original_order)
        self.assertEqual(q3[0]["input_id"], "Q3P2-098-L")
        self.assertEqual(q3[0]["ordinal"], 1)
        self.assertEqual(q3[-1]["ordinal"], 204)
        for new in q3:
            original = original_tasks[new["input_id"]]
            self.assertEqual(new["messages"][0],
                             {"role": "system", "content": "You are a helpful AI assistant."})
            logical = new["messages"][1]["content"].encode("utf-8")
            self.assertEqual(hashlib.sha256(logical).hexdigest(),
                             original["logical_request_utf8_sha256"])
            self.assertEqual(len(logical), original["logical_request_size_bytes"])
            self.assertEqual((new["max_new_tokens"], new["repeats_per_request"]), (256, 1))
            self.assertNotEqual(new["messages_sha256"],
                                new["original_provenance"]["original_messages_sha256"])
            self.assertEqual(new["prospective_occurrence_selection"],
                             "fresh_response_no_historical_continuation")
        self.assertFalse(result["claims"]["model_inference_performed"])
        self.assertFalse(result["claims"]["release_applicability_established"])
        self.assertFalse(result["claims"]["historical_responses_or_labels_reused"])

    def test_changed_question_source_is_rejected(self):
        path = self.source("q3_tasks")
        raw = path.read_bytes()
        self.assertIn(b"Which profile", raw)
        path.write_bytes(raw.replace(b"Which profile", b"Which PROFILE", 1))
        self.reject("SOURCE_BYTES")

    def test_changed_historical_context_is_rejected(self):
        path = self.source("q3_source_SRC01")
        raw = path.read_bytes()
        path.write_bytes(b"X" + raw[1:])
        self.reject("SOURCE_BYTES")

    def test_rehashed_source_inventory_cannot_self_authorize_substitution(self):
        path = self.root / B.SOURCE_BINDINGS_PATH
        altered = copy.deepcopy(self.manifest)
        altered["files"][0]["sha256"] = "0" * 64
        raw = (json.dumps(altered, sort_keys=True, indent=2) + "\n").encode()
        path.write_bytes(raw)
        self.reject("SOURCE_BINDINGS_DIGEST")
        chosen = selection()
        chosen["workload"]["source_bindings_sha256"] = hashlib.sha256(raw).hexdigest()
        self.reject("SOURCE_BINDINGS_SELECTION", chosen)

    def test_source_path_alias_is_rejected(self):
        path = self.source("q3_instructions")
        target = self.root / "unselected_instructions.txt"
        path.rename(target)
        try:
            path.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable")
        self.reject("SOURCE_SYMLINK")

    def test_historical_203_call_continuation_is_rejected(self):
        chosen = selection()
        chosen["workload"]["q3"]["request_count"] = 203
        self.reject("Q3_SELECTION_COUNT", chosen)

    def test_old_smol_system_cannot_silently_replace_new_selection(self):
        chosen = selection()
        chosen["workload"]["q3"]["system_message"] = B.ORIGINAL_Q3_SYSTEM_MESSAGE
        self.reject("Q3_SYSTEM_SELECTION", chosen)

    def test_q3_budget_does_not_inherit_q2_budget(self):
        chosen = selection()
        chosen["workload"]["q3"]["max_new_tokens"] = 32
        self.reject("Q3_SELECTION_BUDGET", chosen)

    def test_bool_is_not_an_integer_selection(self):
        for part, key in (("q2", "max_new_tokens"), ("q3", "request_count")):
            with self.subTest(component=part, field=key):
                chosen = selection()
                chosen["workload"][part][key] = True
                self.reject("Q2_SELECTION_BUDGET" if part == "q2" else "Q3_SELECTION_COUNT",
                            chosen)

    def test_model_revision_and_workload_fields_are_closed(self):
        chosen = selection()
        chosen["model"]["revision"] = "0" * 40
        self.reject("MODEL_SELECTION", chosen)
        chosen = selection()
        chosen["workload"]["retained_response"] = "historical"
        self.reject("WORKLOAD_FIELDS", chosen)

    def test_json_duplicate_nonfinite_surrogate_and_bom_reject(self):
        vectors = [
            (b'{"q3": 204, "q3": 203}', "JSON_DUPLICATE_KEY"),
            (b'{"limit": NaN}', "JSON_NONFINITE"),
            (b'{"limit": 1e9999}', "JSON_NONFINITE"),
            (b'{"text": "\\ud800"}', "JSON_UNICODE"),
            (b'\xef\xbb\xbf{}', "JSON_BOM"),
        ]
        for raw, code in vectors:
            with self.subTest(code=code, raw=raw):
                with self.assertRaisesRegex(B.WorkloadError, "^" + code + "$"):
                    B.strict_json(raw)

    def test_cli_writes_new_artifact_and_rejects_duplicate_profile(self):
        profile = self.root / B.SELECTION_PATH
        profile.parent.mkdir(parents=True, exist_ok=True)
        profile.write_bytes(B.encode(selection()))
        output = self.root / "workload.json"
        command = [sys.executable, str(TOOL), "--repo-root", str(self.root),
                   "--output", str(output)]
        completed = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr.decode())
        self.assertEqual(len(json.loads(output.read_bytes())["requests"]), 254)
        before = output.read_bytes()
        completed = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(output.read_bytes(), before)
        duplicate = B.encode(selection()).decode().rstrip()
        duplicate = duplicate[:-1] + ',"selection_id":"substitute"}'
        profile.write_text(duplicate, encoding="utf-8")
        completed = subprocess.run([sys.executable, str(TOOL), "--repo-root", str(self.root)],
                                   capture_output=True, check=False)
        self.assertEqual(completed.returncode, 2)
        self.assertIn(b"JSON_DUPLICATE_KEY", completed.stderr)
        self.assertEqual(completed.stdout, b"")


if __name__ == "__main__":
    unittest.main()

