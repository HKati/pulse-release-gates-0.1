"""Synthetic/offline carrier boundary tests. No compiler, probe or native adapter runs."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import sys
from unittest import mock
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import required_gate_idempotence_containment_task_guard_carrier_v1 as c
import check_required_gate_idempotence_containment_task_guard_acquisition_v1 as check

COMMIT = "a" * 40
START = 1700000000
SOURCE_BYTES = {path: ("scripted-source:" + path).encode() for path in c.SOURCE_PATHS}
SOURCES = c.source_inventory(SOURCE_BYTES)


def iso(offset):
    return datetime.fromtimestamp(START + offset, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def origin(role="acquisition", run_id=1000):
    workflow = c.ACQUISITION_WORKFLOW if role == "acquisition" else c.DECISION_WORKFLOW
    return {"repository": c.REPOSITORY, "repository_owner": c.OWNER,
            "actor": c.OWNER, "triggering_actor": c.OWNER,
            "event_name": "workflow_dispatch", "ref": "refs/heads/main",
            "source_commit": COMMIT, "workflow_sha": COMMIT,
            "workflow_ref": c.REPOSITORY + "/" + workflow + "@refs/heads/main",
            "run_id": run_id, "run_attempt": 1}


def run_record(role="decision", run_id=2000):
    return {"id": run_id, "run_attempt": 1, "event": "workflow_dispatch",
            "head_branch": "main", "head_sha": COMMIT,
            "path": c.DECISION_WORKFLOW if role == "decision" else c.ACQUISITION_WORKFLOW,
            "actor": {"login": c.OWNER}, "triggering_actor": {"login": c.OWNER},
            "repository": {"full_name": c.REPOSITORY, "id": c.REPOSITORY_ID},
            "head_repository": {"full_name": c.REPOSITORY, "id": c.REPOSITORY_ID},
            "status": "completed" if role == "decision" else "in_progress",
            "conclusion": "success" if role == "decision" else None,
            "created_at": iso(30 if role == "decision" else -5),
            "run_started_at": iso(31 if role == "decision" else 0),
            "updated_at": iso(33 if role == "decision" else 22)}


def zip_record(raw):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("decision.json", raw)
    return out.getvalue()


def review_zip(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (*c.REVIEW_FILES, "review/review-manifest.json"):
            archive.writestr(path.removeprefix("review/"), files[path])
    return out.getvalue()


def artifact_record(role, raw, run_id):
    return {"id": run_id + 100, "name": c.artifact_name(role, run_id),
            "expired": False, "size_in_bytes": len(raw),
            "digest": "sha256:" + c.binding(raw)["sha256"],
            "workflow_run": {"id": run_id, "head_sha": COMMIT, "head_branch": "main",
                             "repository_id": c.REPOSITORY_ID, "head_repository_id": c.REPOSITORY_ID},
            "created_at": iso(32 if role == "decision" else 20), "expires_at": iso(20000)}


def target():
    return {"target_run_id": 1000, "target_run_attempt": 1,
            "target_source_commit": COMMIT, "selection_sha256": "b" * 64,
            "review_manifest_sha256": "c" * 64}


def decision_fixture():
    record = c.make_decision(origin("decision", 2000), target(), "approve", c.APPROVE_ACK)
    raw = c.canonical(record)
    archive = zip_record(raw)
    return record, run_record(), artifact_record("decision", archive, 2000)


def verify_decision(record, run, artifact, **changes):
    arguments = dict(published_at=START + 21, deadline=START + 7200, now=START + 34)
    arguments.update(changes)
    return c.validate_decision(record, target(), run, artifact, **arguments)


def test_valid_later_record_does_not_assert_independent_authentication():
    assert verify_decision(*decision_fixture()) == "approve"
    assert c.BOUNDARY["owner_identity_authenticated"] is False
    assert c.BOUNDARY["github_response_authenticity_independently_verified"] is False
    assert c.BOUNDARY["global_atomic_decision_ledger"] is False


def test_v1_decision_cannot_reuse_v0_origin_profile_or_artifact_namespace():
    import required_gate_idempotence_containment_task_guard_carrier_v0 as old

    assert c.PROFILE != old.PROFILE
    assert c.DECISION_TYPE != old.DECISION_TYPE
    assert c.artifact_name("review", 1000) != old.artifact_name("review", 1000)
    assert c.artifact_name("decision", 2000) != old.artifact_name("decision", 2000)
    for field, value in (("profile", old.PROFILE), ("record_type", old.DECISION_TYPE)):
        record, run, artifact = decision_fixture()
        record[field] = value
        with pytest.raises(c.CarrierError):
            verify_decision(record, run, artifact)
    record, run, artifact = decision_fixture()
    run["path"] = old.DECISION_WORKFLOW
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)
    record, run, artifact = decision_fixture()
    artifact["name"] = old.artifact_name("decision", 2000)
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)


def test_v1_source_roster_is_closed_over_local_python_imports_and_matches_schema():
    import ast

    roster = set(c.SOURCE_PATHS)
    assert len(roster) == len(c.SOURCE_PATHS)
    for relative in c.SOURCE_PATHS:
        assert (ROOT / relative).is_file(), relative
        if not relative.endswith(".py"):
            continue
        for node in ast.walk(ast.parse((ROOT / relative).read_bytes())):
            modules = ([item.name for item in node.names] if isinstance(node, ast.Import)
                       else [node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
            for module in modules:
                candidate = "tools/" + module.replace(".", "/") + ".py"
                if (ROOT / candidate).is_file():
                    assert candidate in roster, (relative, candidate)
    schema = json.loads((ROOT / "schemas/required_gate_idempotence_containment_task_guard_acquisition_v1.schema.json").read_bytes())
    source_schema = schema["$defs"]["review"]["properties"]["sources"]
    assert source_schema["minItems"] == source_schema["maxItems"] == len(roster)
    assert set(source_schema["items"]["properties"]["path"]["enum"]) == roster


def test_original_failed_v0_acquisition_remains_incomplete_and_cannot_be_v1_evidence():
    import hashlib
    import check_required_gate_idempotence_containment_task_guard_acquisition_v0 as old_check

    preserved = ROOT / "docs/compute/required_gate_idempotence_containment_task_guard_acquisition_v1/preservation"
    archive = (preserved / "acquisition_47079421949_1.zip").read_bytes()
    assert hashlib.sha256(archive).hexdigest() == "95a766932eaffa51b50f13c143a97cfa05255c0dde22358ad4f2af079479c18c"
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        assert len(source.infolist()) == 59
        files = {item.filename: source.read(item) for item in source.infolist()}
    record = files.pop("acquisition.json")
    arguments = dict(record_bytes=record,
        expected_record_sha256="3d56b425ee9a7155b0c5a154eb5c5062bcc41048996697253dad54d1b5e5daab",
        expected_source_commit="1637f920647bc31f264e5d9eb44aa81c629cc8bf")
    result = old_check.verify_packet(files, **arguments)
    assert result["preservation_inventory_verified"] is True
    assert result["preserved_member_count"] == 58
    assert result["classification_scope"] == "prefix_preservation_only"
    assert result["recorded_native_guard_attempt_verified"] is False
    assert result["runtime_accepted"] is False and result["b2_complete"] is False
    assert result["metric_pass"] is None and result["authority_effect"] == "none"
    with pytest.raises(c.CarrierError):
        check.verify_packet(files, **arguments)


@pytest.mark.parametrize("field,value", [
    ("actor", "other"), ("triggering_actor", "other"), ("repository_owner", "other"),
    ("repository", "HKati/other"), ("ref", "refs/heads/feature"),
    ("event_name", "push"), ("workflow_sha", "d" * 40),
    ("workflow_ref", c.REPOSITORY + "/" + c.ACQUISITION_WORKFLOW + "@refs/heads/main"),
    ("run_attempt", 2), ("run_attempt", True), ("run_id", True),
])
def test_decision_origin_rejects_rebinding(field, value):
    record, run, artifact = decision_fixture()
    record["origin"][field] = value
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)


@pytest.mark.parametrize("field,value", [
    ("target_run_id", 999), ("target_run_attempt", 2),
    ("target_source_commit", "d" * 40), ("selection_sha256", "d" * 64),
    ("review_manifest_sha256", "d" * 64),
])
def test_decision_target_requires_exact_review(field, value):
    record, run, artifact = decision_fixture()
    record["target"][field] = value
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)


@pytest.mark.parametrize("field,value", [
    ("id", 999), ("run_attempt", 2), ("head_sha", "d" * 40),
    ("path", c.ACQUISITION_WORKFLOW), ("event", "push"),
    ("head_branch", "feature"), ("actor", {"login": "other"}),
    ("triggering_actor", {"login": "other"}),
    ("repository", {"full_name": "HKati/other"}),
    ("repository", {"full_name": c.REPOSITORY, "id": 999}),
    ("head_repository", {"full_name": "HKati/other"}),
    ("status", "in_progress"), ("conclusion", "failure"),
    ("created_at", iso(21)), ("created_at", iso(20)),
    ("updated_at", iso(35)),
])
def test_api_run_must_match_and_finish_after_publication(field, value):
    record, run, artifact = decision_fixture()
    run[field] = value
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)


@pytest.mark.parametrize("field,value", [
    ("name", "unrelated"), ("expired", True), ("digest", "sha256:" + "x" * 64),
    ("size_in_bytes", 0), ("expires_at", iso(33)), ("created_at", iso(20)),
    ("workflow_run", {"id": 999, "head_sha": COMMIT, "head_branch": "main"}),
    ("workflow_run", {"id": 2000, "head_sha": COMMIT, "head_branch": "main",
                      "repository_id": 999, "head_repository_id": c.REPOSITORY_ID}),
])
def test_artifact_must_remain_live_and_belong_to_exact_run(field, value):
    record, run, artifact = decision_fixture()
    artifact[field] = value
    with pytest.raises(c.CarrierError):
        verify_decision(record, run, artifact)


def test_approval_is_rejected_after_review_deadline():
    with pytest.raises(c.CarrierError, match="decision_deadline"):
        verify_decision(*decision_fixture(), now=START + 7201)


def test_rejection_uses_its_own_acknowledgement():
    record, run, artifact = decision_fixture()
    record["decision"] = "reject"
    with pytest.raises(c.CarrierError, match="decision_acknowledgement"):
        verify_decision(record, run, artifact)
    record["acknowledgement"] = c.REJECT_ACK
    assert verify_decision(record, run, artifact) == "reject"


def incomplete(files=None):
    return c.make_acquisition_record(origin=origin(), status="incomplete", phase="preparation",
        failure="scripted_missing_original", adapter_invocation_count=0, adapter_exit_code=None,
        checker_exit_codes=[], control_plane_revalidated=False, context_rechecked=False,
        finished_at=START + 1, files=files or {})


def replay(files, record):
    raw = c.canonical(record)
    return check.verify_packet(files, record_bytes=raw, expected_record_sha256=c.binding(raw)["sha256"],
                               expected_source_commit=COMMIT)


def test_empty_or_partial_prefix_is_preserved_without_any_native_claim():
    for files in ({}, {"attempt/attempt.json": b"", "input-logs/failure.log": b"failed\n"}):
        with mock.patch.object(check.attempt, "verify_attempt", side_effect=AssertionError("must not run")):
            report = replay(files, incomplete(files))
        assert report["status"] == "preserved_incomplete_guard_carrier"
        assert report["classification_scope"] == "prefix_preservation_only"
        assert report["recorded_native_guard_attempt_verified"] is False
        assert report["b2_complete"] is False
        assert report["metric_pass"] is None
        assert report["authority_effect"] == "none"


@pytest.mark.parametrize("change", ["missing", "extra", "mutated", "source", "record_digest"])
def test_preservation_is_bound_to_exact_file_set_and_source(change):
    files = {"input-logs/failure.log": b"failed\n"}
    record = incomplete(files)
    raw = c.canonical(record)
    kwargs = dict(record_bytes=raw, expected_record_sha256=c.binding(raw)["sha256"], expected_source_commit=COMMIT)
    if change == "missing":
        files.clear()
    elif change == "extra":
        files["extra.txt"] = b"extra"
    elif change == "mutated":
        files["input-logs/failure.log"] = b"changed"
    elif change == "source":
        kwargs["expected_source_commit"] = "d" * 40
    else:
        kwargs["expected_record_sha256"] = "d" * 64
    with pytest.raises(c.CarrierError):
        check.verify_packet(files, **kwargs)


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b'{"a":1.0}', b'{"a":NaN}', b'[]'])
def test_ambiguous_control_json_is_rejected(raw):
    with pytest.raises(c.CarrierError):
        c.parse(raw)


@pytest.mark.parametrize("name", ["../escape", "/absolute", "a//b", "a/./b", "a/../b", "a\\b"])
def test_member_paths_cannot_escape_packet(name):
    with pytest.raises(c.CarrierError):
        c.inventory({name: b"data"})


def test_directory_snapshot_rejects_symlink_and_hardlink(tmp_path):
    outside = tmp_path / "outside"
    outside.write_bytes(b"not packet data")
    packet = tmp_path / "packet"
    packet.mkdir()
    (packet / "link").symlink_to(outside)
    with pytest.raises(c.CarrierError, match="packet_member_kind"):
        c.read_directory_packet(packet)
    (packet / "link").unlink()
    os.link(outside, packet / "hardlink")
    with pytest.raises(c.CarrierError, match="packet_member_kind"):
        c.read_directory_packet(packet)


def test_decision_cli_is_data_only_and_create_only(tmp_path):
    env = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": c.REPOSITORY,
           "GITHUB_REPOSITORY_OWNER": c.OWNER, "GITHUB_ACTOR": c.OWNER,
           "GITHUB_TRIGGERING_ACTOR": c.OWNER, "GITHUB_EVENT_NAME": "workflow_dispatch",
           "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": COMMIT, "GITHUB_WORKFLOW_SHA": COMMIT,
           "GITHUB_WORKFLOW_REF": origin("decision")["workflow_ref"], "GITHUB_RUN_ID": "2000",
           "GITHUB_RUN_ATTEMPT": "1"}
    args = ["decision", "--target-run-id", "1000", "--target-run-attempt", "1",
            "--target-source-commit", COMMIT, "--selection-sha256", "b" * 64,
            "--review-manifest-sha256", "c" * 64, "--decision", "approve",
            "--acknowledgement", c.APPROVE_ACK, "--out-dir", str(tmp_path / "decision")]
    with mock.patch.dict(os.environ, env, clear=True):
        assert c.main(args) == 0
        original = (tmp_path / "decision/decision.json").read_bytes()
        assert c.main(args) == 2
        assert (tmp_path / "decision/decision.json").read_bytes() == original
    assert c.parse(original)["decision"] == "approve"


def complete_fixture():
    """Deliberately scripted carrier data, with legacy evidence checkers mocked below."""
    files = {name: b"scripted " + name.encode() for name in c.REVIEW_FILES}
    files["review/selection.json"] = c.canonical({"environment": {"scripted_environment": True}})
    selection_report = {"status": "accepted_recorded_guard_selection", "selection_verified": True}
    files["review/selection-verification.json"] = c.canonical(selection_report)
    files["review/build-report-2.json"] = files["review/build-report-1.json"]
    files["review/prerequisite-admission.json"] = c.canonical(check.admission.admission_value(COMMIT))
    files[check.admission.ARCHIVE_MEMBER] = b"scripted original archive"
    manifest = c.make_review_manifest(origin(), START + 10, START, files, SOURCE_BYTES)
    files["review/review-manifest.json"] = c.canonical(manifest)
    files["review-artifact.zip"] = review_zip(files)
    published = artifact_record("review", files["review-artifact.zip"], 1000)
    files["publication.json"] = c.canonical(published)
    files["publication-rechecked.json"] = c.canonical(published)
    files["publication-observation.json"] = c.canonical({"observed_at": START + 21,
        "artifact_id": published["id"], "artifact_sha256": published["digest"][7:],
        "review_manifest_sha256": c.binding(files["review/review-manifest.json"])["sha256"]})
    files["acquisition-run.json"] = c.canonical(run_record("acquisition", 1000))
    files["acquisition-run-rechecked.json"] = files["acquisition-run.json"]
    files["context-recheck.json"] = c.canonical({"scripted_environment": True})
    files["invocation.json"] = c.canonical({"invocation_ordinal": 1, "started_at": START + 35,
        "selected_decision_run_id": 2000,
        "review_manifest_sha256": c.binding(files["review/review-manifest.json"])["sha256"]})
    files["api/decision-observations.json"] = c.canonical({"observations": [
        {"observed_at": START + at, "run_ids": [2000], "pending_run_ids": [], "eligible_run_ids": [2000],
         "result": "approve"} for at in (33, 34)]})
    selected_target = dict(target(), selection_sha256=c.binding(files["review/selection.json"])["sha256"],
                          review_manifest_sha256=c.binding(files["review/review-manifest.json"])["sha256"])
    decision = c.make_decision(origin("decision", 2000), selected_target, "approve", c.APPROVE_ACK)
    files["decisions/2000/decision.json"] = c.canonical(decision)
    archive = zip_record(c.canonical(decision))
    files["decisions/2000/artifact.zip"] = archive
    files["decisions/2000/run.json"] = c.canonical(run_record())
    files["decisions/2000/artifact.json"] = c.canonical(artifact_record("decision", archive, 2000))
    for name in check.attempt.BUNDLE_FILES:
        files["attempt/" + name] = files.get("review/" + name, b"scripted " + name.encode())
    files["attempt/qualification.json"] = b"scripted transcript"
    native_report = {"status": "accepted_native_selected_guard_attempt", "execution_mode": "native",
        "invocation_count": 1, "selected_attempt_verified": True, "native_selected_guard_attempt_verified": True,
        "complete_guard_probe_sequence_verified": True, "observer_exit_required": False,
        "qualification_report": {"case_count": 21}}
    files["checks/attempt-1.json"] = files["checks/attempt-2.json"] = c.canonical(native_report)
    record = c.make_acquisition_record(origin=origin(), status="completed", phase="complete", failure=None,
        adapter_invocation_count=1, adapter_exit_code=0, checker_exit_codes=[0, 0],
        control_plane_revalidated=True, context_rechecked=True, finished_at=START + 40,
        selected_decision_run_id=2000, decision_observation_completed_at=START + 34, files=files)
    original = {"build/build.json": files["review/build_record.json"],
                "build/build-1/probe.elf": files["review/probe.elf"], "build/policy.json": files["review/policy.json"]}
    return files, record, original, selection_report, native_report


def mocked_replay(fixture):
    files, record, original, selected, native = fixture
    with mock.patch.object(c, "source_inventory", return_value=SOURCES), \
         mock.patch.object(check.admission, "verify_original_packet", return_value=original) as original_check, \
         mock.patch.object(check.admission, "verify_fresh_build_report", return_value={}) as build_check, \
         mock.patch.object(check.selection, "verify_selection", return_value=selected) as selection_check, \
         mock.patch.object(check.attempt, "verify_attempt", return_value=native) as native_check:
        report = replay(files, record)
        if record["status"] == "completed":
            assert original_check.call_count == build_check.call_count == selection_check.call_count == native_check.call_count == 1
        return report


def test_scripted_complete_carrier_reconstructs_original_evidence_instead_of_trusting_reports():
    result = mocked_replay(complete_fixture())
    assert result["status"] == "verified_recorded_native_guard_carrier"
    assert result["recorded_native_guard_attempt_verified"] is True
    assert result["owner_identity_authenticated"] is False
    assert result["b2_complete"] is False


@pytest.mark.parametrize("mutation", ["missing_zip", "wrong_zip_digest", "wrong_review_zip", "missing_review_zip", "different_checker_bytes",
    "scripted_inner", "twenty_cases", "fatal_observer", "incomplete_inner", "changed_selection",
    "preparation_expired", "deadline_expired", "postdeadline_finish", "rechecked_context_changed",
    "rechecked_run_changed", "rechecked_publication_changed", "missing_rechecked_run", "invocation_too_early",
    "invocation_too_late", "invocation_twice", "pending_final_decision", "missing_final_decision"])
def test_scripted_complete_record_cannot_promote_incomplete_or_rebound_evidence(mutation):
    fixture = list(complete_fixture())
    files, record, _original, _selected, native = fixture
    if mutation == "missing_zip":
        files.pop("decisions/2000/artifact.zip")
    elif mutation == "wrong_zip_digest":
        files["decisions/2000/artifact.zip"] += b"changed"
    elif mutation == "wrong_review_zip":
        files["review-artifact.zip"] += b"changed"
    elif mutation == "missing_review_zip":
        files.pop("review-artifact.zip")
    elif mutation == "different_checker_bytes":
        files["checks/attempt-2.json"] += b" "
    elif mutation == "scripted_inner":
        native["execution_mode"] = "scripted"
    elif mutation == "twenty_cases":
        native["qualification_report"]["case_count"] = 20
    elif mutation == "fatal_observer":
        native["observer_exit_required"] = True
    elif mutation == "incomplete_inner":
        native["complete_guard_probe_sequence_verified"] = False
    elif mutation == "changed_selection":
        files["attempt/selection.json"] = b"replacement"
    elif mutation == "preparation_expired":
        manifest = c.parse(files["review/review-manifest.json"])
        manifest["prepared_at"] = START + c.PREPARATION_SECONDS + 1
        files["review/review-manifest.json"] = c.canonical(manifest)
    elif mutation == "deadline_expired":
        record["decision_observation_completed_at"] = START + c.JOB_SECONDS
        record["finished_at"] = START + c.JOB_SECONDS
    elif mutation == "postdeadline_finish":
        record["finished_at"] = START + c.JOB_SECONDS + 1
    elif mutation == "rechecked_context_changed":
        files["context-recheck.json"] = c.canonical({"scripted_environment": False})
    elif mutation == "rechecked_run_changed":
        value = c.parse(files["acquisition-run-rechecked.json"])
        value["head_sha"] = "d" * 40
        files["acquisition-run-rechecked.json"] = c.canonical(value)
    elif mutation == "rechecked_publication_changed":
        value = c.parse(files["publication-rechecked.json"])
        value["id"] += 1
        files["publication-rechecked.json"] = c.canonical(value)
    elif mutation == "missing_rechecked_run":
        files.pop("acquisition-run-rechecked.json")
    elif mutation.startswith("invocation_"):
        value = c.parse(files["invocation.json"])
        if mutation == "invocation_twice":
            value["invocation_ordinal"] = 2
        else:
            value["started_at"] = START + (33 if mutation == "invocation_too_early" else c.JOB_SECONDS)
        files["invocation.json"] = c.canonical(value)
    elif mutation == "pending_final_decision":
        value = c.parse(files["api/decision-observations.json"])
        value["observations"][-1]["pending_run_ids"] = [2000]
        files["api/decision-observations.json"] = c.canonical(value)
    elif mutation == "missing_final_decision":
        files.pop("api/decision-observations.json")
    if mutation in {"scripted_inner", "twenty_cases", "fatal_observer", "incomplete_inner"}:
        files["checks/attempt-1.json"] = files["checks/attempt-2.json"] = c.canonical(native)
    record["files"] = c.inventory(files)
    with pytest.raises(c.CarrierError):
        mocked_replay(fixture)


def test_later_opposite_decision_prevents_complete_classification():
    fixture = list(complete_fixture())
    files, record = fixture[:2]
    first = c.parse(files["decisions/2000/decision.json"])
    second = c.make_decision(origin("decision", 2001), first["target"], "reject", c.REJECT_ACK)
    raw = c.canonical(second)
    archive = zip_record(raw)
    files.update({"decisions/2001/decision.json": raw, "decisions/2001/artifact.zip": archive,
                  "decisions/2001/run.json": c.canonical(run_record("decision", 2001)),
                  "decisions/2001/artifact.json": c.canonical(artifact_record("decision", archive, 2001))})
    record["files"] = c.inventory(files)
    with pytest.raises(c.CarrierError, match="decision_rejected_or_contradictory"):
        mocked_replay(fixture)


@pytest.mark.parametrize("attack", ["duplicate", "symlink", "missing", "changed", "unexpected"])
def test_rehashed_review_zip_still_requires_exact_original_review_members(attack):
    files, *_ = complete_fixture()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, path in enumerate((*c.REVIEW_FILES, "review/review-manifest.json")):
            if attack == "missing" and index == 0:
                continue
            name, raw = path.removeprefix("review/"), files[path]
            if attack == "changed" and index == 0:
                raw += b"changed"
            if attack == "symlink" and index == 0:
                info = zipfile.ZipInfo(name)
                info.external_attr = (0o120777 << 16)
                archive.writestr(info, raw)
            else:
                archive.writestr(name, raw)
        if attack == "duplicate":
            with pytest.warns(UserWarning, match="Duplicate name"):
                archive.writestr("review-manifest.json", files["review/review-manifest.json"])
        if attack == "unexpected":
            archive.writestr("extra.json", b"extra")
    raw = out.getvalue()
    metadata = artifact_record("review", raw, 1000)
    with pytest.raises(c.CarrierError):
        c.verify_review_archive(raw, metadata, files)


@pytest.mark.parametrize("attack", ["duplicate", "traversal", "symlink"])
def test_rehashed_decision_zip_cannot_hide_extra_or_indirect_member(attack):
    record, *_ = decision_fixture()
    data = c.canonical(record)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        name = "../decision.json" if attack == "traversal" else "decision.json"
        if attack == "symlink":
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o120777 << 16
            archive.writestr(info, data)
        else:
            archive.writestr(name, data)
        if attack == "duplicate":
            with pytest.warns(UserWarning, match="Duplicate name"):
                archive.writestr(name, data)
    raw = out.getvalue()
    metadata = artifact_record("decision", raw, 2000)
    with pytest.raises(c.CarrierError):
        check._decision_archive(raw, metadata, data)


@pytest.mark.parametrize("field,value", [("adapter_invocation_count", 2), ("adapter_exit_code", 1),
    ("checker_exit_codes", [0, 1]), ("control_plane_revalidated", False), ("context_rechecked", False)])
def test_completed_shape_requires_one_invocation_and_zero_exits(field, value):
    fixture = list(complete_fixture())
    fixture[1][field] = value
    with pytest.raises(c.CarrierError):
        mocked_replay(fixture)


def test_outer_schema_covers_terminal_records_and_decision_shape():
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((ROOT / "schemas/required_gate_idempotence_containment_task_guard_acquisition_v1.schema.json").read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(incomplete(), schema)
    files, record, *_ = complete_fixture()
    jsonschema.validate(record, schema)
    decision_schema = dict(schema, **{"$ref": "#/$defs/decision"})
    jsonschema.validate(c.parse(files["decisions/2000/decision.json"]), decision_schema)


def test_outer_cli_writes_preservation_report_outside_packet_only(tmp_path):
    packet = tmp_path / "packet"
    packet.mkdir()
    raw = c.canonical(incomplete())
    (packet / "acquisition.json").write_bytes(raw)
    args = ["--packet", str(packet), "--expected-source-commit", COMMIT,
            "--expected-record-sha256", c.binding(raw)["sha256"], "--out", str(tmp_path / "report.json")]
    assert check.main(args) == 1
    assert c.parse((tmp_path / "report.json").read_bytes())["classification_scope"] == "prefix_preservation_only"
    args[-1] = str(packet / "bad-report.json")
    assert check.main(args) == 2
    assert not (packet / "bad-report.json").exists()
