"""Offline journal projections only. No test reads the runner's journal."""
from contextlib import redirect_stderr
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import survey_b2_runner_audit_source_v0 as collector


BOOT = "18f2047a9c6741ed81f7c8cab12d9b5a"
OTHER_BOOT = "aa94c1e52e714ddd9569ef66eb27bb41"
STAMP = "1796476900123000"
PID = "8735"


def record(kind, serial="50", pid=PID, stamp=STAMP):
    return {
        "_BOOT_ID": BOOT,
        "_TRANSPORT": "audit",
        "SYSLOG_FACILITY": "4",
        "_SOURCE_REALTIME_TIMESTAMP": stamp,
        "_AUDIT_ID": serial,
        "_AUDIT_TYPE": kind,
        "_PID": pid,
    }


def denial(serial="50", pid=PID, stamp=STAMP):
    return {
        **record("1400", serial, pid, stamp),
        "_AUDIT_FIELD_APPARMOR": '"DENIED"',
        "_AUDIT_FIELD_OPERATION": '"exec"',
        "_AUDIT_FIELD_REQUESTED_MASK": '"x"',
        "_AUDIT_FIELD_DENIED_MASK": '"x"',
    }


def syscall(serial="50", pid=PID, stamp=STAMP, nr="322"):
    return {
        **record("1300", serial, pid, stamp),
        "_AUDIT_FIELD_ARCH": "c000003e",
        "_AUDIT_FIELD_SYSCALL": nr,
        "_AUDIT_FIELD_SUCCESS": "no",
        "_AUDIT_FIELD_EXIT": "-13",
    }


class SourceSurveyTests(unittest.TestCase):
    def assert_unavailable(self, result):
        self.assertEqual(result["status"], "evidence_unavailable")
        for name in ("paired_exec_events", "paired_execveat_events", "ambiguous_event_groups"):
            self.assertIsNone(result[name])
        self.assertFalse(result["trace_occurrence_bound"])
        self.assertFalse(result["qualifies_attempt"])
        self.assertEqual(result["authority_effect"], "none")

    def test_two_distinct_denials_in_same_millisecond(self):
        rows = [denial(), syscall("51", nr="59"), denial("51"), syscall()]
        result = collector.summarize(rows, BOOT)
        self.assertEqual(result["status"], "paired_execveat_observed")
        self.assertEqual(result["visible_rows"], 4)
        self.assertEqual(result["avc_rows"], 2)
        self.assertEqual(result["syscall_rows"], 2)
        self.assertEqual(result["paired_exec_events"], 2)
        self.assertEqual(result["paired_execveat_events"], 1)
        self.assertEqual(result["unpaired_candidate_groups"], 0)
        self.assertFalse(result["trace_occurrence_bound"])
        self.assertFalse(result["qualifies_attempt"])
        self.assertTrue(result["diagnostic_only"])
        self.assertEqual(result["authority_effect"], "none")

    def test_execve_only_does_not_supply_execveat(self):
        result = collector.summarize([syscall(nr="59"), denial()], BOOT)
        self.assertEqual(result["status"], "paired_exec_observed")
        self.assertEqual(result["paired_execveat_events"], 0)

    def test_time_alone_never_joins_events(self):
        for call in [syscall("51"), syscall(stamp="1796476900124000"), syscall(pid="8736")]:
            with self.subTest(call=call):
                result = collector.summarize([denial(), call], BOOT)
                self.assertEqual(result["status"], "audit_rows_visible")
                self.assertEqual(result["paired_exec_events"], 0)
                self.assertGreater(result["unpaired_candidate_groups"], 0)

    def test_mixed_or_duplicate_components_in_one_event_are_ambiguous(self):
        allowed = dict(denial(), _AUDIT_FIELD_APPARMOR='"ALLOWED"')
        for extra in [syscall(), denial(), syscall(nr="59"), allowed]:
            with self.subTest(extra=extra):
                result = collector.summarize([denial(), syscall(), extra], BOOT)
                self.assertEqual(result["paired_exec_events"], 0)
                self.assertEqual(result["ambiguous_event_groups"], 1)

    def test_unrelated_denial_or_unrelated_syscall_does_not_match(self):
        variants = [
            (dict(denial(), _AUDIT_FIELD_OPERATION='"capable"'), syscall()),
            (dict(denial(), _AUDIT_FIELD_APPARMOR='"ALLOWED"'), syscall()),
            (dict(denial(), _AUDIT_FIELD_DENIED_MASK='"r"'), syscall()),
            (denial(), syscall(nr="257")),
            (denial(), dict(syscall(), _AUDIT_FIELD_ARCH="40000003")),
            (denial(), dict(syscall(), _AUDIT_FIELD_SUCCESS="yes", _AUDIT_FIELD_EXIT="0")),
            (denial(), dict(syscall(), _AUDIT_FIELD_EXIT="-1")),
        ]
        for denial_row, call in variants:
            with self.subTest(denial=denial_row, call=call):
                result = collector.summarize([denial_row, call], BOOT)
                self.assertEqual(result["status"], "audit_rows_visible")
                self.assertEqual(result["paired_exec_events"], 0)

    def test_visible_empty_and_visible_non_exec_syscall_are_distinct(self):
        empty = collector.summarize([], BOOT)
        self.assertEqual(empty["status"], "source_visibility_unestablished")
        self.assertTrue(all(empty[k] == 0 for k in collector.COUNTS))
        nonempty = collector.summarize([syscall(nr="257")], BOOT)
        self.assertEqual(nonempty["status"], "audit_rows_visible")
        self.assertEqual(nonempty["visible_rows"], 1)
        self.assertEqual(nonempty["paired_exec_events"], 0)

    def test_visible_fragment_is_counted_as_unpaired(self):
        for fragment in [denial(), syscall()]:
            with self.subTest(fragment=fragment):
                result = collector.summarize([fragment], BOOT)
                self.assertEqual(result["status"], "audit_rows_visible")
                self.assertEqual(result["unpaired_candidate_groups"], 1)
                self.assertEqual(result["paired_exec_events"], 0)

    def test_bad_origin_or_identity_invalidates_even_earlier_valid_pair(self):
        variants = [
            {"_BOOT_ID": OTHER_BOOT}, {"_TRANSPORT": "kernel"}, {"SYSLOG_FACILITY": "0"},
            {"_AUDIT_ID": "0"}, {"_PID": ["8735", "8736"]},
            {"_SOURCE_REALTIME_TIMESTAMP": "1796476900123001"},
        ]
        for bad in variants:
            with self.subTest(bad=bad):
                self.assert_unavailable(collector.summarize([denial(), syscall(), dict(denial("73"), **bad)], BOOT))
        self.assert_unavailable(collector.summarize([], "invalid"))

    def test_missing_trusted_field_does_not_fall_back_to_message(self):
        row = denial()
        row.pop("_AUDIT_FIELD_APPARMOR")
        row["AUDIT_FIELD_APPARMOR"] = '"DENIED"'
        row["MESSAGE"] = 'AVC apparmor="DENIED" operation="exec" secret-subject'
        result = collector.summarize([row, syscall()], BOOT)
        self.assert_unavailable(result)
        self.assertNotIn("secret-subject", json.dumps(result))

    def test_malformed_late_row_suppresses_all_counts(self):
        for row in [None, {}, dict(syscall(), _AUDIT_FIELD_ARCH=["c000003e"]), dict(denial(), _AUDIT_FIELD_DENIED_MASK='bad')]:
            with self.subTest(row=row):
                self.assert_unavailable(collector.summarize([denial(), syscall(), row], BOOT))

    def test_row_limit_is_a_rejection_not_a_truncated_sample(self):
        rows = [syscall(nr="257")] * collector.MAX_ROWS
        self.assertEqual(collector.summarize(rows, BOOT)["visible_rows"], collector.MAX_ROWS)
        self.assert_unavailable(collector.summarize(rows + [record("1100")], BOOT))

    def survey_with_reader(self, stdout=b"", stderr=b"", returncode=0, error=None,
                           witness_stdout=b"", witness_rc=0, entry_point=collector.survey):
        def fake(args, **kwargs):
            self.assertEqual(args[0], "/usr/bin/journalctl")
            is_witness = "--lines=1" in args
            if not is_witness:
                self.assertIn("--lines=" + str(collector.MAX_ROWS + 1), args)
                self.assertTrue({"_AUDIT_TYPE=1300", "_AUDIT_TYPE=1400"}.issubset(args))
            self.assertIn("--boot=" + BOOT, args)
            self.assertIn("--system", args)
            self.assertIn("_TRANSPORT=audit", args)
            self.assertIn("SYSLOG_FACILITY=4", args)
            fields_arg, = [v for v in args if v.startswith("--output-fields=")]
            fields = fields_arg.split("=", 1)[1].split(",")
            if is_witness:
                self.assertEqual(set(fields), {"_BOOT_ID", "_TRANSPORT", "SYSLOG_FACILITY"})
                self.assertFalse(any(a.startswith("_AUDIT_TYPE=") for a in args))
            else:
                self.assertTrue({"_PID", "_AUDIT_ID", "_AUDIT_TYPE", "_SOURCE_REALTIME_TIMESTAMP"}.issubset(fields))
            self.assertTrue({"MESSAGE", "_AUDIT_FIELD_NAME", "_CMDLINE", "_EXE", "_AUDIT_FIELD_A0"}.isdisjoint(fields))
            self.assertGreater(kwargs["timeout"], 0)
            self.assertNotIn("GH_TOKEN", kwargs["env"])
            self.assertNotIn("GITHUB_TOKEN", kwargs["env"])
            if is_witness:
                kwargs["stdout"].write(witness_stdout)
                return collector.subprocess.CompletedProcess(args, witness_rc)
            if error is not None:
                raise error
            kwargs["stdout"].write(stdout)
            kwargs["stderr"].write(stderr)
            return collector.subprocess.CompletedProcess(args, returncode)

        with tempfile.TemporaryDirectory() as dirname:
            boot = Path(dirname, "boot")
            boot.write_text(BOOT, encoding="ascii")
            with patch.object(collector, "BOOT_ID_PATH", boot), patch.object(collector.os, "geteuid", return_value=1001):
                with patch.object(collector.subprocess, "run", side_effect=fake):
                    return entry_point()

    def test_published_report_cannot_distinguish_selected_call_from_unrelated_pair(self):
        # Fixture coordinates only. No relationship between real host clocks is assumed.
        selected_pid = PID
        selected_interval_us = range(100_000, 100_010)
        cases = [
            ("selected_call", selected_pid, 100_004, True),
            ("later_call_same_pid", selected_pid, 100_024, False),
            ("other_pid_same_time", "8736", 100_004, False),
        ]
        witness = json.dumps({"_BOOT_ID": BOOT, "_TRANSPORT": "audit", "SYSLOG_FACILITY": "4"}).encode()
        reports = {}
        with tempfile.TemporaryDirectory() as directory:
            for label, pid, event_us, selected in cases:
                with self.subTest(case=label):
                    rows = [denial(pid=pid), syscall(pid=pid)]
                    for row in rows:
                        row["_SOURCE_MONOTONIC_TIMESTAMP"] = str(event_us)
                    self.assertEqual(
                        all(row["_PID"] == selected_pid and
                            int(row["_SOURCE_MONOTONIC_TIMESTAMP"]) in selected_interval_us for row in rows),
                        selected,
                    )
                    detail = b"\n".join(json.dumps(row).encode() for row in rows)
                    output = Path(directory, label + ".json")
                    argv = ["survey", "--out", str(output), "--source-commit", "a" * 40,
                            "--run-id", "345", "--run-attempt", "1"]
                    with patch.object(sys, "argv", argv), patch.object(collector.time, "time", return_value=1796476901):
                        self.survey_with_reader(stdout=detail, witness_stdout=witness, entry_point=collector.main)
                    reports[label] = output.read_bytes()

        selected_report = json.loads(reports["selected_call"])
        self.assertEqual(selected_report["source_witness"], "row_observed")
        self.assertEqual(selected_report["paired_execveat_events"], 1)
        self.assertEqual(selected_report["paired_exec_events_with_source_monotonic_on_both_rows"], 1)
        self.assertEqual(selected_report["independent_trace_binding"], "not_assessed")
        self.assertFalse(selected_report["trace_occurrence_bound"])
        self.assertFalse(selected_report["qualifies_attempt"])
        self.assertEqual(selected_report["authority_effect"], "none")
        self.assertEqual(reports["selected_call"], reports["later_call_same_pid"])
        self.assertEqual(reports["selected_call"], reports["other_pid_same_time"])

    def read_audit_pair_at(self, offset_us, pid=PID):
        # Model a seconds.milliseconds audit envelope at a known synthetic epoch.
        # The input offset is private fixture truth, outside the observer's rows.
        event_us = int(STAMP) + offset_us
        source_us = str((event_us // 1000) * 1000)
        rows = [denial(pid=pid, stamp=source_us), syscall(pid=pid, stamp=source_us)]
        # Journal receipt may follow either call. Hold it fixed across alternatives.
        for index, row in enumerate(rows):
            row["__REALTIME_TIMESTAMP"] = str(int(STAMP) + 1600 + index)
            row["__MONOTONIC_TIMESTAMP"] = str(701_600 + index)
        detail = b"\n".join(json.dumps(row).encode("ascii") for row in rows)
        until = event_us // 1_000_000 + 1
        return self.survey_with_reader(
            stdout=detail,
            entry_point=lambda: collector.read_journal(BOOT, until - collector.WINDOW_SECONDS, until),
        )

    def test_same_pid_calls_share_detail_rows_before_aggregation(self):
        # In both alternatives the independent trace has the same two calls.
        # Exactly one visible pair is associated with one of them in each alternative.
        selected_call = range(100, 111)
        later_call = range(800, 811)
        selected_us, later_us = 105, 805
        self.assertIn(selected_us, selected_call)
        self.assertIn(later_us, later_call)
        self.assertLess(selected_call.stop, later_call.start)

        first = self.read_audit_pair_at(selected_us)
        second = self.read_audit_pair_at(later_us)
        self.assertEqual(len(first), 2)
        self.assertEqual(first, second)
        for index, row in enumerate(first):
            self.assertEqual(row["_PID"], PID)
            self.assertEqual(row["_SOURCE_REALTIME_TIMESTAMP"], STAMP)
            self.assertNotIn("_SOURCE_MONOTONIC_TIMESTAMP", row)
            self.assertEqual(int(row["__MONOTONIC_TIMESTAMP"]), 701_600 + index)
        result = collector.summarize(first, BOOT)
        self.assertEqual(result["paired_execveat_events"], 1)
        self.assertEqual(result["paired_exec_events_with_source_monotonic_on_both_rows"], 0)
        self.assertFalse(result["trace_occurrence_bound"])

    def test_detail_rows_distinguish_another_pid_and_the_next_millisecond(self):
        first = self.read_audit_pair_at(105)
        other_task = self.read_audit_pair_at(105, pid="8736")
        last_in_bucket = self.read_audit_pair_at(999)
        next_bucket = self.read_audit_pair_at(1000)
        self.assertEqual(first, last_in_bucket)
        for original, other, following in zip(first, other_task, next_bucket, strict=True):
            self.assertNotEqual(original["_PID"], other["_PID"])
            self.assertEqual(original["_SOURCE_REALTIME_TIMESTAMP"], other["_SOURCE_REALTIME_TIMESTAMP"])
            self.assertEqual(original["_PID"], following["_PID"])
            self.assertEqual(int(following["_SOURCE_REALTIME_TIMESTAMP"]), int(STAMP) + 1000)

    def test_independent_monotonic_source_fields_are_counted_separately_from_receipt_time(self):
        avc = dict(denial(), __MONOTONIC_TIMESTAMP="1234")
        call = dict(syscall(), __MONOTONIC_TIMESTAMP="5678")
        for left, right, fields, pairs in [
            (avc, call, 0, 0), (dict(avc, _SOURCE_MONOTONIC_TIMESTAMP="1200"), call, 1, 0),
            (dict(avc, _SOURCE_MONOTONIC_TIMESTAMP="1200"), dict(call, _SOURCE_MONOTONIC_TIMESTAMP="5600"), 2, 1),
        ]:
            with self.subTest(fields=fields):
                result = collector.summarize([left, right], BOOT)
                self.assertEqual(result["source_monotonic_rows"], fields)
                self.assertEqual(result["paired_exec_events_with_source_monotonic_on_both_rows"], pairs)
                self.assertEqual(result["independent_trace_binding"], "not_assessed")
                self.assertFalse(result["trace_occurrence_bound"])
        self.assert_unavailable(collector.summarize([dict(avc, _SOURCE_MONOTONIC_TIMESTAMP="bad"), call], BOOT))

    def test_elevated_account_never_queries_journal(self):
        with patch.object(collector.os, "geteuid", return_value=0), patch.object(collector, "read_journal") as reader:
            result = collector.survey()
        reader.assert_not_called()
        self.assert_unavailable(result)

    def test_visibility_witness_can_exist_without_candidate_record_types(self):
        witness = json.dumps({"_BOOT_ID": BOOT, "_TRANSPORT": "audit", "SYSLOG_FACILITY": "4"}).encode()
        result = self.survey_with_reader(witness_stdout=witness)
        self.assertEqual(result["source_witness"], "row_observed")
        self.assertEqual(result["source_visibility"], "observed")
        self.assertEqual(result["status"], "audit_rows_visible")
        self.assertEqual(result["visible_rows"], 0)
        self.assertEqual(result["paired_exec_events"], 0)

    def test_failed_witness_does_not_hide_a_verified_detail_pair(self):
        raw = b"\n".join(json.dumps(r).encode("ascii") for r in [denial(), syscall()])
        result = self.survey_with_reader(stdout=raw, witness_rc=1)
        self.assertEqual(result["source_witness"], "unavailable")
        self.assertEqual(result["source_visibility"], "observed")
        self.assertEqual(result["paired_execveat_events"], 1)

    def test_witness_from_another_boot_never_establishes_visibility(self):
        witness = json.dumps({"_BOOT_ID": OTHER_BOOT, "_TRANSPORT": "audit", "SYSLOG_FACILITY": "4"}).encode()
        result = self.survey_with_reader(witness_stdout=witness)
        self.assertEqual(result["source_witness"], "unavailable")
        self.assertEqual(result["source_visibility"], "unestablished")

    def test_witness_is_retained_when_detailed_rows_are_capped_or_invalid(self):
        witness = json.dumps({"_BOOT_ID": BOOT, "_TRANSPORT": "audit", "SYSLOG_FACILITY": "4"}).encode()
        for raw in [b"x" * (collector.MAX_BYTES + 1), b'{"_AUDIT_TYPE":']:
            with self.subTest(bytes=len(raw)):
                result = self.survey_with_reader(witness_stdout=witness, stdout=raw)
                self.assert_unavailable(result)
                self.assertEqual(result["source_witness"], "row_observed")
                self.assertEqual(result["source_visibility"], "observed")
                self.assertIsNone(result["visible_rows"])

    def test_unparseable_candidate_preserves_validated_detail_type_counts(self):
        bad = syscall()
        bad.pop("_AUDIT_FIELD_ARCH")
        result = collector.summarize([denial(), syscall(), bad], BOOT)
        self.assert_unavailable(result)
        self.assertEqual(result["visible_rows"], 3)
        self.assertEqual(result["avc_rows"], 1)
        self.assertEqual(result["syscall_rows"], 2)

    def test_clean_empty_query_returns_visible_zero_with_unknown_visibility(self):
        result = self.survey_with_reader()
        self.assertEqual(result["status"], "source_visibility_unestablished")
        self.assertEqual(result["source_visibility"], "unestablished")
        self.assertEqual(result["visible_rows"], 0)
        self.assertEqual(result["visibility_completeness"], "not_established")

    def test_reader_projects_counts_and_omits_rows(self):
        raw = b"\n".join(json.dumps(r).encode("ascii") for r in [denial(), syscall()])
        result = self.survey_with_reader(stdout=raw)
        self.assertEqual(result["status"], "paired_execveat_observed")
        self.assertEqual(result["boot_id"], BOOT)
        self.assertEqual(result["query_until_unix_s"] - result["query_since_unix_s"], collector.WINDOW_SECONDS)
        output = json.dumps(result)
        for value in ("_PID", "_AUDIT_FIELD_APPARMOR", '"8735"', STAMP):
            self.assertNotIn(value, output)

    def test_reader_failure_warning_cap_and_invalid_data_are_unknown(self):
        failures = [
            {"returncode": 1},
            {"stderr": b"permission scope warning"},
            {"error": PermissionError("private details")},
            {"error": collector.subprocess.TimeoutExpired("journalctl", 1)},
            {"stdout": b"x" * (collector.MAX_BYTES + 1)},
            {"stdout": b"{}\n" * (collector.MAX_ROWS + 1)},
            {"stdout": b"{\"_PID\":\"1\",\"_PID\":\"2\"}"},
            {"stdout": b'{"x":'},
        ]
        for failure in failures:
            with self.subTest(scenario=list(failure)):
                result = self.survey_with_reader(**failure)
                self.assert_unavailable(result)
                self.assertNotIn("private details", json.dumps(result))
                self.assertNotIn("permission scope warning", json.dumps(result))

    def test_cli_records_exact_run_source_and_does_not_replace_prior_output(self):
        with tempfile.TemporaryDirectory() as dirname:
            out = Path(dirname, "source.json")
            argv = ["survey", "--out", str(out), "--source-commit", "a" * 40, "--run-id", "345", "--run-attempt", "1"]
            with patch.object(sys, "argv", argv), patch.object(collector, "survey", return_value=collector.summarize([], BOOT)):
                collector.main()
                original = out.read_bytes()
                receipt = json.loads(original)
                self.assertEqual(receipt["run_id"], 345)
                self.assertEqual(receipt["run_attempt"], 1)
                self.assertEqual(receipt["source_commit"], "a" * 40)
                with self.assertRaises(FileExistsError):
                    collector.main()
                self.assertEqual(out.read_bytes(), original)

    def test_cli_rejects_partial_or_malformed_origin_before_querying(self):
        with tempfile.TemporaryDirectory() as dirname:
            out = Path(dirname, "never-created.json")
            cases = [
                ["--run-id", "345"],
                ["--source-commit", "a" * 39, "--run-id", "345", "--run-attempt", "1"],
            ]
            for args in cases:
                with self.subTest(args=args), patch.object(sys, "argv", ["survey", "--out", str(out), *args]):
                    with patch.object(collector, "survey") as read, redirect_stderr(io.StringIO()):
                        with self.assertRaises(SystemExit):
                            collector.main()
                        read.assert_not_called()
                self.assertFalse(out.exists())


class WorkflowScopeTests(unittest.TestCase):
    def test_reviewed_read_only_manual_workflow_runs_the_exact_collector(self):
        path = ROOT / ".github/workflows/b2_runner_audit_source_survey_v0.yml"
        workflow = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["on"]), {"workflow_dispatch"})
        self.assertEqual(set(workflow["on"]["workflow_dispatch"]["inputs"]), {"expected_source_commit"})
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        self.assertEqual(set(workflow["jobs"]), {"survey"})
        job = workflow["jobs"]["survey"]
        self.assertEqual(job.get("permissions", workflow["permissions"]), {"contents": "read"})
        self.assertEqual(job["runs-on"], "ubuntu-24.04")
        self.assertLessEqual(int(job["timeout-minutes"]), 5)
        actions = [s for s in job["steps"] if "uses" in s]
        self.assertEqual([s["uses"].split("@")[0] for s in actions], ["actions/checkout", "actions/upload-artifact"])
        for action in actions:
            self.assertRegex(action["uses"], r"@[0-9a-f]{40}$")
        self.assertEqual(actions[0]["with"]["ref"], "${{ github.sha }}")
        self.assertEqual(actions[0]["with"]["persist-credentials"], "false")
        self.assertTrue(actions[1]["with"]["path"].endswith("/survey.json"))
        self.assertEqual(actions[1]["with"]["if-no-files-found"], "error")
        script = "\n".join(step.get("run", "") for step in job["steps"])
        for bound in ('"$GITHUB_REF" = refs/heads/main', '"$GITHUB_ACTOR" = HKati',
                      '"$GITHUB_TRIGGERING_ACTOR" = HKati', '"$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"',
                      '--source-commit "$GITHUB_SHA"', '--run-id "$GITHUB_RUN_ID"',
                      '--run-attempt "$GITHUB_RUN_ATTEMPT"'):
            self.assertIn(bound, script)
        self.assertNotRegex(script, r"\b(?:sudo|apt|apt-get|auditctl|systemctl)\b")
        self.assertNotIn("${{ secrets.", json.dumps(workflow))
        helper = "tools/survey_b2_runner_audit_source_v0.py"
        sha = hashlib.sha256((ROOT / helper).read_bytes()).hexdigest()
        self.assertIn(f"'{sha}' '{helper}' | sha256sum --check", script)
        self.assertLess(script.index(sha), script.index(f"-I -B {helper}"))


if __name__ == "__main__":
    unittest.main()
