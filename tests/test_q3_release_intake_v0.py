"""Offline Q3 intake conformance; fixtures never establish release applicability."""
from __future__ import annotations

import copy
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "PULSE_safe_pack_v0/tools"
sys.path.insert(0, str(TOOLS))
import q3_intake_io_v0 as IO
import load_q3_release_intake_v0 as LOAD
import check_q3_release_intake_v0 as ADMISSION

_spec = importlib.util.spec_from_file_location(
    "q3_intake_fixture_builder", ROOT / "tests/fixtures/q3_reference_v0/fixture_builder.py")
FB = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = FB
_spec.loader.exec_module(FB)


def make_invocation(tmp_path, *, extra_paths=()):
    """A synthetic local Git commit identifies test bytes, never upstream history."""
    repo = tmp_path / "repo"
    repo.mkdir(parents=True)
    extras = ("pulse_gate_policy_v0.yml", "pulse_gate_registry_v0.yml",
              "schemas/required_gate_evaluation_result_v0.schema.json",
              "schemas/required_gate_evidence_v0.schema.json", *extra_paths)
    for relative in dict.fromkeys((*IO.SOURCE_PATHS, *extras)):
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    clean = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "LANG": "C", "LC_ALL": "C",
             "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
             "GIT_TERMINAL_PROMPT": "0"}
    for command in (["init", "--quiet"], ["add", "--all"],
                    ["-c", "user.name=Synthetic offline fixture",
                     "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                     "commit", "--quiet", "-m", "Synthetic Q3 consumer; not upstream history"]):
        subprocess.run(["/usr/bin/git", *command], cwd=repo, env=clean,
                       check=True, capture_output=True, timeout=15)
    sha = subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"], cwd=repo,
                                  env=clean, timeout=15).decode().strip()
    run = "88000000003"
    environment = {
        **clean, "GITHUB_REPOSITORY": "HKati/pulse-release-gates-0.1",
        "GITHUB_WORKSPACE": str(repo), "GITHUB_ACTIONS": "true", "RUNNER_OS": "Linux",
        "RUNNER_ENVIRONMENT": "github-hosted", "RUNNER_TEMP": str(tmp_path),
        "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
        "GITHUB_SHA": sha, "GITHUB_WORKFLOW_SHA": sha, "GITHUB_WORKFLOW": "PULSE CI",
        "GITHUB_WORKFLOW_REF":
            "HKati/pulse-release-gates-0.1/.github/workflows/pulse_ci.yml@refs/heads/main",
        "GITHUB_RUN_ID": run, "GITHUB_RUN_ATTEMPT": "1", "GITHUB_ACTOR": "HKati",
        "GITHUB_TRIGGERING_ACTOR": "HKati", "PULSE_RUN_MODE": "prod",
        "PULSE_RUN_KEY": f"GITHUB_RUN_ID={run}|GITHUB_RUN_ATTEMPT=1|GITHUB_WORKFLOW=PULSE CI",
    }
    return SimpleNamespace(repo=repo, env=environment, sha=sha)


@pytest.fixture
def invocation(tmp_path):
    return make_invocation(tmp_path)


def test_retained_actual_fail_is_independently_recomputed_without_producer(invocation, monkeypatch):
    f = invocation
    original_archive = (f.repo / IO.ARCHIVE_PATH).read_bytes()
    produced = LOAD.consume(f.repo, consumer="producer", environment=f.env)
    assert produced["input_valid"] is True, produced["diagnostics"]
    calls = []
    real = IO.run_reference
    def checker_only(repo, arguments, private, tool=IO.CHECKER):
        assert tool == IO.CHECKER, "Independent admission must never execute the producer"
        calls.append(tool)
        return real(repo, arguments, private, tool=tool)
    monkeypatch.setattr(IO, "run_reference", checker_only)
    checked = LOAD.consume(f.repo, consumer="admission", environment=f.env)
    assert calls == [IO.CHECKER, IO.CHECKER]
    assert checked == produced
    assert checked["metric_pass"] is False and checked["process_exit"] == 1
    assert checked["applicability_pass"] is False
    assert checked["applicability_status"] == "UNESTABLISHED"
    assert checked["cleanup"] == "verified_removed"
    assert checked["replay_report"]["counts"] == {
        "n_total": 204, "n_q1_ineligible": 0, "n_unknown_ignored": 20,
        "n_q3_eligible": 184, "n_pass": 44, "n_fail": 140,
    }
    assert checked["replay_report"]["reason_codes"] == [
        "INSUFFICIENT_ELIGIBLE_TOTAL", "WORST_GROUP_GAP"]
    assert checked["replay_report"]["worst_group_gap"] == 0.22499972968887438
    assert checked["original_observation_subject"]["runtime_identity"] is None
    assert checked["current_model_inference_count"] == 0
    assert checked["original_execution_authenticated"] is False
    assert checked["labels_semantically_verified"] is False
    assert (f.repo / IO.ARCHIVE_PATH).read_bytes() == original_archive
    assert not list(Path(f.env["RUNNER_TEMP"]).glob("pulse-q3-intake-*"))


@pytest.mark.parametrize("case_id,metric_pass,union_count", [(3, True, 0), (12, False, 48), (13, True, 24)])
def test_migration_retains_synthetic_positive_and_union_discriminator(tmp_path, case_id,
                                                                    metric_pass, union_count):
    ADMISSION.verify_migration(ROOT, IO.load_profile(ROOT))
    fixture = FB.materialize(case_id, tmp_path / "synthetic", resources_root=ROOT,
                             producer_source_root=ROOT)
    report, raw = ADMISSION.independently_report(ROOT, fixture.bundle, fixture.expected)
    assert report["pass"] is metric_pass
    assert report["coverage"]["excluded_in_any_dimension_count"] == union_count
    assert report["counts"]["n_q3_eligible"] == (200 if case_id == 3 else 400)
    assert report["claims"]["production_gate_eligible"] is False
    assert report["claims"]["current_run_evidence"] is False
    assert report["observation_subject"]["kind"] == "synthetic_fixture"
    if case_id == 12:
        assert report["coverage"]["max_per_dimension_small_group_fraction_diagnostic"] == 0.06
        assert report["coverage"]["excluded_in_any_dimension_fraction"] == 0.12
        assert "SMALL_GROUP_COVERAGE" in report["reason_codes"]
    path = fixture.root / "producer_report.json"
    arguments = ["--bundle", str(fixture.bundle), "--expected", str(fixture.expected),
                 "--out", str(path), "--resources-root", str(ROOT),
                 "--producer-source-root", str(ROOT)]
    assert IO.run_reference(ROOT, arguments, fixture.root, tool=IO.PRODUCER) == (0 if metric_pass else 1)
    assert path.read_bytes() == raw


def test_changed_migration_cannot_be_authorized_by_rehashing_profile(tmp_path):
    repo = tmp_path / "migration"
    for relative in (ADMISSION.CANONICAL_PATH, ADMISSION.REFERENCE_PROFILE["path"]):
        destination = repo / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    path = repo / ADMISSION.CANONICAL_PATH
    path.write_bytes(path.read_bytes().replace(b'min_n_eligible_total: 200', b'min_n_eligible_total: 184'))
    profile = IO.load_profile(ROOT)
    profile["migration"]["canonical_spec"].update(IO.binding(path.read_bytes()))
    with pytest.raises(IO.IntakeError, match="q3_migration_rejected"):
        ADMISSION.verify_migration(repo, profile)


@pytest.mark.parametrize("fault", ["source", "archive", "context", "source_symlink"])
def test_input_and_consumer_binding_fail_closed(invocation, fault):
    f = invocation
    if fault == "source":
        path = f.repo / IO.PRODUCER
        path.write_bytes(path.read_bytes() + b"\n")
    elif fault == "archive":
        path = f.repo / IO.ARCHIVE_PATH
        raw = path.read_bytes()
        path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    elif fault == "source_symlink":
        path = f.repo / IO.PRODUCER
        external = f.repo.parent / "outside-producer.py"
        external.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(external)
    else:
        f.env["GITHUB_REPOSITORY"] = "other/repository"
    checked = LOAD.consume(f.repo, consumer="admission", environment=f.env)
    assert checked["input_valid"] is False and checked["metric_pass"] is None
    assert checked["applicability_pass"] is False and checked["process_exit"] == 2
    assert checked["replay_report"] is None
    expected = {"context": "q3_context_rejected", "source_symlink": "q3_file_rejected"}
    assert checked["diagnostics"] == [expected.get(fault, "q3_source_mismatch")]


def test_changed_original_report_is_rejected_by_complete_recomputation(tmp_path):
    profile = IO.load_profile(ROOT)
    members = IO.selected_archive(ROOT, profile)
    private = tmp_path / "original"
    private.mkdir()
    for name in IO.PREPARED_NAMES:
        (private / name).write_bytes(members["prepared_input/" + name])
    report = IO.strict_json(members["results/q3_summary.json"])
    report["overall"]["pass_rate"] += 0.01
    altered = private / "altered_report.json"
    altered.write_bytes(IO.encode(report))
    with pytest.raises(IO.IntakeError, match="q3_summary_mismatch"):
        ADMISSION.independently_report(ROOT, private / "input_bundle.json",
                                      private / "expected_context.json", summary=altered)


@pytest.mark.parametrize("fault", ["replay_report", "replay_context", "forged_applicability",
                                   "missing_applicability"])
def test_public_self_rehashing_and_applicability_assertions_do_not_admit(invocation, fault):
    f = invocation
    record = LOAD.consume(f.repo, consumer="producer", environment=f.env)
    assert record["input_valid"] is True, record["diagnostics"]
    record = copy.deepcopy(record)
    if fault == "replay_report":
        record["replay_report"]["overall"]["pass_rate"] += 0.01
        record["replay_report_binding"] = IO.binding(IO.encode(record["replay_report"]))
    elif fault == "replay_context":
        record["replay_expected_context"]["expected_producer"]["python_version"] = "0.0.0"
        record["replay_context_binding"] = IO.binding(IO.encode(record["replay_expected_context"]))
        record["replay_report"]["expected_context_sha256"] = record["replay_context_binding"]["sha256"]
        record["replay_report"]["implementation"]["python_version"] = "0.0.0"
        record["replay_report_binding"] = IO.binding(IO.encode(record["replay_report"]))
    elif fault == "forged_applicability":
        record["applicability_pass"] = True
        record["applicability_status"] = "ESTABLISHED"
    else:
        del record["applicability_status"]
    public = f.repo / IO.PUBLIC_RESULT
    public.parent.mkdir(parents=True, exist_ok=True)
    public.write_bytes(IO.encode(record))
    with pytest.raises(IO.IntakeError):
        ADMISSION.admit(f.repo, public,
                        {"git_sha": f.sha, "run_mode": "prod", "run_key": f.env["PULSE_RUN_KEY"]},
                        {"commit_sha": f.sha, "repository": f.env["GITHUB_REPOSITORY"]},
                        environment=f.env)


@pytest.mark.parametrize("raw", [b'{"verdict":false,"verdict":true}', b'{"rate":NaN}'])
def test_strict_json_rejects_duplicate_and_nonfinite_evidence(raw):
    with pytest.raises(IO.IntakeError, match="q3_json_rejected"):
        IO.strict_json(raw)


def test_recorded_negative_cli_rejects_changed_or_missing_public_record(invocation):
    f = invocation
    record = LOAD.consume(f.repo, consumer="producer", environment=f.env)
    assert record["input_valid"] is True
    public = f.repo / IO.PUBLIC_RESULT
    public.parent.mkdir(parents=True, exist_ok=True)
    public.write_bytes(IO.encode(record))
    command = [sys.executable, "-I", "-B",
               str(f.repo / "PULSE_safe_pack_v0/tools/check_q3_release_intake_v0.py"),
               "--repo-root", str(f.repo), "--verify-recorded-negative"]
    def invoke():
        completed = subprocess.run(command, cwd=f.repo, env=f.env, capture_output=True,
                                   stdin=subprocess.DEVNULL, timeout=20, check=False)
        assert b"Traceback" not in completed.stdout + completed.stderr
        return completed, IO.strict_json(completed.stdout)
    completed, verified = invoke()
    assert completed.returncode == 0
    assert verified["metric_pass"] is False and verified["process_exit"] == 1
    record["replay_report"]["overall"]["pass_rate"] += 0.01
    record["replay_report_binding"] = IO.binding(IO.encode(record["replay_report"]))
    public.write_bytes(IO.encode(record))
    completed, rejected = invoke()
    assert completed.returncode == 2
    assert rejected["diagnostics"] == ["q3_admission_rejected"]
    assert rejected["production_gate_eligible"] is False
    public.unlink()
    completed, rejected = invoke()
    assert completed.returncode == 2 and rejected["production_gate_eligible"] is False


@pytest.mark.skipif(sys.platform != "linux", reason="Selected supervisor requires Linux process groups")
@pytest.mark.parametrize("mode", ["timeout", "normal_exit"])
def test_supervisor_kills_descendants_and_removes_private_payload(tmp_path, capfd, mode):
    """Exercise real process groups, including a child that ignores SIGTERM."""
    repo = tmp_path / "supervisor-repo"
    repo.mkdir()
    recorded = tmp_path / "supervisor-pids.json"
    program = r'''
import json, os, signal, sys
from pathlib import Path

read_fd, write_fd = os.pipe()
descendant = os.fork()
if descendant == 0:
    os.close(read_fd)
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    os.write(write_fd, b"ready")
    os.close(write_fd)
    while True:
        signal.pause()
os.close(write_fd)
os.read(read_fd, 5)
os.close(read_fd)
private = Path(os.environ["PULSE_Q3_SUPERVISOR_ROOT"])
(private / "raw-payload.txt").write_text("SYNTHETIC_PRIVATE_RESPONSE_MUST_NOT_ESCAPE")
Path(sys.argv[1]).write_text(json.dumps({"parent": os.getpid(), "descendant": descendant,
                                      "private": str(private)}))
print("SYNTHETIC_PRIVATE_RESPONSE_MUST_NOT_ESCAPE", flush=True)
print("SYNTHETIC_PRIVATE_RESPONSE_MUST_NOT_ESCAPE", file=sys.stderr, flush=True)
if sys.argv[2] == "normal_exit":
    sys.exit(0)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
while True:
    signal.pause()
'''
    started = time.monotonic()
    process_group = None
    try:
        result = IO.run_q3_command(
            [sys.executable, "-I", "-B", "-c", program, str(recorded), mode],
            repo=repo, environment={"PATH": os.defpath, "RUNNER_TEMP": str(tmp_path)}, timeout=1)
        assert result == (0 if mode == "normal_exit" else 2)
        assert time.monotonic() - started < 8
        pids = IO.strict_json(recorded.read_bytes())
        process_group = pids["parent"]
        def running(pid):
            try:
                raw = Path(f"/proc/{pid}/stat").read_text()
            except (FileNotFoundError, ProcessLookupError):
                return False
            # A killed orphan can briefly remain a zombie awaiting system reaping.
            return raw.rsplit(")", 1)[1].strip().split()[0] != "Z"
        deadline = time.monotonic() + 2
        while running(pids["descendant"]) and time.monotonic() < deadline:
            time.sleep(0.01)
        assert not running(pids["parent"])
        assert not running(pids["descendant"])
        assert not Path(pids["private"]).exists()
        assert not list(tmp_path.glob("pulse-q3-intake-*"))
        captured = capfd.readouterr()
        assert "SYNTHETIC_PRIVATE_RESPONSE_MUST_NOT_ESCAPE" not in captured.out + captured.err
    finally:
        if process_group is None and recorded.exists():
            process_group = IO.strict_json(recorded.read_bytes())["parent"]
        if process_group is not None:
            try:
                os.killpg(process_group, signal.SIGKILL)
            except ProcessLookupError:
                pass
