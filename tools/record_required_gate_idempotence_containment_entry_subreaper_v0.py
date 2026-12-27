#!/usr/bin/env python3
"""Measure a fixed, unprivileged Linux subreaper control in a dedicated process.

Three single-threaded descendants exchange fixed tokens over private socket
pairs. They never exec, trace, signal, attach to or control another program.
Only this observer's subreaper flag changes, until its children are drained.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import ctypes
import errno
import os
from pathlib import Path
import re
import select
import signal
import socket
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_subreaper_v0 as check

C, packets, need = check.C, check.packets, check.need
CREDS = struct.Struct("=iII")
CHILD_PID = struct.Struct("=i")
PR_SET_CHILD_SUBREAPER, PR_GET_CHILD_SUBREAPER = 36, 37
LIBC = ctypes.CDLL(None, use_errno=True)


class Sigaction(ctypes.Structure):
    """Linux x86-64 glibc ABI. Read only the disposition of SIGCHLD."""
    _fields_ = [("handler", ctypes.c_void_p), ("mask", ctypes.c_ulong * 16),
                ("flags", ctypes.c_int), ("restorer", ctypes.c_void_p)]


def now():
    return time.clock_gettime_ns(time.CLOCK_BOOTTIME)


def remaining(deadline):
    delta = deadline - now()
    need(delta > 0, "deadline")
    return delta


def subreaper():
    bit = ctypes.c_int(-1)
    need(LIBC.prctl(PR_GET_CHILD_SUBREAPER, ctypes.byref(bit), 0, 0, 0) == 0
         and bit.value in (0, 1), "get_subreaper")
    return bit.value


def set_subreaper(bit):
    need(LIBC.prctl(PR_SET_CHILD_SUBREAPER, bit, 0, 0, 0) == 0
         and subreaper() == bit, "set_subreaper")


def host():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.platform == "linux"
         and os.uname().machine == "x86_64" and ctypes.sizeof(Sigaction) == 152
         and sys.getprofile() is None and sys.gettrace() is None, "runtime")
    LIBC.gnu_get_libc_version.restype = ctypes.c_char_p
    data = dict(kernel=os.uname().release, machine=os.uname().machine,
                glibc=LIBC.gnu_get_libc_version().decode("ascii"),
                python=".".join(map(str, sys.version_info[:3])), ticks_per_second=os.sysconf("SC_CLK_TCK"))
    check.host(data)
    return data


def proc(path):
    with open(path, "rb") as stream:
        raw = stream.read(65537)
    need(0 < len(raw) <= 65536, "proc_extent")
    return raw


def identity(pid):
    task, state, tracer = packets._identity_fields(proc(f"/proc/{pid}/stat"), proc(f"/proc/{pid}/status"))
    need(task.pid == pid and tracer == 0, "identity")
    return dict(pid=pid, ppid=task.parent_pid, start_ticks=task.starttime), state.decode("ascii")


def peek(kind, target):
    try:
        w = os.waitid(kind, target, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    except ChildProcessError as exc:
        need(exc.errno == errno.ECHILD, "waitid")
        return {"errno": exc.errno}
    if w is None:
        return None
    return dict(pid=w.si_pid, uid=w.si_uid, code=w.si_code, signo=w.si_signo, status=w.si_status)


def endpoint():
    action = Sigaction()
    need(LIBC.sigaction(signal.SIGCHLD, None, ctypes.byref(action)) == 0
         and signal.getsignal(signal.SIGCHLD) == signal.SIG_DFL
         and not action.handler and action.flags == 0, "sigchld")
    uid, gid = os.getuid(), os.getgid()
    need(uid > 0 and gid > 0 and os.getresuid() == (uid,)*3 and os.getresgid() == (gid,)*3,
         "credentials")
    need(os.listdir("/proc/self/task") == [str(os.getpid())], "threads")
    info, _ = identity(os.getpid())
    result = peek(os.P_ALL, 0)
    need(result == {"errno": errno.ECHILD}, "undrained")
    return dict(info, uid=uid, gid=gid, subreaper=subreaper(), sigchld_flags=action.flags,
                sigchld_handler=action.handler or 0, threads=1, wait_errno=result["errno"])


def fdinfo(fd):
    stat = os.fstat(fd)
    fields = {}
    for line in proc(f"/proc/self/fdinfo/{fd}").splitlines():
        key, _, value = line.partition(b":")
        if key in (b"Pid", b"NSpid"):
            need(key not in fields and re.fullmatch(rb"\s*(-1|[1-9][0-9]*)", value), "fdinfo")
            fields[key] = int(value)
    return dict(device=stat.st_dev, inode=stat.st_ino, pid=fields[b"Pid"], ns_pid=fields[b"NSpid"])


def poll(fd, deadline=None):
    watch = select.poll()
    watch.register(fd, select.POLLIN)
    timeout = 0 if deadline is None else (remaining(deadline) + 999999) // 1000000
    events = watch.poll(timeout)
    if deadline is not None:
        remaining(deadline)
    if not events:
        return 0
    need(len(events) == 1 and events[0][0] == fd, "poll_descriptor")
    return events[0][1]


def sample(pid, fd):
    handle = fdinfo(fd)
    task, state = identity(pid)
    mask = poll(fd)
    result = peek(os.P_PIDFD, fd)
    need(handle == fdinfo(fd) and handle["pid"] == handle["ns_pid"] == pid, "pidfd")
    return dict(task, state=state, pidfd=handle, poll=mask, peek=result)


def node(index, peers):
    """Only these fixed tasks can run. Loss of the private peer stops the chain."""
    role = check.ROLES[index]
    channel = peers[index]
    channel.settimeout(35)
    channel.sendall(b"ready")
    if index < 2:
        if channel.recv(16) != b"spawn":
            return 125
        pid = os.fork()
        if pid == 0:
            channel.close()
            return node(index+1, peers)
        for peer in peers[index+1:]:
            peer.close()
        channel.sendall(CHILD_PID.pack(pid))
    if channel.recv(16) != b"finish":
        return 125
    return check.EXITS[role]


def start(controls, peers):
    pid = os.fork()
    if pid == 0:
        code = 126
        try:
            for channel in controls:
                channel.close()
            code = node(0, peers)
        finally:
            os._exit(code)
    return pid


def receive(channel, sender, deadline):
    need(poll(channel.fileno(), deadline) == select.POLLIN, "barrier_read")
    raw, ancillary, flags, _ = channel.recvmsg(16, socket.CMSG_SPACE(CREDS.size))
    need(raw and not flags and len(ancillary) == 1, "barrier_message")
    level, kind, value = ancillary[0]
    need((level, kind, len(value)) == (socket.SOL_SOCKET, socket.SCM_CREDENTIALS, CREDS.size),
         "credentials_message")
    actual = list(CREDS.unpack(value))
    need(actual == [sender, os.getuid(), os.getgid()], "sender")
    return raw, actual


def release(channel, token, deadline):
    remaining(deadline)
    need(channel.send(token) == len(token), "barrier_write")


def reason(exc):
    return getattr(exc, "code", "subreaper_" + type(exc).__name__)


class Attempt:
    def __init__(self):
        self.events = []
        self.original = None
        self.changed = False
        self.may_have_children = False
        self.deadline = self.cleanup_deadline = None
        self.sockets = ExitStack()
        self.descriptors = ExitStack()
        self.handles = {}
        self.fallback_waits = []

    def add(self, kind, value, stamp=None):
        seq = len(self.events)
        need(seq < len(check.EVENTS) and check.EVENTS[seq] == kind, "event_order")
        ns = now() if stamp is None else stamp
        remaining(self.deadline)
        self.events.append(dict(seq=seq, ns=ns, kind=kind, value=value))

    def enter(self):
        stamp = now()
        self.deadline = stamp + check.SETUP_NS
        before = endpoint()
        check.observer(before, stamp)
        self.add("before", before, stamp)
        self.original = before["subreaper"]
        self.changed = True
        set_subreaper(1)
        armed = endpoint()
        check.same(armed, dict(before, subreaper=1), "not_armed")
        self.add("armed", armed)
        return armed

    def chain(self):
        controls, peers = [], []
        for _ in check.ROLES:
            a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            controls.append(self.sockets.enter_context(a))
            peers.append(self.sockets.enter_context(b))
            a.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            a.setblocking(False)
        remaining(self.deadline)
        # A failed or interrupted fork can leave an unannounced child.
        # The preceding endpoint established an empty wait set.
        self.may_have_children = True
        pid = start(controls, peers)
        for peer in peers:
            peer.close()
        self.add("fork_A", dict(pid=pid, sender=None))
        parent = os.getpid()
        for i, role in enumerate(check.ROLES):
            if i:
                self.add("allow_" + role, parent)
                release(controls[i-1], b"spawn", self.deadline)
                message, sender = receive(controls[i-1], parent, self.deadline)
                need(len(message) == CHILD_PID.size, "birth_message")
                pid, = CHILD_PID.unpack(message)
                self.add("fork_" + role, dict(pid=pid, sender=sender))
            check.pid(pid)
            need(pid != os.getpid() and pid not in self.handles, "birth_pid")
            message, sender = receive(controls[i], pid, self.deadline)
            need(message == b"ready", "ready_message")
            fd = os.pidfd_open(pid)
            self.descriptors.callback(os.close, fd)
            self.handles[pid] = (role, fd)
            task = sample(pid, fd)
            self.add("ready_" + role, dict(sender=sender, sample=task))
            need(task["ppid"] == parent and task["state"] in ("R", "S") and task["poll"] == 0
                 and task["peek"] == (None if i == 0 else {"errno": errno.ECHILD}), "live")
            parent = pid
        return controls

    def retire(self, controls):
        stamp = now()
        remaining(self.deadline)
        self.cleanup_deadline = self.deadline = stamp + check.CLEANUP_NS
        # No process is consumed until all three have a retained zombie sample.
        items = list(self.handles.items())
        for i in (2, 1, 0):
            pid, (role, fd) = items[i]
            self.add("finish_" + role, pid, stamp if i == 2 else None)
            release(controls[i], b"finish", self.deadline)
            need(poll(fd, self.deadline) == select.POLLIN, "zombie_poll")
            self.add("zombie_" + role, sample(pid, fd))
            if i < 2:
                orphan, (name, handle) = items[i+1]
                self.add("adopt_" + name, sample(orphan, handle))
        outstanding = dict(self.handles)
        while outstanding:
            remaining(self.deadline)
            offered = peek(os.P_ALL, 0)
            need(offered and offered.get("pid") in outstanding, "unowned_wait")
            pid = offered["pid"]
            role, fd = outstanding.pop(pid)
            got, status = os.waitpid(pid, os.WNOHANG)
            need(got == pid, "pending_wait")
            self.add("reap", dict(role=role, offered=offered, waited_pid=got, status=status,
                                  poll=poll(fd), pidfd=fdinfo(fd), peek=peek(os.P_PIDFD, fd)))

    def run(self):
        armed = self.enter()
        self.retire(self.chain())
        self.sockets.close()
        drained = endpoint()
        self.add("drained", drained)
        check.same(drained, armed, "not_drained")
        # Validate the removal evidence before restoring the original setting.
        self.confirm_retired()
        self.may_have_children = False
        set_subreaper(self.original)
        self.changed = False
        self.add("restored", endpoint())
        return self.events

    def confirm_retired(self):
        for _, fd in self.handles.values():
            info = fdinfo(fd)
            need(poll(fd) == (select.POLLIN | select.POLLHUP) and info["pid"] == info["ns_pid"] == -1
                 and peek(os.P_PIDFD, fd) == {"errno": errno.ECHILD}, "retirement")

    def abort(self):
        # EOF releases any waiting fixture. The isolated observer started
        # with ECHILD, so it can also drain births not yet announced.
        self.sockets.close()
        if self.may_have_children:
            deadline = self.cleanup_deadline or now() + check.CLEANUP_NS
            while True:
                remaining(deadline)
                try:
                    pid, status = os.waitpid(-1, os.WNOHANG)
                except ChildProcessError as exc:
                    need(exc.errno == errno.ECHILD, "cleanup_errno")
                    break
                if pid:
                    self.fallback_waits.append([pid, status])
                    need(len(self.fallback_waits) <= 3, "cleanup_count")
                else:
                    time.sleep(0.001)
            self.confirm_retired()
        if self.changed:
            need(peek(os.P_ALL, 0) == {"errno": errno.ECHILD}, "cleanup_drain")
            set_subreaper(self.original)
            self.changed = False


def require_absent(directory):
    # Avoid starting a second chain for a known collision. Publication also
    # uses RENAME_NOREPLACE to close the race after this initial check.
    need(directory.name not in ("", ".", ".."), "output_name")
    parent = C.open_directory(directory.absolute().parent)
    try:
        try:
            os.stat(directory.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            return
        need(False, "output_exists")
    finally:
        os.close(parent)


def record(directory, pin, attempt, run_pin=None):
    check.check_source(pin)
    need(run_pin is not None or os.environ.get("GITHUB_ACTIONS") != "true", "run_required")
    run = check.context(os.environ, pin) if run_pin is not None else None
    check.check_run(run, pin, run_pin)
    require_absent(directory)
    runtime = host()
    events = attempt.run()
    attempt.descriptors.close()
    raw = C.canonical(dict(profile=check.PROFILE, source_sha256=pin, host=runtime, events=events, run=run))
    check.check_source(pin)
    receipt = check.derive(raw, pin, run_pin)
    files = {"events.json": raw, "receipt.json": receipt}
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
        cleanup = None
        try:
            attempt.abort()
        except BaseException as failure:
            cleanup = reason(failure)
        close_error = None
        try:
            attempt.descriptors.close()
        except BaseException as failure:
            close_error = reason(failure)
        sys.stderr.buffer.write(C.canonical(dict(first_failure=reason(exc), cleanup_failure=cleanup,
                                               descriptor_failure=close_error,
                                               event_prefix=attempt.events, cleanup_waits=attempt.fallback_waits,
                                               restoration_pending=attempt.changed)))
        return 2
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
