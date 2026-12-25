#!/usr/bin/env python3
"""Fixed offline B2 replay worker. FD 1 carries a bounded progress protocol."""
from __future__ import annotations

import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_loopback_v0 as q

C = q.C
PROFILE = "linux_authored_loopback_replay_watchdog_v0"
WORKER = "tools/required_gate_idempotence_containment_entry_watchdog_v0.py"
CHECKER = "tools/check_required_gate_idempotence_containment_entry_watchdog_v0.py"
CODE = r"[a-zA-Z0-9_]{1,160}"


def selection(request_sha256, selection_sha256, events_sha256, record_sha256, observer_pid):
    """Keep the original loopback packet unchanged. Bind the additional two readers."""
    return {
        "profile": PROFILE,
        "request_sha256": C.expected_digest(request_sha256),
        "selection_sha256": C.expected_digest(selection_sha256),
        "events_sha256": C.expected_digest(events_sha256),
        "record_sha256": C.expected_digest(record_sha256),
        "observer_pid": C.uint(observer_pid, "watchdog_observer", 2, 2147483647),
        "sources": [{"path": p, **C.binding(C.read_regular(C.ROOT / p, 1048576))}
                    for p in (WORKER, CHECKER)],
        "limits": {k: C.LIMITS[k] for k in ("attempts", "retries", "events", "observation_seconds",
                                           "cleanup_seconds", "stdout_bytes", "stderr_bytes")},
    }


def digest(selected):
    return C.binding(C.canonical(selected))["sha256"]


def _send(line):
    raw = (line + "\n").encode("ascii")
    C.need(len(raw) <= 256 and os.write(1, raw) == len(raw), "watchdog_write")


def _code(value):
    return value if type(value) is str and re.fullmatch(CODE, value) else "invalid_replay"


class _Progress:
    """Acknowledge an outer event only after the interpreter has consumed it."""

    def __init__(self, events, state):
        self.events = events
        self.state = state
        self.failed = False

    def __len__(self):
        return len(self.events)

    def __iter__(self):
        for index, event in enumerate(self.events):
            yield event
            suffix = ""
            if not self.failed and self.state.first_failure is not None:
                self.failed = True
                suffix = "!" + _code(self.state.first_failure["code"])
            _send(f"+{index}{suffix}")


def _replay(packet, request_dir, pins, expected):
    C.need(digest(selection(**pins)) == expected, "watchdog_selection")
    files = q.packets.read_packet(packet, expected_names=q.NAMES)
    for name in ("selection", "events", "record"):
        q._bound(files[name + ".json"], pins[name + "_sha256"], name + "_digest")
    observer = pins["observer_pid"]
    selected, request, payloads = q.select(request_dir, pins["request_sha256"], observer)
    C.need(files["selection.json"] == selected, "watchdog_selection_mismatch")
    events = C.parse(files["events.json"], C.LIMITS["capture_bytes"] - C.LIMITS["record_byte_reserve"])
    C.need(type(events) is list and len(events) <= C.LIMITS["events"], "watchdog_events")
    q.entry.validate_schema("events", events)
    state = q.entry._new_state(q.trace.LoopbackState, events, request, payloads, observer, b"", b"")
    stream = _Progress(events, state)
    _send(f"@{expected} {len(stream)}")
    analysis = q.entry._replay_stream(stream, state, payloads, observer, b"", b"")
    failure = analysis["first_failure"]
    if failure is not None:
        _send(f"!{failure['seq']} {_code(failure['code'])}")

    # Cross-check inside the same time budget, using the unmodified packet verifier.
    raw = q.verify(packet, request_dir=request_dir, **pins)
    record = C.parse(raw)
    C.need(raw == files["record.json"] and C.canonical(analysis) == C.canonical(record["analysis"])
           and C.canonical(state.loopback_observation()) == C.canonical(record["loopback"]),
           "watchdog_divergence")
    C.need(digest(selection(**pins)) == expected, "watchdog_source_drift")
    complete = record["selected_development_complete"]
    _send(f"={int(complete)} {pins['record_sha256']}")
    return 0 if complete else 1


def main():
    try:
        _, packet, request, encoded, expected = sys.argv
        return _replay(Path(packet), Path(request), C.parse(encoded.encode("ascii"), 2048), expected)
    except Exception as exc:
        _send("?" + _code(getattr(exc, "code", None)))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
