#!/usr/bin/env python3
"""Verify the preserved B2 PID namespace control from run 52545395148/1.

Read one pinned service ZIP entirely in memory. Replay recorded observations
without starting a process, looking up a recorded PID or querying GitHub.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path
import sys
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_pid_namespace_v0 as S

C = S.C
RUN_ID = 52545395148
JOB_ID = 162573692766
ARTIFACT_ID = 18155660054
COMMIT = "d9b25bef92f36373c6ed0c8175eba9f2ff9345b1"
DIRECTORY = (C.ROOT / "preservation/required_gate_idempotence_containment_entry_pid_namespace_v0"
             / "run_52545395148_attempt_1")
ARCHIVE = "b2-pid-namespace-52545395148-1.zip"
ARTIFACT_SHA256 = "92cdd300bf2d48d274f52bd3f4f5db2e2a2e1c9c29b480db4d8b9336e7d6ee8a"
METADATA_SHA256 = "a72943f8ce9068772ca132804480413ee5548fb8fecb15a3ad5c1b0626432421"
SOURCE_SHA256 = "232fcd3475236e5f7e673925f492ff9dbecf3f3ddc1c47282660aae3954acc36"
RUN_SHA256 = "5b0d7ff60eb21a15f4cadce0e6572d3febc9e984c2f8dfd18abb542f190e69c6"
RECEIPT_SHA256 = "20a544ea2413411f6d90c4642196093e5c77d0dc7f22c7669ff294c85eb8c2f8"
RECEIPTS = ("packet/receipt.json", "record.json", "verified.json")
# Keep the observed service order, including events before receipt.
ORDER = ("diagnostic.json", "packet/events.json", "packet/receipt.json",
         "record.json", "run.json", "verified.json")
SIZES = {"diagnostic.json": 0, "packet/events.json": 7994, "run.json": 871,
         **dict.fromkeys(RECEIPTS, 1764)}


def need(condition, reason):
    C.need(condition, "preserved_pid_namespace_" + reason)


def inputs(directory, artifact_sha256):
    # Select compressed bytes before decoding any archive-controlled data.
    need(artifact_sha256 == ARTIFACT_SHA256, "artifact_selection")
    archive = C.read_regular(directory / ARCHIVE, 5215)
    metadata = C.read_regular(directory / "github_record_v0.json", 8192)
    need(len(archive) == 5215 and S.sha(archive) == ARTIFACT_SHA256, "archive")
    need(S.sha(metadata) == METADATA_SHA256, "metadata")
    return archive, metadata


def contents(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        rows = archive.infolist()
        need(tuple(row.filename for row in rows) == ORDER
             and not archive.comment and rows[0].header_offset == 0, "inventory")
        for row in rows:
            need(row.orig_filename == row.filename and not row.extra and not row.comment
                 and row.flag_bits == 8 and row.create_system == 3 and row.external_attr >> 16 == 0o100600
                 and row.compress_type == zipfile.ZIP_DEFLATED
                 and row.file_size == SIZES[row.filename], "zip_entry")
        return {row.filename: archive.read(row) for row in rows}


def check_service(meta, context):
    run, job, artifact = meta["workflow_run"], meta["job"], meta["artifact"]
    log = meta["log_observations"]
    need(meta["record_type"] == "b2_pid_namespace_github_metadata_projection_v0"
         and meta["repository"] == {"id": 1061766508, "full_name": S.REPO}
         and run["id"] == job["run_id"] == RUN_ID and job["id"] == JOB_ID
         and run["head_sha"] == job["head_sha"] == COMMIT and run["head_branch"] == "main"
         and run["workflow_id"] == 473062817 and run["path"] == S.WORKFLOW
         and run["name"] == "B2 PID namespace control v0"
         and run["event"] == "workflow_dispatch" and job["name"] == "control"
         and run["actor"] == run["triggering_actor"] == "HKati"
         and len(job["steps"]) == 7 and all(row["status"] == "completed" and row["conclusion"] == "success"
                                           for row in (run, job, *job["steps"])), "run")
    S.same([run["run_attempt"], job["run_attempt"], run["run_number"]], [1, 1, 1], "attempt")
    S.same(artifact["workflow_run"], dict(id=RUN_ID, repository_id=1061766508, head_repository_id=1061766508,
           head_sha=COMMIT, head_branch="main"), "artifact_run")
    need(artifact["id"] == ARTIFACT_ID and artifact["name"] + ".zip" == ARCHIVE
         and artifact["size_in_bytes"] == 5215 and artifact["digest"] == "sha256:" + ARTIFACT_SHA256
         and log["upload_sha256"] == ARTIFACT_SHA256 and log["source_sha256"] == SOURCE_SHA256
         and log["run_sha256"] == RUN_SHA256 and log["receipt_sha256"] == RECEIPT_SHA256, "service")
    S.check_run(context, SOURCE_SHA256, RUN_SHA256)
    need(log["runner_image"] == "ubuntu-24.04" and log["runner_image_version"] == context["ImageVersion"]
         and context["GITHUB_SHA"] == COMMIT and context["GITHUB_RUN_ID"] == str(RUN_ID)
         and context["GITHUB_RUN_NUMBER"] == str(run["run_number"]), "context")
    need(S.sha(C.canonical(meta)) == METADATA_SHA256, "projection")


def inspect(raw, meta):
    need(set(raw) == set(SIZES) and raw["diagnostic.json"] == b"", "members")
    context = C.parse(raw["run.json"], 4096)
    need(C.canonical(context) == raw["run.json"], "context_bytes")
    check_service(meta, context)
    observations = C.parse(raw["packet/events.json"], 32768)
    S.same(observations["run"], context, "preserved_run")
    # Derive the receipt from the original observations, independently of
    # all three stored copies. The run pin also binds the embedded context.
    rebuilt = S.derive(raw["packet/events.json"], SOURCE_SHA256, RUN_SHA256)
    need(S.sha(rebuilt) == RECEIPT_SHA256 and all(raw[name] == rebuilt for name in RECEIPTS), "receipt")
    receipt = C.parse(rebuilt, 4096)
    need(receipt["prediction"] == S.PREDICTION and receipt["prediction_matched_in_record"] is True
         and receipt["terminal_wait_count"] == 4 and receipt["tracer_notifications"] == ["C", "B"]
         and receipt["adoptions"] == ["B"] and receipt["outer_parent_waits"] == ["A", "B"]
         and receipt["retired_at_B_offer"] == ["C"] and receipt["retired_handles"] == ["A", "B", "C"]
         and receipt["outstanding_tasks"] == 0, "observed_order")
    return receipt


def compare_observations(events):
    """Project the two measured samples from this run, without using receipt labels."""
    need(len(events) == 23 and [e["seq"] for e in events] == list(range(23)), "sequence")
    values = [e["value"] for e in events]
    tasks = values[11]["tasks"]
    names = {task["pid"]: role for role, task in tasks.items()}
    waits = [[e["seq"], names.get(e["value"]["waited_pid"])] for e in events if e["kind"] == "wait"]
    S.same(waits, [[14, "C"], [17, "B"], [19, "A"], [20, "B"]], "outer_waits")
    b, c = tasks["B"], tasks["C"]
    S.same([b["nspid"], c["nspid"]], [[b["pid"], 1], [c["pid"], 2]], "observed_pids")
    S.same([events[15]["kind"], values[15]["pid"], values[15]["signal"], values[15]["result"]],
           ["signal_B", b["pid"], 9, 0], "intervention")
    need(events[16]["kind"] == "inner_exit" and values[16]["offered"]["pid"] == b["pid"]
         and events[14]["ns"] < events[15]["ns"] < events[16]["ns"] < events[17]["ns"], "offer_order")
    S.same(values[16]["offered"], values[17]["offered"], "same_offer")
    first = values[14]["after"]
    second = values[16]["child"]
    need(first["state"] == "Z" and first["ppid"] == b["pid"] and first["tracer"] == 0, "zombie")
    S.same(first["pidfd"], c["pidfd"], "live_handle")
    S.same(second["pidfd"], dict(c["pidfd"], pid=-1, ns_pid=[-1]), "retired_handle")

    # Label the retained and retired states by the PID fields above.
    # Evaluate the candidate distinguishing bit separately from those fields.
    samples = (first, second)
    coarse = [[bool(v["poll"] & 1), v["peek"]["errno"]] for v in samples]
    hangup = [bool(v["poll"] & 16) for v in samples]
    S.same(coarse, [[True, 10], [True, 10]], "readable_and_echild")
    S.same(hangup, [False, True], "hangup")
    S.same([v["poll"] for v in samples], [1, 17], "poll_masks")
    return dict(sample_indices=[14, 16], terminal_offer_consumed_at=17, outer_waits=waits,
                handle=[c["pidfd"]["device"], c["pidfd"]["inode"]],
                pid_fields=[[v["pidfd"]["pid"], v["pidfd"]["ns_pid"]] for v in samples],
                readable_and_wait_errno=coarse, hangup=hangup,
                sample_interval_ns=events[16]["ns"]-events[14]["ns"])


def replay(directory, artifact_sha256):
    archive, metadata = inputs(directory, artifact_sha256)
    S.check_source(SOURCE_SHA256)
    raw = contents(archive)
    receipt = inspect(raw, C.parse(metadata, 8192))
    comparison = compare_observations(C.parse(raw["packet/events.json"], 32768)["events"])
    S.check_source(SOURCE_SHA256)
    need(inputs(directory, artifact_sha256) == (archive, metadata), "input_drift")
    return C.canonical({
        "record_type": "b2_pid_namespace_preserved_result_verification_v0",
        "source_commit": COMMIT, "source_sha256": SOURCE_SHA256,
        "run_id": RUN_ID, "run_attempt": 1, "job_id": JOB_ID, "artifact_id": ARTIFACT_ID,
        "archive": C.binding(archive), "github_record": C.binding(metadata),
        "members": {path: C.binding(value) for path, value in raw.items()},
        "run_sha256": RUN_SHA256, "receipt_sha256": RECEIPT_SHA256, "receipt_reconstructed": True,
        "event_count": receipt["event_count"], "terminal_wait_count": receipt["terminal_wait_count"],
        "tracer_notifications": receipt["tracer_notifications"],
        "adoptions": receipt["adoptions"], "outer_parent_waits": receipt["outer_parent_waits"],
        "retired_at_B_offer": receipt["retired_at_B_offer"], "retired_handles": receipt["retired_handles"],
        "outstanding_tasks": receipt["outstanding_tasks"], "prediction": receipt["prediction"],
        "prediction_matched_in_record": receipt["prediction_matched_in_record"],
        "observation_pair": comparison,
        "setup_ns": receipt["setup_ns"], "cleanup_ns": receipt["cleanup_ns"],
        "original_subreaper": receipt["original_subreaper"],
        "authored_control_complete": receipt["authored_control_complete"],
        "boundary": receipt["boundary"],
    })


def verify(directory, artifact_sha256):
    reference = directory / "verification_record_v0.json"
    expected = C.read_regular(reference, 8192)
    actual = replay(directory, artifact_sha256)
    need(expected == actual == C.read_regular(reference, 8192), "verification_record")
    return actual


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--artifact-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        report = verify(DIRECTORY, args.artifact_sha256)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RuntimeError,
            zipfile.BadZipFile, zlib.error, EOFError) as exc:
        print(getattr(exc, "code", "preserved_pid_namespace_rejected"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
