#!/usr/bin/env python3
"""Replay grouped PID namespace observations or diagnose a missing wait row.

Read only data. Never replay a system call or fill a missing observation.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_pid_namespace_result_v0 as archive
import required_gate_idempotence_containment_entry_cleanup_prefix_v0 as prefix

S, C = archive.S, archive.C
LIMIT = 32768
BEGIN = 12
PINS = {
    "tools/check_required_gate_idempotence_containment_entry_pid_namespace_result_v0.py":
        "69582a8b1a048c44dbf678f25935532a0828cdf3968d8fd2d9de8cf469605ecf",
    "tools/required_gate_idempotence_containment_entry_cleanup_prefix_v0.py":
        "df28cea31e50207b8723d63e3829b6e7ca89cde65b8189f5bfeb2f99f80b96c1",
}
# Each wait consumes one status. Its other observations share the same row.
BUNDLE = {
    "trace_C": "trace_T+readable_T",
    "trace_B": "trace_R+readable_R",
    "direct_A": "parent_L+retire_L",
    "adopt_B": "adopt_R+parent_R+retire_R",
}
ROLE = {"A": "L", "B": "R", "C": "T"}


def _need(ok, code):
    C.need(ok, "cleanup_wait_" + code)


def _sources():
    S.check_source(archive.SOURCE_SHA256)
    for name, pin in PINS.items():
        _need(S.sha(C.read_regular(C.ROOT / name, 262144)) == pin, "reader")
    return C.binding(C.read_regular(Path(__file__).resolve(), 262144))


def _setup(events):
    # The terminal archive reader requires 23 rows. Check only the supplied
    # rows here, reusing its birth and namespace relations on the setup.
    _need(type(events) is list and BEGIN < len(events) <= 22, "extent")
    times, values = [], []
    for i, row in enumerate(events):
        C.keys(row, ("seq", "ns", "kind", "value"), "cleanup_wait_event")
        C.uint(row["seq"], "cleanup_wait_seq", i, i)
        _need(row["kind"] == S.EVENTS[i], "kind")
        times.append(C.uint(row["ns"], "cleanup_wait_clock", times[-1] + 1 if times else 1))
        values.append(row["value"])
    _need(times[BEGIN] - times[0] < S.SETUP_NS and times[-1] - times[BEGIN] < S.CLEANUP_NS,
          "deadline")
    owner = S.S.observer(values[0], times[0])
    S.same(values[1], dict(values[0], subreaper=1), "armed")
    tasks = S.births(values[:BEGIN], times[:BEGIN], owner)
    S.same(values[BEGIN], ["C", "B", "A"], "cleanup")
    return tasks


def check_rows(events):
    """Check a complete-row prefix ending at cleanup, through drained inclusive."""
    tasks = _setup(events)
    owner = events[0]["value"]
    by_pid = {task["pid"]: role for role, task in tasks.items()}
    names, waits = [], []
    offer = None
    for row in events[BEGIN + 1:]:
        seq, kind, v = row["seq"], row["kind"], row["value"]
        if kind.startswith("signal_"):
            role = kind[-1]
            task = tasks[role]
            S.same(v, dict(pid=task["pid"], pidfd=task["pidfd"], signal=9, result=0), "signal")
            names.append("signal_" + ROLE[role])
        elif kind == "inner_exit":
            S.same(v, dict(offered=S.offer(tasks["B"], owner["uid"]), child=S.retired(tasks["C"])),
                   "inner_exit")
            offer = dict(seq=seq, operation="trace_B", offered=v["offered"])
            names.append("retire_T")
        elif kind == "wait":
            pid = S.S.pid(v["waited_pid"])
            role = by_pid.get(pid)
            if seq in (14, 17):
                _need(role == ("C" if seq == 14 else "B"), "tracer")
                phase = "trace"
            else:
                _need(role in ("A", "B"), "parent")
                phase = "direct" if role == "A" else "adopt"
            S.terminal(v, tasks[role], owner["pid"], owner["uid"], phase)
            operation = phase + "_" + role
            if seq == 17:
                S.same(offer["offered"], v["offered"], "pending_offer")
                offer = None
            names.append(BUNDLE[operation])
            waits.append(dict(seq=seq, operation=operation, result=[pid, v["status"]]))
        else:
            _need(kind == "drained", "drain")
            S.same(v, dict(observer=events[1]["value"],
                           handles={k: S.retired(t) for k, t in tasks.items()}), "drain")
            names.append("drain")
    # The language also rejects duplicate or out-of-order parent bundles.
    projection = prefix.project(prefix.ROWS, BEGIN, names)
    decoded = prefix.recover(prefix.ROWS, BEGIN, projection["ledger"], projection["phase"])
    S.same(decoded, {k: projection[k] for k in decoded}, "continuation")
    return dict(last_seq=events[-1]["seq"], rows=C.binding(C.canonical(events)),
                grouped_names=names, row_projection=projection, recorded_waits=waits,
                offer_at_row_boundary=offer, drain_recorded=projection["word_complete"])


def preserved(artifact_sha256):
    """Verify the archive separately from replay at each boundary."""
    reader = _sources()
    verification = archive.verify(archive.DIRECTORY, artifact_sha256)
    checked = C.parse(verification, 8192)
    raw, metadata = archive.inputs(archive.DIRECTORY, artifact_sha256)
    packet = archive.contents(raw)["packet/events.json"]
    S.same(C.binding(packet), checked["members"]["packet/events.json"], "events_binding")
    events = C.parse(packet, LIMIT)["events"]
    cuts = [check_rows(events[:end + 1]) for end in range(BEGIN, 22)]
    _need([r["last_seq"] for r in cuts if r["drain_recorded"]] == [21], "drain_extent")
    S.same([events[22]["kind"], events[22]["value"]], ["restored", events[0]["value"]], "restoration")
    report = C.canonical(dict(
        profile="b2_preserved_cleanup_rows_v0", reader=reader, dependencies=PINS,
        source_sha256=archive.SOURCE_SHA256, run_id=archive.RUN_ID, attempt=1,
        archive=C.binding(raw), verification_record=C.binding(verification), events=C.binding(packet),
        cuts=cuts, restored_at=22, actual_interruption_observed=False, boundary=S.BOUNDARY))
    _need(archive.inputs(archive.DIRECTORY, artifact_sha256) == (raw, metadata)
          and C.read_regular(archive.DIRECTORY / "verification_record_v0.json", 8192) == verification
          and _sources() == reader, "drift")
    return report


def _failure_context(d):
    # Abort runs after the primary failure. Its fields describe a different
    # interval and must never be used to complete the normal event prefix.
    for key in ("removal_pending", "restoration_pending"):
        _need(type(d[key]) is bool, "pending")
    errors = d["cleanup_failures"]
    _need(type(errors) is list and len(errors) <= 32 and
          all(type(e) is str and 0 < len(e) <= 256 for e in [d["first_failure"], *errors]), "errors")
    _need(not d["removal_pending"] or d["restoration_pending"], "restore_order")
    _need(not d["restoration_pending"] or errors, "missing_abort_failure")
    fallback = d["cleanup_waits"]
    _need(type(fallback) is list and len(fallback) <= 32, "fallback")
    for pair in fallback:
        _need(type(pair) is list and len(pair) == 2, "fallback_pair")
        S.S.pid(pair[0])
        C.uint(pair[1], "cleanup_wait_fallback_status", high=(1 << 31) - 1)
    _need(d["unjoined_stops"] == [], "unjoined")
    return {k: d[k] for k in ("cleanup_failures", "cleanup_waits", "removal_pending", "restoration_pending")}


def diagnose(d):
    """Interpret a selected failure inside consume(), before the next row."""
    C.keys(d, ("first_failure", "operation", "source_sha256", "run_sha256", "prediction", "cleanup_failures",
               "event_prefix", "stop_waits", "terminal_waits", "unjoined_stops", "cleanup_waits",
               "restoration_pending", "removal_pending", "authored_control_complete", "boundary"),
           "cleanup_wait_fields")
    _need(d["source_sha256"] == archive.SOURCE_SHA256 and d["prediction"] == S.PREDICTION
          and d["authored_control_complete"] is False, "scope")
    if d["run_sha256"] is not None:
        C.expected_digest(d["run_sha256"])
    S.same(d["boundary"], S.BOUNDARY, "boundary")
    fallback = _failure_context(d)
    events = d["event_prefix"]
    cut = check_rows(events)
    v = [e["value"] for e in events]
    S.same(d["stop_waits"], [[v[5]["pid"], v[5]["status"]], *v[8]["waits"], *v[10]["waits"]], "stops")
    operation = d["operation"]
    _need(type(operation) is str, "operation")
    phase = operation.removeprefix("after_")
    _need(phase in BUNDLE and BUNDLE[phase] in cut["row_projection"]["next_records"], "operation")
    pid = v[11]["tasks"][phase[-1]]["pid"]
    logged = d["terminal_waits"]
    seen = [w["result"] for w in cut["recorded_waits"]]
    _need(type(logged) is list and len(seen) <= len(logged) <= len(seen) + 1, "wait_count")
    S.same(logged[:len(seen)], seen, "logged_prefix")
    extra = logged[len(seen):]
    if operation.startswith("after_"):
        # consume() can enter this phase only after it has recorded and
        # checked the exact pid/status pair. No post-wait sample is implied.
        S.same(extra, [[pid, 9]], "returned_wait")
        state = "terminal_status_without_row"
    elif extra:
        S.same(extra, [[0, 0]], "empty_wait")
        state = "no_status_returned"
    else:
        state = "no_result_recorded"
    reason = d["first_failure"]
    if state == "no_status_returned":
        _need(reason == "native_entry_pid_namespace_consumption", "consumption_reason")
    else:
        _need(reason == "native_entry_subreaper_deadline" or re.fullmatch(r"os_errno_[1-9][0-9]{0,3}", reason),
              "failure_profile")
    return dict(first_failure=d["first_failure"], operation=operation, last_complete_row=cut,
                declared_run_sha256=d["run_sha256"], run_verified=False,
                wait_operation=phase, wait_result=extra[0] if extra else None, wait_state=state,
                reported_after_abort=fallback, fallback_verified=False, authored_control_complete=False,
                missing_row_reconstructed=False, recovery_authorized=False, boundary=S.BOUNDARY)


def diagnostic(path, diagnostic_sha256):
    reader = _sources()
    raw = C.read_regular(path, LIMIT)
    _need(S.sha(raw) == C.expected_digest(diagnostic_sha256), "digest")
    data = C.parse(raw, LIMIT)
    _need(C.canonical(data) == raw, "canonical")
    report = C.canonical(dict(profile="b2_interrupted_wait_diagnostic_v0",
                              diagnostic=C.binding(raw), reader=reader, dependencies=PINS,
                              source_sha256=archive.SOURCE_SHA256, **diagnose(data)))
    _need(C.read_regular(path, LIMIT) == raw and _sources() == reader, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    replay = actions.add_parser("preserved", allow_abbrev=False)
    replay.add_argument("--artifact-sha256", required=True)
    failure = actions.add_parser("diagnostic", allow_abbrev=False)
    failure.add_argument("--diagnostic-file", type=Path, required=True)
    failure.add_argument("--diagnostic-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.action == "preserved":
            raw = preserved(args.artifact_sha256)
        else:
            raw = diagnostic(args.diagnostic_file, args.diagnostic_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError,
            RuntimeError, zipfile.BadZipFile, zlib.error, EOFError) as exc:
        print(getattr(exc, "code", "cleanup_wait_invalid"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0 if args.action == "preserved" else 1


if __name__ == "__main__":
    raise SystemExit(main())
