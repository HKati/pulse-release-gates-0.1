#!/usr/bin/env python3
"""Replay the two paired cases and reconcile all error locations in Link check 5291."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tarfile
import zipfile

TOOLS = Path(__file__).resolve().parent
DATA = TOOLS.parent / "preservation" / "rve_link_check_5291_v0"
MANIFEST = "3bc68bbee3e64fd1d3f92403c7757f9a9f8a956c429fc4065cf1f6c62a68f59f"
CASES = ("E01", "E02", "E03", "E04", "E05", "E06")
SOURCES = ("external_inputs.json", "follow_up.json", "verification.json")
EVENT = re.compile(r"(\S+Z) \[(\w+)\] (\S+) \(at (\d+:\d+)\) \| (.+)")
ERROR = re.compile(r"\* \[(\w+)\] <([^>]+)> \(at (\d+:\d+)\) \| (.+)")


def load_checker(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


artifact = load_checker("check_rve_artifact_accessibility_v0")
pages = load_checker("check_rve_pages_layout_v0")
need = artifact.need


def selected(folder):
    need(folder.is_dir() and not folder.is_symlink(), "study directory")
    need({f.name for f in folder.iterdir()} == set(SOURCES) | {"SHA256SUMS"}, "study file set")
    manifest = artifact.read_file(folder / "SHA256SUMS", 512)
    need(artifact.digest(manifest) == MANIFEST, "study inventory")
    raw = {name: artifact.read_file(folder / name, 65536) for name in SOURCES}
    need(manifest == "".join(f"{artifact.digest(raw[n])}  {n}\n" for n in SOURCES).encode(),
         "study file identity")
    return raw


def debian(path, info):
    ref = info["archive"]
    raw = artifact.read_file(path, ref["size_bytes"])
    need(len(raw) == ref["size_bytes"] and artifact.digest(raw) == ref["sha256"], "Debian archive")
    need(hashlib.sha1(raw).hexdigest() == ref["sha1"], "Snapshot SHA-1")
    member = info["member"]
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        matches = [m for m in archive if m.name == member["name"]]
        need(len(matches) == 1 and matches[0].isreg(), "Debian member")
        need(matches[0].size == member["size_bytes"], "Debian member length")
        need(artifact.digest(archive.extractfile(matches[0]).read()) == member["sha256"], "Debian member bytes")


def reconcile(report, groups, snippets, follow):
    # The report groups locations by source file. Job lines carry timestamps.
    events = {}
    for case, lines in groups:
        for line in lines:
            m = EVENT.fullmatch(line)
            need(m is not None, "malformed event")
            stamp, status, url, loc, text = m.groups()
            key = (status, url, loc, text.split(" | ", 1)[0])
            need(key not in events, "duplicate event")
            events[key] = (case, stamp)

    excerpts = {entry["path"]: entry["lines"] for entry in snippets}
    doi = follow["E03"]["doi_url"]
    need(doi in excerpts["README.md"]["1584"] and doi in excerpts["docs/index.html"]["134"],
         "DOI destination")
    results = {case: [] for case in CASES}
    source = None
    for line in report.splitlines():
        if line.startswith("### Errors in "):
            source = line.removeprefix("### Errors in ")
        elif line.startswith("* "):
            match = ERROR.fullmatch(line)
            need(match is not None and source and match.groups() in events, "report/event join")
            status, url, loc, message = match.groups()
            case, stamp = events.pop(match.groups())
            if case in CASES[1:5]:
                need(url in excerpts[source][loc.split(":")[0]], "source location")
            results[case].append((url, message == "Error (cached)", stamp))
    need(not events, "unreported event")
    count = {}
    for case, entries in results.items():
        fresh = {url: stamp for url, cached, stamp in entries if not cached}
        need(len(fresh) == sum(not cached for _, cached, _ in entries), "duplicate request")
        need(all(url in fresh and stamp > fresh[url] for url, cached, stamp in entries if cached),
             "cache order")
        count[case] = {"locations": len(entries), "distinct_addresses": len(fresh),
                       "cached_repeats": len(entries) - len(fresh)}
    need({row[0] for row in results["E02"]} == {follow["E02"]["url"]}, "ORCID identity")
    return count


def reconstruct(inputs, follow, left, right, debian_tar=None):
    artifacts = artifact.selected_bytes(left)
    layout = pages.selected_bytes(right)
    first, last = artifact.reconstruct(artifacts), pages.reconstruct(layout)
    need(artifact.encode(first) == artifacts["verification.json"] and
         pages.encode(last) == layout["verification.json"], "paired receipts")
    capture = json.loads(artifacts["github_capture.json"])
    runs = [r for r in capture["runs"] if r["id"] == artifact.CHECK]
    need(len(runs) == 1, "link check identity")
    run = runs[0]
    link = json.loads(layout["observation.json"])["link_check"]
    need(inputs["repository"] == artifact.REPO and inputs["run_id"] == link["id"] == run["id"]
         and inputs["commit"] == link["commit"] == run["head_sha"]
         and inputs["job_id"] == link["job"] and link["conclusion"] == run["conclusion"]
         and run["run_number"] == 5291 and run["run_attempt"] == 1, "source binding")
    need(follow["authority_effect"] == "none", "observation scope")
    if debian_tar is not None:
        debian(debian_tar, follow["E04"])

    external = {"orcid.org": "E02", "doi.org": "E03", "sources.debian.org": "E04",
                "www.cs.virginia.edu": "E05"}
    groups = {case: [] for case in CASES}
    for line in inputs["log_lines"]:
        m = EVENT.fullmatch(line)
        need(m is not None, "external event")
        address = m.group(3).split("/")
        need(len(address) >= 4 and address[0] == "https:" and address[2] in external,
             "external address")
        groups[external[address[2]]].append(line)
    groups["E06"] = link["lines"]
    log = artifacts["lychee_job_excerpt.txt"].decode().splitlines()
    groups["E01"] = [line for line in log if EVENT.fullmatch(line)]
    report = artifacts["lychee_report_errors.txt"].decode()
    counts = reconcile(report, groups.items(), inputs["source_excerpts"], follow)
    totals = dict(sum((Counter(row) for row in counts.values()), Counter()))
    need(totals == {"locations": 54, "distinct_addresses": 46, "cached_repeats": 8},
         "error totals")
    return {
        "schema": "rve_link_check_5291_verification_v0", "run": run["id"], "attempt": 1,
        "source_commit": run["head_sha"], "recorded_conclusion": run["conclusion"],
        "cases": counts, "totals": totals, "authority_effect": "none",
        "paired_cases": {key: {"representation": record["representation"],
                               "target": record["target"], "sufficient": record[flag]}
                         for key, record, flag in (
                             ("E01", first, "status_sequence_sufficient_for_target"),
                             ("E06", last, "representation_sufficient_for_target"))},
        "later_observations": ["E02", "E03", "E04", "E05"],
        "follow_up_scope": "recorded_fields_only_in_default_replay",
        "live_network_state": "not_tested",
        "historical_public_http_response": last["historical_public_http_response"],
    }


def verify(folder=DATA, left=artifact.DATA, right=pages.DATA, debian_tar=None):
    files = selected(folder)
    result = reconstruct(json.loads(files["external_inputs.json"]),
                         json.loads(files["follow_up.json"]), left, right, debian_tar)
    raw = artifact.encode(result)
    need(raw == files["verification.json"], "study receipt")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--debian-tar", type=Path, help="also check a local devscripts_2.26.15.tar.xz")
    args = parser.parse_args()
    try:
        result = verify(debian_tar=args.debian_tar)
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
        print(f"Evidence check failed: {exc}", file=sys.stderr)
        return 1
    if args.debian_tar:
        print("Verified local Debian archive and debrebuild.pl bytes.", file=sys.stderr)
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
