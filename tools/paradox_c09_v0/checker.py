"""Check C09 trace coverage and conclusions against the admitted input.

This module verifies every event using the declared generation rule and
derives the claims from that rule. It has no dependency on the evaluator.
"""

from __future__ import annotations

from typing import Any

from .contract import (
    C09Error,
    E,
    R,
    U,
    QUESTIONS,
    REPORT_FORMAT,
    SEMANTICS,
    VERIFY_FORMAT,
    admit_bundle,
    digest,
    encode_json,
    parse_json_bytes,
)


def _reject(code: str) -> None:
    raise C09Error(code, kind="REPORT_REJECTED")


def _keys(value: Any, keys: set[str], code: str) -> None:
    if type(value) is not dict or set(value) != keys:
        _reject(code)


def _same(actual: Any, expected: Any, code: str) -> None:
    # Deterministic JSON distinguishes False from 0 and True from 1. Parsed
    # integral decimal forms retain the shared parser's exact integer meaning.
    if encode_json(actual) != encode_json(expected):
        _reject(code)


def _inventory(
    value: Any,
    identity_key: str,
    expected_ids: set[str],
    keys: set[str],
    code: str,
) -> dict[str, dict[str, Any]]:
    if type(value) is not list or len(value) != len(expected_ids):
        _reject(code)
    rows = {}
    for row in value:
        _keys(row, keys, code)
        identity = row[identity_key]
        if type(identity) is not str or identity not in expected_ids or identity in rows:
            _reject(code)
        rows[identity] = row
    return rows


def _check_trace(
    events: Any,
    case: dict[str, Any],
    variant: dict[str, Any],
    route_id: str,
    count: int,
) -> None:
    expected_length = 2 + count
    if count > 0:
        expected_length += 2
    if count == 2:
        expected_length += 1
    if type(events) is not list or len(events) != expected_length:
        _reject("TRACE_LENGTH")

    request = case["request_id"]
    _same(
        events[0],
        {
            "kind": "present",
            "subject_id": case["subject_id"],
            "request_id": request,
            "repair_id": case["repair_id"],
            "variant_id": variant["variant_id"],
            "route_id": route_id,
        },
        "PRESENT_BINDING",
    )

    cursor = 1
    for occurrence in range(1, count + 1):
        _same(
            events[cursor],
            {"kind": "emit", "task": [request, occurrence]},
            "EMISSION_EVENT",
        )
        cursor += 1

    served = False
    if count > 0:
        _same(
            events[cursor],
            {"kind": "complete", "task": [request, 1]},
            "COMPLETION_EVENT",
        )
        _same(
            events[cursor + 1],
            {"kind": "effect", "request_id": request, "from": False, "to": True},
            "USEFUL_EFFECT",
        )
        served = True
        cursor += 2

    queue = []
    if count == 2:
        _same(
            events[cursor],
            {"kind": "retain", "task": [request, 2]},
            "RETAIN_EVENT",
        )
        queue.append([request, 2])
        cursor += 1

    _same(
        events[cursor],
        {"kind": "terminal", "request_id": request, "served": served, "queue": queue},
        "TERMINAL_EVENT",
    )


def _check_case(case: dict[str, Any], submitted: dict[str, Any]) -> None:
    variants = _inventory(
        submitted["variants"],
        "variant_id",
        {variant["variant_id"] for variant in case["compatible_repairs"]},
        {"variant_id", "routes"},
        "VARIANT_COVERAGE",
    )
    truths = []
    for variant in case["compatible_repairs"]:
        routes = _inventory(
            variants[variant["variant_id"]]["routes"],
            "route_id",
            set(case["routes"]),
            {"route_id", "events"},
            "ROUTE_COVERAGE",
        )
        left, right = variant["emissions"]
        for route_id, count in zip(case["routes"], (left, right)):
            _check_trace(routes[route_id]["events"], case, variant, route_id, count)

        removed = left < 2 and right < 2
        possible = left > 0 or right > 0
        every = left > 0 and right > 0
        truths.append((removed, possible, every, removed and possible, removed and every))

    _keys(submitted["claims"], set(QUESTIONS), "CLAIM_KEYS")
    for position, question in enumerate(QUESTIONS):
        values = {row[position] for row in truths}
        expected = U
        if values == {True}:
            expected = E
        elif values == {False}:
            expected = R
        _same(submitted["claims"][question], expected, "CLAIM_MISMATCH")


def verify_bytes(input_raw: bytes, report_raw: bytes) -> dict[str, Any]:
    """Verify one report, accepting reordered coverage rows and JSON keys."""
    bundle = admit_bundle(input_raw)
    try:
        report = parse_json_bytes(report_raw)
    except C09Error as error:
        raise C09Error(error.code, kind="REPORT_REJECTED") from error

    header = {
        "format": REPORT_FORMAT,
        "status": "COMPLETED",
        "semantics": SEMANTICS,
        "input_sha256": digest(input_raw),
        "source_baseline": bundle["source_baseline"],
        "authority_effect": "none",
        "production_gate_eligible": False,
    }
    _keys(report, set(header) | {"cases"}, "REPORT_KEYS")
    for key, expected in header.items():
        _same(report[key], expected, "REPORT_BINDING_OR_STATUS")

    cases = _inventory(
        report["cases"],
        "case_id",
        {case["case_id"] for case in bundle["cases"]},
        {"case_id", "claims", "variants"},
        "CASE_COVERAGE",
    )
    for case in bundle["cases"]:
        _check_case(case, cases[case["case_id"]])

    return {
        "format": VERIFY_FORMAT,
        "status": "VERIFIED",
        "semantics": SEMANTICS,
        "input_sha256": digest(input_raw),
        "report_sha256": digest(report_raw),
        "source_baseline": bundle["source_baseline"],
        "case_count": len(bundle["cases"]),
        "authority_effect": "none",
        "production_gate_eligible": False,
    }
