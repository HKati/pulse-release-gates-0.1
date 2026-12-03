#!/usr/bin/env python3
"""Bind a fresh v1 observer to one unchanged, original v0 probe build.

The original build and its v0 verification report retain their historical source
inventory. The v1 observer, preparer and adapter are selected separately. This
data-only checker never imports a producer or starts a process. Recorded build
acceptance does not authenticate physical compilation or authorize execution.
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_task_guard_selection_v0 as legacy
import check_required_gate_idempotence_containment_task_guard_qualification_v1 as raw

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "linux_x86_64_containment_task_guard_selection_v1"
SELECTION_TYPE = "required_gate_idempotence_containment_task_guard_selection_v1"
SELECTION_REPORT_TYPE = "required_gate_idempotence_containment_task_guard_selection_verification_v1"
PREPARE_PATH = "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v1.py"
CHECKER_PATH = "tools/check_required_gate_idempotence_containment_task_guard_selection_v1.py"
SCHEMA_PATH = "schemas/required_gate_idempotence_containment_task_guard_selection_v1.schema.json"
ADMISSION_POLICY_PATH = "docs/compute/required_gate_idempotence_containment_task_guard_selection_v1/observer_admission_policy_v1.json"
ATTEMPT_CHECKER_PATH = "tools/check_required_gate_idempotence_containment_task_guard_attempt_v1.py"
ADAPTER_PATH = "tools/run_required_gate_idempotence_containment_task_guard_attempt_v1.py"
ATTEMPT_SCHEMA_PATH = "schemas/required_gate_idempotence_containment_task_guard_attempt_v1.schema.json"
FROZEN_SOURCES = {
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json": (21284, "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0"),
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json": (21350, "80190d88ac4e0b654cd8a315b67062aab171a24f81d9fa99108c6d7351930fd0"),
    "docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json": (2478, "68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e"),
    "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json": (12962, "20a17df1c1307ef5113044335ee70b8aa96d7d68322f1acc1fe5e9a18ba8bf64"),
    "schemas/required_gate_idempotence_containment_task_guard_qualification_v0.schema.json": (106453, "da7fa9d873cb8fa4e4ac60c71f45e617e4cfc61969d8ce219aaa83bc7225ae39"),
    "schemas/required_gate_idempotence_containment_task_guard_selection_v0.schema.json": (100064, "9751e91ac2bd1899c96f016cfb64eafd002df0d1e1ea057003698f9c03cd1f99"),
    "schemas/required_gate_idempotence_containment_task_guard_v0.schema.json": (116458, "97b753934024c4253a217ab9e906824d016d6144a27f615f7ed678dc5abada44"),
    "tools/build_required_gate_idempotence_containment_task_probe_v0.py": (34164, "40d9a11437d8f16d4992ac3c5aa421bfff4185f72e92bffbc5864a4c8256ce96"),
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v0.py": (68660, "27217f92c6c4c42bb09e71213ce50b3ddad4c95da5852a16078b75e9f72a5379"),
    "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py": (29146, "8eea08c92a6fa524e2466c7942274f6b3a2bdc5327b9d4aa9bfa77dddc63d2fc"),
    "tools/check_required_gate_idempotence_containment_task_guard_v0.py": (40713, "5be04d1fbf22c9de4ae0a93d9348ef0740568b68be9c3d60c6027dedb04085ad"),
    "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py": (14178, "54132f4e11ba4bf288db3c3a0e1a7a0e9ba89f86e221dedeca17df0a2f7006f8"),
    "tools/qualify_required_gate_idempotence_containment_task_guard_v0.py": (49570, "0265f67d6bc73cbdd5f57424a8fde1baf3c2ff8707cca55853cc7c734797ff0a"),
    "tools/required_gate_idempotence_containment_startup_v0.c": (27461, "0ae15697c524fc13c2ac0f04d2a1c1d44c7e5952e6b285a4add2799a740d4409"),
    "tools/required_gate_idempotence_containment_task_guard_v0.py": (19568, "b073d370c8081337cb658929a53802bdbfa73d4f0bf4bf677dc716ef9dd76802"),
    "tools/required_gate_idempotence_containment_task_probe_v0.c": (17330, "98e9def65d5679a735f134799fb43f6d6c36b0eb53c240f02b7a1ca273db7f77"),
}
SOURCE_PATHS = tuple(sorted(set(FROZEN_SOURCES) | set(raw.SOURCE_PATHS) | {
    PREPARE_PATH, CHECKER_PATH, SCHEMA_PATH, ADMISSION_POLICY_PATH,
    ATTEMPT_CHECKER_PATH, ADAPTER_PATH, ATTEMPT_SCHEMA_PATH,
}))
ADMISSION_POLICY = {
    "record_type": "required_gate_idempotence_containment_task_guard_observer_admission_policy_v1",
    "profile": "linux_x86_64_containment_task_guard_selection_v1",
    "policy_id": "original_compile_only_build_46632758372_with_separate_observer_v1",
    "record_status": "authored_limited_observer_admission_policy",
    "scope": "original_recorded_compile_only_probe_with_fresh_v1_observer_selection",
    "historical_build": {
        "run_id": 46632758372,
        "run_attempt": 1,
        "source_commit": "623207c1eee4a8bd60bf54c9972787136e61dc4c",
        "archive": {
            "path": "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46632758372_1.zip",
            "size_bytes": 18432062,
            "sha256": "abd4d799f13b7360379f2849bb716ab1c98cd043281dc8db00b2c12637fd61e9",
        },
        "build_record": {
            "size_bytes": 225514,
            "sha256": "93bb87695ce2ff61ce37966573db2ddf8467fa52af300e8069bd816447ed7d67",
        },
        "verification_report": {
            "size_bytes": 4309,
            "sha256": "9f7dc7ccce8cba832454590d53db5d52dcb9e273bc36be508fcbbcead5db70a1",
        },
        "probe": {
            "size_bytes": 10632,
            "sha256": "51d4e643782e0ac92b69a9089a0b5f0b089f2cbe8d4dfa0e765508cd5f278aad",
        },
        "policy": {
            "size_bytes": 2478,
            "sha256": "68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e",
        },
        "sources": [{
            "path": "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json",
            "size_bytes": 21284,
            "sha256": "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0",
        }, {
            "path": "docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json",
            "size_bytes": 21350,
            "sha256": "80190d88ac4e0b654cd8a315b67062aab171a24f81d9fa99108c6d7351930fd0",
        }, {
            "path": "docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json",
            "size_bytes": 2478,
            "sha256": "68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e",
        }, {
            "path": "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json",
            "size_bytes": 12962,
            "sha256": "20a17df1c1307ef5113044335ee70b8aa96d7d68322f1acc1fe5e9a18ba8bf64",
        }, {
            "path": "schemas/required_gate_idempotence_containment_task_guard_qualification_v0.schema.json",
            "size_bytes": 106453,
            "sha256": "da7fa9d873cb8fa4e4ac60c71f45e617e4cfc61969d8ce219aaa83bc7225ae39",
        }, {
            "path": "schemas/required_gate_idempotence_containment_task_guard_selection_v0.schema.json",
            "size_bytes": 100064,
            "sha256": "9751e91ac2bd1899c96f016cfb64eafd002df0d1e1ea057003698f9c03cd1f99",
        }, {
            "path": "schemas/required_gate_idempotence_containment_task_guard_v0.schema.json",
            "size_bytes": 116458,
            "sha256": "97b753934024c4253a217ab9e906824d016d6144a27f615f7ed678dc5abada44",
        }, {
            "path": "tools/build_required_gate_idempotence_containment_task_probe_v0.py",
            "size_bytes": 34164,
            "sha256": "40d9a11437d8f16d4992ac3c5aa421bfff4185f72e92bffbc5864a4c8256ce96",
        }, {
            "path": "tools/check_required_gate_idempotence_containment_task_guard_qualification_v0.py",
            "size_bytes": 68660,
            "sha256": "27217f92c6c4c42bb09e71213ce50b3ddad4c95da5852a16078b75e9f72a5379",
        }, {
            "path": "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py",
            "size_bytes": 29146,
            "sha256": "8eea08c92a6fa524e2466c7942274f6b3a2bdc5327b9d4aa9bfa77dddc63d2fc",
        }, {
            "path": "tools/check_required_gate_idempotence_containment_task_guard_v0.py",
            "size_bytes": 40713,
            "sha256": "5be04d1fbf22c9de4ae0a93d9348ef0740568b68be9c3d60c6027dedb04085ad",
        }, {
            "path": "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py",
            "size_bytes": 14178,
            "sha256": "54132f4e11ba4bf288db3c3a0e1a7a0e9ba89f86e221dedeca17df0a2f7006f8",
        }, {
            "path": "tools/qualify_required_gate_idempotence_containment_task_guard_v0.py",
            "size_bytes": 49570,
            "sha256": "0265f67d6bc73cbdd5f57424a8fde1baf3c2ff8707cca55853cc7c734797ff0a",
        }, {
            "path": "tools/required_gate_idempotence_containment_startup_v0.c",
            "size_bytes": 27461,
            "sha256": "0ae15697c524fc13c2ac0f04d2a1c1d44c7e5952e6b285a4add2799a740d4409",
        }, {
            "path": "tools/required_gate_idempotence_containment_task_guard_v0.py",
            "size_bytes": 19568,
            "sha256": "b073d370c8081337cb658929a53802bdbfa73d4f0bf4bf677dc716ef9dd76802",
        }, {
            "path": "tools/required_gate_idempotence_containment_task_probe_v0.c",
            "size_bytes": 17330,
            "sha256": "98e9def65d5679a735f134799fb43f6d6c36b0eb53c240f02b7a1ca273db7f77",
        }],
    },
    "observer": {
        "profile": "linux_x86_64_containment_task_guard_probe_qualification_v1",
        "checker": "tools/check_required_gate_idempotence_containment_task_guard_qualification_v1.py",
        "producer": "tools/qualify_required_gate_idempotence_containment_task_guard_v1.py",
        "schema": "schemas/required_gate_idempotence_containment_task_guard_qualification_v1.schema.json",
    },
    "attempt": {
        "profile": "linux_x86_64_containment_task_guard_attempt_v1",
        "checker": "tools/check_required_gate_idempotence_containment_task_guard_attempt_v1.py",
        "adapter": "tools/run_required_gate_idempotence_containment_task_guard_attempt_v1.py",
        "schema": "schemas/required_gate_idempotence_containment_task_guard_attempt_v1.schema.json",
    },
    "requirements": {
        "original_v0_build_verifier_and_sources_unchanged": True,
        "original_v0_verification_report_bytes_unchanged": True,
        "historical_build_evidence_never_rewritten": True,
        "observer_and_adapter_sources_separately_selected": True,
        "fresh_context_and_owner_decision_required": True,
        "maximum_adapter_invocations": 1,
        "retries": 0,
        "scripted_inputs_remain_scripted": True,
        "archive_admission_performed_by_separate_acquisition_preparer": True,
    },
    "boundary": {
        "b2_complete": False,
        "metric_pass": None,
        "authority_effect": "none",
        "build_provenance_authenticated": False,
        "observer_runtime_closure_verified": False,
        "native_qualification_performed": False,
        "native_execution_ready": False,
    },
}
HISTORICAL_BUILD = ADMISSION_POLICY["historical_build"]

# Pure byte/file helpers retain their original semantics. No v0 module global
# or source digest is changed to make the new observer appear historical.
SelectionError = legacy.SelectionError
need = legacy.need
canonical = legacy.canonical
binding = legacy.binding
parse = legacy.parse
read_file = legacy.read_file
write_new = legacy.write_new
_parent = legacy._parent
_invalidate_owned_output = legacy._invalidate_owned_output
_keys = legacy._keys
_same = legacy._same
_bound = legacy._bound
_integer = legacy._integer
_digest = legacy._digest
BUILD_TYPE = legacy.BUILD_TYPE
BUILD_REPORT_TYPE = legacy.BUILD_REPORT_TYPE
BUILD_PATH = legacy.BUILD_PATH
BUILD_ACK = legacy.BUILD_ACK
LATER_ACK = legacy.LATER_ACK
BUILD_LIMITS = legacy.BUILD_LIMITS
POLICY_PATH = legacy.POLICY_PATH
POLICY = legacy.POLICY
PROBE_PATH = legacy.PROBE_PATH
PROBE_SOURCE = legacy.PROBE_SOURCE
BOUNDARY = dict(legacy.BOUNDARY)
verify_policy = legacy.verify_policy


def source_bytes(root=ROOT):
    selected = {path: read_file(Path(root) / path, 1048576) for path in SOURCE_PATHS}
    source_inventory(inputs=selected)
    return selected


def source_inventory(inputs=None, root=ROOT):
    selected = source_bytes(root) if inputs is None else dict(inputs)
    _keys(selected, SOURCE_PATHS, "source_roster")
    for path in SOURCE_PATHS:
        need(type(selected[path]) is bytes and 0 < len(selected[path]) <= 1048576, "source_extent")
    for path, (size, sha) in FROZEN_SOURCES.items():
        _same(binding(selected[path]), {"size_bytes": size, "sha256": sha}, "frozen_source_changed")
    need(selected[ADMISSION_POLICY_PATH] == canonical(ADMISSION_POLICY), "observer_admission_policy_changed")
    legacy.source_inventory(inputs={path: selected[path] for path in legacy.SOURCE_PATHS})
    raw.source_inventory(inputs={path: selected[path] for path in raw.SOURCE_PATHS})
    return [{"path": path, **binding(selected[path])} for path in SOURCE_PATHS]


def verify_sources(inputs=None):
    selected = source_bytes() if inputs is None else dict(inputs)
    inventory = source_inventory(inputs=selected)
    need(selected == source_bytes(), "source_snapshot_mismatch")
    legacy.verify_sources({path: selected[path] for path in legacy.SOURCE_PATHS})
    try:
        raw.verify_prerequisite_source_contract()
    except raw.QualificationError as exc:
        raise SelectionError("containment_guard_selection_prerequisite_contract") from exc
    need(selected == source_bytes(), "source_changed_during_verification")
    return inventory


def verify_build_record(*, record_bytes, expected_record_sha256, policy_bytes,
                        accepted_policy_sha256, source_inputs=None):
    """Return the unmodified v0 reconstruction, including its v0 inventory."""
    old_inputs = None
    if source_inputs is not None:
        selected = dict(source_inputs)
        _keys(selected, SOURCE_PATHS, "source_roster")
        source_inventory(inputs=selected)
        old_inputs = {path: selected[path] for path in legacy.SOURCE_PATHS}
    return legacy.verify_build_record(record_bytes=record_bytes,
        expected_record_sha256=expected_record_sha256, policy_bytes=policy_bytes,
        accepted_policy_sha256=accepted_policy_sha256, source_inputs=old_inputs)


def _build_admission(report, build_record_bytes, probe_bytes, policy_bytes):
    recorded = report["evidence_origin"] == "recorded_compile_only"
    original = HISTORICAL_BUILD
    _same(report["sources"], original["sources"], "historical_build_sources")
    if recorded:
        for actual, expected, code in (
            (binding(build_record_bytes), original["build_record"], "historical_build_record"),
            (binding(canonical(report)), original["verification_report"], "historical_build_report"),
            (binding(probe_bytes), original["probe"], "historical_build_probe"),
            (binding(policy_bytes), original["policy"], "historical_build_policy"),
        ):
            _same(actual, expected, code)
        need(report["status"] == "accepted_recorded_probe_build", "historical_build_status")
    else:
        need(report["evidence_origin"] == "scripted_build_backend", "build_admission_origin")
    return {
        "mode": "original_recorded_compile_only_build" if recorded else "scripted_build_reconstruction",
        "profile": legacy.PROFILE,
        "original_run": {name: original[name] for name in ("run_id", "run_attempt", "source_commit")}
                        if recorded else None,
        "historical_archive_reference": copy.deepcopy(original["archive"]) if recorded else None,
        "archive_verified_by_selection": False,
        "build_record": binding(build_record_bytes),
        "verification_report": binding(canonical(report)),
        "verification_status": report["status"],
        "policy": binding(policy_bytes),
        "sources": copy.deepcopy(report["sources"]),
        "observer_admission_policy": binding(canonical(ADMISSION_POLICY)),
    }


def _selection_value(*, build_record_bytes, expected_build_record_sha256,
                     probe_bytes, expected_probe_sha256, environment, environment_origin,
                     policy_bytes, accepted_policy_sha256, selection_id, source_inputs=None):
    inventory = verify_sources(source_inputs)
    report = verify_build_record(record_bytes=build_record_bytes,
        expected_record_sha256=expected_build_record_sha256, policy_bytes=policy_bytes,
        accepted_policy_sha256=accepted_policy_sha256, source_inputs=source_inputs)
    need(report["build_record_verified"], "incomplete_build_cannot_select")
    _bound(probe_bytes, expected_probe_sha256, BUILD_LIMITS["probe_bytes"], "selected_probe")
    record = parse(build_record_bytes)
    need(probe_bytes == bytes.fromhex(record["builds"][0]["probe_hex"]), "selected_probe_not_build_output")
    try:
        raw.verify_probe_elf(probe_bytes, expected_probe_sha256=expected_probe_sha256)
        raw.validate_environment(environment)
    except raw.QualificationError as exc:
        raise SelectionError("containment_guard_selection_probe_or_environment") from exc
    need(environment_origin in ("local_readonly_context", "scripted_context"), "environment_origin")
    need(type(selection_id) is str and legacy._IDENTIFIER.fullmatch(selection_id), "selection_id")
    admission = _build_admission(report, build_record_bytes, probe_bytes, policy_bytes)
    origin = ("recorded_build_and_local_context"
              if record["evidence_origin"] == "recorded_compile_only" and environment_origin == "local_readonly_context"
              else "scripted_selection")
    value = {"record_type": SELECTION_TYPE, "profile": PROFILE, "selection_id": selection_id,
             "record_status": "prepared", "evidence_origin": origin,
             "environment_origin": environment_origin, "environment": copy.deepcopy(environment),
             "bindings": {"build_record": binding(build_record_bytes), "probe": binding(probe_bytes),
                          "environment": binding(canonical(environment)), "policy": binding(policy_bytes)},
             "compiler": copy.deepcopy(record["request"]["compiler"]),
             "probe_source": copy.deepcopy(PROBE_SOURCE), "build_evidence_origin": record["evidence_origin"],
             "build_admission": admission,
             "qualification": {"profile": raw.PROFILE, "acknowledgement": LATER_ACK,
                               "limits": dict(raw.LIMITS), "cases": list(raw.CASES),
                               "sources": [copy.deepcopy(row) for row in inventory if row["path"] in raw.SOURCE_PATHS]},
             "sources": copy.deepcopy(inventory), "boundary": copy.deepcopy(BOUNDARY)}
    need(source_inventory() == inventory, "sources_changed_during_selection")
    need(len(canonical(value)) <= 65536, "selection_extent")
    return value


def derive_selection(**arguments):
    return _selection_value(**arguments)


def verify_selection(*, selection_bytes, expected_selection_sha256, build_record_bytes,
                     expected_build_record_sha256, probe_bytes, expected_probe_sha256,
                     policy_bytes, accepted_policy_sha256, source_inputs=None):
    _bound(selection_bytes, expected_selection_sha256, 65536, "selection")
    value = parse(selection_bytes, 65536)
    _keys(value, ("record_type", "profile", "selection_id", "record_status", "evidence_origin",
                  "environment_origin", "environment", "bindings", "compiler", "probe_source",
                  "build_evidence_origin", "build_admission", "qualification", "sources", "boundary"), "selection_shape")
    need(value["record_type"] == SELECTION_TYPE and value["profile"] == PROFILE, "selection_type")
    expected = _selection_value(build_record_bytes=build_record_bytes,
        expected_build_record_sha256=expected_build_record_sha256, probe_bytes=probe_bytes,
        expected_probe_sha256=expected_probe_sha256, environment=value["environment"],
        environment_origin=value["environment_origin"], policy_bytes=policy_bytes,
        accepted_policy_sha256=accepted_policy_sha256, selection_id=value["selection_id"],
        source_inputs=source_inputs)
    _same(value, expected, "selection_relationship")
    return {"record_type": SELECTION_REPORT_TYPE, "profile": PROFILE,
            "status": "accepted_recorded_guard_selection" if value["evidence_origin"] ==
                      "recorded_build_and_local_context" else "accepted_scripted_guard_selection",
            "selection": binding(selection_bytes), **copy.deepcopy(value["bindings"]),
            "build_admission": copy.deepcopy(value["build_admission"]),
            "evidence_origin": value["evidence_origin"], "build_record_verified": True,
            "selection_verified": True, "sources": copy.deepcopy(value["sources"]), **BOUNDARY}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(dest="mode", required=True)
    for name in ("build", "selection"):
        command = mode.add_parser(name)
        command.add_argument("--build-record", type=Path, required=True)
        command.add_argument("--expected-build-record-sha256", required=True)
        command.add_argument("--policy", type=Path, required=True)
        command.add_argument("--accepted-policy-sha256", required=True)
        command.add_argument("--out", type=Path, required=True)
        if name == "selection":
            command.add_argument("--selection", type=Path, required=True)
            command.add_argument("--expected-selection-sha256", required=True)
            command.add_argument("--probe", type=Path, required=True)
            command.add_argument("--expected-probe-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        record = read_file(args.build_record, BUILD_LIMITS["record_bytes"])
        policy = read_file(args.policy, 65536)
        if args.mode == "build":
            report = verify_build_record(record_bytes=record,
                expected_record_sha256=args.expected_build_record_sha256,
                policy_bytes=policy, accepted_policy_sha256=args.accepted_policy_sha256)
        else:
            report = verify_selection(selection_bytes=read_file(args.selection, 65536),
                expected_selection_sha256=args.expected_selection_sha256,
                build_record_bytes=record, expected_build_record_sha256=args.expected_build_record_sha256,
                probe_bytes=read_file(args.probe, BUILD_LIMITS["probe_bytes"]),
                expected_probe_sha256=args.expected_probe_sha256, policy_bytes=policy,
                accepted_policy_sha256=args.accepted_policy_sha256)
        write_new(args.out, canonical(report))
    except (OSError, SelectionError, raw.QualificationError) as exc:
        print(getattr(exc, "code", "containment_guard_selection_io"), file=sys.stderr)
        return 2
    return 0 if report["build_record_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
