#!/usr/bin/env python3
"""Measure a fixed, private PID namespace teardown on three authored tasks.

Only A enters a new user namespace and selects a PID namespace for its
children. B is its first child. C is held at birth and never continued.
The observer stays outside. No command, PID or namespace input is accepted.
"""
from __future__ import annotations

import argparse
import ctypes
import os
from pathlib import Path
import re
import signal
import socket
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_pid_namespace_v0 as check
import record_required_gate_idempotence_containment_entry_traced_cleanup_v0 as trace

C, packets, need = check.C, check.packets, check.need
R, reason = trace.R, trace.reason
SEIZE, INTERRUPT, GETEVENTMSG, CONT = trace.SEIZE, trace.INTERRUPT, trace.GETEVENTMSG, trace.CONT
WAIT_ALL, NO_CHILD = trace.WAIT_ALL, trace.NO_CHILD


def start(control, peer):
    pid = os.fork()
    if pid == 0:
        try:
            control.close()
            peer.settimeout(35)
            # One request with no map writes, privilege changes on the host,
            # alternate backend or retry. Stay at the barrier on denial.
            if R.LIBC.unshare(check.FLAGS) != 0:
                peer.sendall(b"errno:" + str(ctypes.get_errno()).encode("ascii"))
                peer.recv(16)
            else:
                peer.sendall(b"ready")
                if peer.recv(16) == b"spawn" and os.fork() == 0:
                    os.fork()
        finally:
            os._exit(125)
    return pid


def vector(raw, name, *, retired=False):
    values = [line.partition(b":")[2].strip() for line in raw.splitlines() if line.startswith(name+b":")]
    need(len(values) == 1, "field_count")
    if retired and values[0] == b"-1":
        return [-1]
    need(re.fullmatch(rb"[1-9][0-9]{0,9}(?:[ \t]+[1-9][0-9]{0,9}){0,3}", values[0]), "vector")
    return [int(x) for x in values[0].split()]


def fdinfo(fd):
    stat = os.fstat(fd)
    raw = R.proc(f"/proc/self/fdinfo/{fd}")
    pid = vector(raw, b"Pid", retired=True)
    ns = vector(raw, b"NSpid", retired=True)
    need(len(pid) == 1 and len(ns) <= 2 and pid[0] == ns[0], "fd_vector")
    return dict(device=stat.st_dev, inode=stat.st_ino, pid=pid[0], ns_pid=ns)


def sample(pid, fd, *, zombie=False):
    handle = fdinfo(fd)
    raw_stat = R.proc(f"/proc/{pid}/stat")
    raw = R.proc(f"/proc/{pid}/status")
    task, state, tracer = packets._identity_fields(raw_stat, raw)
    row = dict(pid=task.pid, ppid=task.parent_pid, start_ticks=task.starttime,
               state=state.decode("ascii"), tracer=tracer, pidfd=handle, poll=R.poll(fd),
               nspid=vector(raw, b"NSpid"), nstgid=vector(raw, b"NStgid"),
               uids=vector(raw, b"Uid"), gids=vector(raw, b"Gid"))
    if zombie:
        row["peek"] = R.peek(os.P_PIDFD, fd)
    need(handle == fdinfo(fd) and handle["pid"] == pid == task.pid, "handle")
    need(row["nspid"] == row["nstgid"] == handle["ns_pid"], "pid_views")
    need(row["uids"] == [os.getuid()]*4 and row["gids"] == [os.getgid()]*4, "credentials")
    return row


def namespaces(pid):
    # All four tasks are live during the joint check. Release the namespace
    # descriptors immediately so the observer retains only process handles.
    result = {}
    for key in ("pid", "pid_for_children", "user"):
        fd = os.open(f"/proc/{pid}/ns/{key}", os.O_RDONLY | os.O_CLOEXEC)
        try:
            st = os.fstat(fd)
            result[key] = [st.st_dev, st.st_ino]
        finally:
            os.close(fd)
    return result


def removal(fd):
    return dict(poll=R.poll(fd), pidfd=fdinfo(fd), peek=R.peek(os.P_PIDFD, fd))


class Attempt(trace.Attempt):
    # The pinned control supplies retained handles, allowed trace operations,
    # bounded global stop collection and cleanup of interrupted birth pairs.
    def add(self, kind, value, stamp=None):
        seq = len(self.events)
        need(seq < len(check.EVENTS) and check.EVENTS[seq] == kind, "event_order")
        ns = R.now() if stamp is None else stamp
        R.remaining(self.deadline)
        self.events.append(dict(seq=seq, ns=ns, kind=kind, value=value))

    def root(self):
        self.step = "barrier"
        control, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.sockets.enter_context(control)
        self.sockets.enter_context(peer)
        control.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
        control.setblocking(False)
        R.remaining(self.deadline)
        self.started = True
        pid = start(control, peer)
        peer.close()
        fd = self.retain(pid)
        self.step = "unshare_user_pid"
        raw, sender = R.receive(control, pid, self.deadline)
        if re.fullmatch(rb"errno:[1-9][0-9]{0,3}", raw):
            raise OSError(int(raw[6:]), self.step)
        need(raw == b"ready", "ready_token")
        self.step = "ready_sample"
        task = sample(pid, fd)
        need(task["ppid"] == self.owner and task["tracer"] == task["poll"] == 0
             and task["state"] in ("R", "S"), "direct_child")
        self.tasks["A"] = task
        self.add("ready_A", dict(sample=task, sender=sender, unshare_flags=check.FLAGS, result=0))
        self.add("seize", dict(pid=pid, options=check.OPTIONS, result=self.trace(SEIZE, pid)))
        self.add("interrupt", dict(pid=pid, result=self.trace(INTERRUPT, pid)))
        need(self.wait_stop() == [pid, check.STOP], "interrupt_stop")
        held = sample(pid, fd)
        check.same(held, dict(task, state="t", tracer=self.owner), "held_root")
        self.tasks["A"] = held
        self.add("stop_A", dict(pid=pid, status=check.STOP, sample=held))
        R.release(control, b"spawn", self.deadline)
        self.add("release", pid)

    def birth(self, parent, role):
        held = self.tasks[parent]
        pid = held["pid"]
        stamp = R.now()
        result = self.trace(CONT, pid)
        self.add("resume_" + parent, dict(pid=pid, signal=0, result=result), stamp)
        # Match kernel birth and inherited stop in either delivery order.
        waits = [self.wait_stop(), self.wait_stop()]
        need([pid, check.FORK] in waits, "parent_event")
        child = self.trace(GETEVENTMSG, pid)
        need([child, check.STOP] in waits and self.unjoined == {child}, "newborn_event")
        self.step = "birth_" + role
        fd = self.retain(child)
        self.unjoined.remove(child)
        born = sample(child, fd)
        current = sample(pid, self.handles[pid])
        check.same(current, held, "parent_changed")
        need(born["ppid"] == pid and born["state"] == "t" and born["tracer"] == self.owner
             and born["poll"] == 0, "newborn")
        self.tasks[role] = born
        self.add("birth_" + role, dict(waits=waits, child=child, parent=current, newborn=born))

    def stop_tree(self):
        self.root()
        self.birth("A", "B")
        self.birth("B", "C")
        self.step = "joint"
        ns = dict(observer=namespaces(self.owner))
        ns.update({k: namespaces(t["pid"]) for k, t in self.tasks.items()})
        snapshot = {k: sample(t["pid"], self.handles[t["pid"]]) for k, t in self.tasks.items()}
        self.add("joint", dict(tasks=snapshot, namespaces=ns))
        check.births([e["value"] for e in self.events], [e["ns"] for e in self.events], self.owner)

    def send(self, role):
        self.step = "signal_" + role
        task = self.tasks[role]
        pid = task["pid"]
        fd = self.handles[pid]
        check.same(sample(pid, fd), task, "pre_signal")
        R.remaining(self.deadline)
        signal.pidfd_send_signal(fd, signal.SIGKILL)
        self.sent.add(pid)
        self.add(self.step, dict(pid=pid, pidfd=task["pidfd"], signal=9, result=0))

    def consume(self, pending, *, inner_exit=False):
        self.step = "global_offer"
        while True:
            R.remaining(self.deadline)
            offered = R.peek(os.P_ALL, 0)
            if offered is not None:
                break
            time.sleep(0.001)
        if inner_exit:
            # Preserve the measured tuple before comparing it with the
            # prediction, including a contrary offer or retained zombie.
            self.step = "inner_exit"
            child = self.tasks["C"]
            observed = removal(self.handles[child["pid"]])
            self.add("inner_exit", dict(offered=offered, child=observed))
            check.same(offered, check.offer(self.tasks["B"], os.getuid()), "inner_offer")
            check.same(observed, check.retired(child), "child_retirement")
            self.removed.add(child["pid"])
        pid = offered.get("pid")
        need(pid in pending, "unowned_wait")
        role, phase = pending.pop(pid)
        self.step = phase + "_" + role
        fd = self.handles[pid]
        prior = sample(pid, fd, zombie=True) if phase == "adopt" else None
        R.remaining(self.deadline)
        got, status = os.waitpid(pid, os.WNOHANG | WAIT_ALL)
        self.terminal_waits.append([got, status])
        need(got == pid and status == 9, "consumption")
        self.step = "after_" + phase + "_" + role
        after = sample(pid, fd, zombie=True) if phase == "trace" else removal(fd)
        row = dict(offered=offered, waited_pid=got, status=status, prior=prior, after=after)
        self.add("wait", row)
        check.terminal(row, self.tasks[role], self.owner, os.getuid(), phase)
        if phase != "trace":
            self.removed.add(pid)

    def retire(self):
        stamp = R.now()
        R.remaining(self.deadline)
        self.deadline = self.cleanup_deadline = stamp + check.CLEANUP_NS
        self.add("cleanup", ["C", "B", "A"], stamp)
        for role in ("C", "B"):
            self.send(role)
            self.consume({self.tasks[role]["pid"]: (role, "trace")}, inner_exit=role == "B")
        self.send("A")
        pending = {self.tasks["A"]["pid"]: ("A", "direct"), self.tasks["B"]["pid"]: ("B", "adopt")}
        while pending:
            self.consume(pending)
        need(self.removed == set(self.handles), "incomplete")

    def confirm(self):
        # Also used by the inherited recovery path on partially observed trees.
        final = {}
        for pid, fd in self.handles.items():
            state = removal(fd)
            need(state["poll"] == 17 and state["pidfd"]["pid"] == -1
                 and state["pidfd"]["ns_pid"] == [-1] and state["peek"] == NO_CHILD, "retirement")
            final[pid] = state
        need(R.peek(os.P_ALL, 0) == NO_CHILD, "drain")
        return final

    def run(self):
        start_ns = R.now()
        self.deadline = start_ns + check.SETUP_NS
        before = R.endpoint()
        need(check.S.observer(before, start_ns) == self.owner, "owner")
        self.add("before", before, start_ns)
        self.original = before["subreaper"]
        self.changed = True
        R.set_subreaper(1)
        armed = R.endpoint()
        check.same(armed, dict(before, subreaper=1), "arm")
        self.add("armed", armed)
        self.stop_tree()
        self.retire()
        self.sockets.close()
        self.step = "drain"
        final = self.confirm()
        self.started = False
        drained = R.endpoint()
        check.same(drained, armed, "not_drained")
        self.add("drained", dict(observer=drained, handles={k: final[t["pid"]] for k, t in self.tasks.items()}))
        self.step = "restore"
        R.set_subreaper(self.original)
        self.changed = False
        self.add("restored", R.endpoint())
        return self.events


def record(directory, pin, attempt, run_pin=None):
    check.check_source(pin)
    need(run_pin is not None or os.environ.get("GITHUB_ACTIONS") != "true", "run_required")
    run = check.context(os.environ, pin) if run_pin is not None else None
    check.check_run(run, pin, run_pin)
    R.require_absent(directory)
    runtime = R.host()
    events = attempt.run()
    attempt.descriptors.close()
    attempt.step = "replay"
    raw = C.canonical(dict(profile=check.PROFILE, source_sha256=pin, host=runtime, events=events, run=run))
    check.check_source(pin)
    receipt = check.derive(raw, pin, run_pin)
    files = {"events.json": raw, "receipt.json": receipt}
    attempt.step = "publish"
    packets.publish_packet(directory, files, expected_names=check.NAMES)
    need(packets.read_packet(directory, expected_names=check.NAMES) == files, "readback")
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--packet-dir", required=True, type=Path)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--run-sha256")
    args = parser.parse_args(argv)
    attempt = Attempt()
    try:
        result = record(args.packet_dir, args.source_sha256, attempt, args.run_sha256)
    except BaseException as exc:
        step = attempt.step
        for action in (attempt.abort, attempt.descriptors.close):
            try:
                action()
            except BaseException as failure:
                attempt.cleanup_errors.append(reason(failure))
        sys.stderr.buffer.write(C.canonical(dict(first_failure=reason(exc), operation=step,
             source_sha256=args.source_sha256, run_sha256=args.run_sha256,
             prediction=check.PREDICTION, cleanup_failures=attempt.cleanup_errors, event_prefix=attempt.events,
             stop_waits=attempt.stop_waits, terminal_waits=attempt.terminal_waits,
             unjoined_stops=sorted(attempt.unjoined),
             cleanup_waits=attempt.fallback_waits, restoration_pending=attempt.changed,
             removal_pending=attempt.started, authored_control_complete=False, boundary=check.BOUNDARY)))
        return 2
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
