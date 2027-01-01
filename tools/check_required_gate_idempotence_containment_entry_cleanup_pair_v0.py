#!/usr/bin/env python3
"""Replay a scripted B2 fallback against an independently retained trial and pair digest."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_checkpoint_v0 as checkpoint

C = checkpoint.C
CHECKPOINT_SHA256 = "cf82f7bebb404d5401f1b30e9c025c6fa15ef7c972172bf7a5edf55e3e226a22"
PROFILE = "b2_scripted_fallback_pair_v0"
LIMIT = checkpoint.fallback.wait.LIMIT


def _need(condition, reason):
    C.need(condition, "cleanup_pair_" + reason)


def _sources():
    _need(checkpoint._sources()["sha256"] == CHECKPOINT_SHA256, "checkpoint_reader")
    return C.binding(C.read_regular(Path(__file__).resolve(), 262144))


def _pair(raw, side, trial_id):
    return dict(profile=PROFILE, trial_id=C.expected_digest(trial_id),
                checkpoint_reader_sha256=CHECKPOINT_SHA256,
                diagnostic=C.binding(raw), trace=C.binding(side))


def _pin(pair):
    return C.binding(C.canonical(pair))["sha256"]


def _decode(raw, limit):
    value = C.parse(raw, limit)
    _need(C.canonical(value) == raw, "canonical")
    return value


def audit(raw, side, trial_id, pair_sha256):
    pair = _pair(raw, side, trial_id)
    _need(_pin(pair) == C.expected_digest(pair_sha256), "mismatch")
    prior = checkpoint.audit(_decode(raw, LIMIT), _decode(side, checkpoint.LIMIT))
    return dict(**pair, pair_sha256=pair_sha256, scripted_pair_matched=True,
                same_attempt_authenticated=False, **prior)


def _primary(instance):
    return dict(operation=instance.step, event_prefix=instance.events,
                terminal_waits=instance.terminal_waits, stop_waits=instance.stop_waits)


def _snapshot(instance):
    return C.canonical(dict(primary=_primary(instance), tasks=instance.tasks,
                            handles=list(instance.handles.items()), owner=instance.owner,
                            original=instance.original, started=instance.started,
                            sent=sorted(instance.sent), removed=sorted(instance.removed),
                            deadline=instance.deadline, cleanup_deadline=instance.cleanup_deadline,
                            changed=instance.changed, unjoined=sorted(instance.unjoined)))


class Trial:
    """Observe one scripted attempt from construction through its stderr write."""

    def __init__(self, trial_id):
        self._id = C.expected_digest(trial_id)
        self._reader = _sources()
        self._capture = checkpoint.Capture()
        self._phase = "new"
        self._instance = None

    def _take(self, expected, instance):
        # A failed transition permanently consumes this observer.
        phase, self._phase = self._phase, "rejected"
        _need(phase == expected and self._instance is instance, "sequence")

    def bind(self, instance):
        self._take("new", None)
        _need(instance.step == "preflight" and not any((
            instance.events, instance.tasks, instance.handles, instance.started, instance.changed,
            instance.stop_waits, instance.terminal_waits, instance.fallback_waits,
            instance.unjoined, instance.sent, instance.removed, instance.cleanup_errors)), "late_bind")
        self._instance = instance
        self._phase = "bound"

    def begin(self, instance, error):
        self._take("bound", instance)
        _need(type(error) is OSError and error.errno == 5, "primary_error")
        _need(len(instance.events) in (19, 20) and instance.step in ("after_direct_A", "after_adopt_B")
              and instance.started and instance.changed and not instance.unjoined
              and not instance.fallback_waits and not instance.cleanup_errors, "handoff")
        tasks = instance.events[11]["value"]["tasks"]
        _need(C.canonical(instance.tasks) == C.canonical(tasks)
              and list(instance.handles) == [tasks[r]["pid"] for r in "ABC"]
              and len(set(instance.handles.values())) == 3, "handles")
        removed = {tasks["C"]["pid"]}
        if len(instance.events) == 20:
            removed.add(instance.events[19]["value"]["waited_pid"])
        _need(instance.sent == set(instance.handles) and instance.removed == removed, "retirements")
        self._entry = _snapshot(instance)
        self._first = error
        self._phase = "active"

    def returned(self, instance, call, value):
        self._take("active", instance)
        self._capture.returned(call, value)
        self._phase = "active"

    def raised(self, instance, call, error):
        self._take("active", instance)
        self._capture.raised(call, error)
        if call == checkpoint.WAIT and type(error) is ChildProcessError and error.errno == 10:
            self._phase = "active"
        else:
            _need(type(error) is OSError and error.errno == 5 and error is not self._first, "terminal_error")
            self._terminal = error
            self._phase = "terminal"

    def abort_failed(self, instance, error):
        self._take("terminal", instance)
        _need(error is self._terminal and not instance.cleanup_errors, "escaped_error")
        _need(_snapshot(instance) == self._entry, "entry_drift")
        self._waits = C.canonical(instance.fallback_waits)
        self._phase = "escaped"

    def emit(self, instance, raw, error):
        self._take("escaped", instance)
        _need(error is self._first and _snapshot(instance) == self._entry, "emission")
        data = _decode(raw, LIMIT)
        expected = dict(**_primary(instance), cleanup_waits=instance.fallback_waits,
                        cleanup_failures=instance.cleanup_errors, removal_pending=instance.started,
                        restoration_pending=instance.changed, unjoined_stops=sorted(instance.unjoined))
        _need(C.canonical(instance.fallback_waits) == self._waits
              and C.canonical({k: data[k] for k in expected}) == C.canonical(expected), "stderr")
        self._raw = raw
        self._phase = "emitted"

    def finish(self, raw):
        """Release the selection only after the harness checks exit and captured stderr."""
        self._take("emitted", self._instance)
        _need(raw == self._raw and type(raw) is bytes, "readback")
        side = self._capture.seal(raw)
        pin = _pin(_pair(raw, side, self._id))
        audit(raw, side, self._id, pin)
        _need(_sources() == self._reader, "drift")
        self._phase = "sealed"
        return raw, side, pin


def diagnostic(path, trace_path, trial_id, pair_sha256):
    reader = _sources()
    raw = C.read_regular(path, LIMIT)
    side = C.read_regular(trace_path, checkpoint.LIMIT)
    report = C.canonical(dict(reader=reader, source_sha256=checkpoint.fallback.wait.archive.SOURCE_SHA256,
                              **audit(raw, side, trial_id, pair_sha256)))
    _need(C.read_regular(path, LIMIT) == raw and C.read_regular(trace_path, checkpoint.LIMIT) == side
          and _sources() == reader, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--diagnostic-file", required=True, type=Path)
    parser.add_argument("--trace-file", required=True, type=Path)
    parser.add_argument("--trial-id", required=True)
    parser.add_argument("--pair-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        report = diagnostic(args.diagnostic_file, args.trace_file, args.trial_id, args.pair_sha256)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "cleanup_pair_invalid"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(report)
    return 1  # The underlying attempt still failed.


if __name__ == "__main__":
    raise SystemExit(main())
