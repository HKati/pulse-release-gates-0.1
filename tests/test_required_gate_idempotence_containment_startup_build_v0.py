"""Compile-only startup build acceptance and failure-prefix regression controls.

The one native fixture invokes the selected compiler twice and inspects its
outputs as data. It never runs the startup helper. Scripted controls are kept
separate from recorded compiler observations and cannot qualify a native host.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_required_gate_idempotence_containment_startup_v0 as builder
import check_required_gate_idempotence_containment_startup_build_v0 as checker
import check_required_gate_idempotence_containment_task_guard_v0 as guard


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def check_record(case, record=None, *, raw=None, source_inputs=None):
    if raw is None:
        raw = checker.canonical(case.record if record is None else record)
    return checker.verify_build_record(
        record_bytes=raw, expected_record_sha256=sha256(raw),
        policy_bytes=case.policy, accepted_policy_sha256=sha256(case.policy),
        source_inputs=case.sources if source_inputs is None else source_inputs,
    )


def check_preservation(case, output_dir):
    raw = (output_dir / "build.json").read_bytes()
    return checker.verify_preservation(
        output_dir=output_dir, record_bytes=raw,
        expected_record_sha256=sha256(raw), policy_bytes=case.policy,
        accepted_policy_sha256=sha256(case.policy), source_inputs=case.sources,
    )


def assert_no_native_authority(report):
    for key in ("execution_authorized", "helper_output_executed",
                "host_environment_qualified", "source_binary_equivalence_verified",
                "authenticated_build_provenance", "b2_complete"):
        assert report[key] is False, key
    assert report["metric_pass"] is None
    assert report["authority_effect"] == "none"


@pytest.fixture(scope="module")
def recorded_build(tmp_path_factory):
    """Local compiler regression evidence, separate from a hosted selection."""
    selected = shutil.which("gcc")
    if selected is None or os.uname().machine != "x86_64":
        pytest.skip("compile-only integration requires an x86_64 GCC compiler")
    compiler = Path(selected).resolve(strict=True)
    raw_compiler = compiler.read_bytes()
    policy = checker.canonical(checker.POLICY)
    sources = checker.source_bytes()
    output = tmp_path_factory.mktemp("startup-compile") / "capture"
    policy_path = output.parent / "accepted-policy.json"
    policy_path.write_bytes(policy)
    invocations = []
    original_popen = subprocess.Popen

    def compiler_only(argv, *args, **kwargs):
        # Pinning the compiler descriptor is the only permitted execution
        # boundary. Its freshly built output must never become an executable.
        assert argv[0] == str(compiler)
        assert argv[-3:] == ["helper.c", "-o", "helper.elf"]
        executable = kwargs.get("executable")
        assert isinstance(executable, str) and executable.startswith("/proc/self/fd/")
        descriptor = int(executable.rsplit("/", 1)[1])
        assert descriptor in kwargs["pass_fds"]
        assert sha256(os.pread(descriptor, len(raw_compiler) + 1, 0)) == sha256(raw_compiler)
        invocations.append({"argv": list(argv), "executable": executable})
        return original_popen(argv, *args, **kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(subprocess, "Popen", compiler_only)
        result = builder.main([
            "--compiler", str(compiler), "--expected-compiler-sha256", sha256(raw_compiler),
            "--policy", str(policy_path), "--accepted-policy-sha256", sha256(policy),
            "--out-dir", str(output), "--acknowledgement", checker.BUILD_ACK,
        ])
    record = json.loads((output / "build.json").read_bytes())
    assert result == 0, record["failure"]
    assert record["status"] == "completed", record["failure"]
    assert len(invocations) == 2
    helper = bytes.fromhex(record["builds"][0]["helper_hex"])
    return SimpleNamespace(record=record, policy=policy, sources=sources,
                           output=output, helper=helper, compiler=compiler,
                           compiler_raw=raw_compiler, invocations=invocations,
                           policy_path=policy_path)


class ScriptedCompiler:
    """Write authored bytes without invoking a compiler or output executable."""

    evidence_origin = "recorded_compile_only"  # Deliberately non-authoritative.

    def __init__(self, helper, *, fault=None, observer=None):
        self.helper, self.fault, self.observer = helper, fault, observer
        self.calls = []

    def run(self, argv, *, cwd_fd, environment, limits):
        self.calls.append({"argv": list(argv), "environment": dict(environment),
                           "cwd_identity": (os.fstat(cwd_fd).st_dev, os.fstat(cwd_fd).st_ino)})
        assert argv[1:] == [*checker.CC_FLAGS, "helper.c", "-o", "helper.elf"]
        assert environment == checker.BUILD_ENV
        assert limits == checker.BUILD_LIMITS
        assert set(os.listdir(cwd_fd)) == {"helper.c"}
        if self.observer is not None:
            self.observer(cwd_fd)
        if self.fault == "spawn_failure":
            return {"process": None, "stdout": b"", "stderr": b"",
                    "failure": "authored_spawn_failed", "cleanup_failures": []}
        helper = self.helper
        if self.fault == "different_second_output" and len(self.calls) == 2:
            helper += b"\0"
        elif self.fault == "wrong_guard":
            helper = tampered_guard(helper)
        if self.fault != "missing_output":
            fd = os.open("helper.elf", os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                         0o600, dir_fd=cwd_fd)
            try:
                assert os.write(fd, helper) == len(helper)
            finally:
                os.close(fd)
        if self.fault == "source_changed":
            fd = os.open("helper.c", os.O_WRONLY, dir_fd=cwd_fd)
            try:
                os.write(fd, b"X")
            finally:
                os.close(fd)
        process = {"pid": 4000 + len(self.calls), "exit_code": 0,
                   "elapsed_ns": 1_000_000, "timed_out": False,
                   "stdout_overflow": False, "stderr_overflow": False, "reaped": True}
        if self.fault in ("timed_out", "stdout_overflow", "stderr_overflow"):
            process[self.fault] = True
        elif self.fault == "not_reaped":
            process["reaped"], process["exit_code"] = False, None
        elif self.fault == "exit_failed":
            process["exit_code"] = 1
        elif self.fault == "elapsed_over_limit":
            process["elapsed_ns"] = limits["build_seconds"] * 1_000_000_000 + 1
        return {"process": process, "stdout": b"authored stdout\n",
                "stderr": b"authored stderr\n", "failure": None,
                "cleanup_failures": ["authored_cleanup_failed"]
                if self.fault == "cleanup_failed" else []}


def tampered_guard(helper):
    changed = bytearray(helper)
    offset = changed.find(guard.expected_guard_program())
    assert offset >= 0
    changed[offset] ^= 1
    return bytes(changed)


def scripted_arguments(case, tmp_path):
    # A valid inert ELF is sufficient for a scripted compiler descriptor. Its
    # contents are never executed, and the original real compiler is untouched.
    compiler = tmp_path / "scripted-compiler"
    compiler.write_bytes(case.helper)
    compiler.chmod(0o700)
    return {"compiler_path": compiler, "expected_compiler_sha256": sha256(case.helper),
            "policy_bytes": case.policy, "accepted_policy_sha256": sha256(case.policy),
            "output_directory": tmp_path / "capture", "acknowledgement": checker.BUILD_ACK}


def test_recorded_two_builds_preserve_compiler_source_and_output_without_execution(recorded_build):
    case = recorded_build
    report = check_preservation(case, case.output)
    assert report["status"] == "accepted_recorded_startup_build"
    assert report["recorded_build_accepted"] is True
    assert report["build_record_verified"] is True
    assert report["structural_record_verified"] is True
    assert report["recorded_compile_only"] is True
    assert report["preservation_verified"] is True
    assert_no_native_authority(report)
    assert (case.output / "compiler.elf").read_bytes() == case.compiler_raw
    assert (case.output / "compiler.elf").stat().st_mode & 0o777 == 0o600
    assert (case.output / "policy.json").read_bytes() == case.policy
    assert (case.output / "build.json").read_bytes() == checker.canonical(case.record)
    assert [row["build_id"] for row in case.record["builds"]] == ["build-1", "build-2"]
    for build_id in ("build-1", "build-2"):
        assert (case.output / build_id / "helper.c").read_bytes() == case.sources[checker.HELPER_PATH]
        assert (case.output / build_id / "helper.elf").read_bytes() == case.helper
    assert len(case.invocations) == 2


def test_record_only_verification_cannot_accept_a_build_without_preserved_files(recorded_build):
    report = check_record(recorded_build)
    assert report["status"] == "verified_recorded_startup_build"
    assert report["build_record_verified"] is True
    assert report["structural_record_verified"] is True
    assert report["recorded_compile_only"] is True
    assert report["recorded_build_accepted"] is False
    assert report["preservation_verified"] is False
    assert report["preservation_files"] == []
    assert_no_native_authority(report)


def checker_cli(case, output_dir, report_path):
    record_path = output_dir / "build.json"
    return subprocess.run([
        sys.executable, "-I", "-B", str(ROOT / checker.CHECKER_PATH),
        "--record", str(record_path), "--expected-record-sha256", sha256(record_path.read_bytes()),
        "--policy", str(case.policy_path), "--accepted-policy-sha256", sha256(case.policy),
        "--preservation-dir", str(output_dir), "--out", str(report_path),
    ], capture_output=True, timeout=30, check=False)


def test_two_fresh_checker_processes_reconstruct_byte_identical_recorded_reports(recorded_build):
    case = recorded_build
    reports = []
    for number in (1, 2):
        destination = case.output.parent / f"report-{number}.json"
        result = checker_cli(case, case.output, destination)
        assert result.returncode == 0, result.stderr
        reports.append(destination.read_bytes())
    assert reports[0] == reports[1]
    report = json.loads(reports[0])
    assert report["status"] == "accepted_recorded_startup_build"
    assert report["recorded_build_accepted"] is True
    assert report["preservation_verified"] is True
    assert_no_native_authority(report)


@pytest.mark.parametrize("fault", [None, "timed_out"])
def test_checker_cli_never_accepts_scripted_or_incomplete_capture(recorded_build, tmp_path, fault):
    case = recorded_build
    arguments = scripted_arguments(case, tmp_path)
    record = builder.capture_startup_build(**arguments, backend=ScriptedCompiler(case.helper, fault=fault))
    report_path = tmp_path / "report.json"
    result = checker_cli(case, arguments["output_directory"], report_path)
    assert result.returncode == 1, (result.stdout, result.stderr)
    assert record["status"] == ("completed" if fault is None else "incomplete")
    report = json.loads(report_path.read_bytes())
    assert report["recorded_build_accepted"] is False
    assert_no_native_authority(report)


@pytest.mark.parametrize("explicit_native_instance", [False, True])
def test_explicit_backends_cannot_promote_authored_bytes_to_recorded_acceptance(
        recorded_build, tmp_path, monkeypatch, explicit_native_instance):
    case = recorded_build
    arguments = scripted_arguments(case, tmp_path)
    authored = ScriptedCompiler(case.helper)
    backend = authored
    if explicit_native_instance:
        monkeypatch.setattr(builder.NativeCompilerBackend, "run",
                            lambda _self, *args, **kwargs: authored.run(*args, **kwargs))
        backend = builder.NativeCompilerBackend(-1)

    def forbidden(*_args, **_kwargs):
        pytest.fail("a scripted compiler or the startup helper was executed")

    for owner, name in ((subprocess, "Popen"), (subprocess, "run"),
                        (os, "fork"), (os, "execve")):
        monkeypatch.setattr(owner, name, forbidden)
    record = builder.capture_startup_build(**arguments, backend=backend)
    assert record["status"] == "completed", record["failure"]
    assert record["evidence_origin"] == "scripted_build_backend"
    assert len(authored.calls) == 2
    assert authored.calls[0]["cwd_identity"] != authored.calls[1]["cwd_identity"]
    report = check_preservation(case, arguments["output_directory"])
    assert report["status"] == "verified_scripted_startup_build"
    assert report["structural_record_verified"] is True
    assert report["preservation_verified"] is True
    for field in ("build_record_verified", "recorded_build_accepted", "recorded_compile_only"):
        assert report[field] is False
    assert_no_native_authority(report)


@pytest.mark.parametrize("fault", ["timed_out", "stdout_overflow", "stderr_overflow",
    "cleanup_failed", "spawn_failure", "exit_failed", "not_reaped", "elapsed_over_limit",
    "missing_output", "wrong_guard", "source_changed"])
def test_first_failed_build_preserves_observed_prefix_and_stops(
        recorded_build, tmp_path, fault):
    case = recorded_build
    arguments = scripted_arguments(case, tmp_path)
    backend = ScriptedCompiler(case.helper, fault=fault)
    record = builder.capture_startup_build(**arguments, backend=backend)
    assert len(backend.calls) == 1
    assert record["status"] == "incomplete" and record["failure"] is not None
    assert not (arguments["output_directory"] / "build-2").exists()
    assert (arguments["output_directory"] / "build.json").read_bytes() == checker.canonical(record)
    assert len(record["builds"]) == (0 if fault == "spawn_failure" else 1)
    if record["builds"]:
        assert bytes.fromhex(record["builds"][0]["stdout_hex"]) == b"authored stdout\n"
        assert bytes.fromhex(record["builds"][0]["stderr_hex"]) == b"authored stderr\n"
    report = check_record(case, record)
    assert report["status"] == "preserved_incomplete_startup_build"
    assert report["recorded_build_accepted"] is False
    assert report["build_record_verified"] is False
    assert_no_native_authority(report)


def test_two_valid_but_unequal_outputs_do_not_complete(recorded_build, tmp_path):
    case = recorded_build
    alternate = case.helper + b"\0"
    checker.verify_helper_elf(alternate, expected_helper_sha256=sha256(alternate))
    arguments = scripted_arguments(case, tmp_path)
    backend = ScriptedCompiler(case.helper, fault="different_second_output")
    record = builder.capture_startup_build(**arguments, backend=backend)
    assert len(backend.calls) == 2 and record["status"] == "incomplete"
    assert record["builds"][0]["helper_hex"] != record["builds"][1]["helper_hex"]
    assert check_record(case, record)["recorded_build_accepted"] is False


@pytest.mark.parametrize("fault", ["compiler_digest", "policy_digest", "acknowledgement", "compiler_symlink"])
def test_invalid_admission_fails_before_backend_invocation_or_output_creation(
        recorded_build, tmp_path, fault):
    case = recorded_build
    arguments = scripted_arguments(case, tmp_path)
    backend = ScriptedCompiler(case.helper)
    if fault == "compiler_digest":
        arguments["expected_compiler_sha256"] = "0" * 64
    elif fault == "policy_digest":
        arguments["accepted_policy_sha256"] = "0" * 64
    elif fault == "acknowledgement":
        arguments["acknowledgement"] = "RUN_CONTAINMENT_STARTUP"
    else:
        alias = tmp_path / "compiler-alias"
        alias.symlink_to(arguments["compiler_path"])
        arguments["compiler_path"] = alias
    with pytest.raises((ValueError, OSError)):
        builder.capture_startup_build(**arguments, backend=backend)
    assert backend.calls == []
    assert not arguments["output_directory"].exists()


def test_policy_staging_failure_preserves_an_incomplete_record_before_compiler_call(
        recorded_build, tmp_path, monkeypatch):
    case = recorded_build
    arguments = scripted_arguments(case, tmp_path)
    backend = ScriptedCompiler(case.helper)
    original_write = builder._OwnedDirectory.write

    def fail_policy_write(self, name, raw):
        if name == "policy.json":
            raise OSError("authored policy staging failure")
        return original_write(self, name, raw)

    monkeypatch.setattr(builder._OwnedDirectory, "write", fail_policy_write)
    record = builder.capture_startup_build(**arguments, backend=backend)
    assert backend.calls == []
    assert record["status"] == "incomplete" and record["failure"] is not None
    assert (arguments["output_directory"] / "build.json").read_bytes() == checker.canonical(record)
    assert check_record(case, record)["recorded_build_accepted"] is False


@pytest.mark.parametrize("encoding", ["duplicate_key", "pretty_printed", "trailing_newline"])
def test_rehashed_noncanonical_or_duplicate_key_record_is_rejected(recorded_build, encoding):
    case = recorded_build
    if encoding == "duplicate_key":
        raw = b'{"status":"completed",' + checker.canonical(case.record)[1:]
    elif encoding == "pretty_printed":
        raw = json.dumps(case.record, indent=2).encode()
    else:
        raw = checker.canonical(case.record) + b"\n"
    with pytest.raises(ValueError):
        check_record(case, raw=raw)


@pytest.mark.parametrize("mutation", ["one_build", "repeated_build", "unequal_output", "guard_bytes",
    "source_before", "source_after", "compiler_after", "sources_after", "argv", "environment",
    "unreaped", "nonzero_exit", "zero_elapsed", "authority", "unknown_field", "boolean_pid"])
def test_rehashed_completed_record_rejects_broken_evidence_invariants(recorded_build, mutation):
    case = recorded_build
    record = copy.deepcopy(case.record)
    row = record["builds"][0]
    if mutation == "one_build":
        record["builds"].pop()
    elif mutation == "repeated_build":
        record["builds"][1] = copy.deepcopy(row)
    elif mutation == "unequal_output":
        record["builds"][1]["helper_hex"] = (case.helper + b"\0").hex()
    elif mutation == "guard_bytes":
        for build in record["builds"]:
            build["helper_hex"] = tampered_guard(case.helper).hex()
    elif mutation == "source_before":
        record["source_hex"] = (case.sources[checker.HELPER_PATH] + b"\n").hex()
    elif mutation == "source_after":
        row["source_after_hex"] = "00"
    elif mutation == "compiler_after":
        record["compiler_after"]["sha256"] = "0" * 64
    elif mutation == "sources_after":
        record["sources_after"] = []
    elif mutation == "argv":
        row["argv"].insert(1, "-DUNREVIEWED=1")
    elif mutation == "environment":
        row["environment"]["LD_PRELOAD"] = "/unselected.so"
    elif mutation == "unreaped":
        row["process"]["reaped"] = False
    elif mutation == "nonzero_exit":
        row["process"]["exit_code"] = 1
    elif mutation == "zero_elapsed":
        row["process"]["elapsed_ns"] = 0
    elif mutation == "authority":
        record["boundary"]["authority_effect"] = "release"
    elif mutation == "unknown_field":
        record["unselected_runtime"] = True
    elif mutation == "boolean_pid":
        row["process"]["pid"] = True
    with pytest.raises(ValueError):
        check_record(case, record)


def test_rehashed_frozen_helper_source_cannot_define_a_new_build(recorded_build):
    case = recorded_build
    sources = dict(case.sources)
    sources[checker.HELPER_PATH] += b"\n/* unselected change */\n"
    with pytest.raises(ValueError):
        checker.verify_sources(inputs=sources)


@pytest.mark.parametrize("mutation", ["flags", "environment", "source_pin", "one_build",
    "retries", "scripted_acceptance", "execution_authority", "unknown_field"])
def test_rehashed_policy_cannot_relax_the_selected_recipe_or_acceptance(recorded_build, mutation):
    policy = json.loads(recorded_build.policy)
    if mutation == "flags":
        policy["recipe"]["flags"].append("-DUNREVIEWED=1")
    elif mutation == "environment":
        policy["recipe"]["environment"]["LD_PRELOAD"] = "/unselected.so"
    elif mutation == "source_pin":
        policy["helper_source"]["sha256"] = "0" * 64
    elif mutation == "one_build":
        policy["recipe"]["build_ids"].pop()
    elif mutation == "retries":
        policy["limits"]["retries"] = 1
    elif mutation == "scripted_acceptance":
        policy["acceptance"]["scripted_build_accepted_as_recorded"] = True
    elif mutation == "execution_authority":
        policy["boundary"]["execution_authorized"] = True
    elif mutation == "unknown_field":
        policy["new_native_host"] = "unselected"
    raw = checker.canonical(policy)
    with pytest.raises(ValueError):
        checker.verify_policy(policy_bytes=raw, accepted_policy_sha256=sha256(raw))


@pytest.mark.parametrize("kind", ["duplicate_key", "noncanonical"])
def test_policy_encoding_is_checked_even_with_matching_external_digest(recorded_build, kind):
    if kind == "duplicate_key":
        raw = b'{"profile":' + json.dumps(checker.PROFILE).encode() + b"," + recorded_build.policy[1:]
    else:
        raw = json.dumps(json.loads(recorded_build.policy), indent=2).encode()
    with pytest.raises(ValueError):
        checker.verify_policy(policy_bytes=raw, accepted_policy_sha256=sha256(raw))


@pytest.mark.parametrize("member", ["policy.json", "compiler.elf", "build-1/helper.c", "build-2/helper.elf"])
@pytest.mark.parametrize("mutation", ["missing", "changed", "symlink"])
def test_preservation_rejects_missing_changed_or_replaced_raw_members(
        recorded_build, tmp_path, member, mutation):
    case = recorded_build
    output = tmp_path / "capture"
    shutil.copytree(case.output, output)
    target = output / member
    if mutation == "missing":
        target.unlink()
    elif mutation == "changed":
        target.write_bytes(target.read_bytes() + b"\0")
    else:
        raw = target.read_bytes()
        target.unlink()
        other = tmp_path / "same-bytes-outside-capture"
        other.write_bytes(raw)
        target.symlink_to(other)
    with pytest.raises((OSError, ValueError)):
        check_preservation(case, output)


def test_preservation_rejects_source_and_elf_swapped_between_member_names(recorded_build, tmp_path):
    case = recorded_build
    output = tmp_path / "capture"
    shutil.copytree(case.output, output)
    source = output / "build-1/helper.c"
    helper = output / "build-1/helper.elf"
    source_raw, helper_raw = source.read_bytes(), helper.read_bytes()
    source.write_bytes(helper_raw)
    helper.write_bytes(source_raw)
    with pytest.raises(ValueError):
        check_preservation(case, output)


@pytest.mark.parametrize("member", ["unselected.json", "build-1/unselected.so"])
def test_preservation_rejects_unselected_extra_members(recorded_build, tmp_path, member):
    case = recorded_build
    output = tmp_path / "capture"
    shutil.copytree(case.output, output)
    (output / member).write_bytes(b"not selected\n")
    with pytest.raises(ValueError):
        check_preservation(case, output)


def workflow_document():
    # BaseLoader leaves the GitHub "on" key intact instead of YAML 1.1 bools.
    return yaml.load((ROOT / checker.WORKFLOW_PATH).read_text(), Loader=yaml.BaseLoader)


def test_workflow_is_manual_and_preserves_a_failed_prefix_with_read_only_permissions():
    document = workflow_document()
    assert set(document["on"]) == {"workflow_dispatch"}
    inputs = document["on"]["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"expected_source_commit", "expected_compiler_sha256",
                           "accepted_policy_sha256", "acknowledgement"}
    assert all(value["required"] == "true" and value["type"] == "string"
               for value in inputs.values())
    assert document["permissions"] == {"contents": "read"}
    assert document["concurrency"]["cancel-in-progress"] == "false"
    job = document["jobs"]["build"]
    assert job["permissions"] == {"contents": "read"}
    assert job["env"]["PULSE_COMPILER"] == "/usr/bin/x86_64-linux-gnu-gcc-13"
    steps = job["steps"]
    uses = [step for step in steps if "uses" in step]
    assert {step["uses"].split("@", 1)[0] for step in uses} == {
        "actions/checkout", "actions/setup-python", "actions/upload-artifact"}
    assert all(len(step["uses"].split("@", 1)[1]) == 40 for step in uses)
    uploads = [step for step in uses if step["uses"].startswith("actions/upload-artifact@")]
    assert len(uploads) == 1
    upload = uploads[0]
    assert "always()" in upload["if"] and "steps.prefix.outputs.root_created" in upload["if"]
    assert upload["with"]["overwrite"] == "false"
    assert upload["with"]["if-no-files-found"] == "error"
    compile_steps = [step for step in steps if step.get("id") == "compile"]
    assert len(compile_steps) == 1
    assert compile_steps[0]["run"].count("tools/build_required_gate_idempotence_containment_startup_v0.py") == 1
    verification = next(step for step in steps if step.get("id") == "verify")
    assert "always()" in verification["if"]
    assert verification["run"].count("tools/check_required_gate_idempotence_containment_startup_build_v0.py") == 2
    ci = yaml.load((ROOT / ".github/workflows/b3_synthetic_snapshot_idempotence_v0.yml").read_text(),
                   Loader=yaml.BaseLoader)
    ci_runs = [step.get("run", "") for ci_job in ci["jobs"].values() for step in ci_job.get("steps", [])]
    assert any("tests/test_required_gate_idempotence_containment_startup_build_v0.py" in run
               for run in ci_runs)


@pytest.mark.parametrize("fault", [None, "actor", "triggering_actor", "ref", "attempt",
    "source_sha", "workflow_sha", "compiler_digest", "policy_digest", "acknowledgement"])
def test_workflow_admission_gates_execute_before_the_diagnostic_prefix(tmp_path, fault):
    document = workflow_document()
    steps = document["jobs"]["build"]["steps"]
    prefix = next(step["run"] for step in steps if step.get("id") == "prefix")
    source = "1" * 40
    output = tmp_path / "step-output"
    environment = {
        **os.environ,
        "GITHUB_REPOSITORY": "HKati/pulse-release-gates-0.1",
        "GITHUB_REPOSITORY_ID": "1061766508", "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REF": "refs/heads/main", "GITHUB_ACTOR": "HKati",
        "GITHUB_TRIGGERING_ACTOR": "HKati", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_RUN_ID": "123456", "GITHUB_SHA": source, "GITHUB_WORKFLOW_SHA": source,
        "GITHUB_WORKFLOW_REF": "HKati/pulse-release-gates-0.1/" + checker.WORKFLOW_PATH + "@refs/heads/main",
        "EXPECTED_SOURCE_COMMIT": source, "EXPECTED_COMPILER_SHA256": "2" * 64,
        "ACCEPTED_POLICY_SHA256": "3" * 64,
        "PULSE_BUILD_ACKNOWLEDGEMENT": checker.BUILD_ACK,
        "PULSE_COMPILER": document["jobs"]["build"]["env"]["PULSE_COMPILER"],
        "RUNNER_TEMP": str(tmp_path), "GITHUB_OUTPUT": str(output),
    }
    changes = {"actor": ("GITHUB_ACTOR", "different-user"),
               "triggering_actor": ("GITHUB_TRIGGERING_ACTOR", "different-user"),
               "ref": ("GITHUB_REF", "refs/heads/unreviewed"),
               "attempt": ("GITHUB_RUN_ATTEMPT", "2"),
               "source_sha": ("GITHUB_SHA", "4" * 40),
               "workflow_sha": ("GITHUB_WORKFLOW_SHA", "4" * 40),
               "compiler_digest": ("EXPECTED_COMPILER_SHA256", "not-a-sha256"),
               "policy_digest": ("ACCEPTED_POLICY_SHA256", "not-a-sha256"),
               "acknowledgement": ("PULSE_BUILD_ACKNOWLEDGEMENT", "RUN_HELPER")}
    if fault is not None:
        name, value = changes[fault]
        environment[name] = value
    result = subprocess.run(["bash", "-c", prefix], env=environment,
                            capture_output=True, timeout=5, check=False)
    expected_root = tmp_path / "required-gate-containment-startup-build-123456-1"
    if fault is None:
        assert result.returncode == 0, result.stderr
        assert (expected_root / "workflow-start.json").is_file()
        assert output.read_text() == "root_created=true\n"
    else:
        assert result.returncode != 0
        assert not expected_root.exists()
        assert not output.exists()
