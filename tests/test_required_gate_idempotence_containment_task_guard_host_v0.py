#!/usr/bin/env python3
"""Scripted host-survey regressions. No compiler, probe or host survey is run."""
from __future__ import annotations

import copy
import contextlib
import errno
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_required_gate_idempotence_containment_task_guard_host_v0 as check
import observe_required_gate_idempotence_containment_task_guard_host_v0 as observe

COMMIT = "a" * 40
SOURCE_BYTES = {name: ("scripted source: " + name + "\n").encode("ascii")
                for name in check.SOURCE_PATHS}


def elf_data(mark):
    # Header-shaped bytes are retained as test data. They are never executed.
    data = bytearray(128)
    data[:7] = b"\x7fELF\x02\x01\x01"
    data[18:20] = b"\x3e\x00"
    data[64:64 + len(mark)] = mark
    return bytes(data)


class ScriptedReader:
    def __init__(self):
        self.python = elf_data(b"scripted python")
        self.compiler = elf_data(b"scripted compiler")
        self.context_value = {
            "platform": "linux", "uname": {"sysname": "Linux", "release": "6.8.scripted",
                "version": "scripted kernel observation", "machine": "x86_64"},
            "byteorder": "little", "pointer_bytes": 8, "page_size": 4096,
            "python_version": [3, 12, 3], "pid": 41001,
            "uid": 1001, "euid": 1001, "gid": 1001, "egid": 1001,
            "sigchld_default": True, "fds_valid": [True, True, True], "threads": [41001],
            "current_python_path": "/usr/bin/python3.12",
            "current_python_binding": check.binding(self.python),
        }
        self.github_value = {name: "" for name in check.GITHUB_FIELDS}
        self.github_value.update({
            "GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": "HKati/pulse-release-gates-0.1",
            "GITHUB_REPOSITORY_ID": "1061766508", "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": COMMIT, "GITHUB_WORKFLOW_SHA": COMMIT,
            "GITHUB_WORKFLOW_REF": "HKati/pulse-release-gates-0.1/" + check.WORKFLOW + "@refs/heads/main",
            "GITHUB_WORKFLOW": check.WORKFLOW_NAME, "GITHUB_RUN_ID": "1234567",
            "GITHUB_RUN_NUMBER": "42", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_ACTOR": "HKati",
            "GITHUB_TRIGGERING_ACTOR": "HKati", "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64",
            "ImageOS": "ubuntu24", "ImageVersion": "20261122.scripted",
        })
        self.readout_bytes = {name: b"1\n" for name, _path, _limit, _required in check.READ_SPECS}
        self.readout_bytes.update({
            "status": b"Name:\tpython3\nPid:\t41001\nUid:\t1001\t1001\t1001\t1001\n"
                      b"Gid:\t1001\t1001\t1001\t1001\nThreads:\t1\nCapEff:\t0000000000000000\n"
                      b"CapPrm:\t0000000000000000\nCapInh:\t0000000000000000\n"
                      b"NoNewPrivs:\t0\nSeccomp:\t0\nSeccomp_filters:\t0\n",
            "children": b"", "lsm_label": b"unconfined\n", "cgroup": b"0::/scripted\n",
            "boot_id": b"12345678-1234-5678-abcd-123456789abc\n",
            "os_release": b'ID=ubuntu\nVERSION_ID="24.04"\n', "active_lsms": b"capability,apparmor\n",
        })
        self.readout_errors = {}
        self.namespace_errors = {}
        self.candidate_errors = {}

    def context(self):
        return copy.deepcopy(self.context_value)

    def github(self):
        return dict(self.github_value)

    def readout(self, name, requested, _maximum):
        if name in self.readout_errors:
            outcome, number = self.readout_errors[name]
            return {"path": requested, "outcome": outcome, "errno": number, "hex": None}
        return {"path": requested, "outcome": "read", "errno": None,
                "hex": self.readout_bytes[name].hex()}

    def namespaces(self):
        result = {}
        for index, name in enumerate(check.NAMESPACES):
            prefix = {"pid_for_children": "pid", "time_for_children": "time"}.get(name, name)
            if name in self.namespace_errors:
                outcome, number = self.namespace_errors[name]
                result[name] = {"outcome": outcome, "value": None, "errno": number}
            else:
                result[name] = {"outcome": "read", "value": prefix + ":[" + str(4000000001 + index) + "]",
                                "errno": None}
        return result

    def candidate(self, name):
        requested, filename = check.CANDIDATES[name]
        row = {"requested_path": requested,
               "canonical_path": "/usr/bin/python3.12" if name == "python" else "/usr/bin/x86_64-linux-gnu-gcc-13",
               "outcome": "read", "errno": None, "file": filename, "binding": None, "stat": None}
        if name in self.candidate_errors:
            row["outcome"], row["errno"] = self.candidate_errors[name]
            return row, None
        raw = self.python if name == "python" else self.compiler
        row["binding"] = check.binding(raw)
        row["stat"] = {"mode": stat.S_IFREG | 0o755, "uid": 0, "gid": 0, "nlink": 1}
        return row, raw


def record_and_binaries(reader=None, source_inputs=SOURCE_BYTES):
    reader = reader or ScriptedReader()
    context = reader.context()
    candidates, binaries = {}, {}
    for name in check.CANDIDATES:
        row, data = reader.candidate(name)
        candidates[name] = row
        if data is not None:
            binaries[row["file"]] = data
    return {
        "record_type": check.RECORD_TYPE, "profile": check.PROFILE,
        "evidence_origin": "scripted", "source_commit": COMMIT, "acknowledgement": check.ACK,
        "context": context, "github": reader.github(), "namespaces": reader.namespaces(),
        "readouts": {name: reader.readout(name, path.format(pid=context["pid"]), limit)
                     for name, path, limit, _required in check.READ_SPECS},
        "candidates": candidates, "sources": check.source_inventory(source_inputs),
        "boundary": dict(check.BOUNDARY),
    }, binaries


class HostSurveyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="pulse-host-survey-test-")
        self.directory = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)

    def verify(self, record=None, binaries=None, source_inputs=SOURCE_BYTES):
        if record is None:
            record, defaults = record_and_binaries(source_inputs=source_inputs)
            binaries = defaults if binaries is None else binaries
        raw = check.canonical(record)
        return check.verify_record(raw, binaries, expected_record_sha256=check.binding(raw)["sha256"],
                                   expected_source_commit=COMMIT, source_inputs=source_inputs)

    def make_bundle(self, *, reader=None, source_inputs=SOURCE_BYTES):
        target = self.directory / "bundle"
        report = observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                                 out_dir=str(target), reader=reader or ScriptedReader(),
                                 source_inputs=source_inputs)
        return target, report

    def verify_bundle(self, target, source_inputs=SOURCE_BYTES):
        raw = (target / "host-survey.json").read_bytes()
        return check.verify_bundle(str(target), expected_record_sha256=check.binding(raw)["sha256"],
                                   expected_source_commit=COMMIT, source_inputs=source_inputs)

    @contextlib.contextmanager
    def virtual_apparmor_attribute(self, raw=b"Y\n", advertised_size=None):
        """Redirect the one fixed sysfs path to temporary data; never read sysfs."""
        virtual_parent = self.directory / "virtual-attribute"
        virtual_parent.mkdir()
        candidate = virtual_parent / "enabled"
        candidate.write_bytes(raw)
        size = [4096] if advertised_size is None else advertised_size
        original_parent, original_fstat, original_stat = check.open_parent, os.fstat, os.stat
        virtual_path = "/sys/module/apparmor/parameters/enabled"

        def redirect_parent(path):
            value = os.fspath(path)
            self.assertIn(value, (virtual_path, str(Path(virtual_path).parent)))
            return original_parent(str(candidate if value == virtual_path else virtual_parent))

        def advertised(info):
            if not stat.S_ISREG(info.st_mode):
                return info
            names = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
                     "st_size", "st_mtime_ns", "st_ctime_ns")
            values = {name: getattr(info, name) for name in names}
            values["st_size"] = size[0]
            return SimpleNamespace(**values)

        def fake_fstat(descriptor):
            return advertised(original_fstat(descriptor))

        def fake_stat(*args, **kwargs):
            return advertised(original_stat(*args, **kwargs))

        with mock.patch.object(check, "open_parent", side_effect=redirect_parent), \
             mock.patch.object(os, "fstat", side_effect=fake_fstat), \
             mock.patch.object(os, "stat", side_effect=fake_stat):
            yield candidate

    def read_virtual_apparmor(self):
        return observe.NativeReader().readout("apparmor_enabled",
            "/sys/module/apparmor/parameters/enabled", 128)

    def test_complete_scripted_observation_preserves_unknown_native_support(self):
        report = self.verify()
        self.assertEqual(report["status"], "accepted_scripted_host_survey")
        self.assertTrue(report["read_only_observation_complete"])
        self.assertTrue(report["recorded_read_only_preconditions_satisfied"])
        self.assertEqual(report["namespace_birth_support"], "unknown")
        for name in ("host_qualified", "native_execution_ready", "execution_authorized",
                     "independently_accepted_toolchain", "compiler_invoked", "probe_executed",
                     "native_qualification_performed", "b2_complete"):
            self.assertIs(report[name], False)
        self.assertIsNone(report["metric_pass"])
        self.assertEqual(report["authority_effect"], "none")

    def test_recorded_fixture_status_does_not_authenticate_physical_observation(self):
        record, binaries = record_and_binaries()
        record["evidence_origin"] = "recorded_read_only_host"
        report = self.verify(record, binaries)
        self.assertEqual(report["status"], "accepted_recorded_host_survey")
        self.assertIs(report["physical_observation_authenticated"], False)
        self.assertIs(report["github_identity_authenticated"], False)

    def test_optional_unreadable_controls_do_not_mean_permissive_namespace_policy(self):
        reader = ScriptedReader()
        for name, _path, _limit, required in check.READ_SPECS:
            if not required:
                reader.readout_errors[name] = ("denied", errno.EACCES)
        record, binaries = record_and_binaries(reader)
        report = self.verify(record, binaries)
        self.assertTrue(report["read_only_observation_complete"])
        self.assertEqual(report["namespace_birth_support"], "unknown")
        self.assertFalse(report["host_qualified"])

    def test_missing_required_raw_observation_is_preserved_incomplete(self):
        for name in ("status", "children", "lsm_label", "boot_id"):
            with self.subTest(name=name):
                reader = ScriptedReader()
                reader.readout_errors[name] = ("missing", errno.ENOENT)
                record, binaries = record_and_binaries(reader)
                report = self.verify(record, binaries)
                self.assertEqual(report["status"], "preserved_incomplete_scripted_host_survey")
                self.assertIn(name, report["missing_required_observations"])
                self.assertIsNone(report["recorded_read_only_preconditions_satisfied"])

    def test_missing_compiler_is_an_incomplete_original_prefix(self):
        reader = ScriptedReader()
        reader.candidate_errors["compiler"] = ("missing", errno.ENOENT)
        target, report = self.make_bundle(reader=reader)
        self.assertEqual(set(p.name for p in target.iterdir()), {"host-survey.json", "python.elf"})
        self.assertEqual(report["status"], "preserved_incomplete_scripted_host_survey")
        self.assertIn("candidate:compiler", report["missing_required_observations"])
        self.assertEqual(report, self.verify_bundle(target))

    def test_missing_observer_python_or_threads_is_incomplete(self):
        for name in ("current_python_path", "current_python_binding", "threads"):
            with self.subTest(name=name):
                reader = ScriptedReader()
                reader.context_value[name] = None
                record, binaries = record_and_binaries(reader)
                self.assertFalse(self.verify(record, binaries)["read_only_observation_complete"])

    def test_unknown_github_context_is_incomplete_not_authenticated(self):
        for name, bad in (("GITHUB_ACTOR", "another-user"), ("GITHUB_RUN_ATTEMPT", "2"),
                          ("GITHUB_SHA", "b" * 40), ("GITHUB_REF", "refs/heads/other"),
                          ("ImageOS", "ubuntu22"), ("ImageVersion", "")):
            with self.subTest(name=name):
                reader = ScriptedReader()
                reader.github_value[name] = bad
                record, binaries = record_and_binaries(reader)
                report = self.verify(record, binaries)
                self.assertFalse(report["read_only_observation_complete"])
                self.assertFalse(report["recorded_github_context_consistent"])

    def test_unsafe_read_only_preconditions_are_false_without_reclassifying_capture(self):
        changes = (("uid", 0), ("page_size", 65536), ("fds_valid", [False, True, True]),
                   ("sigchld_default", False), ("threads", [41001, 41002]),
                   ("current_python_path", "/usr/bin/other-python"))
        for field, bad in changes:
            with self.subTest(field=field):
                reader = ScriptedReader()
                reader.context_value[field] = bad
                if field == "uid":
                    reader.context_value["euid"] = 0
                    reader.readout_bytes["status"] = reader.readout_bytes["status"].replace(
                        b"Uid:\t1001\t1001\t1001\t1001", b"Uid:\t0\t0\t0\t0")
                record, binaries = record_and_binaries(reader)
                report = self.verify(record, binaries)
                self.assertTrue(report["read_only_observation_complete"])
                self.assertFalse(report["recorded_read_only_preconditions_satisfied"])
                self.assertFalse(report["native_execution_ready"])

    def test_preexisting_children_and_capabilities_are_false_preconditions(self):
        for name in ("children", "capabilities"):
            with self.subTest(name=name):
                reader = ScriptedReader()
                if name == "children":
                    reader.readout_bytes["children"] = b"41002 41003\n"
                else:
                    reader.readout_bytes["status"] = reader.readout_bytes["status"].replace(
                        b"CapEff:\t0000000000000000", b"CapEff:\t0000000000000001")
                record, binaries = record_and_binaries(reader)
                self.assertFalse(self.verify(record, binaries)["recorded_read_only_preconditions_satisfied"])

    def test_status_pid_and_uid_must_agree_with_context(self):
        for before, after in ((b"Pid:\t41001", b"Pid:\t41002"),
                              (b"Uid:\t1001", b"Uid:\t1002")):
            with self.subTest(before=before):
                reader = ScriptedReader()
                reader.readout_bytes["status"] = reader.readout_bytes["status"].replace(before, after)
                record, binaries = record_and_binaries(reader)
                with self.assertRaises(check.SurveyError):
                    self.verify(record, binaries)

    def test_duplicate_status_fields_and_malformed_boot_id_are_rejected(self):
        for name, raw in (("status", ScriptedReader().readout_bytes["status"] + b"Pid:\t41001\n"),
                          ("boot_id", b"not-a-boot-identity\n"), ("children", b"-1\n")):
            with self.subTest(name=name):
                reader = ScriptedReader()
                reader.readout_bytes[name] = raw
                record, binaries = record_and_binaries(reader)
                with self.assertRaises(check.SurveyError):
                    self.verify(record, binaries)

    def test_source_digest_and_external_commit_are_required(self):
        record, binaries = record_and_binaries()
        raw = check.canonical(record)
        for args in ({"expected_record_sha256": "0" * 64, "expected_source_commit": COMMIT},
                     {"expected_record_sha256": check.binding(raw)["sha256"], "expected_source_commit": "b" * 40}):
            with self.subTest(args=args), self.assertRaises(check.SurveyError):
                check.verify_record(raw, binaries, source_inputs=SOURCE_BYTES, **args)
        record["sources"][0]["sha256"] = "0" * 64
        with self.assertRaises(check.SurveyError):
            self.verify(record, binaries)

    def test_source_roster_cannot_omit_or_add_a_carrier(self):
        record, binaries = record_and_binaries()
        for altered in (record["sources"][:-1], record["sources"] + [record["sources"][0]]):
            with self.subTest(size=len(altered)):
                changed = copy.deepcopy(record)
                changed["sources"] = altered
                with self.assertRaises(check.SurveyError):
                    self.verify(changed, binaries)

    def test_duplicate_json_keys_floats_and_nonfinite_values_are_rejected(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":1.0}', b'{"x":NaN}', b'{"x":Infinity}',
                    b'{"x":1} trailing', b'\xff', b''):
            with self.subTest(raw=raw), self.assertRaises(check.SurveyError):
                check.parse(raw)

    def test_bool_as_integer_and_extra_environment_fields_are_rejected(self):
        record, binaries = record_and_binaries()
        changes = (("context", "pid", True), ("context", "uid", False),
                   ("github", "GITHUB_RUN_ID", 12345), ("github", "GITHUB_TOKEN", "unretained-test-token"))
        for section, key, bad in changes:
            with self.subTest(section=section, key=key):
                altered = copy.deepcopy(record)
                altered[section][key] = bad
                with self.assertRaises(check.SurveyError):
                    self.verify(altered, binaries)

    def test_native_or_authority_promotion_flags_are_rejected(self):
        record, binaries = record_and_binaries()
        for key, bad in (("native_execution_ready", True), ("b2_complete", True),
                         ("metric_pass", True), ("authority_effect", "allow"),
                         ("namespace_birth_support", "supported"), ("host_qualified", 0)):
            with self.subTest(key=key):
                altered = copy.deepcopy(record)
                altered["boundary"][key] = bad
                with self.assertRaises(check.SurveyError):
                    self.verify(altered, binaries)

    def test_namespace_targets_are_bound_to_the_named_namespace_kind(self):
        record, binaries = record_and_binaries()
        for target in ("net:[4000000001]", "user:[0]", "user:[1]\nextra", "user:[-1]"):
            with self.subTest(target=target):
                altered = copy.deepcopy(record)
                altered["namespaces"]["user"]["value"] = target
                with self.assertRaises(check.SurveyError):
                    self.verify(altered, binaries)

    def test_missing_required_namespace_is_incomplete_but_optional_time_may_be_absent(self):
        for name, complete in (("user", False), ("pid", False), ("time", True), ("time_for_children", True)):
            with self.subTest(name=name):
                reader = ScriptedReader()
                reader.namespace_errors[name] = ("missing", errno.ENOENT)
                record, binaries = record_and_binaries(reader)
                self.assertEqual(self.verify(record, binaries)["read_only_observation_complete"], complete)

    def test_readout_path_hex_extent_and_error_shapes_are_rejected(self):
        record, binaries = record_and_binaries()
        cases = ({"path": "/proc/1/status"}, {"hex": "GG"}, {"hex": "0"},
                 {"hex": "00" * 65537}, {"outcome": "denied", "errno": 13, "hex": "00"})
        for changes in cases:
            with self.subTest(changes=list(changes)):
                altered = copy.deepcopy(record)
                altered["readouts"]["status"].update(changes)
                with self.assertRaises(check.SurveyError):
                    self.verify(altered, binaries)

    def test_candidate_bytes_and_flat_roster_are_exact(self):
        record, binaries = record_and_binaries()
        cases = ({**binaries, "compiler.elf": elf_data(b"modified compiler")},
                 {"python.elf": binaries["python.elf"]}, {**binaries, "extra.elf": b"unrequested"})
        for altered in cases:
            with self.subTest(members=list(altered)), self.assertRaises(check.SurveyError):
                self.verify(record, altered)

    def test_non_elf_or_nonexecutable_candidate_never_becomes_accepted_toolchain(self):
        record, binaries = record_and_binaries()
        for changed in ("bytes", "mode", "nlink", "setuid"):
            with self.subTest(changed=changed):
                item = copy.deepcopy(record)
                data = dict(binaries)
                if changed == "bytes":
                    data["compiler.elf"] = b"recorded data, not an ELF"
                    item["candidates"]["compiler"]["binding"] = check.binding(data["compiler.elf"])
                elif changed == "nlink":
                    item["candidates"]["compiler"]["stat"]["nlink"] = 2
                else:
                    item["candidates"]["compiler"]["stat"]["mode"] = stat.S_IFREG | (0o644 if changed == "mode" else 0o4755)
                report = self.verify(item, data)
                self.assertFalse(report["candidate_elf_x86_64"]["compiler"])
                self.assertFalse(report["independently_accepted_toolchain"])

    def test_scripted_collector_preserves_origin_and_never_constructs_native_reader(self):
        with mock.patch.object(observe, "NativeReader", side_effect=AssertionError("native reader reached")), \
             mock.patch.object(os, "system", side_effect=AssertionError("system command reached")), \
             mock.patch.object(subprocess, "Popen", side_effect=AssertionError("subprocess reached")):
            target, report = self.make_bundle()
        self.assertEqual(report["evidence_origin"], "scripted")
        self.assertEqual(json.loads((target / "host-survey.json").read_text())["evidence_origin"], "scripted")
        self.assertEqual(set(p.name for p in target.iterdir()), {"host-survey.json", "python.elf", "compiler.elf"})

    def test_acknowledgement_and_source_shape_fail_before_output_creation(self):
        for acknowledgement, source in (("", COMMIT), ("QUALIFY_CONTAINMENT_TASK_GUARD_ONLY", COMMIT),
                                        (check.ACK, "main"), (check.ACK, "A" * 40)):
            with self.subTest(acknowledgement=acknowledgement, source=source):
                target = self.directory / "uncreated"
                with self.assertRaises(check.SurveyError):
                    observe.observe(expected_source_commit=source, acknowledgement=acknowledgement,
                                    out_dir=str(target), reader=ScriptedReader(), source_inputs=SOURCE_BYTES)
                self.assertFalse(target.exists())

    def test_output_directory_is_create_only(self):
        target, _report = self.make_bundle()
        before = {p.name: p.read_bytes() for p in target.iterdir()}
        with self.assertRaises(FileExistsError):
            observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                            out_dir=str(target), reader=ScriptedReader(), source_inputs=SOURCE_BYTES)
        self.assertEqual(before, {p.name: p.read_bytes() for p in target.iterdir()})

    def test_symlink_output_ancestor_is_not_followed(self):
        actual = self.directory / "actual"
        actual.mkdir()
        link = self.directory / "link"
        link.symlink_to(actual, target_is_directory=True)
        with self.assertRaises(OSError):
            observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                            out_dir=str(link / "bundle"), reader=ScriptedReader(), source_inputs=SOURCE_BYTES)
        self.assertEqual(list(actual.iterdir()), [])

    def test_record_publication_failure_retains_original_binary_prefix(self):
        original = check.write_at
        def fail_record(directory, name, raw):
            if name == "host-survey.json":
                raise OSError(errno.EIO, "scripted publication failure")
            return original(directory, name, raw)
        with mock.patch.object(check, "write_at", side_effect=fail_record), self.assertRaises(OSError):
            self.make_bundle()
        bundle = self.directory / "bundle"
        self.assertEqual(set(p.name for p in bundle.iterdir()), {"python.elf", "compiler.elf"})
        self.assertEqual((bundle / "python.elf").read_bytes(), ScriptedReader().python)

    def test_reader_failure_retains_reserved_directory_without_reconstructed_json(self):
        reader = ScriptedReader()
        with mock.patch.object(reader, "context", side_effect=OSError(errno.EIO, "scripted read failure")), \
             self.assertRaises(OSError):
            self.make_bundle(reader=reader)
        self.assertEqual(list((self.directory / "bundle").iterdir()), [])

    def test_semantically_rejected_raw_observation_is_preserved_for_review(self):
        reader = ScriptedReader()
        reader.readout_bytes["status"] = reader.readout_bytes["status"].replace(b"Pid:\t41001", b"Pid:\t41002")
        with self.assertRaises(check.SurveyError):
            self.make_bundle(reader=reader)
        target = self.directory / "bundle"
        self.assertEqual(set(p.name for p in target.iterdir()), {"host-survey.json", "python.elf", "compiler.elf"})
        value = json.loads((target / "host-survey.json").read_bytes())
        self.assertEqual(bytes.fromhex(value["readouts"]["status"]["hex"]), reader.readout_bytes["status"])
        self.assertEqual(value["evidence_origin"], "scripted")

    def test_scripted_source_seam_cannot_create_recorded_origin(self):
        target = self.directory / "uncreated"
        with mock.patch.object(observe, "NativeReader", side_effect=AssertionError("native reader reached")), \
             self.assertRaises(check.SurveyError):
            observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                            out_dir=str(target), source_inputs=SOURCE_BYTES)
        self.assertFalse(target.exists())

    def test_output_directory_replacement_never_redirects_later_publication(self):
        target = self.directory / "bundle"
        original_target = self.directory / "original-bundle"
        original = check.write_at
        replaced = False
        def replace_directory(directory, name, raw):
            nonlocal replaced
            result = original(directory, name, raw)
            if not replaced:
                replaced = True
                target.rename(original_target)
                target.mkdir()
            return result
        with mock.patch.object(check, "write_at", side_effect=replace_directory), \
             self.assertRaises(check.SurveyError):
            self.make_bundle()
        self.assertEqual(list(target.iterdir()), [])
        self.assertEqual(set(p.name for p in original_target.iterdir()), {"python.elf"})
        self.assertEqual((original_target / "python.elf").read_bytes(), ScriptedReader().python)

    def test_bundle_extra_member_is_rejected(self):
        target, _report = self.make_bundle()
        (target / "log.txt").write_text("belongs outside the original bundle")
        with self.assertRaises(check.SurveyError):
            self.verify_bundle(target)

    def test_bundle_symlink_hardlink_and_fifo_are_rejected_without_reading_targets(self):
        for kind in ("symlink", "hardlink", "fifo"):
            with self.subTest(kind=kind):
                case = self.directory / kind
                case.mkdir()
                target = case / "bundle"
                observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                                out_dir=str(target), reader=ScriptedReader(), source_inputs=SOURCE_BYTES)
                candidate = target / "compiler.elf"
                retained = case / "retained.elf"
                candidate.rename(retained)
                if kind == "symlink":
                    candidate.symlink_to(retained)
                elif kind == "hardlink":
                    os.link(retained, candidate)
                else:
                    os.mkfifo(candidate)
                with self.assertRaises((check.SurveyError, OSError)):
                    self.verify_bundle(target)

    def test_bundle_directory_and_ancestor_symlinks_are_rejected(self):
        target, _report = self.make_bundle()
        link = self.directory / "bundle-link"
        link.symlink_to(target, target_is_directory=True)
        ancestor = self.directory / "parent-link"
        ancestor.symlink_to(self.directory, target_is_directory=True)
        for path in (link, ancestor / "bundle"):
            with self.subTest(path=str(path)), self.assertRaises(OSError):
                self.verify_bundle(path)

    def test_bundle_member_changed_during_verification_is_rejected(self):
        target, _report = self.make_bundle()
        original = check.verify_record
        def change_after_read(*args, **kwargs):
            report = original(*args, **kwargs)
            (target / "compiler.elf").write_bytes(elf_data(b"changed after read"))
            return report
        with mock.patch.object(check, "verify_record", side_effect=change_after_read), \
             self.assertRaises(check.SurveyError):
            self.verify_bundle(target)

    def test_bundle_parent_replacement_during_verification_is_rejected(self):
        parent = self.directory / "public-parent"
        parent.mkdir()
        target = parent / "bundle"
        observe.observe(expected_source_commit=COMMIT, acknowledgement=check.ACK,
                        out_dir=str(target), reader=ScriptedReader(), source_inputs=SOURCE_BYTES)
        original = check.verify_record
        def replace_parent(*args, **kwargs):
            report = original(*args, **kwargs)
            parent.rename(self.directory / "retired-parent")
            parent.mkdir()
            (parent / "bundle").mkdir()
            return report
        with mock.patch.object(check, "verify_record", side_effect=replace_parent), \
             self.assertRaises(check.SurveyError):
            self.verify_bundle(target)

    def test_read_file_detects_bytes_changed_during_read(self):
        path = self.directory / "changing"
        path.write_bytes(b"original bytes")
        original = os.read
        changed = False
        def mutate(fd, count):
            nonlocal changed
            result = original(fd, count)
            if result and not changed:
                changed = True
                path.write_bytes(b"changed retained bytes")
            return result
        with mock.patch.object(os, "read", side_effect=mutate), self.assertRaises(check.SurveyError):
            check.read_file(str(path), 4096)

    def test_read_bound_is_enforced_before_an_unbounded_read(self):
        path = self.directory / "oversize"
        path.write_bytes(b"x" * 129)
        with mock.patch.object(os, "read", side_effect=AssertionError("oversize data was read")), \
             self.assertRaises(check.SurveyError):
            check.read_file(str(path), 128)

    def test_virtual_apparmor_page_sized_metadata_allows_tiny_actual_content(self):
        original_read = os.read
        with self.virtual_apparmor_attribute(), \
             mock.patch.object(os, "read", wraps=original_read) as reads:
            row = self.read_virtual_apparmor()
        self.assertEqual(row, {"path": "/sys/module/apparmor/parameters/enabled",
            "outcome": "read", "errno": None, "hex": b"Y\n".hex()})
        self.assertTrue(reads.call_args_list)
        self.assertTrue(all(0 < call.args[1] <= 129 for call in reads.call_args_list))

    def test_virtual_apparmor_actual_128_byte_boundary_is_retained(self):
        with self.virtual_apparmor_attribute(b"x" * 128):
            row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "read")
        self.assertEqual(bytes.fromhex(row["hex"]), b"x" * 128)

    def test_virtual_apparmor_actual_overlimit_is_rejected(self):
        original_read = os.read
        with self.virtual_apparmor_attribute(b"x" * 129), \
             mock.patch.object(os, "read", wraps=original_read) as reads:
            row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "too_large")
        self.assertIsNone(row["hex"])
        self.assertEqual(len(reads.call_args_list), 1)
        self.assertEqual(reads.call_args.args[1], 129)

    def test_virtual_apparmor_negative_advertised_size_is_rejected(self):
        with self.virtual_apparmor_attribute(advertised_size=[-1]), \
             mock.patch.object(os, "read", side_effect=AssertionError("invalid metadata was read")):
            row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "too_large")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_inode_replacement_is_rejected(self):
        original_read = os.read
        with self.virtual_apparmor_attribute() as candidate:
            changed = False
            def replace_after_read(descriptor, count):
                nonlocal changed
                result = original_read(descriptor, count)
                if result and not changed:
                    changed = True
                    replacement = candidate.parent / "replacement"
                    replacement.write_bytes(b"Y\n")
                    replacement.replace(candidate)
                return result
            with mock.patch.object(os, "read", side_effect=replace_after_read):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_mode_change_is_rejected(self):
        original_read = os.read
        with self.virtual_apparmor_attribute() as candidate:
            changed = False
            def chmod_after_read(descriptor, count):
                nonlocal changed
                result = original_read(descriptor, count)
                if result and not changed:
                    changed = True
                    candidate.chmod(0o400)
                return result
            with mock.patch.object(os, "read", side_effect=chmod_after_read):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_content_change_is_rejected(self):
        original_read = os.read
        with self.virtual_apparmor_attribute() as candidate:
            changed = False
            def write_after_read(descriptor, count):
                nonlocal changed
                result = original_read(descriptor, count)
                if result and not changed:
                    changed = True
                    candidate.write_bytes(b"N changed\n")
                return result
            with mock.patch.object(os, "read", side_effect=write_after_read):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_advertised_size_changes_are_still_rejected(self):
        original_read = os.read
        size = [4096]
        with self.virtual_apparmor_attribute(advertised_size=size):
            def resize_metadata_after_read(descriptor, count):
                result = original_read(descriptor, count)
                if result:
                    size[0] = 8192
                return result
            with mock.patch.object(os, "read", side_effect=resize_metadata_after_read):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_nonregular_file_is_rejected_before_read(self):
        with self.virtual_apparmor_attribute() as candidate:
            candidate.unlink()
            os.mkfifo(candidate)
            with mock.patch.object(os, "read", side_effect=AssertionError("FIFO was read")):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "not_regular")
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_leaf_symlink_is_not_followed(self):
        with self.virtual_apparmor_attribute() as candidate:
            target = candidate.parent / "target"
            candidate.rename(target)
            candidate.symlink_to(target)
            with mock.patch.object(os, "read", side_effect=AssertionError("symlink target was read")):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "unreadable")
        self.assertEqual(row["errno"], errno.ELOOP)
        self.assertIsNone(row["hex"])

    def test_virtual_apparmor_parent_replacement_is_rejected(self):
        original_read = os.read
        with self.virtual_apparmor_attribute() as candidate:
            changed = False
            def replace_parent_after_read(descriptor, count):
                nonlocal changed
                result = original_read(descriptor, count)
                if result and not changed:
                    changed = True
                    parent = candidate.parent
                    parent.rename(self.directory / "retired-virtual-attribute")
                    parent.mkdir()
                    candidate.write_bytes(b"Y\n")
                return result
            with mock.patch.object(os, "read", side_effect=replace_parent_after_read):
                row = self.read_virtual_apparmor()
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(row["hex"])

    def test_virtual_exception_does_not_relax_generic_read_file_size_admission(self):
        with self.virtual_apparmor_attribute(), \
             mock.patch.object(os, "read", side_effect=AssertionError("generic oversize input was read")), \
             self.assertRaises(check.SurveyError) as failure:
            check.read_file("/sys/module/apparmor/parameters/enabled", 128)
        self.assertEqual(failure.exception.code, "survey_too_large")

    def test_virtual_exception_remains_one_fixed_readout_and_exact_bound(self):
        reader = observe.NativeReader()
        with mock.patch.object(observe, "_read_apparmor_enabled", side_effect=AssertionError("virtual reader reached")):
            with self.assertRaises(check.SurveyError):
                reader.readout("apparmor_enabled", "/sys/module/apparmor/parameters/other", 128)
            with self.assertRaises(check.SurveyError):
                reader.readout("apparmor_enabled", "/sys/module/apparmor/parameters/enabled", 129)
            with mock.patch.object(check, "read_file", return_value=b"42\n") as ordinary:
                row = reader.readout("max_user_namespaces", "/proc/sys/user/max_user_namespaces", 128)
            self.assertEqual(row["hex"], b"42\n".hex())
            ordinary.assert_called_once_with("/proc/sys/user/max_user_namespaces", 128)

    def test_candidate_replacement_after_read_is_recorded_changed(self):
        candidate = self.directory / "candidate.elf"
        candidate.write_bytes(elf_data(b"temporary candidate"))
        original = check.read_fd
        def replace(fd, maximum, **kwargs):
            result = original(fd, maximum, **kwargs)
            replacement = self.directory / "replacement.elf"
            replacement.write_bytes(result[0])
            replacement.replace(candidate)
            return result
        with mock.patch.dict(check.CANDIDATES, {"compiler": (str(candidate), "compiler.elf")}), \
             mock.patch.object(check, "read_fd", side_effect=replace):
            row, raw = observe.NativeReader().candidate("compiler")
        self.assertEqual(row["outcome"], "changed")
        self.assertIsNone(raw)
        self.assertIsNone(row["binding"])

    def test_write_new_refuses_existing_or_symlink_report(self):
        path = self.directory / "report.json"
        path.write_bytes(b"keep original")
        with self.assertRaises(FileExistsError):
            check.write_new(str(path), b"replacement")
        self.assertEqual(path.read_bytes(), b"keep original")
        linked = self.directory / "linked.json"
        linked.symlink_to(path)
        with self.assertRaises(FileExistsError):
            check.write_new(str(linked), b"replacement")
        self.assertEqual(path.read_bytes(), b"keep original")

    def test_report_parent_replacement_cannot_report_success(self):
        parent = self.directory / "reports"
        parent.mkdir()
        original = check.write_at
        def replace_parent(directory, name, raw):
            original(directory, name, raw)
            parent.rename(self.directory / "retired-reports")
            parent.mkdir()
        with mock.patch.object(check, "write_at", side_effect=replace_parent), self.assertRaises(check.SurveyError):
            check.write_new(str(parent / "report.json"), b"original report")
        self.assertEqual(list(parent.iterdir()), [])
        self.assertEqual((self.directory / "retired-reports/report.json").read_bytes(), b"original report")

    def test_reader_allowlist_excludes_unrequested_files_and_environment_secrets(self):
        reader = observe.NativeReader()
        with self.assertRaises(check.SurveyError):
            reader.readout("status", "/etc/shadow", 4096)
        with self.assertRaises(check.SurveyError):
            reader.candidate("unrequested")
        with mock.patch.dict(os.environ, {"GITHUB_SHA": COMMIT, "GITHUB_TOKEN": "unretained-test-token",
                                          "OTHER_SECRET": "also-unretained"}, clear=True):
            context = reader.github()
        self.assertEqual(set(context), set(check.GITHUB_FIELDS))
        self.assertNotIn("unretained", json.dumps(context))

    def test_checker_cli_rejects_report_inside_original_bundle(self):
        target, _report = self.make_bundle()
        raw = (target / "host-survey.json").read_bytes()
        with mock.patch.object(sys, "stderr", new_callable=io.StringIO) as errors:
            result = check.main(["--bundle", str(target), "--expected-record-sha256", check.binding(raw)["sha256"],
                                 "--expected-source-commit", COMMIT, "--out", str(target / "report.json")])
        self.assertEqual(result, 2)
        self.assertEqual(errors.getvalue(), "survey_report_outside_bundle\n")
        self.assertFalse((target / "report.json").exists())

    def test_two_fresh_checker_processes_reconstruct_identical_scripted_reports(self):
        source_inputs = {name: (ROOT / name).read_bytes() for name in check.SOURCE_PATHS}
        target, _report = self.make_bundle(source_inputs=source_inputs)
        digest = hashlib.sha256((target / "host-survey.json").read_bytes()).hexdigest()
        outputs = [self.directory / ("report-" + str(number) + ".json") for number in (1, 2)]
        for output in outputs:
            completed = subprocess.run([sys.executable, "-I", "-B",
                str(ROOT / "tools/check_required_gate_idempotence_containment_task_guard_host_v0.py"),
                "--bundle", str(target), "--expected-record-sha256", digest,
                "--expected-source-commit", COMMIT, "--out", str(output)],
                check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
            self.assertEqual(completed.returncode, 0, completed.stderr.decode())
        self.assertEqual(outputs[0].read_bytes(), outputs[1].read_bytes())
        self.assertEqual(json.loads(outputs[0].read_bytes())["status"], "accepted_scripted_host_survey")


if __name__ == "__main__":
    unittest.main()
