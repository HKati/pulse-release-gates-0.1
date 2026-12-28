#!/usr/bin/env python3
"""Verify the preserved B2 traced cleanup control from run 52278846971/1.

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
import check_required_gate_idempotence_containment_entry_traced_cleanup_v0 as S

C = S.C
RUN_ID = 52278846971
JOB_ID = 161673782079
ARTIFACT_ID = 18042769657
COMMIT = "18b224b0f635c9cf7956db45afea4834117c45ae"
DIRECTORY = (C.ROOT / "preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0"
             / "run_52278846971_attempt_1")
ARCHIVE = "b2-traced-cleanup-52278846971-1.zip"
ARTIFACT_SHA256 = "b50f3fa792687f4da46e317955f40b549116f9c7916c2b1cdfe264723d6e7e3b"
METADATA_SHA256 = "47d589bec1c66ad3a576557c38cd41fe03f8b4dd23cdf31b2ece4a0165a6ccb9"
SOURCE_SHA256 = "689d8e3bbbea3a6aef64d4f6751f69234ce6588690a2bbb2e02e2822148ebf29"
RUN_SHA256 = "5f7a002fa51d735c77aeca82615fc74a32853fa98474fa1897369796eaf90c73"
RECEIPT_SHA256 = "152165fc4942ed607b8c84daecf69812de1f52c85ef0e9d237a5d4dc9add187c"
RECEIPTS = ("packet/receipt.json", "record.json", "verified.json")
# Keep the observed service order, including receipt before events.
ORDER = ("diagnostic.json", "packet/receipt.json", "packet/events.json",
         "record.json", "run.json", "verified.json")
SIZES = {"diagnostic.json": 0, "packet/events.json": 6351, "run.json": 873,
         **dict.fromkeys(RECEIPTS, 1524)}


def need(condition, reason):
    C.need(condition, "preserved_traced_cleanup_" + reason)


def inputs(directory, artifact_sha256):
    # Select compressed bytes before decoding any archive-controlled data.
    need(artifact_sha256 == ARTIFACT_SHA256, "artifact_selection")
    archive = C.read_regular(directory / ARCHIVE, 4757)
    metadata = C.read_regular(directory / "github_record_v0.json", 8192)
    need(len(archive) == 4757 and S.sha(archive) == ARTIFACT_SHA256, "archive")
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
    need(meta["record_type"] == "b2_traced_cleanup_github_metadata_projection_v0"
         and meta["repository"] == {"id": 1061766508, "full_name": S.REPO}
         and run["id"] == job["run_id"] == RUN_ID and job["id"] == JOB_ID
         and run["head_sha"] == job["head_sha"] == COMMIT and run["head_branch"] == "main"
         and run["workflow_id"] == 471389129 and run["path"] == S.WORKFLOW
         and run["event"] == "workflow_dispatch" and job["name"] == "control"
         and run["actor"] == run["triggering_actor"] == "HKati"
         and len(job["steps"]) == 7 and all(row["status"] == "completed" and row["conclusion"] == "success"
                                           for row in (run, job, *job["steps"])), "run")
    S.same([run["run_attempt"], job["run_attempt"], run["run_number"]], [1, 1, 1], "attempt")
    S.same(artifact["workflow_run"], dict(id=RUN_ID, repository_id=1061766508, head_repository_id=1061766508,
           head_sha=COMMIT, head_branch="main"), "artifact_run")
    need(artifact["id"] == ARTIFACT_ID and artifact["name"] + ".zip" == ARCHIVE
         and artifact["size_in_bytes"] == 4757 and artifact["digest"] == "sha256:" + ARTIFACT_SHA256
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
    need(receipt["terminal_wait_count"] == 5 and receipt["tracer_notifications"] == ["C", "B"]
         and receipt["adoptions"] == ["C", "B"] and receipt["reaped"] == ["C", "A", "B"],
         "observed_order")
    return receipt


def replay(directory, artifact_sha256):
    archive, metadata = inputs(directory, artifact_sha256)
    S.check_source(SOURCE_SHA256)
    raw = contents(archive)
    receipt = inspect(raw, C.parse(metadata, 8192))
    S.check_source(SOURCE_SHA256)
    need(inputs(directory, artifact_sha256) == (archive, metadata), "input_drift")
    return C.canonical({
        "record_type": "b2_traced_cleanup_preserved_result_verification_v0",
        "source_commit": COMMIT, "source_sha256": SOURCE_SHA256,
        "run_id": RUN_ID, "run_attempt": 1, "job_id": JOB_ID, "artifact_id": ARTIFACT_ID,
        "archive": C.binding(archive), "github_record": C.binding(metadata),
        "members": {path: C.binding(value) for path, value in raw.items()},
        "run_sha256": RUN_SHA256, "receipt_sha256": RECEIPT_SHA256, "receipt_reconstructed": True,
        "event_count": receipt["event_count"], "terminal_wait_count": receipt["terminal_wait_count"],
        "tracer_notifications": receipt["tracer_notifications"],
        "adoptions": receipt["adoptions"], "reaped": receipt["reaped"],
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
        print(getattr(exc, "code", "preserved_traced_cleanup_rejected"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
