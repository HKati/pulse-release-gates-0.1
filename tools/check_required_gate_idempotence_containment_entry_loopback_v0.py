#!/usr/bin/env python3
"""Select, record and recheck an authored B2 entry with the strict loopback route.

No model, native launcher or network access. The caller supplies the source
and event bindings. The original development reader remains a separate profile.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_native_v0 as entry
import required_gate_idempotence_containment_entry_native_observer_v0 as packets
import required_gate_idempotence_containment_entry_loopback_sources_v0 as sources
import required_gate_idempotence_containment_entry_loopback_v0 as trace

C = entry.common
PROFILE = "linux_x86_64_authored_containment_entry_loopback_v0"
EXTRA = (
    "tools/check_required_gate_idempotence_containment_entry_loopback_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_plan_v0.py",
    "tools/required_gate_idempotence_containment_entry_loopback_sources_v0.py",
    "tools/required_gate_idempotence_containment_entry_loopback_contract_v0.py",
    "tools/required_gate_idempotence_containment_entry_loopback_v0.py",
)
NAMES = ("selection.json", "events.json", "record.json")
CONTRACT_SHA256 = "86405247d82d37a1c8d683eadbc3f42a8ae86a50c1b24f4d993aabb7996965d7"
WITNESS_SHA256 = "582f8e1ac0bc59d4f69e7527a8e3c3ad2041acfb950b8ce6c73f2b443ec3f701"


def _extra_sources():
    return [{"path": p, **C.binding(C.read_regular(C.ROOT / p, 1048576))} for p in EXTRA]


def _bound(raw, expected, code):
    C.expected_digest(expected)
    C.need(C.binding(raw)["sha256"] == expected, "loopback_" + code)


def checked_route(arguments):
    """Both the admission checker and the packet reader require these joins."""
    witness, contract = sources.verify_route(arguments)
    _bound(C.canonical(witness), WITNESS_SHA256, "source_witness")
    _bound(C.canonical(contract), CONTRACT_SHA256, "source_contract")
    sources.contract.check_interpreter(contract, trace, 1)
    return witness, contract


def select(request_dir, request_sha256, observer_pid):
    """External selection fixes the original request, observer, new code and source route."""
    C.uint(observer_pid, "loopback_observer_pid", 2, 2147483647)
    before = _extra_sources()
    files, payloads = entry.read_request(request_dir, request_sha256)
    witness, contract = checked_route(payloads["arguments.bin"])
    result = C.canonical({
        "record_type": "containment_entry_loopback_selection_v0",
        "profile": PROFILE, "origin": C.ORIGIN, "boundary": C.BOUNDARY,
        "request": C.binding(files["request.json"]), "observer_pid": observer_pid,
        "extra_sources": before, "source_route": witness,
        "network_contract": contract,
        "required_calls": [{"step": name, "number": nr} for name, nr in trace.STEPS],
        "streams": "authored_empty_stdout_and_stderr",
    })
    C.need(_extra_sources() == before and len(result) <= C.LIMITS["request_bytes"],
           "loopback_selection_changed_or_oversize")
    return result, C.parse(files["control-request.json"]), payloads


def analyze(events, request, payloads, observer_pid):
    """One ordered control stream. Network stops cannot be removed before replay."""
    state = entry._new_state(trace.LoopbackState, events, request, payloads, observer_pid, b"", b"")
    analysis = entry._replay_stream(events, state, payloads, observer_pid, b"", b"")
    observed = state.loopback_observation()
    complete = analysis["development_checks_complete"] and observed["complete_prefix"]
    return {"selected_development_complete": complete, "loopback": observed, "analysis": analysis}


def reconstruct(*, request_dir, request_sha256, selection_sha256, observer_pid, events_raw, events_sha256):
    """Rebuild the entire canonical record from externally bound inputs."""
    _bound(events_raw, events_sha256, "event_digest")
    selection, request, payloads = select(request_dir, request_sha256, observer_pid)
    _bound(selection, selection_sha256, "selection_digest")
    events = C.parse(events_raw, C.LIMITS["capture_bytes"] - C.LIMITS["record_byte_reserve"])
    C.need(type(events) is list and len(events) <= C.LIMITS["events"], "loopback_event_count")
    entry.validate_schema("events", events)
    result = analyze(events, request, payloads, observer_pid)
    entry.validate_schema("analysis", result["analysis"])
    # Do not let a fixed example index stand in for the one returned by ioctl.
    index = result["loopback"]["interface_index"]
    if index is not None:
        sources.contract.check_interpreter(C.parse(selection)["network_contract"], trace, index)
    record = C.canonical({
        "record_type": "containment_entry_loopback_authored_record_v0",
        "profile": PROFILE, "origin": C.ORIGIN, "boundary": C.BOUNDARY,
        "request_sha256": request_sha256, "observer_pid": observer_pid,
        "selection": C.binding(selection), "events": C.binding(events_raw), **result})
    C.need(len(record) + len(selection) <= C.LIMITS["record_byte_reserve"],
           "loopback_record_budget")
    current, _, _ = select(request_dir, request_sha256, observer_pid)
    C.need(current == selection, "loopback_selection_drift")
    return {"selection.json": selection, "events.json": events_raw, "record.json": record}


def verify(directory, record_sha256, **bindings):
    """Neither a matching hash nor a claimed completion substitutes for full replay."""
    files = packets.read_packet(directory, expected_names=NAMES)
    _bound(files["record.json"], record_sha256, "record_digest")
    expected = reconstruct(events_raw=files["events.json"], **bindings)
    C.need(files == expected, "loopback_reconstruction_mismatch")
    C.need(packets.read_packet(directory, expected_names=NAMES) == files, "loopback_packet_drift")
    return files["record.json"]


def record(directory, events_file, **bindings):
    raw = C.read_regular(events_file, C.LIMITS["capture_bytes"])
    files = reconstruct(events_raw=raw, **bindings)
    C.need(raw == C.read_regular(events_file, C.LIMITS["capture_bytes"]), "loopback_events_changed")
    packets.publish_packet(directory, files, expected_names=NAMES)
    return verify(directory, C.binding(files["record.json"])["sha256"], **bindings)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("select", "record", "verify"):
        command = sub.add_parser(mode, allow_abbrev=False)
        command.add_argument("--request-dir", required=True, type=Path)
        command.add_argument("--request-sha256", required=True)
        command.add_argument("--observer-pid", required=True, type=int)
        if mode != "select":
            command.add_argument("--selection-sha256", required=True)
            command.add_argument("--events-sha256", required=True)
            command.add_argument("--packet-dir", required=True, type=Path)
        if mode == "record":
            command.add_argument("--events-file", required=True, type=Path)
        if mode == "verify":
            command.add_argument("--record-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        bindings = dict(request_dir=args.request_dir, request_sha256=args.request_sha256,
                        observer_pid=args.observer_pid)
        if args.action == "select":
            value, _, _ = select(**bindings)
            sys.stdout.buffer.write(value)
            return 0
        bindings.update(selection_sha256=args.selection_sha256, events_sha256=args.events_sha256)
        if args.action == "record":
            value = record(args.packet_dir, args.events_file, **bindings)
        else:
            value = verify(args.packet_dir, args.record_sha256, **bindings)
        sys.stdout.buffer.write(value)
        return 0 if C.parse(value)["selected_development_complete"] else 1
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        print(getattr(exc, "code", "loopback_invalid_input"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
