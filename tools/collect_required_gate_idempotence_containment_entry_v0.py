#!/usr/bin/env python3
"""Preserve authored containment-entry control events and derived outcomes.

This collector consumes finite data, never a caller-provided execution backend.
It has no ptrace, signal, fork, exec or selected-runtime implementation. Native
collection is explicitly closed until its separate reviewed adapter and fresh
host/admission prerequisites exist. A successful scripted replay is not a native
observation and cannot qualify an original containment attempt.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_v0 as entry
import check_required_gate_idempotence_containment_entry_v0 as checker

RECORD_TYPE = "required_gate_idempotence_containment_entry_capture_v0"


@dataclass(frozen=True)
class CapturedEntry:
    record_bytes: bytes
    events_bytes: bytes
    stdout_bytes: bytes
    stderr_bytes: bytes


def collect_native(*args, **kwargs):
    """Closed before inspecting arguments, opening files, or invoking a backend."""
    raise entry.EntryError("native_collection_not_implemented_or_authorized")


def capture_scripted(prepared, events, *, observer_pid=None, stdout_bytes=b"", stderr_bytes=b""):
    """Capture one finite authored transcript; origin cannot be supplied by callers."""
    entry.need(type(prepared) is entry.PreparedEntry, "prepared_type")
    entry.need(type(events) in (list, tuple), "scripted_event_container")
    entry.need(type(stdout_bytes) is bytes and type(stderr_bytes) is bytes, "output_type")
    # Snapshot through bounded canonical bytes before interpretation. Caller
    # mutation of a retained list/dictionary cannot change the preserved record.
    entry.need(len(events) <= entry.LIMITS["events"], "scripted_event_count")
    events_bytes = entry.canonical(list(events))
    entry.need(len(events_bytes) + len(stdout_bytes) + len(stderr_bytes)
               <= entry.LIMITS["capture_bytes"] - 262144, "scripted_capture_extent")
    event_snapshot = checker.parse(events_bytes, maximum=entry.LIMITS["capture_bytes"])
    checker.verify_request(request_bytes=prepared.request_bytes,
        expected_request_sha256=entry.binding(prepared.request_bytes)["sha256"],
        payloads=prepared.payloads)
    request = checker.parse(prepared.request_bytes, maximum=entry.LIMITS["request_bytes"])
    analysis = checker.analyze_events(event_snapshot, request=request, payloads=prepared.payloads,
        observer_pid=observer_pid, stdout_bytes=stdout_bytes, stderr_bytes=stderr_bytes)
    if observer_pid is None:
        observer_pid = analysis["observer_pid"]
    record = {"record_type": RECORD_TYPE, "profile": entry.PROFILE,
        "execution_mode": "scripted", "evidence_origin": "authored_scripted_control",
        "request": entry.binding(prepared.request_bytes), "events": entry.binding(events_bytes),
        "stdout": entry.binding(stdout_bytes), "stderr": entry.binding(stderr_bytes),
        "observer_pid": observer_pid, "analysis": analysis, "boundary": dict(entry.BOUNDARY)}
    record_bytes = entry.canonical(record)
    entry.need(len(record_bytes) + len(events_bytes) + len(stdout_bytes) + len(stderr_bytes)
               <= entry.LIMITS["capture_bytes"], "scripted_capture_extent")
    return CapturedEntry(record_bytes, events_bytes, stdout_bytes, stderr_bytes)


def write_capture(capture, output_directory):
    """Preserve exactly four create-only files through one pinned private directory."""
    entry.need(type(capture) is CapturedEntry, "capture_type")
    files = {"record.json": capture.record_bytes, "events.json": capture.events_bytes,
             "stdout.bin": capture.stdout_bytes, "stderr.bin": capture.stderr_bytes}
    entry.need(all(type(raw) is bytes for raw in files.values()), "capture_file_types")
    entry.need(sum(map(len, files.values())) <= entry.LIMITS["capture_bytes"], "capture_file_extent")
    output = Path(os.path.abspath(os.fspath(output_directory)))
    parent = entry._open_directory(output.parent)
    root = None
    try:
        os.mkdir(output.name, 0o700, dir_fd=parent)
        root = os.open(output.name, entry._DIR_FLAGS, dir_fd=parent)
        owned = os.fstat(root)
        for name, raw in files.items():
            descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                                 | os.O_CLOEXEC, 0o600, dir_fd=root)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(raw)
            entry.need(entry._read_at(root, name, len(raw)) == raw, "capture_write_readback")
        named = os.stat(output.name, dir_fd=parent, follow_symlinks=False)
        entry.need((named.st_dev, named.st_ino) == (owned.st_dev, owned.st_ino),
                   "capture_directory_replaced")
        entry._verify_publication(output, owned, files)
    finally:
        if root is not None:
            os.close(root)
        os.close(parent)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-packet", required=True)
    parser.add_argument("--expected-request-sha256", required=True)
    parser.add_argument("--events", required=True, help="Authored JSON event array; never native evidence")
    parser.add_argument("--expected-events-sha256", required=True)
    parser.add_argument("--observer-pid", type=int)
    parser.add_argument("--stdout")
    parser.add_argument("--stderr")
    parser.add_argument("--out", required=True, help="New four-file capture directory")
    args = parser.parse_args(argv)
    try:
        prepared = entry.read_packet(args.request_packet)
        entry.need(entry.binding(prepared.request_bytes)["sha256"] == args.expected_request_sha256,
                   "expected_request_digest")
        raw_events = entry.build_check.read_file(args.events, entry.LIMITS["capture_bytes"])
        entry.need(hashlib.sha256(raw_events).hexdigest() == args.expected_events_sha256,
                   "expected_events_digest")
        events = checker.parse(raw_events, maximum=entry.LIMITS["capture_bytes"])
        stdout = entry.build_check.read_file(args.stdout, entry.LIMITS["stdout_bytes"]) if args.stdout else b""
        stderr = entry.build_check.read_file(args.stderr, entry.LIMITS["stderr_bytes"]) if args.stderr else b""
        capture = capture_scripted(prepared, events, observer_pid=args.observer_pid,
                                   stdout_bytes=stdout, stderr_bytes=stderr)
        # Preserve the selected original event encoding, including whitespace.
        # Replay interprets these exact bytes; the internal immutable snapshot
        # above is for collection safety rather than a replacement source record.
        record = checker.parse(capture.record_bytes)
        record["events"] = entry.binding(raw_events)
        capture = CapturedEntry(entry.canonical(record), raw_events, stdout, stderr)
        entry.need(sum(map(len, (capture.record_bytes, raw_events, stdout, stderr)))
                   <= entry.LIMITS["capture_bytes"], "scripted_capture_extent")
        write_capture(capture, args.out)
        print(entry.canonical({"record": entry.binding(capture.record_bytes),
            "complete": record["analysis"]["complete"], "execution_mode": "scripted",
            "execution_authorized": False, "authority_effect": "none"}).decode("ascii"), end="")
        return 0 if record["analysis"]["complete"] else 1
    except (ValueError, OSError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
