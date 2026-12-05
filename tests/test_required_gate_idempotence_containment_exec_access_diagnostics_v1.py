"""Bounded observer diagnostics only; never execute or compile a probe.

Every process/file observation below is authored or mocked. The tests exercise
the actual observer methods without loading libc, starting a process, changing
credentials/permissions, or interpreting diagnostic output as qualification.
"""
from __future__ import annotations

import copy
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import struct
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qualify_required_gate_idempotence_containment_task_guard_v1 as producer
from test_required_gate_idempotence_containment_task_guard_qualification_v1 import helpers, probe

NativeBackend = producer.NativeBackend
PID, OBSERVER, PROC_FD, STARTTIME = 3315, 3300, 42, 1234567
EXPECTED_FIELDS = (
    ("uid_map", 128), ("gid_map", 128), ("setgroups", 32),
    ("attr/current", 256), ("attr/apparmor/current", 256), ("fdinfo/3", 256),
)
FIELD_BYTES = {
    "uid_map": b"", "gid_map": b"", "setgroups": b"allow\n",
    "attr/current": b"authored-userns-profile (enforce)\n",
    "attr/apparmor/current": b"authored-userns-profile (enforce)\n",
    "fdinfo/3": b"pos:\t0\nflags:\t02100000\nmnt_id:\t0\nino:\t991\n",
}
LINKS = {"ns/user": "user:[101]", "ns/mnt": "mnt:[102]",
         "fd/3": "/memfd:authored-probe (deleted)"}


def failure_info(result=-errno.EACCES, error=1):
    return struct.pack("<B3xIQQqB", 2, 0xC000003E, 0x401000,
                       0x7FFF0000, result, error)


def raw_identity(pid=PID, observer=OBSERVER):
    fields = ["0"] * 22
    fields[0], fields[1], fields[17], fields[19] = "t", str(observer), "1", str(STARTTIME)
    task_stat = (f"{pid} (authored-probe) " + " ".join(fields) + "\n").encode("ascii")
    task_status = (f"Pid:\t{pid}\nTgid:\t{pid}\nPPid:\t3314\n"
        f"TracerPid:\t{observer}\nThreads:\t1\nNoNewPrivs:\t1\n"
        "Seccomp:\t2\nSeccomp_filters:\t1\n"
        "Uid:\t1001\t1001\t1001\t1001\nGid:\t1001\t1001\t1001\t1001\n").encode("ascii")
    return {"stat": task_stat.hex(), "status": task_status.hex(),
            "syscall_info": failure_info().hex()}


@pytest.fixture(autouse=True)
def prohibit_execution_and_unselected_io(monkeypatch):
    """Use a module-local OS proxy, so pytest's own file access is unaffected."""
    forbidden_calls = []
    def forbidden(name):
        def call(*_args, **_kwargs):
            forbidden_calls.append(name)
            raise RuntimeError("unselected test operation")
        return call
    proxy = SimpleNamespace(**vars(os))
    for name in ("fork", "execve", "system", "chmod", "fchmod", "chown", "fchown",
                 "open", "read", "write", "stat", "readlink", "close", "get_blocking", "set_blocking"):
        setattr(proxy, name, forbidden("os." + name))
    monkeypatch.setattr(producer, "os", proxy)
    for owner, name in ((ctypes, "CDLL"), (subprocess, "run"),
                        (subprocess, "Popen"), (socket, "socket")):
        monkeypatch.setattr(owner, name, forbidden(name))
    yield
    assert forbidden_calls == [], "Diagnostic reached unselected execution or I/O"


@pytest.fixture
def selected(monkeypatch):
    backend = NativeBackend()
    backend.observer_pid = OBSERVER
    backend.case_id = 20
    backend.probe = b"authored-selected-probe-bytes"
    backend.deadline = 1_000_000_000
    monkeypatch.setattr(backend, "clock", lambda: 10_000)
    backend.tasks[PID] = {"procfd": PROC_FD, "pidfd": 10,
        "stopped": True, "terminal": False, "entry": (322, [3, 100, 200, 300, 4096, 0]),
        "order": 2, "hangup": False}
    calls = []
    def read(path, maximum, **options):
        calls.append(("read", path, maximum, options))
        return FIELD_BYTES[path]
    def descriptor_stat(path, **options):
        calls.append(("stat", path, options))
        return SimpleNamespace(st_dev=1, st_ino=991, st_mode=stat.S_IFREG | 0o500,
                               st_uid=1001, st_gid=1001, st_size=10632)
    def readlink(path, **options):
        calls.append(("readlink", path, options))
        return LINKS[path]
    monkeypatch.setattr(backend, "_read_path", read)
    monkeypatch.setattr(producer.os, "stat", descriptor_stat)
    monkeypatch.setattr(producer.os, "readlink", readlink)
    return backend, calls


def decode(backend):
    raw = backend.exec_diagnostic
    assert type(raw) is bytes and 0 < len(raw) <= 4096
    record = json.loads(raw)
    assert raw == producer.checker.canonical(record)
    return record


@pytest.mark.parametrize("case_id", [19, 20, 21])
def test_failed_exec_diagnostic_is_bound_non_authorizing_and_uses_only_selected_paths(selected, case_id):
    backend, calls = selected
    backend.case_id = case_id
    raw = raw_identity()
    original = copy.deepcopy(raw)
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw)
    record = decode(backend)
    assert producer.EXEC_DIAGNOSTIC_LIMIT == 4096
    assert producer.EXEC_DIAGNOSTIC_NS == 100_000_000
    assert producer.EXEC_DIAGNOSTIC_FIELDS == EXPECTED_FIELDS
    assert record["record_type"] == "containment_guard_exec_access_diagnostic_v1"
    assert record["diagnostic_only"] is True and record["qualifies_attempt"] is False
    assert record["authority_effect"] == "none"
    assert (record["case_id"], record["pid"], record["observer_pid"], record["starttime"]) == (
        case_id, PID, OBSERVER, STARTTIME)
    assert record["captured_ns"] == 10_000
    assert (record["result"], record["errno"]) == (-13, 13)
    assert record["probe_sha256"] == hashlib.sha256(backend.probe).hexdigest()
    assert record["stat_sha256"] == hashlib.sha256(bytes.fromhex(raw["stat"])).hexdigest()
    assert record["status_sha256"] == hashlib.sha256(bytes.fromhex(raw["status"])).hexdigest()
    assert record["syscall_info_hex"] == failure_info().hex()
    assert raw == original and backend.exec_diagnostic_attempted is True
    deadline = 100_010_000
    assert calls == [
        *(('read', path, maximum, {"directory": PROC_FD, "deadline": deadline})
          for path, maximum in EXPECTED_FIELDS),
        ("stat", "fd/3", {"dir_fd": PROC_FD, "follow_symlinks": True}),
        *(("readlink", path, {"dir_fd": PROC_FD}) for path in LINKS),
    ]
    assert set(record["observations"]) == set(FIELD_BYTES) | set(LINKS) | {"fd3_stat"}
    for field, raw_bytes in FIELD_BYTES.items():
        assert record["observations"][field] == {"status": "captured", "hex": raw_bytes.hex()}
    assert record["observations"]["fd3_stat"]["st_mode"] == stat.S_IFREG | 0o500


@pytest.mark.parametrize("fault", ["case", "pid", "running", "terminal", "procfd",
    "no_entry", "syscall", "fd", "flags", "exit_op", "short_exit", "success", "error_bit", "errno_range"])
def test_unselected_or_nonfailed_stop_never_starts_diagnostic_io(selected, fault):
    backend, calls = selected
    pid, info = PID, failure_info()
    task = backend.tasks[PID]
    if fault == "case": backend.case_id = 18
    elif fault == "pid": pid += 1
    elif fault == "running": task["stopped"] = False
    elif fault == "terminal": task["terminal"] = True
    elif fault == "procfd": task["procfd"] = None
    elif fault == "no_entry": task["entry"] = None
    elif fault == "syscall": task["entry"] = (59, task["entry"][1])
    elif fault == "fd": task["entry"][1][0] = 4
    elif fault == "flags": task["entry"][1][4] = 0
    elif fault == "exit_op": info = b"\x01" + info[1:]
    elif fault == "short_exit": info = info[:32]
    elif fault == "success": info = failure_info(0, 0)
    elif fault == "error_bit": info = failure_info(-13, 0)
    elif fault == "errno_range": info = failure_info(-4096, 1)
    backend._capture_exec_failure_diagnostic(pid, info, raw_identity())
    assert calls == []
    assert backend.exec_diagnostic is None and not backend.exec_diagnostic_attempted


@pytest.mark.parametrize("fault", ["stat_pid", "status_pid", "tracer", "bad_stat", "missing_status", "deadline"])
def test_identity_or_expired_budget_consumes_attempt_without_metadata_io(selected, fault):
    backend, calls = selected
    raw = raw_identity()
    if fault == "stat_pid": raw["stat"] = raw_identity(PID + 1)["stat"]
    elif fault == "status_pid": raw["status"] = raw_identity(PID + 1)["status"]
    elif fault == "tracer": raw["status"] = raw_identity(observer=OBSERVER + 1)["status"]
    elif fault == "bad_stat": raw["stat"] = b"invalid stat".hex()
    elif fault == "missing_status": del raw["status"]
    elif fault == "deadline": backend.deadline = 10_000
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw)
    assert backend.exec_diagnostic_attempted and backend.exec_diagnostic is None
    assert calls == []
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw_identity())
    assert calls == []


@pytest.mark.parametrize("failure_at", [path for path, _ in EXPECTED_FIELDS] + ["fd3_stat", "ns/user", "ns/mnt", "fd/3"])
def test_observation_errors_are_bounded_data_and_never_raise_or_retry(selected, monkeypatch, failure_at):
    backend, calls = selected
    old_read, old_stat, old_link = backend._read_path, producer.os.stat, producer.os.readlink
    def fail():
        raise OSError(errno.EACCES, "UNRELATED_PRIVATE_EXCEPTION_TEXT")
    def read(path, maximum, **options):
        if path == failure_at: fail()
        return old_read(path, maximum, **options)
    def descriptor_stat(path, **options):
        if failure_at == "fd3_stat": fail()
        return old_stat(path, **options)
    def readlink(path, **options):
        if path == failure_at: fail()
        return old_link(path, **options)
    monkeypatch.setattr(backend, "_read_path", read)
    monkeypatch.setattr(producer.os, "stat", descriptor_stat)
    monkeypatch.setattr(producer.os, "readlink", readlink)
    raw = raw_identity()
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw)
    record = decode(backend)
    assert record["observations"][failure_at] == {
        "status": "unavailable", "error": "task_guard_native_os_error_13"}
    assert b"UNRELATED_PRIVATE_EXCEPTION_TEXT" not in backend.exec_diagnostic
    before = len(calls)
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw)
    assert len(calls) == before


def test_capture_respects_remaining_case_budget_and_stops_reads_after_budget(selected, monkeypatch):
    backend, calls = selected
    backend.deadline = 10_010
    now = [10_000]
    monkeypatch.setattr(backend, "clock", lambda: now[0])
    original = backend._read_path
    def read(path, maximum, **options):
        value = original(path, maximum, **options)
        now[0] = 10_010
        return value
    monkeypatch.setattr(backend, "_read_path", read)
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw_identity())
    record = decode(backend)
    assert calls == [("read", "uid_map", 128, {"directory": PROC_FD, "deadline": 10_010})]
    assert backend.deadline == 10_010
    assert record["observations"]["uid_map"]["status"] == "captured"
    assert all(value["status"] == "unavailable" for name, value in record["observations"].items()
               if name != "uid_map")


def test_maximum_sized_observations_keep_a_bounded_identity_record(selected, monkeypatch):
    backend, _calls = selected
    monkeypatch.setattr(backend, "_read_path", lambda path, maximum, **kwargs: b"A" * maximum)
    monkeypatch.setattr(producer.os, "readlink", lambda path, **kwargs: "x" * (128 if path == "fd/3" else 64))
    backend._capture_exec_failure_diagnostic(PID, failure_info(), raw_identity())
    record = decode(backend)
    assert (record["pid"], record["starttime"], record["result"]) == (PID, STARTTIME, -13)
    assert record["qualifies_attempt"] is False


def test_syscall_exit_attachment_preserves_raw_event_and_original_entry_lifecycle(selected):
    backend, _calls = selected
    raw = raw_identity()
    original = copy.deepcopy(raw)
    memory = [{"address": 100, "hex": "00"}]
    assert backend._memory_for_stop(PID, failure_info(), raw, memory) is memory
    assert memory == [{"address": 100, "hex": "00"}] and raw == original
    assert backend.tasks[PID]["entry"] is None
    assert decode(backend)["errno"] == 13


def test_unexpected_capture_failure_cannot_replace_the_original_syscall_exit(selected, monkeypatch):
    backend, calls = selected
    raw = raw_identity()
    original = copy.deepcopy(raw)
    def broken(*_args):
        raise KeyboardInterrupt()
    monkeypatch.setattr(backend, "_capture_exec_failure_diagnostic", broken)
    assert backend._memory_for_stop(PID, failure_info(), raw) == []
    assert backend.tasks[PID]["entry"] is None
    assert raw == original and calls == []


def test_authored_graph_self_exec_access_denial_still_fails_the_unchanged_checker(probe):
    """The new side channel cannot supply a missing successful exec event."""
    class AuthoredStop(Exception):
        pass
    class DeniedExecJournal(helpers()._ContainmentGuardQualificationJournal):
        def exec_stop(self, pid, *, initial=False):
            if initial:
                return super().exec_stop(pid, initial=True)
            self.leave(pid, 322, (3, 0x402100, 0x600500, 0x600600, 4096, 0), result=-13)
            raise AuthoredStop()
    authored = DeniedExecJournal(20, probe)
    with pytest.raises(AuthoredStop):
        authored.complete()
    original = copy.deepcopy(authored.events)
    state = producer.checker.TraceState(20, authored.observer, probe)
    with pytest.raises(producer.checker.QualificationError, match="containment_guard_qualification_exec_failed"):
        for event in authored.events:
            state.consume(event)
    assert not state.finished and authored.events == original


@pytest.mark.parametrize("blocking", [False, True])
@pytest.mark.parametrize("failure_at", [None, "get", "set", "write", "restore", "short"])
def test_emission_is_one_nonblocking_write_with_no_retry_even_when_output_fails(selected, monkeypatch, blocking, failure_at):
    backend, _calls = selected
    payload = b'{"diagnostic_only":true,"qualifies_attempt":false}\n'
    backend.exec_diagnostic = payload
    calls = []
    def get(fd):
        calls.append(("get", fd))
        if failure_at == "get": raise OSError(errno.EBADF, "unavailable")
        return blocking
    def set_blocking(fd, value):
        calls.append(("set", fd, value))
        if failure_at == "set" and len(calls) == 2: raise OSError(errno.EBADF, "unavailable")
        if failure_at == "restore" and len(calls) > 2: raise KeyboardInterrupt()
    def write(fd, raw):
        calls.append(("write", fd, raw))
        if failure_at == "write": raise BlockingIOError(errno.EAGAIN, "full pipe")
        return 1 if failure_at == "short" else len(raw)
    monkeypatch.setattr(producer.os, "get_blocking", get)
    monkeypatch.setattr(producer.os, "set_blocking", set_blocking)
    monkeypatch.setattr(producer.os, "write", write)
    backend._emit_exec_failure_diagnostic()
    assert backend.exec_diagnostic is None
    writes = [row for row in calls if row[0] == "write"]
    assert len(writes) == (0 if failure_at in ("get", "set") else 1)
    if writes: assert writes == [("write", 2, payload)]
    if failure_at != "get": assert calls[-1] == ("set", 2, blocking)
    before = list(calls)
    backend._emit_exec_failure_diagnostic()
    assert calls == before


@pytest.mark.parametrize("payload", [None, "not bytes", b"", b"x" * 4097])
def test_invalid_or_oversized_diagnostic_never_reaches_stderr(selected, payload):
    backend, _calls = selected
    backend.exec_diagnostic = payload
    backend._emit_exec_failure_diagnostic()
    assert backend.exec_diagnostic is None


@pytest.mark.parametrize("emitter_failure", [False, True])
def test_primary_failure_survives_and_emission_follows_cleanup_and_owned_closure(selected, monkeypatch, probe, emitter_failure):
    backend, _calls = selected
    order = []
    backend.opened = {10, PROC_FD}
    backend.exec_diagnostic = b'{"diagnostic_only":true}\n'
    def begin(*_args):
        order.append("begin")
        raise producer.QualificationError("containment_guard_qualification_exec_failed")
    def cleanup(reason, _emit, _deadline):
        assert reason == "failure"
        order.append("cleanup_and_drain")
        backend.tasks[PID].update(terminal=True, hangup=True, stopped=False)
        return []
    def close(fd): order.append(("close", fd))
    def emit():
        assert backend.tasks == {} and backend.opened == set()
        assert backend.deadline is None
        order.append("emit")
        if emitter_failure:
            raise KeyboardInterrupt()
        backend.exec_diagnostic = None
    monkeypatch.setattr(backend, "begin_case", begin)
    monkeypatch.setattr(backend, "cleanup", cleanup)
    monkeypatch.setattr(producer.os, "close", close)
    monkeypatch.setattr(backend, "_emit_exec_failure_diagnostic", emit)
    result = producer.collect_case(backend, 20, probe, 10**12)
    assert result["failure"] == "containment_guard_qualification_exec_failed"
    assert result["cleanup_failures"] == [] and result["unresolved_tasks"] == []
    assert result["stdout_hex"] == result["stderr_hex"] == ""
    assert order == ["begin", "cleanup_and_drain", ("close", PROC_FD), ("close", 10), "emit"]


def entry_info(number=322, fd=3, path=100, argv=200, envp=300, flags=4096, unused=0):
    return struct.pack("<B3xI9Q", 1, 0xc000003e, 0x401000, 0x7fff0000,
                       number, fd, path, argv, envp, flags, unused)


@pytest.mark.parametrize("case_id,order", [(19, 0), (20, 2)])
def test_entry_snapshot_binds_existing_stop_and_publishes_once_to_adapter_stdout(
        selected, monkeypatch, case_id, order):
    backend, calls = selected
    backend.case_id = case_id
    task = backend.tasks[PID]
    task["order"] = order
    info = entry_info()
    raw = {**raw_identity(), "syscall_info": info.hex()}
    original = copy.deepcopy(raw)
    def read_memory(pid, address, length):
        assert (pid, address, length) == (PID, 100, 1)
        return b"\0"
    monkeypatch.setattr(backend, "read_memory", read_memory)
    memory = backend._memory_for_stop(PID, info, raw)
    assert memory == [{"address": 100, "hex": "00"}] and raw == original
    data = backend.exec_entry_diagnostic
    record = json.loads(data)
    assert data == producer.checker.canonical(record) and len(data) <= 4096
    assert record["record_type"] == "containment_guard_selected_exec_entry_diagnostic_v1"
    assert (record["case_id"], record["pid"], record["observer_pid"], record["starttime"]) == (
        case_id, PID, OBSERVER, STARTTIME)
    assert record["qualifies_attempt"] is False and record["authority_effect"] == "none"
    assert record["diagnostic_only"] is True and record["captured_ns"] == 10_000
    assert record["syscall_info_hex"] == info.hex()
    assert record["stat_sha256"] == hashlib.sha256(bytes.fromhex(raw["stat"])).hexdigest()
    assert record["status_sha256"] == hashlib.sha256(bytes.fromhex(raw["status"])).hexdigest()
    assert record["probe_sha256"] == hashlib.sha256(backend.probe).hexdigest()
    assert "errno" not in record and "result" not in record
    assert set(record["observations"]) == set(FIELD_BYTES) | set(LINKS) | {"fd3_stat"}
    assert record["observations"]["uid_map"] == {"status": "captured", "hex": ""}
    assert all(value["status"] == "captured" for value in record["observations"].values())
    assert backend.exec_diagnostic is None and not backend.exec_diagnostic_attempted
    initial_calls = list(calls)
    backend._memory_for_stop(PID, info, raw)
    assert calls == initial_calls

    # A returning refusal keeps its own post-exec record on stderr.
    if case_id == 20:
        backend._memory_for_stop(PID, failure_info(), raw_identity())
        assert decode(backend)["errno"] == errno.EACCES
    refusal = backend.exec_diagnostic
    writes = []
    def write(fd, data):
        assert not backend.tasks and not backend.opened and backend.deadline is None
        writes.append((fd, data))
        return len(data)
    monkeypatch.setattr(producer.os, "get_blocking", lambda fd: True)
    monkeypatch.setattr(producer.os, "set_blocking", lambda fd, blocking: None)
    monkeypatch.setattr(producer.os, "write", write)
    task.update(stopped=False, terminal=True, hangup=True)
    assert backend.finish_case() == ({"stdout_hex": "", "stderr_hex": ""}, [])
    assert writes == ([(2, refusal)] if refusal else []) + [(1, data)]
    assert backend.exec_entry_diagnostic is None
    backend.finish_case()
    assert len(writes) == (2 if refusal else 1)


@pytest.mark.parametrize("fault", [
    "case", "wrong_role", "running", "terminal", "unpinned", "pathname", "wrong_fd",
    "flags", "null_argv", "other_syscall", "wrong_arch", "short", "raw_mismatch"
])
def test_unselected_entry_collects_no_metadata(selected, fault):
    backend, calls = selected
    task = backend.tasks[PID]
    info = entry_info()
    pathname = b"\0"
    if fault == "case": backend.case_id = 21
    elif fault == "wrong_role": task["order"] = 0
    elif fault == "running": task["stopped"] = False
    elif fault == "terminal": task["terminal"] = True
    elif fault == "unpinned": task["procfd"] = None
    elif fault == "pathname": pathname = b"x"
    elif fault == "wrong_fd": info = entry_info(fd=4)
    elif fault == "flags": info = entry_info(flags=0)
    elif fault == "null_argv": info = entry_info(argv=0)
    elif fault == "other_syscall": info = entry_info(number=59)
    elif fault == "wrong_arch": info = info[:4] + b"ABCD" + info[8:]
    elif fault == "short": info = info[:-1]
    raw = {**raw_identity(), "syscall_info": "00" if fault == "raw_mismatch" else info.hex()}
    backend._capture_exec_entry_diagnostic(PID, info, raw, pathname)
    assert not calls and not backend.exec_entry_cases and backend.exec_entry_diagnostic is None


@pytest.mark.parametrize("fault", ["observer", "deadline", "stat_pid"])
def test_entry_snapshot_failure_preserves_event_and_is_not_retried(selected, monkeypatch, fault):
    backend, calls = selected
    info = entry_info()
    raw = {**raw_identity(), "syscall_info": info.hex()}
    if fault == "observer": raw["status"] = raw_identity(observer=OBSERVER + 1)["status"]
    elif fault == "deadline": backend.deadline = 10_000
    elif fault == "stat_pid": raw["stat"] = raw_identity(PID + 1)["stat"]
    monkeypatch.setattr(backend, "read_memory", lambda *_args: b"\0")
    assert backend._memory_for_stop(PID, info, raw) == [{"address": 100, "hex": "00"}]
    backend.deadline = 1_000_000
    assert backend.exec_entry_cases == {20} and backend.exec_entry_diagnostic is None
    backend._memory_for_stop(PID, info, {**raw_identity(), "syscall_info": info.hex()})
    assert calls == [] and backend.exec_entry_diagnostic is None


def test_one_partial_entry_per_selected_case_with_independent_publication(selected, monkeypatch):
    backend, _calls = selected
    initial_task = dict(backend.tasks[PID])
    original_read = backend._read_path
    def read(path, maximum, **kwargs):
        if path == "uid_map":
            raise OSError(errno.EACCES, "private test string")
        return original_read(path, maximum, **kwargs)
    monkeypatch.setattr(backend, "_read_path", read)
    monkeypatch.setattr(backend, "read_memory", lambda *_args: b"\0")
    writes = []
    def write(fd, data):
        assert fd == 1 and len(data) <= 4096
        writes.append(data)
        if len(writes) == 1:
            raise BlockingIOError(errno.EAGAIN, "pipe full")
        return len(data)
    monkeypatch.setattr(producer.os, "get_blocking", lambda fd: False)
    monkeypatch.setattr(producer.os, "set_blocking", lambda fd, blocking: None)
    monkeypatch.setattr(producer.os, "write", write)
    info = entry_info()
    for case_id, order in [(19, 0), (20, 2)]:
        backend.case_id = case_id
        backend.deadline = 1_000_000_000
        backend.tasks[PID] = {**initial_task, "order": order}
        raw = {**raw_identity(), "syscall_info": info.hex()}
        backend._memory_for_stop(PID, info, raw)
        backend.tasks[PID].update(terminal=True, stopped=False, hangup=True)
        assert backend.finish_case() == ({"stdout_hex": "", "stderr_hex": ""}, [])
    assert backend.exec_entry_cases == {19, 20}
    assert [json.loads(data)["case_id"] for data in writes] == [19, 20]
    for data in writes:
        assert b"private test string" not in data
        observations = json.loads(data)["observations"]
        assert observations["uid_map"] == {"status": "unavailable", "error": "task_guard_native_os_error_13"}
        assert observations["gid_map"] == {"status": "captured", "hex": ""}
