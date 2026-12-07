#!/usr/bin/env python3
"""Independently reconstruct a synthetic B3 idempotence calculation from a selected carrier."""
from __future__ import annotations

import argparse
import hashlib
import sys
from typing import Any

import check_required_gate_idempotence_observation_v0 as observation
import check_required_gate_suite_contract_v0 as safe
import required_gate_idempotence_calculation_inputs_v0 as inputs


def check_calculation(*, selection_bytes: bytes, expected_selection_sha256: str,
                      carrier_bytes: bytes, expected_carrier_sha256: str,
                      report_bytes: bytes) -> dict[str, Any]:
    """Raise VerificationError on a mismatch. A valid negative calculation returns normally."""
    submitted = observation.parse(report_bytes)
    _, members = inputs.admit_example(
        selection_bytes=selection_bytes, expected_selection_sha256=expected_selection_sha256,
        carrier_bytes=carrier_bytes, expected_carrier_sha256=expected_carrier_sha256,
    )

    # Reconstruct in pinned catalog order from the original receipts. B2 admission
    # has already verified the catalog bytes, all 24 receipts and consumption edges.
    catalog = observation.parse(members["selection/inputs_v0.json"])
    receipts = observation.parse(members["capture/application_receipts.json"])
    snapshots = {app["application_id"]: app["snapshot"]["member"]
                 for app in receipts["applications"]}

    rows = []
    for case in catalog["cases"]:
        first_id, second_id = case["planned_application_ids"]
        first_bytes = members[snapshots[first_id]]
        second_bytes = members[snapshots[second_id]]
        rows.append({
            "case_id": case["case_id"],
            "first_snapshot_sha256": hashlib.sha256(first_bytes).hexdigest(),
            "second_snapshot_sha256": hashlib.sha256(second_bytes).hexdigest(),
            "equal": first_bytes == second_bytes,
        })

    reconstructed = {
        "schema_version": "required_gate_idempotence_calculation_v0",
        "record_status": "example",
        "selection_sha256": expected_selection_sha256,
        "carrier_sha256": expected_carrier_sha256,
        "case_results": rows,
        "case_count": len(rows),
        "matching_case_count": sum(row["equal"] for row in rows),
        "synthetic_property_pass": all(row["equal"] for row in rows),
        "metric_pass": None,
        "authority_effect": "none",
    }
    # Comparing canonical encodings preserves JSON types (true vs. 1, 12 vs.
    # 12.0) while accepting harmless whitespace and object-key reordering.
    observation.need(observation.canonical_bytes(submitted) == observation.canonical_bytes(reconstructed),
                     "calculation_report_mismatch")
    return reconstructed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs.add_input_arguments(parser)
    parser.add_argument("--report", required=True, help="producer calculation JSON to check")
    args = parser.parse_args(argv)
    try:
        admitted_inputs = inputs.read_input_arguments(args)
        report_bytes = safe._read_regular(safe._absolute(args.report))
        result = check_calculation(**admitted_inputs, report_bytes=report_bytes)
    except (observation.VerificationError, safe.ContractError) as exc:
        print(exc.code, file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        print("input_invalid", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(observation.canonical_bytes(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
