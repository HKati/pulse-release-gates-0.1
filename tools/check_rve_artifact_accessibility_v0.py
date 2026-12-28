#!/usr/bin/env python3
"""Replay the fixed Link check #5291 observation using only local recorded bytes."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "preservation" / "rve_artifact_accessibility_v0"
REPO = "HKati/pulse-release-gates-0.1"
BASE = "https://github.com/" + REPO
RUNS = BASE + "/actions/runs/"
CHECK = 52276542604
A = (47545605275, 15943218446)
B = (39057898256, 12110163479)
REPORT = (CHECK, 18041782771)
SURVEY = "b2-runner-audit-source-survey-v0-47545605275-1.zip"
FILES = (SURVEY, "b2_upload_excerpt.txt", "github_capture.json",
         "lychee_job_excerpt.txt", "lychee_report_errors.txt", "verification.json")
MANIFEST_SHA256 = "d48f3cf11e5ad45a149286b723053370a7e793497874a30df035b91f9146c150"
REPORT_SHA256 = "0d635d2dbb442a72f332a24661f9ee38e27d04d83cb9c6e5429bcc13a7a3216b"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(result):
    return (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()


def read_file(path, limit):
    need(path.is_file() and not path.is_symlink(), "expected regular file " + path.name)
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    need(len(raw) <= limit, "oversize " + path.name)
    return raw


def selected_bytes(folder):
    need(folder.is_dir() and not folder.is_symlink(), "evidence directory")
    need({p.name for p in folder.iterdir()} == set(FILES) | {"SHA256SUMS"}, "file set")
    manifest = read_file(folder / "SHA256SUMS", 1024)
    need(digest(manifest) == MANIFEST_SHA256, "manifest identity")
    files = {f: read_file(folder / f, 131072) for f in FILES}
    expected = "".join(f"{digest(files[f])}  {f}\n" for f in sorted(files)).encode()
    need(manifest == expected, "file identity")
    return files


def member(raw, name, size):
    # Call only after authenticating the compressed bytes against the fixed pins.
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        need(archive.namelist() == [name], "archive members")
        need(archive.getinfo(name).file_size == size, "member length")
        return archive.read(name)


def url(key):
    return f"{RUNS}{key[0]}/artifacts/{key[1]}"


def listing_index(capture):
    need(capture["repository"] == REPO and capture["repository_id"] == 1061766508, "repository")
    by_run = {}
    for entry in capture["artifact_lists"]:
        run = entry["run_id"]
        need(run not in by_run, "duplicate run")
        need(entry["endpoint"] == f"actions/runs/{run}/artifacts?per_page=100", "list scope")
        response = entry["response"]
        items = response["artifacts"]
        need(len(items) == response["total_count"] <= 100, "incomplete listing")
        matched = {}
        for item in items:
            source = item["workflow_run"]
            need(source["id"] == run and source["repository_id"] == 1061766508, "artifact scope")
            need(item["id"] not in matched, "duplicate artifact")
            matched[item["id"]] = item
        by_run[run] = matched
    return by_run


def upload(key, lines, listings):
    item = listings[key[0]][key[1]]
    sha = item["digest"].removeprefix("sha256:")
    need(f"SHA256 digest of uploaded artifact is {sha}" in lines, "upload digest")
    need(f"Artifact download URL: {url(key)}" in lines, "upload URL")
    expected = (f"Artifact {item['name']} has been successfully uploaded! "
                f"Final size is {item['size_in_bytes']} bytes. Artifact ID is {key[1]}")
    need(expected in lines and item["expired"] is False, "upload identity")
    return sha


def observations(log, errors):
    # Join the compressed report's source positions to the timestamped job log.
    pattern = re.compile(r"\* \[404\] <(" + re.escape(RUNS)
                         + r"\d+/artifacts/\d+)> \(at (\d+:\d+)\) \| (.+)")
    positions = {}
    path = None
    for line in errors.splitlines():
        if line.startswith("### Errors in "):
            path = line.removeprefix("### Errors in ")
        match = pattern.fullmatch(line)
        if match:
            need(path and match.groups() not in positions, "report location")
            positions[match.groups()] = path

    event = re.compile(r"(\S+Z) \[404\] (" + re.escape(RUNS)
                       + r"(\d+)/artifacts/(\d+)) \(at (\d+:\d+)\) \| (.+)")
    seen = {}
    for line in log.splitlines():
        match = event.fullmatch(line)
        if not match:
            continue
        stamp, address, run, aid, loc, text = match.groups()
        key = (int(run), int(aid))
        message, _, redirect = text.partition(" | ")
        location = positions.pop((address, loc, message), None)
        need(location is not None, "log/report mismatch")
        if message == "Error (cached)":
            need(key in seen and not redirect, "orphan cache hit")
            seen[key]["cached_locations"].append(f"{location}:{loc}")
            continue
        need(key not in seen and message == "Rejected status code: 404 Not Found", "request")
        follow = (re.escape("Followed 1 redirect. Redirects: " + address)
                  + r" --\[(\d{3})\]--> " + re.escape(BASE)
                  + r"/suites/\d+/artifacts/" + aid)
        chain = re.fullmatch(follow, redirect)
        need(chain is not None, "redirect identity")
        seen[key] = dict(artifact_id=key[1], run_id=key[0], log_utc=stamp,
                         status_sequence=[int(chain[1]), 404],
                         location=f"{location}:{loc}", cached_locations=[])
    need(not positions and len(seen) == 40, "report coverage")
    return seen


def reconstruct(files):
    capture = json.loads(files["github_capture.json"])
    by_run = listing_index(capture)
    log = files["lychee_job_excerpt.txt"].decode()
    errors = files["lychee_report_errors.txt"].decode()
    observed = observations(log, errors)
    need(set(by_run) == {CHECK} | {k[0] for k in observed}, "listing coverage")
    need(upload(REPORT, log, by_run) == REPORT_SHA256, "report archive")

    raw = files[SURVEY]
    need(upload(A, files["b2_upload_excerpt.txt"].decode(), by_run) == digest(raw), "survey")
    need(len(raw) == by_run[A[0]][A[1]]["size_in_bytes"], "survey archive size")
    record = json.loads(member(raw, "survey.json", 1227))
    need(record["run_id"] == A[0] and record["run_attempt"] == 1, "survey run")
    need(record["source_commit"] == by_run[A[0]][A[1]]["workflow_run"]["head_sha"], "source")
    need(record["diagnostic_only"] is True and record["authority_effect"] == "none", "scope")

    counts = Counter()
    for (run, aid), row in observed.items():
        listed = aid in by_run[run]
        row["listed"] = listed
        if listed:
            need(by_run[run][aid]["expired"] is False, "expiry state")
        label = "listed" if listed else "unlisted"
        counts[label + "_ids"] += 1
        counts[label + "_locations"] += 1 + len(row["cached_locations"])
    left, right = observed[A], observed[B]
    equal = left["status_sequence"] == right["status_sequence"]
    distinct = left["listed"] != right["listed"]
    need(equal and distinct and left["listed"], "no A/B witness")
    return {
        "schema": "rve_artifact_accessibility_verification_v0",
        "link_check_run": CHECK, "run_attempt": 1,
        "representation": "uncached_http_status_sequence",
        "target": "artifact_id_in_later_captured_run_listing",
        "witness_artifact_ids": [A[1], B[1]],
        "status_sequence_sufficient_for_target": not (equal and distinct),
        "survey_zip_sha256": digest(raw),
        "presence_at_http_request_time": "not_established_by_status",
        "http_failure_cause": "undetermined",
        "authority_effect": "none",
        "counts": dict(counts),
        "observations": [observed[k] for k in sorted(observed)],
    }


def verify(folder=DATA, report_zip=None):
    files = selected_bytes(folder)
    if report_zip is not None:
        raw = read_file(report_zip, 3747)
        need(digest(raw) == REPORT_SHA256, "original Lychee ZIP identity")
        report = member(raw, "lychee_report.md", 23202)
        prefix, separator, _ = report.partition(b"## Redirects per input")
        need(separator and prefix == files["lychee_report_errors.txt"], "report prefix")
    result = encode(reconstruct(files))
    need(result == files["verification.json"], "verification record")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-zip", type=Path, help="also check a local copy of artifact 18041782771")
    args = parser.parse_args()
    try:
        result = verify(report_zip=args.report_zip)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f"Evidence check failed: {exc}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
