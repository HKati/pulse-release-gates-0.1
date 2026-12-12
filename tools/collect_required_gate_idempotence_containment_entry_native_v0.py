#!/usr/bin/env python3
"""Create an authored development packet. Production native collection is closed."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from types import MappingProxyType

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_native_v0 as common
import required_gate_idempotence_containment_entry_native_observer_v0 as observer
import check_required_gate_idempotence_containment_entry_native_v0 as checker


def collect_native(*args, **kwargs):
    # This branch must stay above any argument access or observation operation.
    return common.collect_native()


def collect_authored(*, prepared, observer_pid, events=None, events_bytes=None,
                     expected_events_sha256=None, stdout_bytes=b"", stderr_bytes=b""):
    common.need(type(prepared) is common.PreparedNativeDevelopment, "prepared_type")
    request_digest = common.binding(prepared.request_bytes)["sha256"]
    _, control = checker.verify_request(request_bytes=prepared.request_bytes,
        control_request_bytes=prepared.control_request_bytes, startup_report_bytes=prepared.startup_report_bytes,
        payloads=prepared.payloads, expected_request_sha256=request_digest)
    common.need((events is None) != (events_bytes is None), "authored_event_input_selection")
    if events_bytes is None:
        common.need(expected_events_sha256 is None, "generated_event_digest_selection")
        common.need(type(events) in (list, tuple) and len(events) <= common.LIMITS["events"], "event_count")
        events_bytes = common.canonical(events)
    else:
        common.expected_digest(expected_events_sha256)
        common.need(common.binding(events_bytes)["sha256"] == expected_events_sha256, "expected_events_digest")
    common.need(len(events_bytes) <= common.LIMITS["capture_bytes"]
        - common.LIMITS["record_byte_reserve"], "events_extent")
    frozen_events = common.parse(events_bytes)
    common.need(type(stdout_bytes) is bytes and type(stderr_bytes) is bytes, "output_type")
    common.need(len(stdout_bytes) <= common.LIMITS["stdout_bytes"]
        and len(stderr_bytes) <= common.LIMITS["stderr_bytes"], "output_extent")
    analysis = checker.analyze_stream(frozen_events, request=control, payloads=prepared.payloads,
        observer_pid=observer_pid, stdout_bytes=stdout_bytes, stderr_bytes=stderr_bytes)
    record = {"record_type": checker.RECORD_TYPE, "profile": common.PROFILE,
        "evidence_origin": common.ORIGIN, "execution_mode": "development",
        "request": common.binding(prepared.request_bytes), "events": common.binding(events_bytes),
        "stdout": common.binding(stdout_bytes), "stderr": common.binding(stderr_bytes),
        "observer_pid": observer_pid, "analysis": analysis, "boundary": dict(common.BOUNDARY)}
    record_bytes = common.canonical(record)
    common.need(len(record_bytes) <= common.LIMITS["record_byte_reserve"], "record_extent")
    result = {"capture.json": record_bytes, "events.json": events_bytes,
              "stdout.bin": stdout_bytes, "stderr.bin": stderr_bytes}
    common.need(sum(map(len, result.values())) <= common.LIMITS["capture_bytes"], "capture_extent")
    checker.verify_capture(record_bytes=record_bytes, events_bytes=events_bytes,
        stdout_bytes=stdout_bytes, stderr_bytes=stderr_bytes, request_bytes=prepared.request_bytes,
        control_request_bytes=prepared.control_request_bytes, startup_report_bytes=prepared.startup_report_bytes,
        payloads=prepared.payloads, expected_request_sha256=request_digest,
        expected_record_sha256=common.binding(record_bytes)["sha256"])
    return MappingProxyType(result)


def collect_directory(*, request_dir, expected_request_sha256, observer_pid, output_dir,
                      events=None, events_bytes=None, expected_events_sha256=None):
    request_files, payloads = checker.read_request(request_dir, expected_request_sha256)
    prepared = common.PreparedNativeDevelopment(request_files["request.json"], request_files["control-request.json"],
        request_files["startup-report.json"], MappingProxyType(payloads))
    files = collect_authored(prepared=prepared, events=events, events_bytes=events_bytes,
        expected_events_sha256=expected_events_sha256, observer_pid=observer_pid)
    # Recheck source packet before publication; retained bytes cannot certify a
    # replaced public request path.
    current, _ = checker.read_request(request_dir, expected_request_sha256)
    common.need(dict(current) == dict(request_files), "request_changed_during_collection")
    observer.publish_packet(output_dir, files, expected_names=checker.CAPTURE_NAMES)
    report = checker.verify_directory(request_dir=request_dir, capture_dir=output_dir,
        expected_request_sha256=expected_request_sha256,
        expected_record_sha256=common.binding(files["capture.json"])["sha256"])
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("native", "authored-development"), required=True)
    parser.add_argument("--request-dir")
    parser.add_argument("--request-sha256")
    parser.add_argument("--events-file")
    parser.add_argument("--events-sha256")
    parser.add_argument("--observer-pid", type=int)
    parser.add_argument("--output-dir")
    args = parser.parse_args(argv)
    try:
        if args.mode == "native":
            collect_native()
        common.need(all(value is not None for value in (args.request_dir, args.request_sha256,
                    args.events_file, args.events_sha256, args.observer_pid, args.output_dir)), "authored_arguments_missing")
        events_bytes = common.read_regular(args.events_file, common.LIMITS["capture_bytes"])
        report = collect_directory(request_dir=args.request_dir, expected_request_sha256=args.request_sha256,
            events_bytes=events_bytes, expected_events_sha256=args.events_sha256,
            observer_pid=args.observer_pid, output_dir=args.output_dir)
        sys.stdout.buffer.write(common.canonical(report))
        return 0 if report["analysis"]["development_checks_complete"] else 1
    except (common.NativeEntryError, checker.legacy.EntryError, OSError) as exc:
        sys.stderr.write(str(exc) + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
