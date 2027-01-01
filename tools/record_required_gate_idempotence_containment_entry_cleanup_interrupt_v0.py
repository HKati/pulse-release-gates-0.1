#!/usr/bin/env python3
"""Interrupt the observer itself at a wrapper boundary in a local Linux fixture."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import errno
import os
from pathlib import Path
import select
import signal
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_interrupt_v0 as check
import record_required_gate_idempotence_containment_entry_cleanup_forecast_v0 as fixture

R, linux = fixture.R, fixture.linux
need = check.need


def local():
    need(__name__ == "__main__" and "GITHUB_ACTIONS" not in os.environ, "local_only")


class BoundaryStop(BaseException):
    """Leave the measured loop without entering an ordinary error branch."""


def signal_idle():
    sig = signal.SIGUSR1
    need(signal.getsignal(sig) == signal.SIG_DFL and sig not in signal.sigpending()
         and sig not in signal.pthread_sigmask(signal.SIG_BLOCK, []), "signal_state")


def interrupt(edge):
    local()
    signal_idle()

    def handler(number, frame):
        edge["delivery"] = dict(number=number, ns=R.now(), pid=os.getpid(),
                                outcome_seen=edge["observation"] is not None)
        raise BoundaryStop

    saved = signal.signal(signal.SIGUSR1, handler)
    try:
        edge["sent"] = R.now()
        signal.raise_signal(signal.SIGUSR1)
        need(False, "no_delivery")
    finally:
        signal.signal(signal.SIGUSR1, saved)


def measure(attempt, row, budget, when, release):
    """Forward real operations. Only the sixth wrapper can trigger the stop."""
    need(when in ("before", "after") and 0 <= budget <= 5, "plan")
    prefix = row["prefix"]
    by_fd = {fd: pid for pid, fd in attempt.handles.items()}
    sample = linux.removal
    predictor = fixture.Predictor()

    def invoke(call, operation, symbol):
        if len(prefix) == 5:
            edge = row["edge"] = dict(call=call, begin=R.now(), observation=None)
            if when == "before":
                interrupt(edge)
            need(when == "after", "cut")
        else:
            edge = None
            begin = R.now()

        def observed(outcome, event):
            if edge is not None:
                # The outer loop has not received the result or exception yet.
                edge["observation"] = dict(outcome=outcome, ns=R.now())
                interrupt(edge)
                need(False, "continued")
            prefix.append(dict(begin=begin, call=call, outcome=outcome, end=R.now()))
            if event is not None:
                decision = predictor.observe(event)
                row["forecasts"].append(dict(prediction=decision, ns=R.now()))

        try:
            result = operation()
        except ChildProcessError as exc:
            need(call["op"] == "waitpid" and exc.errno == errno.ECHILD, "unexpected_error")
            observed(dict(raised="ChildProcessError", errno=exc.errno), "global_echild")
            raise
        if call["op"] == "waitpid":
            if result == (0, 0):
                need(len(prefix) < budget, "late_exit")
                symbol = None
            else:
                need(len(prefix) == budget and result[0] in attempt.handles and result[1] == 0,
                     "unexpected_receipt")
        observed(dict(returned=result), symbol)
        return result

    def waitpid(pid, flags):
        need(pid == -1 and flags == os.WNOHANG | linux.WAIT_ALL, "scope")
        if len(prefix) == budget:
            row["release"] = R.now()
            release()
            row["available"] = R.now()
        return invoke(dict(op="waitpid", pid=pid, flags=flags),
                      lambda: os.waitpid(pid, flags), "receipt")

    def removal(fd):
        return invoke(dict(op="removal", outer_pid=by_fd[fd]), lambda: sample(fd), "retired")

    def peek(kind, target):
        if kind == os.P_PIDFD:
            return R.peek(kind, target)
        need(kind == os.P_ALL and target == 0, "global")
        return invoke(dict(op="peek", kind=kind, target=target), lambda: R.peek(kind, target), "drained")

    waits = SimpleNamespace(waitpid=waitpid, WNOHANG=os.WNOHANG, WIFSTOPPED=os.WIFSTOPPED)
    samples = SimpleNamespace(peek=peek, proc=R.proc, poll=R.poll)
    with patch.object(linux.trace, "os", waits), patch.object(linux, "R", samples), \
            patch.object(linux, "removal", removal):
        try:
            attempt.abort()
        except BoundaryStop:
            row["unwound"] = R.now()
            row["outer"] = dict(waits=list(attempt.fallback_waits), pending=attempt.started,
                                changed=attempt.changed, errors=list(attempt.cleanup_errors))
            return
    need(False, "no_stop")


def spawn(writers, children):
    local()
    with ExitStack() as stack:
        read, write = os.pipe()
        stack.callback(os.close, read)
        writers.append(write)
        ready, notify = os.pipe()
        stack.callback(os.close, ready)
        stack.callback(os.close, notify)
        pid = os.fork()
        if pid == 0:
            try:
                for fd in [*writers, ready]:
                    os.close(fd)
                if os.write(notify, b"r") != 1:
                    os._exit(125)
                if select.select([read], [], [], 8)[0] and os.read(read, 1) == b"x":
                    os._exit(0)
            finally:
                os._exit(125)
        children.append(pid)
        # Sample only after the child has reached its own side of the barrier.
        need(select.select([ready], [], [], 2)[0] and os.read(ready, 1) == b"r", "child_ready")
        return pid


def trial(slot):
    local()
    pending, budget, when = check.PLAN[slot]
    row = dict(slot=slot, start=R.now(), tasks={}, prior=[], prefix=[], forecasts=[])
    attempt = fixture.Control()  # No emergency signals to the children.
    attempt.cleanup_deadline = row["start"] + check.F.S.CLEANUP_NS
    writers, children = [], []
    with ExitStack() as stack:
        stack.enter_context(attempt.descriptors)
        stack.callback(fixture.drain, writers, children)
        for role in "ABC":
            pid = spawn(writers, children)
            fd = attempt.retain(pid)
            task = linux.trace.sample(pid, fd)
            need(task["ppid"] == os.getpid() and task["tracer"] == task["poll"] == 0, "lineage")
            need(task["state"] in ("R", "S"), "child_state")
            row["tasks"][role] = task

        def release(pid):
            need(os.write(writers[children.index(pid)], b"x") == 1, "token")
            need(R.poll(attempt.handles[pid], attempt.cleanup_deadline) == select.POLLIN, "ready")

        for role in ("C", "A" if pending == "B" else "B"):
            pid = row["tasks"][role]["pid"]
            release(pid)
            result = os.waitpid(pid, os.WNOHANG)
            need(result == (pid, 0), "setup")
            row["prior"].append(result)
        last = row["tasks"][pending]["pid"]
        row["ready"] = R.now()
        attempt.started = True
        measure(attempt, row, budget, when, lambda: release(last))
        signal_idle()

        # Outside the wrappers, before any compensating wait. WNOWAIT preserves the offer.
        row["survey"] = dict(begin=R.now(), handles={
            r: linux.removal(attempt.handles[t["pid"]]) for r, t in row["tasks"].items()
        }, peek=R.peek(os.P_ALL, 0), end=R.now())
        offer = row["survey"]["peek"]
        row["reap"] = None
        if offer != {"errno": errno.ECHILD}:
            need(offer is not None and offer["pid"] == last, "foreign_offer")
            row["reap"] = dict(result=os.waitpid(last, os.WNOHANG), ns=R.now())
        row["after"] = fixture.endpoint()
        row["end"] = R.now()
        R.remaining(attempt.cleanup_deadline)
        children.clear()
    return row


def record(pin):
    local()
    need(check.source() == check.C.expected_digest(pin), "source")
    host = R.host()
    before = fixture.endpoint()
    signal_idle()
    trials = [trial(i) for i in range(len(check.PLAN))]
    need(fixture.endpoint() == before and check.source() == pin, "drift")
    raw = check.C.canonical(dict(profile=check.PROFILE, source_sha256=pin, host=host,
                                 before=before, trials=trials, boundary=check.BOUNDARY))
    need(len(raw) <= check.LIMIT, "size")
    return raw


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--local-self-signal", action="store_true", required=True)
    parser.add_argument("--source-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        raw = record(args.source_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_interrupt_capture_failed"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
