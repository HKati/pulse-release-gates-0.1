#!/usr/bin/env python3
"""Reconstruct one recorded retained-job guard carrier without executing it.

A completed report verifies preserved bytes and their declared relationships.
It does not authenticate stored GitHub API responses, physically count native
invocations, grant owner consent, or confer runtime/property/release authority.
An incomplete prefix receives preservation-only classification.
"""
from __future__ import annotations

import argparse
import io
import os
from pathlib import Path
import re
import stat
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_task_guard_carrier_v0 as carrier
import prepare_required_gate_idempotence_containment_task_guard_acquisition_v0 as admission
import check_required_gate_idempotence_containment_task_guard_selection_v0 as selection
import check_required_gate_idempotence_containment_task_guard_attempt_v0 as attempt

DECISION_ZIP_LIMIT = 1048576
DECISION_BYTES_LIMIT = 65536
_DECISION = re.compile(r"decisions/([1-9][0-9]{0,18})/(decision\.json|run\.json|artifact\.json|artifact\.zip)\Z")


def _decision_archive(raw, metadata, decision_bytes):
    carrier.need(type(raw) is bytes and 0 < len(raw) <= DECISION_ZIP_LIMIT, "decision_zip_extent")
    carrier.need("sha256:" + carrier.binding(raw)["sha256"] == metadata["digest"], "decision_zip_digest")
    carrier.need(metadata["size_in_bytes"] == len(raw), "decision_zip_size")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            carrier.need(len(infos) == 1, "decision_zip_members")
            member = infos[0]
            mode = (member.external_attr >> 16) & 0xFFFF
            carrier.need(member.filename == "decision.json" and not member.is_dir()
                         and not member.flag_bits & 1 and not stat.S_ISLNK(mode)
                         and (stat.S_IFMT(mode) in (0, stat.S_IFREG))
                         and member.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                         and 0 < member.file_size <= DECISION_BYTES_LIMIT,
                         "decision_zip_member")
            carrier.need(archive.read(member) == decision_bytes, "decision_zip_content")
    except carrier.CarrierError:
        raise
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise carrier.CarrierError("decision_zip_invalid") from exc


def _publication(files, manifest):
    publication = carrier.parse(files["publication.json"])
    created = carrier.validate_artifact(publication, manifest["origin"], "review")
    carrier.verify_review_archive(files["review-artifact.zip"], publication, files)
    observation = carrier.parse(files["publication-observation.json"], require_canonical=True)
    carrier.keys(observation, ("observed_at", "artifact_id", "artifact_sha256", "review_manifest_sha256"),
                 "publication_observation_shape")
    published_at = carrier.integer(observation["observed_at"], 1)
    carrier.need(created <= published_at < carrier.timestamp(publication["expires_at"])
                 and observation["artifact_id"] == publication["id"]
                 and type(observation["artifact_id"]) is int
                 and "sha256:" + observation["artifact_sha256"] == publication["digest"]
                 and observation["review_manifest_sha256"] == carrier.binding(files["review/review-manifest.json"])["sha256"],
                 "publication_observation_relationship")
    carrier.digest(observation["artifact_sha256"])
    return published_at, carrier.review_deadline(manifest, published_at)


def _decisions(files, record, manifest, published_at, deadline):
    groups = {}
    for path in files:
        if not path.startswith("decisions/"):
            continue
        match = _DECISION.fullmatch(path)
        carrier.need(match is not None, "decision_member_name")
        run_id = int(match.group(1))
        groups.setdefault(run_id, {})[match.group(2)] = files[path]
    carrier.need(0 < len(groups) <= 32, "decision_count")
    target = {
        "target_run_id": manifest["origin"]["run_id"], "target_run_attempt": 1,
        "target_source_commit": manifest["origin"]["source_commit"],
        "selection_sha256": carrier.binding(files["review/selection.json"])["sha256"],
        "review_manifest_sha256": carrier.binding(files["review/review-manifest.json"])["sha256"],
    }
    decisions = []
    for run_id, group in sorted(groups.items()):
        carrier.need(set(group) == {"decision.json", "run.json", "artifact.json", "artifact.zip"},
                     "decision_originals_missing")
        value = carrier.parse(group["decision.json"], DECISION_BYTES_LIMIT, require_canonical=True)
        run = carrier.parse(group["run.json"])
        artifact = carrier.parse(group["artifact.json"])
        _decision_archive(group["artifact.zip"], artifact, group["decision.json"])
        decision = carrier.validate_decision(value, target, run, artifact, published_at, deadline,
                                            record["decision_observation_completed_at"])
        carrier.need(value["origin"]["run_id"] == run_id, "decision_path_identity")
        decisions.append(decision)
    carrier.need(record["selected_decision_run_id"] in groups, "selected_decision_missing")
    carrier.need(all(value == "approve" for value in decisions), "decision_rejected_or_contradictory")
    return set(groups)


def _rechecks(files, record, manifest, published_at, deadline, decision_ids):
    before = carrier.parse(files["acquisition-run.json"])
    after = carrier.parse(files["acquisition-run-rechecked.json"])
    carrier.validate_run(after, record["origin"])
    for field in ("created_at", "run_started_at"):
        carrier.need(before[field] == after[field], "run_recheck_changed")
    publication = carrier.parse(files["publication.json"])
    publication_after = carrier.parse(files["publication-rechecked.json"])
    carrier.validate_artifact(publication_after, record["origin"], "review")
    for field in ("id", "name", "size_in_bytes", "digest", "workflow_run", "created_at"):
        carrier.same(publication_after[field], publication[field], "publication_recheck_changed")
    selected = carrier.parse(files["review/selection.json"], require_canonical=True)
    carrier.need(type(selected.get("environment")) is dict, "selected_environment")
    carrier.same(carrier.parse(files["context-recheck.json"], require_canonical=True),
                 selected["environment"], "selected_context_changed")
    invocation = carrier.parse(files["invocation.json"], require_canonical=True)
    carrier.keys(invocation, ("invocation_ordinal", "started_at", "selected_decision_run_id", "review_manifest_sha256"),
                 "invocation_shape")
    carrier.need(type(invocation["invocation_ordinal"]) is int and invocation["invocation_ordinal"] == 1,
                 "invocation_ordinal")
    started_at = carrier.integer(invocation["started_at"], 1)
    carrier.need(record["decision_observation_completed_at"] <= started_at <= deadline
                 and started_at <= record["finished_at"]
                 and manifest["job_deadline"] - started_at >= carrier.NATIVE_RESERVE_SECONDS
                 and started_at < carrier.timestamp(publication_after["expires_at"]), "invocation_timeline")
    carrier.need(type(invocation["selected_decision_run_id"]) is int
                 and invocation["selected_decision_run_id"] == record["selected_decision_run_id"]
                 and invocation["review_manifest_sha256"] == carrier.binding(files["review/review-manifest.json"])["sha256"],
                 "invocation_review_binding")
    observations = carrier.parse(files["api/decision-observations.json"], require_canonical=True)
    carrier.keys(observations, ("observations",), "decision_observations_shape")
    rows = observations["observations"]
    carrier.need(type(rows) is list and 2 <= len(rows) <= 246, "decision_observation_count")
    previous_time, previous_eligible = published_at, set()
    for row in rows:
        carrier.keys(row, ("observed_at", "run_ids", "pending_run_ids", "eligible_run_ids", "result"),
                     "decision_observation_shape")
        observed_at = carrier.integer(row["observed_at"], 1)
        carrier.need(published_at < observed_at and previous_time <= observed_at <= deadline,
                     "decision_observation_timeline")
        sets = {}
        for field in ("run_ids", "pending_run_ids", "eligible_run_ids"):
            values = row[field]
            carrier.need(type(values) is list and len(values) <= 1000, "decision_observation_ids")
            for value in values:
                carrier.integer(value, 1)
            carrier.need(len(values) == len(set(values)), "decision_observation_duplicate")
            sets[field] = set(values)
        carrier.need(sets["pending_run_ids"] <= sets["run_ids"]
                     and sets["eligible_run_ids"] <= sets["run_ids"]
                     and previous_eligible <= sets["eligible_run_ids"] <= decision_ids,
                     "decision_observation_members")
        expected = "wait" if sets["pending_run_ids"] or not sets["eligible_run_ids"] else "approve"
        carrier.need(row["result"] == expected, "decision_observation_result")
        previous_time, previous_eligible = observed_at, sets["eligible_run_ids"]
    carrier.need(rows[-1]["result"] == "approve" and not rows[-1]["pending_run_ids"]
                 and previous_eligible == decision_ids
                 and rows[-1]["observed_at"] == record["decision_observation_completed_at"],
                 "final_decision_observation")


def _review_evidence(files, manifest):
    original = admission.verify_original_packet(files[admission.ARCHIVE_MEMBER])
    value = carrier.parse(files["review/prerequisite-admission.json"], require_canonical=True)
    admission.verify_admission(value, manifest["origin"]["source_commit"])
    for path, source in (("review/build_record.json", "build/build.json"),
                         ("review/probe.elf", "build/build-1/probe.elf"),
                         ("review/policy.json", "build/policy.json")):
        carrier.need(files[path] == original[source], "review_original_binding")
    carrier.need(files["review/build-report-1.json"] == files["review/build-report-2.json"],
                 "build_reports_differ")
    admission.verify_fresh_build_report(files["review/build-report-1.json"],
                                       files["review/build_record.json"], files["review/policy.json"])
    report = selection.verify_selection(
        selection_bytes=files["review/selection.json"],
        expected_selection_sha256=carrier.binding(files["review/selection.json"])["sha256"],
        build_record_bytes=files["review/build_record.json"],
        expected_build_record_sha256=admission.BUILD_SHA256,
        probe_bytes=files["review/probe.elf"], expected_probe_sha256=admission.PROBE_SHA256,
        policy_bytes=files["review/policy.json"], accepted_policy_sha256=admission.POLICY_SHA256)
    carrier.need(report["status"] == "accepted_recorded_guard_selection"
                 and report["selection_verified"] is True
                 and selection.canonical(report) == files["review/selection-verification.json"],
                 "selection_report_relationship")
    return report


def _native_evidence(files):
    originals = {path.removeprefix("attempt/"): raw for path, raw in files.items() if path.startswith("attempt/")}
    carrier.need(set(originals) == set(attempt.BUNDLE_FILES) | {"qualification.json"}, "native_bundle_inventory")
    for name in ("selection.json", "build_record.json", "probe.elf", "policy.json"):
        carrier.need(originals[name] == files["review/" + name], "native_selected_input_changed")
    reconstructed = attempt.verify_attempt(
        attempt_bytes=originals["attempt.json"], expected_attempt_sha256=carrier.binding(originals["attempt.json"])["sha256"],
        request_bytes=originals["request.json"], expected_request_sha256=carrier.binding(originals["request.json"])["sha256"],
        selection_bytes=originals["selection.json"], expected_selection_sha256=carrier.binding(originals["selection.json"])["sha256"],
        build_record_bytes=originals["build_record.json"], expected_build_record_sha256=admission.BUILD_SHA256,
        probe_bytes=originals["probe.elf"], expected_probe_sha256=admission.PROBE_SHA256,
        policy_bytes=originals["policy.json"], accepted_policy_sha256=admission.POLICY_SHA256,
        qualification_bytes=originals["qualification.json"])
    carrier.need(files["checks/attempt-1.json"] == files["checks/attempt-2.json"]
                 == attempt.canonical(reconstructed), "attempt_checker_reports_differ")
    carrier.need(reconstructed["status"] == "accepted_native_selected_guard_attempt"
                 and reconstructed["execution_mode"] == "native"
                 and reconstructed["invocation_count"] == 1
                 and reconstructed["selected_attempt_verified"] is True
                 and reconstructed["native_selected_guard_attempt_verified"] is True
                 and reconstructed["complete_guard_probe_sequence_verified"] is True
                 and reconstructed["observer_exit_required"] is False
                 and type(reconstructed["qualification_report"]) is dict
                 and type(reconstructed["qualification_report"].get("case_count")) is int
                 and reconstructed["qualification_report"]["case_count"] == 21,
                 "native_endpoint_not_accepted")
    return reconstructed


def verify_packet(files, *, record_bytes, expected_record_sha256, expected_source_commit):
    """Verify an immutable in-memory snapshot. This function never launches code."""
    carrier.digest(expected_record_sha256)
    carrier.digest(expected_source_commit, commit=True)
    carrier.need(carrier.binding(record_bytes)["sha256"] == expected_record_sha256, "record_digest")
    record = carrier.parse(record_bytes, require_canonical=True)
    carrier.validate_acquisition_record(record)
    carrier.need(record["origin"]["source_commit"] == expected_source_commit, "expected_source_commit")
    carrier.need("acquisition.json" not in files, "record_in_inventory")
    carrier.same(record["files"], carrier.inventory(files), "packet_inventory")
    complete = record["status"] == "completed"
    decision_count = 0
    reconstructed = None
    if complete:
        required = set(carrier.REVIEW_FILES) | {
            "review/review-manifest.json", admission.ARCHIVE_MEMBER,
            "publication.json", "publication-observation.json", "acquisition-run.json", "review-artifact.zip",
            "acquisition-run-rechecked.json", "publication-rechecked.json", "context-recheck.json",
            "invocation.json", "api/decision-observations.json",
            "checks/attempt-1.json", "checks/attempt-2.json",
        }
        carrier.need(required <= set(files), "completed_originals_missing")
        manifest = carrier.validate_review_manifest(files["review/review-manifest.json"], files)
        carrier.same(manifest["origin"], record["origin"], "review_origin_changed")
        run = carrier.parse(files["acquisition-run.json"])
        times = carrier.validate_run(run, record["origin"])
        carrier.need(times["started_at"] <= manifest["job_started_at"] <= manifest["prepared_at"]
                     and manifest["prepared_at"] <= record["decision_observation_completed_at"]
                     <= record["finished_at"] <= manifest["job_deadline"], "acquisition_timeline")
        published_at, deadline = _publication(files, manifest)
        decision_ids = _decisions(files, record, manifest, published_at, deadline)
        decision_count = len(decision_ids)
        _rechecks(files, record, manifest, published_at, deadline, decision_ids)
        _review_evidence(files, manifest)
        reconstructed = _native_evidence(files)
        # A checker import or an evidence replay must not silently change the
        # reviewed source bytes during this independent pass.
        carrier.same(carrier.source_inventory(), manifest["sources"], "sources_changed_during_check")
    return {
        "record_type": carrier.REPORT_TYPE, "profile": carrier.PROFILE,
        "status": "verified_recorded_native_guard_carrier" if complete else "preserved_incomplete_guard_carrier",
        "record": carrier.binding(record_bytes), "source_commit": expected_source_commit,
        "run_id": record["origin"]["run_id"], "run_attempt": 1,
        "preservation_inventory_verified": True, "preserved_member_count": len(files),
        "recorded_review_decision_relationship_verified": complete,
        "recorded_decision_count": decision_count,
        "recorded_native_guard_attempt_verified": complete,
        "complete_guard_probe_sequence_verified": complete,
        "native_attempt_report": carrier.binding(attempt.canonical(reconstructed)) if complete else None,
        "classification_scope": "recorded_carrier_and_reconstructed_originals" if complete else "prefix_preservation_only",
        "failure": record["failure"], **carrier.BOUNDARY,
    }


def verify_directory(packet, **arguments):
    packet = Path(packet)
    record_bytes = carrier.read_file(packet / "acquisition.json", carrier.CONTROL_LIMIT)
    files = carrier.read_directory_packet(packet)
    report = verify_packet(files, record_bytes=record_bytes, **arguments)
    carrier.need(carrier.read_file(packet / "acquisition.json", carrier.CONTROL_LIMIT) == record_bytes,
                 "record_changed_during_check")
    # Snapshot all public file paths again: a successful report must still name
    # the exact preserved packet after reconstruction, including original ZIPs.
    carrier.same(carrier.inventory(carrier.read_directory_packet(packet)), carrier.inventory(files),
                 "packet_changed_during_check")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--expected-source-commit", required=True)
    parser.add_argument("--expected-record-sha256", required=True)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        packet, output = args.packet.absolute(), args.out.absolute()
        carrier.need(packet != output and packet not in output.parents, "report_inside_packet")
        report = verify_directory(packet, expected_source_commit=args.expected_source_commit,
                                  expected_record_sha256=args.expected_record_sha256)
        carrier.write_new(output, carrier.canonical(report))
    except (carrier.CarrierError, admission.AdmissionError, selection.SelectionError,
            attempt.AttemptError, OSError, KeyError, TypeError, ValueError) as exc:
        print(getattr(exc, "code", "guard_carrier_verification_failed"), file=sys.stderr)
        return 2
    return 0 if report["recorded_native_guard_attempt_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
