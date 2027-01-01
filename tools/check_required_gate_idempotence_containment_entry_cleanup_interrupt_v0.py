#!/usr/bin/env python3
"""Replay paired self-interruptions as inert data. No process access via recorded PIDs."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_forecast_v0 as F

C = F.C
PROFILE = "b2_direct_child_interrupt_v0"
RECORDER = "tools/record_required_gate_idempotence_containment_entry_cleanup_interrupt_v0.py"
BASE = "4ec7b42aa4d7020a403b34b32f21a56bfbfe40ed613e0017c84846bbcfabbd8f"
LIMIT = 131072
# Repeat both cuts for each schedule. Reverse their order on alternate pairs.
CASES = (*F.PLAN, ("B", 5), ("A", 5))
PLAN = tuple((role, z, side) for i, (role, z) in enumerate(CASES)
             for side in (("after", "before") if i % 2 else ("before", "after")))
BOUNDARY = dict(F.BOUNDARY, wrapper_control_only=True, syscall_eintr_observed=False,
                interrupted_cleanup_verified=False)
WAIT = dict(op="waitpid", pid=-1, flags=0x40000001)
NO_CHILD = dict(errno=10)


def need(condition, reason):
    C.need(condition, "cleanup_interrupt_" + reason)


def same(value, expected, reason):
    need(C.canonical(value) == C.canonical(expected), reason)


def source():
    need(F.source() == BASE, "base")
    return F.S.sha(C.canonical(dict(profile=PROFILE, base=BASE, plan=PLAN,
        reader=C.binding(C.read_regular(Path(__file__).resolve(), 262144)),
        recorder=C.binding(C.read_regular(C.ROOT / RECORDER, 262144)))))


def tick(value, previous):
    return C.uint(value, "interrupt_clock", previous + 1)


def _prefix(row, tasks, receipt):
    calls = row["prefix"]
    need(type(calls) is list and len(calls) == 5, "prefix_length")
    stamp = row["ready"]
    observed = []
    for c in calls:
        C.keys(c, ("begin", "end", "call", "outcome"), "interrupt_op")
        stamp = tick(c["end"], tick(c["begin"], stamp))
        observed.append([c["call"], c["outcome"]])
    # Infer z and the target from completed events before checking the schedule.
    empty = C.canonical([WAIT, dict(returned=[0, 0])])
    z = 0
    while z < 5 and C.canonical(observed[z]) == empty:
        z += 1
    sequence = [[WAIT, dict(returned=[0, 0])] for _ in range(z)]
    sequence.extend([[WAIT, dict(returned=receipt)], [WAIT, dict(raised="ChildProcessError", errno=10)]])
    sequence.extend([dict(op="removal", outer_pid=tasks[r]["pid"]), dict(returned=F.S.retired(tasks[r]))]
                    for r in "ABC")
    sequence.append([dict(op="peek", kind=0, target=0), dict(returned=NO_CHILD)])
    same(observed, sequence[:5], "prefix")
    available = tick(row["available"], tick(row["release"], calls[z-1]["end"] if z else row["ready"]))
    if z < 5:
        need(available < calls[z]["begin"], "availability")
    forecasts = row["forecasts"]
    need(type(forecasts) is list and len(forecasts) == 5-z, "forecasts")
    for j, choice in enumerate(forecasts):
        C.keys(choice, ("ns", "prediction"), "interrupt_prediction")
        freeze = tick(choice["ns"], calls[z+j]["end"])
        if z+j < 4:
            need(freeze < calls[z+j+1]["begin"], "late")
        same(choice["prediction"], dict(phase=j, global_echild_seen=j > 0, next_call=F.TARGETS[j]),
             "prediction")
    return z, sequence[5], forecasts[-1]["ns"] if forecasts else available


def _edge(row, owner, expected, previous):
    edge = row["edge"]
    C.keys(edge, ("begin", "call", "observation", "sent", "delivery"), "interrupt_edge")
    stamp = tick(edge["begin"], previous)
    same(edge["call"], expected[0], "target")
    witness = edge["observation"]
    seen = witness is not None
    if seen:
        C.keys(witness, ("ns", "outcome"), "interrupt_witness")
        stamp = tick(witness["ns"], stamp)
        same(witness["outcome"], expected[1], "result")
    delivery = edge["delivery"]
    C.keys(delivery, ("number", "pid", "ns", "outcome_seen"), "interrupt_signal")
    received = tick(delivery["ns"], tick(edge["sent"], stamp))
    same(delivery, dict(number=10, pid=owner, ns=received, outcome_seen=seen), "delivery")
    return seen, tick(row["unwound"], received)


def _survey(row, before, pending, receipt, outstanding, previous):
    survey = row["survey"]
    C.keys(survey, ("begin", "handles", "peek", "end"), "interrupt_survey")
    stamp = tick(survey["end"], tick(survey["begin"], previous))
    handles = {r: F.S.retired(row["tasks"][r]) for r in "ABC"}
    offer = NO_CHILD
    if outstanding:
        pid = receipt[0]
        offer = dict(pid=pid, uid=before["uid"], signo=17, code=1, status=0)
        live = row["tasks"][pending]["pidfd"]
        handles[pending] = dict(poll=1, pidfd=dict(live, ns_pid=[pid]), peek=offer)
    same(survey["handles"], handles, "handles")
    same(survey["peek"], offer, "peek")
    if outstanding:
        C.keys(row["reap"], ("result", "ns"), "interrupt_reap")
        same(row["reap"]["result"], receipt, "reap")
        stamp = tick(row["reap"]["ns"], stamp)
    else:
        need(row["reap"] is None, "extra_reap")
    same(row["after"], before, "endpoint")
    return tick(row["end"], stamp)


def _trial(row, slot, before, previous, occupied, handles):
    C.keys(row, ("slot", "start", "tasks", "prior", "ready", "release", "available", "prefix",
                 "forecasts", "edge", "unwound", "outer", "survey", "reap", "after", "end"),
           "interrupt_trial")
    same(row["slot"], slot, "slot")
    start = tick(row["start"], previous)
    ready = tick(row["ready"], start)
    tasks = row["tasks"]
    C.keys(tasks, "ABC", "interrupt_tasks")
    pids = {r: F.S.T.admission(tasks[r], before["pid"], 0, start, ready, occupied, handles)
            for r in "ABC"}
    ticks = [tasks[r]["start_ticks"] for r in "ABC"]
    need(ticks == sorted(ticks), "birth_order")
    pending, budget, when = PLAN[slot]
    other = "B" if pending == "A" else "A"
    same(row["prior"], [[pids["C"], 0], [pids[other], 0]], "prior")
    receipt = [pids[pending], 0]
    z, expected, stamp = _prefix(row, tasks, receipt)
    seen, unwound = _edge(row, before["pid"], expected, stamp)
    need(z == budget and seen == (when == "after"), "schedule")
    same(row["outer"], dict(waits=[receipt] if z < 5 else [], pending=True, changed=False, errors=[]), "outer")
    end = _survey(row, before, pending, receipt, z == 5 and not seen, unwound)
    need(end - start < F.S.CLEANUP_NS, "deadline")

    # Project actual, validated observations. No slot, clocks, IDs or intervention label.
    roles = {pid: role for role, pid in pids.items()}
    edge_call = row["edge"]["call"]
    target = ("removal_" + roles[edge_call["outer_pid"]] if edge_call["op"] == "removal"
              else edge_call["op"] + "_all")
    if z < 5:
        same(row["forecasts"][-1]["prediction"]["next_call"], target, "sixth")
    survey = row["survey"]
    projection = dict(pending=pending, entered=len(row["prefix"])+1,
                      waits=[[roles[p], status] for p, status in row["outer"]["waits"]],
                      polls=[survey["handles"][r]["poll"] for r in "ABC"],
                      offer=roles[survey["peek"]["pid"]] if "pid" in survey["peek"] else None)
    return end, dict(slot=slot, empty_waits=z, sixth=target, outcome_seen=seen, projection=projection)


def replay(raw, pin):
    packet = C.parse(raw, LIMIT)
    need(C.canonical(packet) == raw, "canonical")
    C.keys(packet, ("profile", "source_sha256", "host", "before", "trials", "boundary"), "interrupt_packet")
    need(packet["profile"] == PROFILE and packet["source_sha256"] == C.expected_digest(pin), "profile")
    same(packet["boundary"], BOUNDARY, "boundary")
    F.S.S.host(packet["host"])
    rows = packet["trials"]
    need(type(rows) is list and len(rows) == len(PLAN), "batch")
    before = packet["before"]
    need(type(rows[0]) is dict and "start" in rows[0], "first_trial")
    owner = F.S.S.observer(before, C.uint(rows[0]["start"], "interrupt_start", 1))
    occupied, handles = {owner, before["ppid"]}, set()
    last, results = 0, []
    for slot, row in enumerate(rows):
        last, result = _trial(row, slot, before, last, occupied, handles)
        results.append(result)
    pairs = list(zip(results[::2], results[1::2]))
    for a, b in pairs:
        need(a["sixth"] == b["sixth"] and a["outcome_seen"] != b["outcome_seen"], "pair")
        need((a["projection"] == b["projection"]) == (a["empty_waits"] < 5), "contrast")
    scored = [r for r in results if r["empty_waits"] < 5]
    for role in "AB":
        group = [r for r in scored if r["projection"]["pending"] == role]
        need(len({C.canonical(r["projection"]) for r in group}) == 1, "summary")
        need(len({(r["sixth"], r["outcome_seen"]) for r in group}) == 10, "coverage")
    return dict(profile=PROFILE, source_sha256=pin, packet=C.binding(raw), results=results,
                wrapper_stops=len(results), forecasts_at_six=len(scored),
                equal_projection_pairs=sum(a["projection"] == b["projection"] for a, b in pairs),
                consuming_pairs=sum(a["empty_waits"] == 5 for a, b in pairs), boundary=BOUNDARY)


def verify(path, pin, digest):
    need(source() == C.expected_digest(pin), "source")
    raw = C.read_regular(path, LIMIT)
    need(F.S.sha(raw) == C.expected_digest(digest), "digest")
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
        print(getattr(exc, "code", "cleanup_interrupt_invalid"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
