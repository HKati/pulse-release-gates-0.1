#!/usr/bin/env python3
"""Measure the v0 observation carrier's byte budget from a pinned selection.

Only known original bytes enter the fixed subtotal. Unknown members are charged
at their individual ceilings. The encoded bound covers ordinary ZIP_STORED;
the acquisition writer's ZIP_DEFLATED output has to be measured when available.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire_required_gate_idempotence_v0 as acquisition
import check_required_gate_idempotence_observation_v0 as observation


RECORD_TYPE = "required_gate_idempotence_carrier_capacity_v0"
CONTROL_MEMBERS = {
    "capture/context.json",
    "capture/application_receipts.json",
    observation.INVENTORY,
}
OUTPUT_LIMITS = {
    "snapshots": acquisition.LIMITS["snapshot_bytes"],
    "metadata": acquisition.LIMITS["metadata_bytes"],
    "diagnostics": acquisition.LIMITS["stderr_bytes"],
}


def _stored_overhead(names: set[str]) -> int:
    """Measure standard ZIP headers for the exact roster, without payloads."""
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as archive:
        for name in sorted(names):
            archive.writestr(zipfile.ZipInfo(name), b"")
    return output.tell()


def measure_capacity(prepared: acquisition.PreparedSelection) -> dict:
    preparation = acquisition.preparation_report(prepared)
    selection = prepared.selection
    fixed = dict(prepared.members)
    cases = observation.parse(fixed["selection/inputs_v0.json"])["cases"]
    inputs = {"inputs/" + case["case_id"] + ".json": case["input_utf8"].encode("utf-8")
              for case in cases}
    fixed.update(inputs)
    names = observation._expected_members(selection, [case["case_id"] for case in cases])
    observation.need(fixed.keys() <= names and CONTROL_MEMBERS <= names - fixed.keys(),
                     "capacity_member_roster_mismatch")

    variable_groups = {}
    assigned = set(fixed)
    for prefix, cap in OUTPUT_LIMITS.items():
        members = {name for name in names if name.startswith(prefix + "/")}
        assigned.update(members)
        variable_groups[prefix] = {"members": len(members), "per_member_bytes": min(cap, observation.MEMBER_LIMIT)}
    variable_groups["controls"] = {"members": len(CONTROL_MEMBERS), "per_member_bytes": observation.MEMBER_LIMIT}
    observation.need(assigned | CONTROL_MEMBERS == names, "capacity_member_roster_mismatch")

    source_members = [row["member"] for row in selection["sources"]]
    source_size = sum(len(fixed[name]) for name in source_members)
    input_size = sum(map(len, inputs.values()))
    fixed_size = sum(map(len, fixed.values()))
    variable_size = sum(row["members"] * row["per_member_bytes"] for row in variable_groups.values())
    decoded_bound = fixed_size + variable_size
    header_bytes = _stored_overhead(names)
    stored_bound = decoded_bound + header_bytes

    fixed_size_fits = (max(map(len, fixed.values())) <= observation.MEMBER_LIMIT
                       and max(map(len, inputs.values())) <= acquisition.LIMITS["initial_input_bytes"])
    fixed_fits = fixed_size_fits and len(names) <= observation.MAX_MEMBERS and fixed_size <= observation.TOTAL_LIMIT
    if not fixed_fits:
        decoded_result = "fixed_requirements_exceed_limits"
    elif decoded_bound > observation.TOTAL_LIMIT:
        decoded_result = "requires_actual_sizes"
    else:
        decoded_result = "fits_at_declared_member_ceilings"

    return {
        "record_type": RECORD_TYPE,
        "status": "measured",
        "record_status": selection["record_status"],
        "source_commit": selection["source_commit"],
        "selection_sha256": prepared.selection_sha256,
        "source_git_binding_verified": preparation["source_git_binding_verified"],
        "member_count": len(names),
        "member_count_limit": observation.MAX_MEMBERS,
        "generic_member_limit_bytes": observation.MEMBER_LIMIT,
        "source_file_count": len(source_members),
        "source_bytes": source_size,
        "protocol_file_bytes": sum(len(fixed["selection/" + name]) for name in observation.PROTOCOL_PINS),
        "selection_bytes": len(prepared.selection_bytes),
        "original_input_count": len(inputs),
        "original_input_bytes": input_size,
        "fixed_member_count": len(fixed),
        "fixed_bytes": fixed_size,
        "variable_groups": variable_groups,
        "variable_bytes_upper_bound": variable_size,
        "decoded_result": decoded_result,
        "decoded_limit_bytes": observation.TOTAL_LIMIT,
        "decoded_bytes_upper_bound": decoded_bound,
        "decoded_margin_bytes": observation.TOTAL_LIMIT - decoded_bound,
        "stored_zip_header_bytes": header_bytes,
        "stored_zip_bytes_upper_bound": stored_bound,
        "archive_limit_bytes": observation.ARCHIVE_LIMIT,
        "stored_bound_within_archive_limit": stored_bound <= observation.ARCHIVE_LIMIT,
        "actual_encoded_bytes": None,
        "carrier_verified": False,
        "operator_applications": 0,
        "b2_complete": False,
        **observation.BOUNDARY,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", required=True, type=Path)
    parser.add_argument("--selection-sha256", required=True)
    parser.add_argument("--repository-root", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        raw = observation.safe._read_regular(observation.safe._absolute(args.selection))
        prepared = acquisition.prepare_selection(selection_bytes=raw, expected_selection_sha256=args.selection_sha256,
                                                   repository_root=args.repository_root)
        result = measure_capacity(prepared)
    except (acquisition.AcquisitionError, observation.VerificationError, observation.safe.ContractError) as exc:
        sys.stdout.buffer.write(observation.canonical_bytes({
            "record_type": RECORD_TYPE, "status": "rejected", "errors": [exc.code],
            "carrier_verified": False, "operator_applications": 0, "b2_complete": False, **observation.BOUNDARY}))
        return 1
    sys.stdout.buffer.write(observation.canonical_bytes(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
