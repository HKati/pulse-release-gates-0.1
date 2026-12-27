#!/usr/bin/env python3
"""Measure a fresh local replay of the preserved B2 preflight.

Run in a dedicated isolated CPython process. Observe the existing Popen
calls and their waits without replacing subprocess, changing arguments,
consuming a wait or launching a second verifier. This is diagnostic only.
"""
from __future__ import annotations

import errno
import fcntl
import os
from pathlib import Path
import re
import resource
import select
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_interval_v0 as check
import required_gate_idempotence_process_v0 as primitives

C, prior, need = check.C, check.prior, check.need


def now():
    return time.clock_gettime_ns(time.CLOCK_BOOTTIME)


def faults():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(minor=usage.ru_minflt, major=usage.ru_majflt)


def no_child(kind, target):
    try:
        os.waitid(kind, target, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    except ChildProcessError as exc:
        need(exc.errno == errno.ECHILD, "waitid")
        return exc.errno
    # Both a pending exit and a child which is still running prevent ECHILD.
    need(False, "child_present")


def handle(fd):
    info = os.fstat(fd)
    fields = {}
    for line in Path(f"/proc/self/fdinfo/{fd}").read_text("ascii").splitlines():
        key, _, value = line.partition(":")
        if key in ("Pid", "NSpid"):
            need(key not in fields and re.fullmatch(r"\s*(-1|[1-9][0-9]*)", value), "fdinfo")
            fields[key] = int(value)
    return dict(device=info.st_dev, inode=info.st_ino, pid=fields["Pid"], ns_pid=fields["NSpid"])


def poll_mask(fd):
    poll = select.poll()
    poll.register(fd, select.POLLIN)
    result = poll.poll(0)
    if not result:
        return 0
    need(len(result) == 1 and result[0][0] == fd, "poll_descriptor")
    return result[0][1]


def process(pid, fd):
    first = handle(fd)
    raw = Path(f"/proc/{pid}/stat").read_bytes()
    # comm can contain spaces and closing parentheses.
    stat = raw.rpartition(b") ")[2].split()
    need(raw.startswith(f"{pid} (".encode()) and len(stat) >= 20
         and first == handle(fd) and first["pid"] == first["ns_pid"] == pid, "pidfd")
    return dict(pid=pid, ppid=int(stat[1]), start_ticks=int(stat[19]), pidfd=first)


def endpoint(fd):
    pid = os.getpid()
    need(os.listdir("/proc/self/task") == [str(pid)], "single_thread")
    return dict(process=process(pid, fd), wait_errno=no_child(os.P_ALL, 0),
                child_faults=faults(), boottime_ns=now())


def openssl():
    return prior.digest(C.read_regular(Path("/usr/bin/openssl"), 16 * 1024**2))


def sealed(path, expected):
    match = re.fullmatch(r"/proc/self/fd/([0-9]+)", path)
    need(match, "descriptor")
    fd = int(match[1])
    need(fcntl.fcntl(fd, primitives.F_GET_SEALS) == primitives.SEALS, "unsealed")
    size = expected["size_bytes"]
    need(os.fstat(fd).st_size == size, "descriptor_extent")
    binding = C.binding(os.pread(fd, size, 0))
    check.same(binding, expected, "descriptor_bytes")
    return binding


def command(args, index, gpg):
    exe, argv, cwd, env = args
    argv = list(argv)
    if index == 0:
        need(env == gpg["environment"], "gpg_environment")
        binary = sealed(exe, prior.short_binding(gpg["verifier"]))["sha256"]
        inputs = {}
        for pos, role in ((8, "keyring"), (-2, "signature"), (-1, "release")):
            inputs[role] = sealed(argv[pos], gpg["inputs"][role])
            argv[pos] = role
    else:
        need(exe == "/usr/bin/openssl" and env == dict(PATH="/usr/bin:/bin", LC_ALL="C", LANG="C",
                                                       OPENSSL_CONF="/dev/null"), "openssl_environment")
        binary = openssl()
        inputs = []
        if index > 1:
            for name in ("key.der", "message.bin", "signature.bin"):
                inputs.append(prior.digest(C.read_regular(Path(cwd) / name, 8 * 1024**2 + 256)))
    return binary, C.binding(C.canonical(dict(argv=argv, inputs=inputs)))


class Recorder:
    """A single active launch. Observation failure is sticky through cleanup."""

    def __init__(self):
        self.gpg = check.gpg_profile()
        self.rows = []
        self.pending = self.child = self.fd = self.failure = None
        self.phase = "idle"
        self.active = False
        self.callback = self.profile

    def audit(self, event, args):
        if not self.active or self.failure is not None:
            return
        try:
            need(event not in ("os.fork", "os.forkpty", "os.exec", "os.spawn", "os.posix_spawn",
                               "os.system"), "unexpected_launch")
            if event != "subprocess.Popen":
                return
            index = len(self.rows)
            need(self.phase == "idle" and index < len(check.ROLES) and sys.getprofile() is None,
                 "unexpected_popen")
            started = now()
            binary, binding = command(args, index, self.gpg)
            self.pending = dict(launch_ns=started, role=check.ROLES[index], command=binding,
                                executable_sha256=binary, wait_calls=0)
            self.phase = "launch"
            sys.setprofile(self.callback)
        except Exception as exc:
            self.failure = exc

    def profile(self, frame, event, value):
        if self.failure is not None:
            return
        try:
            self.observe(frame, event, value)
        except Exception as exc:
            # Never unwind a Popen constructor or the verifier's own wait.
            self.failure = exc
            sys.setprofile(None)

    def observe(self, frame, event, value):
        code = frame.f_code
        row = self.pending
        if event == "return" and code is subprocess.Popen.__init__.__code__:
            need(self.phase == "launch", "popen_return")
            self.child = frame.f_locals["self"]
            pid = C.uint(self.child.pid, "interval_pid", 1, 4194304)
            self.fd = os.pidfd_open(pid)
            row.update(process=process(pid, self.fd), bound_poll=poll_mask(self.fd), bound_ns=now())
            self.phase = "bound"
        elif value is os.waitpid and event.startswith("c_"):
            need(code is subprocess.Popen._try_wait.__code__ and frame.f_locals["self"] is self.child,
                 "wait_owner")
            if event == "c_call":
                need(self.phase == "bound" and row["wait_calls"] < check.MAX_WAITS, "wait_call")
                row["wait_calls"] += 1
                row["faults_before_wait"] = faults()
                self.phase = "waiting"
            else:
                need(self.phase == "waiting" and event == "c_return", "wait_return")
                row.update(wait_ns=now(), faults_after_wait=faults())
                self.phase = "returned"
        elif event == "return" and code is subprocess.Popen._try_wait.__code__:
            need(self.phase == "returned" and frame.f_locals["self"] is self.child, "wait_pair")
            if value == (0, 0):
                check.same(row["faults_before_wait"], row["faults_after_wait"], "poll_usage")
                self.phase = "bound"
            else:
                pid, status = value
                need(pid == self.child.pid and os.WIFEXITED(status), "abnormal_exit")
                row.update(wait_pid=pid, wait_status=status)
                self.phase = "waited"
        elif event == "return" and code is subprocess.Popen._handle_exitstatus.__code__:
            need(self.phase == "waited" and frame.f_locals["self"] is self.child, "exit_owner")
            row.update(exit_code=self.child.returncode, retired_pidfd=handle(self.fd),
                       retired_poll=poll_mask(self.fd), wait_errno=no_child(os.P_PIDFD, self.fd),
                       reaped_ns=now())
            self.close_child()
            self.rows.append(row)
            self.pending = self.child = None
            self.phase = "idle"
            sys.setprofile(None)

    def close_child(self):
        if self.fd is not None:
            fd, self.fd = self.fd, None
            os.close(fd)

    def measure(self, artifact, policy):
        need(sys.getprofile() is None and sys.gettrace() is None, "instrumentation")
        # Keep low descriptor numbers available to the original verifier.
        low = os.pidfd_open(os.getpid())
        try:
            parent = fcntl.fcntl(low, fcntl.F_DUPFD_CLOEXEC, 64)
        finally:
            os.close(low)
        try:
            sys.addaudithook(self.audit)
            before = endpoint(parent)
            self.active = True
            try:
                result = prior.verify(prior.DIRECTORY, artifact, policy)
            finally:
                self.active = False
                if sys.getprofile() is self.callback:
                    sys.setprofile(None)
                self.close_child()
            if self.failure is not None:
                raise self.failure
            need(self.phase == "idle" and sys.getprofile() is None and sys.gettrace() is None,
                 "incomplete")
            after = endpoint(parent)
            need(prior.digest(result) == check.RESULT_SHA256, "fresh_result")
            return dict(before=before, children=self.rows, after=after)
        finally:
            os.close(parent)


def record(directory, artifact, policy):
    """Record direct children during one fresh verification into an absent directory."""
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and sys.implementation.name == "cpython"
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and (3, 11) <= sys.version_info[:2] <= (3, 13), "runtime")
    selected = check.selection(artifact, policy)
    runtime = dict(cpython=list(sys.version_info[:3]), ticks_per_second=os.sysconf("SC_CLK_TCK"),
                   openssl_sha256=openssl())
    observed = Recorder().measure(artifact, policy)
    need(runtime["openssl_sha256"] == openssl(), "backend_drift")
    check.same(check.selection(artifact, policy), selected, "selection_drift")
    raw = C.canonical(dict(profile=check.PROFILE, selection=selected, runtime=runtime, **observed))
    receipt = check.derive(raw, selected)
    files = {"interval.json": raw, "receipt.json": receipt}
    check.packets.publish_packet(directory, files, expected_names=check.NAMES)
    need(check.packets.read_packet(directory, expected_names=check.NAMES) == files, "readback")
    return receipt


if __name__ == "__main__":
    raise SystemExit(check.cli(record))
