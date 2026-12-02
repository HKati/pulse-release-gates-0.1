"""Original input admission regressions; no compiler/probe/native execution."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))
import prepare_required_gate_idempotence_containment_task_guard_acquisition_v0 as inputs

SOURCE = "95ecf35fe9285505a1ab392e5ab98107903318c6"


@pytest.fixture(scope="module")
def original():
    # This is the preserved original data, never an executable test fixture.
    return (ROOT / inputs.ARCHIVE_SOURCE).read_bytes()


@pytest.fixture(scope="module")
def original_members(original):
    return inputs.verify_original_packet(original)


def test_original_recorded_packet_has_exact_member_and_byte_bindings(original, original_members):
    assert len(original) == 18432062
    assert len(original_members) == 35
    assert original_members["build/build-1/probe.elf"] == original_members["build/build-2/probe.elf"]
    assert original_members["reports/build-report-1.json"] == original_members["reports/build-report-2.json"]
    assert json.loads(original_members["reports/build-packet.json"])["native_qualification_performed"] is False


@pytest.mark.parametrize("mutate", [lambda b: b[:-1], lambda b: b + b"x",
    lambda b: b[:1000] + bytes([b[1000] ^ 1]) + b[1001:]])
def test_changed_original_archive_rejected_before_member_use(original, mutate):
    with pytest.raises(inputs.AdmissionError, match="original_archive_binding"):
        inputs.verify_original_packet(mutate(original))


@pytest.mark.parametrize("field,value", [
    ("source_commit", "a" * 40), ("build_run_id", "46632758373"),
    ("build_run_attempt", True), ("build_source_commit", "b" * 40),
    ("checker_exit_codes", [False, 0]), ("checker_reports_byte_identical", False),
    ("status", "accepted_native_selected_guard_attempt"), ("b2_complete", True),
    ("metric_pass", True), ("authority_effect", "release"),
    ("prerequisite_inventory", []), ("probe_sha256", "0" * 64),
])
def test_admission_cannot_promote_or_retarget_selected_inputs(field, value):
    record = inputs.admission_value(SOURCE)
    record[field] = value
    with pytest.raises(inputs.AdmissionError, match="admission_record"):
        inputs.verify_admission(record, SOURCE)


def test_admission_rejects_unknown_assertion():
    record = inputs.admission_value(SOURCE)
    record["owner_approved"] = True
    with pytest.raises(inputs.AdmissionError):
        inputs.verify_admission(record, SOURCE)


def test_admission_exact_values_are_data_relationships_only():
    record = inputs.admission_value(SOURCE)
    inputs.verify_admission(record, SOURCE)
    assert len(record["prerequisite_inventory"]) == 14
    assert record["b2_complete"] is False and record["metric_pass"] is None
    assert record["authority_effect"] == "none"


def test_existing_checker_is_required_even_for_original_accepted_report(monkeypatch, original_members):
    calls = []

    def missing_prerequisite(**kwargs):
        calls.append(kwargs)
        raise inputs.selection.SelectionError("prerequisite_contract")

    monkeypatch.setattr(inputs.selection, "verify_build_record", missing_prerequisite)
    with pytest.raises(inputs.selection.SelectionError):
        inputs.verify_fresh_build_report(original_members["reports/build-report-1.json"],
            original_members["build/build.json"], original_members["build/policy.json"])
    assert len(calls) == 1


@pytest.mark.parametrize("fault", ["record", "policy", "report", "scripted", "incomplete"])
def test_fresh_report_cannot_be_substituted_or_promoted(monkeypatch, original_members, fault):
    report_bytes = original_members["reports/build-report-1.json"]
    report = json.loads(report_bytes)
    record = original_members["build/build.json"]
    policy = original_members["build/policy.json"]
    if fault == "record":
        record += b"\n"
    elif fault == "policy":
        policy += b"\n"
    elif fault == "report":
        report_bytes += b"\n"
    elif fault == "scripted":
        report["status"] = "accepted_scripted_probe_build"
        report["recorded_compile_only"] = False
    else:
        report["build_record_verified"] = False
    monkeypatch.setattr(inputs.selection, "verify_build_record", lambda **kwargs: report)
    with pytest.raises(inputs.AdmissionError):
        inputs.verify_fresh_build_report(report_bytes, record, policy)


def test_zip_structure_still_checked_if_a_new_digest_is_selected_for_review(monkeypatch, original):
    altered = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(original)) as src, zipfile.ZipFile(altered, "w") as dst:
        for item in src.infolist():
            if item.filename != "build/build-2/probe.elf":
                dst.writestr(item, src.read(item))
    data = altered.getvalue()
    monkeypatch.setattr(inputs, "ARCHIVE_SIZE", len(data))
    monkeypatch.setattr(inputs, "ARCHIVE_SHA256", hashlib.sha256(data).hexdigest())
    with pytest.raises(inputs.AdmissionError, match="original_archive_members"):
        inputs.verify_original_packet(data)


def prepare_scripted_admission(monkeypatch, tmp_path, original, original_members):
    repo = tmp_path / "repo"
    repo.mkdir()
    target = repo / inputs.ARCHIVE_SOURCE
    target.parent.mkdir(parents=True)
    target.write_bytes(original)
    monkeypatch.setattr(inputs, "ROOT", repo)
    # Explicit scripted boundary: these tests exercise orchestration, not the
    # large historical prerequisite parser or physical compiler execution.
    monkeypatch.setattr(inputs.prior, "INPUT_BINDINGS", {})
    accepted = json.loads(original_members["reports/build-report-1.json"])
    monkeypatch.setattr(inputs.selection, "verify_build_record", lambda **kwargs: accepted)
    calls = []

    def checker(command, log_path, **kwargs):
        calls.append(command)
        out = Path(command[command.index("--out") + 1])
        out.write_bytes(original_members["reports/build-report-1.json"])
        out.chmod(0o600)
        log_path.write_bytes(b"scripted_data_only_checker\n")
        return 0

    monkeypatch.setattr(inputs, "_run_checker", checker)
    return repo, tmp_path / "packet", calls, checker


def test_scripted_complete_admission_runs_two_checkers_and_publishes_last(
        monkeypatch, tmp_path, original, original_members):
    _repo, packet, calls, _checker = prepare_scripted_admission(
        monkeypatch, tmp_path, original, original_members)
    admission = inputs.admit(packet=packet, expected_source_commit=SOURCE)
    assert len(calls) == 2
    assert all(c[1:3] == ["-I", "-B"] and c[4] == "build" for c in calls)
    assert all("run_required_gate_idempotence_containment_task_guard_attempt" not in " ".join(c)
               for c in calls)
    assert (packet / "review/prerequisite-admission.json").read_bytes() == inputs.selection.canonical(admission)
    assert (packet / inputs.ARCHIVE_MEMBER).read_bytes() == original


@pytest.mark.parametrize("fault", ["nonzero_first", "nonzero_second", "report_disagreement", "missing_prerequisite"])
def test_failed_admission_preserves_original_prefix_and_never_issues_receipt(
        monkeypatch, tmp_path, original, original_members, fault):
    repo, packet, calls, good = prepare_scripted_admission(
        monkeypatch, tmp_path, original, original_members)
    if fault == "missing_prerequisite":
        monkeypatch.setattr(inputs.prior, "INPUT_BINDINGS", {
            "absent.zip": {"size_bytes": 1, "sha256": hashlib.sha256(b"a").hexdigest()}})
    else:
        def faulty(command, log_path, **kwargs):
            result = good(command, log_path, **kwargs)
            if fault == "nonzero_first" and len(calls) == 1:
                return 1
            if fault == "nonzero_second" and len(calls) == 2:
                return 1
            if fault == "report_disagreement" and len(calls) == 2:
                Path(command[command.index("--out") + 1]).write_bytes(b"{}\n")
            return result
        monkeypatch.setattr(inputs, "_run_checker", faulty)
    with pytest.raises((inputs.AdmissionError, OSError)):
        inputs.admit(packet=packet, expected_source_commit=SOURCE)
    assert not (packet / "review/prerequisite-admission.json").exists()
    assert (packet / inputs.ARCHIVE_MEMBER).read_bytes() == original
    if fault == "missing_prerequisite":
        assert calls == []
    else:
        assert len(calls) == 2


def test_repeated_admission_cannot_overwrite_packet(monkeypatch, tmp_path, original, original_members):
    _repo, packet, _calls, _checker = prepare_scripted_admission(
        monkeypatch, tmp_path, original, original_members)
    inputs.admit(packet=packet, expected_source_commit=SOURCE)
    before = (packet / "review/prerequisite-admission.json").read_bytes()
    with pytest.raises(FileExistsError):
        inputs.admit(packet=packet, expected_source_commit=SOURCE)
    assert (packet / "review/prerequisite-admission.json").read_bytes() == before


def test_data_only_checker_subprocess_does_not_inherit_credentials(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_TOKEN", "scripted-secret-must-not-be-inherited")
    monkeypatch.setenv("ACTIONS_RUNTIME_TOKEN", "scripted-secret-must-not-be-inherited")
    log = tmp_path / "env.log"
    command = [sys.executable, "-I", "-B", "-c",
               "import os; assert 'GITHUB_TOKEN' not in os.environ; "
               "assert 'ACTIONS_RUNTIME_TOKEN' not in os.environ; print('minimal_environment')"]
    assert inputs._run_checker(command, log, timeout=5) == 0
    assert log.read_bytes() == b"minimal_environment\n"


def test_data_only_checker_output_is_bounded(tmp_path):
    log = tmp_path / "large.log"
    command = [sys.executable, "-I", "-B", "-c", "print('x' * 200000)"]
    with pytest.raises(inputs.AdmissionError, match="checker_output_limit"):
        inputs._run_checker(command, log, timeout=5)
    assert log.stat().st_size <= inputs.LOG_BYTES


def test_symlink_packet_path_rejected(monkeypatch, tmp_path, original, original_members):
    _repo, packet, _calls, _checker = prepare_scripted_admission(
        monkeypatch, tmp_path, original, original_members)
    real = tmp_path / "real"
    real.mkdir(mode=0o700)
    packet.symlink_to(real, target_is_directory=True)
    with pytest.raises(OSError):
        inputs.admit(packet=packet, expected_source_commit=SOURCE)
    assert list(real.iterdir()) == []
