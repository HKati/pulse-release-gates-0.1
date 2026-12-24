#!/usr/bin/env python3
"""Regression controls for the finite C09 repair profile and proof checker."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.paradox_c09_v0.checker import verify_bytes
from tools.paradox_c09_v0.contract import (
    C09Error,
    E,
    R,
    U,
    QUESTIONS,
    SEMANTICS,
    digest,
    encode_json,
    parse_json_bytes,
)
from tools.paradox_c09_v0.evaluator import evaluate_bytes


BASELINE = "45972312e860992b05d6fc11ffc95702b626e543"
FIXTURES = ROOT / "examples" / "paradox_c09_v0"

# Hand-derived rows in the order failure removed, some useful effect, every
# route useful, joint C09, and full service. Neither implementation reads this.
REFERENCE_TRUTHS = {
    (0, 0): (True, False, False, False, False),
    (0, 1): (True, True, False, True, False),
    (0, 2): (False, True, False, False, False),
    (1, 0): (True, True, False, True, False),
    (1, 1): (True, True, True, True, True),
    (1, 2): (False, True, True, False, False),
    (2, 0): (False, True, False, False, False),
    (2, 1): (False, True, True, False, False),
    (2, 2): (False, True, True, False, False),
}


def make_bundle(pairs: list[tuple[int, int]]) -> dict:
    return {
        "format": "PULSEMECH-PARADOX-C09-CASES-v0",
        "semantics": SEMANTICS,
        "source_baseline": BASELINE,
        "authority_effect": "none",
        "production_gate_eligible": False,
        "cases": [{
            "case_id": "case-A",
            "subject_id": "service-A",
            "request_id": "request-next",
            "repair_id": "repair-A",
            "routes": ["left", "right"],
            "before_emissions": [2, 2],
            "initial_state": {"queue": [], "served": False},
            "compatible_repairs": [
                {"variant_id": f"variant-{index}", "emissions": list(pair)}
                for index, pair in enumerate(pairs)
            ],
        }],
    }


def oracle(pairs: list[tuple[int, int]]) -> dict[str, str]:
    answers = {}
    for column, question in enumerate(QUESTIONS):
        truth_set = {REFERENCE_TRUTHS[pair][column] for pair in pairs}
        if truth_set == {True}:
            answers[question] = E
        elif truth_set == {False}:
            answers[question] = R
        else:
            answers[question] = U
    return answers


def command(script: str, *arguments: str, root: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(root / "tools" / script), *arguments],
        cwd=root,
        capture_output=True,
        timeout=30,
        check=False,
    )


class C09RegressionTests(unittest.TestCase):
    def assert_rejected_report(self, raw: bytes, report: dict) -> None:
        with self.assertRaises(C09Error) as caught:
            verify_bytes(raw, encode_json(report))
        self.assertEqual(caught.exception.kind, "REPORT_REJECTED")

    def assert_invalid_input(self, raw: bytes) -> None:
        with self.assertRaises(C09Error) as evaluated:
            evaluate_bytes(raw)
        self.assertIn(evaluated.exception.kind, ("INPUT_INVALID", "INPUT_UNSUPPORTED"))
        with self.assertRaises(C09Error) as checked:
            verify_bytes(raw, b"{}")
        self.assertEqual(checked.exception.kind, evaluated.exception.kind)
        self.assertEqual(checked.exception.code, evaluated.exception.code)

    def test_reference_inventory_is_bound_before_comparison(self) -> None:
        raw = (FIXTURES / "cases.json").read_bytes()
        inputs = parse_json_bytes(raw)
        expected = parse_json_bytes((FIXTURES / "expected.json").read_bytes())
        self.assertEqual(expected["format"], "PULSEMECH-PARADOX-C09-REFERENCE-v0")
        self.assertEqual(expected["input_sha256"], digest(raw))
        self.assertEqual(expected["source_baseline"], inputs["source_baseline"])
        input_ids = [case["case_id"] for case in inputs["cases"]]
        reference_ids = [case["case_id"] for case in expected["cases"]]
        self.assertEqual(len(input_ids), 13)
        self.assertEqual(len(set(input_ids)), len(input_ids))
        self.assertEqual(len(set(reference_ids)), len(reference_ids))
        self.assertEqual(set(reference_ids), set(input_ids))
        reference = {case["case_id"]: case["claims"] for case in expected["cases"]}
        report = evaluate_bytes(raw)
        for case in report["cases"]:
            self.assertEqual(set(reference[case["case_id"]]), set(QUESTIONS))
            self.assertEqual(case["claims"], reference[case["case_id"]])
        self.assertEqual(verify_bytes(raw, encode_json(report))["status"], "VERIFIED")

    def test_all_511_nonempty_evidence_views_against_literal_oracle(self) -> None:
        pairs = list(REFERENCE_TRUTHS)
        for subset in range(1, 1 << len(pairs)):
            selected = [pair for index, pair in enumerate(pairs) if subset & (1 << index)]
            with self.subTest(subset=subset):
                raw = encode_json(make_bundle(selected))
                report = evaluate_bytes(raw)
                self.assertEqual(report["cases"][0]["claims"], oracle(selected))
                self.assertEqual(verify_bytes(raw, encode_json(report))["status"], "VERIFIED")

    def test_joint_claim_is_evaluated_inside_each_compatible_repair(self) -> None:
        raw = encode_json(make_bundle([(0, 0), (2, 2)]))
        report = evaluate_bytes(raw)
        self.assertEqual(
            list(report["cases"][0]["claims"][question] for question in QUESTIONS),
            [U, U, U, R, R],
        )
        report["cases"][0]["claims"]["c09_joint"] = U
        self.assert_rejected_report(raw, report)

    def test_successful_left_route_leaves_failure_exclusion_unresolved(self) -> None:
        raw = encode_json(make_bundle([(1, 0), (1, 1), (1, 2)]))
        report = evaluate_bytes(raw)
        self.assertEqual(
            list(report["cases"][0]["claims"][question] for question in QUESTIONS),
            [U, E, U, U, U],
        )

    def test_useful_witness_can_use_a_different_route_in_each_variant(self) -> None:
        raw = encode_json(make_bundle([(1, 0), (0, 1)]))
        report = evaluate_bytes(raw)
        case = report["cases"][0]
        self.assertEqual(
            [case["claims"][question] for question in QUESTIONS],
            [E, E, R, E, R],
        )
        useful_routes = []
        for variant in case["variants"]:
            useful_routes.append({
                route["route_id"]
                for route in variant["routes"]
                if any(event["kind"] == "effect" for event in route["events"])
            })
        self.assertEqual(useful_routes, [{"left"}, {"right"}])
        self.assertEqual(verify_bytes(raw, encode_json(report))["status"], "VERIFIED")

    def test_useful_effect_is_bound_and_shutdown_has_terminal_traces(self) -> None:
        raw = encode_json(make_bundle([(0, 0), (1, 1), (2, 2)]))
        report = evaluate_bytes(raw)
        variants = report["cases"][0]["variants"]
        for route in variants[0]["routes"]:
            self.assertEqual([event["kind"] for event in route["events"]], ["present", "terminal"])
            self.assertIs(route["events"][-1]["served"], False)
            self.assertEqual(route["events"][-1]["queue"], [])
        for route in variants[1]["routes"]:
            effects = [event for event in route["events"] if event["kind"] == "effect"]
            self.assertEqual(effects, [{
                "kind": "effect", "request_id": "request-next", "from": False, "to": True,
            }])
        for route in variants[2]["routes"]:
            self.assertIn({"kind": "emit", "task": ["request-next", 2]}, route["events"])
            self.assertEqual(route["events"][-1]["queue"], [["request-next", 2]])

    def test_consistent_identity_renaming_and_inventory_order(self) -> None:
        bundle = make_bundle([(1, 0), (1, 2)])
        before = evaluate_bytes(encode_json(bundle))["cases"][0]["claims"]
        case = bundle["cases"][0]
        case.update({"case_id": "opaque-X", "subject_id": "opaque-Y", "request_id": "opaque-Z", "repair_id": "opaque-W"})
        case["routes"] = ["route-B", "route-A"]
        for index, variant in enumerate(case["compatible_repairs"]):
            variant["variant_id"] = f"renamed-{index}"
        case["compatible_repairs"].reverse()
        raw = encode_json(bundle)
        report = evaluate_bytes(raw)
        self.assertEqual(report["cases"][0]["claims"], before)
        self.assertEqual(verify_bytes(raw, encode_json(report))["status"], "VERIFIED")

    def test_proof_inventory_permutations_are_accepted(self) -> None:
        bundle = make_bundle([(0, 0), (1, 1), (2, 2)])
        second = copy.deepcopy(bundle["cases"][0])
        second["case_id"] = "case-B"
        bundle["cases"].append(second)
        raw = encode_json(bundle)
        report = evaluate_bytes(raw)
        report["cases"].reverse()
        for case in report["cases"]:
            case["variants"].reverse()
            for variant in case["variants"]:
                variant["routes"].reverse()
        submitted = json.dumps(report, sort_keys=False, separators=(",", ":")).encode()
        checked = verify_bytes(raw, submitted)
        self.assertEqual(checked["status"], "VERIFIED")
        self.assertEqual(checked["report_sha256"], digest(submitted))

    def test_report_binding_constants_and_raw_input_bytes(self) -> None:
        raw = encode_json(make_bundle([(1, 1)]))
        report = evaluate_bytes(raw)
        with self.assertRaises(C09Error) as caught:
            verify_bytes(raw + b" ", encode_json(report))
        self.assertEqual(caught.exception.kind, "REPORT_REJECTED")
        changes = {
            "format": "other-report",
            "status": "VERIFIED",
            "semantics": "different-meaning",
            "input_sha256": "0" * 64,
            "source_baseline": "0" * 40,
            "authority_effect": "release",
            "production_gate_eligible": True,
        }
        for key, value in changes.items():
            with self.subTest(field=key):
                changed = copy.deepcopy(report)
                changed[key] = value
                self.assert_rejected_report(raw, changed)

    def test_report_inventories_require_exact_unique_coverage(self) -> None:
        raw = encode_json(make_bundle([(1, 1), (1, 2)]))
        original = evaluate_bytes(raw)
        paths = [("cases",), ("cases", 0, "variants"), ("cases", 0, "variants", 0, "routes")]
        for path in paths:
            for mutation in ("missing", "duplicate", "extra"):
                with self.subTest(path=path, mutation=mutation):
                    report = copy.deepcopy(original)
                    rows = report
                    for part in path:
                        rows = rows[part]
                    if mutation == "missing":
                        rows.pop()
                    else:
                        row = copy.deepcopy(rows[0])
                        if mutation == "extra":
                            key = next(key for key in ("case_id", "variant_id", "route_id") if key in row)
                            row[key] = "unknown-extra"
                        rows.append(row)
                    self.assert_rejected_report(raw, report)

    def test_events_require_same_subject_request_repair_and_effect(self) -> None:
        raw = encode_json(make_bundle([(2, 2)]))
        original = evaluate_bytes(raw)
        changes = [
            (0, "subject_id", "another-service"),
            (0, "request_id", "request-earlier"),
            (0, "repair_id", "another-repair"),
            (0, "variant_id", "another-variant"),
            (0, "route_id", "another-route"),
            (1, "task", ["request-earlier", 1]),
            (1, "task", ["request-next", True]),
            (2, "task", ["request-next", 1]),
            (3, "task", ["request-next", 2]),
            (4, "request_id", "request-earlier"),
            (4, "from", True),
            (4, "from", 0),
            (4, "to", 1),
            (4, "to", False),
            (5, "task", ["request-earlier", 2]),
            (6, "served", 1),
            (6, "queue", []),
            (6, "request_id", "request-earlier"),
        ]
        for event_index, field, value in changes:
            with self.subTest(event=event_index, field=field, value=value):
                report = copy.deepcopy(original)
                report["cases"][0]["variants"][0]["routes"][0]["events"][event_index][field] = value
                self.assert_rejected_report(raw, report)

    def test_event_prefixes_cannot_be_omitted_duplicated_or_reordered(self) -> None:
        raw = encode_json(make_bundle([(2, 2)]))
        original = evaluate_bytes(raw)
        for mutation in ("drop-duplicate", "double-effect", "effect-before-completion", "invent-cleanup", "extra-key"):
            with self.subTest(mutation=mutation):
                report = copy.deepcopy(original)
                events = report["cases"][0]["variants"][0]["routes"][0]["events"]
                if mutation == "drop-duplicate":
                    del events[2]
                elif mutation == "double-effect":
                    events.insert(5, copy.deepcopy(events[4]))
                elif mutation == "effect-before-completion":
                    events[3], events[4] = events[4], events[3]
                elif mutation == "invent-cleanup":
                    events.insert(-1, {"kind": "cleanup"})
                else:
                    events[0]["hidden_rule"] = True
                self.assert_rejected_report(raw, report)

    def test_each_claim_is_independently_checked(self) -> None:
        for pair in REFERENCE_TRUTHS:
            raw = encode_json(make_bundle([pair]))
            original = evaluate_bytes(raw)
            for question in QUESTIONS:
                with self.subTest(pair=pair, question=question):
                    report = copy.deepcopy(original)
                    old = report["cases"][0]["claims"][question]
                    report["cases"][0]["claims"][question] = R if old == E else E
                    self.assert_rejected_report(raw, report)

    def test_empty_inconsistent_and_hidden_inputs_are_processing_errors(self) -> None:
        base = make_bundle([(1, 1)])
        mutations = [
            lambda b: b.update(cases=[]),
            lambda b: b.update(semantics="different-semantics"),
            lambda b: b.update(source_baseline="not-a-commit"),
            lambda b: b.update(production_gate_eligible=True),
            lambda b: b.update(hidden_operation="cleanup"),
            lambda b: b["cases"][0].update(routes=[]),
            lambda b: b["cases"][0].update(routes=["left", "left"]),
            lambda b: b["cases"][0].update(routes=["left", "right", "third"]),
            lambda b: b["cases"][0].update(compatible_repairs=[]),
            lambda b: b["cases"][0].update(before_emissions=[1, 1]),
            lambda b: b["cases"][0].update(initial_state={"queue": [["request-next", 2]], "served": False}),
            lambda b: b["cases"][0].update(initial_state={"queue": [], "served": True}),
            lambda b: b["cases"][0].update(initial_state={"queue": [], "served": 0}),
            lambda b: b["cases"][0].update(request_id=""),
            lambda b: b["cases"][0]["compatible_repairs"][0].update(emissions=[True, 1]),
            lambda b: b["cases"][0]["compatible_repairs"][0].update(emissions=[-1, 1]),
            lambda b: b["cases"][0]["compatible_repairs"][0].update(emissions=[3, 1]),
            lambda b: b["cases"][0]["compatible_repairs"][0].update(emissions=[1, 1, 1]),
            lambda b: b["cases"].append(copy.deepcopy(b["cases"][0])),
            lambda b: b["cases"][0]["compatible_repairs"].append({"variant_id": "other", "emissions": [1, 1]}),
            lambda b: b["cases"][0]["compatible_repairs"].append({"variant_id": "variant-0", "emissions": [0, 0]}),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                bundle = copy.deepcopy(base)
                mutate(bundle)
                self.assert_invalid_input(encode_json(bundle))

    def test_json_duplicate_keys_numbers_and_bytes_are_strict(self) -> None:
        raw = encode_json(make_bundle([(1, 1)]))
        bad_inputs = [
            b'{"format":1,"format":2}',
            b'{"format":1,"for\\u006dat":2}',
            b'{"number":NaN}',
            b'{"number":Infinity}',
            b'{"number":1.5}',
            b'{"number":1e100000}',
            b'\xff',
            b'{"text":"\\ud800"}',
            b'[' * 40 + b']' * 40,
        ]
        for malformed in bad_inputs:
            with self.subTest(raw=malformed[:50]):
                self.assert_invalid_input(malformed)
        with self.assertRaises(C09Error):
            evaluate_bytes(bytearray(raw))
        report = evaluate_bytes(raw)
        report_raw = encode_json(report)
        repeated = report_raw.replace(b'"status": "COMPLETED"', b'"status": "COMPLETED", "status": "COMPLETED"')
        self.assertNotEqual(repeated, report_raw)
        with self.assertRaises(C09Error) as caught:
            verify_bytes(raw, repeated)
        self.assertEqual(caught.exception.kind, "REPORT_REJECTED")

    def test_exact_integral_json_notation_retains_model_values(self) -> None:
        raw = json.dumps(make_bundle([(1, 2)]), separators=(",", ":")).encode()
        changed = raw.replace(b'"emissions":[1,2]', b'"emissions":[1.0,2e0]')
        self.assertNotEqual(changed, raw)
        report = evaluate_bytes(changed)
        self.assertEqual(report["cases"][0]["claims"], oracle([(1, 2)]))
        self.assertEqual(verify_bytes(changed, encode_json(report))["status"], "VERIFIED")

    def test_resource_limits_remain_processing_outcomes(self) -> None:
        bundle = make_bundle([(1, 1)])
        for index in range(32):
            case = copy.deepcopy(bundle["cases"][0])
            case["case_id"] = f"additional-{index}"
            bundle["cases"].append(case)
        self.assert_invalid_input(encode_json(bundle))
        with self.assertRaises(C09Error) as caught:
            evaluate_bytes(b" " * (1024 * 1024 + 1))
        self.assertEqual(caught.exception.kind, "INPUT_UNSUPPORTED")

    def test_malformed_report_shapes_are_rejected(self) -> None:
        raw = encode_json(make_bundle([(1, 1)]))
        for malformed in (b"null", b"[]", b"false", b"1", b"{", b"\xff"):
            with self.subTest(report=malformed):
                with self.assertRaises(C09Error) as caught:
                    verify_bytes(raw, malformed)
                self.assertEqual(caught.exception.kind, "REPORT_REJECTED")
        original = evaluate_bytes(raw)
        changed = copy.deepcopy(original)
        changed["extra"] = True
        self.assert_rejected_report(raw, changed)
        for key in ("claims", "variants"):
            changed = copy.deepcopy(original)
            changed["cases"][0][key] = None
            self.assert_rejected_report(raw, changed)

    def test_cli_success_error_help_and_usage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            report_path = Path(directory) / "report.json"
            input_path.write_bytes(encode_json(make_bundle([(1, 1)])))
            evaluated = command("evaluate_paradox_c09_v0.py", "--input", str(input_path))
            self.assertEqual(evaluated.returncode, 0, evaluated.stderr)
            self.assertEqual(evaluated.stderr, b"")
            report_path.write_bytes(evaluated.stdout)
            checked = command("check_paradox_c09_result_v0.py", "--input", str(input_path), "--report", str(report_path))
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertEqual(checked.stderr, b"")
            self.assertEqual(json.loads(checked.stdout)["status"], "VERIFIED")
            report_path.write_bytes(b"{}")
            rejected = command("check_paradox_c09_result_v0.py", "--input", str(input_path), "--report", str(report_path))
            self.assertEqual(rejected.returncode, 1)
            self.assertEqual(rejected.stdout, b"")
            self.assertEqual(json.loads(rejected.stderr)["error"], "REPORT_REJECTED")
            input_path.write_bytes(b"{}")
            invalid = command("evaluate_paradox_c09_v0.py", "--input", str(input_path))
            self.assertEqual(invalid.returncode, 1)
            self.assertEqual(invalid.stdout, b"")
            self.assertEqual(json.loads(invalid.stderr)["error"], "INPUT_INVALID")
            for script in ("evaluate_paradox_c09_v0.py", "check_paradox_c09_result_v0.py"):
                with self.subTest(script=script):
                    self.assertEqual(command(script, "--help").returncode, 0)
                    self.assertEqual(command(script).returncode, 2)

    def test_checker_runs_with_evaluator_and_reference_absent(self) -> None:
        raw = encode_json(make_bundle([(0, 0), (2, 2)]))
        report_raw = encode_json(evaluate_bytes(raw))
        with tempfile.TemporaryDirectory() as directory:
            isolated = Path(directory)
            tool_directory = isolated / "tools"
            tool_directory.mkdir()
            for package in ("paradox_c09_v0", "paradox_cyclic_v0"):
                shutil.copytree(
                    ROOT / "tools" / package,
                    tool_directory / package,
                    ignore=shutil.ignore_patterns("evaluator.py", "__pycache__"),
                )
            shutil.copy2(ROOT / "tools" / "check_paradox_c09_result_v0.py", tool_directory)
            (isolated / "input.json").write_bytes(raw)
            (isolated / "report.json").write_bytes(report_raw)
            completed = command(
                "check_paradox_c09_result_v0.py", "--input", "input.json", "--report", "report.json", root=isolated,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(json.loads(completed.stdout)["status"], "VERIFIED")

    def test_regression_is_registered_once_in_both_suites(self) -> None:
        required = "tests/test_paradox_c09_evaluator_v0.py"
        for manifest in ("ci/tools-tests.list", "ci/pytest-tests.list"):
            entries = [line.split("#", 1)[0].strip() for line in (ROOT / manifest).read_text().splitlines()]
            self.assertEqual(entries.count(required), 1, manifest)


if __name__ == "__main__":
    unittest.main()
