#!/usr/bin/env python3
"""Scripted carrier regressions. No compiler, real host survey or probe runs.

The build/report fixtures below are authored boundary inputs for the carrier
join; they are not a substitute for the unchanged full build checker.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import prepare_required_gate_idempotence_containment_task_probe_build_host_v0 as carrier

host = carrier.host
SOURCE_SHA = "a" * 40
PRODUCTION_PROFILE = (ROOT / carrier.PROFILE_PATH).read_bytes()
AZURE_UNAME = {"sysname": "Linux", "release": "7.0.0-1020-azure",
    "version": "#21~24.04.2-Ubuntu SMP PREEMPT Tue Nov 10 01:36:36 UTC 2026",
    "machine": "x86_64"}
AWS_UNAME = {"sysname": "Linux", "release": "7.0.0-1018-aws",
    "version": "#19~24.04.1-Ubuntu SMP PREEMPT Thu Nov 12 17:17:32 UTC 2026",
    "machine": "x86_64"}
PYTHON_BYTES = b"\x7fELF\x02\x01\x01" + b"\x00" * 11 + b"\x3e\x00" + b"\x00" * 44 + b"python"
COMPILER_BYTES = PYTHON_BYTES[:-6] + b"compiler"


def profile_fixture():
    value = json.loads(PRODUCTION_PROFILE)
    for name, raw in (("python", PYTHON_BYTES), ("compiler", COMPILER_BYTES)):
        value[name].update(host.binding(raw))
    raw = host.canonical(value)
    return raw, value, host.binding(raw)["sha256"]


class ScriptedReader:
    def __init__(self, profile):
        self.profile = copy.deepcopy(profile)
        self.context_overrides = {}
        self.raw_overrides = {}
        self.github_overrides = {}
        self.candidate_overrides = {}
        self.namespace_overrides = {}
        self.dependency_overrides = {}

    def context(self):
        value = copy.deepcopy(self.profile["context"])
        value["uname"] = copy.deepcopy(AZURE_UNAME)
        value.update({"python_version": self.profile["python"]["version"], "pid": 7001,
            "threads": [7001], "current_python_path": self.profile["python"]["canonical_path"],
            "current_python_binding": {k: self.profile["python"][k] for k in ("size_bytes", "sha256")}})
        value.update(copy.deepcopy(self.context_overrides))
        return value

    def readout(self, name, path, maximum):
        pid = self.context()["pid"]
        if name == "status":
            rows = {"Pid": str(pid), "Threads": "1",
                "Uid": " ".join([str(self.profile["context"]["uid"])] * 4),
                "Gid": " ".join([str(self.profile["context"]["gid"])] * 4),
                **self.profile["status_fields"]}
            raw = "".join(key + ":\t" + value + "\n" for key, value in rows.items()).encode("ascii")
        elif name == "children":
            raw = b""
        elif name == "boot_id":
            raw = b"11111111-1111-1111-1111-111111111111\n"
        elif name == "apparmor_enabled":
            raw = b"Y\n"
        elif name == "max_user_namespaces":
            raw = b"58121\n"
        else:
            raw = self.profile["raw_equals"][name].encode("ascii")
        raw = self.raw_overrides.get(name, raw)
        if raw is None:
            return {"path": path, "outcome": "missing", "errno": 2, "hex": None}
        return {"path": path, "outcome": "read", "errno": None, "hex": raw.hex()}

    def candidate(self, name):
        requested, filename = host.CANDIDATES[name]
        raw = PYTHON_BYTES if name == "python" else COMPILER_BYTES
        value = {"requested_path": requested, "canonical_path": self.profile[name]["canonical_path"],
            "outcome": "read", "errno": None, "file": filename, "binding": host.binding(raw),
            "stat": copy.deepcopy(self.profile["tool_stat"])}
        value.update(copy.deepcopy(self.candidate_overrides.get(name, {})))
        return value, raw

    def namespaces(self):
        value = {name: {"outcome": "read", "errno": None,
            "value": {"pid_for_children": "pid", "time_for_children": "time"}.get(name, name)
                     + ":[" + str(10001 + index) + "]"} for index, name in enumerate(host.NAMESPACES)}
        value.update(copy.deepcopy(self.namespace_overrides))
        return value

    def github(self):
        p = self.profile["carrier"]
        value = {name: "" for name in host.GITHUB_FIELDS}
        value.update({"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": p["repository"],
            "GITHUB_REPOSITORY_ID": p["repository_id"], "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": p["ref"], "GITHUB_SHA": SOURCE_SHA, "GITHUB_WORKFLOW_SHA": SOURCE_SHA,
            "GITHUB_RUN_ATTEMPT": "1", "GITHUB_RUN_ID": "777", "GITHUB_RUN_NUMBER": "1",
            "GITHUB_WORKFLOW_REF": p["repository"] + "/" + carrier.WORKFLOW + "@" + p["ref"],
            "GITHUB_WORKFLOW": carrier.WORKFLOW_NAME, "GITHUB_ACTOR": p["actor"],
            "GITHUB_TRIGGERING_ACTOR": p["actor"], "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64",
            "ImageOS": p["image_os"], "ImageVersion": p["image_version"]})
        value.update(self.github_overrides)
        return value

    def dependencies(self):
        value = {"jsonschema": {"location_available": True, "origin": "/authored/jsonschema/__init__.py"},
                 "referencing": {"location_available": False, "origin": None}}
        value.update(copy.deepcopy(self.dependency_overrides))
        return value


class HostedBuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.pbytes, self.profile, self.profile_sha = profile_fixture()
        self.profile_patch = patch.object(carrier, "PROFILE_SHA256", self.profile_sha)
        self.profile_patch.start()
        self.addCleanup(self.profile_patch.stop)
        self.sources = {name: ("authored input " + name + "\n").encode("ascii")
                        for name in carrier.SOURCE_PATHS}
        self.sources[carrier.PROFILE_PATH] = self.pbytes
        self.reader = ScriptedReader(self.profile)

    def prepare(self, reader=None, name="host"):
        return carrier.prepare(expected_source_commit=SOURCE_SHA,
            accepted_profile_sha256=self.profile_sha, acknowledgement=carrier.ACK,
            out_dir=str(self.directory / name), reader=reader or self.reader,
            selected_profile=self.pbytes, source_inputs=self.sources)

    def make_packet(self):
        prepared = self.prepare()
        self.host_sha = prepared["record"]["sha256"]
        build = self.directory / "build"
        build.mkdir()
        source, probe = b"authored probe source\n", b"authored nonexecuted probe bytes"
        policy_bytes = (ROOT / self.profile["build_policy"]["path"]).read_bytes()
        policy = json.loads(policy_bytes)
        core_sources = [row for row in carrier.inventory(self.sources) if row["path"] in carrier.CORE_PATHS]
        compiler = {"path": self.profile["compiler"]["canonical_path"],
                    **{k: self.profile["compiler"][k] for k in ("size_bytes", "sha256")}}
        request = {"profile": "linux_x86_64_containment_task_guard_selection_v0",
            "source": policy["probe_source"], "compiler": compiler,
            "argv": [compiler["path"], *policy["recipe"]["flags"], "probe.c", "-o", "probe.elf"],
            "environment": policy["recipe"]["environment"], "limits": policy["limits"],
            "policy": host.binding(policy_bytes), "sources": core_sources}
        rows = []
        for index in (1, 2):
            name = "build-" + str(index)
            (build / name).mkdir()
            (build / name / "probe.c").write_bytes(source)
            (build / name / "probe.elf").write_bytes(probe)
            rows.append({"build_id": name, "argv": request["argv"], "environment": request["environment"],
                "source_hex": source.hex(), "source_after_hex": source.hex(),
                "process": {"pid": 8000 + index, "exit_code": 0, "elapsed_ns": 1,
                    "timed_out": False, "stdout_overflow": False, "stderr_overflow": False, "reaped": True},
                "stdout_hex": "", "stderr_hex": "", "probe_hex": probe.hex(), "directory_verified": True})
        self.build_record = {"record_type": "required_gate_idempotence_containment_task_probe_build_v0",
            "profile": request["profile"], "attempt_id": "b" * 32, "status": "completed",
            "evidence_origin": "recorded_compile_only", "request": request, "source_hex": source.hex(),
            "compiler_after": compiler, "sources_after": core_sources, "builds": rows,
            "failure": None, "cleanup_failures": [], "boundary": policy["boundary"]}
        (build / "policy.json").write_bytes(policy_bytes)
        self.build_report = {"record_type": "required_gate_idempotence_containment_task_probe_build_verification_v0",
            "profile": request["profile"], "status": "accepted_recorded_probe_build",
            "record": None, "policy": host.binding(policy_bytes), "probe": host.binding(probe),
            "build_count": 2, "build_record_verified": True, "recorded_compile_only": True,
            "evidence_origin": "recorded_compile_only", "sources": core_sources, **policy["boundary"]}
        self.save_packet()

    def save_packet(self):
        raw = host.canonical(self.build_record)
        (self.directory / "build/build.json").write_bytes(raw)
        self.build_sha = host.binding(raw)["sha256"]
        self.build_report["record"] = host.binding(raw)
        for name in ("report-1.json", "report-2.json"):
            (self.directory / name).write_bytes(host.canonical(self.build_report))

    def finish(self, **overrides):
        arguments = {"host_dir": str(self.directory / "host"), "expected_host_record_sha256": self.host_sha,
            "expected_source_commit": SOURCE_SHA, "accepted_profile_sha256": self.profile_sha,
            "build_dir": str(self.directory / "build"), "expected_build_record_sha256": self.build_sha,
            "report_1": str(self.directory / "report-1.json"), "report_2": str(self.directory / "report-2.json"),
            "build_exit_code": 0, "check_1_exit_code": 0, "check_2_exit_code": 0,
            "endpoint_out_dir": str(self.directory / "endpoint"), "endpoint_out_report": str(self.directory / "endpoint-report.json"),
            "reader": self.reader, "source_inputs": self.sources}
        arguments.update(overrides)
        return carrier.finish(**arguments)

    def test_real_profile_is_canonical_and_explicit(self):
        self.profile_patch.stop()
        self.assertEqual(host.canonical(json.loads(PRODUCTION_PROFILE)), PRODUCTION_PROFILE)
        self.assertEqual(host.binding(PRODUCTION_PROFILE)["sha256"], carrier.PROFILE_SHA256)

    def test_original_profile_remains_immutable(self):
        original = (ROOT / "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v0.json").read_bytes()
        self.assertEqual(len(original), 3721)
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         "6c9b6eab57c0a7f184e54e80644aec551ecc6a7ecc631e30cc603a8db87e65b7")
        old = json.loads(original)
        self.assertEqual(old["raw_equals"]["max_user_namespaces"], "58121\n")
        self.assertNotIn("current_run_readouts", old)

    def test_v1_changes_only_the_declared_quota_rule(self):
        old = json.loads((ROOT / "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v0.json").read_bytes())
        new = json.loads((ROOT / "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v1.json").read_bytes())
        self.assertEqual(set(new) - set(old), {"current_run_readouts"})
        self.assertEqual({k for k in old if old[k] != new[k]},
                         {"record_type", "profile_id", "raw_equals"})
        previous = old["raw_equals"].copy()
        previous.pop("max_user_namespaces")
        self.assertEqual(new["raw_equals"], previous)
        self.assertEqual(set(new["current_run_readouts"]), {"max_user_namespaces"})
        self.assertEqual(len(carrier.SOURCE_PATHS), 21)
        self.assertIn(carrier.PROFILE_PATH, carrier.SOURCE_PATHS)
        self.assertNotIn("docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v0.json",
                         carrier.SOURCE_PATHS)

    def test_v1_profile_remains_immutable(self):
        original = (ROOT / "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v1.json").read_bytes()
        self.assertEqual(len(original), 3946)
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         "1ccdbc9062813a7064ee6534cac9b9a44afd90ecaad301768ed3b43961f3de21")
        old = json.loads(original)
        self.assertEqual(old["context"]["uname"], AZURE_UNAME)
        self.assertNotIn("context_choices", old)

    def test_v2_changes_only_the_declared_whole_uname_rule(self):
        old = json.loads((ROOT / "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v1.json").read_bytes())
        new = json.loads(PRODUCTION_PROFILE)
        self.assertEqual(set(new) - set(old), {"context_choices"})
        self.assertEqual({k for k in old if old[k] != new[k]},
                         {"record_type", "profile_id", "context"})
        previous = old["context"].copy()
        previous.pop("uname")
        self.assertEqual(new["context"], previous)
        self.assertEqual(new["current_run_readouts"], old["current_run_readouts"])
        self.assertEqual(new["context_choices"], {"uname": {
            "required": True, "comparison": "exact_between_preparation_and_endpoint",
            "allowed": [AZURE_UNAME, AWS_UNAME],
            "scope": "compile_only_observation_not_kernel_equivalence"}})
        self.assertEqual(len(carrier.SOURCE_PATHS), 21)
        self.assertIn(carrier.PROFILE_PATH, carrier.SOURCE_PATHS)
        for version in (0, 1):
            self.assertNotIn("docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v"
                             + str(version) + ".json", carrier.SOURCE_PATHS)

    def test_previous_profile_digests_cannot_select_v2(self):
        self.profile_patch.stop()
        for version in (0, 1):
            with self.subTest(version=version):
                original = (ROOT / ("docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v"
                            + str(version) + ".json")).read_bytes()
                with self.assertRaisesRegex(host.SurveyError, "external_profile_selection"):
                    carrier.profile_bytes(hashlib.sha256(original).hexdigest(), original)
                with self.assertRaisesRegex(host.SurveyError, "profile_digest"):
                    carrier.profile_bytes(carrier.PROFILE_SHA256, original)

    def test_rehashed_uname_allowlist_is_not_external_authorization(self):
        self.profile_patch.stop()
        value = json.loads(PRODUCTION_PROFILE)
        value["context_choices"]["uname"]["allowed"].append(dict(AWS_UNAME, release="other-kernel"))
        raw = host.canonical(value)
        with self.assertRaisesRegex(host.SurveyError, "external_profile_selection"):
            carrier.profile_bytes(host.binding(raw)["sha256"], raw)
        with self.assertRaisesRegex(host.SurveyError, "profile_digest"):
            carrier.profile_bytes(carrier.PROFILE_SHA256, raw)

    def test_uname_rule_is_fixed_not_an_arbitrary_profile_predicate(self):
        changes = (
            ("required", False), ("required", 1),
            ("comparison", "record_only"), ("scope", "native_eligibility"),
            ("allowed", [AZURE_UNAME]), ("allowed", [AWS_UNAME]),
            ("allowed", [AZURE_UNAME, AWS_UNAME, dict(AWS_UNAME, release="other-kernel")]),
            ("allowed", [dict(AZURE_UNAME, version=AWS_UNAME["version"]), AWS_UNAME]),
            ("allowed", [AWS_UNAME, AZURE_UNAME]), ("allowed", {"release": ["azure", "aws"]}),
            ("extra_policy", True),
        )
        for key, replacement in changes:
            with self.subTest(field=key, replacement=replacement):
                value = copy.deepcopy(self.profile)
                value["context_choices"]["uname"][key] = replacement
                raw = host.canonical(value)
                digest = host.binding(raw)["sha256"]
                with patch.object(carrier, "PROFILE_SHA256", digest):
                    with self.assertRaisesRegex(host.SurveyError, "context_choice_rules"):
                        carrier.profile_bytes(digest, raw)

    def test_uname_rule_shape_cannot_be_rehashed(self):
        cases = []
        missing = copy.deepcopy(self.profile)
        missing.pop("context_choices")
        cases.append(missing)
        for replacement in (None, [], {}, {"uname": None}):
            value = copy.deepcopy(self.profile)
            value["context_choices"] = replacement
            cases.append(value)
        for field in ("required", "comparison", "allowed", "scope"):
            value = copy.deepcopy(self.profile)
            value["context_choices"]["uname"].pop(field)
            cases.append(value)
        value = copy.deepcopy(self.profile)
        value["context_choices"]["platform"] = copy.deepcopy(value["context_choices"]["uname"])
        cases.append(value)
        for name, value in enumerate(cases):
            with self.subTest(case=name):
                raw = host.canonical(value)
                digest = host.binding(raw)["sha256"]
                with patch.object(carrier, "PROFILE_SHA256", digest):
                    with self.assertRaisesRegex(host.SurveyError, "context_choice_rules"):
                        carrier.profile_bytes(digest, raw)

    def test_uname_rule_cannot_retain_a_conflicting_literal(self):
        value = copy.deepcopy(self.profile)
        value["context"]["uname"] = copy.deepcopy(AZURE_UNAME)
        raw = host.canonical(value)
        digest = host.binding(raw)["sha256"]
        with patch.object(carrier, "PROFILE_SHA256", digest):
            with self.assertRaisesRegex(host.SurveyError, "conflicting_context_rules"):
                carrier.profile_bytes(digest, raw)

    def test_each_complete_uname_is_preserved_as_scripted_observation(self):
        for index, uname in enumerate((AZURE_UNAME, AWS_UNAME)):
            with self.subTest(uname=uname):
                self.reader.context_overrides["uname"] = uname
                name = "host-uname-" + str(index)
                result = self.prepare(name=name)
                self.assertTrue(result["profile_matched"])
                self.assertEqual(result["status"], "matched_scripted_compile_only_host_profile")
                self.assertEqual(result["evidence_origin"], "scripted")
                record = json.loads((self.directory / name / "host.json").read_bytes())
                self.assertEqual(record["context"]["uname"], uname)
                self.assertEqual(result["namespace_birth_support"], "unknown")
                self.assertFalse(result["host_qualified"])
                self.assertFalse(result["native_execution_authorized"])
                self.assertFalse(result["b2_complete"])

    def test_crossed_or_unknown_uname_is_nonmatching_and_preserved(self):
        cases = (dict(AZURE_UNAME, version=AWS_UNAME["version"]),
                 dict(AWS_UNAME, version=AZURE_UNAME["version"]),
                 dict(AWS_UNAME, release="7.0.0-1019-aws"),
                 dict(AWS_UNAME, version=AWS_UNAME["version"] + " altered"),
                 dict(AWS_UNAME, sysname="FreeBSD"), dict(AWS_UNAME, machine="aarch64"))
        for index, uname in enumerate(cases):
            with self.subTest(uname=uname):
                self.reader.context_overrides["uname"] = uname
                name = "host-bad-uname-" + str(index)
                result = self.prepare(name=name)
                self.assertFalse(result["profile_matched"])
                self.assertEqual(result["mismatches"], ["context:uname"])
                self.assertEqual(result["status"], "preserved_nonmatching_compile_only_host")
                record = json.loads((self.directory / name / "host.json").read_bytes())
                self.assertEqual(record["context"]["uname"], uname)

    def test_malformed_uname_tuple_is_rejected_and_preserved(self):
        cases = [None, [], 7, dict(AWS_UNAME, nodename="extra")]
        for field in AWS_UNAME:
            missing = AWS_UNAME.copy()
            missing.pop(field)
            cases.append(missing)
            for replacement in (None, True, 7, [], "", "with\x00nul"):
                cases.append(dict(AWS_UNAME, **{field: replacement}))
        for index, uname in enumerate(cases):
            with self.subTest(uname=uname):
                self.reader.context_overrides["uname"] = uname
                name = "host-malformed-uname-" + str(index)
                with self.assertRaises(host.SurveyError):
                    self.prepare(name=name)
                record = json.loads((self.directory / name / "host.json").read_bytes())
                self.assertEqual(record["context"]["uname"], uname)

    def test_missing_uname_context_is_rejected_and_preserved(self):
        context = self.reader.context()
        context.pop("uname")
        with patch.object(self.reader, "context", return_value=context):
            with self.assertRaisesRegex(host.SurveyError, "survey_context_shape"):
                self.prepare()
        record = json.loads((self.directory / "host/host.json").read_bytes())
        self.assertNotIn("uname", record["context"])

    def test_quota_rule_is_fixed_not_an_arbitrary_profile_predicate(self):
        changes = (
            ("minimum", 0), ("minimum", True), ("maximum", 2147483648),
            ("required", False), ("format", "integer"),
            ("comparison", "record_only"), ("scope", "native_eligibility"),
        )
        for key, replacement in changes:
            with self.subTest(field=key, replacement=replacement):
                value = copy.deepcopy(self.profile)
                value["current_run_readouts"]["max_user_namespaces"][key] = replacement
                raw = host.canonical(value)
                digest = host.binding(raw)["sha256"]
                with patch.object(carrier, "PROFILE_SHA256", digest):
                    with self.assertRaisesRegex(host.SurveyError, "current_run_readout_rules"):
                        carrier.profile_bytes(digest, raw)
        value = copy.deepcopy(self.profile)
        value["current_run_readouts"]["apparmor_userns"] = copy.deepcopy(
            value["current_run_readouts"]["max_user_namespaces"])
        raw = host.canonical(value)
        digest = host.binding(raw)["sha256"]
        with patch.object(carrier, "PROFILE_SHA256", digest):
            with self.assertRaisesRegex(host.SurveyError, "current_run_readout_rules"):
                carrier.profile_bytes(digest, raw)

    def test_quota_rule_cannot_retain_a_conflicting_historical_literal(self):
        value = copy.deepcopy(self.profile)
        value["raw_equals"]["max_user_namespaces"] = "58109\n"
        raw = host.canonical(value)
        digest = host.binding(raw)["sha256"]
        with patch.object(carrier, "PROFILE_SHA256", digest):
            with self.assertRaisesRegex(host.SurveyError, "conflicting_readout_rules"):
                carrier.profile_bytes(digest, raw)

    def test_each_supported_quota_is_preserved_as_scripted_observation(self):
        for index, raw in enumerate((b"1\n", b"58121\n", b"58109\n", b"2147483647\n")):
            with self.subTest(raw=raw):
                self.reader.raw_overrides["max_user_namespaces"] = raw
                result = self.prepare(name="host-quota-" + str(index))
                self.assertEqual(result["status"], "matched_scripted_compile_only_host_profile")
                self.assertTrue(result["profile_matched"])
                record = json.loads((self.directory / ("host-quota-" + str(index)) / "host.json").read_bytes())
                self.assertEqual(bytes.fromhex(record["readouts"]["max_user_namespaces"]["hex"]), raw)
                self.assertEqual(result["namespace_birth_support"], "unknown")
                self.assertFalse(result["native_execution_authorized"])
                self.assertFalse(result["b2_complete"])

    def test_invalid_or_missing_quota_blocks_and_preserves(self):
        cases = (None, b"", b"0\n", b"-1\n", b"+58109\n", b"058109\n", b"58109",
                 b"58109\r\n", b" 58109\n", b"58109 \n", b"\t58109\n", b"58109\n\n",
                 b"58109\n58121\n", b"2147483648\n", b"9999999999999999999999999999\n",
                 b"true\n", b"5.8109e4\n", b"\xff\n", b"58109\x00\n")
        for index, raw in enumerate(cases):
            with self.subTest(raw=raw):
                self.reader.raw_overrides["max_user_namespaces"] = raw
                result = self.prepare(name="host-bad-quota-" + str(index))
                self.assertFalse(result["profile_matched"])
                self.assertEqual(result["mismatches"], ["readout:max_user_namespaces"])
                self.assertEqual(result["status"], "preserved_nonmatching_compile_only_host")
                self.assertTrue((self.directory / ("host-bad-quota-" + str(index)) / "host.json").is_file())

    def test_unreadable_quota_blocks_and_preserves(self):
        original = self.reader.readout
        for outcome in ("denied", "unreadable"):
            with self.subTest(outcome=outcome):
                def unavailable(name, path, maximum):
                    if name == "max_user_namespaces":
                        return {"path": path, "outcome": outcome, "errno": 13, "hex": None}
                    return original(name, path, maximum)
                with patch.object(self.reader, "readout", side_effect=unavailable):
                    result = self.prepare(name="host-" + outcome)
                self.assertEqual(result["mismatches"], ["readout:max_user_namespaces"])
                self.assertFalse(result["profile_matched"])
                self.assertTrue((self.directory / ("host-" + outcome) / "host.json").is_file())

    def test_prepare_scripted_match_never_claims_native(self):
        report = self.prepare()
        self.assertEqual(report["status"], "matched_scripted_compile_only_host_profile")
        self.assertEqual(report["evidence_origin"], "scripted")
        for key in ("host_qualified", "native_execution_ready", "native_execution_authorized", "b2_complete"):
            self.assertIs(report[key], False)
        self.assertEqual(report["namespace_birth_support"], "unknown")
        self.assertIsNone(report["metric_pass"])

    def test_bad_acknowledgement_precedes_output(self):
        with self.assertRaises(host.SurveyError):
            carrier.prepare(expected_source_commit=SOURCE_SHA, accepted_profile_sha256=self.profile_sha,
                acknowledgement="QUALIFY_CONTAINMENT_TASK_GUARD_ONLY", out_dir=str(self.directory/"host"),
                reader=self.reader, selected_profile=self.pbytes, source_inputs=self.sources)
        self.assertFalse((self.directory / "host").exists())

    def test_unaccepted_profile_precedes_reads(self):
        with patch.object(self.reader, "context", side_effect=AssertionError("must not read")):
            with self.assertRaises(host.SurveyError):
                carrier.prepare(expected_source_commit=SOURCE_SHA, accepted_profile_sha256="0"*64,
                    acknowledgement=carrier.ACK, out_dir=str(self.directory/"host"),
                    reader=self.reader, selected_profile=self.pbytes, source_inputs=self.sources)

    def test_native_mode_cannot_accept_scripted_sources(self):
        with patch.object(carrier, "NativeReader", side_effect=AssertionError("must not construct")):
            with self.assertRaises(host.SurveyError):
                carrier.prepare(expected_source_commit=SOURCE_SHA, accepted_profile_sha256=self.profile_sha,
                    acknowledgement=carrier.ACK, out_dir=str(self.directory/"host"), source_inputs=self.sources)

    def test_missing_jsonschema_blocks_and_preserves(self):
        self.reader.dependency_overrides["jsonschema"] = {"location_available": False, "origin": None}
        result = self.prepare()
        self.assertFalse(result["profile_matched"])
        self.assertIn("dependency:jsonschema", result["mismatches"])
        self.assertTrue((self.directory / "host/host.json").is_file())

    def test_optional_referencing_missing_is_recorded(self):
        self.assertTrue(self.prepare()["profile_matched"])

    def test_image_drift_preserved_as_nonmatching(self):
        self.reader.github_overrides["ImageVersion"] = "different"
        result = self.prepare()
        self.assertIn("github:ImageVersion", result["mismatches"])
        self.assertEqual(result["status"], "preserved_nonmatching_compile_only_host")

    def test_compiler_identity_drift_prevents_matching(self):
        self.reader.candidate_overrides["compiler"] = {"canonical_path": "/usr/bin/another-compiler"}
        self.assertIn("candidate:compiler", self.prepare()["mismatches"])

    def test_stat_boolean_aliases_are_rejected(self):
        for field in ("uid", "gid", "nlink"):
            with self.subTest(field=field):
                stat_value = copy.deepcopy(self.profile["tool_stat"])
                stat_value[field] = True if field == "nlink" else False
                self.reader.candidate_overrides["compiler"] = {"stat": stat_value}
                with self.assertRaises(host.SurveyError):
                    self.prepare(name="host-" + field)
                self.assertTrue((self.directory / ("host-" + field) / "host.json").exists())

    def test_apparmor_policy_change_is_not_normalized(self):
        self.reader.raw_overrides["apparmor_userns"] = b"0\n"
        self.assertIn("readout:apparmor_userns", self.prepare()["mismatches"])

    def test_current_python_mismatch(self):
        self.reader.context_overrides["current_python_path"] = "/different/python"
        self.assertIn("current_python", self.prepare()["mismatches"])

    def test_new_boot_is_observed_not_copied_from_historical_survey(self):
        result = self.prepare()
        self.assertTrue(result["profile_matched"])
        record = json.loads((self.directory / "host/host.json").read_bytes())
        self.assertEqual(bytes.fromhex(record["readouts"]["boot_id"]["hex"]),
                         b"11111111-1111-1111-1111-111111111111\n")

    def test_create_only_output(self):
        (self.directory / "host").mkdir()
        (self.directory / "host/keep").write_bytes(b"original")
        with self.assertRaises(FileExistsError):
            self.prepare()
        self.assertEqual((self.directory / "host/keep").read_bytes(), b"original")

    def test_directory_substitution_cannot_redirect_writes(self):
        original = host.write_at
        swapped = False
        def replacement(fd, name, raw):
            nonlocal swapped
            if not swapped:
                swapped = True
                (self.directory / "host").rename(self.directory / "owned")
                (self.directory / "host").mkdir()
            return original(fd, name, raw)
        with patch.object(host, "write_at", side_effect=replacement):
            with self.assertRaises(host.SurveyError):
                self.prepare()
        self.assertEqual(list((self.directory / "host").iterdir()), [])
        self.assertTrue((self.directory / "owned/profile.json").is_file())

    def test_host_member_change_during_validation_is_rejected(self):
        result = self.prepare()
        original = carrier.validate_host
        def change(*args, **kwargs):
            report = original(*args, **kwargs)
            (self.directory / "host/compiler.elf").write_bytes(COMPILER_BYTES + b"x")
            return report
        with patch.object(carrier, "validate_host", side_effect=change):
            with self.assertRaises(host.SurveyError):
                carrier.read_host(str(self.directory/"host"),
                    expected_record_sha256=result["record"]["sha256"], expected_source_commit=SOURCE_SHA,
                    accepted_profile_sha256=self.profile_sha, source_inputs=self.sources)

    def test_duplicate_host_json_key_is_rejected(self):
        result = self.prepare()
        p = self.directory / "host/host.json"
        raw = p.read_bytes()
        raw = b'{"record_type":"duplicate",' + raw[1:]
        p.write_bytes(raw)
        with self.assertRaises(host.SurveyError):
            carrier.read_host(str(p.parent), expected_record_sha256=host.binding(raw)["sha256"],
                expected_source_commit=SOURCE_SHA, accepted_profile_sha256=self.profile_sha, source_inputs=self.sources)

    def test_authored_packet_join_is_labelled_scripted(self):
        self.make_packet()
        report = self.finish()
        self.assertEqual(report["status"], "verified_scripted_compile_only_packet")
        self.assertTrue(report["retained_build_files_verified"])
        self.assertTrue((self.directory / "endpoint/host.json").is_file())

    def test_nonzero_builder_exit_cannot_be_erased_by_reports(self):
        self.make_packet()
        with self.assertRaises(host.SurveyError):
            self.finish(build_exit_code=1)
        self.assertFalse((self.directory / "endpoint").exists())

    def test_either_checker_failure_blocks(self):
        for name in ("check_1_exit_code", "check_2_exit_code"):
            with self.subTest(name=name):
                if not (self.directory / "host").exists():
                    self.make_packet()
                with self.assertRaises(host.SurveyError):
                    self.finish(**{name: 1})

    def test_self_consistent_different_compiler_is_rejected(self):
        self.make_packet()
        different = dict(self.build_record["request"]["compiler"], path="/usr/bin/other")
        self.build_record["request"]["compiler"] = different
        self.build_record["compiler_after"] = different
        self.save_packet()
        with self.assertRaisesRegex(host.SurveyError, "external_compiler_selection"):
            self.finish()

    def test_scripted_core_build_report_cannot_be_promoted(self):
        self.make_packet()
        self.build_report["status"] = "accepted_scripted_probe_build"
        self.build_report["recorded_compile_only"] = False
        self.save_packet()
        with self.assertRaises(host.SurveyError):
            self.finish()

    def test_changed_retained_probe_is_rejected(self):
        self.make_packet()
        (self.directory / "build/build-2/probe.elf").write_bytes(b"different")
        with self.assertRaisesRegex(host.SurveyError, "retained_probe_bytes"):
            self.finish()

    def test_changed_retained_source_is_rejected(self):
        self.make_packet()
        (self.directory / "build/build-1/probe.c").write_bytes(b"different")
        with self.assertRaisesRegex(host.SurveyError, "retained_source_bytes"):
            self.finish()

    def test_wrong_retained_policy_is_rejected(self):
        self.make_packet()
        (self.directory / "build/policy.json").write_bytes(host.canonical({"other": True}))
        with self.assertRaisesRegex(host.SurveyError, "policy_digest"):
            self.finish()

    def test_missing_retained_member_is_rejected(self):
        self.make_packet()
        (self.directory / "build/build-1/probe.elf").unlink()
        with self.assertRaisesRegex(host.SurveyError, "subroster"):
            self.finish()

    def test_reports_must_be_byte_identical(self):
        self.make_packet()
        (self.directory / "report-2.json").write_bytes(b"other")
        with self.assertRaisesRegex(host.SurveyError, "checker_reports_differ"):
            self.finish()

    def test_boolean_build_count_is_rejected(self):
        self.make_packet()
        self.build_report["build_count"] = True
        self.save_packet()
        with self.assertRaisesRegex(host.SurveyError, "recorded_checker_acceptance"):
            self.finish()

    def test_late_extra_top_member_is_rejected(self):
        self.make_packet()
        original = host.read_file
        def extra(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if path == str(self.directory / "report-1.json"):
                (self.directory / "build/extra").write_bytes(b"x")
            return raw
        with patch.object(host, "read_file", side_effect=extra):
            with self.assertRaisesRegex(host.SurveyError, "build_roster_changed"):
                self.finish()

    def test_late_extra_subdirectory_member_is_rejected(self):
        self.make_packet()
        original = host.read_file
        def extra(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if path == str(self.directory / "report-1.json"):
                (self.directory / "build/build-1/extra").write_bytes(b"x")
            return raw
        with patch.object(host, "read_file", side_effect=extra):
            with self.assertRaisesRegex(host.SurveyError, "build_subroster_changed"):
                self.finish()

    def test_same_bytes_in_replaced_subdirectory_are_rejected(self):
        self.make_packet()
        original = host.read_file
        def replace(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if path == str(self.directory / "report-1.json"):
                current = self.directory / "build/build-1"
                current.rename(self.directory / "moved")
                current.mkdir()
                for name in ("probe.c", "probe.elf"):
                    (current/name).write_bytes((self.directory/"moved"/name).read_bytes())
            return raw
        with patch.object(host, "read_file", side_effect=replace):
            with self.assertRaisesRegex(host.SurveyError, "build_directory_replaced"):
                self.finish()

    def test_endpoint_security_drift_is_preserved(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.raw_overrides["apparmor_userns"] = b"0\n"
        with self.assertRaisesRegex(host.SurveyError, "endpoint_profile_not_matched"):
            self.finish(reader=after)
        self.assertTrue((self.directory / "endpoint/host.json").is_file())
        report = json.loads((self.directory / "endpoint-report.json").read_bytes())
        self.assertIn("readout:apparmor_userns", report["mismatches"])

    def test_different_valid_quota_endpoints_cannot_join(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.raw_overrides["max_user_namespaces"] = b"58109\n"
        with self.assertRaisesRegex(host.SurveyError,
                "current_run_readout_changed_since_preparation:max_user_namespaces"):
            self.finish(reader=after)
        endpoint = json.loads((self.directory / "endpoint/host.json").read_bytes())
        self.assertEqual(bytes.fromhex(endpoint["readouts"]["max_user_namespaces"]["hex"]), b"58109\n")
        report = json.loads((self.directory / "endpoint-report.json").read_bytes())
        self.assertTrue(report["profile_matched"])
        self.assertEqual(report["status"], "matched_scripted_compile_only_host_profile")

    def test_matching_new_quota_endpoints_remain_scripted(self):
        self.reader.raw_overrides["max_user_namespaces"] = b"58109\n"
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.raw_overrides["max_user_namespaces"] = b"58109\n"
        result = self.finish(reader=after)
        self.assertEqual(result["status"], "verified_scripted_compile_only_packet")
        self.assertEqual(result["namespace_birth_support"], "unknown")
        self.assertFalse(result["native_qualification_performed"])
        self.assertFalse(result["b2_complete"])

    def test_different_accepted_uname_endpoints_cannot_join(self):
        base = self.directory
        for index, (before_uname, after_uname) in enumerate(
                ((AZURE_UNAME, AWS_UNAME), (AWS_UNAME, AZURE_UNAME))):
            with self.subTest(before=before_uname, after=after_uname):
                self.directory = base / ("switch-" + str(index))
                self.directory.mkdir()
                self.reader.context_overrides["uname"] = before_uname
                self.make_packet()
                after = ScriptedReader(self.profile)
                after.context_overrides["uname"] = after_uname
                with self.assertRaisesRegex(host.SurveyError,
                        "context_choice_changed_since_preparation:uname"):
                    self.finish(reader=after)
                endpoint = json.loads((self.directory / "endpoint/host.json").read_bytes())
                self.assertEqual(endpoint["context"]["uname"], after_uname)
                prepared = json.loads((self.directory / "host/host.json").read_bytes())
                self.assertEqual(prepared["context"]["uname"], before_uname)
                report = json.loads((self.directory / "endpoint-report.json").read_bytes())
                self.assertTrue(report["profile_matched"])
                self.assertEqual(report["status"], "matched_scripted_compile_only_host_profile")

    def test_matching_aws_uname_and_quota_endpoints_remain_scripted(self):
        self.reader.context_overrides["uname"] = AWS_UNAME
        self.reader.raw_overrides["max_user_namespaces"] = b"55554\n"
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.context_overrides["uname"] = AWS_UNAME
        after.raw_overrides["max_user_namespaces"] = b"55554\n"
        result = self.finish(reader=after)
        self.assertEqual(result["status"], "verified_scripted_compile_only_packet")
        self.assertTrue(result["fresh_context_endpoints_match"])
        for location in ("host", "endpoint"):
            record = json.loads((self.directory / location / "host.json").read_bytes())
            self.assertEqual(record["context"]["uname"], AWS_UNAME)
            self.assertEqual(bytes.fromhex(record["readouts"]["max_user_namespaces"]["hex"]), b"55554\n")
            self.assertEqual(record["evidence_origin"], "scripted")
        self.assertEqual(result["namespace_birth_support"], "unknown")
        self.assertFalse(result["host_qualified"])
        self.assertFalse(result["native_execution_authorized"])
        self.assertFalse(result["native_qualification_performed"])
        self.assertFalse(result["b2_complete"])

    def test_missing_or_invalid_quota_endpoint_prevents_receipt(self):
        self.make_packet()
        for index, raw in enumerate((None, b"0\n", b"2147483648\n")):
            with self.subTest(raw=raw):
                after = ScriptedReader(self.profile)
                after.raw_overrides["max_user_namespaces"] = raw
                endpoint = self.directory / ("endpoint-bad-quota-" + str(index))
                report_path = self.directory / ("endpoint-bad-quota-report-" + str(index) + ".json")
                with self.assertRaisesRegex(host.SurveyError, "endpoint_profile_not_matched"):
                    self.finish(reader=after, endpoint_out_dir=str(endpoint),
                                endpoint_out_report=str(report_path))
                report = json.loads(report_path.read_bytes())
                self.assertEqual(report["mismatches"], ["readout:max_user_namespaces"])
                self.assertTrue((endpoint / "host.json").is_file())

    def test_new_endpoint_boot_cannot_replace_prepared_boot(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.raw_overrides["boot_id"] = b"22222222-2222-2222-2222-222222222222\n"
        with self.assertRaisesRegex(host.SurveyError, "boot_changed_since_preparation"):
            self.finish(reader=after)
        self.assertTrue((self.directory / "endpoint/host.json").is_file())

    def test_new_endpoint_namespace_cannot_replace_prepared_namespace(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.namespace_overrides["mnt"] = {"outcome": "read", "errno": None, "value": "mnt:[99999]"}
        with self.assertRaisesRegex(host.SurveyError, "namespaces_changed_since_preparation"):
            self.finish(reader=after)

    def test_endpoint_pid_may_change(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.context_overrides.update({"pid": 7002, "threads": [7002]})
        self.assertTrue(self.finish(reader=after)["fresh_context_endpoints_match"])

    def test_different_github_occurrence_is_rejected(self):
        self.make_packet()
        after = ScriptedReader(self.profile)
        after.github_overrides["GITHUB_RUN_ID"] = "778"
        with self.assertRaisesRegex(host.SurveyError, "github_occurrence_changed"):
            self.finish(reader=after)

    def test_endpoint_cannot_be_written_inside_build(self):
        self.make_packet()
        with self.assertRaisesRegex(host.SurveyError, "endpoint_outside_inputs"):
            self.finish(endpoint_out_dir=str(self.directory / "build/endpoint"))

    def test_helpers_have_no_execution_api(self):
        import ast
        tree = ast.parse((ROOT / carrier.HELPER_PATH).read_text())
        forbidden = {"subprocess", "ctypes", "socket"}
        imports = {n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)}
        self.assertFalse(imports & forbidden)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(node.func.attr, ("system", "fork", "execv", "execve", "posix_spawn"))


if __name__ == "__main__":
    unittest.main()
