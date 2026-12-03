"""Offline v1 selection admission: keep original v0 evidence byte-for-byte."""
from __future__ import annotations

import copy
import ctypes
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import zipfile
from types import SimpleNamespace

from jsonschema import Draft202012Validator
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_required_gate_idempotence_containment_task_guard_selection_v1 as checker
import prepare_required_gate_idempotence_containment_task_guard_selection_v1 as preparer
import qualify_required_gate_idempotence_containment_task_guard_v1 as qualifier
from test_required_gate_idempotence_containment_task_guard_qualification_v1 import helpers


@pytest.fixture(scope="module")
def pure_decode_cache():
    # Cache only successful pure decoding of exact bytes. Every source read,
    # digest check, source/contract relationship and report is reconstructed.
    # The existing helper keys exact bytes, all bounds and selection types,
    # and returns fresh containers; no verification verdict is cached.
    authored = helpers()
    guard = authored.module("check_required_gate_idempotence_containment_task_guard_v0",
        "tools/check_required_gate_idempotence_containment_task_guard_v0.py")
    cache = authored._ContainmentGuardSelectionParseCache(
        guard.prior._fields, guard._PRIOR_VERIFY_GLOBALS["_tar_members"])
    try:
        yield SimpleNamespace(cache=cache, plan=guard.prior, guard=guard)
    finally:
        cache.clear()


@pytest.fixture(autouse=True)
def prohibit_native(monkeypatch, pure_decode_cache):
    def forbidden(*_args, **_kwargs):
        pytest.fail("selection/attempt v1 offline regression tried native execution or networking")
    for owner, name in ((subprocess, "run"), (subprocess, "Popen"),
                        (os, "fork"), (os, "execve"), (ctypes, "CDLL"),
                        (socket, "socket"), (qualifier, "NativeBackend")):
        monkeypatch.setattr(owner, name, forbidden)
    with helpers()._containment_guard_selection_cached_parsers(pure_decode_cache):
        yield


@pytest.fixture(scope="module")
def original_build():
    path = ROOT / checker.HISTORICAL_BUILD["archive"]["path"]
    raw = path.read_bytes()
    assert checker.binding(raw) == {
        key: checker.HISTORICAL_BUILD["archive"][key]
        for key in ("size_bytes", "sha256")}
    with zipfile.ZipFile(path) as archive:
        return {
            "build_record_bytes": archive.read("build/build.json"),
            "probe_bytes": archive.read("build/build-1/probe.elf"),
            "policy_bytes": archive.read("build/policy.json"),
            "original_report_1": archive.read("reports/build-report-1.json"),
            "original_report_2": archive.read("reports/build-report-2.json"),
        }


def build_arguments(original):
    return {
        "build_record_bytes": original["build_record_bytes"],
        "expected_build_record_sha256": checker.binding(original["build_record_bytes"])["sha256"],
        "probe_bytes": original["probe_bytes"],
        "expected_probe_sha256": checker.binding(original["probe_bytes"])["sha256"],
        "policy_bytes": original["policy_bytes"],
        "accepted_policy_sha256": checker.binding(original["policy_bytes"])["sha256"],
    }


@pytest.fixture(scope="module")
def selected(original_build):
    environment = helpers()._containment_guard_qualification_environment()
    value = checker.derive_selection(**build_arguments(original_build),
        environment=environment, environment_origin="scripted_context", selection_id="b" * 32)
    return value


def selection_arguments(original, value):
    data = checker.canonical(value)
    return {
        **build_arguments(original),
        "selection_bytes": data,
        "expected_selection_sha256": checker.binding(data)["sha256"],
    }


def validator():
    return Draft202012Validator(json.loads((ROOT / checker.SCHEMA_PATH).read_bytes()))


def test_original_build_and_report_remain_exactly_v0(original_build):
    arguments = build_arguments(original_build)
    report = checker.verify_build_record(
        record_bytes=arguments["build_record_bytes"],
        expected_record_sha256=arguments["expected_build_record_sha256"],
        policy_bytes=arguments["policy_bytes"],
        accepted_policy_sha256=arguments["accepted_policy_sha256"])
    assert checker.canonical(report) == original_build["original_report_1"] == original_build["original_report_2"]
    assert report["profile"] == checker.legacy.PROFILE
    assert report["sources"] == checker.HISTORICAL_BUILD["sources"]
    assert checker.binding(checker.canonical(report)) == checker.HISTORICAL_BUILD["verification_report"]
    assert all(not row["path"].endswith("_v1.py") for row in report["sources"])


def test_fresh_selection_separates_historical_build_and_observer(original_build, selected):
    report = checker.verify_selection(**selection_arguments(original_build, selected))
    assert selected["record_type"] == checker.SELECTION_TYPE
    assert selected["profile"] == checker.PROFILE
    assert selected["build_admission"]["profile"] == checker.legacy.PROFILE
    assert selected["build_admission"]["original_run"] == {
        "run_id": 46632758372, "run_attempt": 1,
        "source_commit": "623207c1eee4a8bd60bf54c9972787136e61dc4c"}
    assert selected["build_admission"]["verification_report"] == checker.HISTORICAL_BUILD["verification_report"]
    assert selected["build_admission"]["archive_verified_by_selection"] is False
    assert selected["build_admission"]["sources"] == checker.HISTORICAL_BUILD["sources"]
    assert selected["qualification"]["profile"] == checker.raw.PROFILE
    assert selected["qualification"]["sources"] == checker.raw.source_inventory()
    assert len(selected["sources"]) == 26 and len(selected["qualification"]["sources"]) == 14
    assert selected["evidence_origin"] == "scripted_selection"
    assert report["status"] == "accepted_scripted_guard_selection"
    assert report["build_admission"] == selected["build_admission"]
    for field in ("execution_authorized", "native_qualification_performed", "native_execution_ready", "b2_complete"):
        assert report[field] is False
    assert report["metric_pass"] is None and report["authority_effect"] == "none"
    validator().validate(selected)
    validator().validate(report)


def test_all_historical_sources_are_frozen_and_new_adapter_is_selected():
    inventory = checker.source_inventory()
    assert len(inventory) == len(set(checker.SOURCE_PATHS)) == 26
    assert tuple(sorted(checker.SOURCE_PATHS)) == checker.SOURCE_PATHS
    assert set(checker.FROZEN_SOURCES) == set(checker.legacy.SOURCE_PATHS)
    for path, (size, sha) in checker.FROZEN_SOURCES.items():
        data = (ROOT / path).read_bytes()
        assert len(data) == size and hashlib.sha256(data).hexdigest() == sha
    for path in (checker.raw.CHECKER_PATH, checker.raw.PRODUCER_PATH,
                 checker.ATTEMPT_CHECKER_PATH, checker.ADAPTER_PATH,
                 checker.PREPARE_PATH, checker.ADMISSION_POLICY_PATH):
        assert path in checker.SOURCE_PATHS
    assert (ROOT / checker.ADMISSION_POLICY_PATH).read_bytes() == checker.canonical(checker.ADMISSION_POLICY)


@pytest.mark.parametrize("path", [
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v0.py",
    "tools/qualify_required_gate_idempotence_containment_task_guard_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py",
    "docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json",
])
def test_changed_historical_source_is_not_accepted_under_rehashed_inventory(path):
    inputs = checker.source_bytes()
    inputs[path] += b"\n"
    with pytest.raises(checker.SelectionError, match="frozen_source_changed"):
        checker.source_inventory(inputs=inputs)


@pytest.mark.parametrize("path", [
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v1.py",
    "tools/qualify_required_gate_idempotence_containment_task_guard_v1.py",
    "tools/run_required_gate_idempotence_containment_task_guard_attempt_v1.py",
])
def test_changed_new_observer_snapshot_must_match_actual_source(path):
    inputs = checker.source_bytes()
    inputs[path] += b"\n"
    with pytest.raises(checker.SelectionError, match="source_snapshot_mismatch"):
        checker.verify_sources(inputs)


def test_changed_machine_admission_policy_is_rejected():
    inputs = checker.source_bytes()
    policy = copy.deepcopy(checker.ADMISSION_POLICY)
    policy["historical_build"]["run_id"] += 1
    inputs[checker.ADMISSION_POLICY_PATH] = checker.canonical(policy)
    with pytest.raises(checker.SelectionError, match="observer_admission_policy_changed"):
        checker.source_inventory(inputs=inputs)


def test_actual_v0_selection_does_not_become_a_v1_selection(original_build):
    archive_path = ROOT / (
        "docs/compute/required_gate_idempotence_containment_task_guard_acquisition_v1/"
        "preservation/acquisition_47079421949_1.zip")
    with zipfile.ZipFile(archive_path) as archive:
        old = json.loads(archive.read("review/selection.json"))
    with pytest.raises(checker.SelectionError, match="selection_shape"):
        checker.verify_selection(**selection_arguments(original_build, old))
    old["record_type"], old["profile"] = checker.SELECTION_TYPE, checker.PROFILE
    with pytest.raises(checker.SelectionError, match="selection_shape"):
        checker.verify_selection(**selection_arguments(original_build, old))
    assert not validator().is_valid(old)


@pytest.mark.parametrize("part", ["run", "source", "report", "observer_inventory"])
def test_rehashed_provenance_or_new_observer_substitution_is_rejected(original_build, selected, part):
    changed = copy.deepcopy(selected)
    if part == "run":
        changed["build_admission"]["original_run"]["run_id"] += 1
    elif part == "source":
        changed["build_admission"]["original_run"]["source_commit"] = "0" * 40
    elif part == "report":
        changed["build_admission"]["verification_report"]["sha256"] = "0" * 64
    else:
        changed["qualification"]["sources"][0]["sha256"] = "0" * 64
    with pytest.raises(checker.SelectionError, match="selection_relationship"):
        checker.verify_selection(**selection_arguments(original_build, changed))


def test_other_recorded_build_cannot_inherit_original_run_identity(original_build):
    report = json.loads(original_build["original_report_1"])
    changed = json.loads(original_build["build_record_bytes"])
    changed["attempt_id"] = "0" * 32
    raw = checker.canonical(changed)
    # A caller cannot attach the original approved report/run to rehashed bytes.
    report["record"] = checker.binding(raw)
    with pytest.raises(checker.SelectionError, match="historical_build_record"):
        checker._build_admission(report, raw, original_build["probe_bytes"], original_build["policy_bytes"])


def test_scripted_build_never_claims_original_hosted_run(original_build):
    changed = json.loads(original_build["build_record_bytes"])
    changed["evidence_origin"] = "scripted_build_backend"
    scripted = dict(original_build, build_record_bytes=checker.canonical(changed))
    value = checker.derive_selection(**build_arguments(scripted),
        environment=helpers()._containment_guard_qualification_environment(),
        environment_origin="scripted_context", selection_id="d" * 32)
    assert value["build_admission"]["mode"] == "scripted_build_reconstruction"
    assert value["build_admission"]["original_run"] is None
    assert value["build_admission"]["historical_archive_reference"] is None
    assert value["evidence_origin"] == "scripted_selection"
    validator().validate(value)


def test_preparer_samples_context_twice_and_preserves_create_only_ownership(original_build, tmp_path):
    environment = helpers()._containment_guard_qualification_environment()
    calls = []
    def reader():
        calls.append(True)
        return copy.deepcopy(environment)
    path = tmp_path / "selection.json"
    value = preparer.prepare(**build_arguments(original_build), output=path,
        environment_reader=reader, selection_id="e" * 32)
    assert len(calls) == 2 and path.read_bytes() == checker.canonical(value)
    assert value["profile"] == checker.PROFILE and value["environment_origin"] == "scripted_context"
    original = path.read_bytes()
    with pytest.raises(FileExistsError):
        preparer.prepare(**build_arguments(original_build), output=path,
            environment_reader=reader, selection_id="f" * 32)
    assert path.read_bytes() == original


def test_context_drift_cannot_publish_a_prepared_selection(original_build, tmp_path):
    environment = helpers()._containment_guard_qualification_environment()
    calls = []
    def reader():
        value = copy.deepcopy(environment)
        if calls:
            value["uname"]["release"] = "changed-scripted-context"
        calls.append(True)
        return value
    path = tmp_path / "selection.json"
    with pytest.raises(preparer.SelectionPreparationError, match="environment_changed"):
        preparer.prepare(**build_arguments(original_build), output=path,
            environment_reader=reader, selection_id="1" * 32)
    assert len(calls) == 2
    assert not path.exists() or path.read_bytes() == b""
