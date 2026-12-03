"""Controller boundaries only: every guard/selection subprocess is scripted.

These tests never invoke the native adapter, qualifier, compiler or probe. The
separate outer-checker tests exercise the actual data-only evidence replay.
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import urllib.error
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import run_required_gate_idempotence_containment_task_guard_acquisition_v1 as controller

C = controller.carrier
T = 1800000000
SOURCE = "a" * 40
ENVIRONMENT = {"test_context": "scripted_only"}
REPORT = {
    "status": "accepted_native_selected_guard_attempt", "selected_attempt_verified": True,
    "native_selected_guard_attempt_verified": True, "complete_guard_probe_sequence_verified": True,
    "observer_exit_required": False, "execution_mode": "native", "invocation_count": 1,
    "qualification_report": {"case_count": 21},
}


def iso(value):
    return datetime.fromtimestamp(value, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def origin(run_id=100, role="acquisition"):
    workflow = C.ACQUISITION_WORKFLOW if role == "acquisition" else C.DECISION_WORKFLOW
    return {"repository": C.REPOSITORY, "repository_owner": C.OWNER, "actor": C.OWNER,
            "triggering_actor": C.OWNER, "event_name": "workflow_dispatch", "ref": "refs/heads/main",
            "source_commit": SOURCE, "workflow_sha": SOURCE,
            "workflow_ref": C.REPOSITORY + "/" + workflow + "@refs/heads/main",
            "run_id": run_id, "run_attempt": 1}


def environment():
    return {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": C.REPOSITORY,
            "GITHUB_REPOSITORY_ID": str(controller.REPOSITORY_ID), "GITHUB_REPOSITORY_OWNER": C.OWNER,
            "GITHUB_ACTOR": C.OWNER, "GITHUB_TRIGGERING_ACTOR": C.OWNER,
            "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
            "GITHUB_SHA": SOURCE, "GITHUB_WORKFLOW_SHA": SOURCE,
            "GITHUB_WORKFLOW_REF": origin()["workflow_ref"], "GITHUB_RUN_ID": "100", "GITHUB_RUN_ATTEMPT": "1",
            "PULSE_GUARD_ACQUISITION_ACKNOWLEDGEMENT": controller.PREPARE_ACK,
            "GH_TOKEN": "scripted-token-never-given-to-a-child"}


def run_record(run_id=100, role="acquisition"):
    decision = role == "decision"
    repo = {"id": controller.REPOSITORY_ID, "full_name": C.REPOSITORY}
    return {"id": run_id, "run_attempt": 1, "event": "workflow_dispatch", "head_branch": "main",
            "head_sha": SOURCE, "path": C.DECISION_WORKFLOW if decision else C.ACQUISITION_WORKFLOW,
            "actor": {"login": C.OWNER}, "triggering_actor": {"login": C.OWNER},
            "repository": repo, "head_repository": dict(repo),
            "status": "completed" if decision else "in_progress",
            "conclusion": "success" if decision else None,
            "created_at": iso(T + 3 if decision else T - 10),
            "run_started_at": iso(T + 3 if decision else T - 10),
            "updated_at": iso(T + 5 if decision else T + 1)}


def zipped(files):
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, raw in files.items():
            archive.writestr(name, raw)
    return target.getvalue()


def artifact(artifact_id, run_id, role, raw):
    return {"id": artifact_id, "name": C.artifact_name(role, run_id), "expired": False,
            "size_in_bytes": len(raw), "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
            "created_at": iso(T + 1 if role == "review" else T + 4), "expires_at": iso(T + 86400),
            "workflow_run": {"id": run_id, "head_sha": SOURCE, "head_branch": "main",
                             "repository_id": controller.REPOSITORY_ID,
                             "head_repository_id": controller.REPOSITORY_ID}}


class ScriptedRunner:
    def __init__(self):
        self.calls = []
        self.return_codes = {}
        self.context = dict(ENVIRONMENT)
        self.report = copy.deepcopy(REPORT)
        self.native_exception = None
        self.checker_difference = False
        self.dirty = None

    def __call__(self, command, *, packet, label, timeout, environment=None):
        self.calls.append((command, label, timeout))
        assert environment is None or environment == controller.MINIMAL_ENVIRONMENT
        if command[0] == "/usr/bin/git":
            out = b"" if "status" in command else (SOURCE + "\n").encode()
            if label == self.dirty:
                out = b" M tools/changed.py\n"
            controller._write(packet, "logs/" + label + ".stdout", out or b"\n")
            if not out:
                # Empty subprocess logs are valid; pure-data write_new is
                # deliberately for nonempty JSON, so emulate actual log FD.
                (packet / "logs" / (label + ".stdout")).write_bytes(b"")
            return self.return_codes.get(label, 0)
        assert "-I" in command and "-B" in command
        destination = Path(command[command.index("--out") + 1])
        destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if label == "selection":
            destination.write_bytes(C.canonical({"environment": ENVIRONMENT}))
        elif label == "selection-check":
            destination.write_bytes(C.canonical({"status": "accepted_recorded_guard_selection", "selection_verified": True}))
        elif label == "context-recheck":
            destination.write_bytes(C.canonical(self.context))
        elif label == "native-attempt":
            if self.native_exception is not None:
                raise self.native_exception
            destination.mkdir(mode=0o700)
            (destination / "request.json").write_bytes(b"{}\n")
            (destination / "attempt.json").write_bytes(b"{}\n")
        elif label.startswith("attempt-check-"):
            value = copy.deepcopy(self.report)
            if self.checker_difference and label.endswith("2"):
                value["extra"] = True
            destination.write_bytes(C.canonical(value))
        else:
            raise AssertionError("Unexpected scripted subprocess: " + label)
        return self.return_codes.get(label, 0)


class FakeGitHub:
    def __init__(self, packet):
        self.requests = []
        self.runs = {100: run_record()}
        self.artifacts = {}
        self.archives = {}
        self.decision_ids = []
        self.list_overflow = False
        files = {Path(name).name: (packet / name).read_bytes() for name in
                 (*C.REVIEW_FILES, "review/review-manifest.json")}
        raw = zipped(files)
        self.archives[501] = raw
        self.artifacts[501] = artifact(501, 100, "review", raw)

    def add_decision(self, packet, decision="approve", run_id=200):
        target = {"target_run_id": 100, "target_run_attempt": 1, "target_source_commit": SOURCE,
                  "selection_sha256": C.binding((packet / "review/selection.json").read_bytes())["sha256"],
                  "review_manifest_sha256": C.binding((packet / "review/review-manifest.json").read_bytes())["sha256"]}
        value = C.make_decision(origin(run_id, "decision"), target, decision,
                                C.APPROVE_ACK if decision == "approve" else C.REJECT_ACK)
        raw = zipped({"decision.json": C.canonical(value)})
        self.archives[run_id + 1000] = raw
        self.artifacts[run_id + 1000] = artifact(run_id + 1000, run_id, "decision", raw)
        self.runs[run_id] = run_record(run_id, "decision")
        self.decision_ids.append(run_id)
        return value

    def json(self, path):
        self.requests.append(path)
        assert "/attempts/1" not in path, "A rerun must not be hidden by its historical first attempt"
        if "/workflows/" in path:
            return {"total_count": 1001 if self.list_overflow else len(self.decision_ids),
                    "workflow_runs": [copy.deepcopy(self.runs[i]) for i in self.decision_ids]}
        ending = path.split("/actions/", 1)[1]
        if ending.startswith("artifacts/"):
            return copy.deepcopy(self.artifacts[int(ending.split("/")[1])])
        run_id = int(ending.split("/")[1])
        if "/artifacts?" in ending:
            values = [copy.deepcopy(a) for a in self.artifacts.values() if a["workflow_run"]["id"] == run_id]
            return {"total_count": len(values), "artifacts": values}
        return copy.deepcopy(self.runs[run_id])

    def artifact_zip(self, artifact_id, *, limit=controller.DECISION_ZIP_LIMIT):
        assert len(self.archives[artifact_id]) <= limit
        return self.archives[artifact_id]


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    packet = tmp_path / "packet"
    packet.mkdir(mode=0o700)
    (packet / "review").mkdir(mode=0o700)
    initial = {
        "build_record.json": b"{}\n", "probe.elf": b"scripted-probe-not-executable",
        "policy.json": b"{}\n", "prerequisite-admission.json": b"{}\n",
        "build-report-1.json": b"{}\n", "build-report-2.json": b"{}\n",
    }
    for name, raw in initial.items():
        (packet / "review" / name).write_bytes(raw)
    admitted = {"source_commit": SOURCE,
                "build_record_sha256": C.binding(initial["build_record.json"])["sha256"],
                "probe_sha256": C.binding(initial["probe.elf"])["sha256"],
                "policy_sha256": C.binding(initial["policy.json"])["sha256"]}
    monkeypatch.setattr(controller, "_inputs", lambda packet: admitted)
    runner = ScriptedRunner()
    controller.prepare(packet, expected_source=SOURCE, job_started_at=T, environ=environment(), runner=runner, now=lambda: T + 1)
    client = FakeGitHub(packet)
    return packet, runner, client


def publish(prepared):
    packet, runner, client = prepared
    controller.publish(packet, artifact_id=501, artifact_digest=client.artifacts[501]["digest"][7:],
                       client=client, environ=environment(), now=lambda: T + 2)
    return packet, runner, client


def invoke(prepared, *, now=lambda: T + 10, sleep=lambda _: None):
    packet, runner, client = prepared
    return controller.await_and_run(packet, client=client, environ=environment(), runner=runner, now=now, sleep=sleep)


def native_calls(runner):
    return [row for row in runner.calls if row[1] == "native-attempt"]


def test_scripted_complete_lifecycle_launches_one_disposable_adapter_and_two_checkers(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    record = invoke(prepared)
    assert record["status"] == "completed" and record["adapter_invocation_count"] == 1
    assert record["checker_exit_codes"] == [0, 0]
    assert len(native_calls(runner)) == 1


def test_v1_controller_commands_cannot_silently_dispatch_the_v0_observer(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    assert invoke(prepared)["status"] == "completed"
    expected = {
        "selection": "prepare_required_gate_idempotence_containment_task_guard_selection_v1.py",
        "selection-check": "check_required_gate_idempotence_containment_task_guard_selection_v1.py",
        "context-recheck": "run_required_gate_idempotence_containment_task_guard_acquisition_v1.py",
        "native-attempt": "run_required_gate_idempotence_containment_task_guard_attempt_v1.py",
        "attempt-check-1": "check_required_gate_idempotence_containment_task_guard_attempt_v1.py",
        "attempt-check-2": "check_required_gate_idempotence_containment_task_guard_attempt_v1.py",
    }
    for label, name in expected.items():
        selected = [command for command, actual, _ in runner.calls if actual == label]
        assert len(selected) == 1
        assert Path(selected[0][3]).name == name
    assert [r[1] for r in runner.calls].count("attempt-check-1") == 1
    assert [r[1] for r in runner.calls].count("attempt-check-2") == 1
    command = native_calls(runner)[0][0]
    assert command[3] == str(ROOT / controller.NATIVE_ADAPTER)
    assert command[command.index("--acknowledgement") + 1] == C.APPROVE_ACK
    assert (packet / "decisions/200/artifact.zip").is_file()
    assert (packet / "review-artifact.zip").is_file()
    with pytest.raises(C.CarrierError, match="invocation_already_consumed"):
        invoke(prepared)
    assert len(native_calls(runner)) == 1


@pytest.mark.parametrize("field,value", [
    ("GITHUB_ACTOR", "someone"), ("GITHUB_TRIGGERING_ACTOR", "someone"),
    ("GITHUB_REPOSITORY", "other/repo"), ("GITHUB_REPOSITORY_ID", "1"),
    ("GITHUB_EVENT_NAME", "push"), ("GITHUB_REF", "refs/heads/feature"),
    ("GITHUB_RUN_ATTEMPT", "2"), ("GITHUB_WORKFLOW_SHA", "b" * 40),
    ("GITHUB_WORKFLOW_REF", "wrong"), ("PULSE_GUARD_ACQUISITION_ACKNOWLEDGEMENT", C.APPROVE_ACK),
])
def test_wrong_owner_source_workflow_or_early_native_ack_rejected(field, value):
    env = environment()
    env[field] = value
    with pytest.raises(C.CarrierError):
        controller._context(env, SOURCE)


@pytest.mark.parametrize("decision,expected", [("reject", "owner_rejected"), ("conflict", "contradictory_decisions")])
def test_owner_rejection_and_contradiction_never_launch(prepared, decision, expected):
    packet, runner, client = publish(prepared)
    client.add_decision(packet, "reject")
    if decision == "conflict":
        client.add_decision(packet, "approve", 201)
    record = invoke(prepared)
    assert record["status"] == "incomplete" and expected in record["failure"]
    assert not native_calls(runner)
    assert (packet / "decisions/200/artifact.zip").is_file()


def test_duplicate_approvals_do_not_multiply_native_calls(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    client.add_decision(packet, run_id=201)
    assert invoke(prepared)["status"] == "completed"
    assert len(native_calls(runner)) == 1


def test_scan_uses_actual_completion_time_after_network_reads(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    # The API's completed decision is timestamped T+5. Retrieval starts at
    # T+3 and finishes at T+8, so validation must use T+8, not the scan start.
    clock = [T + 3]
    original = client.artifact_zip
    def delayed_archive(artifact_id, **kwargs):
        raw = original(artifact_id, **kwargs)
        if artifact_id == 1200:
            clock[0] += 5
        return raw
    client.artifact_zip = delayed_archive
    record = invoke(prepared, now=lambda: clock[0])
    assert record["status"] == "completed" and len(native_calls(runner)) == 1
    observed = C.parse((packet / "api/decision-observations.json").read_bytes())["observations"]
    assert [row["observed_at"] for row in observed] == [T + 8, T + 13]
    assert record["decision_observation_completed_at"] == T + 13


@pytest.mark.parametrize("kind", ["early", "wrong-source", "wrong-owner", "wrong-workflow", "rerun", "failed", "expired-artifact", "wrong-repo-id"])
def test_actual_decision_api_constraints_fail_before_invocation(prepared, kind):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    run = client.runs[200]
    if kind == "early": run["created_at"] = iso(T + 2)
    if kind == "wrong-source": run["head_sha"] = "b" * 40
    if kind == "wrong-owner": run["actor"]["login"] = "someone"
    if kind == "wrong-workflow": run["path"] = ".github/workflows/other.yml"
    if kind == "rerun": run["run_attempt"] = 2
    if kind == "failed": run["conclusion"] = "failure"
    if kind == "expired-artifact": client.artifacts[1200]["expired"] = True
    if kind == "wrong-repo-id": run["repository"]["id"] = 7
    record = invoke(prepared)
    assert record["status"] == "incomplete" and not native_calls(runner)
    assert (packet / "decisions/200/decision.json").is_file()


@pytest.mark.parametrize("field", ["selection_sha256", "review_manifest_sha256", "target_source_commit", "target_run_attempt"])
def test_matching_target_with_wrong_binding_stops(prepared, field):
    packet, runner, client = publish(prepared)
    value = client.add_decision(packet)
    value["target"][field] = 2 if field == "target_run_attempt" else "b" * (40 if field == "target_source_commit" else 64)
    raw = zipped({"decision.json": C.canonical(value)})
    client.archives[1200] = raw
    client.artifacts[1200] = artifact(1200, 200, "decision", raw)
    record = invoke(prepared)
    assert record["status"] == "incomplete" and not native_calls(runner)


def test_expired_review_and_pending_decision_stop_without_native(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    client.runs[200]["status"] = "in_progress"
    clock = [T + 10]
    record = invoke(prepared, now=lambda: clock[0], sleep=lambda delta: clock.__setitem__(0, clock[0] + delta))
    assert record["status"] == "incomplete" and not native_calls(runner)
    assert "expired" in record["failure"] or "poll_limit" in record["failure"]


def test_context_drift_stops_before_native(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    runner.context = {"test_context": "changed"}
    record = invoke(prepared)
    assert "context_changed_after_review" in record["failure"] and not native_calls(runner)


def test_dirty_checkout_after_owner_review_stops_before_native(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    runner.dirty = "source-before-native-status"
    record = invoke(prepared)
    assert "checkout_changed" in record["failure"] and not native_calls(runner)


@pytest.mark.parametrize("kind", ["fatal-exit", "launch-exception", "checker-failure", "unequal-reports", "partial-cases", "observer-unresolved", "scripted-result"])
def test_incomplete_or_contradictory_execution_never_promoted(prepared, kind):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    if kind == "fatal-exit": runner.return_codes["native-attempt"] = 1
    if kind == "launch-exception": runner.native_exception = SystemExit(1)
    if kind == "checker-failure": runner.return_codes["attempt-check-2"] = 2
    if kind == "unequal-reports": runner.checker_difference = True
    if kind == "partial-cases": runner.report["qualification_report"]["case_count"] = 20
    if kind == "observer-unresolved": runner.report["observer_exit_required"] = True
    if kind == "scripted-result": runner.report["execution_mode"] = "scripted"
    record = invoke(prepared)
    assert record["status"] == "incomplete" and record["adapter_invocation_count"] == 1
    assert len(native_calls(runner)) == 1 and (packet / "invocation.json").is_file()
    assert record["boundary"]["b2_complete"] is False and record["boundary"]["metric_pass"] is None
    with pytest.raises(C.CarrierError): invoke(prepared)
    assert len(native_calls(runner)) == 1


def test_api_enumeration_overflow_stops(prepared):
    packet, runner, client = publish(prepared)
    client.list_overflow = True
    record = invoke(prepared)
    assert "decision_scan_extent" in record["failure"] and not native_calls(runner)


@pytest.mark.parametrize("change", ["reject-arrives", "approval-disappears", "artifact-disappears", "rerun-starts"])
def test_final_scan_revalidates_approval_and_never_uses_stale_authority(prepared, change):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    original = client.json
    scans = [0]
    def changing_api(path):
        if "/workflows/" in path:
            scans[0] += 1
            if scans[0] == 2:
                if change == "reject-arrives": client.add_decision(packet, "reject", 201)
                if change == "approval-disappears": client.decision_ids.remove(200)
                if change == "artifact-disappears": del client.artifacts[1200]
                if change == "rerun-starts": client.runs[200]["run_attempt"] = 2
        return original(path)
    client.json = changing_api
    record = invoke(prepared)
    assert record["status"] == "incomplete" and not native_calls(runner)
    assert record["context_rechecked"] is True


def test_source_inventory_changed_during_review_stops(prepared, monkeypatch):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    original = C.source_inventory()
    changed = copy.deepcopy(original)
    changed[0]["sha256"] = "0" * 64
    monkeypatch.setattr(C, "source_inventory", lambda *a, **k: changed)
    record = invoke(prepared)
    assert record["status"] == "incomplete" and not native_calls(runner)
    assert "review_manifest_relationship" in record["failure"]


def test_deadline_is_checked_again_after_final_source_check(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    clock = [T + 10]
    original = runner.__call__
    def late_runner(command, **kwargs):
        result = original(command, **kwargs)
        if kwargs["label"] == "source-before-native-status":
            clock[0] = T + C.JOB_SECONDS
        return result
    record = controller.await_and_run(packet, client=client, environ=environment(), runner=late_runner,
                                     now=lambda: clock[0], sleep=lambda _: None)
    assert "native_reserve" in record["failure"] and not native_calls(runner)


def test_retained_acquisition_run_must_still_be_current_first_attempt(prepared):
    packet, runner, client = publish(prepared)
    client.add_decision(packet)
    client.runs[100]["run_attempt"] = 2
    record = invoke(prepared)
    assert record["status"] == "incomplete" and not native_calls(runner)


def test_original_review_archive_must_match_local_selected_bytes(prepared):
    packet, runner, client = prepared
    bad = zipped({Path(name).name: b"changed" for name in (*C.REVIEW_FILES, "review/review-manifest.json")})
    client.archives[501] = bad
    client.artifacts[501] = artifact(501, 100, "review", bad)
    with pytest.raises(C.CarrierError):
        publish(prepared)
    record = C.parse((packet / "acquisition.json").read_bytes())
    assert record["status"] == "incomplete" and not native_calls(runner)
    assert not (packet / "publication-observation.json").exists()


def test_missing_original_admission_preserves_prefix_only(tmp_path):
    packet = tmp_path / "prefix"
    packet.mkdir(mode=0o700)
    controller.preserve_prefix(packet, expected_source=SOURCE, environ=environment(), now=lambda: T)
    record = C.parse((packet / "acquisition.json").read_bytes())
    assert record["status"] == "incomplete" and record["adapter_invocation_count"] == 0
    assert record["checker_exit_codes"] == []
    controller.preserve_prefix(packet, expected_source=SOURCE, environ=environment(), now=lambda: T)


def test_interrupted_launch_consumes_attempt_without_fabricating_result(tmp_path):
    packet = tmp_path / "packet"
    packet.mkdir(mode=0o700)
    (packet / "invocation.json").write_bytes(b"{}\n")
    controller.preserve_prefix(packet, expected_source=SOURCE, environ=environment(), now=lambda: T)
    record = C.parse((packet / "acquisition.json").read_bytes())
    assert record["status"] == "incomplete" and record["adapter_invocation_count"] == 1
    assert record["adapter_exit_code"] is None and record["checker_exit_codes"] == []


def test_real_bounded_python_child_gets_minimal_environment_only(tmp_path, monkeypatch):
    packet = tmp_path / "packet"
    packet.mkdir(mode=0o700)
    monkeypatch.setenv("GH_TOKEN", "test-marker-only")
    code = controller.run_process([sys.executable, "-I", "-B", "-c",
                                  "import json,os; print(json.dumps(dict(os.environ),sort_keys=True))"],
                                 packet=packet, label="environment-test", timeout=10)
    assert code == 0
    child = json.loads((packet / "logs/environment-test.stdout").read_text())
    assert "GH_TOKEN" not in child and "GITHUB_TOKEN" not in child
    assert child["PATH"] == "/usr/bin:/bin" and child["LC_ALL"] == "C"


def test_output_limit_is_failure_even_if_child_itself_exits_zero(tmp_path, monkeypatch):
    packet = tmp_path / "packet"
    packet.mkdir(mode=0o700)
    monkeypatch.setattr(controller, "LOG_LIMIT", 32)
    code = controller.run_process([sys.executable, "-I", "-B", "-c", "print('x'*100)"],
                                 packet=packet, label="output-test", timeout=10)
    assert code == 125
    assert (packet / "logs/output-test.stdout").stat().st_size <= 32


def test_real_python_timeout_is_failure_and_preserved(tmp_path):
    packet = tmp_path / "packet"
    packet.mkdir(mode=0o700)
    code = controller.run_process([sys.executable, "-I", "-B", "-c", "import time; time.sleep(20)"],
                                 packet=packet, label="timeout-test", timeout=1)
    assert code == 124
    record = C.parse((packet / "logs/timeout-test.failure.json").read_bytes())
    assert record["failure"] == "guard_carrier_process_timeout" and record["exit_code"] != 0


def test_output_directory_symlink_is_rejected_without_writing_outside(tmp_path):
    # No symlink component may be followed while creating nested output dirs.
    packet = tmp_path / "packet"
    outside = tmp_path / "outside"
    packet.mkdir(mode=0o700)
    outside.mkdir(mode=0o700)
    (packet / "decisions").symlink_to(outside, target_is_directory=True)
    with pytest.raises(OSError): controller._directory(packet, "decisions/200")
    assert not (outside / "200").exists()


def test_original_zip_digest_size_and_members_checked_before_decision_use():
    raw = zipped({"decision.json": b"{}\n"})
    metadata = artifact(1200, 200, "decision", raw)
    assert controller._decision_bytes(raw, metadata) == b"{}\n"
    for update in ({"digest": "sha256:" + "0" * 64}, {"size_in_bytes": len(raw) + 1}):
        with pytest.raises(C.CarrierError): controller._decision_bytes(raw, {**metadata, **update})
    extra = zipped({"decision.json": b"{}\n", "extra": b"x"})
    with pytest.raises(C.CarrierError): controller._decision_bytes(extra, artifact(1200, 200, "decision", extra))


def test_artifact_redirect_never_receives_github_authorization():
    client = controller.GitHub("test-token")
    requests = []

    class Response:
        status = 200
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, limit): return b"zip-bytes"

    class Opener:
        def open(self, request, timeout):
            requests.append(request)
            if len(requests) == 1:
                raise urllib.error.HTTPError(request.full_url, 302, "redirect",
                    {"Location": "https://production.blob.core.windows.net/artifact?sig=test"}, None)
            return Response()

    client._opener = Opener()
    assert client.artifact_zip(123) == b"zip-bytes"
    assert requests[0].get_header("Authorization") == "Bearer test-token"
    assert requests[1].get_header("Authorization") is None


@pytest.mark.parametrize("url", ["http://production.blob.core.windows.net/x", "https://evil.example/x",
                                    "https://blob.core.windows.net.evil.example/x", "https://user@production.blob.core.windows.net/x"])
def test_artifact_redirect_rejects_unselected_hosts(url):
    client = controller.GitHub("test-token")
    class Opener:
        def open(self, request, timeout):
            raise urllib.error.HTTPError(request.full_url, 302, "redirect", {"Location": url}, None)
    client._opener = Opener()
    with pytest.raises(C.CarrierError, match="artifact_redirect"):
        client.artifact_zip(123)
