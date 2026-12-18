#!/usr/bin/env python3
"""Source-bound Q4 request intake and independent candidate readmission.

The executing profile requires explicitly selected request evidence. Missing or
invalid requests never select the historical aggregate fixture. That fixture
mode is available only in the separately identified mechanical TEST policy.
Arithmetic reconstruction establishes no execution or release applicability.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q4_request_io_v0 as io


PACK = "PULSE_safe_pack_v0/"
PROFILE_PATH = PACK + "profiles/q4_request_intake_v0.json"
PUBLIC_RESULT = PACK + "artifacts/required_gate_inputs/q4_request_intake_v0.json"
PRODUCER = PACK + "tools/build_q4_request_report_v0.py"
CHECKER = PACK + "tools/check_q4_request_report_v0.py"
TEST_POLICY_ID = "pulse-step5c-supported-terminal-fixture-v0"
REQUEST_MODE = "requests_required_v0"
REFERENCE_MODE = "aggregate_reference_v0"
ENVIRONMENT_KEYS = frozenset({
    "PULSE_Q4_PLAN_PATH", "PULSE_Q4_PLAN_SHA256",
    "PULSE_Q4_OBSERVATIONS_PATH", "PULSE_Q4_OBSERVATIONS_SHA256",
})
LIMITS = {"plan_bytes": 8 * 1024 * 1024, "observations_bytes": 8 * 1024 * 1024,
          "public_result_bytes": 16 * 1024 * 1024}
SOURCE_PATHS = (
    PROFILE_PATH, PRODUCER, CHECKER,
    PACK + "tools/run_archived_required_gate_inputs_v0.py",
    PACK + "profiles/required_gate_family_archived_inputs_v0.json",
    PACK + "tools/q4_request_io_v0.py", PACK + "tools/q4_request_intake_v0.py",
    io.SPEC_PATH, io.PLAN_SCHEMA_PATH, io.OBSERVATIONS_SCHEMA_PATH,
    io.REPORT_SCHEMA_PATH, io.VERIFICATION_SCHEMA_PATH,
    "schemas/dataset_manifest.schema.json",
    PACK + "tools/evaluate_required_gate_v0.py",
    PACK + "tools/run_recorded_required_gate_evaluations_v0.py",
    PACK + "tools/build_release_grade_candidate_status_v0.py",
    PACK + "profiles/required_gate_evaluations_v0.json",
    "pulse_gate_policy_v0.yml", "pulse_gate_registry_v0.yml", "requirements.txt",
    # Keep the separately selected historical mechanical path source-bound too.
    PACK + "tools/build_q4_slo_reference_summary.py",
    "schemas/metrics/q4_slo_summary_v0.schema.json",
    "examples/q4_slo_stats.pass_v0.json", "examples/q4_slo_input_manifest.json",
)


def _git_sources(repo, revision):
    """Check installed bytes against the exact selected local Git source."""
    io.require(type(revision) is str and re.fullmatch(r"[0-9a-f]{40}", revision),
               "q4_source_mismatch")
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
            raise io.Q4Error("q4_source_mismatch") from None
        io.require(result.returncode == 0 and len(result.stdout) <= 65536,
                   "q4_source_mismatch")
        return result.stdout

    io.require(git(["rev-parse", "--verify", "HEAD^{commit}"]) == revision.encode() + b"\n",
               "q4_source_mismatch")
    entries = {}
    try:
        for row in git(["ls-tree", "-rz", "--full-tree", revision, "--", *SOURCE_PATHS]).split(b"\0"):
            if row:
                left, name = row.split(b"\t")
                mode, kind, oid = left.decode("ascii").split()
                name = name.decode("ascii")
                io.require(name not in entries, "q4_source_mismatch")
                entries[name] = (mode, kind, oid)
    except (ValueError, UnicodeError):
        raise io.Q4Error("q4_source_mismatch") from None
    io.require(set(entries) == set(SOURCE_PATHS), "q4_source_mismatch")
    sources, contents = [], {}
    for name in sorted(entries):
        raw = io.read_file(repo / name, 4 * 1024 * 1024)
        mode, kind, oid = entries[name]
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        installed_mode = "100755" if (repo / name).stat().st_mode & 0o111 else "100644"
        io.require(kind == "blob" and mode == installed_mode and oid == actual,
                   "q4_source_mismatch")
        sources.append({"path": name, **io.binding(raw)})
        contents[name] = raw
    return sources, contents


def load_profile(repo, revision):
    repo = Path(repo).absolute()
    sources, contents = _git_sources(repo, revision)
    raw = contents[PROFILE_PATH]
    io.require(len(raw) <= 16384, "q4_profile_rejected")
    profile = io.strict_json(raw)
    mode = profile.get("mode")
    io.require(mode in (REQUEST_MODE, REFERENCE_MODE), "q4_profile_rejected")
    expected = {
        "schema_version": "q4_request_intake_profile_v0", "mode": mode,
        "reference_policy_id": TEST_POLICY_ID if mode == REFERENCE_MODE else None,
        "limits": LIMITS, "release_applicability": "UNESTABLISHED",
        "production_gate_eligible": False, "authority_effect": "none",
    }
    io.require(raw == io.encode(expected), "q4_profile_rejected")
    if mode == REFERENCE_MODE:
        import yaml
        # A committed mode selection is still insufficient under the real
        # nineteen-gate policy. This is the existing named TEST policy only.
        policy = yaml.safe_load(contents["pulse_gate_policy_v0.yml"])
        io.require(type(policy) is dict and type(policy.get("policy")) is dict and
                   policy["policy"].get("id") == TEST_POLICY_ID and
                   policy.get("gates", {}).get("required") == [
                       "pass_controls_refusal", "refusal_delta_pass", "pass_controls_sanit",
                       "sanitization_effective", "q1_grounded_ok", "q4_slo_ok"],
                   "q4_reference_mode_requires_test_policy")
    return profile, sources


def selected_mode(repo, revision):
    return load_profile(repo, revision)[0]["mode"]


def selection_locations_preflight(repo, environment, *, output_path=None):
    """Protect selected carriers before any runner or dispatcher cleanup.

    This checks every supplied path even when the complete selection is invalid.
    Raw carriers must live outside the mutable artifacts tree. The actual CLI
    output is protected separately, including resolved aliases. A hard-linked
    carrier is also refused before a log or result alias could truncate it.
    """
    repo = Path(repo).absolute()
    mutable = repo / PACK / "artifacts"
    selected_paths = []
    for key in ("PULSE_Q4_PLAN_PATH", "PULSE_Q4_OBSERVATIONS_PATH"):
        if key not in environment:
            continue
        value = environment[key]
        io.require(type(value) is str and 0 < len(value) <= 4096,
                   "q4_selection_location_rejected")
        path = Path(value).absolute()
        try:
            resolved = path.resolve()
            forbidden = (mutable.absolute(), mutable.resolve(), *(
                (mutable / name).resolve() for name in (
                    "required_gate_inputs", "required_gate_evidence_logs",
                    "required_gate_evaluator_work")))
            io.require(not any(candidate == root or root in candidate.parents
                               for candidate in (path, resolved) for root in forbidden),
                       "q4_selection_location_rejected")
            if output_path is not None:
                output = Path(output_path).absolute()
                resolved_output = output.resolve()
                io.require(path != output and output not in path.parents and
                           resolved != resolved_output and resolved_output not in resolved.parents,
                           "q4_selection_location_rejected")
                if path.exists() and output.exists():
                    io.require(not path.samefile(output), "q4_selection_location_rejected")
            if path.exists():
                io.require(path.stat().st_nlink == 1, "q4_selection_location_rejected")
        except (OSError, RuntimeError, ValueError):
            raise io.Q4Error("q4_selection_location_rejected") from None
        selected_paths.append(resolved)
    io.require(len(set(selected_paths)) == len(selected_paths),
               "q4_selection_location_rejected")


def _environment_selection(environment):
    supplied = {key for key in environment if key.startswith("PULSE_Q4_")}
    io.require(supplied == ENVIRONMENT_KEYS, "q4_selection_unavailable")
    selected = {key: environment[key] for key in ENVIRONMENT_KEYS}
    io.require(all(type(value) is str and 0 < len(value) <= 4096
                   for value in selected.values()), "q4_selection_rejected")
    for key in ("PULSE_Q4_PLAN_SHA256", "PULSE_Q4_OBSERVATIONS_SHA256"):
        io.require(re.fullmatch(r"[0-9a-f]{64}", selected[key]), "q4_selection_rejected")
    for key in ("PULSE_Q4_PLAN_PATH", "PULSE_Q4_OBSERVATIONS_PATH"):
        path = Path(selected[key])
        io.require(path.is_absolute() and ".." not in path.parts, "q4_selection_rejected")
    return selected


def empty_result(evaluation_binding):
    return {
        "schema_version": "q4_request_intake_v0", "input_valid": False,
        "metric_pass": None, "applicability_pass": False,
        "release_applicability": "UNESTABLISHED", "process_exit": 2,
        "evaluation_binding": evaluation_binding, "source_bindings": [],
        "preserved_inputs": None, "report": None, "verification": None,
        "diagnostics": [], "production_gate_eligible": False, "authority_effect": "none",
    }


def consume(repo, evaluation_binding, *, consumer="producer", environment=None):
    """Read explicit selected inputs; preserve a valid negative or coded refusal.

    Raw UTF-8 metadata is retained verbatim in the public record. The closed
    request schemas admit neither prompts nor model responses. No absolute input
    path or raw environment appears in the record. Admission reopens the caller's
    selected files and independently reconstructs the report without producer use.
    """
    repo = Path(repo).absolute()
    environment = dict(os.environ if environment is None else environment)
    result = empty_result(evaluation_binding)
    try:
        io.require(consumer in ("producer", "admission"), "q4_context_rejected")
        io.require(type(evaluation_binding) is dict and set(evaluation_binding) == {
            "source_commit", "repository", "run_key", "run_mode"} and
            evaluation_binding["run_mode"] == "prod" and
            all(type(value) is str and 0 < len(value) <= 4096
                for value in evaluation_binding.values()), "q4_context_rejected")
        profile, sources = load_profile(repo, evaluation_binding["source_commit"])
        io.require(profile["mode"] == REQUEST_MODE, "q4_request_mode_required")
        result["source_bindings"] = sources
        selected = _environment_selection(environment)
        selection_locations_preflight(repo, selected)
        plan_raw = io.read_file(selected["PULSE_Q4_PLAN_PATH"], LIMITS["plan_bytes"],
                                selected["PULSE_Q4_PLAN_SHA256"])
        observations_raw = io.read_file(selected["PULSE_Q4_OBSERVATIONS_PATH"],
                                       LIMITS["observations_bytes"],
                                       selected["PULSE_Q4_OBSERVATIONS_SHA256"])
        arguments = {
            "expected_plan_sha256": selected["PULSE_Q4_PLAN_SHA256"],
            "expected_observations_sha256": selected["PULSE_Q4_OBSERVATIONS_SHA256"],
            "spec_raw": io.read_file(repo / io.SPEC_PATH, 128 * 1024, io.SPEC_SHA256),
            "resources_root": repo,
        }
        import check_q4_request_report_v0 as checker
        if consumer == "producer":
            import build_q4_request_report_v0 as producer
            report = producer.build_report(plan_raw, observations_raw, **arguments)
        else:
            report = checker.reconstruct_report(plan_raw, observations_raw, **arguments)
        receipt = checker.verify_report(io.encode(report), plan_raw, observations_raw, **arguments)
        result.update(
            input_valid=True, metric_pass=report["metric_pass"], process_exit=1,
            preserved_inputs={"plan_utf8": plan_raw.decode("utf-8"),
                              "observations_utf8": observations_raw.decode("utf-8")},
            report=report, verification=receipt,
            diagnostics=([] if report["metric_pass"] else ["q4_metric_failed"]) +
                        ["q4_applicability_unestablished"],
        )
        io.require(len(io.encode(result)) <= LIMITS["public_result_bytes"], "q4_public_record_limit")
    except Exception as error:
        code = error.code if isinstance(error, io.Q4Error) else "q4_intake_rejected"
        result.update(input_valid=False, metric_pass=None, process_exit=2,
                      preserved_inputs=None, report=None, verification=None, diagnostics=[code])
    return result


def admit(repo, public_path, run_identity, subject, *, environment=None):
    """Reopen raw evidence and compare every field before release applicability."""
    binding = {"source_commit": run_identity.get("git_sha"),
               "repository": subject.get("repository"),
               "run_key": run_identity.get("run_key"),
               "run_mode": run_identity.get("run_mode")}
    io.require(binding["source_commit"] == subject.get("commit_sha"), "q4_admission_rejected")
    mode = selected_mode(repo, binding["source_commit"])
    if mode == REFERENCE_MODE:
        # Source and narrow TEST policy were checked by selected_mode. This
        # preserves the former aggregate fixture's mechanical admission only.
        return {"mode": REFERENCE_MODE, "production_gate_eligible": False,
                "authority_effect": "none"}
    raw = io.read_file(public_path, LIMITS["public_result_bytes"])
    recorded = io.strict_json(raw)
    current = consume(repo, binding, consumer="admission", environment=environment)
    io.require(raw == io.encode(recorded) == io.encode(current), "q4_admission_rejected")
    io.require(current["input_valid"] is True and current["metric_pass"] is True,
               "q4_admission_rejected")
    io.require(current["applicability_pass"] is True and
               current["release_applicability"] == "ESTABLISHED",
               "q4_applicability_unestablished")
    return current
