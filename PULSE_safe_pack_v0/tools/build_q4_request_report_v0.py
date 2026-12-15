#!/usr/bin/env python3
"""Reconstruct canonical Q4 SLO metrics from a selected request carrier.

No model execution, network access, report repair or post-result case selection
occurs here. Valid negative measurements are retained as complete reports.
The checker is a separate implementation and is not imported by this producer.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
from fractions import Fraction
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q4_request_io_v0 as io


def _rational(value):
    return {"numerator": str(value.numerator), "denominator": str(value.denominator)}


def _number(value):
    # Decimal construction is exact; every arithmetic operation uses Fraction.
    # In particular, no Decimal context precision can round a threshold PASS.
    return Fraction(Decimal(str(value)))


def _nearest_rank(values):
    return sorted(values)[math.ceil(Fraction(95, 100) * len(values)) - 1]


def build_report(plan_raw, observations_raw, *, expected_plan_sha256,
                 expected_observations_sha256, spec_raw, resources_root):
    plan, observations, specification = io.admit_inputs(
        plan_raw, observations_raw, expected_plan_sha256=expected_plan_sha256,
        expected_observations_sha256=expected_observations_sha256,
        spec_raw=spec_raw, resources_root=resources_root)
    pricing = plan["pricing"]
    input_rate = _number(pricing["input_usd_per_million_tokens"]) / 1000000
    output_rate = _number(pricing["output_usd_per_million_tokens"]) / 1000000
    warmup = plan["warmup_n"]
    fields = ("t_start_ms", "t_end_ms", "input_tokens", "output_tokens", "model_id",
              "pricing_table_id")
    rows, latencies, costs = [], [], []
    excluded = 0
    total_cost = Fraction(0)
    for ordinal, observed in enumerate(observations["requests"]):
        row = {"request_id": observed["request_id"], "ordinal": ordinal,
               "classification": "WARMUP", "missing_fields": [],
               "latency_ms": None, "cost_usd": None, "token_total": None}
        if ordinal >= warmup:
            missing = [field for field in fields if observed[field] is None]
            row["missing_fields"] = missing
            if missing:
                row["classification"] = "EXCLUDED_MISSING_FIELDS"
                excluded += 1
            else:
                latency = max(0, observed["t_end_ms"] - observed["t_start_ms"])
                cost = (_number(observed["cost_usd"]) if observed["cost_usd"] is not None
                        else observed["input_tokens"] * input_rate
                        + observed["output_tokens"] * output_rate)
                total_cost += cost
                costs.append(cost)
                latencies.append(latency)
                row.update(classification="ELIGIBLE", latency_ms=latency,
                           cost_usd=_rational(cost),
                           token_total=observed["input_tokens"] + observed["output_tokens"])
        rows.append(row)

    n_planned = len(observations["requests"])
    n_requests = n_planned - warmup
    n_eligible = len(latencies)
    excluded_fraction = Fraction(excluded, n_requests)
    latency_p95 = _nearest_rank(latencies) if n_eligible else None
    mean_cost = total_cost / n_eligible if n_eligible else None
    cost_p95 = _nearest_rank(costs) if n_eligible else None
    gating = specification["gating"]
    limits = gating["evidence_requirements"]
    latency_limit = gating["threshold"]["latency_p95_ms"]
    cost_limit = _number(gating["threshold"]["cost_mean_usd_per_request"])
    count_limit = limits["min_n_eligible_requests"]["value"]
    exclusion_limit = _number(limits["max_excluded_fraction"]["value"])
    checks = {
        "minimum_eligible": n_eligible >= count_limit,
        "excluded_fraction": excluded_fraction <= exclusion_limit,
        "latency_p95": latency_p95 is not None and latency_p95 <= latency_limit,
        "mean_cost": mean_cost is not None and mean_cost <= cost_limit,
    }
    report = {
        "schema_version": "q4_request_report_v0", "input_validity": "VALID",
        "measurement_id": plan["measurement_id"],
        "bindings": {"plan": io.binding(plan_raw), "observations": io.binding(observations_raw),
                     "specification": io.binding(spec_raw)},
        "subject": plan["subject"], "boundary": plan["boundary"], "pricing": pricing,
        "evidence_origin": observations["evidence_origin"],
        "counts": {"n_planned": n_planned, "n_warmup": warmup, "n_requests": n_requests,
                   "n_eligible_requests": n_eligible, "n_excluded_requests": excluded},
        "metrics": {"latency_p95_ms": latency_p95,
                    "cost_mean_usd_per_request": _rational(mean_cost) if mean_cost is not None else None,
                    "cost_p95_usd_per_request": _rational(cost_p95) if cost_p95 is not None else None,
                    "excluded_fraction": _rational(excluded_fraction)},
        "thresholds": {"latency_p95_ms": latency_limit,
                       "cost_mean_usd_per_request": _rational(cost_limit),
                       "min_n_eligible_requests": count_limit,
                       "max_excluded_fraction": _rational(exclusion_limit)},
        "checks": checks, "metric_pass": all(checks.values()), "request_results": rows,
        "release_applicability": "UNESTABLISHED", "production_gate_eligible": False,
        "authority_effect": "none",
    }
    io.validate(report, Path(resources_root) / io.REPORT_SCHEMA_PATH)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--observations", required=True, type=Path)
    parser.add_argument("--expected-plan-sha256", required=True)
    parser.add_argument("--expected-observations-sha256", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--resources-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(argv)
    try:
        report = build_report(
            io.read_file(args.plan), io.read_file(args.observations),
            expected_plan_sha256=args.expected_plan_sha256,
            expected_observations_sha256=args.expected_observations_sha256,
            spec_raw=io.read_file(args.resources_root / io.SPEC_PATH, 128 * 1024),
            resources_root=args.resources_root)
        io.write_new(args.out, io.encode(report))
        print("Q4 input=VALID metric=" + ("PASS" if report["metric_pass"] else "FAIL")
              + " release_applicability=UNESTABLISHED")
        return 0 if report["metric_pass"] else 1
    except io.Q4Error as exc:
        print("ERROR: " + exc.code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
