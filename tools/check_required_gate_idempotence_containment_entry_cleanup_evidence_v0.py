#!/usr/bin/env python3
"""Check authored wait and pidfd observations against a staged packet.

This opt-in reader consumes inert files only. A matching supplement establishes
consistency within a development example. It cannot authenticate a live run.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_cleanup_order_v0 as order

C, core = order.C, order.core
PROFILE = "b2_authored_cleanup_evidence_v0"
READER = "tools/check_required_gate_idempotence_containment_entry_cleanup_evidence_v0.py"
LIMIT = 32768
ROLES = ("L", "R", "T")
FIXED = ("signal_T", "trace_T", "readable_T", "signal_R", "retire_T",
         "trace_R", "readable_R", "signal_L")
CHAINS = (("parent_L", "retire_L"), ("adopt_R", "parent_R", "retire_R"))


def need(ok, reason):
    C.need(ok, "cleanup_evidence_" + reason)


def same(actual, expected, reason):
    # Reject JSON true in place of 1, including inside nested namespace vectors.
    need(C.canonical(actual) == C.canonical(expected), reason)


def _fdinfo(raw, vector):
    fields = {}
    for line in C.unhex(raw).decode("ascii").splitlines():
        key, sep, value = line.partition(":")
        need(sep and key and key == key.strip() and key not in fields, "fdinfo")
        fields[key] = value.strip()
    need(fields.get("Pid") == str(vector[0]) and
         fields.get("NSpid", "").split() == list(map(str, vector)), "fdinfo_vector")
    values = []
    for key in ("mnt_id", "ino"):
        text = fields.get(key, "")
        need(re.fullmatch(r"[1-9][0-9]{0,19}", text), "fdinfo_" + key)
        values.append(C.uint(int(text), "cleanup_evidence_fdinfo_number", 1))
    return values


def _joint(events, record, witness):
    # The supplementary device number is a declaration at acquisition.
    # Never infer it from mnt_id.
    roles = record["analysis"]["control"]["roles"]
    C.keys(roles, ROLES, "cleanup_evidence_roles")
    acquisitions = {}
    checkpoints = []
    for row in events:
        if row["kind"] == "joint_checkpoint":
            checkpoints.append(row)
        if row["kind"] == "control" and row["control"]["op"] in ("spawn", "acquire"):
            pid = row["control"]["pid"]
            need(pid not in acquisitions, "duplicate_handle")
            acquisitions[pid] = row
    need(len(checkpoints) == 1 and len(acquisitions) == 3, "roster")
    joint = checkpoints[0]
    handles = witness["handles"]
    C.keys(handles, ROLES, "cleanup_evidence_handles")
    tasks, ids, mounts = {}, set(), {}
    for role, subject in roles.items():
        pid = subject["pid"]
        own = acquisitions[pid]
        stop = events[joint["stops"][role]]["control"]
        identity = core.parse_stat(C.unhex(stop["raw"]["stat"]))
        status = core.parse_status(C.unhex(stop["raw"]["status"]))
        vector = list(map(int, status["NSpid"].split()))
        need(own["seq"] < joint["seq"] and stop["op"] == "wait" and stop["pid"] == pid
             and identity["pid"] == pid and identity["starttime"] == subject["starttime"]
             and identity["ppid"] == subject["parent_pid"] and identity["state"] == "t"
             and status.get("State") == "t (tracing stop)"
             and int(status["TracerPid"]) == record["observer_pid"], "held_stop")
        mount, inode = _fdinfo(own["control"]["raw"]["pidfd_info"], vector)
        item = handles[role]
        C.keys(item, ("at", "fd", "mnt_id", "pidfd"), "cleanup_evidence_handle")
        fd = item["pidfd"]
        C.keys(fd, ("device", "inode", "pid", "ns_pid"), "cleanup_evidence_pidfd")
        device = C.uint(fd["device"], "cleanup_evidence_device", 1)
        need(mounts.setdefault(mount, device) == device, "mount_device")
        need((device, inode) not in ids, "aliased_handle")
        ids.add((device, inode))
        same(item, dict(at=own["seq"], fd=subject["pidfd"], mnt_id=mount,
                        pidfd=dict(device=device, inode=inode, pid=pid, ns_pid=vector)), "acquisition")
        tasks[role] = dict(pid=pid, ppid=identity["ppid"], state="t", tracer=record["observer_pid"],
                           start_ticks=identity["starttime"], pidfd=fd, poll=0, nspid=vector,
                           nstgid=list(map(int, status["NStgid"].split())),
                           uids=list(map(int, status["Uid"].split())),
                           gids=list(map(int, status["Gid"].split())))
    same(witness["joint"], dict(at=joint["seq"], tasks=tasks), "joint")
    return tasks, joint["seq"]


def _anchors(events, start, record):
    # One sample per step. Keep the two parent chains independent.
    tail = events[start + 1:]
    need(len(tail) == 15 and all(row["kind"] == "control" for row in tail), "tail")
    need(tail[0]["control"]["op"] == "cleanup_begin" and
         tail[0]["control"]["reason"] == "normal", "begin")
    roles = record["analysis"]["control"]["roles"]
    names = {subject["pid"]: role for role, subject in roles.items()}
    at = {}
    for row in tail[1:]:
        event = row["control"]
        op = event["op"]
        if op == "wait_drained":
            name = "drain"
        else:
            role = names[event["pid"]]
            if op == "wait":
                need(event["status"] == 9, "wait_status")
                prefix = "parent" if role == "L" or "trace_" + role in at else "trace"
            elif op == "pidfd_signal":
                prefix = "signal"
            elif op == "pidfd_poll":
                prefix = "readable" if event["revents"] == 1 else "retire"
            else:
                need(op == "adopt", "operation")
                prefix = "adopt"
            name = prefix + "_" + role
        need(name not in at, "duplicate_step")
        at[name] = row["seq"]
    return at


def _check_steps(tasks, owner, at, steps):
    """Check all offers, consumed waits and snapshots in observation order."""
    names = tuple(at)
    need(names[:len(FIXED)] == FIXED and names[-1:] == ("drain",)
         and len(names) == len(FIXED) + sum(map(len, CHAINS)) + 1, "schedule")
    for chain in CHAINS:
        need(tuple(name for name in names if name in chain) == chain, "parent_order")
    need(type(steps) is list and len(steps) == len(names), "step_count")
    offers, retired, values = {}, {}, {}
    for role, task in tasks.items():
        pid = task["pid"]
        handle = task["pidfd"]
        offer = dict(pid=pid, uid=task["uids"][0], signo=17, code=2, status=9)
        offers[role] = offer
        retired[role] = dict(pidfd=dict(handle, pid=-1, ns_pid=[-1]), poll=17, peek={"errno": 10})
        values["signal_" + role] = dict(pid=pid, pidfd=handle, signal=9, result=0)
        wait = dict(offered=offer, waited_pid=pid, status=9)
        zombie = dict(task, state="Z", tracer=0, poll=1, peek={"errno": 10})
        if role in ("T", "R"):
            values["trace_" + role] = wait
            values["readable_" + role] = zombie
        if role in ("L", "R"):
            values["parent_" + role] = wait
            values["retire_" + role] = retired[role]
        if role == "R":
            values["adopt_R"] = dict(zombie, ppid=owner, peek=offer)
    # The global R offer remains pending during the T sample. The later
    # adopted R peek is per-handle, so L may be consumed in between.
    values["retire_T"] = dict(offered=offers["R"], child=retired["T"])
    values["drain"] = dict(observer_pid=owner, wait_errno=10, handles=retired)
    for name, row in zip(names, steps):
        same(row, dict(at=at[name], kind=name, value=values[name]), name)
    return dict(wait_order=[name for name in names if name.startswith(("trace_", "parent_"))],
                target_retirement_at=at["retire_T"], reaper_tracer_wait_at=at["trace_R"],
                reaper_adoption_at=at["adopt_R"], reaper_parent_wait_at=at["parent_R"],
                retired_handles=sorted(retired), global_drain_at=at["drain"])


def _join(events, record, witness):
    need(record["authored_order_complete"] is True, "incomplete_order")
    C.keys(witness, ("profile", "record_sha256", "events_sha256", "handles", "joint", "steps"),
           "cleanup_evidence_fields")
    need(witness["profile"] == PROFILE, "profile")
    need(witness["record_sha256"] == C.binding(C.canonical(record))["sha256"]
         and witness["events_sha256"] == record["events"]["sha256"], "parent_binding")
    tasks, start = _joint(events, record, witness)
    at = _anchors(events, start, record)
    return _check_steps(tasks, record["observer_pid"], at, witness["steps"])


def verify(directory, record_sha256, witness_file, witness_sha256, reader_sha256, **bindings):
    """Reconstruct the staged record and read the separately pinned supplement."""
    source = C.read_regular(C.ROOT / READER, 1048576)
    order._bound(source, reader_sha256, "evidence_reader")
    raw = C.read_regular(witness_file, LIMIT)
    order._bound(raw, witness_sha256, "evidence_witness")
    witness = C.parse(raw, LIMIT)
    need(raw == C.canonical(witness), "canonical")
    record_raw = order.verify(directory, record_sha256, **bindings)
    record = C.parse(record_raw)
    packet = order.route.packets.read_packet(directory, expected_names=order.route.NAMES)
    need(packet["record.json"] == record_raw and C.binding(packet["events.json"]) == record["events"]
         and C.binding(packet["selection.json"]) == record["selection"], "packet_changed")
    facts = _join(C.parse(packet["events.json"]), record, witness)
    report = C.canonical(dict(profile=PROFILE, origin=C.ORIGIN, boundary=C.BOUNDARY,
                              reader=dict(path=READER, **C.binding(source)),
                              order_record=C.binding(record_raw), events=record["events"],
                              observer_pid=record["observer_pid"], witness=C.binding(raw),
                              authored_evidence_consistent=True, native_cleanup_verified=False,
                              pid_namespace_teardown_verified=False, step5c_complete=False, **facts))
    need(sum(map(len, packet.values())) + len(raw) + len(report) <= C.LIMITS["capture_bytes"], "budget")
    need(C.read_regular(C.ROOT / READER, 1048576) == source and C.read_regular(witness_file, LIMIT) == raw
         and order.route.packets.read_packet(directory, expected_names=order.route.NAMES) == packet, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("request-dir", "packet-dir", "witness-file"):
        parser.add_argument("--" + name, required=True, type=Path)
    for name in ("request", "selection", "events", "record", "witness", "reader"):
        parser.add_argument("--" + name + "-sha256", required=True)
    parser.add_argument("--observer-pid", required=True, type=int)
    args = vars(parser.parse_args(argv))
    try:
        raw = verify(args.pop("packet_dir"), **args)
    except (ValueError, KeyError, TypeError, OSError, OverflowError, IndexError) as exc:
        print(getattr(exc, "code", "cleanup_evidence_invalid_input"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
