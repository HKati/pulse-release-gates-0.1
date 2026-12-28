#!/usr/bin/env python3
"""Replay a fixed, staged Linux tracer/adopter control using recorded data only.

A tracer notification can leave the task's exit state with its real parent.
This profile deliberately holds that parent until after that observation.
It does not specify a wait count for an arbitrary native acquisition.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_subreaper_v0 as S

C, packets, sha = S.C, S.packets, S.sha
PROFILE = "b2_authored_traced_cleanup_v0"
BASE = "fe0dd22ccd3ff99aa152dbd01b8197fa23b61a41"
REPO = S.REPO
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_entry_traced_cleanup_v0.yml"
PINS = {
    **S.PINS,
    "tools/check_required_gate_idempotence_containment_entry_subreaper_v0.py":
        "7b3344cb3a2d27cbfe800f6ea22847fbcd83a27c96607ab926bac8cc3bad9e7d",
    "tools/record_required_gate_idempotence_containment_entry_subreaper_v0.py":
        "ab2481322e557fef8acba3d49cc1ef938acfa4eb23709281d1d8f740bdc9b5c6",
    WORKFLOW: "3a81a6aa6b9d2e4d718594296df2e711d9ca9a544e3d6b89bd82094bb3bf9775",
}
TOOLS = tuple("tools/" + action + "_required_gate_idempotence_containment_entry_traced_cleanup_v0.py"
              for action in ("record", "check"))
NAMES = ("events.json", "receipt.json")
BOUNDARY = dict(S.BOUNDARY, pid_namespace_teardown_verified=False, original_acquisition_authorized=False,
                runner_image_authenticated=False, traced_subject_qualification_complete=False)
EVENTS = ("before", "armed", "ready_A", "seize", "interrupt", "stop_A", "release",
          "resume_A", "birth_B", "resume_B", "birth_C", "joint", "cleanup",
          "signal_C", "wait", "signal_B", "wait", "wait", "signal_A", "wait", "wait",
          "drained", "restored")
OPTIONS, STOP, FORK = 0x0010001F, 0x80057F, 0x1057F
SETUP_NS, CLEANUP_NS = S.SETUP_NS, S.CLEANUP_NS


def need(condition, reason):
    C.need(condition, "traced_cleanup_" + reason)


def same(actual, expected, reason):
    need(C.canonical(actual) == C.canonical(expected), reason)


def source():
    files = {}
    for name in (*PINS, *TOOLS):
        raw = C.read_regular(C.ROOT / name, 262144)
        files[name] = C.binding(raw)
        if name in PINS:
            need(sha(raw) == PINS[name], "dependency")
    return sha(C.canonical(dict(profile=PROFILE, baseline=BASE, files=files)))


def check_source(pin):
    need(C.expected_digest(pin) == source(), "source")


def context(env, pin):
    fixed = dict(GITHUB_REPOSITORY=REPO, GITHUB_REPOSITORY_ID="1061766508",
                 GITHUB_REF="refs/heads/main", GITHUB_EVENT_NAME="workflow_dispatch",
                 GITHUB_ACTOR="HKati", GITHUB_TRIGGERING_ACTOR="HKati", GITHUB_RUN_ATTEMPT="1",
                 GITHUB_WORKFLOW_REF=REPO + "/" + WORKFLOW + "@refs/heads/main",
                 RUNNER_OS="Linux", RUNNER_ARCH="X64", ImageOS="ubuntu24",
                 PULSE_SOURCE_SHA256=C.expected_digest(pin), PULSE_ACKNOWLEDGEMENT="CHECK_B2_TRACED_CLEANUP_ONLY")
    need(all(env.get(k) == v for k, v in fixed.items()), "context")
    commit = env.get("GITHUB_SHA")
    need(type(commit) is str and re.fullmatch("[0-9a-f]{40}", commit) and
         commit == env.get("GITHUB_WORKFLOW_SHA") == env.get("PULSE_SOURCE_COMMIT"), "commit")
    ids = {k: env.get(k) for k in ("GITHUB_RUN_ID", "GITHUB_RUN_NUMBER")}
    need(all(type(v) is str and re.fullmatch("[1-9][0-9]{0,18}", v) for v in ids.values()), "run_id")
    version = env.get("ImageVersion")
    need(type(version) is str and re.fullmatch("[a-zA-Z0-9._+-]{1,96}", version), "image_version")
    return dict(fixed, **ids, ImageVersion=version, GITHUB_SHA=commit,
                GITHUB_WORKFLOW_SHA=commit, PULSE_SOURCE_COMMIT=commit)


def check_run(run, pin, run_pin):
    if run_pin is None:
        need(run is None, "unexpected_run")
        return
    need(type(run) is dict and sha(C.canonical(run)) == C.expected_digest(run_pin), "run_pin")
    same(run, context(run, pin), "context_fields")


def ordered(events):
    need(type(events) is list and len(events) == len(EVENTS), "event_count")
    times, values = [], []
    for i, row in enumerate(events):
        C.keys(row, ("seq", "ns", "kind", "value"), "traced_cleanup_event")
        C.uint(row["seq"], "traced_cleanup_seq", i, i)
        need(row["kind"] == EVENTS[i], "order")
        times.append(C.uint(row["ns"], "traced_cleanup_clock", times[-1]+1 if times else 1))
        values.append(row["value"])
    need(times[12]-times[0] < SETUP_NS and times[-1]-times[12] < CLEANUP_NS, "deadline")
    return values, times


def admission(task, parent, tracer, lo, hi, occupied, handles):
    C.keys(task, ("pid", "ppid", "start_ticks", "state", "tracer", "pidfd", "poll"),
           "traced_cleanup_sample")
    pid = S.pid(task["pid"])
    need(pid not in occupied, "pid_reuse")
    occupied.add(pid)
    C.uint(task["start_ticks"], "traced_cleanup_ticks", lo // S.TICK_NS, hi // S.TICK_NS)
    same([task["ppid"], task["tracer"], task["poll"]], [parent, tracer, 0], "lineage")
    need(task["state"] in (("t",) if tracer else ("S", "R")), "state")
    fd = task["pidfd"]
    C.keys(fd, ("device", "inode", "pid", "ns_pid"), "traced_cleanup_pidfd")
    dev = C.uint(fd["device"], "traced_cleanup_device")
    inode = C.uint(fd["inode"], "traced_cleanup_inode", 1)
    need((dev, inode) not in handles and all(other == dev for other, _ in handles), "handle")
    handles.add((dev, inode))
    same([fd["pid"], fd["ns_pid"]], [pid, pid], "handle_pid")
    return pid


def births(v, times, owner):
    occupied, handles = {owner, v[0]["ppid"]}, set()
    C.keys(v[2], ("sender", "sample"), "traced_cleanup_ready")
    ready = v[2]["sample"]
    pid = admission(ready, owner, 0, times[1], times[2], occupied, handles)
    same(v[2]["sender"], [pid, v[0]["uid"], v[0]["gid"]], "credentials")
    same(v[3], dict(pid=pid, options=OPTIONS, result=0), "seize")
    same(v[4], dict(pid=pid, result=0), "interrupt")
    tasks = {"A": dict(ready, state="t", tracer=owner)}
    same(v[5], dict(pid=pid, status=STOP, sample=tasks["A"]), "initial_stop")
    same(v[6], pid, "barrier")
    for index, parent, role in ((8, "A", "B"), (10, "B", "C")):
        pid = tasks[parent]["pid"]
        same(v[index-1], dict(pid=pid, signal=0, result=0), "resume")
        birth = v[index]
        C.keys(birth, ("waits", "child", "parent", "newborn"), "traced_cleanup_birth")
        task = birth["newborn"]
        child = admission(task, pid, owner, times[index-1], times[index], occupied, handles)
        same(birth["child"], child, "event_message")
        same(birth["parent"], tasks[parent], "parent_stop")
        pair = [[pid, FORK], [child, STOP]]
        need(C.canonical(birth["waits"]) in (C.canonical(pair), C.canonical(pair[::-1])), "birth_waits")
        tasks[role] = task
    same(v[11], tasks, "joint_stop")
    return tasks


def terminal(row, task, owner, uid, phase):
    pid, fd = task["pid"], task["pidfd"]
    offered = dict(pid=pid, uid=uid, signo=17, code=2, status=9)
    prior = None
    if phase == "trace":
        # The real parent is still stopped. A readable pidfd and a consumed
        # SIGKILL notification have left a zombie under that same parent.
        after = dict(task, state="Z", tracer=0, poll=1, peek={"errno": 10})
    else:
        if phase == "adopt":
            prior = dict(task, state="Z", tracer=0, poll=1, ppid=owner, peek=offered)
        after = dict(pidfd=dict(fd, pid=-1, ns_pid=-1), poll=17, peek={"errno": 10})
    same(row, dict(offered=offered, waited_pid=pid, status=9, prior=prior, after=after), "terminal")


def replay(events):
    v, times = ordered(events)
    owner = S.observer(v[0], times[0])
    armed = dict(v[0], subreaper=1)
    same(v[1], armed, "not_armed")
    tasks = births(v, times, owner)
    same(v[12], ["C", "B", "A"], "cleanup")
    traced, adopted, removed = [], [], []
    # Each stage admits the next signal only after the current obligations
    # are discharged. P_ALL can offer either outstanding task first.
    for index, role, orphan in ((13, "C", None), (15, "B", "C"), (18, "A", "B")):
        task = tasks[role]
        same(v[index], dict(pid=task["pid"], pidfd=task["pidfd"], signal=9, result=0), "signal")
        pending = {task["pid"]: (role, "direct" if role == "A" else "trace")}
        if orphan:
            need(orphan in traced and orphan not in removed, "adoption_order")
            pending[tasks[orphan]["pid"]] = (orphan, "adopt")
        for row in v[index+1:index+1+len(pending)]:
            C.keys(row, ("offered", "waited_pid", "status", "prior", "after"), "traced_cleanup_wait")
            pid = S.pid(row["waited_pid"])
            need(pid in pending, "unowned_or_duplicate_wait")
            name, phase = pending.pop(pid)
            terminal(row, tasks[name], owner, v[0]["uid"], phase)
            if phase == "trace":
                traced.append(name)
            else:
                if phase == "adopt":
                    adopted.append(name)
                removed.append(name)
        need(not pending, "pending_wait")
    need(traced == adopted == ["C", "B"] and sorted(removed) == ["A", "B", "C"], "incomplete")
    same(v[21], armed, "drain")
    same(v[22], v[0], "restoration")
    return dict(event_count=len(events), terminal_wait_count=len(traced)+len(removed),
                tracer_notifications=traced, adoptions=adopted, reaped=removed,
                setup_ns=times[12]-times[0], cleanup_ns=times[-1]-times[12],
                original_subreaper=v[0]["subreaper"])


def derive(raw, pin, run_pin=None):
    doc = C.parse(raw, 32768)
    need(C.canonical(doc) == raw, "canonical")
    C.keys(doc, ("profile", "source_sha256", "host", "events", "run"), "traced_cleanup_record")
    need(doc["profile"] == PROFILE and doc["source_sha256"] == C.expected_digest(pin), "selection")
    check_run(doc["run"], pin, run_pin)
    S.host(doc["host"])
    facts = replay(doc["events"])
    return C.canonical(dict(profile=PROFILE, source_sha256=pin, run_sha256=run_pin, events=C.binding(raw),
                            authored_control_complete=True, boundary=BOUNDARY, **facts))


def verify(directory, pin, receipt_sha256, run_pin=None):
    check_source(pin)
    C.expected_digest(receipt_sha256)
    files = packets.read_packet(directory, expected_names=NAMES)
    need(sha(files["receipt.json"]) == receipt_sha256, "external_receipt")
    result = derive(files["events.json"], pin, run_pin)
    need(result == files["receipt.json"], "receipt")
    check_source(pin)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("source", allow_abbrev=False)
    sub.add_parser("context", allow_abbrev=False)
    verify_parser = sub.add_parser("verify", allow_abbrev=False)
    verify_parser.add_argument("--packet-dir", required=True, type=Path)
    verify_parser.add_argument("--source-sha256", required=True)
    verify_parser.add_argument("--receipt-sha256", required=True)
    verify_parser.add_argument("--run-sha256")
    args = parser.parse_args(argv)
    try:
        if args.action == "source":
            print(source())
        elif args.action == "context":
            sys.stdout.buffer.write(C.canonical(context(os.environ, source())))
        else:
            sys.stdout.buffer.write(verify(args.packet_dir, args.source_sha256, args.receipt_sha256, args.run_sha256))
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        print(getattr(exc, "code", "traced_cleanup_rejected"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
