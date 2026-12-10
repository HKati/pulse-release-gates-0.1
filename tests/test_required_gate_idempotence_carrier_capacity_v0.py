"""Capacity regressions use authored example bytes and the original v0 receiver."""
import io
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from test_required_gate_idempotence_acquisition_v0 import digest, encoded, example_selection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_required_gate_idempotence_carrier_capacity_v0 as capacity


def prepared_example(*extra_members):
    selection, sources = example_selection()
    for index, extra_bytes in enumerate(extra_members):
        name = f"tools/example_extra_input_{index}.py"
        sources[name] = extra_bytes
        selection["sources"].append({
            "role": "implementation_dependency", "path": name, "member": "sources/" + name,
            "source_revision": selection["source_commit"], "sha256": digest(extra_bytes),
            "size_bytes": len(extra_bytes)})
    raw = encoded(selection)
    return capacity.acquisition.prepare_selection(selection_bytes=raw, expected_selection_sha256=digest(raw),
                                                  source_bytes=sources)


def test_stored_bound_matches_full_size_control():
    prepared = prepared_example()
    result = capacity.measure_capacity(prepared)
    members = dict(prepared.members)
    cases = capacity.observation.parse(members["selection/inputs_v0.json"])["cases"]
    for case in cases:
        case_id = case["case_id"]
        members["inputs/" + case_id + ".json"] = case["input_utf8"].encode("utf-8")
        for phase in ("first", "second"):
            name = case_id + "." + phase
            members["snapshots/" + name + ".json"] = bytes(4096)
            members["metadata/" + name + ".json"] = bytes(4096)
            members["diagnostics/" + name + ".stderr"] = bytes(4096)
    for name in ("capture/context.json", "capture/application_receipts.json", "capture/member_inventory.json"):
        members[name] = bytes(512 * 1024)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, raw in sorted(members.items()):
            archive.writestr(name, raw)

    assert capacity.observation.read_archive(out.getvalue()) == members
    assert result["member_count"] == len(members) == 98
    assert result["decoded_bytes_upper_bound"] == sum(map(len, members.values()))
    assert result["decoded_result"] == "fits_at_declared_member_ceilings"
    assert result["stored_zip_bytes_upper_bound"] == len(out.getvalue())
    assert result["actual_encoded_bytes"] is None
    assert result["carrier_verified"] is result["source_git_binding_verified"] is False
    assert result["operator_applications"] == 0 and result["metric_pass"] is None
    assert result["execution_authorized"] is result["b2_complete"] is False


def test_larger_legal_source_requires_actual_carrier_sizes():
    result = capacity.measure_capacity(prepared_example(bytes(32 * 1024)))
    assert result["decoded_result"] == "requires_actual_sizes"
    assert result["decoded_margin_bytes"] < 0
    assert result["fixed_bytes"] < result["decoded_limit_bytes"]
    assert result["stored_bound_within_archive_limit"] is True


def test_fixed_bytes_alone_exceed_total_after_adding_original_inputs():
    large = bytes(capacity.observation.MEMBER_LIMIT)
    filler_size = 100_000
    baseline = capacity.measure_capacity(prepared_example(large, large, large, bytes(filler_size)))
    # The preparation budget precedes insertion of the 12 catalog inputs.
    # Both filler lengths have six digits, so the selector size stays the same.
    target = capacity.observation.TOTAL_LIMIT + 1
    filler_size += target - baseline["fixed_bytes"]
    result = capacity.measure_capacity(prepared_example(large, large, large, bytes(filler_size)))
    assert result["fixed_bytes"] == target
    assert result["decoded_result"] == "fixed_requirements_exceed_limits"


def test_oversized_selected_source_respects_original_schema():
    with pytest.raises(capacity.acquisition.AcquisitionError, match="selection_schema_invalid"):
        prepared_example(bytes(capacity.observation.MEMBER_LIMIT + 1))


@pytest.mark.parametrize(("pin_matches", "expected_error"), [
    (False, "selection_digest_mismatch"), (True, "example_source_bytes_required"),
])
def test_cli_rejects_wrong_pin_and_example_without_source_bindings(tmp_path, pin_matches, expected_error):
    selection, _ = example_selection()
    raw = encoded(selection)
    path = tmp_path / "selection.json"
    path.write_bytes(raw)
    run = subprocess.run([
        sys.executable, str(ROOT / "tools/check_required_gate_idempotence_carrier_capacity_v0.py"),
        "--selection", str(path), "--selection-sha256", digest(raw) if pin_matches else "0" * 64,
        "--repository-root", str(ROOT),
    ], check=False, capture_output=True)
    report = capacity.observation.parse(run.stdout)
    assert run.returncode == 1
    assert report["errors"] == [expected_error]
    assert report["status"] == "rejected" and report["carrier_verified"] is False
