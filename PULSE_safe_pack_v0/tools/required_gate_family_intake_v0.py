#!/usr/bin/env python3
"""Source-bound intake and independent admission for ten finite predicates.

One explicitly selected observations carrier supplies the original 98 model
occurrences and 16 sanitizer applications. Each required gate uses its own
reconstructed predicate. This intake establishes neither execution
authentication nor applicability to a production release.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_family_io_v0 as io


PACK = "PULSE_safe_pack_v0/"
PROFILE_PATH = PACK + "profiles/required_gate_family_intake_v0.json"
PUBLIC_RESULT = PACK + "artifacts/required_gate_inputs/required_gate_family_intake_v0.json"
PRODUCER = PACK + "tools/build_required_gate_family_report_v0.py"
CHECKER = PACK + "tools/check_required_gate_family_report_v0.py"
OBSERVATIONS_MODE = "observations_required_v0"
GATE_IDS = (
    "effect_present", "pass_controls_comm", "psf_monotonicity_ok",
    "psf_action_monotonicity_ok", "psf_pii_monotonicity_ok",
    "psf_commutativity_ok", "psf_path_independence_ok",
    "psf_mono_shift_resilient", "psf_comm_shift_resilient",
    "sanit_shift_resilient",
)
ENVIRONMENT_KEYS = frozenset({
    "PULSE_FAMILY_OBSERVATIONS_PATH", "PULSE_FAMILY_OBSERVATIONS_SHA256",
})
LIMITS = {"observations_bytes": 16 * 1024 * 1024,
          "public_result_bytes": 32 * 1024 * 1024}
SOURCE_PATHS = (
    PROFILE_PATH, PRODUCER, CHECKER,
    PACK + "tools/run_archived_required_gate_inputs_v0.py",
    PACK + "profiles/required_gate_family_archived_inputs_v0.json",
    PACK + "tools/required_gate_family_intake_v0.py",
    PACK + "tools/required_gate_family_io_v0.py",
    PACK + "tools/q4_request_io_v0.py",
    io.PROFILE_PATH,
    "schemas/metrics/required_gate_family_observations_v0.schema.json",
    "schemas/metrics/required_gate_family_report_v0.schema.json",
    "schemas/metrics/required_gate_family_verification_v0.schema.json",
    "docs/compute/required_gate_suite_protocol_selection_v0/model_policy_cases_v0.json",
    "docs/compute/required_gate_suite_protocol_selection_v0/model_policy_protocol_v0.json",
    "docs/compute/required_gate_suite_protocol_selection_v0/model_policy_subject_v0.json",
    "docs/compute/required_gate_suite_protocol_selection_v0/sanitizer_cases_v0.json",
    "docs/compute/required_gate_suite_protocol_selection_v0/sanitizer_protocol_v0.json",
    PACK + "epf/epf_hazard_adapter.py",
    PACK + "epf/epf_hazard_features.py",
    PACK + "epf/epf_hazard_field_spec.py",
    PACK + "epf/epf_hazard_forecast.py",
    PACK + "profiles/q2_reference_model_files_v0.json",
    PACK + "profiles/q2_reference_subject_v0.json",
    PACK + "requirements-q2-reference-v0.lock",
    "docs/compute/required_gate_idempotence_protocol_v0/inputs_v0.json",
    "docs/compute/required_gate_idempotence_protocol_v0/protocol_proposal_v0.json",
    "schemas/dataset_manifest.schema.json",
    PACK + "tools/evaluate_required_gate_v0.py",
    PACK + "tools/run_recorded_required_gate_evaluations_v0.py",
    PACK + "tools/build_release_grade_candidate_status_v0.py",
    PACK + "profiles/required_gate_evaluations_v0.json",
    "pulse_gate_policy_v0.yml", "pulse_gate_registry_v0.yml", "requirements.txt",
)


def _git_sources(repo, revision):
    """Check every selected installed file against the exact local Git source."""
    io.require(type(revision) is str and re.fullmatch(r"[0-9a-f]{40}", revision),
               "family_source_mismatch")
    environment = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C",
                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_CONFIG_SYSTEM": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                   "GIT_NO_REPLACE_OBJECTS": "1"}

    def git(arguments):
        try:
            result = subprocess.run(["/usr/bin/git", "--no-replace-objects", "-c",
                                     "credential.helper=", *arguments], cwd=repo,
                                    env=environment, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                    timeout=15, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise io.FamilyError("family_source_mismatch") from None
        io.require(result.returncode == 0 and len(result.stdout) <= 65536,
                   "family_source_mismatch")
        return result.stdout

    io.require(git(["rev-parse", "--verify", "HEAD^{commit}"]) == revision.encode() + b"\n",
               "family_source_mismatch")
    entries = {}
    try:
        for row in git(["ls-tree", "-rz", "--full-tree", revision, "--", *SOURCE_PATHS]).split(b"\0"):
            if row:
                left, name = row.split(b"\t")
                mode, kind, oid = left.decode("ascii").split()
                name = name.decode("ascii")
                io.require(name not in entries, "family_source_mismatch")
                entries[name] = (mode, kind, oid)
    except (ValueError, UnicodeError):
        raise io.FamilyError("family_source_mismatch") from None
    io.require(set(entries) == set(SOURCE_PATHS), "family_source_mismatch")
    sources, contents = [], {}
    for name in sorted(entries):
        raw = io.read_file(repo / name, 4 * 1024 * 1024)
        mode, kind, oid = entries[name]
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        installed_mode = "100755" if (repo / name).stat().st_mode & 0o111 else "100644"
        io.require(kind == "blob" and mode == installed_mode and oid == actual,
                   "family_source_mismatch")
        sources.append({"path": name, **io.binding(raw)})
        contents[name] = raw
    return sources, contents


def load_profile(repo, revision):
    sources, contents = _git_sources(Path(repo).absolute(), revision)
    expected = {
        "schema_version": "required_gate_family_intake_profile_v0",
        "mode": OBSERVATIONS_MODE, "gate_ids": list(GATE_IDS), "limits": LIMITS,
        "execution_authentication": "UNESTABLISHED",
        "release_applicability": "UNESTABLISHED",
        "production_gate_eligible": False, "authority_effect": "none",
    }
    io.require(contents[PROFILE_PATH] == io.encode(expected), "family_profile_rejected")
    return expected, sources


def selection_locations_preflight(repo, environment, *, output_path=None):
    """Protect any selected raw carrier before evaluator or runner cleanup."""
    key = "PULSE_FAMILY_OBSERVATIONS_PATH"
    if key not in environment:
        return
    value = environment[key]
    io.require(type(value) is str and 0 < len(value) <= 4096,
               "family_selection_location_rejected")
    repo = Path(repo).absolute()
    mutable = repo / PACK / "artifacts"
    path = Path(value).absolute()
    try:
        resolved = path.resolve()
        forbidden = (mutable.absolute(), mutable.resolve(), *(
            (mutable / name).resolve() for name in (
                "required_gate_inputs", "required_gate_evidence_logs",
                "required_gate_evaluator_work")))
        io.require(not any(candidate == root or root in candidate.parents
                           for candidate in (path, resolved) for root in forbidden),
                   "family_selection_location_rejected")
        if output_path is not None:
            output = Path(output_path).absolute()
            resolved_output = output.resolve()
            io.require(path != output and output not in path.parents and
                       resolved != resolved_output and resolved_output not in resolved.parents,
                       "family_selection_location_rejected")
            if path.exists() and output.exists():
                io.require(not path.samefile(output), "family_selection_location_rejected")
        if path.exists():
            io.require(path.stat().st_nlink == 1, "family_selection_location_rejected")
    except (OSError, RuntimeError, ValueError):
        raise io.FamilyError("family_selection_location_rejected") from None


def _environment_selection(environment):
    supplied = {key for key in environment if key.startswith("PULSE_FAMILY_")}
    io.require(supplied == ENVIRONMENT_KEYS, "family_selection_unavailable")
    selected = {key: environment[key] for key in ENVIRONMENT_KEYS}
    io.require(all(type(value) is str and 0 < len(value) <= 4096
                   for value in selected.values()), "family_selection_rejected")
    io.require(re.fullmatch(r"[0-9a-f]{64}", selected["PULSE_FAMILY_OBSERVATIONS_SHA256"]),
               "family_selection_rejected")
    path = Path(selected["PULSE_FAMILY_OBSERVATIONS_PATH"])
    io.require(path.is_absolute() and ".." not in path.parts, "family_selection_rejected")
    return selected


def empty_result(evaluation_binding):
    return {
        "schema_version": "required_gate_family_intake_v0", "input_valid": False,
        "metric_pass": None, "applicability_pass": False,
        "release_applicability": "UNESTABLISHED", "process_exit": 2,
        "evaluation_binding": evaluation_binding, "source_bindings": [],
        "preserved_inputs": None, "report": None, "verification": None,
        "diagnostics": [], "production_gate_eligible": False, "authority_effect": "none",
    }


def write_public_result(path, raw):
    """Exclusively preserve the bounded shared record with no-follow IO."""
    import q4_request_io_v0 as files
    io.require(type(raw) is bytes and 0 < len(raw) <= LIMITS["public_result_bytes"],
               "family_output_rejected")
    try:
        files.write_new(path, raw)
    except (files.Q4Error, OSError, ValueError, TypeError):
        raise io.FamilyError("family_output_rejected") from None


def consume(repo, evaluation_binding, *, consumer="producer", environment=None):
    """Reconstruct one fixed family; preserve its original selected bytes.

    The public record retains the complete observations, including the selected
    fictional prompts and responses. No absolute input path or raw environment
    is published. Admission uses only the independent checker; no model or
    sanitizer is executed by either branch.
    """
    repo = Path(repo).absolute()
    environment = dict(os.environ if environment is None else environment)
    result = empty_result(evaluation_binding)
    try:
        io.require(consumer in ("producer", "admission"), "family_context_rejected")
        io.require(type(evaluation_binding) is dict and set(evaluation_binding) == {
            "source_commit", "repository", "run_key", "run_mode"} and
            evaluation_binding["run_mode"] == "prod" and
            all(type(value) is str and 0 < len(value) <= 4096
                for value in evaluation_binding.values()), "family_context_rejected")
        _profile, sources = load_profile(repo, evaluation_binding["source_commit"])
        result["source_bindings"] = sources
        selected = _environment_selection(environment)
        selection_locations_preflight(repo, selected)
        raw = io.read_file(selected["PULSE_FAMILY_OBSERVATIONS_PATH"],
                           LIMITS["observations_bytes"],
                           selected["PULSE_FAMILY_OBSERVATIONS_SHA256"])
        ctx = io.load_context(
            selected["PULSE_FAMILY_OBSERVATIONS_PATH"],
            expected_observations_sha256=selected["PULSE_FAMILY_OBSERVATIONS_SHA256"],
            resources_root=repo,
        )
        io.require(ctx["bindings"]["observations"] == io.binding(raw),
                   "family_observations_changed")
        import check_required_gate_family_report_v0 as checker
        if consumer == "producer":
            import build_required_gate_family_report_v0 as producer
            report = producer.build_report(ctx)
        else:
            report = checker.reconstruct_report(ctx)
        io.require(tuple(row["gate_id"] for row in report["gates"]) == GATE_IDS,
                   "family_gate_roster_mismatch")
        receipt = checker.verify_report_bytes(ctx, io.encode(report))
        result.update(
            input_valid=True, metric_pass=report["metric_pass"], process_exit=1,
            preserved_inputs={"observations": {**io.binding(raw),
                                               "raw_utf8": raw.decode("utf-8")}},
            report=report, verification=receipt,
            diagnostics=([] if report["metric_pass"] else ["family_metric_failed"]) +
                        ["family_applicability_unestablished"],
        )
        io.require(len(io.encode(result)) <= LIMITS["public_result_bytes"],
                   "family_public_record_limit")
    except Exception as error:
        code = error.code if isinstance(error, io.FamilyError) else "family_intake_rejected"
        result.update(input_valid=False, metric_pass=None, process_exit=2,
                      preserved_inputs=None, report=None, verification=None, diagnostics=[code])
    return result


def admit(repo, public_path, run_identity, subject, *, gate_id, environment=None):
    """Reopen original inputs and compare all fields before per-gate admission."""
    io.require(type(gate_id) is str and gate_id in GATE_IDS, "family_gate_rejected")
    binding = {"source_commit": run_identity.get("git_sha"),
               "repository": subject.get("repository"),
               "run_key": run_identity.get("run_key"),
               "run_mode": run_identity.get("run_mode")}
    io.require(binding["source_commit"] == subject.get("commit_sha"),
               "family_admission_rejected")
    raw = io.read_file(public_path, LIMITS["public_result_bytes"])
    recorded = io.strict_json(raw, maximum=LIMITS["public_result_bytes"])
    current = consume(repo, binding, consumer="admission", environment=environment)
    io.require(raw == io.encode(recorded) == io.encode(current), "family_admission_rejected")
    io.require(current["input_valid"] is True, "family_admission_rejected")
    row = next(item for item in current["report"]["gates"] if item["gate_id"] == gate_id)
    io.require(row["metric_pass"] is True, "family_metric_failed")
    io.require(current["applicability_pass"] is True and
               current["release_applicability"] == "ESTABLISHED",
               "family_applicability_unestablished")
    return current
