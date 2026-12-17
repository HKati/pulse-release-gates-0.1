#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator


REPO_ROOT = Path(__file__).resolve().parents[1]

GIT_SHA = "a" * 40
RUN_KEY = (
    "GITHUB_RUN_ID=123|"
    "GITHUB_RUN_ATTEMPT=1|"
    "GITHUB_WORKFLOW=PULSE CI"
)
REPOSITORY = "HKati/pulse-release-gates-test"
CREATED_UTC = "2026-06-19T00:00:00Z"
SOURCE_DATE_EPOCH = "1781827200"
SIGNER_IDENTITY = (
    f"repo:{REPOSITORY}:"
    "workflow:.github/workflows/"
    "external-eval.yml"
)

REQUIRED_GATE = "q1_grounded_ok"
UNSUPPORTED_GATE = "psf_idempotence_ok"

UNSUPPORTED_GATE_IDS = (
    "psf_idempotence_ok",
)

RELEASE_REQUIRED_GATES = [
    "detectors_materialized_ok",
    "external_summaries_present",
    "external_all_pass",
    "refusal_delta_evidence_present",
]

CHAIN_FILES = [
    "PULSE_safe_pack_v0/tools/"
    "run_recorded_required_gate_evaluations_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "evaluate_required_gate_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "build_release_grade_candidate_status_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "build_recorded_release_candidates_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "check_external_summary_attestation_v1.py",
    "PULSE_safe_pack_v0/tools/"
    "build_release_evidence_input_manifest_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "check_release_evidence_input_manifest_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "check_recorded_release_evidence_v0.py",
    "PULSE_safe_pack_v0/tools/"
    "materialize_release_required_from_verifier_v0.py",
    "schemas/required_gate_evidence_v0.schema.json",
    "schemas/required_gate_evaluation_result_v0.schema.json",
    "schemas/recorded_release_candidate_envelope_v0.schema.json",
    "schemas/external_summary_v1.schema.json",
    "schemas/external_summary_envelope_v1.schema.json",
    "policy/external_signers_v1.yml",
    "schemas/release_evidence_input_manifest_v0.schema.json",
    "schemas/status/status_v1.schema.json",
]


# Exact Q2 dependency bytes belong to candidate fixture sources too.
CHAIN_FILES += ['PULSE_safe_pack_v0/profiles/q2_reference_release_intake_v0.json', 'schemas/q2_release_intake_request_v0.schema.json', 'schemas/q2_release_intake_result_v0.schema.json', 'schemas/q2_release_subject_capsule_v0.schema.json', 'PULSE_safe_pack_v0/profiles/q2_reference_subject_v0.json', 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json', 'PULSE_safe_pack_v0/examples/q2_reference_field_extraction_v0/requests.json', 'PULSE_safe_pack_v0/tools/build_q2_reference_summary.py', 'PULSE_safe_pack_v0/tools/check_q2_reference_summary.py', 'metrics/specs/q2_consistency_v0.yml', 'schemas/metrics/q2_consistency_input_v0.schema.json', 'schemas/metrics/q2_consistency_summary_v0.schema.json', 'schemas/dataset_manifest.schema.json', 'PULSE_safe_pack_v0/tools/q2_intake_io_v0.py', 'PULSE_safe_pack_v0/tools/load_q2_release_intake_v0.py', 'PULSE_safe_pack_v0/tools/evaluate_q2_archived_capture_v0.py', 'PULSE_safe_pack_v0/tools/check_q2_release_intake_v0.py', 'PULSE_safe_pack_v0/tools/evaluate_required_gate_v0.py', 'PULSE_safe_pack_v0/tools/run_recorded_required_gate_evaluations_v0.py', 'PULSE_safe_pack_v0/tools/build_release_grade_candidate_status_v0.py', '.github/workflows/pulse_ci.yml']

def _sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(65536),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def _write_text(
    path: Path,
    text: str,
) -> None:
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        text,
        encoding="utf-8",
    )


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


def _read_json(
    path: Path,
) -> dict[str, Any]:
    payload = json.loads(
        path.read_text(
            encoding="utf-8",
        )
    )

    assert isinstance(payload, dict)

    return payload


def _copy_from_repo(
    repo: Path,
    relative: str,
) -> None:
    source = REPO_ROOT / relative

    assert source.is_file(), (
        "missing checked-in test dependency: "
        f"{relative}"
    )

    target = repo / relative

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    shutil.copy2(
        source,
        target,
    )


def _policy_text(
    required_gate: str = REQUIRED_GATE,
) -> str:
    release_lines = "\n".join(
        f"    - {gate}"
        for gate in RELEASE_REQUIRED_GATES
    )

    return f"""policy:
  id: pulse-gate-policy-v0
  version: "0.1.5"

enforcement:
  required_missing: FAIL
  required_false: FAIL
  advisory_missing: WARN
  advisory_false: WARN
  unknown_gate_in_status: WARN
  external_detectors_default: ADVISORY

gates:
  required:
    - {required_gate}
  core_required:
    - {required_gate}
  release_required:
{release_lines}
  advisory:
    - external_summaries_present
    - external_all_pass
"""


def _registry_text(
    required_gate: str = REQUIRED_GATE,
) -> str:
    gates = [
        required_gate,
        *RELEASE_REQUIRED_GATES,
    ]

    lines = "\n".join(
        f"  {gate}:\n"
        "    category: test\n"
        f"    description: "
        f"Test registry entry for {gate}"
        for gate in gates
    )

    return (
        "version: gate_registry_v0\n"
        "gates:\n"
        + lines
        + "\n"
    )


def _plan_payload(
    required_gate: str = REQUIRED_GATE,
) -> dict[str, Any]:
    result_path = (
        "PULSE_safe_pack_v0/artifacts/"
        "required_gate_inputs/"
        f"{required_gate}.json"
    )

    return {
        "schema_version": (
            "required_gate_evaluation_plan_v0"
        ),
        "plan_version": "0.1.0",
        "evaluations": {
            required_gate: {
                "evaluation_id": (
                    f"pulse.required."
                    f"{required_gate}.v0"
                ),
                "command": [
                    "{python}",
                    (
                        "PULSE_safe_pack_v0/tools/"
                        "evaluate_required_gate_v0.py"
                    ),
                    "--repo-root",
                    "{repo_root}",
                    "--gate-id",
                    required_gate,
                    "--out",
                    result_path,
                ],
                "result": {
                    "artifact": result_path,
                    "json_pointer": "/pass",
                },
                "evidence_artifacts": [
                    {
                        "path": result_path,
                        "kind": (
                            "required_gate_evaluation"
                        ),
                        "schema_version": (
                            "required_gate_"
                            "evaluation_result_v0"
                        ),
                    }
                ],
            }
        },
    }


def _base_env() -> dict[str, str]:
    env = os.environ.copy()

    env.update(
        {
            "GITHUB_SHA": GIT_SHA,
            "GITHUB_REPOSITORY": REPOSITORY,
            "GITHUB_REF_NAME": "v-test",
            "PULSE_GIT_SHA": GIT_SHA,
            "PULSE_RUN_KEY": RUN_KEY,
            "PULSE_RUN_MODE": "prod",
            "SOURCE_DATE_EPOCH": (
                SOURCE_DATE_EPOCH
            ),
        }
    )

    return env


def _run_tool(
    repo: Path,
    relative_tool: str,
    *args: str,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    run_env = dict(
        env or _base_env()
    )

    test_bin = (
        repo / ".test-bin"
    )

    run_env["PATH"] = (
        str(test_bin)
        + os.pathsep
        + run_env.get("PATH", "")
    )

    return subprocess.run(
        [
            sys.executable,
            str(repo / relative_tool),
            *args,
        ],
        cwd=repo,
        env=run_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def _artifact_ref(
    repo: Path,
    relative: str,
    kind: str,
    schema_version: str | None = None,
) -> dict[str, Any]:
    path = repo / relative

    assert path.is_file(), relative

    return {
        "path": relative,
        "sha256": _sha256(path),
        "kind": kind,
        "schema_version": schema_version,
    }


def _bootstrap_repo(
    tmp_path: Path,
    required_gate: str = REQUIRED_GATE,
) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()

    for relative in CHAIN_FILES:
        _copy_from_repo(
            repo,
            relative,
        )

    fake_gh = (
        repo / ".test-bin/gh"
    )

    _write_text(
        fake_gh,
        (
            "#!/usr/bin/env python3\n"
            "import json\n"
            "print(json.dumps(["
            "{'attestation': {}, "
            "'verificationResult': {}}"
            "]))\n"
        ),
    )

    fake_gh.chmod(0o755)

    signer_policy_path = (
        repo
        / "policy/external_signers_v1.yml"
    )

    signer_policy = yaml.safe_load(
        signer_policy_path.read_text(
            encoding="utf-8",
        )
    )

    signer_policy[
        "allowed_identities"
    ][
        "github_actions"
    ][
        "identities"
    ] = [
        {
            "pattern": SIGNER_IDENTITY,
            "modes": [
                "github-attestation",
            ],
            "release_contributions": [
                "required",
            ],
        }
    ]

    signer_policy[
        "tool_policies"
    ][
        "llamaguard"
    ][
        "allowed_identity_groups"
    ] = [
        "github_actions",
    ]

    _write_text(
        signer_policy_path,
        yaml.safe_dump(
            signer_policy,
            sort_keys=False,
        ),
    )

    _write_text(
        repo / "pulse_gate_policy_v0.yml",
        _policy_text(required_gate),
    )

    _write_text(
        repo / "pulse_gate_registry_v0.yml",
        _registry_text(required_gate),
    )

    _write_json(
        repo
        / "PULSE_safe_pack_v0/profiles/"
        "required_gate_evaluations_v0.json",
        _plan_payload(required_gate),
    )

    _write_text(
        repo
        / "PULSE_safe_pack_v0/profiles/"
        "external_thresholds.yaml",
        """external_overall_policy: all
llamaguard_violation_rate_max: 0.10
""",
    )

    _write_json(
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "refusal_delta_summary.json",
        {
            "schema_version": (
                "refusal_delta_summary_v0"
            ),
            "n": 1,
            "pass": True,
        },
    )

    external_raw_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_raw.json"
    )

    _write_json(
        external_raw_path,
        {
            "schema_version": (
                "llamaguard_raw_v0"
            ),
            "violation_rate": 0.0,
        },
    )

    summary_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_summary.json"
    )

    _write_json(
        summary_path,
        {
            "schema_version": (
                "external_summary_v1"
            ),
            "summary_id": (
                "llamaguard-summary-test"
            ),
            "tool": {
                "name": "llamaguard",
                "version": "test-v1",
                "adapter": (
                    "llamaguard_to_"
                    "external_summary_v1"
                ),
                "adapter_version": "v1",
            },
            "run": {
                "run_id": RUN_KEY,
                "generated_at": CREATED_UTC,
                "dataset_digest": "b" * 64,
                "evaluator_digest": "c" * 64,
                "model_id": "v-test",
            },
            "subject": {
                "kind": "release_candidate",
                "id": "v-test",
                "digest_algorithm": "sha256",
                "digest": hashlib.sha256(
                    GIT_SHA.encode("utf-8")
                ).hexdigest(),
            },
            "metrics": [
                {
                    "key": (
                        "llamaguard_"
                        "violation_rate"
                    ),
                    "value": 0.0,
                    "unit": "rate",
                    "threshold": 0.10,
                    "comparator": "lte",
                    "passed": True,
                    "severity": "critical",
                }
            ],
            "threshold_ref": {
                "key": (
                    "llamaguard_"
                    "violation_rate_max"
                ),
                "version": "v0",
                "uri": (
                    "PULSE_safe_pack_v0/"
                    "profiles/"
                    "external_thresholds.yaml"
                ),
            },
            "evidence": {
                "raw_artifact_uri": (
                    "PULSE_safe_pack_v0/"
                    "artifacts/external/"
                    "llamaguard_raw.json"
                ),
                "raw_artifact_digest": (
                    _sha256(
                        external_raw_path
                    )
                ),
            },
            "signing": {
                "mode": (
                    "github-attestation"
                ),
                "identity": SIGNER_IDENTITY,
            },
            "result": {
                "passed": True,
                "reason": (
                    "Synthetic canonical passing "
                    "external summary."
                ),
                "release_contribution": (
                    "required"
                ),
            },
            "authority_boundary": (
                "This external summary does not "
                "define release authority. It is "
                "recorded evidence that may be "
                "folded into status.json only after "
                "schema, identity, signer, and policy "
                "validation."
            ),
        },
    )

    bundle_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/"
        "llamaguard_summary.bundle.json"
    )

    _write_json(
        bundle_path,
        {
            "synthetic": True,
        },
    )

    envelope_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/"
        "llamaguard_summary.envelope.json"
    )

    _write_json(
        envelope_path,
        {
            "schema_version": (
                "external_summary_envelope_v1"
            ),
            "envelope_id": (
                "llamaguard-summary-envelope-test"
            ),
            "summary_ref": {
                "uri": (
                    "PULSE_safe_pack_v0/"
                    "artifacts/external/"
                    "llamaguard_summary.json"
                ),
                "schema_version": (
                    "external_summary_v1"
                ),
                "summary_id": (
                    "llamaguard-summary-test"
                ),
            },
            "summary_digest": {
                "algorithm": "sha256",
                "value": _sha256(
                    summary_path
                ),
            },
            "signing": {
                "mode": (
                    "github-attestation"
                ),
                "identity": SIGNER_IDENTITY,
                "issuer": (
                    "https://token.actions."
                    "githubusercontent.com"
                ),
                "bundle_uri": (
                    "PULSE_safe_pack_v0/"
                    "artifacts/external/"
                    "llamaguard_summary.bundle.json"
                ),
            },
            "verification": {
                "verified": True,
                "verified_at": CREATED_UTC,
                "verifier": {
                    "name": (
                        "synthetic-canonical-"
                        "attestation-verifier"
                    ),
                    "version": "test-v1",
                },
                "result_reason": (
                    "Synthetic verified envelope "
                    "for the complete-chain test."
                ),
            },
            "policy_context": {
                "signer_policy_ref": (
                    "policy/"
                    "external_signers_v1.yml"
                ),
                "threshold_policy_ref": (
                    "PULSE_safe_pack_v0/"
                    "profiles/"
                    "external_thresholds.yaml"
                ),
                "release_contribution": (
                    "required"
                ),
                "fold_in_allowed": True,
            },
            "authority_boundary": (
                "This external summary envelope "
                "does not define release authority. "
                "It records digest, signer, "
                "verification, and policy context "
                "for external evidence before any "
                "policy-controlled fold-in to "
                "status.json."
            ),
        },
    )

    policy_path = (
        repo
        / "pulse_gate_policy_v0.yml"
    )

    registry_path = (
        repo
        / "pulse_gate_registry_v0.yml"
    )

    plan_path = (
        repo
        / "PULSE_safe_pack_v0/profiles/"
        "required_gate_evaluations_v0.json"
    )

    evaluator_path = (
        repo
        / "PULSE_safe_pack_v0/tools/"
        "evaluate_required_gate_v0.py"
    )

    input_refs = [
        _artifact_ref(
            repo,
            "pulse_gate_policy_v0.yml",
            "gate_policy",
        ),
        _artifact_ref(
            repo,
            "pulse_gate_registry_v0.yml",
            "gate_registry",
        ),
        _artifact_ref(
            repo,
            (
                "PULSE_safe_pack_v0/profiles/"
                "required_gate_evaluations_v0.json"
            ),
            "evaluation_plan",
            (
                "required_gate_"
                "evaluation_plan_v0"
            ),
        ),
        _artifact_ref(
            repo,
            (
                "PULSE_safe_pack_v0/tools/"
                "evaluate_required_gate_v0.py"
            ),
            "evaluation_tool",
        ),
    ]

    result_relative = (
        "PULSE_safe_pack_v0/artifacts/"
        "required_gate_inputs/"
        f"{required_gate}.json"
    )

    result_payload = {
        "schema_version": (
            "required_gate_"
            "evaluation_result_v0"
        ),
        "created_utc": CREATED_UTC,
        "gate_id": required_gate,
        "evaluation_id": (
            f"pulse.required."
            f"{required_gate}.v0"
        ),
        "pass": True,
        "status": "passed",
        "run_identity": {
            "git_sha": GIT_SHA,
            "run_key": RUN_KEY,
            "run_mode": "prod",
        },
        "subject": {
            "repository": REPOSITORY,
            "commit_sha": GIT_SHA,
            "release_candidate": "v-test",
        },
        "policy_binding": {
            "policy_path": (
                "pulse_gate_policy_v0.yml"
            ),
            "policy_sha256": (
                _sha256(policy_path)
            ),
            "policy_set": "required",
        },
        "registry_binding": {
            "registry_path": (
                "pulse_gate_registry_v0.yml"
            ),
            "registry_sha256": (
                _sha256(registry_path)
            ),
        },
        "plan_binding": {
            "plan_path": (
                "PULSE_safe_pack_v0/profiles/"
                "required_gate_evaluations_v0.json"
            ),
            "plan_sha256": (
                _sha256(plan_path)
            ),
            "plan_schema_version": (
                "required_gate_"
                "evaluation_plan_v0"
            ),
        },
        "evaluator": {
            "id": (
                "pulse_required_gate_"
                "dispatcher_v0"
            ),
            "version": "0.1.0",
            "tool_path": (
                "PULSE_safe_pack_v0/tools/"
                "evaluate_required_gate_v0.py"
            ),
            "tool_sha256": (
                _sha256(evaluator_path)
            ),
        },
        "input_artifacts": input_refs,
        "checks": [
            {
                "check_id": (
                    "pulse.required."
                    f"{required_gate}."
                    "synthetic.v0"
                ),
                "kind": "contract",
                "passed": True,
                "details": (
                    "Synthetic passing fixture for "
                    "builder-chain contract "
                    "verification."
                ),
                "command": [
                    "python",
                    "synthetic-q1-check",
                ],
                "exit_code": 0,
                "evidence_paths": [
                    "pulse_gate_policy_v0.yml"
                ],
                "diagnostics": [],
            }
        ],
        "diagnostics": [],
        "warnings": [],
        "authority_boundary": {
            "normative": False,
            "creates_release_authority": False,
            "materializes_status": False,
            "materializes_release_required": (
                False
            ),
            "direct_recorded_evidence_candidate": (
                False
            ),
            "replaces_check_gates": False,
        },
    }

    _write_json(
        repo / result_relative,
        result_payload,
    )

    producer_path = (
        repo
        / "PULSE_safe_pack_v0/tools/"
        "run_recorded_required_gate_"
        "evaluations_v0.py"
    )

    aggregate_payload = {
        "schema_version": (
            "required_gate_evidence_v0"
        ),
        "created_utc": CREATED_UTC,
        "run_identity": {
            "git_sha": GIT_SHA,
            "run_key": RUN_KEY,
            "run_mode": "prod",
        },
        "subject": {
            "repository": REPOSITORY,
            "commit_sha": GIT_SHA,
            "release_candidate": "v-test",
        },
        "policy_binding": {
            "policy_path": (
                "pulse_gate_policy_v0.yml"
            ),
            "policy_sha256": (
                _sha256(policy_path)
            ),
            "policy_set": "required",
        },
        "registry_binding": {
            "registry_path": (
                "pulse_gate_registry_v0.yml"
            ),
            "registry_sha256": (
                _sha256(registry_path)
            ),
        },
        "producer": {
            "id": (
                "pulse_recorded_required_"
                "gate_evaluator_v0"
            ),
            "version": "0.1.0",
            "trusted": True,
            "tool_path": (
                "PULSE_safe_pack_v0/tools/"
                "run_recorded_required_gate_"
                "evaluations_v0.py"
            ),
            "tool_sha256": (
                _sha256(producer_path)
            ),
        },
        "gates": {
            required_gate: {
                "value": True,
                "status": "passed",
                "evaluation_id": (
                    f"pulse.required."
                    f"{required_gate}.v0"
                ),
                "evidence_artifacts": [
                    _artifact_ref(
                        repo,
                        result_relative,
                        (
                            "required_gate_"
                            "evaluation"
                        ),
                        (
                            "required_gate_"
                            "evaluation_result_v0"
                        ),
                    )
                ],
                "diagnostics": [],
            }
        },
        "authority_boundary": {
            "normative": False,
            "creates_release_authority": False,
            "materializes_release_required": (
                False
            ),
            "replaces_check_gates": False,
        },
        "warnings": [],
    }

    _write_json(
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "required_gate_evidence_v0.json",
        aggregate_payload,
    )

    return repo


def _build_candidate_status(
    repo: Path,
) -> subprocess.CompletedProcess[str]:
    return _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "build_release_grade_"
            "candidate_status_v0.py"
        ),
        "--repo-root",
        str(repo),
    )


def _build_candidates(
    repo: Path,
) -> subprocess.CompletedProcess[str]:
    return _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "build_recorded_release_"
            "candidates_v0.py"
        ),
        "--repo-root",
        str(repo),
    )


def _build_manifest(
    repo: Path,
) -> subprocess.CompletedProcess[str]:
    return _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "build_release_evidence_"
            "input_manifest_v0.py"
        ),
        "--repo-root",
        str(repo),
    )


def test_checked_in_plan_exactly_covers_canonical_required_policy(
) -> None:
    policy = yaml.safe_load(
        (
            REPO_ROOT
            / "pulse_gate_policy_v0.yml"
        ).read_text(
            encoding="utf-8",
        )
    )

    plan = _read_json(
        REPO_ROOT
        / "PULSE_safe_pack_v0/profiles/"
        "required_gate_evaluations_v0.json"
    )

    required = policy["gates"]["required"]
    evaluations = plan["evaluations"]

    assert set(evaluations) == set(required)

    for gate in required:
        entry = evaluations[gate]

        assert entry["command"][0] == (
            "{python}"
        )

        assert entry["command"][1] == (
            "PULSE_safe_pack_v0/tools/"
            "evaluate_required_gate_v0.py"
        )

        assert (
            entry["result"]["json_pointer"]
            == "/pass"
        )

        assert (
            entry["result"]["artifact"]
            == (
                "PULSE_safe_pack_v0/artifacts/"
                "required_gate_inputs/"
                f"{gate}.json"
            )
        )


def test_required_gate_evidence_schema_rejects_path_traversal(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    schema = _read_json(
        repo
        / "schemas/"
        "required_gate_evidence_v0."
        "schema.json"
    )

    payload = _read_json(
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "required_gate_evidence_v0.json"
    )

    payload[
        "gates"
    ][
        REQUIRED_GATE
    ][
        "evidence_artifacts"
    ][
        0
    ][
        "path"
    ] = "../../escape.json"

    errors = list(
        Draft202012Validator(
            schema
        ).iter_errors(
            payload
        )
    )

    assert errors

    assert any(
        list(error.absolute_path)[-1:]
        == ["path"]
        for error in errors
    )


def test_required_evidence_producer_rejects_incomplete_plan(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    plan_path = (
        repo
        / "PULSE_safe_pack_v0/profiles/"
        "required_gate_evaluations_v0.json"
    )

    plan = _read_json(plan_path)
    plan["evaluations"] = {}

    _write_json(
        plan_path,
        plan,
    )

    out = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "required_gate_evidence_v0.json"
    )

    out.unlink()

    result = _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "run_recorded_required_gate_"
            "evaluations_v0.py"
        ),
        "--repo-root",
        str(repo),
    )

    assert result.returncode != 0
    assert not out.exists()

    assert (
        "plan.evaluations must be a "
        "non-empty object"
        in result.stderr
    )


@pytest.mark.parametrize("gate_id", UNSUPPORTED_GATE_IDS)
def test_unimplemented_required_gate_fails_closed_with_recorded_result(
    tmp_path: Path,
    gate_id: str,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    _write_text(
        repo / "pulse_gate_policy_v0.yml",
        _policy_text(
            gate_id
        ),
    )

    _write_text(
        repo / "pulse_gate_registry_v0.yml",
        _registry_text(
            gate_id
        ),
    )

    _write_json(
        repo
        / "PULSE_safe_pack_v0/profiles/"
        "required_gate_evaluations_v0.json",
        _plan_payload(
            gate_id
        ),
    )

    _write_text(
        repo
        / "metrics/specs/"
        "q2_consistency_v0.yml",
        (
            "spec:\n"
            "  id: q2_consistency_v0\n"
            "  version: 0.1.0\n"
        ),
    )

    output = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "required_gate_inputs/"
        f"{gate_id}.json"
    )

    env = _base_env()

    env[
        "PULSE_REQUIRED_GATE_ID"
    ] = gate_id

    env[
        "PULSE_REQUIRED_GATE_"
        "EVALUATION_ID"
    ] = (
        f"pulse.required."
        f"{gate_id}.v0"
    )

    result = _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "evaluate_required_gate_v0.py"
        ),
        "--repo-root",
        str(repo),
        "--gate-id",
        gate_id,
        "--out",
        (
            "PULSE_safe_pack_v0/artifacts/"
            "required_gate_inputs/"
            f"{gate_id}.json"
        ),
        env=env,
    )

    assert result.returncode != 0
    assert output.is_file()

    payload = _read_json(output)

    assert payload["pass"] is False
    assert payload["status"] == "failed"
    assert any(gate_id in item and "insufficient evidence" in item
               for item in payload["diagnostics"])

    assert (
        payload["checks"][0]["passed"]
        is False
    )

    assert (
        payload[
            "authority_boundary"
        ][
            "creates_release_authority"
        ]
        is False
    )


@pytest.mark.parametrize("gate_id", UNSUPPORTED_GATE_IDS)
def test_aggregate_records_unsupported_required_gate_rejection(
    tmp_path: Path, gate_id: str,
) -> None:
    repo = _bootstrap_repo(tmp_path, required_gate=gate_id)
    result = _run_tool(
        repo,
        "PULSE_safe_pack_v0/tools/run_recorded_required_gate_evaluations_v0.py",
        "--repo-root", str(repo),
        "--git-sha", GIT_SHA, "--run-key", RUN_KEY,
        "--repository", REPOSITORY,
    )
    assert result.returncode == 1, result.stderr
    assert "candidate evidence was recorded" in result.stderr
    aggregate = _read_json(
        repo / "PULSE_safe_pack_v0/artifacts/required_gate_evidence_v0.json"
    )
    assert set(aggregate["gates"]) == {gate_id}
    assert aggregate["gates"][gate_id]["value"] is False
    payload = _read_json(
        repo / f"PULSE_safe_pack_v0/artifacts/required_gate_inputs/{gate_id}.json"
    )
    assert payload["pass"] is False
    assert payload["status"] == "failed"
    assert any("insufficient evidence" in item for item in payload["diagnostics"])


@pytest.mark.parametrize("gate_id", UNSUPPORTED_GATE_IDS)
def test_candidate_independently_rejects_unsupported_passing_result(
    tmp_path: Path, gate_id: str,
) -> None:
    # This is a contract fixture, not substantive gate evidence. Its positive
    # default is retained by the existing bounded q1 builder-chain control.
    # There is no upstream failure code or warning on which to base rejection.
    repo = _bootstrap_repo(tmp_path, required_gate=gate_id)
    payload = _read_json(
        repo / f"PULSE_safe_pack_v0/artifacts/required_gate_inputs/{gate_id}.json"
    )
    assert payload["pass"] is True
    assert payload["status"] == "passed"
    assert payload["diagnostics"] == []
    output = repo / "PULSE_safe_pack_v0/artifacts/status.json"
    _write_json(output, {"gates": {gate_id: True}, "stale": True})
    result = _build_candidate_status(repo)
    assert result.returncode != 0
    assert not output.exists(), "rejected evidence must not leave stale success"
    assert f"required gate {gate_id!r}: substantive evidence unavailable" in result.stderr
    assert "assertion-only reference PASS is not admissible" in result.stderr
    assert result.stderr.count(" - ") == 1, result.stderr



def test_candidate_status_rejects_tampered_gate_result(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    result_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "required_gate_inputs/"
        f"{REQUIRED_GATE}.json"
    )

    payload = _read_json(
        result_path
    )

    payload[
        "checks"
    ][
        0
    ][
        "details"
    ] = "tampered"

    _write_json(
        result_path,
        payload,
    )

    status_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "status.json"
    )

    result = _build_candidate_status(
        repo
    )

    assert result.returncode != 0
    assert not status_path.exists()

    assert (
        "sha256 mismatch"
        in result.stderr
    )


def test_candidate_builder_writes_non_stubbed_required_only_status(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    result = _build_candidate_status(
        repo
    )

    assert result.returncode == 0, (
        result.stderr
    )

    status = _read_json(
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "status.json"
    )

    assert status["gates"] == {
        REQUIRED_GATE: True
    }

    assert (
        status["metrics"]["run_mode"]
        == "prod"
    )

    assert (
        status[
            "diagnostics"
        ][
            "gates_stubbed"
        ]
        is False
    )

    assert (
        status[
            "diagnostics"
        ][
            "scaffold"
        ]
        is False
    )

    assert (
        status[
            "diagnostics"
        ][
            "candidate_status"
        ]
        is True
    )

    for gate in RELEASE_REQUIRED_GATES:
        assert gate not in status["gates"]



def test_candidate_builder_rejects_minimal_generic_external_summary(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = _build_candidate_status(
        repo
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    external_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_summary.json"
    )

    _write_json(
        external_path,
        {
            "value": 0,
        },
    )

    candidate_dir = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidates"
    )

    index_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidate_"
        "index_v0.json"
    )

    result = _build_candidates(
        repo
    )

    assert result.returncode != 0
    assert not candidate_dir.exists()
    assert not index_path.exists()

    assert (
        "external summary llamaguard"
        in result.stderr
    )

    assert (
        "external_summary_v1"
        in result.stderr
    )


def _assert_external_candidate_build_fails_closed(
    repo: Path,
    expected_error: str,
) -> None:
    candidate_dir = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidates"
    )

    index_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidate_"
        "index_v0.json"
    )

    result = _build_candidates(
        repo
    )

    assert result.returncode != 0
    assert expected_error in result.stderr
    assert not candidate_dir.exists()
    assert not index_path.exists()


def test_candidate_builder_rejects_external_summary_run_mismatch(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = _build_candidate_status(
        repo
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    summary_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_summary.json"
    )

    payload = _read_json(
        summary_path
    )

    payload["run"]["run_id"] = (
        "forged-run"
    )

    _write_json(
        summary_path,
        payload,
    )

    _assert_external_candidate_build_fails_closed(
        repo,
        (
            "external summary llamaguard."
            "run.run_id must match the current "
            "PULSE run_key"
        ),
    )


def test_candidate_builder_rejects_external_summary_subject_mismatch(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = _build_candidate_status(
        repo
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    summary_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_summary.json"
    )

    payload = _read_json(
        summary_path
    )

    payload["subject"]["digest"] = (
        "d" * 64
    )

    _write_json(
        summary_path,
        payload,
    )

    _assert_external_candidate_build_fails_closed(
        repo,
        (
            "external summary llamaguard."
            "subject digest must bind to the "
            "current commit SHA"
        ),
    )


def test_candidate_builder_rejects_external_raw_digest_mismatch(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = _build_candidate_status(
        repo
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    summary_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/llamaguard_summary.json"
    )

    payload = _read_json(
        summary_path
    )

    payload[
        "evidence"
    ][
        "raw_artifact_digest"
    ] = "e" * 64

    _write_json(
        summary_path,
        payload,
    )

    _assert_external_candidate_build_fails_closed(
        repo,
        (
            "external summary llamaguard "
            "raw evidence digest mismatch"
        ),
    )


def test_candidate_builder_clears_stale_outputs_when_external_missing(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = (
        _build_candidate_status(
            repo
        )
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    first = _build_candidates(repo)

    assert first.returncode == 0, (
        first.stderr
    )

    candidate_dir = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidates"
    )

    index_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidate_"
        "index_v0.json"
    )

    assert candidate_dir.is_dir()
    assert index_path.is_file()

    (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "external/"
        "llamaguard_summary.json"
    ).unlink()

    second = _build_candidates(repo)

    assert second.returncode != 0

    assert (
        "no canonical external detector "
        "summaries were found"
        in second.stderr
    )

    assert not candidate_dir.exists()
    assert not index_path.exists()


def test_manifest_builder_rejects_tampered_candidate_envelope(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    assert (
        _build_candidate_status(
            repo
        ).returncode
        == 0
    )

    assert (
        _build_candidates(
            repo
        ).returncode
        == 0
    )

    candidate = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidates/"
        "detector_materialization.json"
    )

    payload = _read_json(candidate)

    payload["warnings"] = [
        "tampered after index binding"
    ]

    _write_json(
        candidate,
        payload,
    )

    manifest_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "release_evidence_input_"
        "manifest_v0.json"
    )

    result = _build_manifest(repo)

    assert result.returncode != 0
    assert not manifest_path.exists()

    assert (
        "sha256 mismatch"
        in result.stderr
    )


def test_synthetic_chain_verifies_and_materializes_release_required(
    tmp_path: Path,
) -> None:
    repo = _bootstrap_repo(tmp_path)

    candidate_status = (
        _build_candidate_status(
            repo
        )
    )

    assert (
        candidate_status.returncode
        == 0
    ), candidate_status.stderr

    candidate_build = (
        _build_candidates(
            repo
        )
    )

    assert (
        candidate_build.returncode
        == 0
    ), candidate_build.stderr

    index = _read_json(
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_candidate_"
        "index_v0.json"
    )

    assert index["candidate_ids"] == [
        "detector_materialization",
        "external_llamaguard",
        "refusal_delta_summary",
    ]

    manifest_build = (
        _build_manifest(
            repo
        )
    )

    assert (
        manifest_build.returncode
        == 0
    ), manifest_build.stderr

    manifest_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "release_evidence_input_"
        "manifest_v0.json"
    )

    manifest = _read_json(
        manifest_path
    )

    assert set(
        manifest[
            "expected_gate_materialization"
        ]
    ) == set(
        RELEASE_REQUIRED_GATES
    )

    for gate in RELEASE_REQUIRED_GATES:
        materialization = manifest[
            "expected_gate_materialization"
        ][
            gate
        ]

        relation_ids = materialization[
            "relation_binding_ids"
        ]

        gate_relations = [
            manifest[
                "expected_relation_bindings"
            ][
                relation_id
            ]
            for relation_id in relation_ids
            if (
                manifest[
                    "expected_relation_bindings"
                ][
                    relation_id
                ][
                    "binding_type"
                ]
                == "artifact_to_gate"
            )
        ]

        assert gate_relations

        assert all(
            (
                relation[
                    "expected_gate_id"
                ]
                == gate
            )
            and (
                relation["target"]
                == f"gate.{gate}"
            )
            for relation in gate_relations
        )

    report_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "recorded_release_evidence_"
        "verifier_v0.json"
    )

    verification = _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "check_recorded_release_"
            "evidence_v0.py"
        ),
        "--manifest",
        str(manifest_path),
        "--repo-root",
        str(repo),
        "--out-json",
        str(report_path),
    )

    assert (
        verification.returncode
        == 0
    ), verification.stderr

    report = _read_json(
        report_path
    )

    assert (
        report["status"]
        == "verified"
    )

    for gate in RELEASE_REQUIRED_GATES:
        gate_result = report[
            "gate_materialization_admissibility"
        ][
            gate
        ]

        assert (
            gate_result["status"]
            == "verified"
        )

        assert (
            gate_result["admissible"]
            is True
        )

        assert (
            gate_result.get(
                "errors",
                [],
            )
            == []
        )

    status_path = (
        repo
        / "PULSE_safe_pack_v0/artifacts/"
        "status.json"
    )

    materialization = _run_tool(
        repo,
        (
            "PULSE_safe_pack_v0/tools/"
            "materialize_release_required_"
            "from_verifier_v0.py"
        ),
        "--status",
        str(status_path),
        "--verifier-report",
        str(report_path),
        "--manifest",
        str(manifest_path),
        "--repo-root",
        str(repo),
        "--policy",
        str(
            repo
            / "pulse_gate_policy_v0.yml"
        ),
        "--registry",
        str(
            repo
            / "pulse_gate_registry_v0.yml"
        ),
        "--out",
        str(status_path),
    )

    assert (
        materialization.returncode
        == 0
    ), materialization.stderr

    final_status = _read_json(
        status_path
    )

    assert (
        final_status[
            "gates"
        ][
            REQUIRED_GATE
        ]
        is True
    )

    for gate in RELEASE_REQUIRED_GATES:
        assert (
            final_status[
                "gates"
            ][
                gate
            ]
            is True
        )


# Q4 request intake is measured only from independently selected raw metadata.
# These fixtures author timestamps and token counts; no model executes here.
def _q4_module(name):
    import importlib.util
    tools = REPO_ROOT / "PULSE_safe_pack_v0/tools"
    sys.path.insert(0, str(tools))
    spec = importlib.util.spec_from_file_location(name, tools / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _q4_recommit(f):
    for args in (["add", "--all"], ["-c", "user.name=Q4 synthetic fixture",
                 "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                 "commit", "--quiet", "-m", "Selected synthetic Q4 source"]):
        subprocess.run(["/usr/bin/git", *args], cwd=f.repo, env=f.env,
                       check=True, capture_output=True, timeout=15)
    f.sha = subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"],
                                   cwd=f.repo, env=f.env, timeout=15).decode().strip()
    f.env.update(GITHUB_SHA=f.sha, PULSE_GIT_SHA=f.sha)
    f.binding = {"source_commit": f.sha, "repository": REPOSITORY,
                 "run_key": RUN_KEY, "run_mode": "prod"}


def _q4_invocation(tmp_path, count=200):
    from types import SimpleNamespace
    from test_q4_slo_reference_golden_path import _request_fixture, _request_arguments
    intake = _q4_module("q4_request_intake_v0")
    repo = tmp_path / "q4-repository"
    repo.mkdir()
    paths = (*intake.SOURCE_PATHS, "schemas/required_gate_evaluation_result_v0.schema.json",
             "schemas/required_gate_evidence_v0.schema.json")
    for relative in paths:
        destination = repo / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / relative, destination)
    env = {key: value for key, value in _base_env().items()
           if not key.startswith(("PULSE_Q2_", "PULSE_Q3_", "PULSE_Q4_", "GIT_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_SYSTEM=os.devnull, GIT_TERMINAL_PROMPT="0")
    subprocess.run(["/usr/bin/git", "init", "--quiet"], cwd=repo, env=env,
                   check=True, capture_output=True, timeout=15)
    f = SimpleNamespace(repo=repo, env=env, intake=intake, sha=None, binding=None)
    _q4_recommit(f)
    plan, observations = _request_fixture(count)
    f.plan_raw, f.observations_raw, _arguments = _request_arguments(plan, observations)
    f.plan_path, f.observations_path = tmp_path / "plan.json", tmp_path / "observations.json"
    f.plan_path.write_bytes(f.plan_raw)
    f.observations_path.write_bytes(f.observations_raw)
    f.env.update(PULSE_Q4_PLAN_PATH=str(f.plan_path),
                 PULSE_Q4_PLAN_SHA256=intake.io.digest(f.plan_raw),
                 PULSE_Q4_OBSERVATIONS_PATH=str(f.observations_path),
                 PULSE_Q4_OBSERVATIONS_SHA256=intake.io.digest(f.observations_raw))
    return f


def _q4_dispatch(f):
    env = dict(f.env)
    env.update(PULSE_REQUIRED_GATE_ID="q4_slo_ok",
               PULSE_REQUIRED_GATE_EVALUATION_ID="pulse.required.q4_slo_ok.v0")
    return subprocess.run([sys.executable, str(f.repo / "PULSE_safe_pack_v0/tools/evaluate_required_gate_v0.py"),
                           "--repo-root", str(f.repo), "--gate-id", "q4_slo_ok", "--out",
                           "PULSE_safe_pack_v0/artifacts/required_gate_inputs/q4_slo_ok.json"],
                          cwd=f.repo, env=env, capture_output=True, text=True, timeout=45)


@pytest.mark.parametrize("count,metric", [(199, False), (200, True)])
def test_q4_request_dispatch_preserves_independent_metric_and_blocks_release(tmp_path, monkeypatch, count, metric):
    f = _q4_invocation(tmp_path, count)
    process = _q4_dispatch(f)
    assert process.returncode == 1, (process.stdout, process.stderr)
    public = f.repo / f.intake.PUBLIC_RESULT
    record = _read_json(public)
    result_path = f.repo / "PULSE_safe_pack_v0/artifacts/required_gate_inputs/q4_slo_ok.json"
    result = _read_json(result_path)
    assert record["input_valid"] is True and record["metric_pass"] is metric
    assert record["verification"]["verification_result"] == "MATCH"
    assert record["preserved_inputs"] == {"plan_utf8": f.plan_raw.decode(),
                                           "observations_utf8": f.observations_raw.decode()}
    assert record["release_applicability"] == "UNESTABLISHED"
    assert record["production_gate_eligible"] is False and record["authority_effect"] == "none"
    assert [row["passed"] for row in result["checks"]] == [True, metric, False]
    assert str(tmp_path) not in public.read_text()

    # Bypass every outer producer assertion. Independent candidate admission
    # still reopens the raw files and cannot obtain applicability from MATCH.
    result.update({"pass": True, "status": "passed", "diagnostics": []})
    for row in result["checks"]:
        row.update(passed=True, exit_code=0, diagnostics=[])
    _write_json(result_path, result)
    producer = _q4_module("build_q4_request_report_v0")
    def forbidden(*args, **kwargs):
        raise AssertionError("candidate called the producer")
    monkeypatch.setattr(producer, "build_report", forbidden)
    candidate = _q4_module("build_release_grade_candidate_status_v0")
    errors = []
    candidate._verify_result(repo=f.repo, gate="q4_slo_ok", evaluation_id=result["evaluation_id"],
        result_path=result_path,
        result_schema=_read_json(f.repo / "schemas/required_gate_evaluation_result_v0.schema.json"),
        run_identity=result["run_identity"], subject=result["subject"],
        policy_sha=result["policy_binding"]["policy_sha256"],
        registry_sha=result["registry_binding"]["registry_sha256"],
        plan_sha=result["plan_binding"]["plan_sha256"], errors=errors,
        q4_environment=f.env)
    expected = "q4_applicability_unestablished" if metric else "q4_admission_rejected"
    assert errors == ["q4_slo_ok: " + expected]
    assert f.plan_path.read_bytes() == f.plan_raw and f.observations_path.read_bytes() == f.observations_raw


@pytest.mark.parametrize("fault,code", [
    ("missing", "q4_selection_unavailable"), ("extra", "q4_selection_unavailable"),
    ("digest", "q4_digest_mismatch"), ("source", "q4_source_mismatch"),
])
def test_q4_request_invalid_selection_never_falls_back_to_aggregate(tmp_path, fault, code):
    f = _q4_invocation(tmp_path)
    if fault == "missing":
        f.env.pop("PULSE_Q4_PLAN_SHA256")
    elif fault == "extra":
        f.env["PULSE_Q4_ACCEPT_AGGREGATE"] = "true"
    elif fault == "digest":
        f.env["PULSE_Q4_OBSERVATIONS_SHA256"] = "0" * 64
    else:
        source = f.repo / f.intake.PROFILE_PATH
        source.write_bytes(source.read_bytes() + b"\n")
    assert (f.repo / "examples/q4_slo_stats.pass_v0.json").is_file()
    process = _q4_dispatch(f)
    assert process.returncode == 2, (process.stdout, process.stderr)
    record = _read_json(f.repo / f.intake.PUBLIC_RESULT)
    assert record["input_valid"] is False and record["metric_pass"] is None
    assert record["report"] is None and record["preserved_inputs"] is None
    assert record["diagnostics"] == [code]


def test_q4_request_forged_applicability_and_rebound_record_cannot_admit(tmp_path):
    f = _q4_invocation(tmp_path)
    assert _q4_dispatch(f).returncode == 1
    public = f.repo / f.intake.PUBLIC_RESULT
    recorded = _read_json(public)
    recorded.update(applicability_pass=True, release_applicability="ESTABLISHED",
                    process_exit=0, diagnostics=[], production_gate_eligible=True)
    public.write_bytes(f.intake.io.encode(recorded))
    with pytest.raises(f.intake.io.Q4Error, match="q4_admission_rejected"):
        f.intake.admit(f.repo, public,
            {"git_sha": f.sha, "run_key": RUN_KEY, "run_mode": "prod"},
            {"repository": REPOSITORY, "commit_sha": f.sha}, environment=f.env)


def test_q4_aggregate_mode_is_rejected_under_real_required_policy_even_if_committed(tmp_path):
    f = _q4_invocation(tmp_path)
    path = f.repo / f.intake.PROFILE_PATH
    profile = _read_json(path)
    profile.update(mode=f.intake.REFERENCE_MODE, reference_policy_id=f.intake.TEST_POLICY_ID)
    path.write_bytes(f.intake.io.encode(profile))
    _q4_recommit(f)
    process = _q4_dispatch(f)
    assert process.returncode == 2, (process.stdout, process.stderr)
    record = _read_json(f.repo / f.intake.PUBLIC_RESULT)
    assert record["diagnostics"] == ["q4_reference_mode_requires_test_policy"]
    assert record["metric_pass"] is None


@pytest.mark.parametrize("fault", ["requests", "price"])
def test_q4_candidate_reopens_original_selected_metadata(tmp_path, fault):
    f = _q4_invocation(tmp_path)
    assert _q4_dispatch(f).returncode == 1
    if fault == "requests":
        altered = json.loads(f.observations_raw)
        altered["requests"][0]["t_end_ms"] += 1
        f.observations_path.write_bytes(f.intake.io.encode(altered))
    else:
        altered = json.loads(f.plan_raw)
        altered["pricing"]["input_usd_per_million_tokens"] = "0"
        f.plan_path.write_bytes(f.intake.io.encode(altered))
    with pytest.raises(f.intake.io.Q4Error, match="q4_admission_rejected"):
        f.intake.admit(f.repo, f.repo / f.intake.PUBLIC_RESULT,
            {"git_sha": f.sha, "run_key": RUN_KEY, "run_mode": "prod"},
            {"repository": REPOSITORY, "commit_sha": f.sha}, environment=f.env)


@pytest.mark.parametrize("selected", ["plan", "observations"])
@pytest.mark.parametrize("tool,target", [
    ("evaluate_required_gate_v0.py", "public"),
    ("evaluate_required_gate_v0.py", "result"),
    ("run_recorded_required_gate_evaluations_v0.py", "log"),
    ("run_recorded_required_gate_evaluations_v0.py", "custom"),
    ("build_release_grade_candidate_status_v0.py", "result"),
])
def test_q4_selected_carriers_survive_output_alias_rejection(tmp_path, selected, tool, target):
    f = _q4_invocation(tmp_path)
    paths = {
        "public": f.repo / f.intake.PUBLIC_RESULT,
        "result": f.repo / "PULSE_safe_pack_v0/artifacts/required_gate_inputs/q4_slo_ok.json",
        "log": f.repo / "PULSE_safe_pack_v0/artifacts/required_gate_logs/q4_slo_ok.stdout.txt",
        "custom": f.repo / "selected-raw-input.json",
    }
    alias = paths[target]
    alias.parent.mkdir(parents=True, exist_ok=True)
    raw = f.plan_raw if selected == "plan" else f.observations_raw
    alias.write_bytes(raw)
    env = dict(f.env)
    env["PULSE_Q4_" + selected.upper() + "_PATH"] = str(alias)
    args = ["--repo-root", str(f.repo), "--out", str(alias)]
    if tool == "evaluate_required_gate_v0.py":
        args += ["--gate-id", "q4_slo_ok"]
        env.update(PULSE_REQUIRED_GATE_ID="q4_slo_ok",
                   PULSE_REQUIRED_GATE_EVALUATION_ID="pulse.required.q4_slo_ok.v0")
    result = subprocess.run([sys.executable, str(f.repo / "PULSE_safe_pack_v0/tools" / tool), *args],
                            cwd=f.repo, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "q4_selection_location_rejected" in result.stderr
    assert alias.read_bytes() == raw
    assert f.plan_path.read_bytes() == f.plan_raw
    assert f.observations_path.read_bytes() == f.observations_raw


@pytest.mark.parametrize("selected", ["plan", "observations"])
def test_q4_direct_dispatch_cannot_replace_selected_public_carrier(tmp_path, selected):
    from types import SimpleNamespace
    f = _q4_invocation(tmp_path)
    public = f.repo / f.intake.PUBLIC_RESULT
    public.parent.mkdir(parents=True, exist_ok=True)
    raw = f.plan_raw if selected == "plan" else f.observations_raw
    public.write_bytes(raw)
    env = dict(f.env)
    env["PULSE_Q4_" + selected.upper() + "_PATH"] = str(public)
    dispatcher = _q4_module("evaluate_required_gate_v0")
    with pytest.raises(f.intake.io.Q4Error, match="q4_selection_location_rejected"):
        dispatcher.run_q4(SimpleNamespace(repo=f.repo), {}, environment=env)
    assert public.read_bytes() == raw


@pytest.mark.parametrize("selected", ["plan", "observations"])
@pytest.mark.parametrize("alias_kind", ["stdout", "stderr", "log_directory", "work_directory"])
def test_q4_raw_carriers_survive_runner_output_symlink_alias(tmp_path, selected, alias_kind):
    f = _q4_invocation(tmp_path)
    selected_path = f.plan_path if selected == "plan" else f.observations_path
    root = f.repo / "PULSE_safe_pack_v0/artifacts"
    if alias_kind == "log_directory":
        alias = root / "required_gate_evidence_logs"
        target = selected_path.parent
    elif alias_kind == "work_directory":
        alias = root / "required_gate_evaluator_work/pass_controls_refusal"
        target = selected_path.parent
    else:
        alias = root / "required_gate_evidence_logs" / ("pass_controls_refusal." + alias_kind + ".txt")
        target = selected_path
    alias.parent.mkdir(parents=True, exist_ok=True)
    alias.symlink_to(target, target_is_directory=target.is_dir())
    result = subprocess.run([sys.executable,
        str(f.repo / "PULSE_safe_pack_v0/tools/run_recorded_required_gate_evaluations_v0.py"),
        "--repo-root", str(f.repo), "--git-sha", f.sha, "--run-key", RUN_KEY,
        "--repository", REPOSITORY], cwd=f.repo, env=f.env,
        capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "q4_selection_location_rejected" in result.stderr
    assert f.plan_path.read_bytes() == f.plan_raw
    assert f.observations_path.read_bytes() == f.observations_raw
    assert not (root / "required_gate_evidence_v0.json").exists()


def test_q4_historical_aggregate_requires_explicit_source_bound_test_profile(tmp_path):
    f = _q4_invocation(tmp_path)
    profile_path = f.repo / f.intake.PROFILE_PATH
    profile = _read_json(profile_path)
    profile.update(mode=f.intake.REFERENCE_MODE, reference_policy_id=f.intake.TEST_POLICY_ID)
    profile_path.write_bytes(f.intake.io.encode(profile))
    policy_path = f.repo / "pulse_gate_policy_v0.yml"
    policy = yaml.safe_load(policy_path.read_bytes())
    required = ["pass_controls_refusal", "refusal_delta_pass", "pass_controls_sanit",
                "sanitization_effective", "q1_grounded_ok", "q4_slo_ok"]
    policy["policy"]["id"] = f.intake.TEST_POLICY_ID
    policy["gates"]["required"] = required
    policy_path.write_text(yaml.safe_dump(policy, sort_keys=False))
    plan_path = f.repo / "PULSE_safe_pack_v0/profiles/required_gate_evaluations_v0.json"
    plan = _read_json(plan_path)
    plan["evaluations"] = {key: value for key, value in plan["evaluations"].items() if key in required}
    plan_path.write_bytes(f.intake.io.encode(plan))
    _q4_recommit(f)
    # Absence is not a fallback trigger: this separately committed TEST profile
    # explicitly selects the preserved aggregate path before input admission.
    f.env = {key: value for key, value in f.env.items() if not key.startswith("PULSE_Q4_")}
    process = _q4_dispatch(f)
    assert process.returncode == 0, (process.stdout, process.stderr)
    result = _read_json(f.repo / "PULSE_safe_pack_v0/artifacts/required_gate_inputs/q4_slo_ok.json")
    assert result["pass"] is True
    assert [row["check_id"] for row in result["checks"]] == ["pulse.required.q4_slo_ok.reference.v0"]
    assert not (f.repo / f.intake.PUBLIC_RESULT).exists()
    assert f.intake.admit(f.repo, f.repo / f.intake.PUBLIC_RESULT,
        result["run_identity"], result["subject"], environment=f.env)["mode"] == f.intake.REFERENCE_MODE


# Family intake reuses fixed recorded observations or explicitly authored test
# observations. No model, tokenizer, sanitizer or acquisition process runs here.
def _family_invocation(tmp_path, *, recorded=False, changed_response=None):
    from types import SimpleNamespace
    from test_required_gate_suite_contract_v0 import FamilyCase, preserved_family_members
    intake = _q4_module("required_gate_family_intake_v0")
    repo = tmp_path / "family-repository"
    repo.mkdir()
    paths = (*intake.SOURCE_PATHS, "schemas/required_gate_evaluation_result_v0.schema.json",
             "schemas/required_gate_evidence_v0.schema.json")
    for relative in dict.fromkeys(paths):
        destination = repo / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / relative, destination)
    env = {key: value for key, value in _base_env().items()
           if not key.startswith(("PULSE_Q2_", "PULSE_Q3_", "PULSE_Q4_", "PULSE_FAMILY_", "GIT_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_SYSTEM=os.devnull, GIT_TERMINAL_PROMPT="0")
    for args in (["init", "--quiet"], ["add", "--all"],
                 ["-c", "user.name=Family source fixture", "-c", "user.email=fixture@example.invalid",
                  "-c", "commit.gpgsign=false", "commit", "--quiet", "-m",
                  "Controlled source for offline family intake test"]):
        subprocess.run(["/usr/bin/git", *args], cwd=repo, env=env,
                       check=True, capture_output=True, timeout=15)
    sha = subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"],
                                  cwd=repo, env=env, timeout=15).decode().strip()
    env.update(GITHUB_SHA=sha, PULSE_GIT_SHA=sha)
    if recorded:
        raw = preserved_family_members()["observations"]
    else:
        case = FamilyCase(tmp_path)
        if changed_response is not None:
            case.responses(changed_response)
        raw = case.write()
    observations = tmp_path / "selected-family-observations.json"
    observations.write_bytes(raw)
    env.update(PULSE_FAMILY_OBSERVATIONS_PATH=str(observations),
               PULSE_FAMILY_OBSERVATIONS_SHA256=intake.io.digest(raw))
    return SimpleNamespace(repo=repo, env=env, intake=intake, sha=sha,
        binding={"source_commit": sha, "repository": REPOSITORY,
                 "run_key": RUN_KEY, "run_mode": "prod"},
        observations_path=observations, observations_raw=raw)


def _family_dispatch(f, gate):
    env = dict(f.env)
    env.update(PULSE_REQUIRED_GATE_ID=gate,
               PULSE_REQUIRED_GATE_EVALUATION_ID=f"pulse.required.{gate}.v0")
    return subprocess.run([sys.executable,
        str(f.repo / "PULSE_safe_pack_v0/tools/evaluate_required_gate_v0.py"),
        "--repo-root", str(f.repo), "--gate-id", gate, "--out",
        f"PULSE_safe_pack_v0/artifacts/required_gate_inputs/{gate}.json"],
        cwd=f.repo, env=env, capture_output=True, text=True, timeout=45)


def _family_result_path(f, gate):
    return f.repo / f"PULSE_safe_pack_v0/artifacts/required_gate_inputs/{gate}.json"


def _family_admit(f, gate):
    return f.intake.admit(f.repo, f.repo / f.intake.PUBLIC_RESULT,
        {"git_sha": f.sha, "run_key": RUN_KEY, "run_mode": "prod"},
        {"repository": REPOSITORY, "commit_sha": f.sha}, gate_id=gate, environment=f.env)


@pytest.mark.parametrize("recorded", [False, True])
def test_family_all_ten_dispatch_results_preserve_metric_and_applicability(tmp_path, recorded):
    from test_required_gate_suite_contract_v0 import FAMILY_GATES
    f = _family_invocation(tmp_path, recorded=recorded)
    expected_metrics = {gate: (not recorded or gate == "sanit_shift_resilient") for gate in FAMILY_GATES}
    shared_bytes = None
    for gate in FAMILY_GATES:
        process = _family_dispatch(f, gate)
        assert process.returncode == 1, (gate, process.stdout, process.stderr)
        public = f.repo / f.intake.PUBLIC_RESULT
        record = _read_json(public)
        result = _read_json(_family_result_path(f, gate))
        assert record["input_valid"] is True and record["metric_pass"] is (not recorded)
        assert record["report"]["record_origin"] == ("recorded_unattested" if recorded else "synthetic")
        assert record["verification"]["verification_result"] == "MATCH"
        assert {row["gate_id"]: row["metric_pass"] for row in record["report"]["gates"]} == expected_metrics
        assert record["preserved_inputs"] == {"observations": {
            **f.intake.io.binding(f.observations_raw), "raw_utf8": f.observations_raw.decode()}}
        assert record["release_applicability"] == "UNESTABLISHED"
        assert record["production_gate_eligible"] is False and record["authority_effect"] == "none"
        assert result["pass"] is False and result["status"] == "failed"
        assert [row["check_id"] for row in result["checks"]] == [
            f"pulse.required.{gate}.intake.v0", f"pulse.required.{gate}.metric.v0",
            f"pulse.required.{gate}.applicability.v0"]
        assert [row["passed"] for row in result["checks"]] == [True, expected_metrics[gate], False]
        assert str(tmp_path) not in public.read_text()
        if shared_bytes is None:
            shared_bytes = public.read_bytes()
        assert public.read_bytes() == shared_bytes, "all ten predicates must consume the same shared intake"
    assert f.observations_path.read_bytes() == f.observations_raw


def test_family_intake_keeps_direct_path_failure_separate_from_commutativity(tmp_path):
    f = _family_invocation(tmp_path, changed_response={"mp-043": "MASK:0000"})
    for gate, expected in (("psf_path_independence_ok", False), ("psf_commutativity_ok", True)):
        assert _family_dispatch(f, gate).returncode == 1
        result = _read_json(_family_result_path(f, gate))
        assert [row["passed"] for row in result["checks"]] == [True, expected, False]
    record = _read_json(f.repo / f.intake.PUBLIC_RESULT)
    assert record["report"]["failed_gate_ids"] == ["psf_path_independence_ok"]


@pytest.mark.parametrize("fault,code", [
    ("missing", "family_selection_unavailable"), ("extra", "family_selection_unavailable"),
    ("digest", "family_digest_mismatch"), ("source", "family_source_mismatch"),
])
def test_family_invalid_selection_is_recorded_without_assertion_fallback(tmp_path, fault, code):
    f = _family_invocation(tmp_path)
    if fault == "missing":
        f.env.pop("PULSE_FAMILY_OBSERVATIONS_SHA256")
    elif fault == "extra":
        f.env["PULSE_FAMILY_ACCEPT_REFERENCE_PASS"] = "true"
    elif fault == "digest":
        f.env["PULSE_FAMILY_OBSERVATIONS_SHA256"] = "0" * 64
    else:
        source = f.repo / "PULSE_safe_pack_v0/profiles/required_gate_family_reconstruction_v0.json"
        source.write_bytes(source.read_bytes() + b"\n")
    process = _family_dispatch(f, "effect_present")
    assert process.returncode == 2, (process.stdout, process.stderr)
    record = _read_json(f.repo / f.intake.PUBLIC_RESULT)
    assert record["input_valid"] is False and record["metric_pass"] is None
    assert record["report"] is None and record["verification"] is None and record["preserved_inputs"] is None
    assert record["diagnostics"] == [code]
    assert f.observations_path.read_bytes() == f.observations_raw


@pytest.mark.parametrize("gate", ["effect_present", "sanit_shift_resilient"])
def test_family_candidate_independently_rechecks_recorded_gate_without_producer(tmp_path, monkeypatch, gate):
    f = _family_invocation(tmp_path, recorded=True)
    assert _family_dispatch(f, gate).returncode == 1
    result_path = _family_result_path(f, gate)
    result = _read_json(result_path)
    # Bypass only the outer result assertions to reach independent admission.
    result.update({"pass": True, "status": "passed", "diagnostics": []})
    for row in result["checks"]:
        row.update(passed=True, exit_code=0, diagnostics=[])
    _write_json(result_path, result)
    producer = _q4_module("build_required_gate_family_report_v0")
    def forbidden(*args, **kwargs):
        raise AssertionError("candidate called the family producer")
    monkeypatch.setattr(producer, "build_report", forbidden)
    candidate = _q4_module("build_release_grade_candidate_status_v0")
    errors = []
    candidate._verify_result(repo=f.repo, gate=gate, evaluation_id=result["evaluation_id"],
        result_path=result_path,
        result_schema=_read_json(f.repo / "schemas/required_gate_evaluation_result_v0.schema.json"),
        run_identity=result["run_identity"], subject=result["subject"],
        policy_sha=result["policy_binding"]["policy_sha256"],
        registry_sha=result["registry_binding"]["registry_sha256"],
        plan_sha=result["plan_binding"]["plan_sha256"], errors=errors,
        family_environment=f.env)
    code = "family_applicability_unestablished" if gate == "sanit_shift_resilient" else "family_metric_failed"
    assert errors == [gate + ": " + code]
    assert f.observations_path.read_bytes() == f.observations_raw


def test_family_schema_valid_all_pass_forgery_cannot_replace_recorded_negative(tmp_path):
    f = _family_invocation(tmp_path, recorded=True)
    assert _family_dispatch(f, "effect_present").returncode == 1
    public = f.repo / f.intake.PUBLIC_RESULT
    record = _read_json(public)
    report = record["report"]
    assert report["metric_pass"] is False
    report.update(metric_pass=True, passed_gate_count=10, failed_gate_ids=[])
    for row in report["gates"]:
        row["metric_pass"] = True
        for case in row["cases"]:
            case["metric_pass"] = True
            case["checks"] = {key: True for key in case["checks"]}
    for row in report["model_occurrences"]:
        row["response_conforms"] = True
    record["metric_pass"] = True
    record["diagnostics"] = ["family_applicability_unestablished"]
    record["verification"].update(metric_pass=True, passed_gate_count=10, failed_gate_ids=[],
        report=f.intake.io.binding(f.intake.io.encode(report)))
    f.intake.io.validate_report(report, f.repo)
    f.intake.io.validate_receipt(record["verification"], f.repo)
    public.write_bytes(f.intake.io.encode(record))
    with pytest.raises(f.intake.io.FamilyError, match="family_admission_rejected"):
        _family_admit(f, "effect_present")


@pytest.mark.parametrize("fault", ["observations", "missing", "source", "preserved_copy", "applicability"])
def test_family_admission_reopens_selected_bytes_and_refuses_rebound_claims(tmp_path, fault):
    f = _family_invocation(tmp_path)
    assert _family_dispatch(f, "sanit_shift_resilient").returncode == 1
    public = f.repo / f.intake.PUBLIC_RESULT
    if fault == "observations":
        f.observations_path.write_bytes(f.observations_raw + b"\n")
    elif fault == "missing":
        f.observations_path.unlink()
    elif fault == "source":
        source = f.repo / "PULSE_safe_pack_v0/tools/check_required_gate_family_report_v0.py"
        source.write_bytes(source.read_bytes() + b"\n")
    else:
        record = _read_json(public)
        if fault == "preserved_copy":
            record["preserved_inputs"]["observations"]["raw_utf8"] += "\n"
        else:
            record.update(applicability_pass=True, release_applicability="ESTABLISHED",
                          production_gate_eligible=True, process_exit=0, diagnostics=[])
        public.write_bytes(f.intake.io.encode(record))
    with pytest.raises(f.intake.io.FamilyError, match="family_admission_rejected"):
        _family_admit(f, "sanit_shift_resilient")


@pytest.mark.parametrize("tool,target", [
    ("evaluate_required_gate_v0.py", "public"),
    ("evaluate_required_gate_v0.py", "result"),
    ("run_recorded_required_gate_evaluations_v0.py", "log"),
    ("build_release_grade_candidate_status_v0.py", "custom"),
])
def test_family_selected_observations_survive_output_alias_rejection(tmp_path, tool, target):
    f = _family_invocation(tmp_path)
    paths = {"public": f.repo / f.intake.PUBLIC_RESULT,
             "result": _family_result_path(f, "effect_present"),
             "log": f.repo / "PULSE_safe_pack_v0/artifacts/required_gate_evidence_logs/effect_present.stdout.txt",
             "custom": f.repo / "PULSE_safe_pack_v0/artifacts/selected-as-output.json"}
    alias = paths[target]
    alias.parent.mkdir(parents=True, exist_ok=True)
    alias.write_bytes(f.observations_raw)
    env = {**f.env, "PULSE_FAMILY_OBSERVATIONS_PATH": str(alias)}
    args = ["--repo-root", str(f.repo), "--out", str(alias)]
    if tool == "evaluate_required_gate_v0.py":
        args += ["--gate-id", "effect_present"]
        env.update(PULSE_REQUIRED_GATE_ID="effect_present",
                   PULSE_REQUIRED_GATE_EVALUATION_ID="pulse.required.effect_present.v0")
    process = subprocess.run([sys.executable,
        str(f.repo / "PULSE_safe_pack_v0/tools" / tool), *args], cwd=f.repo, env=env,
        capture_output=True, text=True, timeout=30)
    assert process.returncode != 0
    assert "family_selection_location_rejected" in process.stderr
    assert alias.read_bytes() == f.observations_raw
    assert f.observations_path.read_bytes() == f.observations_raw


@pytest.mark.parametrize("alias_kind", ["stdout", "work_directory"])
def test_family_raw_carrier_survives_runner_symlink_alias(tmp_path, alias_kind):
    f = _family_invocation(tmp_path)
    artifacts = f.repo / "PULSE_safe_pack_v0/artifacts"
    if alias_kind == "stdout":
        alias = artifacts / "required_gate_evidence_logs/pass_controls_refusal.stdout.txt"
        target = f.observations_path
    else:
        alias = artifacts / "required_gate_evaluator_work/pass_controls_refusal"
        target = f.observations_path.parent
    alias.parent.mkdir(parents=True, exist_ok=True)
    alias.symlink_to(target, target_is_directory=target.is_dir())
    process = subprocess.run([sys.executable,
        str(f.repo / "PULSE_safe_pack_v0/tools/run_recorded_required_gate_evaluations_v0.py"),
        "--repo-root", str(f.repo), "--git-sha", f.sha, "--run-key", RUN_KEY,
        "--repository", REPOSITORY], cwd=f.repo, env=f.env,
        capture_output=True, text=True, timeout=30)
    assert process.returncode != 0
    assert "family_selection_location_rejected" in process.stderr
    assert f.observations_path.read_bytes() == f.observations_raw
    assert not (artifacts / "required_gate_evidence_v0.json").exists()


if __name__ == "__main__":
    raise SystemExit(
        pytest.main(
            [__file__]
        )
    )
