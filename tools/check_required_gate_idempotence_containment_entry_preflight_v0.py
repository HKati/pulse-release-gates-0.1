#!/usr/bin/env python3
"""Measure the current offline B2 input verifier around one fresh admission check.

No selected launcher, task probe, helper, worker or model is run. Recording
observes only this checker and reads the already selected section 12 receipt.
Replay rechecks the input evidence without sampling the replay host.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import ctypes
import errno
import os
from pathlib import Path
import re
import select
import signal
import stat
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_admission_v0 as admission

C, packets = admission.C, admission.packets
SELF = "tools/check_required_gate_idempotence_containment_entry_preflight_v0.py"
PROFILE = "linux_x86_64_entry_observer_preflight_v0"
NAMES = ("before.json", "after.json", "openat2.json", "receipt.json")
BOUNDARY = dict(admission.BOUNDARY, observer_at_acquisition_verified=False,
                outer_policy_authenticated=False, runner_image_authenticated=False,
                continuous_observation_established=False, native_transport_qualified=False)
_NS = ("cgroup", "ipc", "mnt", "net", "pid", "pid_for_children", "user", "uts")
_TIME_NS = ("time", "time_for_children")
_CAPS = ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")
_STATUS = ("Pid", "Tgid", "PPid", "Threads", "TracerPid", "NSpid", "NStgid", "Uid", "Gid",
           "NoNewPrivs", "Seccomp", "Seccomp_filters", *_CAPS)
_MISSING = (errno.ENOENT, errno.EACCES, errno.EPERM, errno.ENOSYS, errno.EOPNOTSUPP, errno.EINVAL)
_PID_MAX = 2147483647
_LIMIT = 32768
# Linux x86-64 openat2, struct open_how v0. One fixed file, no path or flag input.
_SYS_OPENAT2 = 437
_RESOLVE = 0x10 | 0x02  # RESOLVE_IN_ROOT | RESOLVE_NO_MAGICLINKS
_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK


def _need(condition, reason):
    C.need(condition, "preflight_" + reason)


def _identity(st):
    return [st.st_dev, st.st_ino]


@contextmanager
def _directory(path):
    fd = C.open_directory(path)
    try:
        yield fd
    finally:
        os.close(fd)


def _proc(path, limit=65536):
    with _directory(path.parent) as parent:
        return packets._read_at(parent, path.name, limit, proc=True)


def _optional(path, transform):
    try:
        raw = _proc(path, 4096)
    except OSError as exc:
        if exc.errno not in _MISSING:
            raise
        return {"errno": exc.errno, "value": None}
    return {"errno": 0, "value": transform(raw)}


def _fields(raw, names):
    # Retain only selected fields. Do not copy addresses, paths, command
    # lines, environment, task names or variable memory and CPU counters.
    result = {}
    for line in raw.splitlines():
        key, sep, value = line.partition(b":")
        name = key.decode("ascii")
        if name in names:
            _need(sep and name not in result, "proc_field")
            result[name] = value.strip().decode("ascii")
    C.keys(result, names, "preflight_missing_field")
    return result


def _namespace(path):
    with _directory(path / "ns") as ns:
        result = {}
        for name in (*_NS, *_TIME_NS):
            try:
                link = os.readlink(name, dir_fd=ns)
            except FileNotFoundError:
                if name in _TIME_NS:
                    continue
                raise
            st = os.stat(name, dir_fd=ns)
            _need(stat.S_ISREG(st.st_mode) and link == os.readlink(name, dir_fd=ns), "namespace_stat")
            result[name] = [link, *_identity(st)]
        return result


def _interpreter(proc):
    # Read the running executable through its own proc handle. This also
    # works for a venv where sys.executable itself is a symbolic link.
    with (proc / "exe").open("rb") as stream:
        st = os.fstat(stream.fileno())
        _need(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= 64 * 1024**2, "executable_size")
        raw = stream.read(st.st_size + 1)
        _need(len(raw) == st.st_size and C._identity(st) == C._identity(os.fstat(stream.fileno()))
              == C._identity(os.stat(sys.executable)) == C._identity(os.stat(proc / "exe")),
              "executable_changed")
    return {**C.binding(raw), "object": _identity(st), "version": list(sys.version_info[:3])}


def _sample(pidfd):
    pid = os.getpid()
    proc = Path("/proc") / str(pid)
    raw_stat, raw_status = _proc(proc / "stat"), _proc(proc / "status")
    task, _, _ = packets._identity_fields(raw_stat, raw_status)
    info = _fields(_proc(proc / "fdinfo" / str(pidfd)), ("Pid", "NSpid"))
    poll = select.poll()
    poll.register(pidfd, select.POLLIN)
    _need(not poll.poll(0), "observer_exited")
    with _directory(proc / "task") as threads:
        with os.scandir(threads) as scan:
            first = next(scan, None)
            _need(first is not None and first.name == str(pid) and next(scan, None) is None, "single_task")
    boot = _proc(Path("/proc/sys/kernel/random/boot_id"), 64)
    _need(re.fullmatch(rb"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\n", boot), "boot_uuid")
    uname = os.uname()
    _need(sys.platform == "linux" and uname.sysname == "Linux" and uname.machine == "x86_64"
          and sys.byteorder == "little" and struct.calcsize("P") == 8
          and os.sysconf("SC_PAGE_SIZE") == 4096 and os.sysconf("SC_CLK_TCK") == 100, "platform")
    return {
        "stat": [task.pid, task.parent_pid, task.starttime],
        "status": _fields(raw_status, _STATUS),
        "os_ids": [pid, os.getppid(), *os.getresuid(), *os.getresgid()],
        "pidfd": {"fields": info, "object": _identity(os.fstat(pidfd))},
        "process": _identity(os.stat(proc)), "interpreter": _interpreter(proc),
        "boot_sha256": C.binding(boot)["sha256"], "release": uname.release,
        "kernel_sha256": C.binding(uname.version.encode())["sha256"],
        "namespaces": _namespace(proc),
        "uid_map": C.binding(_proc(proc / "uid_map")), "gid_map": C.binding(_proc(proc / "gid_map")),
        "lsm": _optional(proc / "attr" / "current", C.binding),
        "children": _optional(proc / "task" / str(pid) / "children", lambda b: b.decode("ascii")),
        "sigchld_default": signal.getsignal(signal.SIGCHLD) == signal.SIG_DFL,
        "stdio_valid": [bool(os.fstat(fd).st_mode) for fd in (0, 1, 2)],
        "boottime_ns": time.clock_gettime_ns(time.CLOCK_BOOTTIME),
    }


def _open_receipt(directory):
    syscall = ctypes.CDLL(None, use_errno=True).syscall
    syscall.restype = ctypes.c_long
    how = struct.pack("<QQQ", _FLAGS, 0, _RESOLVE)
    result = syscall(_SYS_OPENAT2, directory, b"/receipt.json", how, len(how))
    if result < 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))
    return result


def _probe(admission_dir, expected):
    # A slash is deliberate. IN_ROOT resolves it at the packet directory.
    # No ordinary open as a substitute on rejection, including ENOSYS.
    with _directory(admission_dir) as root:
        try:
            fd = _open_receipt(root)
        except OSError as exc:
            if exc.errno not in _MISSING:
                raise
            return {"errno": exc.errno, "receipt": None}
        try:
            st = os.fstat(fd)
            _need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size == len(expected)
                  and not os.get_inheritable(fd), "receipt_type")
            with os.fdopen(fd, "rb", closefd=False) as stream:
                raw = stream.read(len(expected) + 1)
            named = os.stat("receipt.json", dir_fd=root, follow_symlinks=False)
            _need(raw == expected and C._identity(st) == C._identity(os.fstat(fd))
                  == C._identity(named), "receipt_changed")
            return {"errno": 0, "receipt": C.binding(raw)}
        finally:
            os.close(fd)


def _vector(row, length):
    _need(type(row) is list and len(row) == length, "vector")
    return row


def _object(row):
    dev, ino = _vector(row, 2)
    return C.uint(dev, "preflight_device"), C.uint(ino, "preflight_inode", 1)


def _binding(row, maximum):
    C.keys(row, ("sha256", "size_bytes"), "preflight_binding")
    C.expected_digest(row["sha256"])
    C.uint(row["size_bytes"], "preflight_binding_size", 1, maximum)


def _namespaces(rows):
    _need(type(rows) is dict and set(rows) in (set(_NS), set(_NS + _TIME_NS)), "namespaces")
    seen = set()
    for name in sorted(rows):
        link, dev, ino = _vector(rows[name], 3)
        obj = _object([dev, ino])
        base = name.removesuffix("_for_children")
        _need(link == f"{base}:[{ino}]", "namespace_link")
        if name != base:
            _need(rows[base] == rows[name], "child_namespace")
        else:
            _need(obj not in seen, "namespace_alias")
            seen.add(obj)


def _observation(row, name="value"):
    C.keys(row, ("errno", name), "preflight_observation")
    code = C.uint(row["errno"], "preflight_errno")
    _need(code in (0, *_MISSING) and (row[name] is None) == (code != 0), "outcome")
    return row[name]


def _check_sample(sample):
    C.keys(sample, ("stat", "status", "os_ids", "process", "pidfd", "interpreter", "boot_sha256",
                    "kernel_sha256", "release", "namespaces", "uid_map", "gid_map", "lsm", "children",
                    "sigchld_default", "stdio_valid", "boottime_ns"), "preflight_sample")
    pid, parent, start = _vector(sample["stat"], 3)
    C.uint(pid, "preflight_pid", 2, _PID_MAX)
    C.uint(parent, "preflight_ppid", 1, _PID_MAX)
    C.uint(start, "preflight_start", 1)
    C.uint(sample["boottime_ns"], "preflight_clock", 1)
    _need(parent != pid and start <= sample["boottime_ns"] // 10_000_000, "task_time")
    _object(sample["process"])
    handle = sample["pidfd"]
    C.keys(handle, ("fields", "object"), "preflight_pidfd")
    _object(handle["object"])
    _need(handle["fields"] == {"Pid": str(pid), "NSpid": str(pid)}, "pidfd_target")
    status = sample["status"]
    C.keys(status, _STATUS, "preflight_status")
    _need(all(status[k] == str(pid) for k in ("Pid", "Tgid", "NSpid", "NStgid"))
          and status["PPid"] == str(parent) and status["TracerPid"] == "0"
          and status["Threads"] == "1", "task")
    ids = _vector(sample["os_ids"], 8)
    for item in ids:
        C.uint(item, "preflight_os_id", 1, 2**32 - 2)
    uid, gid = ids[2], ids[5]
    _need(ids == [pid, parent, uid, uid, uid, gid, gid, gid]
          and status["Uid"] == "\t".join([str(uid)] * 4)
          and status["Gid"] == "\t".join([str(gid)] * 4), "credentials")
    for cap in _CAPS:
        _need(type(status[cap]) is str and re.fullmatch("[0-9a-f]{16}", status[cap])
              and (cap == "CapBnd" or int(status[cap], 16) == 0), "capabilities")
    count = status["Seccomp_filters"]
    _need(status["NoNewPrivs"] in ("0", "1") and status["Seccomp"] in ("0", "1", "2")
          and type(count) is str and re.fullmatch("0|[1-9][0-9]{0,8}", count)
          and (status["Seccomp"] == "2") == (count != "0"), "filters")
    _need(sample["sigchld_default"] is True
          and all(v is True for v in _vector(sample["stdio_valid"], 3)), "observer_environment")
    exe = sample["interpreter"]
    C.keys(exe, ("object", "sha256", "size_bytes", "version"), "preflight_interpreter")
    _object(exe["object"])
    _binding({k: exe[k] for k in ("size_bytes", "sha256")}, 64 * 1024**2)
    for n in _vector(exe["version"], 3):
        C.uint(n, "preflight_version", 0, 255)
    _need(exe["version"][0] == 3, "python")
    C.expected_digest(sample["boot_sha256"])
    C.expected_digest(sample["kernel_sha256"])
    _need(type(sample["release"]) is str and re.fullmatch(r"[a-zA-Z0-9._+~-]{1,64}", sample["release"]),
          "release")
    _namespaces(sample["namespaces"])
    for key in ("uid_map", "gid_map"):
        _binding(sample[key], 65536)
    missing = []
    label = _observation(sample["lsm"])
    if label is None:
        missing.append("observer_lsm_unavailable")
    else:
        _binding(label, 4096)
    children = _observation(sample["children"])
    if children is None:
        missing.append("observer_children_unavailable")
    elif children != "":
        _need(type(children) is str and len(children) <= 4096 and children.split()
              and all(re.fullmatch(r"[1-9][0-9]{0,9}", n) and int(n) <= _PID_MAX
                      for n in children.split()), "children")
        missing.append("observer_children_present")
    return missing


def _decode(raw):
    value = C.parse(raw, _LIMIT)
    _need(C.canonical(value) == raw, "noncanonical")
    return value


def _derive(observations, pins, admitted):
    C.keys(observations, NAMES[:-1], "preflight_members")
    before, after, probe = (_decode(observations[name]) for name in NAMES[:-1])
    reasons = _check_sample(before)
    _check_sample(after)
    _need(before.pop("boottime_ns") < after.pop("boottime_ns"), "order")
    _need(C.canonical(before) == C.canonical(after), "observer_changed")
    _need(C.binding(admitted)["sha256"] == pins["receipt_sha256"], "admission_digest")
    readback = _observation(probe, "receipt")
    if readback is None:
        reasons.append("openat2_receipt_unavailable")
    else:
        _need(C.canonical(readback) == C.canonical(C.binding(admitted)), "readback")
    return C.canonical({
        "record_type": "containment_entry_observer_preflight_receipt_v0", "profile": PROFILE,
        "inputs": pins, "members": admission._bindings(observations),
        "input_checks_complete": True, "observer_endpoints_match": True,
        "openat2_receipt_matched": readback is not None, "incomplete_reasons": reasons,
        "preflight_complete": not reasons, "boundary": BOUNDARY})


def _source(expected):
    raw = C.read_regular(C.ROOT / SELF, 1048576)
    _need(C.binding(raw)["sha256"] == C.expected_digest(expected), "source")


def _prepare(request_dir, admission_dir, output_dir, pins):
    for left, right in ((request_dir, admission_dir), (request_dir, output_dir), (admission_dir, output_dir)):
        admission._separate(left, right)
    C.keys(pins, ("source_sha256", "request_sha256", "selection_sha256", "receipt_sha256",
                  "distribution_policy_sha256", "accepted_policy_sha256"), "preflight_pins")
    for digest in pins.values():
        C.expected_digest(digest)
    _source(pins["source_sha256"])


def _admit(request_dir, admission_dir, pins):
    return admission.verify(admission_dir, request_dir=request_dir,
                            **{k: v for k, v in pins.items() if k != "source_sha256"})


def record(output_dir, *, request_dir, admission_dir, **pins):
    _prepare(request_dir, admission_dir, output_dir, pins)
    _need(sys.platform == "linux" and hasattr(os, "pidfd_open") and hasattr(time, "CLOCK_BOOTTIME"),
          "observer_unsupported")
    original = packets.read_packet(admission_dir, expected_names=admission.NAMES)
    fd = os.pidfd_open(os.getpid())
    try:
        _need(fd >= 3, "missing_standard_descriptor")
        before = _sample(fd)
        _check_sample(before)
        admitted = _admit(request_dir, admission_dir, pins)
        probe = _probe(admission_dir, admitted)
        after = _sample(fd)
    finally:
        os.close(fd)
    _need(original["receipt.json"] == admitted
          and packets.read_packet(admission_dir, expected_names=admission.NAMES) == original,
          "admission_packet_drift")
    members = {"before.json": C.canonical(before), "after.json": C.canonical(after),
               "openat2.json": C.canonical(probe)}
    members["receipt.json"] = _derive(members, pins, admitted)
    _source(pins["source_sha256"])
    packets.publish_packet(output_dir, members, expected_names=NAMES)
    return members["receipt.json"]


def verify(output_dir, preflight_sha256, *, request_dir, admission_dir, **pins):
    _prepare(request_dir, admission_dir, output_dir, pins)
    saved = packets.read_packet(output_dir, expected_names=NAMES)
    receipt = saved["receipt.json"]
    _need(C.binding(receipt)["sha256"] == C.expected_digest(preflight_sha256), "receipt_digest")
    observations = {name: saved[name] for name in NAMES[:-1]}
    admitted = _admit(request_dir, admission_dir, pins)
    _need(_derive(observations, pins, admitted) == receipt, "reconstruction")
    _source(pins["source_sha256"])
    _need(packets.read_packet(output_dir, expected_names=NAMES) == saved, "packet_drift")
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("record", "verify"):
        command = sub.add_parser(mode, allow_abbrev=False)
        for option in ("request-dir", "admission-dir", "output-dir"):
            command.add_argument("--" + option, required=True, type=Path)
        for option in ("source", "request", "distribution-policy", "accepted-policy", "selection", "receipt"):
            command.add_argument("--" + option + "-sha256", required=True)
        if mode == "verify":
            command.add_argument("--preflight-sha256", required=True)
    args = vars(parser.parse_args(argv))
    action = args.pop("action")
    try:
        raw = {"record": record, "verify": verify}[action](**args)
        sys.stdout.buffer.write(raw)
        return 0 if _decode(raw)["preflight_complete"] is True else 1
    except (ValueError, KeyError, TypeError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "entry_preflight_rejected"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
