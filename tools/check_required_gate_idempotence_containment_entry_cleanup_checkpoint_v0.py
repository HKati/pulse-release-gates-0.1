#!/usr/bin/env python3
"""Check a separately pinned scripted fallback trace against a B2 diagnostic.

Only data crosses this interface. The live recorder has no such trace.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_fallback_v0 as fallback

C = fallback.C
FALLBACK_SHA256 = "6f1833626ef11dabf67e3f47f766e34de11f540c32b2dd446d6cbb32b7060114"
PROFILE = "b2_scripted_fallback_calls_v0"
LIMIT = 4096
MAX_EMPTY = 4
# Linux waitpid(-1, __WALL | WNOHANG) and peek(P_ALL, 0).
WAIT = dict(op="waitpid", pid=-1, flags=0x40000001)
PEEK = dict(op="peek", kind=0, target=0)
EIO = dict(type="OSError", errno=5)
ECHILD = dict(type="ChildProcessError", errno=10)


def _need(condition, reason):
    C.need(condition, "cleanup_checkpoint_" + reason)


def _sources():
    _need(fallback._sources()["sha256"] == FALLBACK_SHA256, "fallback_reader")
    return C.binding(C.read_regular(Path(__file__).resolve(), 262144))


class Capture:
    """Passive, single-use observer for the scripted calls in the test harness."""

    def __init__(self):
        self._calls = []
        self._phase = 0
        self._ended = False
        self._sealed = False

    def _append(self, event):
        _need(not self._ended and len(self._calls) < MAX_EMPTY + 6, "capture_extent")
        # Snapshot mutable samples at return, before their caller can reuse them.
        self._calls.append(C.parse(C.canonical(event), LIMIT))

    def returned(self, call, value):
        self._append(dict(call=call, returned=value))
        if call["op"] == "removal":
            self._phase += 1

    def raised(self, call, error):
        outcome = dict(type=type(error).__name__, errno=error.errno)
        self._append(dict(call=call, raised=outcome))
        if call == WAIT and outcome == ECHILD:
            self._phase = 1
        else:
            self._ended = True

    def seal(self, diagnostic):
        _need(self._ended and not self._sealed, "capture_end")
        C.uint(self._phase, "cleanup_checkpoint_phase", 0, 4)
        raw = C.canonical(dict(profile=PROFILE, diagnostic=C.binding(diagnostic),
                               phase=self._phase, calls=self._calls))
        _need(len(raw) <= LIMIT, "capture_size")
        self._sealed = True
        return raw


def _decode(calls, tasks, receipts):
    # Compare complete typed observations. The producer's phase and selected
    # fault are not inputs to the reconstruction.
    _need(type(calls) is list and 1 <= len(calls) <= MAX_EMPTY + 6, "extent")
    empty = dict(call=WAIT, returned=[0, 0])
    retries = 0
    while retries < len(calls) and C.canonical(calls[retries]) == C.canonical(empty):
        retries += 1
    _need(retries <= MAX_EMPTY and (not retries or receipts), "empty_wait")
    start = retries + len(receipts)
    expected = [dict(call=WAIT, returned=pair) for pair in receipts]
    _need(C.canonical(calls[retries:start]) == C.canonical(expected), "parent_wait")

    samples = [dict(op="removal", outer_pid=tasks[role]["pid"]) for role in "ABC"]
    operations = [WAIT, *samples, PEEK]
    names = ["waitpid_all", "removal_A", "removal_B", "removal_C", "peek_all"]
    completed = [dict(call=WAIT, raised=ECHILD)]
    for call, role in zip(samples, "ABC"):
        completed.append(dict(call=call, returned=fallback.wait.S.retired(tasks[role])))
    phase = len(calls) - start - 1
    _need(0 <= phase <= 4, "incomplete_or_excess")
    _need(C.canonical(calls[start:-1]) == C.canonical(completed[:phase]), "completed")
    _need(C.canonical(calls[-1]) == C.canonical(dict(call=operations[phase], raised=EIO)), "stop")
    return dict(phase=phase, empty_waits=retries, call_count=len(calls),
                wait_echild_observed=phase > 0, sampled_roles=list("ABC"[:max(0, phase - 1)]),
                failed_call=names[phase])


def audit(data, trace):
    prior = fallback.audit(data)
    _need(data["run_sha256"] is None and prior["wait_state"] == "terminal_status_without_row"
          and prior["both_parent_results_recorded"] and data["first_failure"] == "os_errno_5"
          and data["cleanup_failures"] == ["os_errno_5"] and data["removal_pending"]
          and data["restoration_pending"], "scope")
    C.keys(trace, ("profile", "diagnostic", "phase", "calls"), "cleanup_checkpoint_fields")
    binding = C.binding(C.canonical(data))
    _need(trace["profile"] == PROFILE and C.canonical(trace["diagnostic"]) == C.canonical(binding), "binding")
    tasks = data["event_prefix"][11]["value"]["tasks"]
    observed = _decode(trace["calls"], tasks, data["cleanup_waits"])
    phase = C.uint(trace["phase"], "cleanup_checkpoint_phase", 0, 4)
    _need(phase == observed["phase"], "phase_disagreement")
    return dict(**prior, scripted_observation=observed, actual_interruption_observed=False)


def _input(path, limit, pin):
    raw = C.read_regular(path, limit)
    _need(C.binding(raw)["sha256"] == C.expected_digest(pin), "digest")
    value = C.parse(raw, limit)
    _need(C.canonical(value) == raw, "canonical")
    return raw, value


def diagnostic(path, diagnostic_sha256, trace_path, trace_sha256):
    reader = _sources()
    raw, data = _input(path, fallback.wait.LIMIT, diagnostic_sha256)
    side, trace = _input(trace_path, LIMIT, trace_sha256)
    report = C.canonical(dict(
        profile="b2_scripted_fallback_checkpoints_v0", reader=reader,
        fallback_reader_sha256=FALLBACK_SHA256, source_sha256=fallback.wait.archive.SOURCE_SHA256,
        diagnostic=C.binding(raw), trace=C.binding(side), **audit(data, trace)))
    _need(C.read_regular(path, fallback.wait.LIMIT) == raw and C.read_regular(trace_path, LIMIT) == side
          and _sources() == reader, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--diagnostic-file", required=True, type=Path)
    parser.add_argument("--diagnostic-sha256", required=True)
    parser.add_argument("--trace-file", required=True, type=Path)
    parser.add_argument("--trace-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        report = diagnostic(args.diagnostic_file, args.diagnostic_sha256, args.trace_file, args.trace_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_checkpoint_invalid"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(report)
    return 1  # The underlying attempt still failed.


if __name__ == "__main__":
    raise SystemExit(main())
