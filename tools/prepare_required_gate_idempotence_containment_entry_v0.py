#!/usr/bin/env python3
"""Create the one selected data-only containment-entry control packet."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_v0 as entry
import check_required_gate_idempotence_containment_entry_v0 as checker


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="New directory; existing paths are rejected")
    args = parser.parse_args(argv)
    try:
        prepared = entry.prepare()
        checker.verify_request(request_bytes=prepared.request_bytes,
            expected_request_sha256=entry.binding(prepared.request_bytes)["sha256"],
            payloads=prepared.payloads)
        entry.write_packet(prepared, args.out)
        print(entry.canonical({"status": "prepared_scripted_control_inputs",
            "request": entry.binding(prepared.request_bytes),
            "payload_count": len(prepared.payloads), "execution_authorized": False,
            "authority_effect": "none"}).decode("ascii"), end="")
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
