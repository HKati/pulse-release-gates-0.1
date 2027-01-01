#!/usr/bin/env python3
"""Opt-in local Linux calibration. Three inert direct children at a time.

Run as a fresh isolated interpreter. No input can name a task or program.
No tracing, signalling, namespace creation, subreaper change or B2 acquisition.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import errno
import os
from pathlib import Path
import select
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_forecast_v0 as check
import record_required_gate_idempotence_containment_entry_pid_namespace_v0 as linux

R, need = linux.R, check.need


class Predictor:
    """No clock, slot, delay, role, count or upcoming operation as input."""

    def __init__(self):
        self.phase = 0

    def observe(self, outcome):
        if outcome == "global_echild":
            self.phase = 1
        elif outcome == "retired":
            self.phase += 1
        elif outcome == "drained":
            return None
        else:
            need(outcome == "receipt", "symbol")
        return dict(phase=self.phase, global_echild_seen=self.phase != 0,
                    next_call=("waitpid_all", "removal_A", "removal_B", "removal_C", "peek_all")[self.phase])


class Control(linux.Attempt):
    def emergency_signal(self, pid):
        # The fixture controls normal exits by pipe only. No signal may be sent.
        need(pid in self.handles, "unexpected_task")


def _local():
    need(__name__ == "__main__" and "GITHUB_ACTIONS" not in os.environ, "local_only")


def spawn(writers, children):
    _local()
    read, write = os.pipe()
    try:
        pid = os.fork()
        if pid == 0:
            try:
                for fd in [*writers, write]:
                    os.close(fd)
                if select.select([read], [], [], 8)[0] and os.read(read, 1) == b"x":
                    os._exit(0)
            finally:
                os._exit(125)
        children.append(pid)
        writers.append(write)
        return pid
    except BaseException:
        os.close(write)
        raise
    finally:
        os.close(read)


def _reap(pid, limit):
    try:
        while not os.waitpid(pid, os.WNOHANG)[0]:
            R.remaining(limit)
            time.sleep(0.001)
    except ChildProcessError:
        pass  # The measured path already consumed this child.


def drain(writers, children):
    # All barriers close before any reaps. Try every cleanup even on error.
    with ExitStack() as cleanup:
        limit = R.now() + check.S.CLEANUP_NS
        for pid in children:
            cleanup.callback(_reap, pid, limit)
        for fd in writers:
            cleanup.callback(os.close, fd)


def endpoint():
    before = R.endpoint()
    try:
        os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT | linux.WAIT_ALL)
    except ChildProcessError as exc:
        need(exc.errno == errno.ECHILD, "endpoint_errno")
        return before
    raise check.C.NativeEntryError("cleanup_forecast_preexisting_child")


def run_loop(attempt, trial, remaining, budget, release):
    calls, forecasts = trial["calls"], trial["forecasts"]
    by_fd = {fd: pid for pid, fd in attempt.handles.items()}
    predictor = Predictor()
    removal = linux.removal

    def complete(begin, call, outcome, symbol):
        end = R.now()
        calls.append(dict(begin=begin, end=end, call=call, outcome=outcome))
        if symbol is not None:
            decision = predictor.observe(symbol)
            if decision is not None:
                # Freeze now, before returning control to abort() or confirm().
                forecasts.append(dict(prediction=decision, ns=R.now()))

    def waitpid(pid, flags):
        need(pid == -1 and flags == os.WNOHANG | linux.WAIT_ALL, "wait_scope")
        if len(calls) == budget:
            trial["release"] = R.now()
            release(remaining)
            trial["available"] = R.now()
        call = dict(op="waitpid", pid=pid, flags=flags)
        begin = R.now()
        try:
            result = os.waitpid(pid, flags)
        except ChildProcessError as exc:
            need(exc.errno == errno.ECHILD, "errno")
            complete(begin, call, dict(raised=type(exc).__name__, errno=exc.errno), "global_echild")
            raise
        need(result[0] in (0, remaining) and result[1] == 0, "unexpected_receipt")
        complete(begin, call, dict(returned=result), "receipt" if result[0] else None)
        need(result[0] or len(calls) <= budget, "late_exit")
        return result

    def sample(fd):
        call = dict(op="removal", outer_pid=by_fd[fd])
        begin = R.now()
        value = removal(fd)
        complete(begin, call, dict(returned=value), "retired")
        return value

    def peek(kind, target):
        if kind == os.P_PIDFD:  # Part of one handle sample, never a global event.
            return R.peek(kind, target)
        need(kind == os.P_ALL and target == 0, "peek_scope")
        begin = R.now()
        value = R.peek(kind, target)
        complete(begin, dict(op="peek", kind=kind, target=target), dict(returned=value), "drained")
        return value

    # Only module-local references in this dedicated process. Forward all
    # measured calls to Linux. Never replace os.waitpid or R.peek globally.
    waits = SimpleNamespace(waitpid=waitpid, WNOHANG=os.WNOHANG, WIFSTOPPED=os.WIFSTOPPED)
    samples = SimpleNamespace(peek=peek, proc=R.proc, poll=R.poll)
    with patch.object(linux.trace, "os", waits), patch.object(linux, "R", samples), \
            patch.object(linux, "removal", sample):
        attempt.abort()


def run_trial(slot):
    _local()
    pending, budget = check.PLAN[slot]
    trial = dict(slot=slot, start=R.now(), tasks={}, prior=[], calls=[], forecasts=[])
    attempt = Control()
    attempt.cleanup_deadline = trial["start"] + check.S.CLEANUP_NS
    writers, children = [], []
    with ExitStack() as stack:
        stack.enter_context(attempt.descriptors)
        stack.callback(drain, writers, children)
        for role in "ABC":
            pid = spawn(writers, children)
            fd = attempt.retain(pid)
            task = linux.trace.sample(pid, fd)
            need(task["ppid"] == os.getpid() and task["tracer"] == task["poll"] == 0, "lineage")
            trial["tasks"][role] = task

        def release(pid):
            need(os.write(writers[children.index(pid)], b"x") == 1, "token")
            need(R.poll(attempt.handles[pid], attempt.cleanup_deadline) == select.POLLIN, "availability")

        for role in ("C", "A" if pending == "B" else "B"):
            pid = trial["tasks"][role]["pid"]
            release(pid)
            result = os.waitpid(pid, os.WNOHANG)
            trial["prior"].append(result)
            need(result == (pid, 0), "setup_wait")
        trial["ready"] = R.now()
        attempt.started = True
        run_loop(attempt, trial, trial["tasks"][pending]["pid"], budget, release)
        need(not attempt.started and not attempt.changed and not attempt.cleanup_errors, "abort")
        trial["waits"] = attempt.fallback_waits
        # Check before emergency tidying could conceal an undrained child.
        trial["after"] = endpoint()
        trial["end"] = R.now()
        R.remaining(attempt.cleanup_deadline)
        children.clear()  # All receipts consumed and the endpoint has no remaining child.
    return trial


def record(pin):
    _local()
    need(check.source() == check.C.expected_digest(pin), "source")
    host = R.host()
    before = endpoint()
    trials = [run_trial(slot) for slot in range(len(check.PLAN))]
    need(check.source() == pin and endpoint() == before, "drift")
    raw = check.C.canonical(dict(profile=check.PROFILE, source_sha256=pin, host=host, before=before,
                                 trials=trials, boundary=check.BOUNDARY))
    need(len(raw) <= check.LIMIT, "size")
    return raw  # Leave scoring, including contrary forecasts, to the reader.


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--local-direct-children", action="store_true", required=True)
    parser.add_argument("--source-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        raw = record(args.source_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_forecast_capture_failed"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
