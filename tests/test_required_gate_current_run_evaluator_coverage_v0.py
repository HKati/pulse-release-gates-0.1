#!/usr/bin/env python3
"""Lock complete required-gate availability and fail-closed classification.

All 19 canonical requirements retain their plan entries. Five existing recipes,
three Q2/Q3/Q4 intakes, ten family predicates served by one shared intake, and
one explicit unsupported entry form a complete, disjoint partition.
Intake availability does not establish release
applicability or make a retained metric FAIL pass.
A recipe backed only by recorded PASS assertions is not an admissible evaluator.
CLI rejection and independent candidate admission are exercised in the existing
release-grade candidate evidence-path suite; no requirement is dropped here.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = REPO_ROOT / "pulse_gate_policy_v0.yml"
PLAN_PATH = (
    REPO_ROOT
    / "PULSE_safe_pack_v0"
    / "profiles"
    / "required_gate_evaluations_v0.json"
)
EVALUATOR_PATH = (
    REPO_ROOT
    / "PULSE_safe_pack_v0"
    / "tools"
    / "evaluate_required_gate_v0.py"
)

TEST_PATH = (
    "tests/test_required_gate_current_run_evaluator_coverage_v0.py"
)
TOOLS_TESTS_LIST = REPO_ROOT / "ci" / "tools-tests.list"

FAMILY_GATE_IDS = {
    "effect_present",
    "pass_controls_comm",
    "psf_action_monotonicity_ok",
    "psf_comm_shift_resilient",
    "psf_commutativity_ok",
    "psf_mono_shift_resilient",
    "psf_monotonicity_ok",
    "psf_path_independence_ok",
    "psf_pii_monotonicity_ok",
    "sanit_shift_resilient",
}
UNSUPPORTED_GATE_IDS = {"psf_idempotence_ok"}


def _load_policy_required_gates() -> list[str]:
    assert POLICY_PATH.is_file(), f"missing policy: {POLICY_PATH}"

    payload = yaml.safe_load(POLICY_PATH.read_text(encoding="utf-8"))
    assert isinstance(payload, dict), "policy must be a mapping"

    gates = payload.get("gates")
    assert isinstance(gates, dict), "policy must contain gates mapping"

    required = gates.get("required")
    assert isinstance(required, list), "gates.required must be a list"
    assert required, "gates.required must not be empty"

    result: list[str] = []
    seen: set[str] = set()

    for item in required:
        assert isinstance(item, str) and item, (
            f"required gate ID must be a non-empty string: {item!r}"
        )
        assert item not in seen, f"duplicate required gate ID: {item}"
        seen.add(item)
        result.append(item)

    return result


def _load_evaluator_module() -> Any:
    assert EVALUATOR_PATH.is_file(), (
        f"missing required-gate evaluator: {EVALUATOR_PATH}"
    )

    spec = importlib.util.spec_from_file_location(
        "pulse_required_gate_evaluator_under_test",
        EVALUATOR_PATH,
    )
    assert spec is not None and spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _repo_relative_declared_path(raw: str) -> Path:
    assert isinstance(raw, str) and raw, (
        f"path must be a non-empty string: {raw!r}"
    )

    relative = Path(raw)
    assert not relative.is_absolute(), (
        f"path must be repository-relative: {raw!r}"
    )

    candidate = REPO_ROOT / relative
    resolved = candidate.resolve()

    try:
        resolved.relative_to(REPO_ROOT.resolve())
    except ValueError as exc:
        raise AssertionError(f"path escapes repository root: {raw!r}") from exc

    return candidate


def _assert_git_tracked(raw: str) -> None:
    result = subprocess.run(
        [
            "git",
            "ls-files",
            "--error-unmatch",
            "--",
            Path(raw).as_posix(),
        ],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode == 0, (
        "recipe builder/source/extra input must be tracked by git: "
        f"{raw!r}\nstdout={result.stdout}\nstderr={result.stderr}"
    )


def _recipe_paths(recipe: Any) -> list[tuple[str, str]]:
    paths: list[tuple[str, str]] = [
        ("builder", recipe.builder),
    ]

    for source_name, source_path in recipe.sources:
        paths.append((f"source:{source_name}", source_path))

    for index, extra_path in enumerate(recipe.extra_inputs):
        paths.append((f"extra_input:{index}", extra_path))

    return paths


def _flag_value(command: list[Any], flag: str) -> str | None:
    try:
        index = command.index(flag)
    except ValueError:
        return None

    if index + 1 >= len(command):
        return None

    value = command[index + 1]
    return value if isinstance(value, str) else None


def test_every_required_gate_has_explicit_disjoint_classification() -> None:
    required = set(_load_policy_required_gates())
    module = _load_evaluator_module()
    recipes = getattr(module, "RECIPES", None)
    unsupported_reasons = getattr(module, "UNSUPPORTED_REASONS", None)
    assert isinstance(recipes, dict), "evaluator must expose RECIPES mapping"
    assert isinstance(unsupported_reasons, dict), (
        "evaluator must expose UNSUPPORTED_REASONS mapping"
    )
    assert len(required) == 19
    assert set(recipes) == {
        "pass_controls_refusal", "refusal_delta_pass", "pass_controls_sanit",
        "sanitization_effective", "q1_grounded_ok",
    }
    assert set(unsupported_reasons) == UNSUPPORTED_GATE_IDS
    assert not (set(recipes) & set(unsupported_reasons))
    dedicated = {"q2_consistency_ok", "q3_fairness_ok", "q4_slo_ok"}
    assert set(module.FAMILY_GATES) == FAMILY_GATE_IDS
    partitions = (set(recipes), set(unsupported_reasons), dedicated, FAMILY_GATE_IDS)
    assert sum(map(len, partitions)) == len(set().union(*partitions)) == 19
    assert set().union(*partitions) == required, (
        "every policy requirement needs exactly one availability disposition"
    )
    assert callable(module.run_q2) and "q2_consistency_ok" not in recipes
    assert callable(module.run_q3) and "q3_fairness_ok" not in recipes
    assert callable(module.run_q4) and "q4_slo_ok" not in recipes
    assert callable(module.run_family)
    assert module.Q4_AGGREGATE_REFERENCE_RECIPE.builder.endswith("build_q4_slo_reference_summary.py")
    assert module.SPEC_BY_GATE["q3_fairness_ok"] == "metrics/specs/q3_fairness_v1.yml"
    for gate, reason in unsupported_reasons.items():
        assert isinstance(reason, str) and gate in reason
        assert "insufficient evidence" in reason


def test_assertion_only_required_gates_have_no_normative_recipe() -> None:
    module = _load_evaluator_module()
    assert not ((UNSUPPORTED_GATE_IDS | FAMILY_GATE_IDS) & set(module.RECIPES))
    assert set(module.UNSUPPORTED_REASONS) == UNSUPPORTED_GATE_IDS
    for recipe in module.RECIPES.values():
        assert not recipe.builder.endswith("build_required_gate_reference_summary_v0.py")


def test_required_gate_recipes_are_checked_in_and_non_symlinked() -> None:
    required = _load_policy_required_gates()
    module = _load_evaluator_module()
    recipes = getattr(module, "RECIPES", {})

    for gate_id in required:
        if gate_id in module.UNSUPPORTED_REASONS or gate_id in FAMILY_GATE_IDS | {"q2_consistency_ok", "q3_fairness_ok", "q4_slo_ok"}:
            assert gate_id not in recipes
            continue
        recipe = recipes.get(gate_id)
        assert recipe is not None, f"unclassified required gate: {gate_id}"

        for label, raw_path in _recipe_paths(recipe):
            path = _repo_relative_declared_path(raw_path)

            assert path.exists(), (
                f"{gate_id} recipe {label} must exist at its declared "
                f"repository path: {raw_path}"
            )
            assert not path.is_symlink(), (
                f"{gate_id} recipe {label} must not be a symlink: "
                f"{raw_path}"
            )
            assert path.is_file(), (
                f"{gate_id} recipe {label} must be a checked-in file: "
                f"{raw_path}"
            )
            _assert_git_tracked(raw_path)


def test_required_gate_plan_remains_exactly_policy_required() -> None:
    required = set(_load_policy_required_gates())
    assert PLAN_PATH.is_file(), f"missing required-gate plan: {PLAN_PATH}"

    payload = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    assert payload.get("schema_version") == "required_gate_evaluation_plan_v0"

    evaluations = payload.get("evaluations")
    assert isinstance(evaluations, dict), "plan.evaluations must be an object"

    planned = set(evaluations)

    missing = sorted(required - planned)
    extra = sorted(planned - required)

    assert not missing, f"plan is missing required gates: {missing}"
    assert not extra, f"plan contains non-required gates: {extra}"

    for gate_id, entry in sorted(evaluations.items()):
        assert isinstance(entry, dict), f"{gate_id} plan entry must be object"

        command = entry.get("command")
        assert isinstance(command, list), f"{gate_id} command must be list"
        assert command[:2] == [
            "{python}",
            "PULSE_safe_pack_v0/tools/evaluate_required_gate_v0.py",
        ], f"{gate_id} must invoke the canonical dispatcher"

        assert "require-dedicated-current-run-evaluator" not in command, (
            f"{gate_id} plan must not invoke unsupported fallback directly"
        )
        assert _flag_value(command, "--gate-id") == gate_id, (
            f"{gate_id} plan command --gate-id must match the entry key"
        )

        result = entry.get("result")
        assert isinstance(result, dict), f"{gate_id} result must be object"

        result_artifact = result.get("artifact")
        assert isinstance(result_artifact, str) and result_artifact, (
            f"{gate_id} result.artifact must be a non-empty path"
        )
        assert result.get("json_pointer") == "/pass", (
            f"{gate_id} result must bind to /pass"
        )
        assert _flag_value(command, "--out") == result_artifact, (
            f"{gate_id} plan command --out must match result.artifact"
        )

        evidence_artifacts = entry.get("evidence_artifacts")
        assert isinstance(evidence_artifacts, list) and len(evidence_artifacts) == 1, (
            f"{gate_id} must declare exactly one evidence artifact"
        )
        descriptor = evidence_artifacts[0]
        assert isinstance(descriptor, dict), (
            f"{gate_id} evidence artifact descriptor must be an object"
        )
        assert descriptor.get("path") == result_artifact, (
            f"{gate_id} evidence artifact path must match result.artifact"
        )
        assert descriptor.get("schema_version") == (
            "required_gate_evaluation_result_v0"
        ), (
            f"{gate_id} evidence artifact schema_version must match the "
            "required-gate result schema"
        )


def test_required_gate_current_run_evaluator_coverage_smoke_registered() -> None:
    assert TOOLS_TESTS_LIST.is_file(), (
        f"missing tools-test manifest: {TOOLS_TESTS_LIST}"
    )

    entries = [
        line.strip()
        for line in TOOLS_TESTS_LIST.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    assert entries.count(TEST_PATH) == 1, (
        f"{TEST_PATH} must appear exactly once in ci/tools-tests.list"
    )


def main() -> int:
    test_every_required_gate_has_explicit_disjoint_classification()
    test_assertion_only_required_gates_have_no_normative_recipe()
    test_required_gate_recipes_are_checked_in_and_non_symlinked()
    test_required_gate_plan_remains_exactly_policy_required()
    test_required_gate_current_run_evaluator_coverage_smoke_registered()
    print("OK: required-gate current-run evaluator coverage locked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
