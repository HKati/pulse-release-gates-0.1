#!/usr/bin/env python3
"""Account for final A/B wait results across an interrupted normal cleanup.

Use only the original diagnostic. A matching pair reports a return value.
It cannot supply a missing handle sample, a global drain or a restoration.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_wait_v0 as wait

C = wait.C
WAIT_READER_SHA256 = "4e29204bb68ad4442307fb3dd6ecfa42968da2cba48da18408a6a5368c8d4dd7"
PARENTS = {"direct_A": "A", "adopt_B": "B"}
DEADLINE = "native_entry_subreaper_deadline"


def _need(condition, reason):
    C.need(condition, "cleanup_fallback_" + reason)


def _sources():
    # The wait reader also checks its own dependencies and the pinned recorder.
    previous = wait._sources()
    _need(previous["sha256"] == WAIT_READER_SHA256, "wait_reader")
    return C.binding(C.read_regular(Path(__file__).resolve(), 262144))


def audit(data):
    """Reconcile a final parent interruption with recorded fallback returns."""
    first = wait.diagnose(data)
    cut = first["last_complete_row"]
    _need(cut["last_seq"] in (18, 19) and first["wait_operation"] in PARENTS, "cut")
    # At both boundaries C is retired, both tracer waits have been consumed
    # and all three signals are recorded. The earlier tracer wait for B
    # is separate from the parent wait for the same outer PID.
    tasks = data["event_prefix"][11]["value"]["tasks"]
    remaining = {tasks[role]["pid"]: role for role in PARENTS.values()}
    receipts = []

    def take(pair, source, index):
        pid, status = pair
        _need(status == 9, "status")
        _need(pid in remaining, "unexpected_or_duplicate_parent")
        receipts.append(dict(role=remaining.pop(pid), result=pair, source=source, index=index))

    for row in cut["recorded_waits"]:
        if row["operation"] in PARENTS:
            take(row["result"], "event_prefix", row["seq"])
    if first["wait_state"] == "terminal_status_without_row":
        take(first["wait_result"], "terminal_waits", len(data["terminal_waits"]) - 1)

    fallback = first["reported_after_abort"]
    # The pinned abort loop checks the same absolute deadline before its
    # first wait. This profile assumes the clock remains available.
    expirations = fallback["cleanup_failures"].count(DEADLINE)
    if first["first_failure"] == DEADLINE:
        _need(not fallback["cleanup_waits"] and expirations == 1, "expired_handoff")
    if expirations:
        _need(expirations == 1 and fallback["removal_pending"], "expired_removal")

    for index, pair in enumerate(fallback["cleanup_waits"]):
        take(pair, "cleanup_waits", index)
    # A cleared flag is a claim requiring coverage. The converse fails:
    # both waits can be logged before the next wait or confirm() fails.
    _need(fallback["removal_pending"] or not remaining, "missing_parent")
    return dict(**first, parent_receipts=receipts,
                parents_without_receipts=sorted(remaining.values()),
                both_parent_results_recorded=not remaining,
                fallback_echild_verified=False, fallback_handles_verified=False,
                fallback_drain_verified=False, restoration_verified=False)


def diagnostic(path, diagnostic_sha256):
    reader = _sources()
    raw = C.read_regular(path, wait.LIMIT)
    _need(C.binding(raw)["sha256"] == C.expected_digest(diagnostic_sha256), "digest")
    data = C.parse(raw, wait.LIMIT)
    _need(C.canonical(data) == raw, "canonical")
    report = C.canonical(dict(
        profile="b2_parent_wait_fallback_v0", reader=reader, wait_reader_sha256=WAIT_READER_SHA256,
        diagnostic=C.binding(raw), source_sha256=wait.archive.SOURCE_SHA256, **audit(data)))
    _need(C.read_regular(path, wait.LIMIT) == raw and _sources() == reader, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--diagnostic-file", required=True, type=Path)
    parser.add_argument("--diagnostic-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        raw = diagnostic(args.diagnostic_file, args.diagnostic_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_fallback_invalid"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 1  # The primary failure stands, including after all recorded returns.


if __name__ == "__main__":
    raise SystemExit(main())
