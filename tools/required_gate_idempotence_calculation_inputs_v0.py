"""Read and admit synthetic B3 inputs under the existing B2 observation contract."""
from __future__ import annotations

import argparse
from typing import Any

import check_required_gate_idempotence_observation_v0 as observation
import check_required_gate_suite_contract_v0 as safe


def add_input_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--selection", required=True)
    parser.add_argument("--selection-sha256", required=True)
    parser.add_argument("--carrier", required=True)
    parser.add_argument("--carrier-sha256", required=True)


def read_input_arguments(args: argparse.Namespace) -> dict[str, bytes | str]:
    safe._supported_platform()
    return {
        "selection_bytes": safe._read_regular(safe._absolute(args.selection)),
        "expected_selection_sha256": args.selection_sha256,
        "carrier_bytes": safe._read_regular(safe._absolute(args.carrier)),
        "expected_carrier_sha256": args.carrier_sha256,
    }


def admit_example(*, selection_bytes: bytes, expected_selection_sha256: str,
                  carrier_bytes: bytes, expected_carrier_sha256: str
                  ) -> tuple[dict[str, Any], dict[str, bytes]]:
    # Only the admitted example profile can enter this offline calculation.
    # Leave observed Git-source admission and the operator execution path closed.
    selection = observation.parse(selection_bytes)
    observation.need(selection.get("record_status") == "example", "example_required")
    report = observation.verify_observation(
        selection_bytes=selection_bytes,
        expected_selection_sha256=expected_selection_sha256,
        carrier_bytes=carrier_bytes,
        expected_carrier_sha256=expected_carrier_sha256,
    )
    return report, observation.read_archive(carrier_bytes)
