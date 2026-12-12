#!/usr/bin/env python3
"""Bounded observation primitives; original native acquisition remains closed.

This module implements a read-only Linux transport, stable owned-task bookkeeping,
bounded journals and create-only packet I/O. It deliberately has no launch,
attach, resume, signal or qualification entry point. ``collect_native`` refuses
before inspecting arguments. The authored transport is an explicit test-only
queue, never a caller callback relabelled as native evidence.

Deadline checks surround every returned operation. They do not interrupt a
blocked kernel operation and do not establish the separately required native
watchdog or same-host qualification. Ownership and journal receipts are inputs to
independent replay, not execution authentication or release authority.
"""
from __future__ import annotations

from dataclasses import dataclass
import ctypes
import errno
import functools
import json
import os
from pathlib import Path
import re
import secrets
import select
import stat
import struct
import sys
import time
from types import MappingProxyType

from required_gate_idempotence_containment_entry_native_v0 import (
    NativeEntryError, need, canonical, binding, parse, uint, LIMITS,
)


AUTHOR_ORIGIN = "authored_transport_control"
JOURNAL_RECORD_RESERVE = LIMITS["record_byte_reserve"]
JOURNAL_CLEANUP_RESERVE = LIMITS["cleanup_byte_reserve"]
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
_FILE_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK
_PROC_NAMES = frozenset(("stat", "status", "maps", "mountinfo", "uid_map", "gid_map",
                         "setgroups", "cmdline", "environ", "limits"))
_PROC_LINKS = frozenset(("exe", "root", "cwd", "ns/user", "ns/pid", "ns/mnt",
                         "ns/net", "ns/uts", "ns/ipc", "ns/cgroup"))
_PTRACE_READ_REQUESTS = frozenset((2, 0x4201, 0x4204, 0x420E))
_WAIT_EXEC = 0x0004057F
_U64 = (1 << 64) - 1
_PID_MAX = (1 << 31) - 1
_NAME = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\Z")


def collect_native(*args, **kwargs):
    """Closed before argument access, allocation, file access or native calls."""
    raise NativeEntryError("native_collection_not_implemented_or_authorized")


def _integer(value, code, low=0, high=_U64):
    need(type(value) is int and low <= value <= high, code)
    return value


def _identity_fields(raw_stat, raw_status):
    """Interpret only task identity; preserve full raw bytes in the journal."""
    need(type(raw_stat) is bytes and 0 < len(raw_stat) <= LIMITS["raw_read_bytes"],
         "observer_stat_extent")
    need(type(raw_status) is bytes and 0 < len(raw_status) <= LIMITS["raw_read_bytes"],
         "observer_status_extent")
    try:
        end = raw_stat.rindex(b") ")
        prefix = raw_stat[:end].split(b" (", 1)
        fields = raw_stat[end + 2:].split()
        need(len(prefix) == 2 and len(fields) >= 22 and b"\0" not in raw_stat,
             "observer_stat_shape")
        pid = _integer(int(prefix[0]), "observer_stat_pid", 2, _PID_MAX)
        parent = _integer(int(fields[1]), "observer_stat_parent", 1, _PID_MAX)
        start = _integer(int(fields[19]), "observer_stat_start", 1)
        need(int(fields[17]) == 1, "observer_multithreaded_task")
        values = {}
        for line in raw_status.decode("ascii").splitlines():
            name, value = line.split(":", 1)
            need(name not in values, "observer_status_duplicate")
            values[name] = value.strip()
        for name, expected in (("Pid", pid), ("Tgid", pid), ("PPid", parent), ("Threads", 1)):
            need(re.fullmatch(r"[0-9]+", values.get(name, "")) is not None
                 and int(values[name]) == expected, "observer_status_identity")
        need(re.fullmatch(r"[0-9]+", values.get("TracerPid", "")) is not None,
             "observer_status_tracer")
        tracer = _integer(int(values["TracerPid"]), "observer_tracer_pid", 0, _PID_MAX)
        return TaskIdentity(pid, parent, start), fields[0], tracer
    except (ValueError, KeyError, IndexError, UnicodeError) as exc:
        if isinstance(exc, NativeEntryError):
            raise
        raise NativeEntryError("observer_task_identity_invalid") from exc


@dataclass(frozen=True)
class TaskIdentity:
    pid: int
    parent_pid: int
    starttime: int

    def __post_init__(self):
        _integer(self.pid, "observer_task_pid", 2, _PID_MAX)
        _integer(self.parent_pid, "observer_task_parent", 1, _PID_MAX)
        _integer(self.starttime, "observer_task_start", 1)


@dataclass(frozen=True)
class OwnedTask:
    role: str
    identity: TaskIdentity
    pidfd: int
    pidfd_identity: tuple[int, int]
    obligation: int


@dataclass(frozen=True)
class HeldStop:
    task: OwnedTask
    epoch: int
    wait_status: int
    stat_bytes: bytes
    status_bytes: bytes


class OwnershipLedger:
    """Creation obligations survive failed admission and numeric PID reuse.

    Call ``record_creation`` before validating any spawn/birth record. An invalid
    or duplicated identity remains an unresolved obligation. Only its admitted
    role can discharge its token. Removal of an older task cannot clear a later
    rejected creation with the same numeric PID.
    """

    def __init__(self, observer_pid):
        self.observer_pid = _integer(observer_pid, "observer_pid", 2, _PID_MAX)
        self._obligations = []
        self._overflow = 0
        self._tasks = {}
        self._held = {}
        self._epochs = {}
        self._terminal = set()
        self._terminated = set()
        self._removed = set()
        self._drained = False
        self._failure = None

    def record_creation(self, pid, *, source):
        # Record first, including malformed source/PID; admission performs checks.
        if len(self._obligations) >= LIMITS["events"]:
            self._overflow += 1
            self.fail("observer_creation_obligation_overflow")
            raise NativeEntryError("observer_creation_obligation_overflow")
        token = len(self._obligations)
        valid_pid = pid if type(pid) is int and 2 <= pid <= _PID_MAX else None
        valid_source = source if type(source) is str and source in ("spawn", "fork") else None
        self._obligations.append((token, valid_pid, valid_source))
        self._drained = False
        return token

    def admit(self, token, *, role, identity, pidfd, pidfd_identity):
        _integer(token, "observer_obligation", 0, len(self._obligations) - 1)
        need(type(identity) is TaskIdentity and type(role) is str and role in ("L", "R", "T"),
             "observer_admission_type")
        _, pid, source = self._obligations[token]
        expected_source = "spawn" if role == "L" else "fork"
        need(pid == identity.pid and source == expected_source, "observer_obligation_identity")
        need(not self._drained and role not in self._tasks
             and len(self._tasks) < LIMITS["tasks"]
             and not any(t.obligation == token or t.identity.pid == pid for t in self._tasks.values())
             and pid != self.observer_pid, "observer_owned_identity_reuse")
        expected_parent = self.observer_pid if role == "L" else self._tasks.get("L" if role == "R" else "R")
        if type(expected_parent) is OwnedTask:
            expected_parent = expected_parent.identity.pid
        need(type(expected_parent) is int and identity.parent_pid == expected_parent,
             "observer_owned_parent")
        _integer(pidfd, "observer_pidfd", 0, _PID_MAX)
        need(type(pidfd_identity) is tuple and len(pidfd_identity) == 2,
             "observer_pidfd_identity")
        for value in pidfd_identity:
            _integer(value, "observer_pidfd_identity")
        need(not any(t.pidfd == pidfd or t.pidfd_identity == pidfd_identity
                     for t in self._tasks.values()), "observer_pidfd_reuse")
        task = OwnedTask(role, identity, pidfd, pidfd_identity, token)
        self._tasks[role] = task
        self._epochs[role] = 0
        return task

    def task(self, role):
        need(type(role) is str and role in self._tasks, "observer_unowned_task")
        return self._tasks[role]

    def hold_stop(self, role, *, wait_status, stat_bytes, status_bytes):
        task = self.task(role)
        _integer(wait_status, "observer_wait_status", 0, 0xFFFFFFFF)
        need(os.WIFSTOPPED(wait_status) and role not in self._held
             and role not in self._terminated, "observer_not_new_stop")
        identity, state, tracer = _identity_fields(stat_bytes, status_bytes)
        need(identity == task.identity and state == b"t" and tracer == self.observer_pid,
             "observer_stop_identity")
        epoch = self._epochs[role] + 1
        self._epochs[role] = epoch
        held = HeldStop(task, epoch, wait_status, stat_bytes, status_bytes)
        self._held[role] = held
        return held

    def held(self, role):
        self.task(role)
        need(role in self._held and role not in self._terminated, "observer_task_not_held")
        return self._held[role]

    def assert_held(self, held):
        need(type(held) is HeldStop and self._held.get(held.task.role) is held
             and held.task.role not in self._terminated, "observer_stale_stop")

    def release_stop(self, role):
        # Bookkeeping only. No native continuation exists in this module.
        held = self.held(role)
        need(role not in self._terminal, "observer_terminal_restart_forbidden")
        del self._held[role]
        return held

    def seal_terminal(self):
        held = self.held("T")
        need(held.wait_status == _WAIT_EXEC, "observer_terminal_exec_event")
        self._terminal.add("T")

    def record_termination(self, role, wait_status):
        self.task(role)
        _integer(wait_status, "observer_termination_status", 0, 0xFFFFFFFF)
        need(os.WIFEXITED(wait_status) or os.WIFSIGNALED(wait_status), "observer_nonterminal_wait")
        self._terminated.add(role)
        self._held.pop(role, None)

    def record_removal(self, role, *, pidfd_events):
        self.task(role)
        _integer(pidfd_events, "observer_pidfd_events", 0, 0xFFFF)
        need(role in self._terminated and bool(pidfd_events & select.POLLHUP)
             and not pidfd_events & (select.POLLERR | select.POLLNVAL), "observer_final_removal_missing")
        self._removed.add(role)

    def record_wait_drained(self, observed_errno):
        need(type(observed_errno) is int and observed_errno == errno.ECHILD,
             "observer_wait_ledger_not_drained")
        need(all(role in self._removed for role in self._tasks),
             "observer_wait_drained_before_owned_removal")
        self._drained = True

    def fail(self, code):
        need(type(code) is str and re.fullmatch(r"[a-z][a-z0-9_]{0,127}", code) is not None,
             "observer_failure_code")
        if self._failure is None:
            self._failure = code

    def summary(self):
        discharged = {self._tasks[role].obligation for role in self._removed}
        unresolved = [token for token, _, _ in self._obligations if token not in discharged]
        result = {"creation_obligation_count": len(self._obligations),
                  "creation_obligation_overflow": self._overflow,
                  "unresolved_obligations": unresolved,
                  "owned_roles": sorted(self._tasks), "terminated_roles": sorted(self._terminated),
                  "removed_roles": sorted(self._removed), "wait_drained": self._drained,
                  "first_failure": self._failure,
                  "cleanup_ledger_complete": not unresolved and self._overflow == 0 and self._drained,
                  "native_cleanup_verified": False}
        return parse(canonical(result), maximum=LIMITS["request_bytes"])


class BoundedJournal:
    """Immutable per-event bytes with absolute observation/cleanup deadlines."""

    def __init__(self):
        self._clock = time.monotonic_ns
        self._started = self._clock()
        self._last = self._started
        self._cleanup_start = None
        self._events = []
        self._size = 3  # exact JSON array framing: [ + ] + newline
        self._failure = None
        self._cleanup_failures = []
        self.evidence_origin = "unqualified_observer_component"

    @classmethod
    def _for_authored_validation(cls, *, times):
        need(type(times) in (list, tuple) and len(times) > 0, "observer_authored_clock")
        for value in times:
            _integer(value, "observer_authored_clock")
        instance = object.__new__(cls)
        values = iter(tuple(times))
        instance._clock = lambda: next(values)
        instance._started = instance._clock()
        instance._last = instance._started
        instance._cleanup_start = None
        instance._events = []
        instance._size = 3
        instance._failure = None
        instance._cleanup_failures = []
        instance.evidence_origin = AUTHOR_ORIGIN
        return instance

    def check_deadline(self):
        try:
            current = self._clock()
        except StopIteration as exc:
            raise NativeEntryError("observer_authored_clock_exhausted") from exc
        _integer(current, "observer_clock")
        if current < self._last:
            self.fail("observer_clock_regressed")
            raise NativeEntryError("observer_clock_regressed")
        self._last = current
        start = self._started if self._cleanup_start is None else self._cleanup_start
        seconds = LIMITS["observation_seconds"] if self._cleanup_start is None else LIMITS["cleanup_seconds"]
        if current - start > seconds * 1000000000:
            self.fail("observer_deadline_exceeded")
            raise NativeEntryError("observer_deadline_exceeded")
        return current

    def begin_cleanup(self):
        need(self._cleanup_start is None, "observer_cleanup_already_started")
        # Cleanup remains possible after the observation deadline has expired.
        try:
            current = self._clock()
        except StopIteration as exc:
            raise NativeEntryError("observer_authored_clock_exhausted") from exc
        _integer(current, "observer_clock")
        need(current >= self._last, "observer_clock_regressed")
        self._last = current
        self._cleanup_start = current
        return current

    def fail(self, code):
        need(type(code) is str and re.fullmatch(r"[a-z][a-z0-9_]{0,127}", code) is not None,
             "observer_failure_code")
        if self._failure is None:
            self._failure = code
        if self._cleanup_start is not None and code not in self._cleanup_failures:
            self._cleanup_failures.append(code)

    def append(self, operation, values):
        need(type(operation) is str and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", operation) is not None,
             "observer_journal_operation")
        need(type(values) is dict and not set(values) & {"seq", "t_ns", "phase", "op"},
             "observer_journal_reserved_fields")
        current = self.check_deadline()
        cleanup = self._cleanup_start is not None
        cap = LIMITS["events"] if cleanup else LIMITS["events"] - LIMITS["cleanup_event_reserve"]
        need(len(self._events) < cap, "observer_journal_event_budget")
        event = {"seq": len(self._events), "t_ns": current - self._started,
                 "phase": "cleanup" if cleanup else "observation", "op": operation, **values}
        encoded = canonical(event).rstrip(b"\n")
        maximum = LIMITS["capture_bytes"] - JOURNAL_RECORD_RESERVE
        if not cleanup:
            maximum -= JOURNAL_CLEANUP_RESERVE
        new_size = self._size + len(encoded) + bool(self._events)
        need(new_size <= maximum, "observer_journal_byte_budget")
        # Parse independently to reject encodings outside the strict JSON policy.
        parse(encoded, maximum=maximum)
        self._events.append(encoded)
        self._size = new_size
        return encoded

    def events_bytes(self):
        return b"[" + b",".join(self._events) + b"]\n"

    @property
    def events(self):
        return tuple(self._events)

    def summary(self):
        return {"event_count": len(self._events), "event_bytes": self._size,
                "evidence_origin": self.evidence_origin, "first_failure": self._failure,
                "cleanup_failures": list(self._cleanup_failures),
                "native_watchdog_qualified": False, "native_execution_observed": False}


@dataclass(frozen=True)
class RawRead:
    role: str
    stop_epoch: int
    operation: str
    selector: str
    data: bytes
    evidence_origin: str


@dataclass(frozen=True)
class MemoryRead:
    role: str
    stop_epoch: int
    address: int
    requested_address: int
    requested_size: int
    raw_bytes: bytes
    evidence_origin: str

    @property
    def data(self):
        offset = self.requested_address - self.address
        return self.raw_bytes[offset:offset + self.requested_size]


class _LinuxReadOnlyTransport:
    """Unqualified native primitives, unreachable from public acquisition.

    The operation vocabulary contains no state-mutating ptrace requests. Each
    handle is opened here and closed by this transport; no numeric-PID fallback
    exists after pinning a proc directory. Do not construct this class as a
    substitute for the missing selected host/admission adapter.
    """
    origin = "unqualified_native_read_only_transport"

    def __init__(self, journal):
        self.journal = journal
        self._libc_cache = None
        self._proc = {}

    def _libc(self):
        if self._libc_cache is None:
            need(sys.platform == "linux" and struct.calcsize("P") == 8
                 and os.uname().machine == "x86_64", "observer_native_abi_unqualified")
            libc = ctypes.CDLL(None, use_errno=True)
            libc.ptrace.restype = ctypes.c_long
            libc.ptrace.argtypes = (ctypes.c_uint, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
            self._libc_cache = libc
        return self._libc_cache

    def _ptrace(self, request, pid, address, data):
        need(type(request) is int and request in _PTRACE_READ_REQUESTS,
             "observer_ptrace_request_forbidden")
        _integer(pid, "observer_ptrace_pid", 2, _PID_MAX)
        self.journal.check_deadline()
        libc = self._libc()
        ctypes.set_errno(0)
        result = libc.ptrace(request, pid, ctypes.c_void_p(address), ctypes.c_void_p(data))
        error = ctypes.get_errno()
        self.journal.check_deadline()
        if result == -1 and error:
            raise OSError(error, "read-only ptrace observation failed")
        return result

    def _proc_fd(self, pid):
        if pid not in self._proc:
            self.journal.check_deadline()
            root = _open_directory("/proc")
            try:
                # Check procfs before interpreting a numeric directory as a task.
                buf = ctypes.create_string_buffer(256)
                libc = self._libc()
                ctypes.set_errno(0)
                result = libc.fstatfs(root, ctypes.byref(buf))
                if result != 0:
                    raise OSError(ctypes.get_errno(), "procfs identity unavailable")
                need(struct.unpack_from("l", buf.raw)[0] == 0x9FA0, "observer_procfs_identity")
                descriptor = os.open(str(pid), _DIRECTORY_FLAGS, dir_fd=root)
            finally:
                os.close(root)
            self._proc[pid] = descriptor
            self.journal.check_deadline()
        return self._proc[pid]

    def invoke(self, operation, arguments):
        # Dispatch allowlist is checked before any access to libc, /proc or FDs.
        need(type(operation) is str and operation in ("pidfd_identity", "proc", "link", "fdinfo", "fdnames",
                           "registers", "syscall_info", "event_message", "peek_word"),
             "observer_transport_operation_forbidden")
        need(type(arguments) is tuple, "observer_transport_arguments")
        self.journal.check_deadline()
        if operation == "pidfd_identity":
            need(len(arguments) == 1, "observer_transport_arguments")
            fd = _integer(arguments[0], "observer_pidfd", 0, _PID_MAX)
            info = os.fstat(fd)
            result = (info.st_dev, info.st_ino)
        else:
            need(len(arguments) >= 1, "observer_transport_arguments")
            pid = _integer(arguments[0], "observer_transport_pid", 2, _PID_MAX)
            if operation in ("proc", "fdinfo"):
                need(len(arguments) == 3, "observer_transport_arguments")
                name, maximum = arguments[1:]
                _integer(maximum, "observer_proc_read_limit", 1, LIMITS["raw_read_bytes"])
                need(type(name) is str, "observer_proc_name")
                if operation == "proc":
                    need(name in _PROC_NAMES, "observer_proc_name")
                    directory, leaf, owned_directory = self._proc_fd(pid), name, False
                else:
                    need(re.fullmatch(r"0|[1-9][0-9]{0,9}", name) is not None,
                         "observer_descriptor_number")
                    directory = os.open("fdinfo", _DIRECTORY_FLAGS, dir_fd=self._proc_fd(pid))
                    leaf, owned_directory = name, True
                try:
                    result = _read_at(directory, leaf, maximum, proc=True, deadline=self.journal.check_deadline)
                finally:
                    if owned_directory:
                        os.close(directory)
            elif operation == "link":
                need(len(arguments) == 2 and type(arguments[1]) is str, "observer_transport_arguments")
                name = arguments[1]
                need(name in _PROC_LINKS or re.fullmatch(r"fd/(0|[1-9][0-9]{0,9})", name),
                     "observer_link_name")
                if "/" in name:
                    parent, leaf = name.split("/", 1)
                    directory = os.open(parent, _DIRECTORY_FLAGS, dir_fd=self._proc_fd(pid))
                    try:
                        result = os.readlink(os.fsencode(leaf), dir_fd=directory)
                    finally:
                        os.close(directory)
                else:
                    result = os.readlink(os.fsencode(name), dir_fd=self._proc_fd(pid))
                need(type(result) is bytes and len(result) <= 4096, "observer_link_extent")
            elif operation == "fdnames":
                need(len(arguments) == 1, "observer_transport_arguments")
                directory = os.open("fd", _DIRECTORY_FLAGS, dir_fd=self._proc_fd(pid))
                try:
                    names = []
                    with os.scandir(directory) as entries:
                        for item in entries:
                            self.journal.check_deadline()
                            need(len(names) < 64 and re.fullmatch(r"0|[1-9][0-9]{0,9}", item.name),
                                 "observer_descriptor_roster")
                            names.append(int(item.name))
                    result = tuple(sorted(names))
                finally:
                    os.close(directory)
            elif operation == "registers":
                need(len(arguments) == 1, "observer_transport_arguments")
                class IOVec(ctypes.Structure):
                    _fields_ = (("base", ctypes.c_void_p), ("length", ctypes.c_size_t))
                buffer = ctypes.create_string_buffer(216)
                vector = IOVec(ctypes.addressof(buffer), len(buffer))
                need(self._ptrace(0x4204, pid, 1, ctypes.addressof(vector)) == 0
                     and vector.length == 216, "observer_register_extent")
                result = buffer.raw
            elif operation == "syscall_info":
                need(len(arguments) == 1, "observer_transport_arguments")
                buffer = ctypes.create_string_buffer(88)
                extent = self._ptrace(0x420E, pid, len(buffer), ctypes.addressof(buffer))
                need(extent in (24, 33, 80, 84), "observer_syscall_info_extent")
                result = buffer.raw[:extent]
            elif operation == "event_message":
                need(len(arguments) == 1, "observer_transport_arguments")
                word = ctypes.c_ulonglong()
                need(self._ptrace(0x4201, pid, 0, ctypes.addressof(word)) == 0,
                     "observer_event_message_return")
                result = struct.pack("<Q", word.value)
            else:
                need(len(arguments) == 2, "observer_transport_arguments")
                address = _integer(arguments[1], "observer_memory_address", 1, _U64 - 7)
                need(address % 8 == 0, "observer_peek_alignment")
                result = struct.pack("<Q", self._ptrace(2, pid, address, 0) & _U64)
        self.journal.check_deadline()
        return result

    def close(self):
        for descriptor in self._proc.values():
            os.close(descriptor)
        self._proc.clear()


class _AuthoredTransport:
    """Fixed expected calls/results, with no executable callback or live fallback."""
    origin = AUTHOR_ORIGIN

    def __init__(self, responses):
        need(type(responses) in (tuple, list), "observer_authored_responses")
        self._responses = []
        for row in responses:
            need(type(row) is tuple and len(row) == 3 and type(row[0]) is str
                 and type(row[1]) is tuple, "observer_authored_response")
            result = row[2]
            need(type(result) in (bytes, int, tuple), "observer_authored_response_result")
            if type(result) is tuple:
                need(all(type(item) is int for item in result), "observer_authored_response_result")
            self._responses.append(row)
        self._responses = tuple(self._responses)
        self._position = 0

    def invoke(self, operation, arguments):
        need(self._position < len(self._responses), "observer_authored_response_exhausted")
        wanted_operation, wanted_arguments, result = self._responses[self._position]
        need((operation, arguments) == (wanted_operation, wanted_arguments), "observer_authored_call_mismatch")
        self._position += 1
        return result

    @property
    def consumed(self):
        return self._position


def _retain_io_failure(method):
    @functools.wraps(method)
    def wrapped(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except (NativeEntryError, OSError) as exc:
            code = exc.code if isinstance(exc, NativeEntryError) else "observer_io_errno_" + str(exc.errno)
            if re.fullmatch(r"[a-z][a-z0-9_]{0,127}", code) is None:
                code = "observer_io_failed"
            self.ledger.fail(code)
            self.journal.fail(code)
            raise
    return wrapped


class ObservationIO:
    """Read-only per-stop coordinator. Live construction remains closed."""

    def __init__(self, *args, **kwargs):
        raise NativeEntryError("native_observer_host_qualification_required")

    @classmethod
    def _for_authored_validation(cls, ledger, journal, responses):
        need(type(ledger) is OwnershipLedger and type(journal) is BoundedJournal
             and journal.evidence_origin == AUTHOR_ORIGIN, "observer_authored_context")
        instance = object.__new__(cls)
        instance.ledger, instance.journal = ledger, journal
        instance._transport = _AuthoredTransport(responses)
        instance._memory_totals = {}
        return instance

    def _invoke(self, held, operation, arguments):
        self.ledger.assert_held(held)
        self.journal.check_deadline()
        result = self._transport.invoke(operation, arguments)
        self.journal.check_deadline()
        self.ledger.assert_held(held)
        return result

    def _guard(self, held):
        self.ledger.assert_held(held)
        task = held.task
        current = self._invoke(held, "pidfd_identity", (task.pidfd,))
        need(current == task.pidfd_identity, "observer_pidfd_changed")
        raw_stat = self._invoke(held, "proc", (task.identity.pid, "stat", LIMITS["raw_read_bytes"]))
        raw_status = self._invoke(held, "proc", (task.identity.pid, "status", LIMITS["raw_read_bytes"]))
        identity, state, tracer = _identity_fields(raw_stat, raw_status)
        need(identity == task.identity and state == b"t" and tracer == self.ledger.observer_pid,
             "observer_live_task_changed")
        return raw_stat, raw_status

    @_retain_io_failure
    def read(self, role, operation, selector=""):
        # Reject forbidden operations/selectors before even checking live handles.
        need(type(operation) is str and operation in ("proc", "link", "fdinfo", "fdnames",
                                                        "registers", "syscall_info", "event_message"),
             "observer_read_operation_forbidden")
        need(type(selector) is str, "observer_read_selector")
        if operation == "proc":
            need(selector in _PROC_NAMES, "observer_proc_name")
        elif operation == "link":
            need(selector in _PROC_LINKS or re.fullmatch(r"fd/(0|[1-9][0-9]{0,9})", selector),
                 "observer_link_name")
        elif operation == "fdinfo":
            need(re.fullmatch(r"0|[1-9][0-9]{0,9}", selector), "observer_descriptor_number")
        else:
            need(selector == "", "observer_unused_selector")
        held = self.ledger.held(role)
        before = self._guard(held)
        pid = held.task.identity.pid
        arguments = (pid, selector, LIMITS["raw_read_bytes"]) if operation in ("proc", "fdinfo") else (
            (pid, selector) if operation == "link" else (pid,))
        result = self._invoke(held, operation, arguments)
        if operation == "fdnames":
            need(type(result) is tuple and len(result) <= 64
                 and all(type(x) is int and 0 <= x <= _PID_MAX for x in result)
                 and tuple(sorted(set(result))) == result, "observer_descriptor_roster")
            raw = canonical(list(result))
        else:
            need(type(result) is bytes and len(result) <= LIMITS["raw_read_bytes"], "observer_read_extent")
            raw = result
        after = self._guard(held)
        # stat runtime counters may change; compare parsed identity/stop state.
        need(_identity_fields(*before) == _identity_fields(*after), "observer_identity_discontinuity")
        self.journal.append("read", {"role": role, "stop_epoch": held.epoch,
            "operation": operation, "selector": selector, "raw_hex": raw.hex(),
            "before_stat_hex": before[0].hex(), "before_status_hex": before[1].hex(),
            "after_stat_hex": after[0].hex(), "after_status_hex": after[1].hex()})
        return RawRead(role, held.epoch, operation, selector, raw, self._transport.origin)

    @_retain_io_failure
    def read_memory(self, role, *, address, size):
        _integer(address, "observer_memory_address", 1, _U64)
        _integer(size, "observer_memory_size", 1, LIMITS["raw_read_bytes"])
        need(address <= _U64 - size, "observer_memory_overflow")
        low, high = address & ~7, (address + size + 7) & ~7
        need(low > 0 and high <= _U64 and high - low <= LIMITS["raw_read_bytes"],
             "observer_aligned_memory_extent")
        held = self.ledger.held(role)
        key = (role, held.epoch)
        total = self._memory_totals.get(key, 0) + high - low
        need(total <= LIMITS["memory_bytes_per_stop"], "observer_memory_stop_budget")
        self._memory_totals[key] = total  # failed reads consume their attempted budget
        before = self._guard(held)
        pid = held.task.identity.pid
        maps = self._invoke(held, "proc", (pid, "maps", LIMITS["raw_read_bytes"]))
        need(type(maps) is bytes and len(maps) <= LIMITS["raw_read_bytes"], "observer_maps_extent")
        ranges = []
        for line in maps.splitlines():
            fields = line.split()
            need(len(fields) >= 5 and re.fullmatch(rb"[0-9a-f]+-[0-9a-f]+", fields[0])
                 and re.fullmatch(rb"[r-][w-][x-][ps]", fields[1]), "observer_maps_shape")
            start, end = (int(value, 16) for value in fields[0].split(b"-"))
            need(0 <= start < end <= _U64, "observer_maps_range")
            if fields[1].startswith(b"r") and start <= low and high <= end:
                ranges.append((start, end))
        need(len(ranges) == 1, "observer_memory_not_in_one_readable_mapping")
        chunks = []
        for cursor in range(low, high, 8):
            raw = self._invoke(held, "peek_word", (pid, cursor))
            need(type(raw) is bytes and len(raw) == 8, "observer_peek_extent")
            chunks.append(raw)
        after = self._guard(held)
        need(_identity_fields(*before) == _identity_fields(*after), "observer_identity_discontinuity")
        raw = b"".join(chunks)
        self.journal.append("memory_read", {"role": role, "stop_epoch": held.epoch,
            "address": low, "requested_address": address, "requested_size": size,
            "raw_hex": raw.hex(), "maps_hex": maps.hex(),
            "before_stat_hex": before[0].hex(), "before_status_hex": before[1].hex(),
            "after_stat_hex": after[0].hex(), "after_status_hex": after[1].hex()})
        return MemoryRead(role, held.epoch, low, address, size, raw, self._transport.origin)


def _open_directory(path):
    absolute = Path(os.path.abspath(os.fspath(path)))
    descriptor = os.open(absolute.anchor, _DIRECTORY_FLAGS)
    try:
        for part in absolute.parts[1:]:
            following = os.open(part, _DIRECTORY_FLAGS, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = following
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def _file_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _read_at(directory, name, maximum, *, proc=False, deadline=None):
    _integer(maximum, "observer_file_read_limit", 0, LIMITS["capture_bytes"])
    need(type(name) is str and _NAME.fullmatch(name) is not None, "observer_file_name")
    if deadline:
        deadline()
    descriptor = os.open(name, _FILE_FLAGS, dir_fd=directory)
    try:
        before = os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "observer_file_type_or_size")
        data = bytearray()
        while len(data) <= maximum:
            if deadline:
                deadline()
            block = os.read(descriptor, min(65536, maximum + 1 - len(data)))
            if deadline:
                deadline()
            if not block:
                break
            data.extend(block)
        need(len(data) <= maximum, "observer_file_read_overflow")
        after = os.fstat(descriptor)
        named = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if proc:
            # proc counters may change without replacing the proc inode.
            need((before.st_dev, before.st_ino, before.st_mode, before.st_nlink)
                 == (after.st_dev, after.st_ino, after.st_mode, after.st_nlink)
                 == (named.st_dev, named.st_ino, named.st_mode, named.st_nlink),
                 "observer_proc_file_replaced")
        else:
            need(_file_identity(before) == _file_identity(after) == _file_identity(named)
                 and len(data) == before.st_size, "observer_file_changed")
        return bytes(data)
    finally:
        os.close(descriptor)


def _names(names):
    need(type(names) in (tuple, list, set, frozenset), "observer_packet_roster_type")
    need(0 < len(names) <= LIMITS.get("capture_members", 2048), "observer_packet_member_budget")
    result = []
    for name in names:
        need(type(name) is str and 0 < len(name) <= 512 and len(name.split("/")) <= 8 and all(
            _NAME.fullmatch(part) is not None and part not in (".", "..")
            for part in name.split("/")), "observer_packet_member_name")
        result.append(name)
    need(len(set(result)) == len(result), "observer_packet_duplicate_member")
    selected = set(result)
    need(not any("/".join(name.split("/")[:i]) in selected
                 for name in selected for i in range(1, len(name.split("/")))),
         "observer_packet_file_directory_collision")
    parents = {"/".join(name.split("/")[:i]) for name in selected
               for i in range(1, len(name.split("/")))}
    need(len(selected) + len(parents) <= LIMITS.get("capture_members", 2048),
         "observer_packet_directory_budget")
    return frozenset(selected)


def _read_tree(directory, expected):
    files = {}
    budget = LIMITS["capture_bytes"]
    def walk(fd, prefix):
        nonlocal budget
        remainder = {name[len(prefix):] for name in expected if name.startswith(prefix)}
        names = {name.split("/", 1)[0] for name in remainder}
        actual = []
        with os.scandir(fd) as entries:
            for entry in entries:
                need(len(actual) < len(names) and entry.name in names,
                     "observer_packet_unexpected_member")
                actual.append(entry.name)
        need(set(actual) == names, "observer_packet_missing_member")
        for name in sorted(names):
            path = prefix + name
            if path in expected:
                raw = _read_at(fd, name, budget)
                budget -= len(raw)
                files[path] = raw
            else:
                child = os.open(name, _DIRECTORY_FLAGS, dir_fd=fd)
                try:
                    before = os.fstat(child)
                    walk(child, path + "/")
                    named = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    need((before.st_dev, before.st_ino) == (named.st_dev, named.st_ino),
                         "observer_packet_directory_replaced")
                finally:
                    os.close(child)
        # Detect a newly inserted or removed member after the initial walk.
        with os.scandir(fd) as entries:
            after = []
            for entry in entries:
                need(len(after) < len(names), "observer_packet_roster_changed")
                after.append(entry.name)
        need(set(after) == names, "observer_packet_roster_changed")
    walk(directory, "")
    return files


def read_packet(directory, *, expected_names):
    expected = _names(expected_names)
    fd = _open_directory(directory)
    try:
        owned = os.fstat(fd)
        files = _read_tree(fd, expected)
        current_fd = _open_directory(directory)
        try:
            current = os.fstat(current_fd)
            need((owned.st_dev, owned.st_ino) == (current.st_dev, current.st_ino),
                 "observer_public_packet_replaced")
        finally:
            os.close(current_fd)
        return MappingProxyType(files)
    finally:
        os.close(fd)


def _rename_noreplace(parent, source, destination):
    """Atomic publication that cannot replace an existing public name."""
    libc = ctypes.CDLL(None, use_errno=True)
    need(hasattr(libc, "renameat2"), "observer_create_only_rename_unavailable")
    rename = libc.renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    ctypes.set_errno(0)
    if rename(parent, os.fsencode(source), parent, os.fsencode(destination), 1) != 0:
        raise OSError(ctypes.get_errno(), "create-only packet publication failed")


def publish_packet(directory, members, *, expected_names):
    """Write private staging bytes then publish once with RENAME_NOREPLACE.

    Existing outputs are never overwritten. On failure an owned private staging
    directory may remain; this function never removes a replaced public path.
    The caller must preserve/report publication failure as an incomplete result.
    """
    expected = _names(expected_names)
    need(type(members) in (dict, MappingProxyType) and set(members) == set(expected),
         "observer_packet_roster")
    snapshot = {}
    total = 0
    for name in sorted(expected):
        raw = members[name]
        need(type(raw) is bytes, "observer_packet_bytes")
        total += len(raw)
        need(total <= LIMITS["capture_bytes"], "observer_packet_byte_budget")
        snapshot[name] = raw
    target = Path(os.path.abspath(os.fspath(directory)))
    need(target.name not in ("", ".", ".."), "observer_packet_output_name")
    parent = _open_directory(target.parent)
    root = None
    stage = ".pulse-entry-" + secrets.token_hex(16)
    try:
        # No retry: a collision is a failed publication, not another attempt.
        os.mkdir(stage, 0o700, dir_fd=parent)
        stage_named = os.stat(stage, dir_fd=parent, follow_symlinks=False)
        root = os.open(stage, _DIRECTORY_FLAGS, dir_fd=parent)
        owned = os.fstat(root)
        need((stage_named.st_dev, stage_named.st_ino) == (owned.st_dev, owned.st_ino)
             and stat.S_IMODE(owned.st_mode) == 0o700, "observer_staging_directory_changed")
        for name, raw in snapshot.items():
            components = name.split("/")
            fd = os.dup(root)
            try:
                for part in components[:-1]:
                    try:
                        os.mkdir(part, 0o700, dir_fd=fd)
                    except FileExistsError:
                        pass
                    child = os.open(part, _DIRECTORY_FLAGS, dir_fd=fd)
                    os.close(fd)
                    fd = child
                descriptor = os.open(components[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL
                                     | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=fd)
                with os.fdopen(descriptor, "wb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
            finally:
                os.close(fd)
        need(_read_tree(root, expected) == snapshot, "observer_packet_write_readback")
        stage_after = os.stat(stage, dir_fd=parent, follow_symlinks=False)
        need((owned.st_dev, owned.st_ino) == (stage_after.st_dev, stage_after.st_ino),
             "observer_staging_directory_replaced")
        _rename_noreplace(parent, stage, target.name)
        need(dict(read_packet(target, expected_names=expected)) == snapshot,
             "observer_public_packet_readback")
        public = _open_directory(target)
        try:
            current = os.fstat(public)
            need((owned.st_dev, owned.st_ino) == (current.st_dev, current.st_ino),
                 "observer_public_packet_replaced")
        finally:
            os.close(public)
        return MappingProxyType({name: MappingProxyType(binding(raw)) for name, raw in snapshot.items()})
    finally:
        if root is not None:
            os.close(root)
        os.close(parent)
