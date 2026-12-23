"""Generate complete modeled traces and scoped C09 judgments."""

from __future__ import annotations

from typing import Any

from .contract import E, R, U, QUESTIONS, REPORT_FORMAT, SEMANTICS, admit_bundle, digest


def _route(case: dict[str, Any], variant: dict[str, Any], index: int) -> dict[str, Any]:
    request = case["request_id"]
    count = variant["emissions"][index]
    route_id = case["routes"][index]
    events: list[dict[str, Any]] = [{
        "kind": "present", "subject_id": case["subject_id"],
        "request_id": request, "repair_id": case["repair_id"],
        "variant_id": variant["variant_id"], "route_id": route_id,
    }]
    pending = []
    for occurrence in range(1, count + 1):
        task = [request, occurrence]
        pending.append(task)
        events.append({"kind": "emit", "task": task})
    served = False
    if pending:
        first = pending.pop(0)
        events.append({"kind": "complete", "task": first})
        events.append({"kind": "effect", "request_id": request, "from": served, "to": True})
        served = True
    for extra in pending:
        events.append({"kind": "retain", "task": extra})
    events.append({
        "kind": "terminal", "request_id": request,
        "served": served, "queue": pending,
    })
    return {"route_id": route_id, "events": events}


def _variant(case: dict[str, Any], variant: dict[str, Any]) -> tuple[dict[str, Any], dict[str, bool]]:
    routes = [_route(case, variant, index) for index in range(2)]
    request = case["request_id"]
    fault = {"kind": "emit", "task": [request, 2]}
    effect = {"kind": "effect", "request_id": request, "from": False, "to": True}
    completion = {"kind": "complete", "task": [request, 1]}
    removed = all(fault not in route["events"] for route in routes)
    useful = [
        route["events"].count(effect) == 1
        and route["events"].count(completion) == 1
        for route in routes
    ]
    values = {
        "failure_removed": removed,
        "useful_possible": any(useful),
        "useful_every_route": all(useful),
        "c09_joint": removed and any(useful),
        "full_service": removed and all(useful),
    }
    return {"variant_id": variant["variant_id"], "routes": routes}, values


def evaluate_bytes(input_raw: bytes) -> dict[str, Any]:
    """Evaluate every compatible repair before aggregating knowledge."""
    bundle = admit_bundle(input_raw)
    results = []
    for case in bundle["cases"]:
        variants = []
        values = []
        for variant in case["compatible_repairs"]:
            proof, truths = _variant(case, variant)
            variants.append(proof)
            values.append(truths)
        claims = {}
        for question in QUESTIONS:
            outcomes = {value[question] for value in values}
            if outcomes == {True}:
                claims[question] = E
            elif outcomes == {False}:
                claims[question] = R
            else:
                claims[question] = U
        results.append({"case_id": case["case_id"], "claims": claims, "variants": variants})
    return {
        "format": REPORT_FORMAT, "status": "COMPLETED", "semantics": SEMANTICS,
        "input_sha256": digest(input_raw), "source_baseline": bundle["source_baseline"],
        "authority_effect": "none", "production_gate_eligible": False, "cases": results,
    }
