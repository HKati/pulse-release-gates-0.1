#!/usr/bin/env python3
"""Prepare selected bytes for authored native-entry development; execute nothing."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_native_v0 as common
import required_gate_idempotence_containment_entry_native_observer_v0 as observer
import check_required_gate_idempotence_containment_entry_native_v0 as checker


def prepare_directory(directory):
    prepared = common.prepare()
    digest = common.binding(prepared.request_bytes)["sha256"]
    checker.verify_request(request_bytes=prepared.request_bytes,
        control_request_bytes=prepared.control_request_bytes, startup_report_bytes=prepared.startup_report_bytes,
        payloads=prepared.payloads, expected_request_sha256=digest)
    observer.publish_packet(directory, common.packet_files(prepared), expected_names=checker.REQUEST_NAMES)
    checker.read_request(directory, digest)
    return {"request": common.binding(prepared.request_bytes), "boundary": dict(common.BOUNDARY)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args(argv)
    try:
        sys.stdout.buffer.write(common.canonical(prepare_directory(args.output_dir)))
        return 0
    except (common.NativeEntryError, checker.legacy.EntryError, OSError) as exc:
        sys.stderr.write(str(exc) + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
