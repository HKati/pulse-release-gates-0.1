import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "build_normative_shadow_inventory_v0.py"


def run_builder(tmp_path: Path) -> tuple[dict, str]:
    out_json = tmp_path / "normative_shadow_inventory_v0.json"
    out_md = tmp_path / "normative_shadow_inventory_v0.md"

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--repo-root",
            str(REPO_ROOT),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ],
        check=True,
    )

    return json.loads(out_json.read_text(encoding="utf-8")), out_md.read_text(
        encoding="utf-8"
    )


def entry_by_path(inventory: dict, path: str) -> dict:
    for item in inventory["entries"]:
        if item["path"] == path:
            return item
    raise AssertionError(f"missing inventory entry: {path}")


def test_inventory_builder_outputs_json_and_markdown(tmp_path: Path) -> None:
    inventory, markdown = run_builder(tmp_path)

    assert inventory["schema_id"] == "pulse.normative_shadow_inventory.v0"
    assert inventory["schema_version"] == "0.1.0"
    assert inventory["entry_count"] == len(inventory["entries"])
    assert "Normative vs Shadow Inventory Report v0" in markdown


def test_inventory_classifies_pulse_ci_as_authority_workflow(tmp_path: Path) -> None:
    inventory, _markdown = run_builder(tmp_path)

    pulse_ci = entry_by_path(inventory, ".github/workflows/pulse_ci.yml")

    assert pulse_ci["carrier_class"] == "authority"
    assert pulse_ci["authority_impacting"] == "yes"
    assert pulse_ci["release_path_participation"] is True
    assert pulse_ci["required_gate_participation"] is True


def test_inventory_classifies_current_run_export_candidate_as_non_active_shadow(
    tmp_path: Path,
) -> None:
    inventory, _markdown = run_builder(tmp_path)
    workflow_path = (
        ".github/workflows/"
        "pulsemech_compute_current_run_export_candidate.yml"
    )
    candidate = entry_by_path(inventory, workflow_path)

    assert candidate["primary_role"] == (
        "non-active current-run compute candidate workflow"
    )
    assert candidate["carrier_class"] == "diagnostic_shadow"
    assert candidate["authority_impacting"] == "conditional"
    assert candidate["required_gate_participation"] is False
    assert candidate["attestation_participation"] is False
    assert candidate["release_path_participation"] is False
    assert "candidate-only" in candidate["authority_boundary"]
    assert "pre-authority" in candidate["authority_boundary"]
    assert "declared required gate" in candidate["authority_boundary"]
    assert "selected successful same-repository PULSE CI source run" in candidate[
        "reads_artifacts"
    ]
    assert "deterministic finalized current-run carrier" in candidate[
        "writes_artifacts"
    ]
    assert candidate["publishes_artifacts"] == [
        "candidate-only GitHub Actions artifact bundle"
    ]
    assert not [
        finding
        for finding in inventory["drift_findings"]
        if finding["path"] == workflow_path
    ]


def test_inventory_classifies_current_run_artifact_observed_candidate_as_non_active_shadow(
    tmp_path: Path,
) -> None:
    inventory, _markdown = run_builder(tmp_path)
    workflow_path = (
        ".github/workflows/"
        "pulsemech_compute_current_run_artifact_observed_candidate.yml"
    )
    candidate = entry_by_path(inventory, workflow_path)

    assert candidate["primary_role"] == (
        "current-run artifact-observed compute proof workflow"
    )
    assert candidate["carrier_class"] == "diagnostic_shadow"
    assert candidate["authority_impacting"] == "conditional"
    assert candidate["required_gate_participation"] is False
    assert candidate["attestation_participation"] is False
    assert candidate["release_path_participation"] is False

    authority_boundary = candidate["authority_boundary"]
    assert "Manual candidate-only" in authority_boundary
    assert "non-active" in authority_boundary
    assert "artifact-observed" in authority_boundary
    assert "pre-authority" in authority_boundary
    assert "recorded evidence" in authority_boundary
    assert "separate declared required gate" in authority_boundary

    assert candidate["reads_artifacts"] == [
        "selected successful same-repository Step 3F provider workflow run",
        "exact Step 3F current-run export candidate artifact",
        "verified current-run candidate-bundle intake",
        "exact current-run subject and protected control-plane components",
        (
            "finalized carrier, observed expectation, observed subject-input "
            "packet, policy, gate registry, schemas, and verifier inputs"
        ),
    ]
    assert candidate["writes_artifacts"] == [
        "artifact-observed compute-binding report",
        "deterministic current-run integration plan",
        "planned-observed relation",
        "candidate materializer report",
        "separate folded candidate status",
        "artifact-observed proof manifest and checksum-bound proof directory",
    ]
    assert candidate["publishes_artifacts"] == [
        "candidate-only artifact-observed GitHub Actions proof bundle"
    ]

    notes = candidate["notes"]
    for state in ("false", "missing", "partial", "unresolved"):
        assert state in notes
    for prohibited_effect in (
        "activating a gate",
        "compute budget",
        "runtime observation",
        "release decision",
        "release authority",
    ):
        assert prohibited_effect in notes

    assert not [
        finding
        for finding in inventory["drift_findings"]
        if finding["path"] == workflow_path
    ]


def test_inventory_classifies_bounded_execution_reference_as_non_active_shadow(
    tmp_path: Path,
) -> None:
    inventory, markdown = run_builder(tmp_path)
    workflow_path = (
        ".github/workflows/"
        "pulsemech_compute_bounded_execution_reference.yml"
    )
    reference = entry_by_path(inventory, workflow_path)

    assert reference["primary_role"] == (
        "non-active bounded-execution reference workflow"
    )
    assert reference["carrier_class"] == "diagnostic_shadow"
    assert reference["authority_impacting"] == "conditional"
    assert reference["required_gate_participation"] is False
    assert reference["attestation_participation"] is False
    assert reference["release_path_participation"] is False

    for boundary in (
        "Manual candidate-only",
        "non-active",
        "pre-authority",
        "controlled reference inputs",
        "not the primary production release path",
        "recorded evidence",
        "separate declared required gate",
    ):
        assert boundary in reference["authority_boundary"]

    assert reference["reads_artifacts"] == [
        "exact reviewed main source commit and protected control-plane sources",
        "exact repository, workflow, run, attempt, and checkout context",
        "ordered core_required policy output and gate registry",
        "prelaunch specification and controlled status/pending-state inputs",
        "plan-only integration request, component manifest, and plan",
    ]
    assert reference["writes_artifacts"] == [
        "prelaunch expectations and prepared source/input carrier",
        "bounded capture of three checker and three consumer processes",
        "bounded-reference subject-input packet and partial runtime packet",
        "artifact-only baseline and separate runtime-bound compute report",
        "planned-observed relation and separate non-active candidate state",
        "byte-identical reconstruction archives from two separate processes",
        "checksum-closed reference_capsule_v0.zip",
    ]
    assert reference["publishes_artifacts"] == [
        "non-active bounded-reference GitHub Actions artifact bundle"
    ]
    for note in (
        "Checker exits 0/1/2",
        "consumer ready/held",
        "not production release decisions or deployment admission",
        "Whole-packet coverage stays partial",
        "resources unavailable",
        "does not establish acquisition provenance",
        "observed-reference acceptance",
        "full Step 5 closure",
        "No resource measurement",
        "compute budget",
        "gate activation",
        "policy promotion",
        "authority_effect = none",
        "same_run_release_authority_eligible = false",
        "active_gate_eligible = false",
    ):
        assert note in reference["notes"]
    assert workflow_path in markdown
    assert not [
        finding
        for finding in inventory["drift_findings"]
        if finding["path"] == workflow_path
    ]


def test_inventory_classifies_whole_runtime_observation_reference_as_non_active_shadow(
    tmp_path: Path,
) -> None:
    inventory, markdown = run_builder(tmp_path)
    workflow_path = (
        ".github/workflows/"
        "pulsemech_compute_whole_runtime_observation_reference.yml"
    )
    reference = entry_by_path(inventory, workflow_path)

    assert reference["primary_role"] == (
        "non-active current-run whole-runtime observation reference workflow"
    )
    assert reference["carrier_class"] == "diagnostic_shadow"
    assert reference["authority_impacting"] == "conditional"
    assert reference["required_gate_participation"] is False
    assert reference["attestation_participation"] is False
    assert reference["release_path_participation"] is False

    for boundary in (
        "Manual owner-dispatched",
        "non-active observation and preservation workflow",
        "one exact PULSE CI subject",
        "one exact Step 3F provider",
        "outside subject totals",
        "neither participates in nor changes",
        "subject's existing release decision",
        "recorded evidence",
        "separate declared required gate",
    ):
        assert boundary in reference["authority_boundary"]

    assert reference["reads_artifacts"] == [
        (
            "exact reviewed main source commit and protected "
            "control-plane sources"
        ),
        (
            "independently validated Step 5C prelaunch plan and exact "
            "plan digest"
        ),
        (
            "one exact attempt-1 PULSE CI subject run and complete "
            "job/step metadata"
        ),
        (
            "selected exact subject terminal artifacts and their "
            "GitHub SHA-256 bindings"
        ),
        (
            "one exact attempt-1 Step 3F provider run and current-run "
            "candidate envelope"
        ),
        (
            "exact reference-workflow context and cross-job handoff "
            "bindings"
        ),
    ]

    assert reference["writes_artifacts"] == [
        "deterministic prepared Step 5C input carrier",
        "exact capture carrier without a verifier verdict",
        (
            "generic partial runtime-observation packet and existing-core "
            "derived outputs"
        ),
        "two byte-identical deterministic reconstruction archives",
        "verification_record_v0.json and SHA256SUMS",
        "checksum-closed reference_capsule_v0.zip",
    ]

    assert reference["publishes_artifacts"] == [
        "exact non-active verification-input handoff artifact",
        "verified non-active whole-runtime reference capsule artifact",
    ]

    for note in (
        "not host-wide tracing",
        "I and E may become complete only after independent verification",
        "R stays partial",
        "C stays not complete",
        "M stays unavailable",
        "generic runtime coverage stays partial",
        "outside subject totals",
        "does not alter the subject decision",
        "authority_effect = none",
        "same_run_release_authority_eligible = false",
        "active_gate_eligible = false",
    ):
        assert note in reference["notes"]

    assert workflow_path in markdown
    assert not [
        finding
        for finding in inventory["drift_findings"]
        if finding["path"] == workflow_path
    ]


def test_inventory_does_not_classify_renamed_bounded_reference_copies(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    workflows = repo / ".github" / "workflows"
    workflows.mkdir(parents=True)
    workflow_name = "pulsemech_compute_bounded_execution_reference.yml"
    original = (REPO_ROOT / ".github" / "workflows" / workflow_name).read_bytes()
    # Identical contents and display names do not extend the exact-path entry.
    alternate_names = (
        "pulsemech_compute_bounded_execution_reference_copy.yml",
        "pulsemech_compute_bounded_execution_reference.yaml",
        "Pulsemech_compute_bounded_execution_reference.yml",
    )
    for filename in alternate_names:
        (workflows / filename).write_bytes(original)

    inventory = run_builder_for_repo(repo, tmp_path)
    expected_paths = {".github/workflows/" + name for name in alternate_names}
    for path in expected_paths:
        assert entry_by_path(inventory, path)["primary_role"] == (
            "unclassified workflow"
        )
    assert {finding["path"] for finding in inventory["drift_findings"]} == expected_paths
    assert len(inventory["drift_findings"]) == len(expected_paths)
    for finding in inventory["drift_findings"]:
        assert finding["severity"] == "warning"
        assert finding["finding"] == (
            "workflow requires explicit carrier-role classification"
        )


def test_inventory_keeps_unknown_workflow_drift_beside_bounded_reference(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    workflows = repo / ".github" / "workflows"
    workflows.mkdir(parents=True)
    workflow_name = "pulsemech_compute_bounded_execution_reference.yml"
    (workflows / workflow_name).write_bytes(
        (REPO_ROOT / ".github" / "workflows" / workflow_name).read_bytes()
    )
    write_workflow(workflows / "unclassified_future_task.yml", name="Future task")

    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, ".github/workflows/" + workflow_name)[
        "primary_role"
    ] == "non-active bounded-execution reference workflow"
    assert inventory["drift_findings"] == [
        {
            "severity": "warning",
            "path": ".github/workflows/unclassified_future_task.yml",
            "finding": "workflow requires explicit carrier-role classification",
        }
    ]


def test_inventory_classifies_device_ledger_swift_as_non_authorizing_advisory(
    tmp_path: Path,
) -> None:
    inventory, _markdown = run_builder(tmp_path)
    workflow_path = ".github/workflows/pulsemech_ledger_swift.yml"
    workflow = entry_by_path(inventory, workflow_path)

    assert workflow["primary_role"] == (
        "device-ledger Swift implementation verification workflow"
    )
    assert workflow["carrier_class"] == "advisory"
    assert workflow["authority_impacting"] == "no"
    assert workflow["required_gate_participation"] is False
    assert workflow["attestation_participation"] is False
    assert workflow["release_path_participation"] is False
    assert workflow["publishes_artifacts"] == []

    assert "repository verification signals only" in workflow[
        "authority_boundary"
    ]
    assert "not recorded device-observation evidence" in workflow[
        "authority_boundary"
    ]
    assert "No real iPhone observation" in workflow["notes"]
    assert "authority effect" in workflow["notes"]

    assert not [
        finding
        for finding in inventory["drift_findings"]
        if finding["path"] == workflow_path
    ]


def test_inventory_classifies_check_gates_as_enforcement_carrier(tmp_path: Path) -> None:
    inventory, _markdown = run_builder(tmp_path)

    check_gates = entry_by_path(inventory, "PULSE_safe_pack_v0/tools/check_gates.py")

    assert check_gates["carrier_class"] == "enforcement"
    assert check_gates["authority_impacting"] == "yes"
    assert "literal true-only" in check_gates["authority_boundary"]


def test_inventory_classifies_quality_ledger_as_reader_carrier(tmp_path: Path) -> None:
    inventory, _markdown = run_builder(tmp_path)

    ledger = entry_by_path(inventory, "PULSE_safe_pack_v0/tools/render_quality_ledger.py")

    assert ledger["carrier_class"] == "reader"
    assert ledger["authority_impacting"] == "conditional"
    assert "Non-authorizing carrier" in ledger["authority_boundary"]


def test_inventory_includes_binding_and_verifier_carriers(tmp_path: Path) -> None:
    inventory, _markdown = run_builder(tmp_path)

    builder = entry_by_path(
        inventory,
        "PULSE_safe_pack_v0/tools/build_artifact_provenance_binding_v0.py",
    )
    verifier = entry_by_path(
        inventory,
        "PULSE_safe_pack_v0/tools/verify_artifact_provenance_binding_v0.py",
    )

    assert builder["carrier_class"] == "binding"
    assert verifier["carrier_class"] == "binding"
    assert builder["authority_impacting"] == "yes"
    assert verifier["authority_impacting"] == "yes"


def test_inventory_markdown_contains_authority_carrier_and_drift_section(
    tmp_path: Path,
) -> None:
    _inventory, markdown = run_builder(tmp_path)

    assert "status.json -> declared gate policy" in markdown
    assert "## Drift findings" in markdown


def run_builder_for_repo(repo_root: Path, tmp_path: Path) -> dict:
    out_json = tmp_path / "normative_shadow_inventory_v0.json"
    out_md = tmp_path / "normative_shadow_inventory_v0.md"

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--repo-root",
            str(repo_root),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ],
        check=True,
    )

    return json.loads(out_json.read_text(encoding="utf-8"))


def write_workflow(path: Path, *, name: str, body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(
            [
                f"name: {name}",
                "",
                "on:",
                "  pull_request:",
                "",
                "jobs:",
                "  check:",
                "    runs-on: ubuntu-latest",
                "    steps:",
                "      - name: Example",
                "        run: |",
                "          echo ok",
                *body.splitlines(),
                "",
            ]
        ),
        encoding="utf-8",
    )


def test_inventory_classifies_core_baseline_workflows_without_false_drift(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "core_baseline_capture.yml",
        name="Core Baseline Capture",
    )
    write_workflow(
        repo / ".github" / "workflows" / "core_baseline_check.yml",
        name="Core Baseline Check",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    capture = entry_by_path(inventory, ".github/workflows/core_baseline_capture.yml")
    check = entry_by_path(inventory, ".github/workflows/core_baseline_check.yml")

    assert capture["primary_role"] == "core baseline workflow"
    assert capture["carrier_class"] == "advisory"
    assert check["primary_role"] == "core baseline workflow"
    assert check["carrier_class"] == "advisory"
    assert inventory["drift_findings"] == []


def test_inventory_does_not_classify_publish_mentions_as_publication(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "release_check.yml",
        name="Release Check",
        body="          echo 'nothing to publish in this release check'",
    )
    write_workflow(
        repo / ".github" / "workflows" / "theory_overlay_v0.yml",
        name="Theory Overlay v0",
        body="          echo 'nothing to publish for this overlay'",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    release_check = entry_by_path(inventory, ".github/workflows/release_check.yml")
    theory_overlay = entry_by_path(inventory, ".github/workflows/theory_overlay_v0.yml")

    assert release_check["carrier_class"] == "advisory"
    assert release_check["primary_role"] == "release check workflow"

    assert theory_overlay["carrier_class"] == "diagnostic_shadow"
    assert theory_overlay["primary_role"] == "diagnostic / overlay workflow"


def test_inventory_includes_release_decision_materializer_when_present(
    tmp_path: Path,
) -> None:
    inventory, _markdown = run_builder(tmp_path)

    materializer = entry_by_path(
        inventory,
        "PULSE_safe_pack_v0/tools/materialize_release_decision.py",
    )

    assert materializer["primary_role"] == "release-decision materialization"
    assert materializer["carrier_class"] == "authority"
    assert materializer["authority_impacting"] == "yes"
    assert "release-decision labels" in materializer["authority_boundary"]


def test_inventory_has_no_unclassified_workflow_drift_for_current_repo(
    tmp_path: Path,
) -> None:
    inventory, _markdown = run_builder(tmp_path)

    unclassified = [
        finding
        for finding in inventory["drift_findings"]
        if finding["finding"] == "workflow requires explicit carrier-role classification"
    ]

    assert unclassified == []


def test_inventory_classifies_validate_status_as_status_contract_carrier(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "validate-status.yml",
        name="Validate Status",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    validate_status = entry_by_path(inventory, ".github/workflows/validate-status.yml")

    assert validate_status["primary_role"] == "status validation workflow"
    assert validate_status["carrier_class"] == "status_contract"
    assert validate_status["authority_impacting"] == "conditional"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_public_surface_audit_as_audit_carrier(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "public_surface_audit.yml",
        name="Public Surface Audit",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    audit = entry_by_path(inventory, ".github/workflows/public_surface_audit.yml")

    assert audit["primary_role"] == "public surface audit workflow"
    assert audit["carrier_class"] == "audit_preservation"
    assert audit["authority_impacting"] == "no"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_security_and_hygiene_workflows_without_drift(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(repo / ".github" / "workflows" / "dco.yml", name="DCO Check")
    write_workflow(
        repo / ".github" / "workflows" / "workflow_lint.yml",
        name="workflow-lint",
    )
    write_workflow(repo / ".github" / "workflows" / "gitleaks.yml", name="Gitleaks")
    write_workflow(
        repo / ".github" / "workflows" / "upload_sarif.yml",
        name="Upload SARIF",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    assert entry_by_path(inventory, ".github/workflows/dco.yml")["carrier_class"] == "advisory"
    assert entry_by_path(inventory, ".github/workflows/workflow_lint.yml")["carrier_class"] == "advisory"
    assert entry_by_path(inventory, ".github/workflows/gitleaks.yml")["carrier_class"] == "advisory"
    assert entry_by_path(inventory, ".github/workflows/upload_sarif.yml")["carrier_class"] == "advisory"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_publication_workflows_without_body_publish_false_positive(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "publish_report_pages.yml",
        name="Publish Report Pages",
    )
    write_workflow(
        repo / ".github" / "workflows" / "cancel_pages_deployment.yml",
        name="Cancel Pages Deployment",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    publish = entry_by_path(inventory, ".github/workflows/publish_report_pages.yml")
    cancel = entry_by_path(inventory, ".github/workflows/cancel_pages_deployment.yml")

    assert publish["carrier_class"] == "publication"
    assert publish["authority_impacting"] == "no"
    assert cancel["carrier_class"] == "publication"
    assert cancel["authority_impacting"] == "no"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_shadow_and_overlay_workflows_without_drift(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "theory_overlay_v0.yml",
        name="Theory Overlay v0",
        body="          echo 'nothing to publish for this overlay'",
    )
    write_workflow(
        repo / ".github" / "workflows" / "parameter_golf_shadow.yml",
        name="Parameter Golf Shadow",
    )
    write_workflow(
        repo / ".github" / "workflows" / "pulse_topology_demo.yml",
        name="Pulse Topology Demo",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    overlay = entry_by_path(inventory, ".github/workflows/theory_overlay_v0.yml")
    parameter_golf = entry_by_path(
        inventory,
        ".github/workflows/parameter_golf_shadow.yml",
    )
    topology = entry_by_path(inventory, ".github/workflows/pulse_topology_demo.yml")

    assert overlay["carrier_class"] == "diagnostic_shadow"
    assert parameter_golf["carrier_class"] == "diagnostic_shadow"
    assert topology["carrier_class"] == "diagnostic_shadow"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_pulse_pd_smoke_without_drift(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    write_workflow(
        repo / ".github" / "workflows" / "pulse_pd_smoke.yml",
        name="PULSE PD Smoke",
    )

    inventory = run_builder_for_repo(repo, tmp_path)

    pulse_pd = entry_by_path(inventory, ".github/workflows/pulse_pd_smoke.yml")

    assert pulse_pd["carrier_class"] == "diagnostic_shadow"
    assert pulse_pd["primary_role"] == "diagnostic / shadow workflow"
    assert pulse_pd["authority_impacting"] == "conditional"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_q2_preparation_without_authority(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    relative = ".github/workflows/q2_reference_acquisition_v0.yml"
    write_workflow(repo / relative, name="Q2 reference runtime preparation v0")
    for filename in ("acquire_q2_reference_inputs_v0.py", "check_q2_reference_capture_v0.py"):
        path = repo / "PULSE_safe_pack_v0" / "tools" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Synthetic inventory fixture, not an implementation.\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    workflow = entry_by_path(inventory, relative)
    assert workflow["primary_role"] == "non-active Q2 preparation, diagnostic and selected capture workflow"
    assert workflow["carrier_class"] == "diagnostic_shadow"
    assert workflow["authority_impacting"] == "no"
    for path in (relative, "PULSE_safe_pack_v0/tools/acquire_q2_reference_inputs_v0.py",
                 "PULSE_safe_pack_v0/tools/check_q2_reference_capture_v0.py"):
        item = entry_by_path(inventory, path)
        assert item["required_gate_participation"] is False
        assert item["attestation_participation"] is False
        assert item["release_path_participation"] is False
        assert item["authority_impacting"] == "no"
    assert inventory["drift_findings"] == []


def test_inventory_classifies_native_tools_without_promoting_authority(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    paths = ["PULSE_safe_pack_v0/tools/" + name for name in (
        "qualify_q2_reference_runtime_v0.py", "run_q2_reference_subject_v0.py",
        "check_q2_reference_qualification_v0.py")]
    for name in paths:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Synthetic inventory fixture only.\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    for name in paths:
        item = entry_by_path(inventory, name)
        assert item["carrier_class"] == "diagnostic_shadow"
        assert item["authority_impacting"] == "no"
        assert item["required_gate_participation"] is False
        assert item["attestation_participation"] is False
        assert item["release_path_participation"] is False
    assert inventory["drift_findings"] == []


def test_inventory_classifies_exact_q2_tokenizer_without_authority(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    relative = ".github/workflows/q2_release_host_tokenizer_verification_v0.yml"
    path = repo / relative; path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / relative).read_bytes())
    for filename in ("verify_q2_release_host_tokenizer_v0.py", "check_q2_release_host_tokenizer_v0.py"):
        tool = repo / "PULSE_safe_pack_v0/tools" / filename
        tool.parent.mkdir(parents=True, exist_ok=True)
        tool.write_text("# Explicit inventory fixture only.\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    for name in (relative, "PULSE_safe_pack_v0/tools/verify_q2_release_host_tokenizer_v0.py",
                 "PULSE_safe_pack_v0/tools/check_q2_release_host_tokenizer_v0.py"):
        item = entry_by_path(inventory, name)
        assert item["authority_impacting"] == "no" and item["carrier_class"] == "audit_preservation"
        assert item["required_gate_participation"] is False
        assert item["attestation_participation"] is False
        assert item["release_path_participation"] is False
    assert inventory["drift_findings"] == []


def test_inventory_rejects_changed_q2_tokenizer_authority_carrier(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    relative = ".github/workflows/q2_release_host_tokenizer_verification_v0.yml"
    path = repo / relative; path.parent.mkdir(parents=True)
    path.write_text((REPO_ROOT / relative).read_text() + "\n# materialize_release_decision\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, relative)["primary_role"] == "unclassified workflow"
    assert [r for r in inventory["drift_findings"] if r["path"] == relative]



def test_inventory_classifies_exact_q2_worker_without_authority(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    relative = ".github/workflows/q2_release_host_worker_verification_v0.yml"
    path = repo / relative; path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / relative).read_bytes())
    names = ("q2_release_host_worker_contract_v0.py", "verify_q2_release_host_worker_v0.py",
             "check_q2_release_host_worker_v0.py", "check_q2_release_host_worker_protocol_v0.py")
    for name in names:
        tool = repo / "PULSE_safe_pack_v0/tools" / name
        tool.parent.mkdir(parents=True, exist_ok=True)
        tool.write_text("# Explicit inert carrier fixture, no execution.\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    for name in (relative, *("PULSE_safe_pack_v0/tools/" + name for name in names)):
        item = entry_by_path(inventory, name)
        assert item["authority_impacting"] == "no" and item["carrier_class"] == "audit_preservation"
        assert item["required_gate_participation"] is False
        assert item["attestation_participation"] is False and item["release_path_participation"] is False
    assert inventory["drift_findings"] == []


def test_inventory_requires_review_for_changed_q2_worker_carrier(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    relative = ".github/workflows/q2_release_host_worker_verification_v0.yml"
    path = repo / relative; path.parent.mkdir(parents=True)
    path.write_text((REPO_ROOT / relative).read_text() + "\n# materialize_release_decision\n")
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, relative)["primary_role"] == "unclassified workflow"
    assert [r for r in inventory["drift_findings"] if r["path"] == relative]


def test_q3_native_carrier_exact_bytes_are_non_authorizing(tmp_path):
    inventory, _ = run_builder(tmp_path)
    item = entry_by_path(inventory, '.github/workflows/q3_reference_acquisition_v0.yml')
    assert item['authority_impacting'] == 'no'
    assert item['carrier_class'] == 'audit_preservation'
    assert not item['required_gate_participation']
    assert not item['attestation_participation']
    assert not item['release_path_participation']


def test_q3_native_carrier_changed_bytes_do_not_inherit_exemption(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location('q3_inventory_review', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    relative = '.github/workflows/q3_reference_acquisition_v0.yml'
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / relative).read_bytes() + b'\n# altered carrier\n')
    item = mod.classify_workflow(path, repo_root=tmp_path)
    assert item['authority_impacting'] == 'conditional'
    assert item['carrier_class'] == 'advisory'


def test_q3_continuation_carrier_exact_bytes_are_non_authorizing(tmp_path):
    inventory, _ = run_builder(tmp_path)
    relative = '.github/workflows/q3_reference_acquisition_v1.yml'
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'non-authorizing Q3 bounded continuation preflight and capture'
    assert item['authority_impacting'] == 'no'
    assert item['carrier_class'] == 'audit_preservation'
    assert not item['required_gate_participation']
    assert not item['attestation_participation']
    assert not item['release_path_participation']
    assert 'zero-generation preflight or bounded 203-task continuation' in item['authority_boundary']
    assert 'historical session remains incomplete' in item['notes']
    assert not [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


@pytest.mark.parametrize('fault', ['name', 'permission', 'trigger', 'retention',
                                 'newline', 'line_endings', 'symlink'])
def test_q3_continuation_changed_carrier_requires_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/q3_reference_acquisition_v1.yml'
    path = repo / relative
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / relative).read_bytes()
    replacements = {
        'name': (b'Q3 bounded continuation preflight and capture v1', b'Renamed Q3 continuation'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'retention': (b'retention-days: 30', b'retention-days: 90'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    else:
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert item['carrier_class'] == 'advisory'
    assert [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


def test_q3_continuation_exact_bytes_do_not_classify_another_path(tmp_path):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/other_q3_reference_acquisition_v1.yml'
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / '.github/workflows/q3_reference_acquisition_v1.yml').read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


def test_admission_verification_exact_carrier_has_no_release_authority(tmp_path):
    inventory, _ = run_builder(tmp_path)
    relative = '.github/workflows/pulsemech_admission_rejection_verification_v0.yml'
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'non-authorizing independent admission-rejection verification'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert not item['required_gate_participation']
    assert not item['attestation_participation']
    assert not item['release_path_participation']
    assert 'no subject dispatch, model inference or release admission' in item['authority_boundary']
    assert 'Historical rejection remains' in item['notes']
    assert not [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


@pytest.mark.parametrize('fault', ['name', 'permission', 'trigger', 'newline', 'line_endings', 'symlink', 'alias'])
def test_admission_verification_changed_carrier_requires_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    original_path = '.github/workflows/pulsemech_admission_rejection_verification_v0.yml'
    relative = (original_path.replace('/pulsemech_', '/other_pulsemech_')
                if fault == 'alias' else original_path)
    path = repo / relative
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / original_path).read_bytes()
    replacements = {
        'name': (b'PULSEmech independent admission-rejection verification v0', b'Renamed admission verification'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.write_bytes(original)
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


ENTRY_BUILD_WORKFLOW = '.github/workflows/required_gate_idempotence_entry_build_v0.yml'
ENTRY_BUILD_WORKFLOW_SHA256 = 'cff2855863498f015564318ce0adda218e62d6d204a96ced343a473452252e88'


def test_entry_build_exact_carrier_records_attestation_without_release_authority(tmp_path):
    assert hashlib.sha256((REPO_ROOT / ENTRY_BUILD_WORKFLOW).read_bytes()).hexdigest() == ENTRY_BUILD_WORKFLOW_SHA256
    inventory, _ = run_builder(tmp_path)
    item = entry_by_path(inventory, ENTRY_BUILD_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing fixed entry-build provenance workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is True
    assert item['release_path_participation'] is False
    assert 'no produced-entry or selected-runtime execution' in item['authority_boundary']
    assert 'original GitHub SLSA provenance bundle' in ' '.join(item['writes_artifacts'])
    assert 'github_build_provenance_verified=false' in item['notes']
    assert 'B2 remains incomplete' in item['notes']
    assert not [finding for finding in inventory['drift_findings'] if finding['path'] == ENTRY_BUILD_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'python', 'subject', 'verifier',
    'newline', 'line_endings', 'symlink',
])
def test_entry_build_changed_carrier_requires_exact_source_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / ENTRY_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / ENTRY_BUILD_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'PULSEmech idempotence entry build provenance v0', b'Renamed entry build'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'subject': (b'/input/evidence/record.json', b'/input/evidence/other.json'),
        'verifier': (b'--deny-self-hosted-runners --format json', b'--format json'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    else:
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, ENTRY_BUILD_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert [finding for finding in inventory['drift_findings'] if finding['path'] == ENTRY_BUILD_WORKFLOW]


@pytest.mark.parametrize('filename', [
    'other_required_gate_idempotence_entry_build_v0.yml',
    'required_gate_idempotence_entry_build_v0.yaml',
])
def test_entry_build_exact_bytes_do_not_classify_a_different_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/' + filename
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / ENTRY_BUILD_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert [finding for finding in inventory['drift_findings'] if finding['path'] == relative]


def test_entry_build_classification_does_not_hide_an_unclassified_neighbor(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / ENTRY_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / ENTRY_BUILD_WORKFLOW).read_bytes())
    other = '.github/workflows/unreviewed_neighbor.yml'
    write_workflow(repo / other, name='Unreviewed neighboring workflow')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, ENTRY_BUILD_WORKFLOW)['attestation_participation'] is True
    assert entry_by_path(inventory, other)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': other,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


TWO_SLOT_QUALIFICATION_WORKFLOW = (
    '.github/workflows/required_gate_idempotence_loader_two_slot_qualification_v0.yml'
)
TWO_SLOT_QUALIFICATION_WORKFLOW_SHA256 = (
    'b0b889a3b6b8f8fa863e3ffba295dd9c295254ea7fdddb2066017f8c5d1e59ef'
)


def test_two_slot_qualification_exact_carrier_attests_without_release_authority(tmp_path):
    original = (REPO_ROOT / TWO_SLOT_QUALIFICATION_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == TWO_SLOT_QUALIFICATION_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, TWO_SLOT_QUALIFICATION_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing synthetic loader two-slot qualification workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is True
    assert item['release_path_participation'] is False
    assert 'one fixed synthetic probe' in item['authority_boundary']
    assert 'no original-launcher or model execution' in item['authority_boundary']
    assert 'independent data-only replay' in item['authority_boundary']
    assert 'original GitHub attestation' in ' '.join(item['writes_artifacts'])
    assert '90-day retention' in ' '.join(item['publishes_artifacts'])
    assert 'Incomplete prefixes remain incomplete' in item['notes']
    assert 'physical execution authentication' in item['notes']
    assert 'future-host admission' in item['notes']
    assert 'metric_pass=null; authority_effect=none' in item['notes']
    assert 'keep #2879 open with its complete whole-runtime scope' in item['notes']
    assert TWO_SLOT_QUALIFICATION_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == TWO_SLOT_QUALIFICATION_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'action_pin', 'acknowledgement', 'source_guard',
    'acquisition_command', 'attestation_subject', 'retention', 'newline',
    'line_endings', 'symlink', 'directory',
])
def test_two_slot_qualification_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / TWO_SLOT_QUALIFICATION_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / TWO_SLOT_QUALIFICATION_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'PULSEmech loader two-slot qualification v0', b'Renamed two-slot qualification'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'action_pin': (b'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1',
                       b'actions/checkout@' + b'0' * 40),
        'acknowledgement': (b'QUALIFY_LOADER_TWO_SLOT_ONLY', b'QUALIFY_CHANGED'),
        'source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"',
                         b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_SHA"'),
        'acquisition_command': (b'tools/required_gate_idempotence_loader_two_slot_hosted_v0.py acquire',
                                b'tools/required_gate_idempotence_loader_two_slot_hosted_v0.py verify'),
        'attestation_subject': (b'/verified-binding.json', b'/other-binding.json'),
        'retention': (b'retention-days: 90', b'retention-days: 91'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        changed = original.replace(old, new)
        assert changed != original
        path.write_bytes(changed)
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, TWO_SLOT_QUALIFICATION_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': TWO_SLOT_QUALIFICATION_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'other_required_gate_idempotence_loader_two_slot_qualification_v0.yml',
    'required_gate_idempotence_loader_two_slot_qualification_v0.yaml',
])
def test_two_slot_qualification_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/' + filename
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / TWO_SLOT_QUALIFICATION_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': relative,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_two_slot_qualification_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / TWO_SLOT_QUALIFICATION_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / TWO_SLOT_QUALIFICATION_WORKFLOW).read_bytes())
    other = '.github/workflows/unreviewed_neighbor.yml'
    write_workflow(repo / other, name='Unreviewed neighboring workflow')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, TWO_SLOT_QUALIFICATION_WORKFLOW)['attestation_participation'] is True
    assert entry_by_path(inventory, other)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': other,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


LOADER_RESOLUTION_OBSERVATION_WORKFLOW = (
    '.github/workflows/required_gate_idempotence_loader_resolution_v0.yml'
)
LOADER_RESOLUTION_OBSERVATION_WORKFLOW_SHA256 = (
    'ef4b6622ef0443452062e872f8d960658f0647723677ca8c1e5d0f2f8b4b7f97'
)


def test_loader_resolution_observation_exact_carrier_attests_without_release_authority(tmp_path):
    original = (REPO_ROOT / LOADER_RESOLUTION_OBSERVATION_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == LOADER_RESOLUTION_OBSERVATION_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, LOADER_RESOLUTION_OBSERVATION_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing bounded original-loader resolution observation workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is True
    assert item['release_path_participation'] is False
    assert 'nine selected dependency returns and entry' in item['authority_boundary']
    assert 'no continuation after entry, model execution' in item['authority_boundary']
    assert 'fresh guard and two-slot' in item['authority_boundary']
    assert 'original GitHub attestation' in ' '.join(item['writes_artifacts'])
    assert '90-day retention' in ' '.join(item['publishes_artifacts'])
    assert 'Incomplete prefixes remain incomplete' in item['notes']
    assert 'physical execution authentication' in item['notes']
    assert 'future-host admission' in item['notes']
    assert 'metric_pass=null; authority_effect=none' in item['notes']
    assert 'keep #2879 open with its complete whole-runtime scope' in item['notes']
    assert LOADER_RESOLUTION_OBSERVATION_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == LOADER_RESOLUTION_OBSERVATION_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'action_pin', 'acknowledgement', 'source_guard',
    'acquisition_command', 'policy_selection', 'attestation_subject', 'retention', 'newline',
    'line_endings', 'symlink', 'directory',
])
def test_loader_resolution_observation_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / LOADER_RESOLUTION_OBSERVATION_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / LOADER_RESOLUTION_OBSERVATION_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'PULSEmech original loader resolution observation v0', b'Renamed loader resolution observation'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'action_pin': (b'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1',
                       b'actions/checkout@' + b'0' * 40),
        'acknowledgement': (b'OBSERVE_ORIGINAL_LOADER_NINE_RETURNS_AND_ENTRY_STOP_ONLY', b'QUALIFY_CHANGED'),
        'source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"',
                         b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_SHA"'),
        'acquisition_command': (b'tools/required_gate_idempotence_loader_resolution_hosted_v0.py acquire',
                                b'tools/required_gate_idempotence_loader_resolution_hosted_v0.py verify'),
        'policy_selection': (b'1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953', b'0' * 64),
        'attestation_subject': (b'/verified-binding.json', b'/other-binding.json'),
        'retention': (b'retention-days: 90', b'retention-days: 91'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        changed = original.replace(old, new)
        assert changed != original
        path.write_bytes(changed)
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, LOADER_RESOLUTION_OBSERVATION_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': LOADER_RESOLUTION_OBSERVATION_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'other_required_gate_idempotence_loader_resolution_v0.yml',
    'required_gate_idempotence_loader_resolution_v0.yaml',
])
def test_loader_resolution_observation_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/' + filename
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / LOADER_RESOLUTION_OBSERVATION_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': relative,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_loader_resolution_observation_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / LOADER_RESOLUTION_OBSERVATION_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / LOADER_RESOLUTION_OBSERVATION_WORKFLOW).read_bytes())
    other = '.github/workflows/unreviewed_neighbor.yml'
    write_workflow(repo / other, name='Unreviewed neighboring workflow')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, LOADER_RESOLUTION_OBSERVATION_WORKFLOW)['attestation_participation'] is True
    assert entry_by_path(inventory, other)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': other,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


RUNNER_AUDIT_SURVEY_WORKFLOW = ".github/workflows/b2_runner_audit_source_survey_v0.yml"


def test_runner_audit_source_survey_exact_workflow_has_diagnostic_scope(tmp_path):
    workflow = REPO_ROOT / RUNNER_AUDIT_SURVEY_WORKFLOW
    assert hashlib.sha256(workflow.read_bytes()).hexdigest() == "676619fc6a4516d4ad42934463ede737ea8207b0ca8487eb255e12f129d6e819"
    inventory, _ = run_builder(tmp_path)
    item = entry_by_path(inventory, RUNNER_AUDIT_SURVEY_WORKFLOW)
    assert item["name"] == "B2 runner audit source survey v0"
    assert item["primary_role"] == "non-authorizing read-only B2 runner audit source survey"
    assert item["carrier_class"] == "audit_preservation"
    assert item["authority_impacting"] == "no"
    assert not any(item[key] for key in (
        "required_gate_participation", "attestation_participation", "release_path_participation"))
    assert not any(f["path"] == RUNNER_AUDIT_SURVEY_WORKFLOW for f in inventory["drift_findings"])


@pytest.mark.parametrize("change", ["name", "new_bytes", "symlink", "directory", "alias"])
def test_runner_audit_source_survey_drift_requires_review(tmp_path, change):
    repo = tmp_path / "repo"
    path = repo / RUNNER_AUDIT_SURVEY_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / RUNNER_AUDIT_SURVEY_WORKFLOW).read_bytes()
    if change == "name":
        changed = original.replace(b"B2 runner audit source survey v0", b"B2 renamed survey", 1)
        assert changed != original
        path.write_bytes(changed)
    elif change == "new_bytes":
        path.write_bytes(original + b"\n")
    elif change == "symlink":
        target = repo / "saved.yml"
        target.write_bytes(original)
        path.symlink_to(target)
    elif change == "directory":
        path.mkdir()
    else:
        path = path.with_suffix(".yaml")
        path.write_bytes(original)

    inventory = run_builder_for_repo(repo, tmp_path)
    relative = path.relative_to(repo).as_posix()
    item = entry_by_path(inventory, relative)
    assert item["primary_role"] == "unclassified workflow"
    assert item["authority_impacting"] == "conditional"
    assert inventory["drift_findings"] == [{
        "severity": "warning", "path": relative,
        "finding": "workflow requires explicit carrier-role classification",
    }]


def test_runner_audit_source_survey_regressions_run_from_registered_inventory_suite():
    suite = REPO_ROOT / "tests/test_survey_b2_runner_audit_source_v0.py"
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(suite)],
        cwd=REPO_ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stdout


HOST_SURVEY_WORKFLOW = (
    '.github/workflows/required_gate_idempotence_containment_task_guard_host_survey_v0.yml'
)
HOST_SURVEY_WORKFLOW_SHA256 = (
    '493780abb5e30067812978a775303b8bcc1628a9f000c46c0177649c4a3a50f6'
)
HOST_SURVEY_CARRIER_FAULTS = (
    'name', 'permission', 'trigger', 'action_pin', 'acknowledgement',
    'source_guard', 'workflow_source_guard', 'owner_guard', 'attempt_guard',
    'runner', 'survey_command', 'record_digest_preservation', 'checker_command', 'checker_equality',
    'status_boundary', 'readiness_boundary', 'failure_preservation',
    'final_source_check', 'retention', 'newline', 'line_endings', 'symlink', 'directory',
)


def test_host_survey_exact_carrier_preserves_observations_without_authority(tmp_path):
    original = (REPO_ROOT / HOST_SURVEY_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == HOST_SURVEY_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, HOST_SURVEY_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing read-only containment task-guard host survey workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert 'read-only survey of one candidate host as provided' in item['authority_boundary']
    assert 'no compiler invocation, native probe, namespace creation, host-policy change' in item['authority_boundary']
    assert 'separate data-only checker processes' in ' '.join(item['writes_artifacts'])
    assert '90-day Actions retention' in ' '.join(item['publishes_artifacts'])
    assert 'historical survey cannot authorize a later host or boot' in item['notes']
    assert 'Incomplete observations remain incomplete' in item['notes']
    for boundary in (
        'namespace_birth_support=unknown', 'host_qualified=false',
        'native_execution_ready=false', 'execution_authorized=false',
        'independently_accepted_toolchain=false', 'b2_complete=false',
        'metric_pass=null', 'authority_effect=none',
        'keep #2879 open with its complete whole-runtime scope',
    ):
        assert boundary in item['notes']
    assert HOST_SURVEY_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == HOST_SURVEY_WORKFLOW]


@pytest.mark.parametrize('fault', HOST_SURVEY_CARRIER_FAULTS)
def test_host_survey_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / HOST_SURVEY_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / HOST_SURVEY_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'B2 containment task-guard host survey v0', b'Renamed candidate-host survey'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'action_pin': (b'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1',
                       b'actions/checkout@' + b'0' * 40),
        'acknowledgement': (b'OBSERVE_CONTAINMENT_TASK_GUARD_HOST_ONLY', b'QUALIFY_CONTAINMENT_TASK_GUARD_ONLY'),
        'source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"',
                         b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_SHA"'),
        'workflow_source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_WORKFLOW_SHA"',
                                  b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_WORKFLOW_SHA"'),
        'owner_guard': (b'test "$GITHUB_TRIGGERING_ACTOR" = HKati',
                        b'test "$GITHUB_TRIGGERING_ACTOR" != HKati'),
        'attempt_guard': (b'test "$GITHUB_RUN_ATTEMPT" = 1', b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'runner': (b'runs-on: ubuntu-24.04', b'runs-on: ubuntu-latest'),
        'survey_command': (b'tools/observe_required_gate_idempotence_containment_task_guard_host_v0.py',
                           b'tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py'),
        'record_digest_preservation': (b'printf \'%s\\n\' "$PULSE_SURVEY_RECORD_SHA256" > "$survey_root/record-sha256.txt"',
                                       b'true'),
        'checker_command': (b'tools/check_required_gate_idempotence_containment_task_guard_host_v0.py',
                            b'tools/observe_required_gate_idempotence_containment_task_guard_host_v0.py'),
        'checker_equality': (b'cmp -- "$survey_root/reports/report-1.json" "$survey_root/reports/report-2.json"',
                             b'true'),
        'status_boundary': (b'accepted_recorded_host_survey', b'accepted_scripted_host_survey'),
        'readiness_boundary': (b'if report.get(key) is not False:', b'if report.get(key) is not True:'),
        'failure_preservation': (b"if: always() && steps.prefix.outputs.root_created == 'true'",
                                 b"if: success() && steps.prefix.outputs.root_created == 'true'"),
        'final_source_check': (b'test -z "$PULSE_SOURCE_STATUS" || exit 1', b'test -z "$PULSE_SOURCE_STATUS" || true'),
        'retention': (b'retention-days: 90', b'retention-days: 91'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        changed = original.replace(old, new)
        assert changed != original
        path.write_bytes(changed)
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    elif fault == 'directory':
        path.mkdir()
    else:
        raise AssertionError(f'unhandled carrier fault: {fault}')
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, HOST_SURVEY_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': HOST_SURVEY_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'other_required_gate_idempotence_containment_task_guard_host_survey_v0.yml',
    'required_gate_idempotence_containment_task_guard_host_survey_v0.yaml',
])
def test_host_survey_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/' + filename
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / HOST_SURVEY_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, relative)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': relative,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_host_survey_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / HOST_SURVEY_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / HOST_SURVEY_WORKFLOW).read_bytes())
    other = '.github/workflows/unreviewed_neighbor.yml'
    write_workflow(repo / other, name='Unreviewed neighboring workflow')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, HOST_SURVEY_WORKFLOW)['primary_role'] == (
        'non-authorizing read-only containment task-guard host survey workflow'
    )
    assert entry_by_path(inventory, other)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': other,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_host_survey_scripted_regressions_run_from_registered_inventory_suite():
    """Run the companion suite while preserving the closed 190/41 manifests."""
    result = subprocess.run(
        [sys.executable, '-I', '-B', str(
            REPO_ROOT / 'tests/test_required_gate_idempotence_containment_task_guard_host_v0.py'
        )],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + '\n' + result.stderr


def test_task_probe_build_scripted_regressions_run_from_registered_inventory_suite():
    """Exercise the compile-only carrier without changing the closed manifests."""
    result = subprocess.run(
        [sys.executable, '-I', '-B', str(
            REPO_ROOT / 'tests/test_required_gate_idempotence_containment_task_probe_build_hosted_v0.py'
        )],
        cwd=REPO_ROOT,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + '\n' + result.stderr


TASK_PROBE_BUILD_WORKFLOW = (
    '.github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml'
)
TASK_PROBE_BUILD_WORKFLOW_SHA256 = (
    '4208b346b72e990e4f8342d5023e3ec94dae7b6352fcccdf18a6e84e1719e6c9'
)
TASK_PROBE_BUILD_CARRIER_FAULTS = (
    'name', 'permission', 'trigger', 'action_pin', 'acknowledgement',
    'source_guard', 'workflow_source_guard', 'owner_guard', 'attempt_guard',
    'runner', 'profile_selection', 'python_selection', 'compiler_selection',
    'build_policy_selection', 'prepare_command', 'prepare_success_prefix',
    'host_digest_preservation', 'compile_command', 'build_digest_preservation',
    'checker_command', 'checker_equality', 'source_final_guard', 'finish_guard',
    'endpoint_preservation', 'failure_preservation', 'retention',
    'newline', 'line_endings', 'symlink', 'directory',
)


def test_task_probe_build_exact_carrier_preserves_compile_only_boundary(tmp_path):
    original = (REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == TASK_PROBE_BUILD_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, TASK_PROBE_BUILD_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing containment task-probe compile-only build workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert 'unchanged fixed builder for two compile-only probe builds' in item['authority_boundary']
    assert 'no produced probe execution, native qualifier' in item['authority_boundary']
    assert 'original launcher or model execution' in item['authority_boundary']
    assert 'owner-selected limited host profile' in ' '.join(item['reads_artifacts'])
    assert 'fresh endpoint observations, including profile drift' in ' '.join(item['writes_artifacts'])
    assert 'separate data-only build-checker processes' in ' '.join(item['writes_artifacts'])
    assert 'externally retained original host/build digests' in ' '.join(item['writes_artifacts'])
    assert '90-day Actions retention' in ' '.join(item['publishes_artifacts'])
    assert 'does not authenticate physical compilation or source-to-binary semantics' in item['notes']
    assert 'fresh same-context selection and separate owner review' in item['notes']
    for boundary in (
        'namespace_birth_support=unknown', 'host_qualified=false',
        'probe_output_executed=false', 'native_qualification_performed=false',
        'native_execution_ready=false', 'execution_authorized=false',
        'independently_accepted_toolchain=false', 'compiler_closure_verified=false',
        'observer_runtime_closure_verified=false', 'b2_complete=false',
        'metric_pass=null', 'authority_effect=none',
        'keep #2879 open with its complete whole-runtime scope',
    ):
        assert boundary in item['notes']
    assert TASK_PROBE_BUILD_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == TASK_PROBE_BUILD_WORKFLOW]


@pytest.mark.parametrize('fault', TASK_PROBE_BUILD_CARRIER_FAULTS)
def test_task_probe_build_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / TASK_PROBE_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'B2 containment task-probe compile-only build v0', b'Renamed build carrier'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'action_pin': (b'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1',
                       b'actions/checkout@' + b'0' * 40),
        'acknowledgement': (b'BUILD_CONTAINMENT_TASK_PROBE_ONLY', b'QUALIFY_CONTAINMENT_TASK_GUARD_ONLY'),
        'source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"',
                         b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_SHA"'),
        'workflow_source_guard': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_WORKFLOW_SHA"',
                                  b'test "$EXPECTED_SOURCE_COMMIT" != "$GITHUB_WORKFLOW_SHA"'),
        'owner_guard': (b'test "$GITHUB_TRIGGERING_ACTOR" = HKati',
                        b'test "$GITHUB_TRIGGERING_ACTOR" != HKati'),
        'attempt_guard': (b'test "$GITHUB_RUN_ATTEMPT" = 1', b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'runner': (b'runs-on: ubuntu-24.04', b'runs-on: ubuntu-latest'),
        'profile_selection': (b'test "$ACCEPTED_HOST_PROFILE_SHA256" =',
                              b'test "$ACCEPTED_HOST_PROFILE_SHA256" !='),
        'python_selection': (b'e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f', b'0' * 64),
        'compiler_selection': (b'1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26', b'1' * 64),
        'build_policy_selection': (b'68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e', b'2' * 64),
        'prepare_command': (b'tools/prepare_required_gate_idempotence_containment_task_probe_build_host_v0.py prepare',
                            b'tools/prepare_required_gate_idempotence_containment_task_probe_build_host_v0.py finish'),
        'prepare_success_prefix': (b'if test "$PULSE_PREPARE_RC" -eq 0; then', b'if false; then'),
        'host_digest_preservation': (b'printf \'%s\\n\' "$PULSE_HOST_RECORD_SHA256" > "$build_root/host-record-sha256.txt"',
                                     b'true'),
        'compile_command': (b'tools/build_required_gate_idempotence_containment_task_probe_v0.py',
                            b'tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py'),
        'build_digest_preservation': (b'printf \'%s\\n\' "$PULSE_BUILD_RECORD_SHA256" > "$build_root/build-record-sha256.txt"',
                                      b'true'),
        'checker_command': (b'tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py build',
                            b'tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py select'),
        'checker_equality': (b'cmp -- "$build_root/reports/build-report-1.json" "$build_root/reports/build-report-2.json"',
                             b'true'),
        'source_final_guard': (b'test -z "$PULSE_SOURCE_STATUS" || exit 1',
                               b'test -z "$PULSE_SOURCE_STATUS" || true'),
        'finish_guard': (b"&& steps.source_final.outcome == 'success'", b"&& steps.source_final.outcome != 'success'"),
        'endpoint_preservation': (b'--endpoint-out-dir "$build_root/host-endpoint"',
                                  b'--endpoint-out-dir "$build_root/host"'),
        'failure_preservation': (b"if: always() && steps.prefix.outputs.root_created == 'true'",
                                 b"if: success() && steps.prefix.outputs.root_created == 'true'"),
        'retention': (b'retention-days: 90', b'retention-days: 91'),
        'line_endings': (b'\n', b'\r\n'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        changed = original.replace(old, new)
        assert changed != original
        path.write_bytes(changed)
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = repo / 'saved-workflow.txt'
        target.write_bytes(original)
        path.symlink_to(target)
    elif fault == 'directory':
        path.mkdir()
    else:
        raise AssertionError(f'unhandled carrier fault: {fault}')
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, TASK_PROBE_BUILD_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert item['required_gate_participation'] is False
    assert item['attestation_participation'] is False
    assert item['release_path_participation'] is False
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': TASK_PROBE_BUILD_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'other_required_gate_idempotence_containment_task_probe_build_v0.yml',
    'required_gate_idempotence_containment_task_probe_build_v0.yaml',
])
def test_task_probe_build_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/' + filename
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, relative)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': relative,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_task_probe_build_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / TASK_PROBE_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_bytes())
    other = '.github/workflows/unreviewed_neighbor.yml'
    write_workflow(repo / other, name='Unreviewed neighboring workflow')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, TASK_PROBE_BUILD_WORKFLOW)['primary_role'] == (
        'non-authorizing containment task-probe compile-only build workflow'
    )
    assert entry_by_path(inventory, other)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': other,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def task_probe_build_step_script(step_id):
    workflow = (REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_text(encoding='utf-8')
    step_start = workflow.index('        id: ' + step_id + '\n')
    script_start = workflow.index('        run: |\n', step_start) + len('        run: |\n')
    script_end = workflow.find('\n      - ', script_start)
    body = workflow[script_start:script_end if script_end >= 0 else None]
    assert all(not line.strip() or line.startswith('          ') for line in body.splitlines())
    return '\n'.join(line[10:] for line in body.splitlines()) + '\n'


def test_task_probe_build_workflow_gates_each_effect_and_successful_receipt():
    workflow = (REPO_ROOT / TASK_PROBE_BUILD_WORKFLOW).read_text(encoding='utf-8')
    assert workflow.index('        id: prefix\n') < workflow.index('        id: checkout\n')
    assert workflow.index('        id: python\n') < workflow.index('        id: prepare\n')
    compile_script = task_probe_build_step_script('compile')
    producer = 'tools/build_required_gate_idempotence_containment_task_probe_v0.py'
    assert workflow.count(producer) == 1
    assert compile_script.index('git rev-parse --verify HEAD') < compile_script.index(producer)
    assert compile_script.index('test -z "$PULSE_SOURCE_STATUS"') < compile_script.index(producer)
    assert compile_script.index('sha256sum -- "$PULSE_PYTHON"') < compile_script.index(producer)
    verify = task_probe_build_step_script('verify')
    checker = 'tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py build'
    assert workflow.count(checker) == 2
    assert verify.index('PULSE_CHECK_2_RC=0') > verify.index('check-1-exit-code.txt')
    assert verify.index('cmp -- ') > verify.index('check-2-exit-code.txt')
    assert 'test "$PULSE_CHECK_1_RC" -eq "$PULSE_CHECK_2_RC"' in verify
    assert workflow.index('        id: source_final\n') < workflow.index('        id: finish\n')
    assert ("if: always() && steps.prepare.outcome == 'success' && steps.compile.outcome == 'success' "
            "&& steps.verify.outcome == 'success' && steps.source_final.outcome == 'success'") in workflow
    finish = task_probe_build_step_script('finish')
    assert '--endpoint-out-dir "$build_root/host-endpoint"' in finish
    assert '--endpoint-out-report "$build_root/reports/host-endpoint.json"' in finish
    assert 'build-packet-exit-code.txt' in finish
    assert ("if: always() && steps.prefix.outputs.root_created == 'true'\n"
            "        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9") in workflow
    assert 'continue-on-error:' not in workflow
    for prohibited in ('actions/setup-python@', 'actions/attest', 'id-token: write',
                       'tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py',
                       'tools/generate_required_gate_idempotence_containment_task_guard_selection_v0.py'):
        assert prohibited not in workflow


@pytest.mark.parametrize('fault', [
    'complete', 'missing_record', 'missing_profile', 'missing_python', 'missing_compiler',
    'missing_report', 'empty_record', 'empty_report', 'symlink_record', 'symlink_profile',
    'symlink_python', 'symlink_compiler', 'symlink_report', 'symlink_host_directory',
    'existing_digest', 'nonzero_missing_report', 'nonzero_missing_record',
])
def test_task_probe_build_preparation_cannot_pass_with_missing_success_prefix(tmp_path, fault):
    """Execute only the real post-helper guard over inert, explicitly scripted files."""
    build_root = tmp_path / 'prefix'
    host_dir = build_root / 'host'
    host_dir.mkdir(parents=True)
    (build_root / 'reports').mkdir()
    output = tmp_path / 'github-output.txt'
    output.write_bytes(b'')
    paths = {
        'record': host_dir / 'host.json', 'profile': host_dir / 'profile.json',
        'python': host_dir / 'python.elf', 'compiler': host_dir / 'compiler.elf',
        'report': build_root / 'reports/host-preparation.json',
    }
    for path in paths.values():
        path.write_bytes(b'explicit scripted fixture; never executable\n')
    expected_digest = hashlib.sha256(paths['record'].read_bytes()).hexdigest()
    prepare_rc = 1 if fault.startswith('nonzero_') else 0
    mutation = fault.removeprefix('nonzero_')
    if mutation.startswith('missing_'):
        paths[mutation.removeprefix('missing_')].unlink()
    elif mutation.startswith('empty_'):
        paths[mutation.removeprefix('empty_')].write_bytes(b'')
    elif mutation == 'symlink_host_directory':
        target = build_root / 'saved-host'
        host_dir.rename(target)
        host_dir.symlink_to(target, target_is_directory=True)
    elif mutation.startswith('symlink_'):
        path = paths[mutation.removeprefix('symlink_')]
        target = tmp_path / 'scripted-target.txt'
        target.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(target)
    elif mutation == 'existing_digest':
        (build_root / 'host-record-sha256.txt').write_text('preserve earlier value\n', encoding='ascii')
    else:
        assert mutation == 'complete'
    script = task_probe_build_step_script('prepare')
    guard = script[script.index('PULSE_HOST_RECORD_SHA256=\n'):]
    result = subprocess.run(
        ['bash', '-c', 'set -euo pipefail\nset -o noclobber\n'
         'build_root="$1"\nGITHUB_OUTPUT="$2"\nPULSE_PREPARE_RC="$3"\n' + guard,
         'scripted-prefix-guard', str(build_root), str(output), str(prepare_rc)],
        cwd=tmp_path, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, timeout=10,
    )
    if fault == 'complete':
        assert result.returncode == 0, result.stdout + result.stderr
    else:
        assert result.returncode != 0
    if fault in ('complete', 'missing_report', 'nonzero_missing_report'):
        assert (build_root / 'host-record-sha256.txt').read_text(encoding='ascii') == expected_digest + '\n'
        assert output.read_text(encoding='ascii') == 'host_record_sha256=' + expected_digest + '\n'
    if fault in ('missing_record', 'nonzero_missing_record', 'symlink_record', 'symlink_host_directory'):
        assert not (build_root / 'host-record-sha256.txt').exists()
    if fault == 'existing_digest':
        assert (build_root / 'host-record-sha256.txt').read_text(encoding='ascii') == 'preserve earlier value\n'
    if fault.startswith('nonzero_'):
        assert result.returncode == 1


TASK_GUARD_CARRIERS = {
    'acquisition': {
        'path': '.github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v0.yml',
        'sha256': 'e2673b2b4d935adb189571b6f4c980ff8c4a37f57557710f9c4c884612193b4b',
        'role': 'non-authorizing selected native containment task-guard workflow',
    },
    'decision': {
        'path': '.github/workflows/required_gate_idempotence_containment_task_guard_decision_v0.yml',
        'sha256': '1def8c0ee3bce77cb2255b5df46cf276d5aa35383a70cf6aa2852a383e2c2102',
        'role': 'non-authorizing containment task-guard owner-decision workflow',
    },
}


@pytest.mark.parametrize('kind', TASK_GUARD_CARRIERS)
def test_task_guard_carrier_exact_path_bytes_and_non_release_scope(tmp_path, kind):
    carrier = TASK_GUARD_CARRIERS[kind]
    original = (REPO_ROOT / carrier['path']).read_bytes()
    assert hashlib.sha256(original).hexdigest() == carrier['sha256']
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, carrier['path'])
    assert item['primary_role'] == carrier['role']
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    for boundary in ('b2_complete=false', 'metric_pass=null', 'authority_effect=none',
                     'keep #2879 open with its complete whole-runtime scope'):
        assert boundary in item['notes']
    assert 'control-plane trust' in item['authority_boundary'] if kind == 'acquisition' else (
        'separately authenticates' in item['authority_boundary'])
    assert carrier['path'] in markdown
    assert not [f for f in inventory['drift_findings'] if f['path'] == carrier['path']]


@pytest.mark.parametrize('kind', TASK_GUARD_CARRIERS)
@pytest.mark.parametrize('fault', ['permission', 'owner', 'attempt', 'source', 'trigger',
                                  'newline', 'line_endings', 'symlink', 'directory'])
def test_task_guard_changed_carrier_requires_fresh_exact_review(tmp_path, kind, fault):
    carrier = TASK_GUARD_CARRIERS[kind]
    repo = tmp_path / 'repo'
    path = repo / carrier['path']
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / carrier['path']).read_bytes()
    replacements = {
        'permission': (b'contents: read', b'contents: write'),
        'owner': (b'test "$GITHUB_ACTOR" = HKati', b'test "$GITHUB_ACTOR" = somebody'),
        'attempt': (b'test "$GITHUB_RUN_ATTEMPT" = 1', b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'source': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"' if kind == 'acquisition'
                   else b'test "$TARGET_SOURCE_COMMIT" = "$GITHUB_SHA"', b'true'),
        'trigger': (b'workflow_dispatch:', b'push:'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, carrier['path'])
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': carrier['path'],
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('kind', TASK_GUARD_CARRIERS)
def test_task_guard_exact_bytes_at_unreviewed_path_remain_unknown(tmp_path, kind):
    repo = tmp_path / 'repo'
    relative = '.github/workflows/unreviewed_task_guard_' + kind + '.yml'
    path = repo / relative
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / TASK_GUARD_CARRIERS[kind]['path']).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, relative)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': relative,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_task_guard_workflow_retains_context_and_separates_credentials_and_decision():
    import re
    import yaml

    workflows = {
        kind: yaml.load((REPO_ROOT / value['path']).read_text(), Loader=yaml.BaseLoader)
        for kind, value in TASK_GUARD_CARRIERS.items()
    }
    acquisition = workflows['acquisition']
    decision = workflows['decision']
    assert set(acquisition['on']) == set(decision['on']) == {'workflow_dispatch'}
    assert set(acquisition['on']['workflow_dispatch']['inputs']) == {
        'expected_source_commit', 'acknowledgement'}
    assert set(decision['on']['workflow_dispatch']['inputs']) == {
        'target_run_id', 'target_run_attempt', 'target_source_commit', 'selection_sha256',
        'review_manifest_sha256', 'decision', 'acknowledgement'}
    assert decision['on']['workflow_dispatch']['inputs']['decision']['default'] == 'reject'
    assert set(acquisition['jobs']) == {'acquire'}
    job = acquisition['jobs']['acquire']
    assert job['timeout-minutes'] == '180'
    assert job['permissions'] == {'contents': 'read', 'actions': 'read'}
    assert acquisition['concurrency']['cancel-in-progress'] == 'false'
    assert 'GH_TOKEN' not in job['env']
    steps = job['steps']
    by_id = {s['id']: s for s in steps if 'id' in s}
    assert by_id['prepare']['timeout-minutes'] == '30'
    assert by_id['acquire']['timeout-minutes'] == '150'
    assert by_id['acquire']['env']['GH_TOKEN'] == '${{ github.token }}'
    assert {s['id'] for s in steps if 'GH_TOKEN' in s.get('env', {})} == {'publish', 'acquire'}
    assert steps.index(by_id['prefix']) < steps.index(by_id['checkout']) < steps.index(by_id['prepare'])
    assert (steps.index(by_id['prepare']) < steps.index(by_id['review'])
            < steps.index(by_id['publish']) < steps.index(by_id['acquire']))
    assert 'PREPARE_CONTAINMENT_TASK_GUARD_REVIEW_ONLY' in steps[0]['run']
    assert 'QUALIFY_CONTAINMENT_TASK_GUARD_ONLY' not in steps[0]['run']
    assert by_id['review']['with']['path'].endswith('/review/')
    assert 'always()' not in by_id['review'].get('if', '')
    assert '--review-artifact-id "$PULSE_REVIEW_ARTIFACT_ID"' in by_id['publish']['run']
    assert '--review-artifact-digest "$PULSE_REVIEW_ARTIFACT_DIGEST"' in by_id['publish']['run']
    prefix_seal = [s for s in steps if 'preserve-prefix' in s.get('run', '')]
    assert len(prefix_seal) == 1 and 'always()' in prefix_seal[0]['if']
    assert steps.index(by_id['acquire']) < steps.index(prefix_seal[0]) < steps.index(by_id['verify'])
    assert 'always()' in by_id['verify']['if']
    assert '--out "$verification_root/outer-verification.json"' in by_id['verify']['run']
    assert 'exit "$pulse_outer_rc"' in by_id['verify']['run']
    uploads = [s for s in steps if s.get('uses', '').startswith('actions/upload-artifact@')]
    assert len(uploads) == 3
    assert sum('always()' in s.get('if', '') for s in uploads) == 2
    for workflow in workflows.values():
        payload = json.dumps(workflow)
        assert 'secrets.' not in payload and 'contents: write' not in payload
        for wf_job in workflow['jobs'].values():
            for step in wf_job['steps']:
                if 'uses' in step:
                    assert re.fullmatch(r'actions/(checkout|upload-artifact)@[0-9a-f]{40}', step['uses'])
                if step.get('uses', '').startswith('actions/upload-artifact@'):
                    assert step['with']['overwrite'] == 'false'
                    assert step['with']['if-no-files-found'] == 'error'
                    assert step['with']['include-hidden-files'] == 'true'
                assert '${{ inputs.' not in step.get('run', '')
    decision_steps = decision['jobs']['decision']['steps']
    runs = '\n'.join(s.get('run', '') for s in decision_steps)
    assert 'QUALIFY_CONTAINMENT_TASK_GUARD_ONLY' in runs
    assert 'REJECT_CONTAINMENT_TASK_GUARD_ONLY' in runs
    assert 'carrier_v0.py decision' in runs
    for forbidden in ('run_required_gate_idempotence_containment_task_guard_attempt',
                      'qualify_required_gate_idempotence', 'build_required_gate_idempotence',
                      'await-and-run', 'GH_TOKEN'):
        assert forbidden not in runs


def test_task_guard_scripted_carrier_suites_run_from_registered_inventory_suite():
    """Keep the existing closed CI manifests and execute all new offline suites."""
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
         str(REPO_ROOT / 'tests/test_required_gate_idempotence_containment_task_guard_acquisition_v0.py'),
         str(REPO_ROOT / 'tests/test_required_gate_idempotence_containment_task_guard_carrier_v0.py'),
         str(REPO_ROOT / 'tests/test_required_gate_idempotence_containment_task_guard_acquisition_inputs_v0.py')],
        cwd=REPO_ROOT, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, timeout=180,
    )
    assert result.returncode == 0, result.stdout + '\n' + result.stderr


TASK_GUARD_V1_CARRIERS = {
    'acquisition': {
        'path': '.github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v1.yml',
        'sha256': '6e74cb81e0ead82d12720734f3a23db4bef04ce071c777d5e87b0250037b05b2',
        'role': 'non-authorizing selected native containment task-guard v1 workflow',
    },
    'decision': {
        'path': '.github/workflows/required_gate_idempotence_containment_task_guard_decision_v1.yml',
        'sha256': '88abad145dc8a58b018e8813c1960e2ce3e4d0b46f5c168232bfcb8d465e4477',
        'role': 'non-authorizing containment task-guard v1 owner-decision workflow',
    },
}


@pytest.mark.parametrize('kind', TASK_GUARD_V1_CARRIERS)
def test_task_guard_v1_exact_workflow_is_independently_reviewed_and_non_authorizing(tmp_path, kind):
    carrier = TASK_GUARD_V1_CARRIERS[kind]
    original = (REPO_ROOT / carrier['path']).read_bytes()
    assert hashlib.sha256(original).hexdigest() == carrier['sha256']
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, carrier['path'])
    assert item['primary_role'] == carrier['role']
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    for boundary in ('b2_complete=false', 'metric_pass=null', 'authority_effect=none',
                     'keep #2879 open with its complete whole-runtime scope'):
        assert boundary in item['notes']
    assert carrier['path'] in markdown
    assert not [f for f in inventory['drift_findings'] if f['path'] == carrier['path']]
    # Adding v1 must not erase or reinterpret the separately reviewed v0 route.
    historical = TASK_GUARD_CARRIERS[kind]
    assert entry_by_path(inventory, historical['path'])['primary_role'] == historical['role']
    assert hashlib.sha256((REPO_ROOT / historical['path']).read_bytes()).hexdigest() == historical['sha256']


@pytest.mark.parametrize('kind', TASK_GUARD_V1_CARRIERS)
@pytest.mark.parametrize('fault', ['permission', 'owner', 'attempt', 'source', 'trigger',
                                  'newline', 'line_endings', 'symlink', 'directory'])
def test_task_guard_v1_workflow_drift_requires_new_exact_review(tmp_path, kind, fault):
    carrier = TASK_GUARD_V1_CARRIERS[kind]
    repo = tmp_path / 'repo'
    path = repo / carrier['path']
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / carrier['path']).read_bytes()
    replacements = {
        'permission': (b'contents: read', b'contents: write'),
        'owner': (b'test "$GITHUB_ACTOR" = HKati', b'test "$GITHUB_ACTOR" = somebody'),
        'attempt': (b'test "$GITHUB_RUN_ATTEMPT" = 1', b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'source': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"' if kind == 'acquisition'
                   else b'test "$TARGET_SOURCE_COMMIT" = "$GITHUB_SHA"', b'true'),
        'trigger': (b'workflow_dispatch:', b'push:'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, carrier['path'])
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': carrier['path'],
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('kind', TASK_GUARD_V1_CARRIERS)
def test_task_guard_v1_workflow_cannot_borrow_a_reviewed_v0_identity(tmp_path, kind):
    repo = tmp_path / 'repo'
    carrier = TASK_GUARD_V1_CARRIERS[kind]
    path = repo / TASK_GUARD_CARRIERS[kind]['path']
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / carrier['path']).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, path.relative_to(repo).as_posix())['primary_role'] == 'unclassified workflow'
    assert len(inventory['drift_findings']) == 1


def test_task_guard_v1_workflow_keeps_exact_owner_decision_and_credential_boundary():
    import yaml

    workflows = {
        kind: yaml.load((REPO_ROOT / value['path']).read_text(), Loader=yaml.BaseLoader)
        for kind, value in TASK_GUARD_V1_CARRIERS.items()
    }
    acquisition, decision = workflows['acquisition'], workflows['decision']
    assert set(acquisition['on']) == set(decision['on']) == {'workflow_dispatch'}
    assert set(acquisition['on']['workflow_dispatch']['inputs']) == {
        'expected_source_commit', 'acknowledgement'}
    assert set(decision['on']['workflow_dispatch']['inputs']) == {
        'target_run_id', 'target_run_attempt', 'target_source_commit', 'selection_sha256',
        'review_manifest_sha256', 'decision', 'acknowledgement'}
    assert decision['on']['workflow_dispatch']['inputs']['decision']['default'] == 'reject'
    assert set(acquisition['jobs']) == {'acquire'}
    job = acquisition['jobs']['acquire']
    assert job['timeout-minutes'] == '180'
    assert job['permissions'] == {'contents': 'read', 'actions': 'read'}
    assert acquisition['concurrency']['cancel-in-progress'] == 'false'
    assert 'GH_TOKEN' not in job['env']
    steps = job['steps']
    by_id = {s['id']: s for s in steps if 'id' in s}
    assert by_id['prepare']['timeout-minutes'] == '30'
    assert by_id['acquire']['timeout-minutes'] == '150'
    assert {s['id'] for s in steps if 'GH_TOKEN' in s.get('env', {})} == {'publish', 'acquire'}
    assert steps.index(by_id['prefix']) < steps.index(by_id['checkout']) < steps.index(by_id['prepare'])
    assert (steps.index(by_id['prepare']) < steps.index(by_id['review'])
            < steps.index(by_id['publish']) < steps.index(by_id['acquire']))
    prepare = by_id['prepare']['run']
    assert 'tools/prepare_required_gate_idempotence_containment_task_guard_acquisition_v0.py' in prepare
    assert 'tools/run_required_gate_idempotence_containment_task_guard_acquisition_v1.py prepare' in prepare
    assert 'tools/run_required_gate_idempotence_containment_task_guard_acquisition_v1.py await-and-run' in by_id['acquire']['run']
    assert 'tools/check_required_gate_idempotence_containment_task_guard_acquisition_v1.py' in by_id['verify']['run']
    assert 'exit "$pulse_outer_rc"' in by_id['verify']['run']
    assert by_id['review']['with']['overwrite'] == 'false'
    assert 'always()' not in by_id['review'].get('if', '')
    assert 'always()' in by_id['verify']['if']
    decision_runs = '\n'.join(s.get('run', '') for s in decision['jobs']['decision']['steps'])
    assert 'tools/required_gate_idempotence_containment_task_guard_carrier_v1.py decision' in decision_runs
    for forbidden in ('run_required_gate_idempotence_containment_task_guard_attempt',
                      'await-and-run', 'GH_TOKEN'):
        assert forbidden not in decision_runs


def test_task_guard_v1_offline_suites_run_once_from_registered_inventory_suite():
    """Use the already registered entry point; retain both closed CI manifests."""
    names = (
        'test_required_gate_idempotence_containment_task_guard_qualification_v1.py',
        'test_required_gate_idempotence_containment_task_guard_selection_v1.py',
        'test_required_gate_idempotence_containment_task_guard_attempt_v1.py',
        'test_required_gate_idempotence_containment_task_guard_acquisition_v1.py',
        'test_required_gate_idempotence_containment_task_guard_carrier_v1.py',
        'test_required_gate_idempotence_containment_exec_access_diagnostics_v1.py',
        'test_b2_exec_audit_v1.py',
    )
    for relative in ('ci/tools-tests.list', 'ci/pytest-tests.list'):
        manifest = (REPO_ROOT / relative).read_text()
        assert all(name not in manifest for name in names)
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
         *[str(REPO_ROOT / 'tests' / name) for name in names]],
        cwd=REPO_ROOT, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, timeout=600,
    )
    # Keep the nested suite receipt available when this integration test is
    # run with pytest -s, without adding another execution of the same suite.
    print(result.stdout, end='')
    assert result.returncode == 0, result.stdout + '\n' + result.stderr


STARTUP_BUILD_WORKFLOW = (
    '.github/workflows/required_gate_idempotence_containment_startup_build_v0.yml'
)
STARTUP_BUILD_WORKFLOW_SHA256 = (
    'ece760f79afc9bb03aa7061635d551ffedb427e463137f591776cdec5c26e457'
)


def test_startup_build_exact_carrier_preserves_compile_only_boundary(tmp_path):
    original = (REPO_ROOT / STARTUP_BUILD_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == STARTUP_BUILD_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, STARTUP_BUILD_WORKFLOW)
    assert item['primary_role'] == (
        'non-authorizing containment startup compile-only build workflow'
    )
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    assert 'no produced-helper execution' in item['authority_boundary']
    assert 'two fresh checker processes' in item['authority_boundary']
    assert 'declared Python interpreter and checker dependencies' in item['reads_artifacts']
    assert item['publishes_artifacts'] == [
        'owner-dispatched compile-only evidence with 90-day Actions retention'
    ]
    for boundary in ('native_retry_authorized=false', 'b2_complete=false',
                     'metric_pass=null', 'authority_effect=none'):
        assert boundary in item['notes']
    assert STARTUP_BUILD_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == STARTUP_BUILD_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'owner', 'attempt', 'source',
    'compiler', 'policy', 'retention', 'newline', 'line_endings',
    'symlink', 'directory',
])
def test_startup_build_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / STARTUP_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / STARTUP_BUILD_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: B2 containment startup compile-only build v0',
                 b'name: Another startup build'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'owner': (b'test "$GITHUB_ACTOR" = HKati',
                  b'test "$GITHUB_ACTOR" = somebody'),
        'attempt': (b'test "$GITHUB_RUN_ATTEMPT" = 1',
                    b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'source': (b'test "$EXPECTED_SOURCE_COMMIT" = "$GITHUB_SHA"', b'true'),
        'compiler': (b'PULSE_COMPILER: /usr/bin/x86_64-linux-gnu-gcc-13',
                     b'PULSE_COMPILER: /usr/bin/gcc'),
        'policy': (b'test "$(sha256sum -- "$PULSE_POLICY_PATH" | cut -d \' \' -f 1)" = "$ACCEPTED_POLICY_SHA256"',
                   b'true'),
        'retention': (b'retention-days: 90', b'retention-days: 1'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, STARTUP_BUILD_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': STARTUP_BUILD_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'required_gate_idempotence_containment_startup_build_v0_copy.yml',
    'required_gate_idempotence_containment_startup_build_v0.yaml',
    'Required_gate_idempotence_containment_startup_build_v0.yml',
])
def test_startup_build_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github' / 'workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / STARTUP_BUILD_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, path.relative_to(repo).as_posix())[
        'primary_role'
    ] == 'unclassified workflow'
    assert len(inventory['drift_findings']) == 1


def test_startup_build_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / STARTUP_BUILD_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / STARTUP_BUILD_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_task.yml'
    write_workflow(repo / unknown, name='Future task')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, STARTUP_BUILD_WORKFLOW)['carrier_class'] == (
        'audit_preservation'
    )
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


FINITE_FAMILY_WORKFLOW = '.github/workflows/required_gate_family_acquisition_v0.yml'
FINITE_FAMILY_WORKFLOW_SHA256 = (
    'ca2d2bfc379581d21a12e830c1b501904334f73e34ed1f2fa907a2d311f5f2b4'
)


def test_finite_family_exact_carrier_preserves_metric_and_authority_boundaries(tmp_path):
    original = (REPO_ROOT / FINITE_FAMILY_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == FINITE_FAMILY_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, FINITE_FAMILY_WORKFLOW)
    assert item['primary_role'] == (
        'non-authorizing finite family acquisition and independent postflight workflow'
    )
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    assert 'operational completion is separate from metric PASS and release admission' in item['authority_boundary']
    assert 'explicit token rates, accounting basis and owner workload/retention authorization' in item['reads_artifacts']
    assert 'separate token, projection, family and Q4 verification receipts and metric reports' in item['writes_artifacts']
    assert item['publishes_artifacts'] == [
        'allowlisted evidence.zip, receipt.json and available failure.json with 30-day Actions retention'
    ]
    for boundary in ('COMPLETE_VERIFIED may preserve metric FAIL with verification MATCH',
                     'release_applicability=UNESTABLISHED', 'production_gate_eligible=false',
                     'authority_effect=none', 'Original Step 5C/5D acceptance remains open'):
        assert boundary in item['notes']
    assert FINITE_FAMILY_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == FINITE_FAMILY_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'owner', 'attempt', 'source', 'workflow_source',
    'python', 'authorization', 'pricing_input', 'launcher', 'upload_path', 'retention',
    'newline', 'line_endings', 'symlink', 'directory',
])
def test_finite_family_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / FINITE_FAMILY_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / FINITE_FAMILY_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: Finite family acquisition and independent postflight v0',
                 b'name: Another family acquisition'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'owner': (b'test "$GITHUB_ACTOR" = HKati', b'test "$GITHUB_ACTOR" = somebody'),
        'attempt': (b'test "$GITHUB_RUN_ATTEMPT" = 1', b'test "$GITHUB_RUN_ATTEMPT" = 2'),
        'source': (b'test "$EXPECTED_SOURCE_SHA" = "$GITHUB_SHA"', b'true'),
        'workflow_source': (b'test "$EXPECTED_SOURCE_SHA" = "$GITHUB_WORKFLOW_SHA"', b'true'),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'authorization': (b'test "$FAMILY_AUTHORIZE" = true', b'true'),
        'pricing_input': (b'      input_usd_per_million_tokens:\n', b'      different_rate:\n'),
        'launcher': (b'PULSE_safe_pack_v0/tools/run_required_gate_hosted_acquisition_v0.py',
                     b'PULSE_safe_pack_v0/tools/another_acquisition.py'),
        'upload_path': (b'-1/evidence.zip', b'-1/**'),
        'retention': (b'retention-days: 30', b'retention-days: 90'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert old in original
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, FINITE_FAMILY_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': FINITE_FAMILY_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'required_gate_family_acquisition_v0_copy.yml',
    'required_gate_family_acquisition_v0.yaml',
    'Required_gate_family_acquisition_v0.yml',
])
def test_finite_family_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github' / 'workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / FINITE_FAMILY_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, path.relative_to(repo).as_posix())
    assert item['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': path.relative_to(repo).as_posix(),
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_finite_family_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / FINITE_FAMILY_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / FINITE_FAMILY_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_task.yml'
    write_workflow(repo / unknown, name='Future task')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, FINITE_FAMILY_WORKFLOW)['carrier_class'] == 'audit_preservation'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


QWEN_PREPARATION_WORKFLOW = (
    '.github/workflows/next_reference_runtime_preparation_v0.yml'
)
QWEN_PREPARATION_WORKFLOW_SHA256 = (
    '85fd73ecbbc98eae00c3f936d4fbd94c41e39be12194ee6cb8a99fa52c59f32c'
)


def test_qwen_preparation_exact_carrier_preserves_non_authorizing_boundary(tmp_path):
    original = (REPO_ROOT / QWEN_PREPARATION_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == QWEN_PREPARATION_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, QWEN_PREPARATION_WORKFLOW)
    assert item['primary_role'] == (
        'non-authorizing Qwen runtime-input preparation workflow'
    )
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    for boundary in ('production_gate_eligible=false', 'authority_effect=none'):
        assert boundary in item['notes']
    assert QWEN_PREPARATION_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == QWEN_PREPARATION_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'trigger', 'owner', 'attempt', 'source', 'python',
    'checker', 'newline', 'line_endings', 'symlink', 'directory',
])
def test_qwen_preparation_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / QWEN_PREPARATION_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / QWEN_PREPARATION_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: Next reference runtime preparation v0',
                 b'name: Another runtime preparation'),
        'permission': (b'contents: read', b'contents: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'owner': (b"'GITHUB_ACTOR': 'HKati'", b"'GITHUB_ACTOR': 'somebody'"),
        'attempt': (b"'GITHUB_RUN_ATTEMPT': '1'", b"'GITHUB_RUN_ATTEMPT': '2'"),
        'source': (
            b"if os.environ.get('GITHUB_SHA') != sha or os.environ.get('GITHUB_WORKFLOW_SHA') != sha:",
            b'if False:',
        ),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'checker': (b'tools/check_next_reference_runtime_v0.py',
                    b'tools/another_runtime_checker.py'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert original.count(old) == 1
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, QWEN_PREPARATION_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': QWEN_PREPARATION_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'next_reference_runtime_preparation_v0_copy.yml',
    'next_reference_runtime_preparation_v0.yaml',
    'Next_reference_runtime_preparation_v0.yml',
])
def test_qwen_preparation_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github' / 'workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_PREPARATION_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, path.relative_to(repo).as_posix())
    assert item['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': path.relative_to(repo).as_posix(),
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_qwen_preparation_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / QWEN_PREPARATION_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_PREPARATION_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_task.yml'
    write_workflow(repo / unknown, name='Future task')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, QWEN_PREPARATION_WORKFLOW)['carrier_class'] == (
        'audit_preservation'
    )
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


QWEN_NATIVE_WORKFLOW = '.github/workflows/next_reference_native_qualification_v0.yml'
QWEN_NATIVE_WORKFLOW_SHA256 = (
    '1c9cb776f2d23f68439ea751be0df3d35254d9a4ba9bb21af5ef4c44ee862fa9'
)


def test_qwen_native_exact_carrier_preserves_bounded_non_authorizing_boundary(tmp_path):
    original = (REPO_ROOT / QWEN_NATIVE_WORKFLOW).read_bytes()
    assert hashlib.sha256(original).hexdigest() == QWEN_NATIVE_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, QWEN_NATIVE_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing Qwen bounded native qualification workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    for field in ('required_gate_participation', 'attestation_participation',
                  'release_path_participation'):
        assert item[field] is False
    for boundary in ('offline installation, model loading', 'four unscored calls',
                     'two fresh bounded workers', 'No full-workload qualification'):
        assert boundary in item['authority_boundary']
    for boundary in ('full_workload_qualified=false', 'capture_authorized=false',
                     'production_gate_eligible=false', 'metric_result=null',
                     'authority_effect=none'):
        assert boundary in item['notes']
    assert '50543158826' in ' '.join(item['reads_artifacts'])
    assert 'failure evidence' in ' '.join(item['publishes_artifacts'])
    assert 'no model, wheel or virtual environment upload' in ' '.join(item['publishes_artifacts'])
    assert QWEN_NATIVE_WORKFLOW in markdown
    assert not [finding for finding in inventory['drift_findings']
                if finding['path'] == QWEN_NATIVE_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'token_permission', 'trigger', 'owner', 'attempt',
    'source', 'python', 'preparation_source', 'action_pin', 'intake',
    'supervisor', 'preserve_context', 'retention', 'newline', 'line_endings',
    'symlink', 'directory',
])
def test_qwen_native_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / QWEN_NATIVE_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / QWEN_NATIVE_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: Next reference native qualification v0',
                 b'name: Another native qualification'),
        'permission': (b'contents: read', b'contents: write'),
        'token_permission': (b'actions: read', b'actions: write'),
        'trigger': (b'workflow_dispatch:', b'push:'),
        'owner': (b"'GITHUB_ACTOR': 'HKati'", b"'GITHUB_ACTOR': 'somebody'"),
        'attempt': (b"'GITHUB_RUN_ATTEMPT': '1'", b"'GITHUB_RUN_ATTEMPT': '2'"),
        'source': (
            b"if os.environ.get('GITHUB_SHA') != sha or os.environ.get('GITHUB_WORKFLOW_SHA') != sha:",
            b'if False:',
        ),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'preparation_source': (b'55f64d11052266c64fe80bb59036f3c8e8980f16', b'0' * 40),
        'action_pin': (b'actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0',
                       b'actions/setup-python@' + b'0' * 40),
        'intake': (b'tools/intake_next_reference_preparation_v0.py', b'tools/unchecked_intake.py'),
        'supervisor': (b'tools/qualify_next_reference_native_runtime_v0.py', b'tools/unchecked_native.py'),
        'preserve_context': (b'ImageOS,ImageVersion', b'ImageOS'),
        'retention': (b'retention-days: 30', b'retention-days: 90'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert original.count(old) == 1
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'line_endings':
        path.write_bytes(original.replace(b'\n', b'\r\n'))
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, QWEN_NATIVE_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert all(item[field] is False for field in (
        'required_gate_participation', 'attestation_participation', 'release_path_participation'))
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': QWEN_NATIVE_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'next_reference_native_qualification_v0_copy.yml',
    'next_reference_native_qualification_v0.yaml',
    'Next_reference_native_qualification_v0.yml',
])
def test_qwen_native_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github' / 'workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_NATIVE_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, path.relative_to(repo).as_posix())
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory'
    assert item['authority_impacting'] == 'conditional'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': path.relative_to(repo).as_posix(),
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_qwen_native_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / QWEN_NATIVE_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_NATIVE_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_native_task.yml'
    write_workflow(repo / unknown, name='Future native task')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, QWEN_NATIVE_WORKFLOW)['carrier_class'] == 'audit_preservation'
    assert entry_by_path(inventory, unknown)['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


QWEN_FULL_WORKFLOW = '.github/workflows/next_reference_full_workload_v0.yml'
QWEN_FULL_WORKFLOW_SHA256 = 'd16fb411984c051bc236b73f9b4f41885124edc56f81cdf043b53c7fa077b784'


def test_qwen_full_exact_carrier_preserves_unscored_non_authorizing_boundary(tmp_path):
    raw = (REPO_ROOT / QWEN_FULL_WORKFLOW).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == QWEN_FULL_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, QWEN_FULL_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing Qwen full-workload execution workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert all(item[key] is False for key in (
        'required_gate_participation', 'attestation_participation', 'release_path_participation'))
    for text in ('354 fresh unscored calls', '150 Q2 and 204 Q3',
                 '22 sequential bounded workers', 'No scoring, current-run admission'):
        assert text in item['authority_boundary']
    for text in ('capture_authorized=false', 'production_gate_eligible=false',
                 'metric_result=null', 'authority_effect=none'):
        assert text in item['notes']
    for run in ('50543158826', '50647111545'):
        assert run in ' '.join(item['reads_artifacts'])
    assert 'no model, wheel or virtual environment upload' in ' '.join(item['publishes_artifacts'])
    assert QWEN_FULL_WORKFLOW in markdown
    assert not [item for item in inventory['drift_findings'] if item['path'] == QWEN_FULL_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'token_permission', 'owner', 'attempt', 'source',
    'python', 'controller', 'deadline', 'newline', 'symlink', 'directory',
])
def test_qwen_full_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / QWEN_FULL_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / QWEN_FULL_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: Next reference full workload v0', b'name: Another full workload'),
        'permission': (b'contents: read', b'contents: write'),
        'token_permission': (b'actions: read', b'actions: write'),
        'owner': (b"'GITHUB_ACTOR': 'HKati'", b"'GITHUB_ACTOR': 'somebody'"),
        'attempt': (b"'GITHUB_RUN_ATTEMPT': '1'", b"'GITHUB_RUN_ATTEMPT': '2'"),
        'source': (
            b"if os.environ.get('GITHUB_SHA') != sha or os.environ.get('GITHUB_WORKFLOW_SHA') != sha:",
            b'if False:',
        ),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'controller': (b'tools/execute_next_reference_full_workload_v0.py', b'tools/unchecked.py'),
        'deadline': (b'timeout-minutes: 330', b'timeout-minutes: 360'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert original.count(old) == 1
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, QWEN_FULL_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory' and item['authority_impacting'] == 'conditional'
    assert all(item[key] is False for key in (
        'required_gate_participation', 'attestation_participation', 'release_path_participation'))
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': QWEN_FULL_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'next_reference_full_workload_v0_copy.yml', 'next_reference_full_workload_v0.yaml',
    'Next_reference_full_workload_v0.yml',
])
def test_qwen_full_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github/workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_FULL_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, path.relative_to(repo).as_posix())
    assert item['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': path.relative_to(repo).as_posix(),
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_qwen_full_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / QWEN_FULL_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_FULL_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_full_workload.yml'
    write_workflow(repo / unknown, name='Future full workload')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, QWEN_FULL_WORKFLOW)['carrier_class'] == 'audit_preservation'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


QWEN_FAMILY_WORKFLOW = '.github/workflows/next_reference_family_acquisition_v0.yml'
QWEN_FAMILY_WORKFLOW_SHA256 = 'd8bbc3d6dc5316b207e50a6ba466e6b054fd768701c9c94459053a43f1beaf45'


def test_qwen_family_exact_carrier_preserves_metric_non_authorizing_boundary(tmp_path):
    raw = (REPO_ROOT / QWEN_FAMILY_WORKFLOW).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == QWEN_FAMILY_WORKFLOW_SHA256
    inventory, markdown = run_builder(tmp_path)
    item = entry_by_path(inventory, QWEN_FAMILY_WORKFLOW)
    assert item['primary_role'] == 'non-authorizing Qwen family and Q4 acquisition workflow'
    assert item['carrier_class'] == 'audit_preservation'
    assert item['authority_impacting'] == 'no'
    assert all(item[key] is False for key in (
        'required_gate_participation', 'attestation_participation', 'release_path_participation'))
    for text in ('202 fresh calls', '98 family occurrences',
                 '24 actual-response dependencies', '200 measured Q4 requests',
                 'No current-run release admission'):
        assert text in item['authority_boundary']
    for text in ('capture_authorized=false', 'production_gate_eligible=false',
                 'metric_result=null', 'authority_effect=none'):
        assert text in item['notes']
    for run in ('50543158826', '50694277908'):
        assert run in ' '.join(item['reads_artifacts'])
    assert 'no model, wheel or virtual environment upload' in ' '.join(item['publishes_artifacts'])
    assert QWEN_FAMILY_WORKFLOW in markdown
    assert not [item for item in inventory['drift_findings'] if item['path'] == QWEN_FAMILY_WORKFLOW]


@pytest.mark.parametrize('fault', [
    'name', 'permission', 'token_permission', 'owner', 'attempt', 'source',
    'python', 'controller', 'deadline', 'newline', 'symlink', 'directory',
])
def test_qwen_family_changed_carrier_requires_exact_review(tmp_path, fault):
    repo = tmp_path / 'repo'
    path = repo / QWEN_FAMILY_WORKFLOW
    path.parent.mkdir(parents=True)
    original = (REPO_ROOT / QWEN_FAMILY_WORKFLOW).read_bytes()
    replacements = {
        'name': (b'name: Next reference family and Q4 acquisition v0', b'name: Another full workload'),
        'permission': (b'contents: read', b'contents: write'),
        'token_permission': (b'actions: read', b'actions: write'),
        'owner': (b"'GITHUB_ACTOR': 'HKati'", b"'GITHUB_ACTOR': 'somebody'"),
        'attempt': (b"'GITHUB_RUN_ATTEMPT': '1'", b"'GITHUB_RUN_ATTEMPT': '2'"),
        'source': (
            b"if os.environ.get('GITHUB_SHA') != sha or os.environ.get('GITHUB_WORKFLOW_SHA') != sha:",
            b'if False:',
        ),
        'python': (b"python-version: '3.11.16'", b"python-version: '3.11'"),
        'controller': (b'tools/acquire_next_reference_family_v0.py', b'tools/unchecked.py'),
        'deadline': (b'timeout-minutes: 210', b'timeout-minutes: 360'),
    }
    if fault in replacements:
        old, new = replacements[fault]
        assert original.count(old) == 1
        path.write_bytes(original.replace(old, new, 1))
    elif fault == 'newline':
        path.write_bytes(original + b'\n')
    elif fault == 'symlink':
        target = tmp_path / 'reviewed.yml'
        target.write_bytes(original)
        path.symlink_to(target)
    else:
        path.mkdir()
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, QWEN_FAMILY_WORKFLOW)
    assert item['primary_role'] == 'unclassified workflow'
    assert item['carrier_class'] == 'advisory' and item['authority_impacting'] == 'conditional'
    assert all(item[key] is False for key in (
        'required_gate_participation', 'attestation_participation', 'release_path_participation'))
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': QWEN_FAMILY_WORKFLOW,
        'finding': 'workflow requires explicit carrier-role classification',
    }]


@pytest.mark.parametrize('filename', [
    'next_reference_family_acquisition_v0_copy.yml', 'next_reference_family_acquisition_v0.yaml',
    'Next_reference_family_acquisition_v0.yml',
])
def test_qwen_family_exact_bytes_do_not_classify_another_path(tmp_path, filename):
    repo = tmp_path / 'repo'
    path = repo / '.github/workflows' / filename
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_FAMILY_WORKFLOW).read_bytes())
    inventory = run_builder_for_repo(repo, tmp_path)
    item = entry_by_path(inventory, path.relative_to(repo).as_posix())
    assert item['primary_role'] == 'unclassified workflow'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': path.relative_to(repo).as_posix(),
        'finding': 'workflow requires explicit carrier-role classification',
    }]


def test_qwen_family_classification_keeps_unknown_neighbor_warning(tmp_path):
    repo = tmp_path / 'repo'
    path = repo / QWEN_FAMILY_WORKFLOW
    path.parent.mkdir(parents=True)
    path.write_bytes((REPO_ROOT / QWEN_FAMILY_WORKFLOW).read_bytes())
    unknown = '.github/workflows/unclassified_future_family_workload.yml'
    write_workflow(repo / unknown, name='Future full workload')
    inventory = run_builder_for_repo(repo, tmp_path)
    assert entry_by_path(inventory, QWEN_FAMILY_WORKFLOW)['carrier_class'] == 'audit_preservation'
    assert inventory['drift_findings'] == [{
        'severity': 'warning', 'path': unknown,
        'finding': 'workflow requires explicit carrier-role classification',
    }]
