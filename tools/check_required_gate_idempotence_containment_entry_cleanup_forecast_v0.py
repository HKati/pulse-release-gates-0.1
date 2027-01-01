#!/usr/bin/env python3
"""Replay the fixed direct-child calibration from data. Never follow a recorded PID."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_pid_namespace_v0 as S

C = S.C
PROFILE = "b2_direct_child_forecast_v0"
RECORDER = "tools/record_required_gate_idempotence_containment_entry_cleanup_forecast_v0.py"
BASE = "232fcd3475236e5f7e673925f492ff9dbecf3f3ddc1c47282660aae3954acc36"
LIMIT = 65536
# Outstanding direct child and number of empty waits. Never pass a slot to the predictor.
PLAN = (("B", 2), ("A", 0), ("A", 3), ("B", 4), ("A", 1),
        ("B", 0), ("B", 3), ("A", 4), ("B", 1), ("A", 2))
TARGETS = ("waitpid_all", "removal_A", "removal_B", "removal_C", "peek_all")
BOUNDARY = dict(S.BOUNDARY, direct_child_control_only=True, actual_interruption_observed=False,
                same_attempt_authenticated=False, pid_namespace_teardown_verified=False,
                fallback_verified=False, recovery_authorized=False)


def need(condition, reason):
    C.need(condition, "cleanup_forecast_" + reason)


def same(value, expected, reason):
    need(C.canonical(value) == C.canonical(expected), reason)


def source():
    S.check_source(BASE)
    return S.sha(C.canonical(dict(profile=PROFILE, base=BASE, plan=PLAN,
        reader=C.binding(C.read_regular(Path(__file__).resolve(), 262144)),
        recorder=C.binding(C.read_regular(C.ROOT / RECORDER, 262144)))))


def _ns(value, previous):
    return C.uint(value, "forecast_clock", previous + 1)


def _trial(trial, slot, before, previous, occupied, handles):
    C.keys(trial, ("slot", "start", "ready", "tasks", "prior", "release", "available",
                   "calls", "forecasts", "waits", "after", "end"), "forecast_trial")
    same(trial["slot"], slot, "slot")
    start = _ns(trial["start"], previous)
    ready = _ns(trial["ready"], start)
    tasks = trial["tasks"]
    C.keys(tasks, "ABC", "forecast_tasks")
    pids = {r: S.T.admission(tasks[r], before["pid"], 0, start, ready, occupied, handles)
            for r in "ABC"}
    ticks = [tasks[r]["start_ticks"] for r in "ABC"]
    need(ticks == sorted(ticks), "birth_order")
    pending, budget = PLAN[slot]
    other = "B" if pending == "A" else "A"
    same(trial["prior"], [[pids["C"], 0], [pids[other], 0]], "prior")
    receipt = [pids[pending], 0]
    same(trial["waits"], [receipt], "receipts")
    calls = trial["calls"]
    need(type(calls) is list and 6 <= len(calls) <= 10, "count")
    outcomes = []
    stamp = ready
    for event in calls:
        C.keys(event, ("begin", "end", "call", "outcome"), "forecast_event")
        stamp = _ns(event["end"], _ns(event["begin"], stamp))
        outcomes.append([event["call"], event["outcome"]])
    # Determine the cut from the measured returns, independently of the plan.
    wait = dict(op="waitpid", pid=-1, flags=0x40000001)
    empty = [wait, dict(returned=[0, 0])]
    z = 0
    while z < len(calls) and C.canonical(outcomes[z]) == C.canonical(empty):
        z += 1
    need(z == budget and len(calls) == z + 6, "empty")
    release = _ns(trial["release"], calls[z-1]["end"] if z else ready)
    available = _ns(trial["available"], release)
    need(available < calls[z]["begin"], "barrier")
    expected = [[wait, dict(returned=receipt)], [wait, dict(raised="ChildProcessError", errno=10)]]
    for role in "ABC":
        expected.append([dict(op="removal", outer_pid=pids[role]), dict(returned=S.retired(tasks[role]))])
    expected.append([dict(op="peek", kind=0, target=0), dict(returned={"errno": 10})])
    same(outcomes[z:], expected, "sequence")

    # Score the predictions only after validating the entire independent target sequence.
    forecasts = trial["forecasts"]
    need(type(forecasts) is list and len(forecasts) == 5, "forecasts")
    for j, choice in enumerate(forecasts):
        n = z + 2 + j
        C.keys(choice, ("ns", "prediction"), "forecast_choice")
        freeze = _ns(choice["ns"], calls[n-2]["end"])
        need(freeze < calls[n-1]["begin"], "late")
        same(choice["prediction"], dict(phase=j, next_call=TARGETS[j],
                                         global_echild_seen=j > 0), "prediction")
    same(trial["after"], before, "endpoint")
    end = _ns(trial["end"], stamp)
    need(end - start < S.CLEANUP_NS, "deadline")
    return end, dict(slot=slot, pending=pending, empty_waits=z,
                     sixth_call=TARGETS[4-z], global_echild_before_sixth=z < 4)


def replay(raw, pin):
    packet = C.parse(raw, LIMIT)
    need(C.canonical(packet) == raw, "canonical")
    C.keys(packet, ("profile", "source_sha256", "host", "before", "trials", "boundary"), "forecast_fields")
    need(packet["profile"] == PROFILE and packet["source_sha256"] == C.expected_digest(pin), "profile")
    same(packet["boundary"], BOUNDARY, "boundary")
    S.S.host(packet["host"])
    rows = packet["trials"]
    need(type(rows) is list and len(rows) == len(PLAN), "batch")
    before = packet["before"]
    owner = S.S.observer(before, C.uint(rows[0]["start"], "forecast_start", 1))
    occupied, handles = {owner, before["ppid"]}, set()
    last, results = 0, []
    for slot, trial in enumerate(rows):
        last, result = _trial(trial, slot, before, last, occupied, handles)
        results.append(result)
    return dict(profile=PROFILE, source_sha256=pin, packet=C.binding(raw), results=results,
                forecasts_checked=5*len(results), distinct_sixth_calls=len({r["sixth_call"] for r in results}),
                boundary=BOUNDARY)


def verify(path, pin, digest):
    need(source() == C.expected_digest(pin), "source")
    raw = C.read_regular(path, LIMIT)
    need(S.sha(raw) == C.expected_digest(digest), "digest")
    report = C.canonical(replay(raw, pin))
    need(C.read_regular(path, LIMIT) == raw and source() == pin, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--print-source", action="store_true")
    parser.add_argument("--packet-file", type=Path)
    parser.add_argument("--source-sha256")
    parser.add_argument("--packet-sha256")
    args = parser.parse_args(argv)
    values = (args.packet_file, args.source_sha256, args.packet_sha256)
    try:
        if args.print_source:
            need(all(v is None for v in values), "mixed_arguments")
            print(source())
        else:
            need(all(v is not None for v in values), "missing_arguments")
            sys.stdout.buffer.write(verify(*values))
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_forecast_invalid"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
