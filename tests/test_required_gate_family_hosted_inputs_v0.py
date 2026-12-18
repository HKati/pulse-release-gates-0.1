#!/usr/bin/env python3
"""Archived-input ingress checks; no acquisition or subject code is executed."""
from __future__ import annotations

import importlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import warnings
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "PULSE_safe_pack_v0/tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
M = importlib.import_module("run_archived_required_gate_inputs_v0")
ARCHIVE = "preservation/finite_family_run_50055100353_1_v0/actions-artifact.zip"
OUT = "PULSE_safe_pack_v0/artifacts/archived-input-test.json"


def arguments(repo, consumer="producer", *, output=OUT):
    args = ["--consumer", consumer, "--repo-root", str(repo), "--out", str(output)]
    if consumer == "producer":
        args += ["--git-sha", "a" * 40, "--run-key", "archived-input-test:1",
                 "--repository", "HKati/pulse-release-gates-0.1",
                 "--release-candidate", "test-archived-inputs"]
    return M._arguments(args)


@pytest.fixture
def repository(tmp_path):
    repo = tmp_path / "repository"
    for relative in (M.PROFILE_PATH, ARCHIVE, *M.CONSUMERS.values()):
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    return repo


def forbidden_child(*args, **kwargs):
    raise AssertionError("a consumer ran before input admission")


def test_original_three_members_remain_exact_and_raw():
    selected = M.load_selected_inputs(ROOT)
    profile = json.loads((ROOT / M.PROFILE_PATH).read_bytes())
    assert M.files.digest((ROOT / M.PROFILE_PATH).read_bytes()) == M.PROFILE_SHA256
    with zipfile.ZipFile(ROOT / ARCHIVE) as outer:
        assert set(outer.namelist()) == {"evidence.zip", "receipt.json"}
        with zipfile.ZipFile(io.BytesIO(outer.read("evidence.zip"))) as inner:
            assert len(inner.infolist()) == len(set(inner.namelist())) == 541
            for row in profile["inputs"]:
                raw = selected[row["role"]]
                assert raw == inner.read(row["member"])
                assert len(raw) == row["size_bytes"]
                assert M.files.digest(raw) == row["sha256"]
    assert set(selected) == {"family_observations", "q4_plan", "q4_observations"}
    assert profile["execution_authentication"] == profile["release_applicability"] == "UNESTABLISHED"
    assert profile["production_gate_eligible"] is False and profile["authority_effect"] == "none"


@pytest.mark.parametrize("consumer", ["producer", "admission"])
def test_closed_consumer_gets_private_fresh_inputs_and_preserved_q2_context(repository, monkeypatch, consumer):
    expected = M.load_selected_inputs(ROOT)
    environment = {"PULSE_Q2_PRIVATE_CONTEXT": "retained-test-value", "TMPDIR": str(repository),
                   "PATH": os.environ.get("PATH", "")}
    before = dict(environment)
    directories, commands = [], []

    def run_child(command, repo, env):
        assert repo == repository
        assert command[:3] == [sys.executable, "-B", str(repo / M.CONSUMERS[consumer])]
        assert command[3:7] == ["--repo-root", str(repo), "--out", str(repo / OUT)]
        assert ("--git-sha" in command) is (consumer == "producer")
        assert env["PULSE_Q2_PRIVATE_CONTEXT"] == environment["PULSE_Q2_PRIVATE_CONTEXT"]
        selectors = {key for key in env if key.startswith(("PULSE_Q4_", "PULSE_FAMILY_"))}
        assert selectors == {key for row in M.INPUT_FILES.values() for key in row[1:]}
        parents = set()
        for role, (name, path_key, hash_key) in M.INPUT_FILES.items():
            path = Path(env[path_key])
            assert path.name == name and path.read_bytes() == expected[role]
            assert M.files.digest(path.read_bytes()) == env[hash_key]
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
            assert path.stat().st_nlink == 1
            parents.add(path.parent)
        assert len(parents) == 1
        directory = parents.pop()
        assert directory.parent == Path("/tmp") and repository not in directory.parents
        assert stat.S_IMODE(directory.stat().st_mode) == 0o700
        assert {path.name for path in directory.iterdir()} == {row[0] for row in M.INPUT_FILES.values()}
        directories.append(directory)
        commands.append(command)
        return 0

    monkeypatch.setattr(M, "_run_child", run_child)
    for _ in range(2):
        assert M.run(arguments(repository, consumer), environment=environment) == 0
    assert len(set(directories)) == 2 and all(not path.exists() for path in directories)
    assert environment == before and len(commands) == 2


@pytest.mark.parametrize("status,expected", [(0, 0), (1, 1), (7, 7), (-15, 143)])
def test_child_exit_is_preserved_after_cleanup(repository, monkeypatch, status, expected):
    paths = []

    def child(_command, _repo, environment):
        paths.append(Path(environment["PULSE_Q4_PLAN_PATH"]).parent)
        return status

    monkeypatch.setattr(M, "_run_child", child)
    assert M.run(arguments(repository), environment={}) == expected
    assert len(paths) == 1 and not paths[0].exists()


@pytest.mark.parametrize("selector", [
    "PULSE_FAMILY_OBSERVATIONS_PATH", "PULSE_FAMILY_OBSERVATIONS_SHA256",
    "PULSE_Q4_PLAN_PATH", "PULSE_Q4_PLAN_SHA256", "PULSE_Q4_OBSERVATIONS_PATH",
    "PULSE_Q4_OBSERVATIONS_SHA256", "PULSE_Q4_UNKNOWN", "PULSE_FAMILY_UNKNOWN",
])
def test_existing_selector_even_empty_cannot_be_overwritten(repository, monkeypatch, selector, capsys):
    monkeypatch.setattr(M, "_run_child", forbidden_child)
    assert M.run(arguments(repository), environment={selector: ""}) == 2
    assert "archived_input_selector_conflict" in capsys.readouterr().err


@pytest.mark.parametrize("name", M.PRODUCER_ARGUMENTS)
def test_admission_rejects_producer_only_arguments(name):
    with pytest.raises(SystemExit) as exc:
        M._arguments(["--consumer", "admission", "--repo-root", str(ROOT), "--out", OUT,
                      "--" + name.replace("_", "-"), "not-permitted"])
    assert exc.value.code == 2


def test_producer_requires_explicit_complete_context_and_no_command_override():
    for extra in ([], ["--command", "anything"], ["--git-sha", "a" * 40]):
        with pytest.raises(SystemExit) as exc:
            M._arguments(["--consumer", "producer", "--repo-root", str(ROOT), "--out", OUT, *extra])
        assert exc.value.code == 2


@pytest.mark.parametrize("fault", ["profile", "archive", "missing", "symlink", "hardlink", "parent_symlink"])
def test_changed_or_aliased_source_fails_before_consumer(repository, tmp_path, monkeypatch, fault):
    monkeypatch.setattr(M, "_run_child", forbidden_child)
    path = repository / (M.PROFILE_PATH if fault == "profile" else ARCHIVE)
    if fault in ("profile", "archive"):
        path.write_bytes(path.read_bytes() + b"\n")
    elif fault == "missing":
        path.unlink()
    elif fault in ("symlink", "hardlink"):
        real = tmp_path / "original.zip"
        path.replace(real)
        if fault == "symlink":
            path.symlink_to(real)
        else:
            os.link(real, path)
    else:
        real = tmp_path / "original-preservation"
        path.parent.replace(real)
        path.parent.symlink_to(real, target_is_directory=True)
    assert M.run(arguments(repository), environment={}) == 2


@pytest.mark.parametrize("fault", ["source", "outside", "parent", "symlink", "hardlink", "directory"])
def test_output_cannot_alias_selected_sources_or_escape_artifacts(repository, tmp_path, monkeypatch, fault):
    monkeypatch.setattr(M, "_run_child", forbidden_child)
    output = repository / OUT
    output.parent.mkdir(parents=True)
    if fault == "source":
        output = repository / ARCHIVE
    elif fault == "outside":
        output = tmp_path / "outside.json"
    elif fault == "parent":
        output = output.parent / ".." / "escape.json"
    elif fault == "symlink":
        output.symlink_to(repository / ARCHIVE)
    elif fault == "hardlink":
        os.link(repository / ARCHIVE, output)
    else:
        output.mkdir()
    assert M.run(arguments(repository, output=output), environment={}) == 2


def archive_bytes(entries):
    stream = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(stream, "w") as archive:
            for name, payload, mode in entries:
                info = zipfile.ZipInfo(name)
                info.external_attr = mode << 16
                archive.writestr(info, payload)
    return stream.getvalue()


@pytest.mark.parametrize("entries", [
    [("../escape", b"x", 0o100600)],
    [("/escape", b"x", 0o100600)],
    [("a\\b", b"x", 0o100600)],
    [("a", b"x", 0o120777)],
    [("a/", b"", 0o40700)],
    [("a", b"x", 0o100600), ("a", b"x", 0o100600)],
    [("a", b"x", 0o100600), ("a/b", b"x", 0o100600)],
    [("a/b", b"x", 0o100600), ("a", b"x", 0o100600)],
])
def test_archive_rejects_ambiguous_names_and_nonregular_members(entries):
    with pytest.raises(M.ArchivedInputError):
        with M.checked_archive(archive_bytes(entries), member_count=len(entries)):
            pytest.fail("malformed archive was admitted")


def test_archive_and_selected_member_bounds():
    raw = archive_bytes([("selected", b"original", 0o100600)])
    for data, count in ((b"not a zip", 1), (raw, 2)):
        with pytest.raises(M.ArchivedInputError):
            with M.checked_archive(data, member_count=count):
                pytest.fail("archive was admitted")
    with M.checked_archive(raw, member_count=1) as archive:
        for selection in (
            {"member": "missing", "size_bytes": 8, "sha256": M.files.digest(b"original")},
            {"member": "selected", "size_bytes": 7, "sha256": M.files.digest(b"original")},
            {"member": "selected", "size_bytes": 8, "sha256": "0" * 64},
        ):
            with pytest.raises(M.ArchivedInputError):
                M.read_member(archive, selection)


@pytest.mark.parametrize("cleanup_fault", ["raises", "leaves_directory"])
def test_cleanup_failure_cannot_return_success(repository, monkeypatch, cleanup_fault, capsys):
    real_cleanup = shutil.rmtree
    directories = []

    def cleanup(path):
        directories.append(path)
        if cleanup_fault == "raises":
            raise OSError("synthetic cleanup failure")

    monkeypatch.setattr(M, "_run_child", lambda *args: 0)
    monkeypatch.setattr(M.shutil, "rmtree", cleanup)
    try:
        assert M.run(arguments(repository), environment={}) == 2
        assert "archived_input_cleanup_failed" in capsys.readouterr().err
    finally:
        for path in directories:
            real_cleanup(path)


def test_partial_materialization_failure_has_no_child_and_cleans_prefix(repository, monkeypatch):
    write = M.files.write_new
    directories, calls = [], []

    def failing_write(path, raw):
        calls.append(path)
        directories.append(path.parent)
        if len(calls) == 2:
            raise M.files.Q4Error("q4_output_rejected")
        write(path, raw)

    monkeypatch.setattr(M.files, "write_new", failing_write)
    monkeypatch.setattr(M, "_run_child", forbidden_child)
    assert M.run(arguments(repository), environment={}) == 2
    assert len(calls) == 2 and all(not path.exists() for path in directories)


def test_child_launch_failure_still_cleans_selected_bytes(repository, monkeypatch):
    directories = []

    def launch(_command, _repo, env):
        directories.append(Path(env["PULSE_Q4_PLAN_PATH"]).parent)
        raise OSError("synthetic launch failure")

    monkeypatch.setattr(M, "_run_child", launch)
    assert M.run(arguments(repository), environment={}) == 2
    assert len(directories) == 1 and not directories[0].exists()


def test_actual_archived_negatives_are_reconstructed_independently_from_each_materialization(tmp_path, monkeypatch):
    """Use actual intake/checker code; the fixed CLI handoff is tested separately."""
    family = importlib.import_module("required_gate_family_intake_v0")
    q4 = importlib.import_module("q4_request_intake_v0")
    repo = tmp_path / "source-repository"
    paths = {*family.SOURCE_PATHS, *q4.SOURCE_PATHS, M.PROFILE_PATH, ARCHIVE,
             "PULSE_safe_pack_v0/tools/run_archived_required_gate_inputs_v0.py"}
    for relative in paths:
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("PULSE_", "GIT_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_SYSTEM=os.devnull, GIT_TERMINAL_PROMPT="0")
    for args in (["init", "--quiet"], ["add", "--all"],
                 ["-c", "user.name=Archived input fixture", "-c", "user.email=fixture@example.invalid",
                  "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Selected archive input fixture"]):
        subprocess.run(["/usr/bin/git", *args], cwd=repo, env=env, check=True,
                       capture_output=True, timeout=15)
    revision = subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"],
                                       cwd=repo, env=env, timeout=15).decode().strip()
    binding = {"source_commit": revision, "repository": "HKati/pulse-release-gates-0.1",
               "run_key": "archived-input-test:1", "run_mode": "prod"}
    results, materializations = [], []

    def consume(command, selected_repo, selected_env):
        consumer = "producer" if command[2].endswith("run_recorded_required_gate_evaluations_v0.py") else "admission"
        materializations.append(Path(selected_env["PULSE_Q4_PLAN_PATH"]).parent)
        results.append((
            family.consume(selected_repo, binding, consumer=consumer, environment=selected_env),
            q4.consume(selected_repo, binding, consumer=consumer, environment=selected_env)))
        return 1

    monkeypatch.setattr(M, "_run_child", consume)
    assert M.run(arguments(repo), environment=env) == 1
    for name in ("build_required_gate_family_report_v0", "build_q4_request_report_v0"):
        producer = importlib.import_module(name)
        monkeypatch.setattr(producer, "build_report", forbidden_child)
    assert M.run(arguments(repo, "admission"), environment=env) == 1
    assert results[0] == results[1]
    family_result, q4_result = results[0]
    for record in (family_result, q4_result):
        assert record["input_valid"] is True, record["diagnostics"]
        assert record["metric_pass"] is False
        assert record["verification"]["verification_result"] == "MATCH"
        assert record["release_applicability"] == "UNESTABLISHED"
        assert record["production_gate_eligible"] is False and record["authority_effect"] == "none"
    expected = M.load_selected_inputs(ROOT)
    assert family_result["preserved_inputs"]["observations"]["raw_utf8"].encode() == expected["family_observations"]
    assert q4_result["preserved_inputs"]["plan_utf8"].encode() == expected["q4_plan"]
    assert q4_result["preserved_inputs"]["observations_utf8"].encode() == expected["q4_observations"]
    assert {row["gate_id"] for row in family_result["report"]["gates"] if row["metric_pass"]} == {"sanit_shift_resilient"}
    assert q4_result["report"]["counts"]["n_eligible_requests"] == 200
    assert q4_result["report"]["metrics"]["latency_p95_ms"] == 5392
    assert len(set(materializations)) == 2 and all(not path.exists() for path in materializations)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
