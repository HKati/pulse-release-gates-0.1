"""Offline request/attempt v1 regression; every injected execution is scripted."""
from __future__ import annotations

import copy
import ctypes
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

from jsonschema import Draft202012Validator
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_required_gate_idempotence_containment_task_guard_attempt_v1 as checker
import run_required_gate_idempotence_containment_task_guard_attempt_v1 as adapter
from test_required_gate_idempotence_containment_task_guard_selection_v1 import (
    original_build, selected, prohibit_native, pure_decode_cache, selection_arguments)
from test_required_gate_idempotence_containment_task_guard_qualification_v1 import completed_record


@pytest.fixture(scope="module")
def qualification(original_build):
    # The producer runs only the explicit authored backend; the probe is read
    # from the preserved archive and is never executed or compiled.
    def forbidden(*_args, **_kwargs):
        pytest.fail("module-scoped qualification fixture attempted native execution")
    # Module fixtures run before function-scoped autouse guards. Protect this
    # explicit scripted setup independently as well as every test body.
    with pytest.MonkeyPatch.context() as patch:
        for owner, name in ((subprocess, "run"), (subprocess, "Popen"),
                            (os, "fork"), (os, "execve"), (ctypes, "CDLL"),
                            (socket, "socket"), (adapter.qualifier, "NativeBackend")):
            patch.setattr(owner, name, forbidden)
        return completed_record(original_build["probe_bytes"])


def arguments(original, value, output, **overrides):
    data = {**selection_arguments(original, value), "output": output,
        "acknowledgement": adapter.ACKNOWLEDGEMENT, "backend": object(),
        "environment_reader": lambda: copy.deepcopy(value["environment"]),
        "request_id": "c" * 32}
    data.update(overrides)
    return data


def bundle_report(original, value, output):
    return checker.verify_bundle(output,
        expected_attempt_sha256=checker.binding((output / "attempt.json").read_bytes())["sha256"],
        expected_request_sha256=checker.binding((output / "request.json").read_bytes())["sha256"],
        expected_selection_sha256=checker.binding(checker.canonical(value))["sha256"],
        expected_build_record_sha256=checker.binding(original["build_record_bytes"])["sha256"],
        expected_probe_sha256=checker.binding(original["probe_bytes"])["sha256"],
        accepted_policy_sha256=checker.binding(original["policy_bytes"])["sha256"])


def request(original, value, mode="scripted"):
    return checker.derive_request(**selection_arguments(original, value),
        request_id="c" * 32, execution_mode=mode)


def verify_request(original, value, candidate):
    encoded = checker.canonical(candidate)
    return checker.verify_request(**selection_arguments(original, value),
        request_bytes=encoded, expected_request_sha256=checker.binding(encoded)["sha256"])


def validator():
    return Draft202012Validator(json.loads((ROOT / checker.SCHEMA_PATH).read_bytes()))


def test_v1_adapter_imports_v1_chain_and_keeps_old_sources_pinned():
    assert adapter.checker is checker
    assert adapter.selection.PROFILE.endswith("_v1")
    assert adapter.qualifier.checker is checker.raw
    assert checker.raw.PROFILE.endswith("_v1")
    assert checker.SOURCE_PATHS == adapter.selection.SOURCE_PATHS
    assert len(checker.SOURCE_PATHS) == 26
    assert checker.LIMITS["attempts"] == 1 and checker.LIMITS["retries"] == 0
    assert checker.FROZEN_SOURCES == adapter.selection.FROZEN_SOURCES


def test_v1_request_roundtrip_and_schema(original_build, selected):
    candidate = request(original_build, selected)
    assert verify_request(original_build, selected, candidate) == candidate
    assert candidate["record_type"] == checker.REQUEST_TYPE
    assert candidate["sources"] == checker.source_inventory()
    validator().validate(candidate)


@pytest.mark.parametrize("field,value", [
    ("record_type", "required_gate_idempotence_containment_task_guard_request_v0"),
    ("profile", "linux_x86_64_containment_task_guard_attempt_v0"),
])
def test_old_request_identity_cannot_enter_new_adapter(original_build, selected, field, value):
    candidate = request(original_build, selected)
    candidate[field] = value
    with pytest.raises(checker.AttemptError, match="request_type"):
        verify_request(original_build, selected, candidate)
    assert not validator().is_valid(candidate)


def test_rehashed_request_cannot_omit_new_observer_sources(original_build, selected):
    candidate = request(original_build, selected)
    candidate["sources"] = [row for row in candidate["sources"]
                            if row["path"] in checker.FROZEN_SOURCES]
    with pytest.raises(checker.AttemptError, match="source_inventory_extent"):
        verify_request(original_build, selected, candidate)


def test_scripted_selection_cannot_authorize_native_request(original_build, selected):
    candidate = request(original_build, selected, "native")
    with pytest.raises(checker.AttemptError, match="native_selection_origin"):
        verify_request(original_build, selected, candidate)


def test_complete_scripted_v1_attempt_reconstructs_without_native_claim(original_build, selected,
                                                                       qualification, tmp_path, monkeypatch):
    calls = []
    def scripted(**_arguments):
        calls.append(True)
        return copy.deepcopy(qualification)
    monkeypatch.setattr(adapter.qualifier, "qualify", scripted)
    output = tmp_path / "attempt"
    result = adapter.attempt(**arguments(original_build, selected, output))
    assert calls == [True] and result["status"] == "completed", result
    assert result["invocation_count"] == 1 and result["execution_mode"] == "scripted"
    report = bundle_report(original_build, selected, output)
    assert report["selected_attempt_verified"] is True
    assert report["native_selected_guard_attempt_verified"] is False
    assert report["status"] == "accepted_scripted_selected_guard_attempt"
    assert report["qualification_report"]["profile"] == checker.raw.PROFILE
    assert report["qualification_report"]["case_count"] == 21
    assert report["b2_complete"] is False and report["authority_effect"] == "none"
    assert report["metric_pass"] is None
    for value in (result, report, json.loads((output / "request.json").read_bytes())):
        validator().validate(value)


def test_failed_backend_is_called_once_and_failure_remains_incomplete(original_build, selected,
                                                                      tmp_path, monkeypatch):
    calls = []
    def fail(**_arguments):
        calls.append(True)
        raise RuntimeError("authored backend failure")
    monkeypatch.setattr(adapter.qualifier, "qualify", fail)
    output = tmp_path / "attempt"
    result = adapter.attempt(**arguments(original_build, selected, output))
    assert calls == [True] and result["status"] == "incomplete"
    assert result["invocation_count"] == 1 and result["qualification"] is None
    report = bundle_report(original_build, selected, output)
    assert report["status"] == "preserved_incomplete_selected_guard_attempt"
    assert report["selected_attempt_verified"] is False
    validator().validate(result)
    validator().validate(report)


def test_context_drift_stops_before_qualifier(original_build, selected, tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(adapter.qualifier, "qualify", lambda **_args: calls.append(True))
    environment = copy.deepcopy(selected["environment"])
    environment["uname"]["release"] = "changed-scripted-context"
    output = tmp_path / "attempt"
    result = adapter.attempt(**arguments(original_build, selected, output,
        environment_reader=lambda: environment))
    assert calls == [] and result["invocation_count"] == 0
    assert result["failure"] == "containment_guard_attempt_context_mismatch"
    assert result["status"] == "incomplete"
    report = bundle_report(original_build, selected, output)
    assert report["selected_attempt_verified"] is False


def test_old_qualification_record_cannot_complete_v1_attempt(original_build, selected,
                                                            qualification, tmp_path, monkeypatch):
    old = copy.deepcopy(qualification)
    old["record_type"] = "required_gate_idempotence_containment_task_guard_qualification_v0"
    old["profile"] = "linux_x86_64_containment_task_guard_probe_qualification_v0"
    calls = []
    def scripted(**_arguments):
        calls.append(True)
        return copy.deepcopy(old)
    monkeypatch.setattr(adapter.qualifier, "qualify", scripted)
    output = tmp_path / "attempt"
    result = adapter.attempt(**arguments(original_build, selected, output))
    assert calls == [True] and result["status"] == "incomplete"
    assert result["qualification_verification"] == "rejected"
    report = bundle_report(original_build, selected, output)
    assert report["selected_attempt_verified"] is False
    assert report["qualification_verification"] == "rejected"


def test_rehashed_old_attempt_identity_stays_rejected(original_build, selected, tmp_path, monkeypatch):
    monkeypatch.setattr(adapter.qualifier, "qualify",
                        lambda **_args: (_ for _ in ()).throw(RuntimeError("authored failure")))
    output = tmp_path / "attempt"
    result = adapter.attempt(**arguments(original_build, selected, output))
    result["record_type"] = "required_gate_idempotence_containment_task_guard_attempt_v0"
    result["profile"] = "linux_x86_64_containment_task_guard_attempt_v0"
    old = checker.canonical(result)
    with pytest.raises(checker.AttemptError, match="attempt_type"):
        checker.verify_attempt(**selection_arguments(original_build, selected),
            attempt_bytes=old, expected_attempt_sha256=checker.binding(old)["sha256"],
            request_bytes=(output / "request.json").read_bytes(),
            expected_request_sha256=checker.binding((output / "request.json").read_bytes())["sha256"])
    assert not validator().is_valid(result)
