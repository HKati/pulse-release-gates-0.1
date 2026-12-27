#!/usr/bin/env python3
"""Replay one authored Linux subreaper control from data only.

Neither the packet nor its PIDs can select a process, executable or file.
A verified record is local development evidence, never authority.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_native_v0 as C
import required_gate_idempotence_containment_entry_native_observer_v0 as packets

PROFILE = "b2_authored_subreaper_v0"
BASE = "82ba64c18d96a89254cfb4632936700f83247b71"
REPO = "HKati/pulse-release-gates-0.1"
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_entry_subreaper_v0.yml"
PLAN = "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json"
PINS = {
    WORKFLOW: "f4792a1ee737971536d79fd333fd20acaf4b16e7645397fa31448a1e371fcd95",
    PLAN: "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0",
    "tools/required_gate_idempotence_containment_entry_native_v0.py":
        "3c4ec5fa061ba5ce51ddc7b969e1962b46d9a609a4b5b4f1d2d946c2a7d22620",
    "tools/required_gate_idempotence_containment_entry_native_observer_v0.py":
        "529a80ca99f0518e0ae4f4452d545026bd78626717a932db904cb5e7617dc151",
    "tools/required_gate_idempotence_containment_entry_capability_v0.py":
        "05540f877e94b829260a78183335d6e9987e2a3158971bf557711f04b0e1acbc",
}
TOOLS = tuple("tools/" + action + "_required_gate_idempotence_containment_entry_subreaper_v0.py"
              for action in ("record", "check"))
NAMES = ("events.json", "receipt.json")
ROLES = ("A", "B", "C")
EXITS = dict(A=41, B=42, C=43)
SETUP_NS, CLEANUP_NS = 30_000_000_000, 5_000_000_000
TICK_NS = 10_000_000
BOUNDARY = dict(C.BOUNDARY, step5c_complete=False, release_authorized=False,
                native_cleanup_verified=False, continuous_observation_established=False)
EVENTS = ("before", "armed", "fork_A", "ready_A", "allow_B", "fork_B", "ready_B",
          "allow_C", "fork_C", "ready_C", "finish_C", "zombie_C", "finish_B",
          "zombie_B", "adopt_C", "finish_A", "zombie_A", "adopt_B",
          "reap", "reap", "reap", "drained", "restored")


def need(condition, reason):
    C.need(condition, "subreaper_" + reason)


def same(observed, expected, reason):
    # JSON comparison must distinguish booleans from integers.
    need(C.canonical(observed) == C.canonical(expected), reason)


def sha(raw):
    return C.binding(raw)["sha256"]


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
                 PULSE_SOURCE_SHA256=C.expected_digest(pin), PULSE_ACKNOWLEDGEMENT="CHECK_B2_SUBREAPER_ONLY")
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


def pid(value):
    return C.uint(value, "subreaper_pid", 2, 4194304)


def observer(before, start):
    C.keys(before, ("pid", "ppid", "start_ticks", "uid", "gid", "subreaper", "sigchld_flags",
                    "sigchld_handler", "threads", "wait_errno"), "subreaper_observer")
    owner = pid(before["pid"])
    parent = C.uint(before["ppid"], "subreaper_parent", 1, 4194304)
    need(owner != parent, "parent")
    C.uint(before["start_ticks"], "subreaper_start", 1, start // TICK_NS)
    for k in ("uid", "gid"):
        C.uint(before[k], "subreaper_credentials", 1, 2**32-2)
    C.uint(before["subreaper"], "subreaper_bit", 0, 1)
    same([before[k] for k in ("sigchld_handler", "sigchld_flags", "threads", "wait_errno")],
         [0, 0, 1, 10], "initial_conditions")
    return owner


def host(value):
    C.keys(value, ("kernel", "glibc", "python", "machine", "ticks_per_second"), "subreaper_host")
    need(value["machine"] == "x86_64", "machine")
    C.uint(value["ticks_per_second"], "subreaper_ticks", 100, 100)
    for field, regex in (("kernel", r"[0-9][A-Za-z0-9.+_-]{0,127}"), ("glibc", r"2\.[0-9]{1,3}"),
                         ("python", r"3\.1[1-4]\.[0-9]{1,3}")):
        need(type(value[field]) is str and re.fullmatch(regex, value[field]), "host_version")


def ordered(events):
    need(type(events) is list and len(events) == len(EVENTS), "event_count")
    previous = 0
    values, times = [], []
    for i, (row, kind) in enumerate(zip(events, EVENTS, strict=True)):
        C.keys(row, ("seq", "ns", "kind", "value"), "subreaper_event")
        C.uint(row["seq"], "subreaper_seq", i, i)
        need(row["kind"] == kind, "order")
        previous = C.uint(row["ns"], "subreaper_clock", previous+1)
        values.append(row["value"])
        times.append(previous)
    # The cleanup clock starts before the first exit token is sent.
    need(times[10] - times[0] < SETUP_NS and times[-1] - times[10] < CLEANUP_NS, "deadline")
    return values, times


def exited(task, uid, role):
    return dict(pid=task["pid"], uid=uid, signo=17, code=1, status=EXITS[role])


def replay(events):
    v, times = ordered(events)
    before = v[0]
    owner = observer(before, times[0])
    armed = dict(before, subreaper=1)
    same(v[1], armed, "not_armed")
    occupied = {owner, before["ppid"]}
    handles = set()
    tasks = {}
    uid, gid = before["uid"], before["gid"]
    parent = owner
    for role, index in zip(ROLES, (2, 5, 8), strict=True):
        born, ready = v[index:index+2]
        C.keys(born, ("pid", "sender"), "subreaper_birth")
        child = pid(born["pid"])
        need(child not in occupied, "pid_reuse")
        occupied.add(child)
        if role == "A":
            same(born["sender"], None, "direct_fork")
        else:
            same(v[index-1], parent, "barrier")
            same(born["sender"], [parent, uid, gid], "birth_sender")
        C.keys(ready, ("sender", "sample"), "subreaper_ready")
        same(ready["sender"], [child, uid, gid], "ready_sender")
        task = ready["sample"]
        C.keys(task, ("pid", "ppid", "start_ticks", "state", "pidfd", "poll", "peek"), "subreaper_task")
        C.uint(task["start_ticks"], "subreaper_birth_ticks",
               times[index-1] // TICK_NS, times[index] // TICK_NS)
        need(task["state"] in ("R", "S"), "live_state")
        fd = task["pidfd"]
        C.keys(fd, ("device", "inode", "pid", "ns_pid"), "subreaper_fdinfo")
        device = C.uint(fd["device"], "subreaper_device")
        inode = C.uint(fd["inode"], "subreaper_inode", 1)
        need((device, inode) not in handles, "pidfd_reuse")
        if tasks:
            need(device == tasks["A"]["pidfd"]["device"], "pidfd_device")
        handles.add((device, inode))
        same([fd["pid"], fd["ns_pid"]], [child, child], "pidfd_owner")
        # A is waitable by the observer. B and C initially have other parents.
        same([task["pid"], task["ppid"], task["poll"], task["peek"]],
             [child, parent, 0, None if role == "A" else {"errno": 10}], "live")
        tasks[role] = task
        parent = child

    for role, index in (("C", 10), ("B", 12), ("A", 15)):
        task = tasks[role]
        same(v[index], task["pid"], "exit_token")
        expected = exited(task, uid, role) if role == "A" else {"errno": 10}
        same(v[index+1], dict(task, state="Z", poll=1, peek=expected), "zombie")
    for role, index in (("C", 14), ("B", 17)):
        task = tasks[role]
        same(v[index], dict(task, ppid=owner, state="Z", poll=1,
                            peek=exited(task, uid, role)), "adoption")

    # The kernel can offer any outstanding direct child first. Consume the
    # specific PID observed by P_ALL and require the same retained pidfd.
    remaining = dict(tasks)
    order = []
    for row in v[18:21]:
        need(type(row) is dict and type(row.get("role")) is str and row["role"] in remaining,
             "duplicate_or_unknown_reap")
        role = row["role"]
        task = remaining.pop(role)
        order.append(role)
        same(row, dict(role=role, offered=exited(task, uid, role), waited_pid=task["pid"],
                       status=EXITS[role] << 8, poll=17, peek={"errno": 10},
                       pidfd=dict(task["pidfd"], pid=-1, ns_pid=-1)), "final_removal")
    same(v[21], armed, "drain")
    same(v[22], before, "restoration")
    return dict(adoptions=["C", "B"], reaped=order, setup_ns=times[10]-times[0],
                cleanup_ns=times[-1]-times[10], original_subreaper=before["subreaper"])


def derive(raw, pin, run_pin=None):
    doc = C.parse(raw, 32768)
    need(C.canonical(doc) == raw, "canonical")
    C.keys(doc, ("profile", "source_sha256", "host", "events", "run"), "subreaper_record")
    need(doc["profile"] == PROFILE and doc["source_sha256"] == C.expected_digest(pin), "selection")
    check_run(doc["run"], pin, run_pin)
    host(doc["host"])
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
        print(getattr(exc, "code", "subreaper_rejected"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
