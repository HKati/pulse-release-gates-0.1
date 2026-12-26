#!/usr/bin/env python3
"""Supervise one fixed Linux offline replay. Never start or signal an authored subject."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_watchdog_v0 as worker

C, packets = worker.C, worker.q.packets
NAMES = ("receipt.json", "progress.bin", "stderr.bin")
OBS_NS = C.LIMITS["observation_seconds"] * 10**9
CLEAN_NS = C.LIMITS["cleanup_seconds"] * 10**9
STOPS = ("deadline", "stdout_limit", "stderr_limit", "io_error", "interrupted")
CLEAN_ERRORS = ("signal", "wait", "close", "not_reaped", "cleanup_deadline")


@contextmanager
def _cancellation():
    """Defer CLI interruption until the owned worker has gone through cleanup."""
    cancelled = False
    previous = {}

    def cancel(signum, frame):
        nonlocal cancelled
        cancelled = True

    try:
        if threading.current_thread() is threading.main_thread():
            for sig in (signal.SIGINT, signal.SIGTERM):
                previous[sig] = signal.signal(sig, cancel)
        yield lambda: cancelled
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def _drain(proc, pidfd, deadline, buffers, cancelled):
    """Wait for exit and both EOFs. Receiving data never extends the deadline."""
    poller = select.poll()
    poller.register(pidfd, select.POLLIN)
    pipes = {proc.stdout.fileno(): "stdout", proc.stderr.fileno(): "stderr"}
    for fd in pipes:
        os.set_blocking(fd, False)
        poller.register(fd, select.POLLIN)
    exited = False
    while pipes or not exited:
        if cancelled():
            return "interrupted"
        remaining = deadline - time.monotonic_ns()
        if remaining <= 0:
            return "deadline"
        for fd, mask in poller.poll(min(100, (remaining + 999999) // 1000000)):
            if time.monotonic_ns() >= deadline:
                return "deadline"
            if mask & (select.POLLNVAL | select.POLLERR):
                return "io_error"
            if fd == pidfd:
                exited = True
                poller.unregister(pidfd)
                continue
            name = pipes[fd]
            data = buffers[name]
            space = C.LIMITS[name + "_bytes"] - len(data)
            try:
                block = os.read(fd, min(space + 1, 8192))
            except BlockingIOError:
                continue
            if not block:
                poller.unregister(fd)
                del pipes[fd]
            data.extend(block[:space])
            if len(block) > space:
                return name + "_limit"
    return None


def _cleanup(proc, pidfd, stopped, deadline):
    """Only this direct child is owned. Never wait without a bound, even after SIGKILL."""
    errors = []
    if stopped:
        try:
            if pidfd is None:
                # Failed pidfd_open. The immediate child has not been waited on.
                proc.kill()
            else:
                signal.pidfd_send_signal(pidfd, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except OSError:
            errors.append("signal")
    try:
        while time.monotonic_ns() < deadline:
            pid, status = os.waitpid(proc.pid, os.WNOHANG)
            if pid == proc.pid:
                proc.returncode = os.waitstatus_to_exitcode(status)
                break
            time.sleep(0.002)
    except (OSError, ValueError):
        errors.append("wait")
    for pipe in (proc.stdout, proc.stderr):
        try:
            pipe.close()
        except OSError:
            errors.append("close")
    if pidfd is not None:
        try:
            os.close(pidfd)
        except OSError:
            errors.append("close")
    if proc.returncode is None:
        errors.append("not_reaped")
    return errors


def _capture(packet_dir, request_dir, pins, selected):
    C.need(sys.platform == "linux" and hasattr(os, "pidfd_open")
           and hasattr(signal, "pidfd_send_signal") and signal.getsignal(signal.SIGCHLD) == signal.SIG_DFL,
           "watchdog_host")
    C.need(all(".." not in Path(path).parts for path in (request_dir, packet_dir)),
           "watchdog_parent_path")
    command = [sys.executable, "-I", "-B", str(C.ROOT / worker.WORKER),
               os.path.abspath(packet_dir), os.path.abspath(request_dir),
               C.canonical(pins).decode("ascii"), worker.digest(selected)]
    with _cancellation() as cancelled:
        buffers = {"stdout": bytearray(), "stderr": bytearray()}
        start = time.monotonic_ns()
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, close_fds=True, bufsize=0, env={"LC_ALL": "C"})
        pidfd, stop = None, "io_error"
        try:
            pidfd = os.pidfd_open(proc.pid)
            stop = _drain(proc, pidfd, start + OBS_NS, buffers, cancelled)
        except (OSError, ValueError):
            stop = "io_error"
        except KeyboardInterrupt:
            stop = "interrupted"
        finally:
            end = time.monotonic_ns()
            if end - start >= OBS_NS and stop is None:
                stop = "deadline"
            errors = _cleanup(proc, pidfd, stop is not None, end + CLEAN_NS)
            elapsed = time.monotonic_ns() - end
            if elapsed >= CLEAN_NS:
                errors.append("cleanup_deadline")
    if cancelled() and stop is None:
        stop = "interrupted"
    facts = {"observation_ns": end - start, "stop": stop, "exit_code": proc.returncode,
             "cleanup_ns": elapsed, "cleanup_errors": errors}
    return facts, bytes(buffers["stdout"]), bytes(buffers["stderr"])


def _transcript(raw, selected):
    """Parse only complete lines. Preserve earlier acknowledgements on a torn write."""
    total = observed = failure = terminal = invalid = None
    count = 0
    code = worker.CODE.encode("ascii")
    header = rb"@" + worker.digest(selected).encode("ascii") + rb" (0|[1-9][0-9]{0,3})"
    record = selected["record_sha256"].encode("ascii")
    lines = raw.split(b"\n")
    for line in lines[:-1]:
        if terminal is not None or invalid is not None:
            invalid = "trailing_data"
            break
        if re.fullmatch(rb"\?" + code, line):
            invalid = line[1:].decode("ascii")
            break
        if total is None:
            match = re.fullmatch(header, line)
            if not match or int(match[1]) > C.LIMITS["events"]:
                invalid = "header"
                break
            total = int(match[1])
        elif count < total:
            match = re.fullmatch(rb"\+" + str(count).encode() + rb"(?:!(" + code + rb"))?", line)
            if not match or (match[1] and observed is not None):
                invalid = "sequence"
                break
            if match[1]:
                observed = {"seq": count, "code": match[1].decode("ascii")}
            count += 1
        elif line.startswith(b"!") and failure is None:
            match = re.fullmatch(rb"!(0|[1-9][0-9]{0,3}) (" + code + rb")", line)
            if not match or int(match[1]) > count:
                invalid = "final_failure"
                break
            failure = {"seq": int(match[1]), "code": match[2].decode("ascii")}
        elif count > 0 and line == b"=1 " + record and observed is None and failure is None:
            terminal = 0
        elif line == b"=0 " + record and failure is not None:
            terminal = 1
        else:
            invalid = "result"
            break
    if invalid is None and (lines[-1] or terminal is None):
        invalid = "incomplete"
    return {"event_count": total, "consumed": count, "first_observed_failure": observed,
            "analysis_failure": failure, "result_exit": terminal, "protocol_error": invalid}


def _receipt(selected, facts, progress, stderr):
    C.keys(facts, ("observation_ns", "stop", "exit_code", "cleanup_ns", "cleanup_errors", "sources_unchanged"),
           "watchdog_facts")
    elapsed = C.uint(facts["observation_ns"], "watchdog_observation_ns", 1)
    cleanup = C.uint(facts["cleanup_ns"], "watchdog_cleanup_ns")
    stop, status, errors = facts["stop"], facts["exit_code"], facts["cleanup_errors"]
    C.need(stop is None or stop in STOPS, "watchdog_stop")
    C.need(stop != "deadline" or elapsed >= OBS_NS, "watchdog_early_deadline")
    if status is not None:
        C.uint(status, "watchdog_status", -127, 255)
    C.need(type(errors) is list and len(errors) <= 8 and all(x in CLEAN_ERRORS for x in errors)
           and (status is None) == ("not_reaped" in errors)
           and (cleanup >= CLEAN_NS) == ("cleanup_deadline" in errors), "watchdog_cleanup")
    for name, raw in (("stdout", progress), ("stderr", stderr)):
        limit = C.LIMITS[name + "_bytes"]
        C.need(len(raw) <= limit and (stop != name + "_limit" or len(raw) == limit), "watchdog_extent")
    trace = _transcript(progress, selected)
    C.need(type(facts["sources_unchanged"]) is bool, "watchdog_sources")
    complete = (facts["sources_unchanged"] and stop is None and elapsed < OBS_NS and not stderr and not errors
                and trace["protocol_error"] is None and status == trace["result_exit"] == 0)
    value = {"record_type": "authored_loopback_watchdog_receipt_v0", "selection": selected,
             "boundary": dict(C.BOUNDARY, native_watchdog_qualified=False, native_cleanup_verified=False),
             "facts": facts, "progress": C.binding(progress), "stderr": C.binding(stderr),
             "trace": trace, "offline_replay_complete": complete}
    raw = C.canonical(value)
    C.need(len(raw) <= C.LIMITS["record_byte_reserve"], "watchdog_receipt_budget")
    return raw


def _attempt(packet_dir, request_dir, pins, selected):
    facts, progress, stderr = _capture(packet_dir, request_dir, pins, selected)
    try:
        facts["sources_unchanged"] = worker.selection(**pins) == selected
    except (ValueError, OSError):
        facts["sources_unchanged"] = False
    return {"receipt.json": _receipt(selected, facts, progress, stderr),
            "progress.bin": progress, "stderr.bin": stderr}


def record(packet_dir, output_dir, *, request_dir, **pins):
    C.need(".." not in Path(output_dir).parts, "watchdog_parent_path")
    selected = worker.selection(**pins)
    files = _attempt(packet_dir, request_dir, pins, selected)
    packets.publish_packet(output_dir, files, expected_names=NAMES)
    return files["receipt.json"]


def verify(packet_dir, output_dir, receipt_sha256, *, request_dir, **pins):
    """A fresh replay must match a completed transcript. No retry of an incomplete run."""
    C.need(".." not in Path(output_dir).parts, "watchdog_parent_path")
    selected = worker.selection(**pins)
    files = packets.read_packet(output_dir, expected_names=NAMES)
    raw = files["receipt.json"]
    worker.q._bound(raw, receipt_sha256, "watchdog_receipt_digest")
    saved = C.parse(raw, C.LIMITS["record_byte_reserve"])
    C.need(type(saved) is dict and raw == _receipt(selected, saved.get("facts"), files["progress.bin"],
                                                 files["stderr.bin"]), "watchdog_receipt_mismatch")
    if saved["offline_replay_complete"]:
        fresh = _attempt(packet_dir, request_dir, pins, selected)
        C.need(C.parse(fresh["receipt.json"])["offline_replay_complete"]
               and fresh["progress.bin"] == files["progress.bin"], "watchdog_fresh_replay")
    C.need(packets.read_packet(output_dir, expected_names=NAMES) == files, "watchdog_packet_drift")
    return raw


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("record", "verify"):
        command = sub.add_parser(mode, allow_abbrev=False)
        command.add_argument("--packet-dir", required=True, type=Path)
        command.add_argument("--request-dir", required=True, type=Path)
        command.add_argument("--output-dir", required=True, type=Path)
        command.add_argument("--observer-pid", required=True, type=int)
        for name in ("request", "selection", "events", "record"):
            command.add_argument("--" + name + "-sha256", required=True)
        if mode == "verify":
            command.add_argument("--receipt-sha256", required=True)
    args = vars(parser.parse_args(argv))
    action = args.pop("action")
    try:
        raw = (record if action == "record" else verify)(**args)
        sys.stdout.buffer.write(raw)
        result = C.parse(raw)
        if result["facts"]["exit_code"] == 2:
            return 2
        return 0 if result["offline_replay_complete"] else 1
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        print(getattr(exc, "code", "watchdog_invalid_input"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
