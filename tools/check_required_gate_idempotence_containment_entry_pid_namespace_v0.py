#!/usr/bin/env python3
"""Replay the three-task PID namespace control. All process data are inert.

Test the predeclared prediction at B's terminal offer, before the observer
consumes it. Check the same C handle before and after the intervention.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_traced_cleanup_v0 as T

S, C, packets, sha = T.S, T.C, T.packets, T.sha
PROFILE = "b2_authored_pid_namespace_v0"
BASE = "d6f1b23b486a0c3fa797d2e6b9a2a8ebef083c0d"
REPO = T.REPO
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_entry_pid_namespace_v0.yml"
PINS = {
    **T.PINS,
    "tools/check_required_gate_idempotence_containment_entry_traced_cleanup_v0.py":
        "3321b7a3ca1154d216de7effaa6e6dc69e725d53ed0f4f4d09d399b0590a4b55",
    "tools/record_required_gate_idempotence_containment_entry_traced_cleanup_v0.py":
        "c952bce7d844ccd4edcaba6e4959479f7bacbfc74e066d0393c1d4b0754a968f",
    WORKFLOW: "a15d2864dfc401cb6dcce0130b5158b6e3db6a00923e11b434ab8125d3337eeb",
}
TOOLS = tuple("tools/" + action + "_required_gate_idempotence_containment_entry_pid_namespace_v0.py"
              for action in ("record", "check"))
NAMES = T.NAMES
BOUNDARY = dict(T.BOUNDARY, namespace_object_destruction_verified=False)
PREDICTION = "C_retired_at_B_terminal_offer_without_outer_parent_wait_v0"
OPTIONS, STOP, FORK = T.OPTIONS, T.STOP, T.FORK
FLAGS = 0x30000000  # CLONE_NEWUSER | CLONE_NEWPID
SETUP_NS, CLEANUP_NS = T.SETUP_NS, T.CLEANUP_NS
EVENTS = (*T.EVENTS[:16], "inner_exit", "wait", "signal_A", "wait", "wait", "drained", "restored")


def need(condition, reason):
    C.need(condition, "pid_namespace_" + reason)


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
                 PULSE_SOURCE_SHA256=C.expected_digest(pin), PULSE_ACKNOWLEDGEMENT="CHECK_B2_PID_NAMESPACE_ONLY")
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
        C.keys(row, ("seq", "ns", "kind", "value"), "pid_namespace_event")
        C.uint(row["seq"], "pid_namespace_seq", i, i)
        need(row["kind"] == EVENTS[i], "order")
        times.append(C.uint(row["ns"], "pid_namespace_clock", times[-1]+1 if times else 1))
        values.append(row["value"])
    need(times[12]-times[0] < SETUP_NS and times[-1]-times[12] < CLEANUP_NS, "deadline")
    return values, times


def admission(task, parent, tracer, lo, hi, occupied, handles, role, before):
    # Reuse the outer identity rules only after checking the complete vectors.
    C.keys(task, ("pid", "ppid", "state", "tracer", "start_ticks", "pidfd", "poll",
                  "nspid", "nstgid", "uids", "gids"), "pid_namespace_task")
    pid = S.pid(task["pid"])
    vector = [pid]
    if role == "B":
        vector.append(1)
    if role == "C":
        need(type(task["nspid"]) is list and len(task["nspid"]) == 2, "inner_child")
        vector.append(S.pid(task["nspid"][1]))
    fd = task["pidfd"]
    C.keys(fd, ("pid", "ns_pid", "device", "inode"), "pid_namespace_handle")
    same([task["nspid"], task["nstgid"], fd["ns_pid"]], [vector]*3, "pid_vectors")
    same([task["uids"], task["gids"]], [[before["uid"]]*4, [before["gid"]]*4], "ids")
    outer = {k: task[k] for k in ("pid", "ppid", "state", "tracer", "start_ticks", "poll")}
    outer["pidfd"] = dict(fd, ns_pid=vector[0])
    return T.admission(outer, parent, tracer, lo, hi, occupied, handles)


def topology(rows, handles):
    C.keys(rows, ("observer", "A", "B", "C"), "pid_namespace_roster")
    for row in rows.values():
        C.keys(row, ("pid", "pid_for_children", "user"), "pid_namespace_objects")
        for pair in row.values():
            need(type(pair) is list and len(pair) == 2, "handle_shape")
            C.uint(pair[0], "pid_namespace_device", 1)
            C.uint(pair[1], "pid_namespace_inode", 1)
    outer, inner = rows["observer"], rows["B"]
    objects = (outer["pid"], inner["pid"], outer["user"], inner["user"])
    need(len({p[0] for p in objects}) == 1 and len({p[1] for p in objects}) == 4, "alias")
    need(handles.isdisjoint(tuple(pair) for pair in objects), "pidfd_namespace_alias")
    same(outer["pid_for_children"], outer["pid"], "observer_children")
    same(inner["pid_for_children"], inner["pid"], "inner_children")
    same(rows["A"], dict(inner, pid=outer["pid"]), "outer_parent")
    same(rows["C"], inner, "child_namespace")


def births(v, times, owner):
    occupied, handles = {owner, v[0]["ppid"]}, set()
    C.keys(v[2], ("sender", "sample", "unshare_flags", "result"), "pid_namespace_ready")
    ready = v[2]["sample"]
    pid = admission(ready, owner, 0, times[1], times[2], occupied, handles, "A", v[0])
    same([v[2]["unshare_flags"], v[2]["result"]], [FLAGS, 0], "unshare")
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
        C.keys(birth, ("waits", "child", "parent", "newborn"), "pid_namespace_birth")
        task = birth["newborn"]
        child = admission(task, pid, owner, times[index-1], times[index], occupied, handles, role, v[0])
        same(birth["child"], child, "event_message")
        same(birth["parent"], tasks[parent], "parent_stop")
        pair = [[pid, FORK], [child, STOP]]
        need(C.canonical(birth["waits"]) in (C.canonical(pair), C.canonical(pair[::-1])), "birth_waits")
        tasks[role] = task
    C.keys(v[11], ("tasks", "namespaces"), "pid_namespace_joint")
    same(v[11]["tasks"], tasks, "joint")
    topology(v[11]["namespaces"], handles)
    return tasks


def offer(task, uid):
    return dict(pid=task["pid"], uid=uid, signo=17, code=2, status=9)


def retired(task):
    return dict(poll=17, pidfd=dict(task["pidfd"], pid=-1, ns_pid=[-1]), peek={"errno": 10})


def terminal(row, task, owner, uid, phase):
    offered = offer(task, uid)
    zombie = dict(task, state="Z", tracer=0, poll=1)
    prior = dict(zombie, ppid=owner, peek=offered) if phase == "adopt" else None
    after = dict(zombie, peek={"errno": 10}) if phase == "trace" else retired(task)
    same(row, dict(offered=offered, waited_pid=task["pid"], status=9,
                   prior=prior, after=after), "terminal")


def replay(events):
    v, times = ordered(events)
    owner = S.observer(v[0], times[0])
    uid = v[0]["uid"]
    armed = dict(v[0], subreaper=1)
    same(v[1], armed, "not_armed")
    tasks = births(v, times, owner)
    same(v[12], ["C", "B", "A"], "cleanup")
    for idx, role in ((13, "C"), (15, "B"), (18, "A")):
        task = tasks[role]
        same(v[idx], dict(pid=task["pid"], pidfd=task["pidfd"], signal=9, result=0), "signal")
    terminal(v[14], tasks["C"], owner, uid, "trace")
    # At B's outstanding offer check the same C handle, before consuming B.
    same(v[16], dict(offered=offer(tasks["B"], uid), child=retired(tasks["C"])), "inner_exit")
    terminal(v[17], tasks["B"], owner, uid, "trace")
    pending = {tasks[role]["pid"]: role for role in ("A", "B")}
    final = []
    for row in v[19:21]:
        C.keys(row, ("offered", "waited_pid", "status", "prior", "after"), "pid_namespace_wait")
        pid = S.pid(row["waited_pid"])
        need(pid in pending, "unowned_or_duplicate_wait")
        role = pending.pop(pid)
        terminal(row, tasks[role], owner, uid, "direct" if role == "A" else "adopt")
        final.append(role)
    need(not pending, "undrained")
    same(v[21], dict(observer=armed, handles={k: retired(t) for k, t in tasks.items()}), "drain")
    same(v[22], v[0], "restoration")
    return dict(event_count=len(events), prediction=PREDICTION, prediction_matched_in_record=True,
                terminal_wait_count=sum(row["kind"] == "wait" for row in events),
                tracer_notifications=["C", "B"], adoptions=["B"], outer_parent_waits=final,
                retired_at_B_offer=["C"], retired_handles=sorted(tasks), outstanding_tasks=0,
                setup_ns=times[12]-times[0], cleanup_ns=times[-1]-times[12],
                original_subreaper=v[0]["subreaper"])


def derive(raw, pin, run_pin=None):
    doc = C.parse(raw, 32768)
    need(C.canonical(doc) == raw, "canonical")
    C.keys(doc, ("profile", "source_sha256", "host", "events", "run"), "pid_namespace_record")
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
        print(getattr(exc, "code", "pid_namespace_rejected"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
