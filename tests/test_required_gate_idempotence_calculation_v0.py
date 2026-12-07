"""B3 property calculations over the selected B2 synthetic record format."""

import copy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from test_required_gate_idempotence_observation_v0 import Example, digest, encoded


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_required_gate_idempotence_calculation_v0 as producer
import check_required_gate_idempotence_calculation_v0 as verifier
from check_required_gate_idempotence_observation_v0 import VerificationError


def selected_bytes(example):
    selection = example.selection_bytes
    carrier = example.packed()
    return {
        "selection_bytes": selection,
        "expected_selection_sha256": digest(selection),
        "carrier_bytes": carrier,
        "expected_carrier_sha256": digest(carrier),
    }


@pytest.fixture(scope="module")
def positive():
    example = Example()
    example.rewrite_output(example.row(1, "second"), "metadata", encoded({"diagnostic": 17}))
    inputs = selected_bytes(example)
    return inputs, producer.calculate(**inputs)


@pytest.fixture(scope="module")
def negative():
    example = Example()
    for number, first, second in (
        (2, b'{"n":1}\n', b'{"n":1.0}\n'),
        (12, b'{"n":-0.0}\n', b'{"n":0.0}\n'),
    ):
        example.rewrite_output(example.row(number), "snapshot", first, follow_input=True)
        example.rewrite_output(example.row(number, "second"), "snapshot", second)
    example.receipts["applications"].reverse()
    inputs = selected_bytes(example)
    return inputs, producer.calculate(**inputs)


def test_all_twelve_positive_pairs_with_separate_metadata(positive):
    inputs, report = positive
    assert report["schema_version"] == "required_gate_idempotence_calculation_v0"
    assert report["record_status"] == "example"
    assert report["selection_sha256"] == inputs["expected_selection_sha256"]
    assert report["carrier_sha256"] == inputs["expected_carrier_sha256"]
    snapshot_digest = digest(b"{}\n")
    assert report["case_results"] == [
        {"case_id": f"idem-{number:02d}", "first_snapshot_sha256": snapshot_digest,
         "second_snapshot_sha256": snapshot_digest, "equal": True}
        for number in range(1, 13)
    ]
    assert report["case_count"] == report["matching_case_count"] == 12
    assert report["synthetic_property_pass"] is True
    assert report["metric_pass"] is None and report["authority_effect"] == "none"
    assert verifier.check_calculation(**inputs, report_bytes=encoded(report)) == report


def test_equal_nonempty_snapshots_are_assigned_to_their_own_cases():
    example = Example()
    expected = []
    for number in range(1, 13):
        raw = encoded({"metrics": {"case": number}})
        example.rewrite_output(example.row(number), "snapshot", raw, follow_input=True)
        example.rewrite_output(example.row(number, "second"), "snapshot", raw)
        expected.append((f"idem-{number:02d}", digest(raw), digest(raw), True))

    inputs = selected_bytes(example)
    report = producer.calculate(**inputs)
    assert report["synthetic_property_pass"] is True
    assert [(row["case_id"], row["first_snapshot_sha256"], row["second_snapshot_sha256"],
             row["equal"]) for row in report["case_results"]] == expected
    assert verifier.check_calculation(**inputs, report_bytes=encoded(report)) == report


def test_valid_negative_preserves_exact_bytes_and_all_counterexamples(negative):
    inputs, report = negative
    expected = {
        "idem-02": (b'{"n":1}\n', b'{"n":1.0}\n'),
        "idem-12": (b'{"n":-0.0}\n', b'{"n":0.0}\n'),
    }
    assert [row["case_id"] for row in report["case_results"]] == [
        f"idem-{number:02d}" for number in range(1, 13)
    ]
    unequal = [row for row in report["case_results"] if row["equal"] is False]
    assert [(row["case_id"], row["first_snapshot_sha256"], row["second_snapshot_sha256"])
            for row in unequal] == [
                (case_id, digest(first), digest(second))
                for case_id, (first, second) in expected.items()
            ]
    assert report["case_count"] == 12 and report["matching_case_count"] == 10
    assert report["synthetic_property_pass"] is False
    assert report["metric_pass"] is None and report["authority_effect"] == "none"
    assert verifier.check_calculation(**inputs, report_bytes=encoded(report)) == report


@pytest.mark.parametrize("key,value", [
    ("synthetic_property_pass", False), ("case_count", 11), ("matching_case_count", 11),
    ("selection_sha256", "0" * 64), ("carrier_sha256", "0" * 64),
    ("metric_pass", True), ("release_decision", "allow"),
])
def test_independent_checker_rejects_forged_summary(positive, key, value):
    inputs, original = positive
    claim = {**original, key: value}
    with pytest.raises(VerificationError):
        verifier.check_calculation(**inputs, report_bytes=encoded(claim))


@pytest.mark.parametrize("key,value", [
    ("equal", False), ("case_id", "idem-99"), ("second_snapshot_sha256", "0" * 64),
    ("equal", 1),  # Ordinary Python object equality would identify True with 1.
])
def test_independent_checker_rejects_forged_case(positive, key, value):
    inputs, original = positive
    report = copy.deepcopy(original)
    report["case_results"][0][key] = value
    with pytest.raises(VerificationError):
        verifier.check_calculation(**inputs, report_bytes=encoded(report))


@pytest.mark.parametrize("change", ["reverse", "omit", "duplicate"])
def test_independent_checker_rejects_modified_case_roster(positive, change):
    inputs, original = positive
    report = copy.deepcopy(original)
    rows = report["case_results"]
    if change == "reverse":
        rows.reverse()
    elif change == "omit":
        rows.pop()
    else:
        rows[-1] = rows[0]
    with pytest.raises(VerificationError):
        verifier.check_calculation(**inputs, report_bytes=encoded(report))


def test_independent_checker_rejects_duplicate_json_key(positive):
    inputs, report = positive
    claim = b'{"metric_pass":true,' + encoded(report)[1:]
    with pytest.raises(VerificationError):
        verifier.check_calculation(**inputs, report_bytes=claim)


@pytest.mark.parametrize("change", ["omitted_receipt", "cross_case", "selection_pin", "carrier_pin", "observed"])
def test_both_readers_reject_invalid_or_out_of_scope_inputs(positive, change):
    _, valid_report = positive
    example = Example()
    if change == "omitted_receipt":
        example.receipts["applications"].pop()
    elif change == "cross_case":
        # Case 2 has identical snapshot bytes but a different state and producer.
        example.set_input(example.row(1, "second"), example.row(2)["snapshot"])
    elif change == "observed":
        for record in (example.selection, example.context, example.receipts):
            record["record_status"] = "observed"
        example.reselect()
    inputs = selected_bytes(example)
    if change in {"selection_pin", "carrier_pin"}:
        pin_field = ("expected_selection_sha256" if change == "selection_pin"
                     else "expected_carrier_sha256")
        inputs[pin_field] = "0" * 64
    # Bind the submitted proposal to the pins given to both readers. A report
    # left at another carrier's pin would be rejected even without B2 admission.
    claim = {**valid_report, "selection_sha256": inputs["expected_selection_sha256"],
             "carrier_sha256": inputs["expected_carrier_sha256"]}
    with pytest.raises(VerificationError) as producer_error:
        producer.calculate(**inputs)
    with pytest.raises(VerificationError) as verifier_error:
        verifier.check_calculation(**inputs, report_bytes=encoded(claim))
    assert producer_error.value.code == verifier_error.value.code


def test_cli_replays_valid_negative_and_rejects_a_modified_report(tmp_path, negative):
    inputs, report = negative
    selection = tmp_path / "selection.json"
    carrier = tmp_path / "acquisition.zip"
    claim = tmp_path / "calculation.json"
    selection.write_bytes(inputs["selection_bytes"])
    carrier.write_bytes(inputs["carrier_bytes"])
    args = [
        "--selection", str(selection), "--selection-sha256", inputs["expected_selection_sha256"],
        "--carrier", str(carrier), "--carrier-sha256", inputs["expected_carrier_sha256"],
    ]
    built = subprocess.run([sys.executable, producer.__file__, *args],
                           capture_output=True, timeout=30)
    assert built.returncode == 0, built.stderr
    assert json.loads(built.stdout) == report
    claim.write_bytes(built.stdout)
    command = [sys.executable, verifier.__file__, *args, "--report", str(claim)]
    checked = subprocess.run(command, capture_output=True, timeout=30)
    assert checked.returncode == 0, checked.stderr
    edited = copy.deepcopy(report)
    edited["synthetic_property_pass"] = True
    claim.write_bytes(encoded(edited))
    refused = subprocess.run(command, capture_output=True, timeout=30)
    assert refused.returncode != 0


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
