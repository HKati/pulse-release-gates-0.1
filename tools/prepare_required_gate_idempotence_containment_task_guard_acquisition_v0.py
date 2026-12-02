#!/usr/bin/env python3
"""Admit the selected original compile-only packet without compiling or probing.

The immutable original ZIP is the input, not a verdict supplied by the caller.
Two fresh invocations of the unchanged data-only build checker must reconstruct
the complete original prerequisite chain before a review admission is published.
This program does not grant, start, or resume a native task-guard attempt.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import selectors
import signal
import stat
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_plan_v0 as prior
import check_required_gate_idempotence_containment_task_guard_selection_v0 as selection

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SOURCE = (
    "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/"
    "preservation/compile_only_46632758372_1.zip"
)
ARCHIVE_MEMBER = "prerequisites/compile_only_46632758372_1.zip"
ARCHIVE_SIZE = 18432062
ARCHIVE_SHA256 = "abd4d799f13b7360379f2849bb716ab1c98cd043281dc8db00b2c12637fd61e9"
BUILD_SHA256 = "93bb87695ce2ff61ce37966573db2ddf8467fa52af300e8069bd816447ed7d67"
PROBE_SHA256 = "51d4e643782e0ac92b69a9089a0b5f0b089f2cbe8d4dfa0e765508cd5f278aad"
POLICY_SHA256 = "68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e"
BUILD_REPORT_SHA256 = "9f7dc7ccce8cba832454590d53db5d52dcb9e273bc36be508fcbbcead5db70a1"
BUILD_SOURCE = "623207c1eee4a8bd60bf54c9972787136e61dc4c"
TYPE = "required_gate_idempotence_containment_task_guard_prerequisite_admission_v0"
STATUS = "admitted_original_recorded_probe_build"
CHECKER = "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py"
CHECK_SECONDS = 600
LOG_BYTES = 65536
CHILD_ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC"}
ORIGINAL_MEMBERS = frozenset((
    "build/build-1/probe.c", "build/build-1/probe.elf",
    "build/build-2/probe.c", "build/build-2/probe.elf", "build/build.json",
    "build/policy.json", "build-exit-code.txt", "build-packet-exit-code.txt",
    "build-record-sha256.txt", "host/compiler.elf", "host/host.json",
    "host/profile.json", "host/python.elf", "host-endpoint/compiler.elf",
    "host-endpoint/host.json", "host-endpoint/profile.json", "host-endpoint/python.elf",
    "host-preparation-exit-code.txt", "host-record-sha256.txt",
    "logs/build-check-1.log", "logs/build-check-2.log", "logs/build-packet.log",
    "logs/build.log", "logs/host-preparation.log", "logs/source-final.log",
    "python-bootstrap-comparison.txt", "reports/build-packet.json",
    "reports/build-report-1.json", "reports/build-report-2.json",
    "reports/check-1-exit-code.txt", "reports/check-2-exit-code.txt",
    "reports/host-endpoint.json", "reports/host-preparation.json",
    "workflow-start.json", "source-final-exit-code.txt",
))


class AdmissionError(ValueError):
    def __init__(self, code):
        self.code = "task_guard_acquisition_inputs_" + code
        super().__init__(self.code)


def need(condition, code):
    if not condition:
        raise AdmissionError(code)


def binding(raw):
    return {"size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def prerequisite_inventory():
    return [{"path": path, **prior.INPUT_BINDINGS[path]}
            for path in sorted(prior.INPUT_BINDINGS)]


def admission_value(source_commit):
    need(type(source_commit) is str and re.fullmatch(r"[0-9a-f]{40}", source_commit),
         "source_commit")
    return {
        "record_type": TYPE, "status": STATUS, "source_commit": source_commit,
        "build_run_id": "46632758372", "build_run_attempt": 1,
        "build_source_commit": BUILD_SOURCE,
        "archive": {"path": ARCHIVE_MEMBER, "size_bytes": ARCHIVE_SIZE,
                    "sha256": ARCHIVE_SHA256},
        "build_record_sha256": BUILD_SHA256, "probe_sha256": PROBE_SHA256,
        "policy_sha256": POLICY_SHA256, "checker_exit_codes": [0, 0],
        "checker_reports_byte_identical": True,
        "prerequisite_inventory": prerequisite_inventory(),
        "b2_complete": False, "metric_pass": None, "authority_effect": "none",
    }


def verify_admission(admission, expected_source_commit):
    # Canonical comparison distinguishes booleans from integers and rejects
    # extra fields. This is a relationship check, not execution authentication.
    need(selection.canonical(admission) == selection.canonical(
        admission_value(expected_source_commit)), "admission_record")


def verify_original_packet(archive_bytes):
    """Return original bytes only after exact identity and bounded ZIP parsing."""
    need(type(archive_bytes) is bytes and binding(archive_bytes) == {
        "size_bytes": ARCHIVE_SIZE, "sha256": ARCHIVE_SHA256}, "original_archive_binding")
    try:
        members = prior._zip_members(archive_bytes, count_limit=35,
            decoded_limit=32 * 1024 * 1024, member_limit=9 * 1024 * 1024)
    except (prior.PlanError, ValueError, OSError) as exc:
        raise AdmissionError("original_archive_structure") from exc
    need(set(members) == ORIGINAL_MEMBERS, "original_archive_members")
    for path, digest in (("build/build.json", BUILD_SHA256),
                         ("build/build-1/probe.elf", PROBE_SHA256),
                         ("build/build-2/probe.elf", PROBE_SHA256),
                         ("build/policy.json", POLICY_SHA256),
                         ("reports/build-report-1.json", BUILD_REPORT_SHA256),
                         ("reports/build-report-2.json", BUILD_REPORT_SHA256)):
        need(binding(members[path])["sha256"] == digest, "original_member_binding")
    for path in ("build-exit-code.txt", "build-packet-exit-code.txt",
                 "host-preparation-exit-code.txt", "source-final-exit-code.txt",
                 "reports/check-1-exit-code.txt", "reports/check-2-exit-code.txt"):
        need(members[path] == b"0\n", "original_nonzero_exit")
    # The original shell-authored start record was not canonically ordered.
    # Parse it strictly without rewriting any of the pinned original bytes.
    start = prior.parse(members["workflow-start.json"])
    need(start["repository"] == "HKati/pulse-release-gates-0.1"
         and type(start["run_id"]) is int and start["run_id"] == 46632758372
         and type(start["run_attempt"]) is int and start["run_attempt"] == 1
         and start["source_commit"] == BUILD_SOURCE, "original_workflow_binding")
    packet = prior.parse(members["reports/build-packet.json"])
    need(packet["status"] == "verified_recorded_compile_only_packet"
         and packet["source_commit"] == BUILD_SOURCE
         and packet["b2_complete"] is False and packet["metric_pass"] is None
         and packet["authority_effect"] == "none", "original_packet_status")
    return members


def verify_fresh_build_report(report_bytes, record, policy):
    """Replay the unchanged source/prerequisite checker; never trust a report."""
    need(binding(record)["sha256"] == BUILD_SHA256
         and binding(policy)["sha256"] == POLICY_SHA256, "selected_build_binding")
    report = selection.verify_build_record(record_bytes=record,
        expected_record_sha256=BUILD_SHA256, policy_bytes=policy,
        accepted_policy_sha256=POLICY_SHA256)
    need(report["status"] == "accepted_recorded_probe_build"
         and report["build_record_verified"] is True
         and report["recorded_compile_only"] is True
         and report["build_count"] == 2, "fresh_build_not_accepted")
    need(report_bytes == selection.canonical(report)
         and binding(report_bytes)["sha256"] == BUILD_REPORT_SHA256,
         "fresh_report_relationship")
    return report


def _private_directory(path, *, create=False):
    path, parent, opened = selection._parent(path)
    fd = None
    try:
        if create:
            os.mkdir(path.name, 0o700, dir_fd=parent)
        fd = os.open(path.name, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC |
                     os.O_NOFOLLOW, dir_fd=parent)
        info = os.fstat(fd)
        need(stat.S_IMODE(info.st_mode) == 0o700 and info.st_uid == os.geteuid(),
             "private_directory")
    finally:
        if fd is not None:
            os.close(fd)
        for item in reversed(opened):
            os.close(item)
    return path


def _write_large_new(path, raw):
    need(type(raw) is bytes and 0 < len(raw) <= 32 * 1024 * 1024, "write_extent")
    path, parent, opened = selection._parent(path)
    fd = None
    try:
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                     os.O_CLOEXEC | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        data = memoryview(raw)
        while data:
            count = os.write(fd, data)
            need(count > 0, "short_write")
            data = data[count:]
        os.fsync(fd)
        os.fsync(parent)
    finally:
        if fd is not None:
            os.close(fd)
        for item in reversed(opened):
            os.close(item)
    need(selection.read_file(path, len(raw)) == raw, "write_readback")


def _run_checker(command, log_path, *, timeout=CHECK_SECONDS):
    """Bound the one owned data-only child and its combined output."""
    output = bytearray()
    child = None
    reason = None
    with selectors.DefaultSelector() as streams:
        try:
            child = subprocess.Popen(command, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=str(ROOT),
                env=dict(CHILD_ENV), close_fds=True, start_new_session=True)
            os.set_blocking(child.stdout.fileno(), False)
            streams.register(child.stdout, selectors.EVENT_READ)
            deadline = time.monotonic() + timeout
            while streams.get_map() or child.poll() is None:
                left = deadline - time.monotonic()
                if left <= 0:
                    reason = "checker_timeout"
                    break
                for key, _event in streams.select(min(left, 0.1)):
                    block = os.read(key.fd, min(65536, LOG_BYTES + 1 - len(output)))
                    if not block:
                        streams.unregister(key.fileobj)
                        continue
                    output.extend(block)
                    if len(output) > LOG_BYTES:
                        reason = "checker_output_limit"
                        break
                if reason:
                    break
            if reason:
                raise AdmissionError(reason)
            return child.wait(timeout=5)
        finally:
            if child is not None:
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGKILL)
                child.wait(timeout=5)
                child.stdout.close()
            # Empty output is represented by a fixed newline; native evidence
            # files are never synthesized here. The log is only diagnostic.
            _write_large_new(log_path, bytes(output[:LOG_BYTES]) or b"\n")


def admit(*, packet, expected_source_commit):
    """Create a review prefix. Publish admission last, only on full success."""
    admission = admission_value(expected_source_commit)
    packet = Path(packet)
    need(packet.is_absolute() and packet != ROOT and ROOT not in packet.parents,
         "packet_outside_checkout")
    _private_directory(packet, create=not packet.exists())
    review = _private_directory(packet / "review", create=True)
    originals = _private_directory(packet / "prerequisites", create=True)
    logs = packet / "input-logs"
    _private_directory(logs, create=True)
    archive = selection.read_file(ROOT / ARCHIVE_SOURCE, ARCHIVE_SIZE)
    # Preserve the selected original even if a later prerequisite is missing.
    need(binding(archive) == {"size_bytes": ARCHIVE_SIZE, "sha256": ARCHIVE_SHA256},
         "original_archive_binding")
    _write_large_new(originals / "compile_only_46632758372_1.zip", archive)
    members = verify_original_packet(archive)
    for name, original in (("build_record.json", "build/build.json"),
                           ("probe.elf", "build/build-1/probe.elf"),
                           ("policy.json", "build/policy.json")):
        _write_large_new(review / name, members[original])
    # No cached report substitutes for the original prerequisite carrier bytes.
    for row in prerequisite_inventory():
        data = selection.read_file(ROOT / row["path"], row["size_bytes"])
        need(binding(data) == {k: row[k] for k in ("size_bytes", "sha256")},
             "prerequisite_binding")
    codes, reports = [], []
    python = str(Path(sys.executable).resolve(strict=True))
    for index in (1, 2):
        report_path = review / ("build-report-" + str(index) + ".json")
        command = [python, "-I", "-B", str(ROOT / CHECKER), "build",
            "--build-record", str(review / "build_record.json"),
            "--expected-build-record-sha256", BUILD_SHA256,
            "--policy", str(review / "policy.json"),
            "--accepted-policy-sha256", POLICY_SHA256, "--out", str(report_path)]
        code = _run_checker(command, logs / ("build-check-" + str(index) + ".log"))
        codes.append(code)
        _write_large_new(logs / ("build-check-" + str(index) + "-exit-code.txt"),
                         (str(code) + "\n").encode("ascii"))
        if code == 0:
            reports.append(selection.read_file(report_path, 2097152))
    need(codes == [0, 0] and len(reports) == 2, "fresh_checker_exit")
    need(reports[0] == reports[1] == members["reports/build-report-1.json"]
         == members["reports/build-report-2.json"], "fresh_checker_disagreement")
    # Reconstruct the content relationship as well as checking process exits.
    verify_fresh_build_report(reports[0], members["build/build.json"], members["build/policy.json"])
    need(selection.read_file(ROOT / ARCHIVE_SOURCE, ARCHIVE_SIZE) == archive,
         "original_archive_changed")
    for row in prerequisite_inventory():
        need(binding(selection.read_file(ROOT / row["path"], row["size_bytes"])) ==
             {k: row[k] for k in ("size_bytes", "sha256")}, "prerequisite_changed")
    selection.write_new(review / "prerequisite-admission.json", selection.canonical(admission))
    return admission


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-source-commit", required=True)
    parser.add_argument("--packet", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        admit(packet=args.packet, expected_source_commit=args.expected_source_commit)
    except (AdmissionError, selection.SelectionError, prior.PlanError, OSError,
            subprocess.SubprocessError, ValueError) as exc:
        code = getattr(exc, "code", "task_guard_acquisition_inputs_failed")
        print(code if re.fullmatch(r"[a-z][a-z0-9_]{0,127}", code)
              else "task_guard_acquisition_inputs_failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
