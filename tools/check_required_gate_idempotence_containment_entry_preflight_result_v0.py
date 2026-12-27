#!/usr/bin/env python3
"""Replay the preserved offline B2 observer result for run 52094174569/1.

Read one reviewed archive. Rebuild the request and verify its original inputs
locally under the caller's explicit policy selection. No network, Docker,
target execution or fresh observation. The recorded run is not an attestation.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path
import re
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_preflight_v0 as observer
import check_required_gate_idempotence_loader_resolution_hosted_v0 as build
import prepare_required_gate_idempotence_containment_entry_native_v0 as prepare
import required_gate_idempotence_exec_stop_hosted_io_v0 as data

C = observer.C
ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "preservation/required_gate_idempotence_containment_entry_preflight_v0/run_52094174569_attempt_1"
ARCHIVE = "b2-observer-preflight-52094174569-1.zip"
ARTIFACT_SHA256 = "9c1737ec085b0f66a289b6bd1089e36e704db532e756b0a960f209a989006b07"
METADATA_SHA256 = "151cbe1eb3b80de93b2e9a12729ed3f873cd4021c9cf5bd15e6d6ce8eecafa15"
ROSTER_SHA256 = "f18f793e5dbda4d68b3b4b4c72daed2f3c16a76ad4944cb3e10de469f2ec2906"
COMMIT = "2b2ae4dddad6e6d876fbb408a6454c18fb280d84"
REPO = "HKati/pulse-release-gates-0.1"
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_entry_preflight_v0.yml"
PINS = {
    "source_sha256": "0ce2695636d09f96d1a2d16be3c24f31474b3af5cbd13cf3cd19c39f20cd5b8e",
    "request_sha256": "cfe9e91c8c9b84fcbd8ea8e27c7c724043d860dcec50aab5e53c50edd658b339",
    "distribution_policy_sha256": "a42134bbe9cc26a0ce5d41a37004342962aed5493d630a7a1994bd02f07bd997",
    "accepted_policy_sha256": "1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953",
    "selection_sha256": "ebf3562fa99f8ca0bcfba12740489346acc92ab890ee0b6f9b76fdd83fb13bc8",
    "receipt_sha256": "9d7da04c5882b8b3ed028a8d9088d486480d08751bdf2f07350e06f792b7e34e",
}
OBSERVER_SHA256 = "6d4ba64ca10d05796aaf44b7fe7b1e2930b9ffec37925161d1eb2058cba092ca"
BOUNDARY = dict(full_host_qualification_completed=False, native_execution_observed=False,
                execution_authorized=False, release_authorized=False, b2_complete=False,
                model_call_count=0, operator_application_count=0, metric_pass=None, authority_effect="none")
PACKETS = {"admission": observer.admission.NAMES, "observer": observer.NAMES}
PACKET_NAMES = tuple(f"{part}/{name}" for part, names in PACKETS.items() for name in names)
NAMES = (*PACKET_NAMES, "context.json", "selection.json", "build.json", "handoff.json",
         "record.json", "verify.json", "summary.json")


def need(condition, reason):
    C.need(condition, "preserved_preflight_" + reason)


def same(actual, expected, reason):
    # JSON booleans must never compare equal to integer process exits.
    need(data.canonical(actual) == data.canonical(expected), reason)


def decode(raw):
    value = data._parse(raw)
    need(type(value) is dict and data.canonical(value) == raw, "json")
    return value


def digest(raw):
    return C.binding(raw)["sha256"]


def contents(raw):
    # Caller checks the immutable compressed bytes before ZIP parsing.
    # Do not extract any member or resolve an archive-selected path.
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        rows = archive.infolist()
        need(len(rows) == len(NAMES) and {i.filename for i in rows} == set(NAMES)
             and not archive.comment and rows[0].header_offset == 0, "inventory")
        for i in rows:
            need(i.orig_filename == i.filename and not i.comment and not i.extra
                 and i.flag_bits == 8 and i.create_system == 3 and i.external_attr >> 16 == 0o100600
                 and i.compress_type == zipfile.ZIP_DEFLATED and 0 < i.file_size <= 65536, "zip_entry")
        need(sum(i.file_size for i in rows) <= 128 * 1024, "zip_budget")
        return {i.filename: archive.read(i) for i in rows}


def inputs(directory, artifact_sha256, accepted_policy_sha256):
    need(artifact_sha256 == ARTIFACT_SHA256, "artifact_selection")
    need(accepted_policy_sha256 == PINS["accepted_policy_sha256"], "policy_selection")
    raw = C.read_regular(directory / ARCHIVE, 37590)
    meta = C.read_regular(directory / "github_record_v0.json", 8192)
    need(len(raw) == 37590 and digest(raw) == ARTIFACT_SHA256, "archive")
    need(digest(meta) == METADATA_SHA256, "metadata")
    return raw, meta


def check_run(meta, doc, raw):
    run, job, artifact = meta["workflow_run"], meta["job"], meta["artifact"]
    need(meta["repository"] == {"id": 1061766508, "full_name": REPO}
         and run["id"] == job["run_id"] == 52094174569 and run["run_attempt"] == run["run_number"] == 1
         and run["head_sha"] == COMMIT and run["head_branch"] == "main"
         and run["workflow_id"] == 470171167 and run["path"] == WORKFLOW
         and run["actor"] == run["triggering_actor"] == "HKati" and run["event"] == "workflow_dispatch"
         and job["id"] == 161079736728 and job["name"] == "preflight"
         and len(job["steps"]) == 7 and all(x["status"] == "completed" and x["conclusion"] == "success"
                                            for x in (run, job, *job["steps"])), "run")
    same(artifact["workflow_run"], dict(id=run["id"], head_sha=COMMIT, head_branch="main",
         repository_id=1061766508, head_repository_id=1061766508), "artifact_run")
    log = meta["log_observations"]
    need(artifact["id"] == 17970410358 and artifact["name"] + ".zip" == ARCHIVE
         and artifact["size_in_bytes"] == 37590 and artifact["digest"] == "sha256:" + ARTIFACT_SHA256
         and log["upload_sha256"] == ARTIFACT_SHA256 and log["runner_image"] == "ubuntu-24.04"
         and log["summary_sha256"] == digest(raw["summary.json"]), "service")
    ctx = dict(GITHUB_REPOSITORY=REPO, GITHUB_REPOSITORY_ID="1061766508", GITHUB_ACTOR="HKati",
               GITHUB_TRIGGERING_ACTOR="HKati", GITHUB_REF="refs/heads/main", GITHUB_EVENT_NAME=run["event"],
               GITHUB_RUN_ID=str(run["id"]), GITHUB_RUN_ATTEMPT="1", GITHUB_RUN_NUMBER="1",
               GITHUB_WORKFLOW_REF=REPO + "/" + WORKFLOW + "@refs/heads/main", ImageOS="ubuntu24",
               ImageVersion=log["runner_image_version"], RUNNER_ARCH="X64", RUNNER_OS="Linux",
               PULSE_ACKNOWLEDGEMENT="CHECK_B2_OBSERVER_ONLY", PULSE_ACCEPTED_POLICY_SHA256=PINS["accepted_policy_sha256"],
               pins={k: v for k, v in PINS.items() if k != "receipt_sha256"}, source_commit=COMMIT,
               profile="containment_entry_observer_hosted_preflight_v0", boundary=BOUNDARY)
    same(doc["context"], ctx, "context")
    same(doc["selection"]["context"], ctx, "selection_context")


def check_sources(sources):
    # The reviewed digest fixes every name and binding before a path is used.
    need(len(sources) == 203 and digest(data.canonical(sources)) == ROSTER_SHA256, "roster")
    for path, binding in sources.items():
        same(C.binding(C.read_regular(ROOT / path, 32 * 1024**2)), binding, "source")


def short_binding(row):
    return {key: row[key] for key in ("sha256", "size_bytes")}


def check_build(doc):
    selection, record = doc["selection"], doc["build"]
    sources = selection["sources"]
    config = build.environment()
    build.validate_build_record(record, config, sources[build.CONFIG + "/environment.json"],
                                sources[build.CONFIG + "/requirements.lock"])
    image = selection["image"]
    need(re.fullmatch("sha256:[0-9a-f]{64}", selection["image_id"]), "image_id")
    same(image, dict(record_type="required_gate_idempotence_loader_resolution_hosted_image_v0",
         profile=build.PROFILE, base_image=config["base_image"], constructed_image_id=selection["image_id"],
         environment_selection=record["environment_selection"], base_loaded_from_preserved_bytes=False,
         base_local_build_tag="localhost/pulse-loader-resolution-base:" + config["base_image"]["config_sha256"],
         base_archive=dict(size_bytes=129640960,
                           sha256="f62db471155d2506e08fdc5342206d0bccc93078e304e41630d8cddcab808592"),
         boundary=build.BOUNDARY, build_inputs_fixed=True, image_reproducibility_claimed=False), "image")
    checked = {r["path"]: short_binding(r) for r in record["checked_files"]}
    exe = doc["observer/before"]["interpreter"]
    same(short_binding(exe), checked["/usr/local/bin/python3.11"], "python")
    same(exe["version"], [3, 11, 16], "version")
    same(doc["admission/rebuild"]["backend_observation"], record["openssl_backend"], "openssl")
    signature, = doc["admission/distribution"]["signature_evidence"]
    process = signature["process_record"]
    same(process["verifier"], dict(checked["/usr/bin/gpg"], kind="gpg", path="/usr/bin/gpg"), "gpg")
    for stream in ("stdout", "stderr"):
        same(C.binding(bytes.fromhex(signature[stream + "_hex"])), process[stream], "gpg_stream")
    return {r["input"]: short_binding(r) for r in record["original_native_objects"]}


def members(raw, part):
    return {name: raw[f"{part}/{name}"] for name in PACKETS[part]}


def check_packets(doc, raw, native):
    selected, plan = doc["admission/selection"], doc["admission/plan"]
    roster = doc["selection"]["sources"]
    request = selected["request_members"]
    need(len(request) == 14 and len(plan["input_files"]) == 14 and len(native) == 6, "request")
    for path, binding in selected["sources"].items():
        same(roster[path], binding, "admission_source")
    for row in plan["input_files"] + plan["implementation_sources"]:
        same(roster[row["path"]], short_binding(row), "plan_source")
    for path, binding in native.items():
        same(request["payloads/" + path], binding, "native_object")
    for item, name in (("argument_bytes", "arguments.bin"), ("static_entry", "entry.elf"),
                       ("containment_bpf", "containment.bpf")):
        same(short_binding(plan["derived"][item]), request["payloads/" + name], "payload")
    same(selected["request"], request["request.json"], "request_binding")
    same(selected["plan"], plan["plan"], "plan")
    same(selected["original_archive"], doc["admission/distribution"]["original_archive"], "distribution")
    same(selected["rebuild_record"], doc["admission/rebuild"]["record"], "rebuild")
    need(selected["request"]["sha256"] == PINS["request_sha256"]
         and plan["source_inventory"]["sha256"] == selected["source_inventory_sha256"]
         and digest(raw["admission/selection.json"]) == PINS["selection_sha256"], "selection")
    admission = members(raw, "admission")
    receipt = admission.pop("receipt.json")
    need(observer.admission._receipt(admission, native) == receipt
         and digest(receipt) == PINS["receipt_sha256"], "admission_receipt")
    # The archive has one receipt and two phase bindings. Reconstruct the
    # recording from the three observations before comparing either phase.
    observations = members(raw, "observer")
    recorded = observations.pop("receipt.json")
    rebuilt = observer._derive(observations, PINS, receipt)
    need(rebuilt == recorded and digest(rebuilt) == OBSERVER_SHA256
         and doc["observer/receipt"]["preflight_complete"] is True, "observer_receipt")
    state = doc["observer/before"]["status"]
    need(state["PPid"] == "1" and state["CapBnd"] == "0000000000000000"
         and state["NoNewPrivs"] == "1" and state["Seccomp"] == "2", "observer_status")


def check_phases(doc, raw):
    files = {path: C.binding(raw[path]) for path in PACKET_NAMES}
    common = dict(files=files, selection=C.binding(raw["selection.json"]), boundary=BOUNDARY)
    same(doc["handoff"], common, "handoff")
    for phase in ("record", "verify"):
        same(doc[phase], dict(common, phase=phase, preflight_exit=0, build=C.binding(raw["build.json"]),
                             receipt=files["observer/receipt.json"]), "phase")
    ctx, containers = doc["context"], doc["summary"]["containers"]
    need(type(containers) is list and len(containers) == 2 and containers[0] != containers[1]
         and all(re.fullmatch("[0-9a-f]{64}", cid) for cid in containers), "containers")
    expected = {key: C.binding(raw[key + ".json"]) for key in ("selection", "handoff", "record", "verify")}
    same(doc["summary"], dict(expected, profile=ctx["profile"], context=ctx, containers=containers,
         image_id=doc["selection"]["image_id"], receipts_identical=True, preflight_complete=True,
         incomplete_reasons=[], boundary=BOUNDARY), "summary")


def inspect(raw, meta):
    need(set(raw) == set(NAMES), "members")
    doc = {name.removesuffix(".json"): decode(value) for name, value in raw.items()}
    check_run(meta, doc, raw)
    sources = doc["selection"]["sources"]
    check_sources(sources)
    check_packets(doc, raw, check_build(doc))
    check_phases(doc, raw)
    return sources


def fresh_replay(raw):
    # Use only the verifier path. Temporary output names are fixed by the
    # two packet contracts. The archived job cannot supply a command or path.
    with tempfile.TemporaryDirectory(prefix="b2-observer-") as directory:
        root = Path(directory)
        prepare.prepare_directory(root / "request")
        for part, names in PACKETS.items():
            observer.packets.publish_packet(root / part, members(raw, part), expected_names=names)
        result = observer.verify(root / "observer", OBSERVER_SHA256, request_dir=root / "request",
                                 admission_dir=root / "admission", **PINS)
        need(result == raw["observer/receipt.json"], "fresh_replay")


def replay(directory, artifact_sha256, accepted_policy_sha256):
    archive, metadata = inputs(directory, artifact_sha256, accepted_policy_sha256)
    raw = contents(archive)
    sources = inspect(raw, decode(metadata))
    fresh_replay(raw)
    check_sources(sources)
    need(inputs(directory, artifact_sha256, accepted_policy_sha256) == (archive, metadata), "input_drift")
    elapsed = decode(raw["observer/after.json"])["boottime_ns"] - decode(raw["observer/before.json"])["boottime_ns"]
    return data.canonical({
        "record_type": "b2_preflight_preserved_result_verification_v0",
        "source_commit": COMMIT, "run_id": 52094174569, "run_attempt": 1, "artifact_id": 17970410358,
        "archive": C.binding(archive), "github_record": C.binding(metadata),
        "sources": C.binding(data.canonical(sources)), "source_count": len(sources),
        "members": {path: C.binding(value) for path, value in raw.items()},
        "accepted_policy_sha256": accepted_policy_sha256, "signature_evaluation_epoch": observer.admission.EPOCH,
        "original_inputs_rechecked": True, "observer_receipt_reconstructed": True,
        "recorded_phase_receipt_bindings_match": True, "recorded_interval_ns": elapsed,
        "boundary": dict(BOUNDARY, continuous_observation_established=False,
                         physical_execution_authenticated=False, runner_image_authenticated=False,
                         original_acquisition_authorized=False, owner_policy_adoption_verified=False,
                         step5c_complete=False)})


def verify(directory, artifact_sha256, accepted_policy_sha256):
    expected = directory / "verification_record_v0.json"
    reference = C.read_regular(expected, 16384)
    actual = replay(directory, artifact_sha256, accepted_policy_sha256)
    need(reference == actual == C.read_regular(expected, 16384), "verification_record")
    return actual


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--accepted-policy-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        raw = verify(DIRECTORY, args.artifact_sha256, args.accepted_policy_sha256)
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, OverflowError, zipfile.BadZipFile) as exc:
        print(getattr(exc, "code", "preserved_preflight_rejected"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
