#!/usr/bin/env python3
"""Calculate the finite idempotence predicate on an admitted synthetic carrier."""
from __future__ import annotations

import argparse
import os
import sys
from typing import Any

import check_required_gate_idempotence_observation_v0 as observation
import check_required_gate_suite_contract_v0 as safe
import required_gate_idempotence_calculation_inputs_v0 as inputs


def calculate(*, selection_bytes: bytes, expected_selection_sha256: str,
              carrier_bytes: bytes, expected_carrier_sha256: str) -> dict[str, Any]:
    binding, members = inputs.admit_example(
        selection_bytes=selection_bytes, expected_selection_sha256=expected_selection_sha256,
        carrier_bytes=carrier_bytes, expected_carrier_sha256=expected_carrier_sha256,
    )
    results = []
    for case in binding["case_results"]:
        first = members["snapshots/" + case["first_application_id"] + ".json"]
        second = members["snapshots/" + case["second_application_id"] + ".json"]
        results.append({
            "case_id": case["case_id"],
            "first_snapshot_sha256": observation.sha(first),
            "second_snapshot_sha256": observation.sha(second),
            "equal": first == second,
        })
    matches = sum(row["equal"] for row in results)
    return {
        "schema_version": "required_gate_idempotence_calculation_v0",
        "record_status": "example",
        "selection_sha256": binding["selection_sha256"],
        "carrier_sha256": binding["carrier_sha256"],
        "case_results": results,
        "case_count": binding["case_count"],
        "matching_case_count": matches,
        "synthetic_property_pass": matches == binding["case_count"],
        "metric_pass": None,
        "authority_effect": "none",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs.add_input_arguments(parser)
    parser.add_argument("--output", help="Optional new file for the canonical calculation report.")
    args = parser.parse_args(argv)
    destination = None
    try:
        if args.output:
            destination = safe._output_preflight(args.output)
        report = calculate(**inputs.read_input_arguments(args))
        raw = observation.canonical_bytes(report)
        if destination is not None:
            safe._write_output(*destination, raw)
        sys.stdout.buffer.write(raw)
        return 0
    except (observation.VerificationError, safe.ContractError) as exc:
        print(exc.code, file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        print("input_invalid", file=sys.stderr)
    finally:
        if destination is not None:
            os.close(destination[0])
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
