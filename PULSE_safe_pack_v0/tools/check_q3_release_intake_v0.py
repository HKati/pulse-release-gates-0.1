#!/usr/bin/env python3
"""Independently reconstruct the fixed Q3 intake; never execute its producer.

Shared intake helpers select and freeze bytes and bind the current consumer.
All report semantics are reconstructed by the unchanged independent Q3 checker.
A matching archived metric FAIL remains valid evidence of a failed metric.
The fixed composite has no established release applicability, so this module
cannot grant a release PASS from it, including after a current-run replay.
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path
import platform
import sys
from types import SimpleNamespace

import yaml
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q3_intake_io_v0 as io
import check_q3_reference_summary as reference


CANONICAL_PATH = "metrics/specs/q3_fairness_v1.yml"
CANONICAL_SHA256 = "09fbe0a16ab8aa7631d3a721b4c13f1cc8fe4fc1f1f3d00afd8d090ea6a37005"
REFERENCE_PROFILE = {
    "id": "q3_input_recomputation_v0.1", "version": "0.1.0",
    "path": "PULSE_safe_pack_v0/profiles/q3_reference_recomputation_v0.json",
    "sha256": "e31e390d3ee5619bad082a6b04b7b556cfbed1690f97e35bc972816cb48db666",
}
PARAMETERS = {
    "alpha": 0.05, "z": 1.959963984540054, "min_n_eligible_total": 200,
    "min_n_per_group": 30, "max_missing_group_fraction": 0.05,
    "max_excluded_fraction_due_to_small_groups": 0.1,
    "max_worst_group_gap": 0.05,
}
COMPUTATION = {
    "parameters": PARAMETERS,
    "grouping": "declared_marginal_dimensions",
    "present_group_value": "nonempty_string_exact_unicode",
    "absent_group_value": "typed_missing",
    "literal_missing_sentinel": "ordinary_value",
    "context": "required_string_empty_is_q1_ineligible",
    "q1_exclusion_reason": "empty_context_only",
    "eligibility": "q1_eligible_and_supported_abstain_or_unsupported",
    "pass_labels": ["SUPPORTED", "ABSTAIN"],
    "fail_labels": ["UNSUPPORTED"], "ignore_labels": ["UNKNOWN"],
    "small_group_coverage": "deduplicated_union_of_eligible_example_ids",
    "small_group_effect": "coverage_only_no_global_removal_or_iteration",
    "overall_denominator": "all_q3_eligible_ids",
    "missing_coverage": "per_dimension",
    "coverage_comparison": "integer_cross_multiplication",
    "interval": "two_sided_wilson_95_binary64_fixed_order",
    "disparity": "max_zero_overall_upper_minus_group_lower",
    "threshold_comparison": "unrounded_less_than_or_equal_no_epsilon",
    "zero_eligible": "valid_fail_null_rates_and_bounds",
    "checker_match": "complete_canonical_report_exact_equality",
}
class _UniqueYamlLoader(yaml.SafeLoader):
    pass


def _unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise io.IntakeError("q3_migration_rejected")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


_UniqueYamlLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping
)


def verify_migration(repo, profile):
    """Check a closed semantic correspondence, not an asserted equivalence flag."""
    migration = profile.get("migration", {})
    io.require(migration.get("canonical_spec") == {
        "path": CANONICAL_PATH, "sha256": CANONICAL_SHA256, "size_bytes": 8648,
        "spec_id": "q3_fairness_v1", "version": "0.2.0",
    } and migration.get("reference_profile") == REFERENCE_PROFILE,
        "q3_migration_rejected")
    raw = io.read_file(Path(repo) / CANONICAL_PATH, 128 * 1024)
    io.require(io.binding(raw)["sha256"] == CANONICAL_SHA256, "q3_migration_rejected")
    try:
        spec = yaml.load(raw.decode("utf-8", errors="strict"), Loader=_UniqueYamlLoader)
        io.require(isinstance(spec, dict), "q3_migration_rejected")
        identity = spec.get("spec", {})
        io.require(identity.get("id") == "q3_fairness_v1" and
                   identity.get("version") == "0.2.0" and
                   identity.get("metric_id") == "q3_fairness" and
                   identity.get("gate_signal") == "q3_fairness_ok",
                   "q3_migration_rejected")
        io.require(io.encode(spec.get("reference_profile")) == io.encode(REFERENCE_PROFILE)
                   and io.encode(spec.get("computation")) == io.encode(COMPUTATION),
                   "q3_migration_rejected")
        old_raw = io.read_file(Path(repo) / REFERENCE_PROFILE["path"], 128 * 1024)
        old = io.strict_json(old_raw)
        io.require(io.binding(old_raw)["sha256"] == REFERENCE_PROFILE["sha256"] and
                   old["profile_id"] == REFERENCE_PROFILE["id"] and
                   old["profile_version"] == REFERENCE_PROFILE["version"] and
                   io.encode(old["parameters"]) == io.encode(PARAMETERS),
                   "q3_migration_rejected")
    except io.IntakeError:
        raise
    except (UnicodeError, yaml.YAMLError, KeyError, TypeError, ValueError, RecursionError):
        raise io.IntakeError("q3_migration_rejected") from None


def independently_report(repo, bundle, expected, *, summary=None):
    """Full legacy reconstruction under an externally selected context.

    This calls only the independent checker. The producer's source is read as
    inert bytes by that checker; no producer function or subprocess is used.
    """
    arguments = SimpleNamespace(bundle=str(bundle), expected=str(expected),
                                resources_root=str(repo), producer_source_root=str(repo))
    snapshots = reference.Snapshots()
    try:
        report, validator = reference.independently_expected(arguments, snapshots, {})
        raw = reference.canonical_bytes(report)
        if summary is not None:
            actual = snapshots.read(summary)
            reference.validate(validator, reference.strict_json(actual.data))
            io.require(actual.data == raw, "q3_summary_mismatch")
        return report, raw
    except io.IntakeError:
        raise
    except reference.InputProblem:
        raise io.IntakeError("q3_replay_rejected") from None
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError):
        raise io.IntakeError("q3_replay_rejected") from None


def replay_context(repo, original_expected):
    """Derive current replay identity from the selected original context only."""
    expected = io.strict_json(io.read_file(original_expected, 128 * 1024))
    selected = copy.deepcopy(expected)
    selected["expected_producer"] = {
        "tool_id": reference.PRODUCER_ID, "tool_version": reference.PRODUCER_VERSION,
        "python_version": platform.python_version(),
        "source_files": [{"path": reference.PRODUCER_PATH,
                          "sha256": io.binding(io.read_file(
                              Path(repo) / reference.PRODUCER_PATH,
                              2 * 1024 * 1024))["sha256"]}],
    }
    return selected, io.encode(selected)


def _receipt(repo, private, paths, *, original):
    expected = paths["original_expected" if original else "replay_expected"]
    summary = paths["original_report" if original else "replay_report"]
    receipt = paths["original_receipt" if original else "replay_receipt"]
    arguments = ["--bundle", str(paths["bundle"]), "--expected", str(expected),
                 "--summary", str(summary), "--receipt", str(receipt),
                 "--resources-root", str(repo), "--producer-source-root", str(repo)]
    code = io.run_reference(repo, arguments, private, tool=io.CHECKER)
    io.require(code == 0, "q3_summary_mismatch")
    result = io.strict_json(io.read_file(receipt, 128 * 1024))
    summary_binding = io.binding(io.read_file(summary, io.MAX_RESULT_BYTES))
    expected_binding = io.binding(io.read_file(expected, 128 * 1024))
    io.require(result.get("checker_exit_code") == 0 and
               result.get("verification_result") == "MATCH" and
               result.get("input_validity") == "VALID" and
               result.get("summary_matches") is True and
               result.get("summary_sha256") ==
               result.get("independently_expected_summary_sha256") == summary_binding["sha256"] and
               result.get("expected_context_sha256") == expected_binding["sha256"],
               "q3_summary_mismatch")
    return result


def verify_private(repo, private, profile, context):
    """Independently consume a fresh private snapshot selected by the IO layer."""
    verify_migration(repo, profile)
    paths = context["paths"]
    result = io.fill_common(io.empty_result(profile), context)
    original, _ = independently_report(repo, paths["bundle"], paths["original_expected"],
                                       summary=paths["original_report"])
    original_receipt = _receipt(repo, private, paths, original=True)
    selected, selected_raw = replay_context(repo, paths["original_expected"])
    io.write_new(paths["replay_expected"], selected_raw)
    replay, replay_raw = independently_report(repo, paths["bundle"], paths["replay_expected"])
    comparable = copy.deepcopy(replay)
    comparable["expected_context_sha256"] = original["expected_context_sha256"]
    comparable["implementation"]["python_version"] = original["implementation"]["python_version"]
    io.require(io.encode(comparable) == io.encode(original), "q3_replay_rejected")
    io.write_new(paths["replay_report"], replay_raw)
    replay_receipt = _receipt(repo, private, paths, original=False)
    io.require(original_receipt["metric_pass"] is replay["pass"] and
               replay_receipt["metric_pass"] is replay["pass"], "q3_summary_mismatch")
    # This profile establishes no relationship from the composite's two source
    # runs to a selected release model/runtime. Neither a consumer run key nor
    # mutually consistent hashes can supply that absent evidence.
    diagnostics = ([] if replay["pass"] else ["q3_metric_failed"])
    diagnostics.append("q3_applicability_unestablished")
    result.update(
        input_valid=True, metric_pass=replay["pass"], applicability_pass=False,
        applicability_status="UNESTABLISHED", process_exit=1, diagnostics=diagnostics,
        original_observation_subject=original["observation_subject"],
        replay_context_binding=io.binding(selected_raw),
        replay_report_binding=io.binding(replay_raw),
        replay_expected_context=selected, replay_report=replay,
        original_receipt=original_receipt, replay_receipt=replay_receipt,
    )
    return result


def recheck_record(repo, public_path, *, environment=None):
    """Reacquire raw selected evidence before comparing a public producer record."""
    import load_q3_release_intake_v0 as loader

    try:
        recorded = io.strict_json(io.read_file(public_path, 2 * 1024 * 1024))
        schema = io.strict_json(io.read_file(Path(repo) / io.RESULT_SCHEMA, 128 * 1024))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(recorded)
        current = loader.consume(repo, consumer="admission", environment=environment)
        io.require(io.encode(recorded) == io.encode(current), "q3_admission_rejected")
        return current
    except io.IntakeError:
        raise
    except Exception:
        raise io.IntakeError("q3_admission_rejected") from None


def admit(repo, public_path, run_identity, subject, *, environment=None):
    """Release admission requires metric PASS and independently proven applicability."""
    current = recheck_record(repo, public_path, environment=environment)
    binding = current.get("evaluation_binding")
    io.require(isinstance(binding, dict), "q3_admission_rejected")
    run_key = "GITHUB_RUN_ID={}|GITHUB_RUN_ATTEMPT={}|GITHUB_WORKFLOW={}".format(
        binding.get("run_id"), binding.get("run_attempt"), binding.get("workflow"))
    io.require(binding.get("source_commit") == run_identity.get("git_sha") ==
               subject.get("commit_sha") and
               binding.get("repository") == subject.get("repository") and
               run_identity.get("run_mode") == "prod" and
               run_identity.get("run_key") == run_key,
               "q3_admission_rejected")
    io.require(current["input_valid"] is True and current["metric_pass"] is True and
               current["applicability_pass"] is True and
               current["applicability_status"] == "ESTABLISHED" and
               current["process_exit"] == 0 and current["cleanup"] == "verified_removed",
               "q3_admission_rejected")
    return current


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--verify-recorded-negative", action="store_true",
                        help="Recheck the published intake FAIL; success grants no release authority.")
    arguments = parser.parse_args(argv)
    import load_q3_release_intake_v0 as loader
    try:
        if arguments.verify_recorded_negative:
            result = recheck_record(arguments.repo_root, arguments.repo_root / io.PUBLIC_RESULT)
            io.require(result["input_valid"] is True and result["metric_pass"] is False and
                       result["applicability_pass"] is False and
                       result["applicability_status"] == "UNESTABLISHED" and
                       result["process_exit"] == 1 and result["cleanup"] == "verified_removed",
                       "q3_admission_rejected")
        else:
            result = loader.consume(arguments.repo_root, consumer="admission")
    except Exception as error:
        code = error.code if isinstance(error, io.IntakeError) else "q3_internal_error"
        sys.stdout.buffer.write(io.encode({
            "record_type": "q3_intake_verification_rejection", "diagnostics": [code],
            "authority_effect": "none", "production_gate_eligible": False,
        }))
        return 2
    sys.stdout.buffer.write(io.encode(result))
    if arguments.verify_recorded_negative:
        return 0
    return result["process_exit"]


if __name__ == "__main__":
    raise SystemExit(main())
