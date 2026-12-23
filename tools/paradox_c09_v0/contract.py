"""Admission for the finite two-route C09 research model."""

from __future__ import annotations

import re
from typing import Any

from tools.paradox_cyclic_v0 import contract as shared

E = shared.E
R = shared.R
U = shared.U
QUESTIONS = (
    "failure_removed", "useful_possible", "useful_every_route",
    "c09_joint", "full_service",
)
SEMANTICS = "PD-C09-TWO-ROUTE-v0"
INPUT_FORMAT = "PULSEMECH-PARADOX-C09-CASES-v0"
REPORT_FORMAT = "PULSEMECH-PARADOX-C09-EVALUATION-v0"
VERIFY_FORMAT = "PULSEMECH-PARADOX-C09-VERIFICATION-v0"
MAX_INPUT_BYTES = 1024 * 1024
MAX_CASES = 32
_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
_BASELINE = re.compile(r"[a-f0-9]{40}")
digest = shared.digest
encode_json = shared.encode_json


class C09Error(ValueError):
    """Processing failure, separate from a model judgment."""

    def __init__(self, code: str, kind: str = "INPUT_INVALID") -> None:
        self.code = code
        self.kind = kind
        super().__init__(f"{kind}:{code}")


def parse_json_bytes(raw: bytes) -> Any:
    try:
        return shared.parse_json_bytes(raw)
    except shared.CyclicError as error:
        raise C09Error(error.code, error.kind) from error


def read_bytes(path: str) -> bytes:
    try:
        return shared.read_bytes(path)
    except shared.CyclicError as error:
        raise C09Error(error.code, error.kind) from error


def _keys(value: Any, expected: set[str], code: str) -> None:
    if type(value) is not dict or set(value) != expected:
        raise C09Error(code)


def _identifier(value: Any, code: str) -> None:
    if type(value) is not str or _IDENTIFIER.fullmatch(value) is None:
        raise C09Error(code)


def _array(value: Any, minimum: int, maximum: int, code: str) -> None:
    if type(value) is not list or len(value) < minimum:
        raise C09Error(code)
    if len(value) > maximum:
        raise C09Error(code + "_LIMIT", "INPUT_UNSUPPORTED")


def _emissions(value: Any) -> None:
    _array(value, 2, 2, "EMISSIONS")
    if any(type(number) is not int or number not in (0, 1, 2) for number in value):
        raise C09Error("EMISSION_COUNT")


def _case(case: Any) -> None:
    _keys(case, {
        "case_id", "subject_id", "request_id", "repair_id", "routes",
        "before_emissions", "initial_state", "compatible_repairs",
    }, "CASE_KEYS")
    for field in ("case_id", "subject_id", "request_id", "repair_id"):
        _identifier(case[field], field.upper())
    _array(case["routes"], 2, 2, "ROUTES")
    for route in case["routes"]:
        _identifier(route, "ROUTE_ID")
    if len(set(case["routes"])) != 2:
        raise C09Error("DUPLICATE_ROUTE")
    _emissions(case["before_emissions"])
    if case["before_emissions"] != [2, 2]:
        raise C09Error("BEFORE_RULE_UNSUPPORTED", "INPUT_UNSUPPORTED")
    initial = case["initial_state"]
    _keys(initial, {"queue", "served"}, "INITIAL_STATE_KEYS")
    if type(initial["queue"]) is not list or initial["queue"] or initial["served"] is not False:
        raise C09Error("INITIAL_STATE")
    alternatives = case["compatible_repairs"]
    _array(alternatives, 1, 9, "COMPATIBLE_REPAIRS")
    identities: set[str] = set()
    rules: set[tuple[int, int]] = set()
    for variant in alternatives:
        _keys(variant, {"variant_id", "emissions"}, "VARIANT_KEYS")
        identity = variant["variant_id"]
        _identifier(identity, "VARIANT_ID")
        _emissions(variant["emissions"])
        pair = tuple(variant["emissions"])
        if identity in identities:
            raise C09Error("DUPLICATE_VARIANT_ID")
        if pair in rules:
            raise C09Error("DUPLICATE_VARIANT_RULE")
        identities.add(identity)
        rules.add(pair)


def admit_bundle(raw: bytes) -> dict[str, Any]:
    """Admit a nonempty closed set of possible rules for each named repair."""
    if type(raw) is not bytes:
        raise C09Error("IMMUTABLE_BYTES_REQUIRED")
    if len(raw) > MAX_INPUT_BYTES:
        raise C09Error("INPUT_BYTE_LIMIT", "INPUT_UNSUPPORTED")
    bundle = parse_json_bytes(raw)
    _keys(bundle, {
        "format", "semantics", "source_baseline", "authority_effect",
        "production_gate_eligible", "cases",
    }, "INPUT_KEYS")
    if bundle["format"] != INPUT_FORMAT:
        raise C09Error("INPUT_FORMAT")
    if bundle["semantics"] != SEMANTICS:
        raise C09Error("SEMANTICS_UNSUPPORTED", "INPUT_UNSUPPORTED")
    baseline = bundle["source_baseline"]
    if type(baseline) is not str or _BASELINE.fullmatch(baseline) is None:
        raise C09Error("SOURCE_BASELINE")
    if bundle["authority_effect"] != "none" or bundle["production_gate_eligible"] is not False:
        raise C09Error("INPUT_AUTHORITY")
    _array(bundle["cases"], 1, MAX_CASES, "CASES")
    seen: set[str] = set()
    for case in bundle["cases"]:
        _case(case)
        if case["case_id"] in seen:
            raise C09Error("DUPLICATE_CASE_ID")
        seen.add(case["case_id"])
    return bundle
