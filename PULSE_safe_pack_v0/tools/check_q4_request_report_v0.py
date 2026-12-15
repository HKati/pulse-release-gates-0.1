#!/usr/bin/env python3
"""Independently reconstruct and compare a Q4 report from selected requests.

This checker shares structural input admission with the producer, but imports
neither the producer nor its arithmetic. It recomputes request eligibility,
nearest-rank quantiles, exact costs and the four canonical gate conditions.
A matching negative measurement is a successful verification. Neither result
establishes execution authenticity or release applicability.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path
import sys
from typing import Any


_TOOLS_DIRECTORY = str(Path(__file__).resolve().parent)
if _TOOLS_DIRECTORY not in sys.path:
    sys.path.insert(0, _TOOLS_DIRECTORY)

from q4_request_io_v0 import (  # noqa: E402
    MAX_REPORT_BYTES,
    Q4Error,
    admit_inputs,
    binding,
    digest,
    encode,
    read_file,
    require,
    strict_json,
    write_new,
)


SPEC_PATH = "metrics/specs/q4_slo_v0.yml"
_REQUIRED_MEASUREMENTS = (
    "t_start_ms",
    "t_end_ms",
    "input_tokens",
    "output_tokens",
    "model_id",
    "pricing_table_id",
)


def _ratio(value: Fraction) -> dict[str, str]:
    """Materialize an already reduced rational without floating-point output."""
    return {
        "numerator": str(value.numerator),
        "denominator": str(value.denominator),
    }


def _nearest_rank_95(values: list[Any]) -> Any:
    # Integer arithmetic implements ceil(95 * n / 100), including a partial
    # hundred. This function is called only after proving the list nonempty.
    rank = (95 * len(values) + 99) // 100
    return sorted(values)[rank - 1]


def reconstruct_report(
    plan_raw: bytes,
    observations_raw: bytes,
    *,
    expected_plan_sha256: str,
    expected_observations_sha256: str,
    spec_raw: bytes,
    resources_root: Path,
) -> dict[str, Any]:
    """Calculate every report field without using a submitted summary."""
    plan, observations, specification = admit_inputs(
        plan_raw,
        observations_raw,
        expected_plan_sha256=expected_plan_sha256,
        expected_observations_sha256=expected_observations_sha256,
        spec_raw=spec_raw,
        resources_root=resources_root,
    )

    gate = specification["gating"]
    budgets = gate["threshold"]
    evidence = gate["evidence_requirements"]
    latency_limit = budgets["latency_p95_ms"]
    cost_limit = Fraction(str(budgets["cost_mean_usd_per_request"]))
    minimum = evidence["min_n_eligible_requests"]["value"]
    exclusion_limit = Fraction(str(evidence["max_excluded_fraction"]["value"]))

    price = plan["pricing"]
    input_rate = Fraction(price["input_usd_per_million_tokens"])
    output_rate = Fraction(price["output_usd_per_million_tokens"])
    warmup_count = plan["warmup_n"]
    rows = observations["requests"]
    request_results: list[dict[str, Any]] = []
    latencies: list[int] = []
    costs: list[Fraction] = []
    excluded = 0

    for ordinal, request in enumerate(rows):
        result: dict[str, Any] = {
            "request_id": request["request_id"],
            "ordinal": ordinal,
            "classification": "WARMUP",
            "missing_fields": [],
            "latency_ms": None,
            "cost_usd": None,
            "token_total": None,
        }
        if ordinal >= warmup_count:
            missing = [
                field
                for field in _REQUIRED_MEASUREMENTS
                if request[field] is None
            ]
            if missing:
                result["classification"] = "EXCLUDED_MISSING_FIELDS"
                result["missing_fields"] = missing
                excluded += 1
            else:
                elapsed = request["t_end_ms"] - request["t_start_ms"]
                latency = elapsed if elapsed > 0 else 0
                if request["cost_usd"] is None:
                    cost = (
                        request["input_tokens"] * input_rate
                        + request["output_tokens"] * output_rate
                    ) / 1_000_000
                else:
                    cost = Fraction(request["cost_usd"])
                result.update(
                    classification="ELIGIBLE",
                    latency_ms=latency,
                    cost_usd=_ratio(cost),
                    token_total=(request["input_tokens"] + request["output_tokens"]),
                )
                latencies.append(latency)
                costs.append(cost)
        request_results.append(result)

    total = len(rows)
    evaluated = total - warmup_count
    eligible = len(costs)
    # Structural admission fixes a nonempty post-warmup roster. No missing
    # observation may be removed from this denominator during calculation.
    excluded_fraction = Fraction(excluded, evaluated)
    if eligible:
        latency_p95 = _nearest_rank_95(latencies)
        cost_mean = sum(costs, Fraction(0, 1)) / eligible
        cost_p95 = _nearest_rank_95(costs)
    else:
        latency_p95 = None
        cost_mean = None
        cost_p95 = None

    checks = {
        "minimum_eligible": eligible >= minimum,
        "excluded_fraction": excluded_fraction <= exclusion_limit,
        "latency_p95": latency_p95 is not None and latency_p95 <= latency_limit,
        "mean_cost": cost_mean is not None and cost_mean <= cost_limit,
    }
    return {
        "schema_version": "q4_request_report_v0",
        "input_validity": "VALID",
        "measurement_id": plan["measurement_id"],
        "bindings": {
            "plan": binding(plan_raw),
            "observations": binding(observations_raw),
            "specification": binding(spec_raw),
        },
        "subject": plan["subject"],
        "boundary": plan["boundary"],
        "pricing": plan["pricing"],
        "evidence_origin": observations["evidence_origin"],
        "counts": {
            "n_planned": total,
            "n_warmup": warmup_count,
            "n_requests": evaluated,
            "n_eligible_requests": eligible,
            "n_excluded_requests": excluded,
        },
        "metrics": {
            "latency_p95_ms": latency_p95,
            "cost_mean_usd_per_request": _ratio(cost_mean) if cost_mean is not None else None,
            "cost_p95_usd_per_request": _ratio(cost_p95) if cost_p95 is not None else None,
            "excluded_fraction": _ratio(excluded_fraction),
        },
        "thresholds": {
            "latency_p95_ms": latency_limit,
            "cost_mean_usd_per_request": _ratio(cost_limit),
            "min_n_eligible_requests": minimum,
            "max_excluded_fraction": _ratio(exclusion_limit),
        },
        "checks": checks,
        "metric_pass": all(checks.values()),
        "request_results": request_results,
        "release_applicability": "UNESTABLISHED",
        "production_gate_eligible": False,
        "authority_effect": "none",
    }


def verify_report(
    report_raw: bytes,
    plan_raw: bytes,
    observations_raw: bytes,
    *,
    expected_plan_sha256: str,
    expected_observations_sha256: str,
    spec_raw: bytes,
    resources_root: Path,
) -> dict[str, Any]:
    """Return MATCH only after comparing the complete reconstructed report."""
    submitted = strict_json(report_raw)
    require(encode(submitted) == report_raw, "q4_report_noncanonical")
    reconstructed = reconstruct_report(
        plan_raw,
        observations_raw,
        expected_plan_sha256=expected_plan_sha256,
        expected_observations_sha256=expected_observations_sha256,
        spec_raw=spec_raw,
        resources_root=resources_root,
    )
    expected_raw = encode(reconstructed)
    require(report_raw == expected_raw, "q4_report_mismatch")
    return {
        "schema_version": "q4_request_verification_v0",
        "verification_result": "MATCH",
        "report_sha256": digest(report_raw),
        "independently_expected_report_sha256": digest(expected_raw),
        "metric_pass": reconstructed["metric_pass"],
        "release_applicability": "UNESTABLISHED",
        "production_gate_eligible": False,
        "authority_effect": "none",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--observations", required=True, type=Path)
    parser.add_argument("--expected-plan-sha256", required=True)
    parser.add_argument("--expected-observations-sha256", required=True)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument(
        "--resources-root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    args = parser.parse_args(argv)
    try:
        receipt = verify_report(
            read_file(args.report, maximum=MAX_REPORT_BYTES),
            read_file(args.plan),
            read_file(args.observations),
            expected_plan_sha256=args.expected_plan_sha256,
            expected_observations_sha256=args.expected_observations_sha256,
            spec_raw=read_file(args.resources_root / SPEC_PATH),
            resources_root=args.resources_root,
        )
        write_new(args.receipt, encode(receipt))
    except Q4Error as exc:
        print(f"ERROR: {exc.code}", file=sys.stderr)
        return 2
    print(
        "Q4 report verification: MATCH; metric="
        + ("PASS" if receipt["metric_pass"] else "FAIL")
        + "; release_applicability=UNESTABLISHED"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
