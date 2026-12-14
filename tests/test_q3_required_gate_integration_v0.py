"""Fixed-archive Q3 dispatcher, aggregate and independent-admission boundaries."""
from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest
import yaml

from test_q3_release_intake_v0 import IO, LOAD, ROOT, TOOLS, make_invocation


GATE = "q3_fairness_ok"
RESULT = IO.PACK + "artifacts/required_gate_inputs/q3_fairness_ok.json"
PLAN = IO.PACK + "profiles/required_gate_evaluations_v0.json"
DISPATCHER = IO.PACK + "tools/evaluate_required_gate_v0.py"
RUNNER = IO.PACK + "tools/run_recorded_required_gate_evaluations_v0.py"
CANDIDATE = IO.PACK + "tools/build_release_grade_candidate_status_v0.py"


def module_at(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _read(repo, relative):
    return json.loads((repo / relative).read_bytes())


def _run_dispatcher(f):
    environment = {**f.env, "PULSE_REQUIRED_GATE_ID": GATE,
                   "PULSE_REQUIRED_GATE_EVALUATION_ID": "pulse.required.q3_fairness_ok.v0"}
    return subprocess.run(
        [sys.executable, str(f.repo / DISPATCHER), "--repo-root", str(f.repo),
         "--gate-id", GATE, "--out", RESULT],
        cwd=f.repo, env=environment, capture_output=True, timeout=60, check=False)


def _recommit(f):
    """Reidentify changed fixture bytes, without claiming an upstream commit."""
    for command in (["add", "--all"],
                    ["-c", "user.name=Synthetic offline fixture",
                     "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                     "commit", "--quiet", "-m", "Changed synthetic Q3 consumer"]):
        subprocess.run(["/usr/bin/git", *command], cwd=f.repo, env=f.env,
                       check=True, capture_output=True, timeout=15)
    f.sha = subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"], cwd=f.repo,
                                    env=f.env, timeout=15).decode().strip()
    f.env.update(GITHUB_SHA=f.sha, GITHUB_WORKFLOW_SHA=f.sha)


def test_real_dispatcher_keeps_valid_fail_and_candidate_reconstructs_before_rejection(tmp_path, monkeypatch):
    f = make_invocation(tmp_path)
    process = _run_dispatcher(f)
    assert process.returncode == 1, (process.stdout, process.stderr)
    record = _read(f.repo, IO.PUBLIC_RESULT)
    result = _read(f.repo, RESULT)
    assert record["input_valid"] is True
    assert record["metric_pass"] is False and record["applicability_pass"] is False
    assert result["pass"] is False and result["status"] == "failed"
    assert [check["passed"] for check in result["checks"]] == [True, False, False]
    assert [check["exit_code"] for check in result["checks"]] == [0, 1, 1]
    assert result["diagnostics"] == record["diagnostics"] == [
        "q3_metric_failed", "q3_applicability_unestablished"]
    refs = {item["path"]: item for item in result["input_artifacts"]}
    assert refs[DISPATCHER]["kind"] == "evaluation_tool"
    assert refs[PLAN]["kind"] == "evaluation_plan"
    assert refs[PLAN]["schema_version"] == "required_gate_evaluation_plan_v0"
    assert IO.PUBLIC_RESULT in refs and IO.CANONICAL_SPEC in refs

    # Bypass the producer verdict completely. All outer assertions now claim
    # PASS; the candidate must still replay the raw archive and reject it.
    result.update({"pass": True, "status": "passed", "diagnostics": []})
    for check in result["checks"]:
        check.update(passed=True, exit_code=0, diagnostics=[])
    (f.repo / RESULT).write_bytes(IO.encode(result))
    calls = []
    real_consume = LOAD.consume
    def independent(*args, **kwargs):
        calls.append(kwargs["consumer"])
        return real_consume(*args, **kwargs)
    monkeypatch.setattr(LOAD, "consume", independent)
    candidate = module_at("q3_candidate_integration", TOOLS / "build_release_grade_candidate_status_v0.py")
    errors = []
    candidate._verify_result(
        repo=f.repo, gate=GATE, evaluation_id=result["evaluation_id"],
        result_path=f.repo / RESULT,
        result_schema=_read(f.repo, "schemas/required_gate_evaluation_result_v0.schema.json"),
        run_identity=result["run_identity"], subject=result["subject"],
        policy_sha=result["policy_binding"]["policy_sha256"],
        registry_sha=result["registry_binding"]["registry_sha256"],
        plan_sha=result["plan_binding"]["plan_sha256"], errors=errors,
        q2_environment={}, q3_environment=f.env)
    assert calls == ["admission"]
    assert errors == ["q3_fairness_ok: q3_admission_rejected"]


def test_changed_archive_is_invalid_exit_two_even_after_fixture_source_commit_changes(tmp_path):
    f = make_invocation(tmp_path)
    archive = f.repo / IO.ARCHIVE_PATH
    original = archive.read_bytes()
    archive.write_bytes(original[:100] + bytes([original[100] ^ 1]) + original[101:])
    _recommit(f)
    process = _run_dispatcher(f)
    assert process.returncode == 2, (process.stdout, process.stderr)
    record = _read(f.repo, IO.PUBLIC_RESULT)
    result = _read(f.repo, RESULT)
    assert record["input_valid"] is False and record["metric_pass"] is None
    assert record["process_exit"] == 2 and record["diagnostics"] == ["q3_digest_mismatch"]
    assert result["pass"] is False
    assert [check["exit_code"] for check in result["checks"]] == [2, None, None]
    assert result["diagnostics"] == record["diagnostics"]


def test_recorded_aggregate_retains_real_negative_and_suppresses_private_child_output(tmp_path):
    f = make_invocation(tmp_path)
    policy_path = f.repo / "pulse_gate_policy_v0.yml"
    policy = yaml.safe_load(policy_path.read_bytes())
    policy["gates"]["required"] = [GATE]
    policy_path.write_text(yaml.safe_dump(policy, sort_keys=False), encoding="utf-8")
    plan = _read(f.repo, PLAN)
    plan["evaluations"] = {GATE: plan["evaluations"][GATE]}
    (f.repo / PLAN).write_bytes(IO.encode(plan))
    _recommit(f)
    process = subprocess.run(
        [sys.executable, str(f.repo / RUNNER), "--repo-root", str(f.repo),
         "--git-sha", f.sha, "--run-key", f.env["PULSE_RUN_KEY"],
         "--repository", f.env["GITHUB_REPOSITORY"]],
        cwd=f.repo, env={**f.env, "PULSE_Q2_TRANSPORT_TOKEN": "PRIVATE_OTHER_INTAKE"},
        capture_output=True, timeout=60, check=False)
    assert process.returncode == 1, (process.stdout, process.stderr)
    aggregate = _read(f.repo, IO.PACK + "artifacts/required_gate_evidence_v0.json")
    assert set(aggregate["gates"]) == {GATE}
    assert aggregate["gates"][GATE]["value"] is False
    assert _read(f.repo, IO.PUBLIC_RESULT)["input_valid"] is True
    assert _read(f.repo, RESULT)["checks"][0]["passed"] is True
    logs = f.repo / IO.PACK / "artifacts/required_gate_evidence_logs"
    assert (logs / (GATE + ".stdout.txt")).read_bytes() == b"q3_private_output_suppressed\n"
    assert (logs / (GATE + ".stderr.txt")).read_bytes() == b"q3_gate_rejected\n"
    assert b"PRIVATE_OTHER_INTAKE" not in process.stdout + process.stderr
    assert not list(Path(f.env["RUNNER_TEMP"]).glob("pulse-q3-intake-*"))


def test_metric_pass_alone_cannot_pass_dispatcher_applicability(tmp_path, monkeypatch):
    f = make_invocation(tmp_path)
    # This is an explicitly synthetic formatting seam, not a producer output
    # or positive claim about the pinned historical archive.
    record = IO.empty_result(IO.load_profile(f.repo))
    record.update(input_valid=True, metric_pass=True, process_exit=1,
                  diagnostics=["q3_applicability_unestablished"])
    monkeypatch.setattr(LOAD, "consume", lambda *args, **kwargs: copy.deepcopy(record))
    dispatcher = module_at("q3_dispatcher_applicability", TOOLS / "evaluate_required_gate_v0.py")
    checks, diagnostics, warnings = dispatcher.run_q3(SimpleNamespace(repo=f.repo), {}, f.env)
    assert [check["passed"] for check in checks] == [True, True, False]
    assert [check["exit_code"] for check in checks] == [0, 0, 1]
    assert diagnostics == ["q3_applicability_unestablished"] and warnings == []


@pytest.mark.parametrize("role", ["runner", "dispatcher", "candidate"])
def test_parent_schema_and_generic_children_receive_no_private_intake_environment(tmp_path, role):
    import test_release_grade_candidate_evidence_path_v0 as old
    repo = old._bootstrap_repo(tmp_path)
    filenames = {"runner": RUNNER, "dispatcher": DISPATCHER, "candidate": CANDIDATE}
    relative = filenames[role]
    path = repo / relative
    source = path.read_text(encoding="utf-8")
    needle = "    validator = Draft202012Validator(\n"
    assert source.count(needle) == 1
    source = source.replace(needle,
        "    Path('schema-private-context.json').write_text(json.dumps({k:v for k,v in os.environ.items() "
        "if k.startswith(('PULSE_Q2_', 'PULSE_Q3_'))}))\n" + needle)
    path.write_text(source, encoding="utf-8")
    if role == "runner":
        child = repo / DISPATCHER
        source = child.read_text(encoding="utf-8")
        marker = "from __future__ import annotations\n"
        assert source.count(marker) == 1
        source = source.replace(marker, marker +
            "import os as _q3_probe_os, json as _q3_probe_json\n"
            "from pathlib import Path as _Q3ProbePath\n"
            "_Q3ProbePath('generic-child-context.json').write_text(_q3_probe_json.dumps({k:v "
            "for k,v in _q3_probe_os.environ.items() if k.startswith(('PULSE_Q2_', 'PULSE_Q3_'))}))\n")
        child.write_text(source, encoding="utf-8")
    env = {**old._base_env(), "PULSE_Q2_TRANSPORT_TOKEN": "PRIVATE_Q2_TOKEN",
           "PULSE_Q3_SUPERVISOR_ROOT": "PRIVATE_Q3_PATH", "PULSE_Q3_FUTURE": "PRIVATE_Q3_EXTRA"}
    args = ["--repo-root", str(repo)]
    if role == "runner":
        args += ["--run-key", old.RUN_KEY, "--git-sha", old.GIT_SHA]
    if role == "dispatcher":
        env.update(PULSE_REQUIRED_GATE_ID="q1_grounded_ok",
                   PULSE_REQUIRED_GATE_EVALUATION_ID="pulse.required.q1_grounded_ok.v0")
        args += ["--gate-id", "q1_grounded_ok", "--out",
                 IO.PACK + "artifacts/required_gate_inputs/q1_grounded_ok.json"]
    process = old._run_tool(repo, relative, *args, env=env)
    assert _read(repo, "schema-private-context.json") == {}
    if role == "runner":
        assert _read(repo, "generic-child-context.json") == {}
    assert "PRIVATE_" not in process.stdout + process.stderr


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
