#!/usr/bin/env python3
"""Golden-path and fail-closed regression coverage for canonical Q4 SLO v0."""

from __future__ import annotations   

import copy
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

import pytest
from jsonschema import Draft202012Validator, FormatChecker


JsonMutator = Callable[[dict[str, Any]], None]


def _find_repo_root() -> Path:
    starts: list[Path] = []

    try:
        starts.append(Path(__file__).resolve().parent)
    except NameError:
        pass

    starts.append(Path.cwd().resolve())

    seen: set[Path] = set()

    for start in starts:
        for candidate in (start, *start.parents):
            if candidate in seen:
                continue

            seen.add(candidate)

            required = (
                candidate
                / "PULSE_safe_pack_v0"
                / "tools"
                / "build_q4_slo_reference_summary.py",
                candidate
                / "schemas"
                / "metrics"
                / "q4_slo_summary_v0.schema.json",
                candidate
                / "metrics"
                / "specs"
                / "q4_slo_v0.yml",
                candidate
                / "examples"
                / "q4_slo_input_manifest.json",
                candidate
                / "examples"
                / "q4_slo_stats.pass_v0.json",
                candidate
                / "examples"
                / "q4_slo_summary.example.json",
            )

            if all(path.is_file() for path in required):
                return candidate

    raise RuntimeError(
        "Could not locate repository root containing the canonical Q4 artifacts"
    )


ROOT = _find_repo_root()

RUNNER = (
    ROOT
    / "PULSE_safe_pack_v0"
    / "tools"
    / "build_q4_slo_reference_summary.py"
)

SCHEMA = (
    ROOT
    / "schemas"
    / "metrics"
    / "q4_slo_summary_v0.schema.json"
)

SPEC = (
    ROOT
    / "metrics"
    / "specs"
    / "q4_slo_v0.yml"
)

MANIFEST = (
    ROOT
    / "examples"
    / "q4_slo_input_manifest.json"
)

STATS = (
    ROOT
    / "examples"
    / "q4_slo_stats.pass_v0.json"
)

EXAMPLE = (
    ROOT
    / "examples"
    / "q4_slo_summary.example.json"
)

SPEC_REL = "metrics/specs/q4_slo_v0.yml"
MANIFEST_REL = "examples/q4_slo_input_manifest.json"
STATS_REL = "examples/q4_slo_stats.pass_v0.json"

RUN_ID = "q4-ref-2026-04-03T20:00:00Z"
CREATED_UTC = "2026-04-03T20:00:00Z"
TOOL = "PULSE_q4_reference"
TOOL_VERSION = "0.1.0-dev"
GIT_SHA = "example-q4-ref"
NOTES = "Minimal example artefact for schema consumers and tests."


def _load_json(
    path: Path,
) -> dict[str, Any]:
    payload = json.loads(
        path.read_text(
            encoding="utf-8",
        )
    )

    assert isinstance(
        payload,
        dict,
    )

    return payload


def _write_json(
    path: Path,
    payload: dict[str, Any],
) -> None:
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(
            payload,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )


def _sha256(
    path: Path,
) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(65536),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def _relative(
    path: Path,
) -> str:
    return (
        path.resolve()
        .relative_to(
            ROOT.resolve()
        )
        .as_posix()
    )


def _pretty_json(
    payload: dict[str, Any],
) -> str:
    return json.dumps(
        payload,
        indent=2,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
    )


def _assert_schema_valid(
    payload: dict[str, Any],
) -> None:
    schema = _load_json(
        SCHEMA
    )

    Draft202012Validator.check_schema(
        schema
    )

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    errors = sorted(
        validator.iter_errors(
            payload
        ),
        key=lambda error: tuple(
            str(part)
            for part in error.absolute_path
        ),
    )

    if errors:
        rendered = "\n".join(
            (
                f"{'.'.join(str(part) for part in error.absolute_path) or '<root>'}: "
                f"{error.message}"
            )
            for error in errors
        )

        raise AssertionError(
            "Q4 summary failed schema validation:\n"
            + rendered
        )


def _run_runner(
    *,
    stats_arg: str,
    manifest_arg: str,
    spec_arg: str,
    out_path: Path,
    extra_args: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    command = [
        sys.executable,
        str(RUNNER),
        "--stats_json",
        stats_arg,
        "--out",
        str(out_path),
        "--input_manifest",
        manifest_arg,
        "--spec",
        spec_arg,
        "--run_id",
        RUN_ID,
        "--created_utc",
        CREATED_UTC,
        "--tool",
        TOOL,
        "--tool_version",
        TOOL_VERSION,
        "--git_sha",
        GIT_SHA,
        "--notes",
        NOTES,
    ]

    if extra_args:
        command.extend(
            extra_args
        )

    return subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def _run_checked_in_fixture() -> tuple[
    subprocess.CompletedProcess[str],
    dict[str, Any] | None,
]:
    with tempfile.TemporaryDirectory() as temp_dir:
        out_path = (
            Path(temp_dir)
            / "q4_slo_summary.json"
        )

        result = _run_runner(
            stats_arg=STATS_REL,
            manifest_arg=MANIFEST_REL,
            spec_arg=SPEC_REL,
            out_path=out_path,
        )

        summary = (
            _load_json(out_path)
            if out_path.is_file()
            else None
        )

        return result, summary


def _run_modified_fixture(
    *,
    mutate_stats: JsonMutator | None = None,
    mutate_manifest: JsonMutator | None = None,
    raw_stats: str | None = None,
    raw_spec: str | None = None,
) -> tuple[
    subprocess.CompletedProcess[str],
    dict[str, Any] | None,
]:
    scratch_root = (
        ROOT
        / "tests"
        / "out"
    )

    scratch_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory(
        prefix="q4-slo-",
        dir=scratch_root,
    ) as temp_dir:
        work = Path(
            temp_dir
        )

        stats_path = (
            work
            / "stats.json"
        )

        manifest_path = (
            work
            / "manifest.json"
        )

        out_path = (
            work
            / "summary.json"
        )

        if raw_stats is None:
            stats_payload = copy.deepcopy(
                _load_json(
                    STATS
                )
            )

            if mutate_stats is not None:
                mutate_stats(
                    stats_payload
                )

            _write_json(
                stats_path,
                stats_payload,
            )

        else:
            stats_payload = None

            stats_path.write_text(
                raw_stats,
                encoding="utf-8",
            )

        manifest_payload = copy.deepcopy(
            _load_json(
                MANIFEST
            )
        )

        manifest_payload[
            "source"
        ][
            "uri"
        ] = _relative(
            stats_path
        )

        manifest_payload[
            "hashes"
        ][
            "input_sha256"
        ] = _sha256(
            stats_path
        )

        if isinstance(
            stats_payload,
            dict,
        ):
            n_requests = stats_payload.get(
                "n_requests"
            )

            if (
                isinstance(
                    n_requests,
                    int,
                )
                and not isinstance(
                    n_requests,
                    bool,
                )
            ):
                manifest_payload[
                    "sampling"
                ][
                    "n"
                ] = n_requests

        if mutate_manifest is not None:
            mutate_manifest(
                manifest_payload
            )

        _write_json(
            manifest_path,
            manifest_payload,
        )

        spec_arg = SPEC_REL

        if raw_spec is not None:
            spec_path = (
                work
                / "q4_slo_v0.yml"
            )

            spec_path.write_text(
                raw_spec,
                encoding="utf-8",
            )

            spec_arg = _relative(
                spec_path
            )

        result = _run_runner(
            stats_arg=_relative(
                stats_path
            ),
            manifest_arg=_relative(
                manifest_path
            ),
            spec_arg=spec_arg,
            out_path=out_path,
        )

        summary = (
            _load_json(out_path)
            if out_path.is_file()
            else None
        )

        return result, summary


def test_checked_in_q4_summary_example_matches_schema(
) -> None:
    example = _load_json(
        EXAMPLE
    )

    _assert_schema_valid(
        example
    )

    assert (
        example["spec_id"]
        == "q4_slo_v0"
    )

    assert (
        example["spec_version"]
        == "0.1.0"
    )

    assert (
        example["pass"]
        is True
    )

    assert (
        example["pass_basis"]
        == (
            "latency_p95_and_cost_mean_"
            "with_evidence_quality"
        )
    )

    assert (
        example[
            "cost_mean_usd_per_request"
        ]
        == pytest.approx(
            0.004
        )
    )

    assert (
        example[
            "cost_mean_budget_usd_per_request"
        ]
        == pytest.approx(
            0.005
        )
    )

    assert (
        example[
            "n_eligible_requests"
        ]
        == 248
    )

    assert (
        example[
            "n_excluded_requests"
        ]
        == 2
    )

    assert (
        example[
            "excluded_fraction"
        ]
        == pytest.approx(
            0.008
        )
    )

    assert (
        example[
            "provenance"
        ][
            "spec_path"
        ]
        == SPEC_REL
    )

    assert (
        "min_requests"
        not in example
    )

    assert (
        "cost_p95_usd"
        not in example
    )

    assert (
        "cost_budget_usd"
        not in example
    )


def test_checked_in_manifest_binds_current_stats_fixture(
) -> None:
    manifest = _load_json(
        MANIFEST
    )

    assert (
        manifest[
            "source"
        ][
            "uri"
        ]
        == STATS_REL
    )

    assert (
        manifest[
            "hashes"
        ][
            "input_sha256"
        ]
        == _sha256(
            STATS
        )
    )

    assert (
        manifest[
            "budgets"
        ]
        == {
            "latency_p95_ms_max": 1500.0,
            "cost_mean_usd_per_request_max": 0.005,
            "min_eligible_requests": 200,
            "max_excluded_fraction": 0.02,
        }
    )


def test_runner_reproduces_checked_in_q4_summary_example(
) -> None:
    expected = _load_json(
        EXAMPLE
    )

    result, actual = (
        _run_checked_in_fixture()
    )

    assert (
        result.returncode
        == 0
    ), (
        "Runner returned non-zero exit code: "
        f"{result.returncode}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}\n"
    )

    assert actual is not None, (
        "Runner did not emit a Q4 summary artifact"
    )

    _assert_schema_valid(
        actual
    )

    assert actual == expected, (
        "Checked-in Q4 summary example drifted "
        "from current runner output.\n\n"
        f"EXPECTED:\n{_pretty_json(expected)}\n\n"
        f"ACTUAL:\n{_pretty_json(actual)}\n"
    )


def test_cost_p95_is_diagnostic_only(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats[
            "cost_p95_usd_per_request"
        ] = 999.0

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        == 0
    ), result.stderr

    assert (
        summary is not None
    )

    _assert_schema_valid(
        summary
    )

    assert (
        summary[
            "cost_p95_usd_per_request"
        ]
        == pytest.approx(
            999.0
        )
    )

    assert (
        summary[
            "cost_mean_usd_per_request"
        ]
        == pytest.approx(
            0.004
        )
    )

    assert (
        summary["cost_ok"]
        is True
    )

    assert (
        summary["pass"]
        is True
    )


def test_mean_cost_failure_is_not_replaced_by_low_p95_cost(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats[
            "cost_mean_usd_per_request"
        ] = 0.006

        stats[
            "cost_p95_usd_per_request"
        ] = 0.001

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        == 0
    ), result.stderr

    assert (
        summary is not None
    )

    _assert_schema_valid(
        summary
    )

    assert (
        summary[
            "cost_mean_usd_per_request"
        ]
        == pytest.approx(
            0.006
        )
    )

    assert (
        summary[
            "cost_p95_usd_per_request"
        ]
        == pytest.approx(
            0.001
        )
    )

    assert (
        summary["cost_ok"]
        is False
    )

    assert (
        summary["pass"]
        is False
    )


def test_insufficient_eligible_evidence_materializes_fail(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats[
            "n_requests"
        ] = 200

        stats[
            "n_eligible_requests"
        ] = 199

        stats[
            "n_excluded_requests"
        ] = 1

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        == 0
    ), result.stderr

    assert (
        summary is not None
    )

    _assert_schema_valid(
        summary
    )

    assert (
        summary[
            "insufficient_evidence"
        ]
        is True
    )

    assert (
        summary[
            "measurement_quality_ok"
        ]
        is True
    )

    assert (
        summary["pass"]
        is False
    )


def test_excessive_excluded_fraction_materializes_fail(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats[
            "n_requests"
        ] = 250

        stats[
            "n_eligible_requests"
        ] = 240

        stats[
            "n_excluded_requests"
        ] = 10

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        == 0
    ), result.stderr

    assert (
        summary is not None
    )

    _assert_schema_valid(
        summary
    )

    assert (
        summary[
            "excluded_fraction"
        ]
        == pytest.approx(
            0.04
        )
    )

    assert (
        summary[
            "measurement_quality_ok"
        ]
        is False
    )

    assert (
        summary[
            "insufficient_evidence"
        ]
        is False
    )

    assert (
        summary["pass"]
        is False
    )


def test_missing_mean_cost_fails_closed_without_output(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats.pop(
            "cost_mean_usd_per_request"
        )

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        "cost_mean_usd_per_request must be a number"
        in result.stderr
    )


def test_malformed_request_counts_fail_closed_without_output(
) -> None:
    def mutate(
        stats: dict[str, Any],
    ) -> None:
        stats[
            "n_requests"
        ] = 250

        stats[
            "n_eligible_requests"
        ] = 249

        stats[
            "n_excluded_requests"
        ] = 2

    result, summary = (
        _run_modified_fixture(
            mutate_stats=mutate,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        (
            "n_eligible_requests + "
            "n_excluded_requests must equal "
            "n_requests"
        )
        in result.stderr
    )


def test_manifest_budget_drift_fails_closed_without_output(
) -> None:
    def mutate(
        manifest: dict[str, Any],
    ) -> None:
        manifest[
            "budgets"
        ][
            "cost_mean_usd_per_request_max"
        ] = 0.006

    result, summary = (
        _run_modified_fixture(
            mutate_manifest=mutate,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        (
            "input-manifest mean-cost budget "
            "does not match the canonical "
            "Q4 specification"
        )
        in result.stderr
    )


def test_duplicate_stats_json_key_fails_closed_without_output(
) -> None:
    raw_stats = """{
  "spec_id": "q4_slo_input_v0",
  "spec_version": "0.2.0",
  "created_utc": "2026-04-03T20:00:00Z",
  "n_requests": 250,
  "n_requests": 251,
  "n_eligible_requests": 248,
  "n_excluded_requests": 2,
  "latency_ms_p95": 180.0,
  "cost_mean_usd_per_request": 0.004
}
"""

    result, summary = (
        _run_modified_fixture(
            raw_stats=raw_stats,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        "duplicate JSON key 'n_requests'"
        in result.stderr
    )


def test_nonfinite_stats_value_fails_closed_without_output(
) -> None:
    raw_stats = """{
  "spec_id": "q4_slo_input_v0",
  "spec_version": "0.2.0",
  "created_utc": "2026-04-03T20:00:00Z",
  "n_requests": 250,
  "n_eligible_requests": 248,
  "n_excluded_requests": 2,
  "latency_ms_p95": 180.0,
  "cost_mean_usd_per_request": NaN
}
"""

    result, summary = (
        _run_modified_fixture(
            raw_stats=raw_stats,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        "non-finite JSON constant not allowed"
        in result.stderr
    )


def test_duplicate_spec_yaml_key_fails_closed_without_output(
) -> None:
    raw_spec = """spec:
  id: q4_slo_v0
  version: "0.1.0"
  category: "Q"
  metric_id: "q4_slo"
  gate_signal: "q4_slo_ok"

gating:
  threshold:
    latency_p95_ms: 1500
    latency_p95_ms: 1400
    cost_mean_usd_per_request: 0.005
  evidence_requirements:
    min_n_eligible_requests:
      value: 200
    max_excluded_fraction:
      value: 0.02
"""

    result, summary = (
        _run_modified_fixture(
            raw_spec=raw_spec,
        )
    )

    assert (
        result.returncode
        != 0
    )

    assert (
        summary is None
    )

    assert (
        "duplicate YAML key 'latency_p95_ms'"
        in result.stderr
    )


def test_legacy_budget_flags_are_not_accepted(
) -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        out_path = (
            Path(temp_dir)
            / "q4_slo_summary.json"
        )

        result = _run_runner(
            stats_arg=STATS_REL,
            manifest_arg=MANIFEST_REL,
            spec_arg=SPEC_REL,
            out_path=out_path,
            extra_args=[
                "--latency_budget_ms",
                "250",
                "--cost_budget_usd",
                "0.01",
                "--min_requests",
                "100",
            ],
        )

        assert (
            result.returncode
            != 0
        )

        assert (
            not out_path.exists()
        )

        assert (
            "unrecognized arguments"
            in result.stderr
        )


if __name__ == "__main__":
    raise SystemExit(
        pytest.main(
            [
                "-q",
                __file__,
            ]
        )
    )


# Request-evidence tests below use authored synthetic observations only.
# They establish arithmetic and rejection behavior, never a measured model SLO.


@pytest.fixture(scope="module")
def q4_request_modules():
    import importlib

    tool_directory = str(ROOT / "PULSE_safe_pack_v0" / "tools")
    added_path = tool_directory not in sys.path
    if added_path:
        sys.path.insert(0, tool_directory)
    try:
        yield (
            importlib.import_module("q4_request_io_v0"),
            importlib.import_module("build_q4_request_report_v0"),
            importlib.import_module("check_q4_request_report_v0"),
        )
    finally:
        if added_path:
            sys.path.remove(tool_directory)


def _request_encode(value: Any) -> bytes:
    # Test-owned serialization, independent of both report implementations.
    return (
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                   allow_nan=False) + "\n"
    ).encode("utf-8")


def _request_digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _request_fixture(count: int = 200, warmup_n: int = 0):
    requests = [
        {
            "request_id": f"fixture-request-{i:04d}",
            "input_sha256": _request_digest(f"synthetic input {i}".encode()),
        }
        for i in range(count)
    ]
    plan = {
        "schema_version": "q4_request_plan_v0",
        "measurement_id": "q4-authored-regression-fixture",
        "subject": {
            "application_id": "synthetic-controlled-access",
            "model_id": "synthetic-fixture-model",
            "model_revision": "1" * 40,
            "source_sha256": "2" * 64,
            "runtime_sha256": "3" * 64,
        },
        "boundary": {
            "boundary_id": "synthetic-integer-ms-boundary",
            "description": "Authored test timestamps; no model was executed.",
            "timestamp_unit": "integer_ms",
        },
        "pricing": {
            "pricing_table_id": "synthetic-token-tariff-v1",
            "currency": "USD",
            "input_usd_per_million_tokens": "2",
            "output_usd_per_million_tokens": "3",
            "cost_basis": "Authored regression tariff, not a local execution price.",
        },
        "warmup_n": warmup_n,
        "requests": requests,
    }
    observations = {
        "schema_version": "q4_request_observations_v0",
        "measurement_id": plan["measurement_id"],
        "plan_sha256": _request_digest(_request_encode(plan)),
        "boundary_id": plan["boundary"]["boundary_id"],
        "evidence_origin": "synthetic_fixture",
        "requests": [
            {
                **request,
                "ordinal": i,
                "execution_id": f"synthetic-execution-{i:04d}",
                "terminal_status": "completed",
                "model_id": plan["subject"]["model_id"],
                "pricing_table_id": plan["pricing"]["pricing_table_id"],
                "t_start_ms": 1_700_000_000_000 + i * 2000,
                "t_end_ms": 1_700_000_001_000 + i * 2000,
                "input_tokens": 100,
                "output_tokens": 100,
                "cost_usd": None,
            }
            for i, request in enumerate(requests)
        ],
    }
    manifest = json.loads(MANIFEST.read_bytes())
    # The historical Q4 manifest has a legacy budgets extension. The canonical
    # dataset-manifest schema keeps thresholds in the metric specification.
    manifest.pop("budgets")
    manifest["dataset_id"] = plan["measurement_id"]
    manifest["time_range"] = {"from": "2023-11-14", "to": "2023-11-14"}
    manifest["source"]["uri"] = "synthetic/q4-request-observations.json"
    manifest["source"]["description"] = "Synthetic Q4 request arithmetic fixture"
    manifest["sampling"]["n"] = count
    manifest["sampling"]["notes"] = "Full authored request roster; no model executed."
    manifest["hashes"]["input_sha256"] = _request_digest(_request_encode(observations["requests"]))
    observations["dataset_manifest"] = manifest
    return plan, observations


def _request_arguments(plan, observations):
    plan_raw = _request_encode(plan)
    observations = copy.deepcopy(observations)
    observations["plan_sha256"] = _request_digest(plan_raw)
    # Rebind deliberate request mutations so those tests reach their intended
    # arithmetic/structural check, rather than only testing a stale manifest.
    observations["dataset_manifest"]["sampling"]["n"] = len(observations["requests"])
    observations["dataset_manifest"]["hashes"]["input_sha256"] = _request_digest(
        _request_encode(observations["requests"])
    )
    observations_raw = _request_encode(observations)
    arguments = {
        "expected_plan_sha256": _request_digest(plan_raw),
        "expected_observations_sha256": _request_digest(observations_raw),
        "spec_raw": SPEC.read_bytes(),
        "resources_root": ROOT,
    }
    return plan_raw, observations_raw, arguments


def _request_reports(modules, plan, observations):
    _, producer, checker = modules
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    produced = producer.build_report(plan_raw, observations_raw, **arguments)
    reconstructed = checker.reconstruct_report(plan_raw, observations_raw, **arguments)
    assert produced == reconstructed
    receipt = checker.verify_report(
        _request_encode(produced), plan_raw, observations_raw, **arguments
    )
    assert receipt["verification_result"] == "MATCH"
    assert receipt["metric_pass"] is produced["metric_pass"]
    assert receipt["release_applicability"] == "UNESTABLISHED"
    assert receipt["production_gate_eligible"] is False
    return produced


def _request_rejects(modules, plan_raw, observations_raw, arguments):
    io, producer, checker = modules
    for calculate in (producer.build_report, checker.reconstruct_report):
        with pytest.raises(io.Q4Error):
            calculate(plan_raw, observations_raw, **arguments)


def test_request_evidence_exact_positive_fixture_and_authority_boundary(q4_request_modules):
    plan, observations = _request_fixture()
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["input_validity"] == "VALID"
    assert report["evidence_origin"] == "synthetic_fixture"
    assert report["counts"] == {
        "n_planned": 200, "n_warmup": 0, "n_requests": 200,
        "n_eligible_requests": 200, "n_excluded_requests": 0,
    }
    assert report["metrics"] == {
        "latency_p95_ms": 1000,
        "cost_mean_usd_per_request": {"numerator": "1", "denominator": "2000"},
        "cost_p95_usd_per_request": {"numerator": "1", "denominator": "2000"},
        "excluded_fraction": {"numerator": "0", "denominator": "1"},
    }
    assert report["thresholds"] == {
        "latency_p95_ms": 1500,
        "cost_mean_usd_per_request": {"numerator": "1", "denominator": "200"},
        "min_n_eligible_requests": 200,
        "max_excluded_fraction": {"numerator": "1", "denominator": "50"},
    }
    assert report["metric_pass"] is True
    assert report["release_applicability"] == "UNESTABLISHED"
    assert report["production_gate_eligible"] is False
    assert report["authority_effect"] == "none"
    assert report["request_results"][0]["token_total"] == 200


@pytest.mark.parametrize("count,expected_rank,minimum_ok", [
    (199, 190, False), (200, 190, True), (201, 191, True),
])
def test_request_evidence_nearest_rank_and_eligible_minimum(
    q4_request_modules, count, expected_rank, minimum_ok,
):
    plan, observations = _request_fixture(count)
    # Reverse order prevents accidentally treating acquisition order as sorted.
    for row, latency in zip(observations["requests"], range(count, 0, -1)):
        row["t_end_ms"] = row["t_start_ms"] + latency
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["metrics"]["latency_p95_ms"] == expected_rank
    assert report["checks"]["minimum_eligible"] is minimum_ok
    assert report["metric_pass"] is minimum_ok


@pytest.mark.parametrize("fast_count,expected_p95,passed", [
    (190, 1500, True), (189, 1501, False),
])
def test_request_evidence_latency_threshold_is_inclusive_at_nearest_rank(
    q4_request_modules, fast_count, expected_p95, passed,
):
    plan, observations = _request_fixture()
    for i, row in enumerate(observations["requests"]):
        row["t_end_ms"] = row["t_start_ms"] + (1500 if i < fast_count else 1501)
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["metrics"]["latency_p95_ms"] == expected_p95
    assert report["checks"]["latency_p95"] is passed
    assert report["metric_pass"] is passed


def test_request_evidence_canonical_negative_duration_clamps_to_zero(q4_request_modules):
    plan, observations = _request_fixture()
    observations["requests"][0]["t_end_ms"] -= 1001
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["request_results"][0]["latency_ms"] == 0
    assert report["request_results"][0]["classification"] == "ELIGIBLE"


def test_request_evidence_provided_cost_takes_precedence_over_token_fallback(q4_request_modules):
    plan, observations = _request_fixture()
    plan["pricing"]["input_usd_per_million_tokens"] = "4"
    plan["pricing"]["output_usd_per_million_tokens"] = "10"
    for i, row in enumerate(observations["requests"]):
        row["input_tokens"] = 500
        row["output_tokens"] = 300
        row["cost_usd"] = "0.00025" if i < 100 else None
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["request_results"][0]["cost_usd"] == {
        "numerator": "1", "denominator": "4000",
    }
    assert report["request_results"][100]["cost_usd"] == {
        "numerator": "1", "denominator": "200",
    }
    assert report["metrics"]["cost_mean_usd_per_request"] == {
        "numerator": "21", "denominator": "8000",
    }
    assert report["metrics"]["cost_p95_usd_per_request"] == {
        "numerator": "1", "denominator": "200",
    }
    assert report["metric_pass"] is True


@pytest.mark.parametrize("last_cost,mean_ratio,passed", [
    ("0.005", {"numerator": "1", "denominator": "200"}, True),
    ("0.005000000000000001",
     {"numerator": "1000000000000000001", "denominator": "200000000000000000000"},
     False),
])
def test_request_evidence_exact_mean_cost_does_not_round_a_failure_to_pass(
    q4_request_modules, last_cost, mean_ratio, passed,
):
    plan, observations = _request_fixture()
    for row in observations["requests"]:
        row["cost_usd"] = "0.005"
    observations["requests"][-1]["cost_usd"] = last_cost
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["metrics"]["cost_mean_usd_per_request"] == mean_ratio
    assert report["checks"]["mean_cost"] is passed
    assert report["metric_pass"] is passed


def test_request_evidence_cost_p95_remains_diagnostic(q4_request_modules):
    plan, observations = _request_fixture()
    for i, row in enumerate(observations["requests"]):
        row["cost_usd"] = "0.006" if i >= 189 else "0"
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["metrics"]["cost_p95_usd_per_request"] == {
        "numerator": "3", "denominator": "500",
    }
    assert report["metrics"]["cost_mean_usd_per_request"] == {
        "numerator": "33", "denominator": "100000",
    }
    assert report["metric_pass"] is True


@pytest.mark.parametrize("missing_count,fraction,quality_ok", [
    (5, {"numerator": "1", "denominator": "50"}, True),
    (6, {"numerator": "3", "denominator": "125"}, False),
])
def test_request_evidence_exclusion_fraction_exact_boundary(
    q4_request_modules, missing_count, fraction, quality_ok,
):
    plan, observations = _request_fixture(250)
    for row in observations["requests"][:missing_count]:
        row["output_tokens"] = None
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["counts"]["n_eligible_requests"] == 250 - missing_count
    assert report["counts"]["n_excluded_requests"] == missing_count
    assert report["metrics"]["excluded_fraction"] == fraction
    assert report["checks"]["excluded_fraction"] is quality_ok
    assert report["checks"]["minimum_eligible"] is True
    assert report["metric_pass"] is quality_ok


def test_request_evidence_missing_fields_stay_missing_despite_provided_zero_cost(q4_request_modules):
    plan, observations = _request_fixture()
    fields = ["t_start_ms", "t_end_ms", "input_tokens", "output_tokens",
              "model_id", "pricing_table_id"]
    for field in fields:
        observations["requests"][0][field] = None
    observations["requests"][0]["cost_usd"] = "0"
    report = _request_reports(q4_request_modules, plan, observations)
    row = report["request_results"][0]
    assert row["classification"] == "EXCLUDED_MISSING_FIELDS"
    assert row["missing_fields"] == fields
    assert row["latency_ms"] is None
    assert row["cost_usd"] is None
    assert row["token_total"] is None
    assert report["counts"]["n_eligible_requests"] == 199
    assert report["metric_pass"] is False


def test_request_evidence_all_missing_has_no_invented_zero_aggregates(q4_request_modules):
    plan, observations = _request_fixture()
    for row in observations["requests"]:
        row["input_tokens"] = None
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["counts"]["n_eligible_requests"] == 0
    assert report["metrics"] == {
        "latency_p95_ms": None,
        "cost_mean_usd_per_request": None,
        "cost_p95_usd_per_request": None,
        "excluded_fraction": {"numerator": "1", "denominator": "1"},
    }
    assert report["checks"] == {
        "minimum_eligible": False, "excluded_fraction": False,
        "latency_p95": False, "mean_cost": False,
    }
    assert report["metric_pass"] is False


def test_request_evidence_warmup_precedes_eligibility_and_uses_post_warmup_denominator(
    q4_request_modules,
):
    plan, observations = _request_fixture(202, warmup_n=2)
    for row in observations["requests"][:2]:
        row["input_tokens"] = None
        row["cost_usd"] = "100"
        row["t_end_ms"] = row["t_start_ms"] + 100_000
    report = _request_reports(q4_request_modules, plan, observations)
    assert report["counts"] == {
        "n_planned": 202, "n_warmup": 2, "n_requests": 200,
        "n_eligible_requests": 200, "n_excluded_requests": 0,
    }
    for row in report["request_results"][:2]:
        assert row["classification"] == "WARMUP"
        assert row["missing_fields"] == []
        assert row["latency_ms"] is row["cost_usd"] is row["token_total"] is None
    assert report["metrics"]["excluded_fraction"] == {"numerator": "0", "denominator": "1"}
    assert report["metric_pass"] is True


@pytest.mark.parametrize("mutation", [
    "missing_row", "extra_row", "reordered_rows", "duplicate_request",
    "duplicate_execution", "wrong_ordinal", "wrong_input", "wrong_model",
    "wrong_pricing", "incomplete_execution", "wrong_measurement", "wrong_boundary",
])
def test_request_evidence_rejects_contradictory_carrier_even_with_updated_outer_hash(
    q4_request_modules, mutation,
):
    plan, observations = _request_fixture()
    rows = observations["requests"]
    if mutation == "missing_row":
        rows.pop()
    elif mutation == "extra_row":
        rows.append(copy.deepcopy(rows[0]))
    elif mutation == "reordered_rows":
        rows[0], rows[1] = rows[1], rows[0]
    elif mutation == "duplicate_request":
        rows[1]["request_id"] = rows[0]["request_id"]
    elif mutation == "duplicate_execution":
        rows[1]["execution_id"] = rows[0]["execution_id"]
    elif mutation == "wrong_ordinal":
        rows[0]["ordinal"] = 1
    elif mutation == "wrong_input":
        rows[0]["input_sha256"] = "f" * 64
    elif mutation == "wrong_model":
        rows[0]["model_id"] = "unselected-model"
    elif mutation == "wrong_pricing":
        rows[0]["pricing_table_id"] = "unselected-price"
    elif mutation == "incomplete_execution":
        rows[0]["terminal_status"] = "timeout"
    elif mutation == "wrong_measurement":
        observations["measurement_id"] = "unselected-measurement"
    elif mutation == "wrong_boundary":
        observations["boundary_id"] = "unselected-boundary"
    _request_rejects(q4_request_modules, *_request_arguments(plan, observations))


@pytest.mark.parametrize("field,value", [
    ("t_start_ms", True), ("t_end_ms", 1.5), ("input_tokens", -1),
    ("output_tokens", False), ("cost_usd", 0.001),
    ("cost_usd", "NaN"), ("cost_usd", "-0.1"), ("cost_usd", "1e-3"),
    ("cost_usd", "0.001\n"), ("cost_usd", "0.001\r\n"),
])
def test_request_evidence_nonnull_malformed_measurements_are_not_exclusions(
    q4_request_modules, field, value,
):
    plan, observations = _request_fixture()
    observations["requests"][0][field] = value
    _request_rejects(q4_request_modules, *_request_arguments(plan, observations))


@pytest.mark.parametrize("mutation", [
    "duplicate_id", "all_warmup", "negative_warmup", "unknown_field",
    "revision_trailing_lf", "price_trailing_lf", "id_trailing_lf", "digest_trailing_lf",
])
def test_request_evidence_invalid_selection_cannot_be_authorized_by_rehashing(
    q4_request_modules, mutation,
):
    plan, observations = _request_fixture()
    if mutation == "duplicate_id":
        plan["requests"][1]["request_id"] = plan["requests"][0]["request_id"]
        observations["requests"][1]["request_id"] = plan["requests"][0]["request_id"]
    elif mutation == "all_warmup":
        plan["warmup_n"] = 200
    elif mutation == "negative_warmup":
        plan["warmup_n"] = -1
    elif mutation == "revision_trailing_lf":
        plan["subject"]["model_revision"] += "\n"
    elif mutation == "price_trailing_lf":
        plan["pricing"]["input_usd_per_million_tokens"] += "\n"
    elif mutation == "id_trailing_lf":
        plan["requests"][0]["request_id"] += "\n"
        observations["requests"][0]["request_id"] += "\n"
    elif mutation == "digest_trailing_lf":
        plan["requests"][0]["input_sha256"] += "\n"
        observations["requests"][0]["input_sha256"] += "\n"
    else:
        plan["claimed_pass"] = True
    _request_rejects(q4_request_modules, *_request_arguments(plan, observations))


@pytest.mark.parametrize("target", ["plan", "observations"])
def test_request_evidence_self_rebound_replacement_cannot_change_independent_anchor(
    q4_request_modules, target,
):
    plan, observations = _request_fixture()
    _, _, original_arguments = _request_arguments(plan, observations)
    if target == "plan":
        plan["pricing"]["input_usd_per_million_tokens"] = "0"
    else:
        observations["requests"][0]["cost_usd"] = "0"
    changed_plan, changed_observations, changed_arguments = _request_arguments(plan, observations)
    anchor = "expected_plan_sha256" if target == "plan" else "expected_observations_sha256"
    changed_arguments[anchor] = original_arguments[anchor]
    _request_rejects(q4_request_modules, changed_plan, changed_observations, changed_arguments)


@pytest.mark.parametrize("target", ["plan", "observations"])
def test_request_evidence_duplicate_json_keys_are_rejected_with_matching_byte_anchor(
    q4_request_modules, target,
):
    plan, observations = _request_fixture()
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    if target == "plan":
        plan_raw = plan_raw.replace(b'"warmup_n": 0', b'"warmup_n": 0, "warmup_n": 0')
        observations["plan_sha256"] = _request_digest(plan_raw)
        observations_raw = _request_encode(observations)
    else:
        observations_raw = observations_raw.replace(
            b'"evidence_origin": "synthetic_fixture"',
            b'"evidence_origin": "synthetic_fixture", "evidence_origin": "recorded"',
        )
    arguments["expected_plan_sha256"] = _request_digest(plan_raw)
    arguments["expected_observations_sha256"] = _request_digest(observations_raw)
    _request_rejects(q4_request_modules, plan_raw, observations_raw, arguments)


def test_request_evidence_modified_spec_cannot_relax_selected_threshold(q4_request_modules):
    plan, observations = _request_fixture()
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    changed_spec = arguments["spec_raw"].replace(b"latency_p95_ms: 1500", b"latency_p95_ms: 15000")
    assert changed_spec != arguments["spec_raw"]
    arguments["spec_raw"] = changed_spec
    _request_rejects(q4_request_modules, plan_raw, observations_raw, arguments)


@pytest.mark.parametrize("mutation", ["metric", "count", "binding", "applicability", "origin"])
def test_request_evidence_altered_report_rejects_despite_a_fresh_report_digest(
    q4_request_modules, mutation,
):
    io, producer, checker = q4_request_modules
    plan, observations = _request_fixture()
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    original = producer.build_report(plan_raw, observations_raw, **arguments)
    altered = copy.deepcopy(original)
    if mutation == "metric":
        altered["metrics"]["latency_p95_ms"] = 1
    elif mutation == "count":
        altered["counts"]["n_eligible_requests"] = 201
    elif mutation == "binding":
        altered["bindings"]["observations"]["sha256"] = "f" * 64
    elif mutation == "applicability":
        altered["release_applicability"] = "ESTABLISHED"
        altered["production_gate_eligible"] = True
    else:
        altered["evidence_origin"] = "recorded"
    altered_raw = _request_encode(altered)
    assert _request_digest(altered_raw) != _request_digest(_request_encode(original))
    with pytest.raises(io.Q4Error):
        checker.verify_report(altered_raw, plan_raw, observations_raw, **arguments)


def test_request_evidence_noncanonical_report_is_rejected(q4_request_modules):
    io, producer, checker = q4_request_modules
    plan, observations = _request_fixture()
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    report = producer.build_report(plan_raw, observations_raw, **arguments)
    raw = json.dumps(report, separators=(",", ":")).encode()
    assert raw != _request_encode(report)
    with pytest.raises(io.Q4Error):
        checker.verify_report(raw, plan_raw, observations_raw, **arguments)


def test_request_evidence_checker_works_when_producer_imports_are_forbidden(
    q4_request_modules, monkeypatch,
):
    import builtins
    import importlib.util

    _, producer, _ = q4_request_modules
    plan, observations = _request_fixture(199)
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    original = producer.build_report(plan_raw, observations_raw, **arguments)
    original_import = builtins.__import__

    def forbid_producer(name, *args, **kwargs):
        if name in {"build_q4_request_report_v0", "build_q4_slo_reference_summary"}:
            raise AssertionError("Independent Q4 reconstruction attempted producer import")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", forbid_producer)
    checker_path = ROOT / "PULSE_safe_pack_v0" / "tools" / "check_q4_request_report_v0.py"
    spec = importlib.util.spec_from_file_location("q4_checker_without_producer", checker_path)
    assert spec and spec.loader
    independent = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, independent)
    spec.loader.exec_module(independent)
    assert independent.reconstruct_report(plan_raw, observations_raw, **arguments) == original
    receipt = independent.verify_report(
        _request_encode(original), plan_raw, observations_raw, **arguments
    )
    assert receipt["verification_result"] == "MATCH"
    assert receipt["metric_pass"] is False


def test_request_evidence_cli_keeps_negative_measurement_and_never_overwrites(
    q4_request_modules, tmp_path,
):
    _, producer, checker = q4_request_modules
    plan, observations = _request_fixture(199)
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    plan_path = tmp_path / "plan.json"
    observations_path = tmp_path / "observations.json"
    report_path = tmp_path / "report.json"
    receipt_path = tmp_path / "receipt.json"
    plan_path.write_bytes(plan_raw)
    observations_path.write_bytes(observations_raw)
    common = [
        "--plan", str(plan_path), "--observations", str(observations_path),
        "--expected-plan-sha256", arguments["expected_plan_sha256"],
        "--expected-observations-sha256", arguments["expected_observations_sha256"],
        "--resources-root", str(ROOT),
    ]
    build_args = common + ["--out", str(report_path)]
    check_args = common + ["--report", str(report_path), "--receipt", str(receipt_path)]

    # A complete metric FAIL remains materialized and independently verifiable.
    assert producer.main(build_args) == 1
    report_bytes = report_path.read_bytes()
    assert json.loads(report_bytes)["metric_pass"] is False
    assert checker.main(check_args) == 0
    receipt_bytes = receipt_path.read_bytes()
    receipt = json.loads(receipt_bytes)
    assert receipt["verification_result"] == "MATCH"
    assert receipt["metric_pass"] is False
    assert receipt["report_sha256"] == _request_digest(report_bytes)

    # Publication is exclusive even when recomputation would produce equal bytes.
    assert producer.main(build_args) == 2
    assert report_path.read_bytes() == report_bytes
    assert checker.main(check_args) == 2
    assert receipt_path.read_bytes() == receipt_bytes

    invalid_args = common.copy()
    invalid_args[invalid_args.index("--expected-observations-sha256") + 1] = "f" * 64
    invalid_output = tmp_path / "invalid-report.json"
    assert producer.main(invalid_args + ["--out", str(invalid_output)]) == 2
    assert not invalid_output.exists()


@pytest.mark.parametrize("mutation", ["missing", "wrong_hash", "wrong_count", "invalid_date"])
def test_request_evidence_dataset_manifest_is_bound_and_schema_validated(
    q4_request_modules, mutation,
):
    plan, observations = _request_fixture()
    plan_raw, observations_raw, arguments = _request_arguments(plan, observations)
    altered = json.loads(observations_raw)
    if mutation == "missing":
        del altered["dataset_manifest"]
    elif mutation == "wrong_hash":
        altered["dataset_manifest"]["hashes"]["input_sha256"] = "f" * 64
    elif mutation == "wrong_count":
        altered["dataset_manifest"]["sampling"]["n"] = 199
    else:
        altered["dataset_manifest"]["time_range"]["from"] = "2026-02-31"
    altered_raw = _request_encode(altered)
    arguments["expected_observations_sha256"] = _request_digest(altered_raw)
    _request_rejects(q4_request_modules, plan_raw, altered_raw, arguments)
