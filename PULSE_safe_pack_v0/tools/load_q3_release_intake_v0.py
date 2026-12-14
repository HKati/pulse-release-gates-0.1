#!/usr/bin/env python3
"""Reconstruct the reviewed archived Q3 input without new model execution.

Historical anchors stay unchanged. A separately named expected context binds
the unchanged producer to the current arithmetic-replay interpreter. That
consumer identity does not supply missing current-release applicability.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path
import platform
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q3_intake_io_v0 as io


def _migration(repo, profile):
    import yaml
    migration = profile["migration"]
    canonical = yaml.safe_load(io.read_file(repo / io.CANONICAL_SPEC, 128 * 1024,
                                           migration["canonical_spec"]["sha256"]))
    reference = io.strict_json(io.read_file(repo / io.REFERENCE_PROFILE, 128 * 1024,
                                           migration["reference_profile"]["sha256"]))
    io.require(canonical["spec"]["id"] == "q3_fairness_v1" and
               canonical["spec"]["version"] == "0.2.0" and
               canonical["reference_profile"] == migration["reference_profile"] and
               canonical["computation"]["parameters"] == reference["parameters"] and
               canonical["computation"]["small_group_coverage"] ==
               "deduplicated_union_of_eligible_example_ids" and
               canonical["computation"]["small_group_effect"] ==
               "coverage_only_no_global_removal_or_iteration", "q3_migration_rejected")


def _check(repo, private, paths, *, historical):
    expected = paths["original_expected" if historical else "replay_expected"]
    summary = paths["original_report" if historical else "replay_report"]
    receipt = paths["original_receipt" if historical else "replay_receipt"]
    rc = io.run_reference(repo, ["--bundle", str(paths["bundle"]), "--expected", str(expected),
                                "--summary", str(summary), "--receipt", str(receipt),
                                "--resources-root", str(repo), "--producer-source-root", str(repo)],
                          private)
    code = "q3_original_report_rejected" if historical else "q3_summary_mismatch"
    io.require(rc == 0, code)
    result = io.strict_json(io.read_file(receipt, io.MAX_RESULT_BYTES))
    summary_raw = io.read_file(summary, io.MAX_RESULT_BYTES)
    expected_raw = io.read_file(expected, io.MAX_RESULT_BYTES)
    io.require(result["checker_exit_code"] == 0 and result["verification_result"] == "MATCH" and
               result["input_validity"] == "VALID" and result["summary_matches"] is True and
               result["summary_sha256"] == result["independently_expected_summary_sha256"] ==
               io.digest(summary_raw) and result["expected_context_sha256"] == io.digest(expected_raw),
               code)
    return result


def produce_private(repo, private, profile, context):
    """Use unchanged reviewed producer; a separate checker verifies both reports."""
    paths = context["paths"]
    result = io.fill_common(io.empty_result(profile), context)
    _migration(repo, profile)
    original_receipt = _check(repo, private, paths, historical=True)
    original_expected = io.strict_json(io.read_file(paths["original_expected"], io.MAX_RESULT_BYTES))
    original_report = io.strict_json(io.read_file(paths["original_report"], io.MAX_RESULT_BYTES))
    io.require(original_expected["observation_subject"] == profile["original_observation_subject"] and
               original_expected["observation_subject"]["runtime_identity"] is None,
               "q3_original_report_rejected")

    # This expectation comes from the fixed input anchor and reviewed executing
    # source/runtime, never from a producer-supplied identity or cached verdict.
    replay_expected = copy.deepcopy(original_expected)
    replay_expected["expected_producer"] = {
        "tool_id": "PULSE_q3_reference", "tool_version": "0.1.0",
        "python_version": platform.python_version(),
        "source_files": [{"path": io.PRODUCER,
                          "sha256": io.digest(io.read_file(repo / io.PRODUCER, 128 * 1024))}],
    }
    replay_context_raw = io.encode(replay_expected)
    io.write_new(paths["replay_expected"], replay_context_raw)
    producer_rc = io.run_reference(
        repo, ["--bundle", str(paths["bundle"]), "--expected", str(paths["replay_expected"]),
               "--out", str(paths["replay_report"]), "--resources-root", str(repo),
               "--producer-source-root", str(repo)], private, tool=io.PRODUCER)
    io.require(producer_rc in (0, 1), "q3_replay_rejected")
    replay_raw = io.read_file(paths["replay_report"], io.MAX_RESULT_BYTES)
    replay_report = io.strict_json(replay_raw)
    io.validate(replay_report, io.read_file(repo / io.REFERENCE_RESULT_SCHEMA, 128 * 1024))
    io.require(replay_report["input_validity"] == "VALID" and
               producer_rc == (0 if replay_report["pass"] else 1), "q3_replay_rejected")
    replay_receipt = _check(repo, private, paths, historical=False)

    # Exact historical arithmetic must survive the interpreter-context split.
    # Only the explicit current interpreter and resulting expectation hash may
    # differ; the original subject, labels, counts and outcome cannot change.
    comparable = copy.deepcopy(replay_report)
    comparable["expected_context_sha256"] = original_report["expected_context_sha256"]
    comparable["implementation"]["python_version"] = original_report["implementation"]["python_version"]
    io.require(io.encode(comparable) == io.encode(original_report), "q3_summary_mismatch")
    metric = replay_report["pass"]
    io.require(type(metric) is bool and replay_receipt["metric_pass"] is metric and
               original_receipt["metric_pass"] is metric, "q3_summary_mismatch")
    result.update(input_valid=True, metric_pass=metric, process_exit=1,
                  diagnostics=(["q3_metric_failed"] if not metric else []) +
                              ["q3_applicability_unestablished"],
                  original_observation_subject=original_expected["observation_subject"],
                  replay_context_binding=io.binding(replay_context_raw),
                  replay_report_binding=io.binding(replay_raw),
                  replay_expected_context=replay_expected, replay_report=replay_report,
                  original_receipt=original_receipt, replay_receipt=replay_receipt)
    return result


def consume(repo, *, consumer="producer", environment=None):
    """Reacquire selected bytes separately for producer and independent admission.

    No selector, transport token, URL, alternate source or archive-supplied code
    is accepted. Every successfully processed selected record retains false
    applicability and exit 1, including a possible valid metric PASS.
    """
    repo = Path(repo).absolute()
    env = dict(os.environ if environment is None else environment)
    profile = io.load_profile(repo)
    result = io.empty_result(profile)
    work = None
    try:
        io.require(consumer in ("producer", "admission"), "q3_context_rejected")
        with io.interrupt_boundary(profile["limits"]["seconds"]):
            parent = env.get("PULSE_Q3_SUPERVISOR_ROOT") or env.get("RUNNER_TEMP")
            with io.private_workspace(repo, parent) as work:
                private = work["path"]
                context = io.prepare_inputs(repo, private, profile, env)
                io.fill_common(result, context)
                if consumer == "producer":
                    result = produce_private(repo, private, profile, context)
                else:
                    # The admission implementation derives expected report bytes
                    # through the independent checker; it never invokes producer.
                    import check_q3_release_intake_v0 as admission
                    result = admission.verify_private(repo, private, profile, context)
            result["cleanup"] = "verified_removed"
    except io.IntakeError as exc:
        result.update(input_valid=False, metric_pass=None, process_exit=2, diagnostics=[exc.code],
                      replay_context_binding=None, replay_report_binding=None,
                      replay_expected_context=None, replay_report=None,
                      original_receipt=None, replay_receipt=None)
    except Exception:
        result.update(input_valid=False, metric_pass=None, process_exit=2,
                      diagnostics=["q3_internal_error"], replay_context_binding=None,
                      replay_report_binding=None, replay_expected_context=None,
                      replay_report=None, original_receipt=None, replay_receipt=None)
    finally:
        if work is not None:
            result["cleanup"] = "verified_removed" if work["cleanup_verified"] else "not_established"
    io.validate(result, io.read_file(repo / io.RESULT_SCHEMA, 256 * 1024))
    return result
