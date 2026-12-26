#!/usr/bin/env python3
"""Verify the original distribution and scoped build inputs of one offline B2 request.

The public signature verifiers run locally. No subject, probe, helper, compiler,
selected Python, acquisition controller or authored observer is started.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_loopback_v0 as loop
import required_gate_idempotence_containment_entry_v0 as entry
import required_gate_idempotence_loader_resolution_v0 as loader

C, packets, plan = loop.C, loop.packets, entry.plan_check
PROFILE = "containment_entry_original_input_admission_v0"
SELF = "tools/check_required_gate_idempotence_containment_entry_admission_v0.py"
NAMES = ("selection.json", "plan.json", "distribution.json", "rebuild.json", "receipt.json")
TRUST_PATH = "controls/distribution-trust-policy.json"
TRUST_SHA = "a42134bbe9cc26a0ce5d41a37004342962aed5493d630a7a1994bd02f07bd997"
INVENTORY_SHA = "80190d88ac4e0b654cd8a315b67062aab171a24f81d9fa99108c6d7351930fd0"
EPOCH = 1794787200
SOURCES = tuple(sorted(set(loader.SOURCE_PATHS + entry.SOURCE_PATHS + C.SOURCE_PATHS
                           + loop.EXTRA + (SELF, plan.SCHEMA_REL))))
BOUNDARY = dict(C.BOUNDARY, selected_runtime_admitted=False, future_host_admitted=False,
                current_repository_freshness_verified=False, owner_policy_adoption_verified=False,
                complete_build_provenance_authenticated=False, original_acquisition_authorized=False,
                native_watchdog_qualified=False, release_authorized=False, step5c_complete=False)


def _require(ok, reason):
    C.need(ok, "admission_" + reason)


def _bindings(files):
    return {name: C.binding(raw) for name, raw in sorted(files.items())}


def _sources():
    return {name: C.binding(C.read_regular(C.ROOT / name, 1048576)) for name in SOURCES}


def _controls(request_dir, request_sha256, distribution_policy_sha256, accepted_policy_sha256):
    # The caller selects both policies. No artifact gets to select its own trust roots.
    _require(C.expected_digest(distribution_policy_sha256) == TRUST_SHA, "distribution_policy")
    _require(C.expected_digest(accepted_policy_sha256) == loader.acceptance.POLICY_BINDING["sha256"],
             "rebuild_policy")
    _require(".." not in Path(request_dir).parts, "request_path")
    before = _sources()
    files, payloads = loop.entry.read_request(request_dir, request_sha256)
    selection = C.canonical({
        "record_type": "containment_entry_admission_selection_v0", "profile": PROFILE,
        "request": C.binding(files["request.json"]), "request_members": _bindings(files),
        "distribution_policy_sha256": distribution_policy_sha256,
        "accepted_policy_sha256": accepted_policy_sha256, "startup_policy_sha256": entry.POLICY_SHA256,
        "signature_evaluation_epoch": EPOCH, "source_inventory_sha256": INVENTORY_SHA,
        "plan": entry.PLAN_BINDING, "original_archive": loader.entry_plan.ORIGINALS,
        "rebuild_record": loader.ACCEPTANCE_RECORD, "sources": before, "boundary": BOUNDARY})
    _require(len(selection) <= C.LIMITS["request_bytes"] and _sources() == before, "selection_changed")
    return selection, files, payloads


def select(**pins):
    """Emit the byte selection only. This command supplies no verification verdict."""
    return _controls(**pins)[0]


def _plan_and_archive():
    raw = C.read_regular(C.ROOT / entry.PLAN_PATH, plan.CONTROL_BYTES)
    inventory = C.read_regular(C.ROOT / plan.INVENTORY_REL, plan.CONTROL_BYTES)
    carriers = plan.load_inputs()
    report = plan.verify_plan(plan_bytes=raw, expected_plan_sha256=entry.PLAN_BINDING["sha256"],
                              source_inventory_bytes=inventory, expected_source_inventory_sha256=INVENTORY_SHA,
                              inputs=carriers)
    _require(report["record_status"] == "verified_design" and len(report["input_files"]) == 14,
             "plan")
    return report, carriers[loader.entry_plan.ORIGINALS_REL]


def _rebuild(policy_sha):
    ac = loader.acceptance
    record = C.read_regular(C.ROOT / ac.RECORD_REL, loader.CONTROL_BYTES)
    policy = C.read_regular(C.ROOT / ac.POLICY_REL, loader.CONTROL_BYTES)
    _require(C.binding(record) == loader.ACCEPTANCE_RECORD
             and C.binding(policy) == ac.POLICY_BINDING, "rebuild_inputs")
    result = ac.verify_acceptance(record_bytes=record,
                                  expected_record_sha256=loader.ACCEPTANCE_RECORD["sha256"],
                                  policy_bytes=policy, accepted_policy_sha256=policy_sha)
    _require(result["source_build_gate_satisfied_under_policy"] is True
             and result["policy_selection"] == "externally_selected_exact_policy"
             and result["accepted_policy_sha256"] == policy_sha
             and result["policy_evaluation"] == "passed"
             and result["prior_chain_reconstructed"] is True
             and result["record"] == loader.ACCEPTANCE_RECORD and result["policy"] == ac.POLICY_BINDING
             and result["authority_effect"] == "none", "rebuild_refused")
    return result


def _match_native(native, payloads):
    expected = loader.cp0.NATIVE
    _require(len(expected) == 6 and set(native) == set(expected)
             and set(payloads) == entry.PAYLOAD_NAMES, "payload_roster")
    for path, binding in expected.items():
        _require(C.binding(native[path]) == binding and type(payloads[path]) is bytes
                 and native[path] == payloads[path], "native_bytes")
    return _bindings(native)


def _distribution(archive, payloads):
    # Reuse the raw admission layer only. The older observation request would
    # carry an unrelated execution acknowledgement, observer and launch recipe.
    originals, native, facts = loader._admit_originals(archive)
    _require(C.binding(originals[TRUST_PATH])["sha256"] == TRUST_SHA
             and facts["original_archive"] == C.binding(archive)
             and facts["distribution_signature_freshly_verified"] is True
             and facts["signature_evaluation_epoch"] == EPOCH
             and facts["original_reports_reconstructed"] is True
             and facts["original_input_count"] == 111 and facts["historical_source_count"] == 43,
             "distribution_scope")
    for build in ("build-1", "build-2"):
        _require(originals["entry-build/" + build + "/entry"] == payloads["entry.elf"], "static_entry")
    return facts, _match_native(native, payloads)


def _fresh(files, payloads, policy_sha):
    # Recreate the helper from its compile-only preservation and compare the
    # entire prepared packet, including every non-native payload and control.
    _require(C.packet_files(C.prepare()) == files, "fresh_request")
    witness = loop.sources.verify_sources(payloads["arguments.bin"])
    _require(C.binding(C.canonical(witness))["sha256"] == loop.WITNESS_SHA256, "loopback")
    report, archive = _plan_and_archive()
    distribution, native = _distribution(archive, payloads)
    rebuild = _rebuild(policy_sha)
    return C.canonical(report), native, {"original_admission": distribution, "source_build_report": rebuild}


def _receipt(members, native):
    _require(set(members) == set(NAMES[:-1]), "members")
    return C.canonical({
        "record_type": "containment_entry_admission_receipt_v0", "profile": PROFILE,
        "members": _bindings(members), "matched_native_payloads": native,
        "request_reconstructed": True, "loopback_witness_sha256": loop.WITNESS_SHA256,
        "startup_build_scope": "recorded_compile_only",
        "distribution_signature_freshly_verified": True,
        "source_build_gate_satisfied_under_policy": True,
        "distribution_scope": "selected_debian_release_index_package_and_bwrap",
        "signature_evaluation_epoch": EPOCH,
        "rebuild_scope": "two_selected_glibc_packages_under_external_policy",
        "input_checks_complete": True, "boundary": BOUNDARY})


def _check(selection_sha256, pins, saved=None):
    C.expected_digest(selection_sha256)
    selected, files, payloads = _controls(**pins)
    _require(C.binding(selected)["sha256"] == selection_sha256, "selection_digest")
    if saved is not None:
        _require(saved["selection.json"] == selected, "saved_selection")
        _require(sum(map(len, saved.values())) <= C.LIMITS["record_byte_reserve"], "packet_size")
    plan_raw, native, fresh = _fresh(files, payloads, pins["accepted_policy_sha256"])
    if saved is None:
        distribution = loader.canonical(fresh["original_admission"])
        rebuild = loader.canonical(fresh["source_build_report"])
    else:
        distribution, rebuild = saved["distribution.json"], saved["rebuild.json"]
    # Preserve process-local observations. Compare all stable facts with
    # freshly checked evidence, never with a stored success flag.
    comparison = loader.validate_preserved_admission(
        source_build_bytes=rebuild, original_admission_bytes=distribution, admitted=fresh)
    _require(C.canonical(comparison) == C.canonical({
        "preserved_admission_summaries_consistent": True,
        "fresh_original_and_rebuild_inputs_reconstructed": True,
        "preserved_backend_execution_authenticated": False}), "preserved_admission")
    members = {"selection.json": selected, "plan.json": plan_raw,
               "distribution.json": distribution, "rebuild.json": rebuild}
    members["receipt.json"] = _receipt(members, native)
    _require(sum(map(len, members.values())) <= C.LIMITS["record_byte_reserve"], "packet_size")
    if saved is not None:
        _require(members == saved, "reconstruction")
    _require(_controls(**pins)[0] == selected, "request_or_source_drift")
    return members


def _separate(request_dir, output_dir):
    request = Path(request_dir).absolute()
    output = Path(output_dir).absolute()
    _require(".." not in request.parts and ".." not in output.parts, "packet_path")
    _require(request != output and request not in output.parents and output not in request.parents,
             "overlapping_packets")


def record(output_dir, selection_sha256, *, request_dir, **pins):
    _separate(request_dir, output_dir)
    pins["request_dir"] = request_dir
    members = _check(selection_sha256, pins)
    packets.publish_packet(output_dir, members, expected_names=NAMES)
    return members["receipt.json"]


def verify(output_dir, selection_sha256, receipt_sha256, *, request_dir, **pins):
    _separate(request_dir, output_dir)
    pins["request_dir"] = request_dir
    C.expected_digest(receipt_sha256)
    saved = packets.read_packet(output_dir, expected_names=NAMES)
    _require(C.binding(saved["receipt.json"])["sha256"] == receipt_sha256, "receipt_digest")
    members = _check(selection_sha256, pins, saved)
    _require(packets.read_packet(output_dir, expected_names=NAMES) == saved, "packet_drift")
    return members["receipt.json"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("select", "record", "verify"):
        command = sub.add_parser(mode, allow_abbrev=False)
        command.add_argument("--request-dir", required=True, type=Path)
        for option in ("request", "distribution-policy", "accepted-policy"):
            command.add_argument("--" + option + "-sha256", required=True)
        if mode != "select":
            command.add_argument("--selection-sha256", required=True)
            command.add_argument("--output-dir", required=True, type=Path)
        if mode == "verify":
            command.add_argument("--receipt-sha256", required=True)
    args = vars(parser.parse_args(argv))
    action = args.pop("action")
    try:
        raw = {"select": select, "record": record, "verify": verify}[action](**args)
        sys.stdout.buffer.write(raw)
        return 0
    except (ValueError, KeyError, TypeError, OSError, OverflowError, RuntimeError) as exc:
        print(getattr(exc, "code", "entry_admission_rejected"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
