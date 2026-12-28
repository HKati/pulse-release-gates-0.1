#!/usr/bin/env python3
"""Measure tracer versus parent waits on a private, fixed Linux test tree.

Only the direct child created here is seized. Its two descendants inherit
tracing at fork. No target, command, executable, signal or PID input exists.
The fixture has no exec path and the final newborn is never resumed.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import ctypes
import errno
import os
from pathlib import Path
import signal
import socket
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_traced_cleanup_v0 as check
import record_required_gate_idempotence_containment_entry_subreaper_v0 as R

C, packets, need = check.C, check.packets, check.need
SEIZE, INTERRUPT, GETEVENTMSG, CONT = 0x4206, 0x4207, 0x4201, 7
WAIT_ALL = 0x40000000  # Linux __WALL
NO_CHILD = {"errno": errno.ECHILD}


def start(control, peer):
    pid = os.fork()
    if pid == 0:
        try:
            control.close()
            peer.settimeout(35)
            peer.sendall(b"ready")
            if peer.recv(16) == b"spawn" and os.fork() == 0:
                os.fork()
        finally:
            # No normal path returns from either fork in the parent role.
            # Any unexpected execution terminates the fixture with failure.
            os._exit(125)
    return pid


def fields(pid):
    identity, state, tracer = packets._identity_fields(R.proc(f"/proc/{pid}/stat"),
                                                       R.proc(f"/proc/{pid}/status"))
    need(identity.pid == pid, "pid")
    return dict(pid=pid, ppid=identity.parent_pid, start_ticks=identity.starttime,
                state=state.decode("ascii"), tracer=tracer)


def sample(pid, fd, *, zombie=False):
    handle = R.fdinfo(fd)
    row = dict(fields(pid), pidfd=handle, poll=R.poll(fd))
    if zombie:
        row["peek"] = R.peek(os.P_PIDFD, fd)
    need(handle == R.fdinfo(fd) and handle["pid"] == handle["ns_pid"] == pid, "identity")
    return row


def removal(fd):
    return dict(poll=R.poll(fd), pidfd=R.fdinfo(fd), peek=R.peek(os.P_PIDFD, fd))


def reason(exc):
    if isinstance(exc, OSError):
        return "os_errno_" + str(exc.errno)
    return getattr(exc, "code", "traced_cleanup_" + type(exc).__name__)


class Attempt:
    def __init__(self):
        self.events = []
        self.sockets, self.descriptors = ExitStack(), ExitStack()
        self.owner = os.getpid()
        self.original = self.deadline = self.cleanup_deadline = None
        self.changed = self.started = False
        self.handles, self.tasks = {}, {}
        self.sent, self.removed = set(), set()
        self.unjoined, self.stop_waits, self.terminal_waits = set(), [], []
        self.fallback_waits, self.cleanup_errors = [], []
        self.step = "preflight"

    def add(self, kind, value, stamp=None):
        seq = len(self.events)
        need(seq < len(check.EVENTS) and check.EVENTS[seq] == kind, "event_order")
        ns = R.now() if stamp is None else stamp
        R.remaining(self.deadline)
        self.events.append(dict(seq=seq, ns=ns, kind=kind, value=value))

    def retain(self, pid):
        check.S.pid(pid)
        need(pid != self.owner and pid not in self.handles and len(self.handles) < 3, "new_task")
        fd = os.pidfd_open(pid)
        self.descriptors.callback(os.close, fd)
        self.handles[pid] = fd
        return fd

    def trace(self, op, pid):
        R.remaining(self.deadline)
        need(pid in self.handles and self.cleanup_deadline is None, "trace_scope")
        if op in (SEIZE, INTERRUPT):
            need(pid == self.tasks["A"]["pid"] and len(self.handles) == 1, "initial_only")
        else:
            need(op in (CONT, GETEVENTMSG) and len(self.handles) < 3
                 and pid == self.tasks["A" if len(self.handles) == 1 else "B"]["pid"], "fork_only")
        self.step = {SEIZE: "seize", INTERRUPT: "interrupt", CONT: "resume", GETEVENTMSG: "event_pid"}[op]
        word = ctypes.c_ulong()
        data = ctypes.byref(word) if op == GETEVENTMSG else check.OPTIONS if op == SEIZE else 0
        if R.LIBC.ptrace(op, pid, 0, data) != 0:
            raise OSError(ctypes.get_errno(), self.step)
        return word.value if op == GETEVENTMSG else 0

    def wait_stop(self):
        self.step = "stop"
        while True:
            R.remaining(self.deadline)
            pid, status = os.waitpid(-1, os.WNOHANG | WAIT_ALL)
            if pid:
                # The kernel will not offer a consumed stop again. Keep its
                # cleanup obligation even if the matching fork event is lost.
                if os.WIFSTOPPED(status) and pid not in self.handles:
                    self.unjoined.add(pid)
                self.stop_waits.append([pid, status])
                need(os.WIFSTOPPED(status), "premature_exit")
                return [pid, status]
            time.sleep(0.001)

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
        raw, sender = R.receive(control, pid, self.deadline)
        need(raw == b"ready", "ready_token")
        task = sample(pid, fd)
        need(task["ppid"] == self.owner and task["tracer"] == task["poll"] == 0
             and task["state"] in ("R", "S"), "direct_child")
        self.tasks["A"] = task
        self.add("ready_A", dict(sample=task, sender=sender))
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
        snapshot = {name: sample(t["pid"], self.handles[t["pid"]]) for name, t in self.tasks.items()}
        check.same(snapshot, self.tasks, "joint_changed")
        self.add("joint", snapshot)

    def consume(self, pending):
        # A global non-consuming observation selects one outstanding wait.
        # A single consumer then takes exactly that offered status.
        self.step = "offer"
        while True:
            R.remaining(self.deadline)
            offer = R.peek(os.P_ALL, 0)
            if offer is not None:
                break
            time.sleep(0.001)
        pid = offer.get("pid")
        need(pid in pending, "unowned_wait")
        role, phase = pending.pop(pid)
        self.step = phase + "_" + role
        fd = self.handles[pid]
        prior = sample(pid, fd, zombie=True) if phase == "adopt" else None
        got, status = os.waitpid(pid, os.WNOHANG | WAIT_ALL)
        self.terminal_waits.append([got, status])
        need(got == pid and status == 9, "consumption")
        self.step = "after_" + phase + "_" + role
        after = sample(pid, fd, zombie=True) if phase == "trace" else removal(fd)
        row = dict(offered=offer, waited_pid=got, status=status, prior=prior, after=after)
        self.add("wait", row)
        check.terminal(row, self.tasks[role], self.owner, os.getuid(), phase)
        if phase != "trace":
            self.removed.add(pid)

    def retire(self):
        stamp = R.now()
        R.remaining(self.deadline)
        self.deadline = self.cleanup_deadline = stamp + check.CLEANUP_NS
        self.add("cleanup", ["C", "B", "A"], stamp)
        for role, orphan in (("C", None), ("B", "C"), ("A", "B")):
            self.step = "signal_" + role
            task = self.tasks[role]
            pid, identity = task["pid"], task["pidfd"]
            fd = self.handles[pid]
            check.same(sample(pid, fd), task, "pre_signal")
            R.remaining(self.deadline)
            signal.pidfd_send_signal(fd, signal.SIGKILL)
            self.sent.add(pid)
            self.add("signal_" + role, dict(pid=pid, pidfd=identity, signal=9, result=0))
            pending = {pid: (role, "direct" if role == "A" else "trace")}
            if orphan:
                pending[self.tasks[orphan]["pid"]] = (orphan, "adopt")
            while pending:
                self.consume(pending)
        need(self.removed == set(self.handles), "incomplete")

    def confirm(self):
        for fd in self.handles.values():
            state = removal(fd)
            need(state["poll"] == 17 and state["pidfd"]["pid"] == state["pidfd"]["ns_pid"] == -1
                 and state["peek"] == NO_CHILD, "retirement")
        need(R.peek(os.P_ALL, 0) == NO_CHILD, "drain")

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
        self.confirm()
        self.started = False
        drained = R.endpoint()
        check.same(drained, armed, "not_drained")
        self.add("drained", drained)
        self.step = "restore"
        R.set_subreaper(self.original)
        self.changed = False
        self.add("restored", R.endpoint())
        return self.events

    def emergency_signal(self, pid):
        if pid in self.sent or pid in self.removed:
            return
        try:
            signal.pidfd_send_signal(self.handles[pid], signal.SIGKILL)
            self.sent.add(pid)
        except ProcessLookupError:
            # ESRCH cannot satisfy the subsequent removal or global wait checks.
            pass
        except OSError as exc:
            self.cleanup_errors.append(reason(exc))

    def recover_stop(self, pid):
        row = fields(pid)
        need(row["tracer"] == self.owner and row["state"] == "t"
             and row["ppid"] in (self.owner, *self.handles), "unknown_stop")
        self.retain(pid)
        self.unjoined.discard(pid)

    def abort(self):
        # A partial birth can leave a stopped child even when its matching
        # parent notification has not arrived. Only accept a kernel stop under
        # this dedicated tracer, never a PID read from an input packet.
        try:
            self.sockets.close()
        except OSError as exc:
            self.cleanup_errors.append(reason(exc))
        if self.started:
            limit = self.cleanup_deadline or R.now() + check.CLEANUP_NS
            for pid in tuple(self.unjoined):
                try:
                    if pid in self.handles:
                        self.unjoined.discard(pid)
                    else:
                        self.recover_stop(pid)
                except (ValueError, OSError) as exc:
                    self.cleanup_errors.append(reason(exc))
            for pid in reversed(self.handles):
                self.emergency_signal(pid)
            while True:
                R.remaining(limit)
                try:
                    pid, status = os.waitpid(-1, os.WNOHANG | WAIT_ALL)
                except ChildProcessError as exc:
                    need(exc.errno == errno.ECHILD, "fallback_wait")
                    break
                if not pid:
                    time.sleep(0.001)
                    continue
                need(len(self.fallback_waits) < 32, "fallback_budget")
                self.fallback_waits.append([pid, status])
                if os.WIFSTOPPED(status):
                    if pid not in self.handles:
                        self.unjoined.add(pid)
                        self.recover_stop(pid)
                    self.emergency_signal(pid)
            need(not self.unjoined, "unresolved_birth")
            self.confirm()
            self.started = False
        if self.changed:
            need(R.peek(os.P_ALL, 0) == NO_CHILD, "restore_before_drain")
            R.set_subreaper(self.original)
            self.changed = False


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
             cleanup_failures=attempt.cleanup_errors, event_prefix=attempt.events,
             stop_waits=attempt.stop_waits, terminal_waits=attempt.terminal_waits,
             unjoined_stops=sorted(attempt.unjoined),
             cleanup_waits=attempt.fallback_waits, restoration_pending=attempt.changed,
             removal_pending=attempt.started, authored_control_complete=False, boundary=check.BOUNDARY)))
        return 2
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
