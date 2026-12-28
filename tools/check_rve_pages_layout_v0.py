#!/usr/bin/env python3
"""Replay E06 for Link check #5291 entirely from preserved bytes."""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "preservation" / "rve_pages_layout_v0"
REPO = "HKati/pulse-release-gates-0.1"
LANDING = "pulsemech_root_landing.html"
TARGETS = ("diagnostics/", "paradox/core/v0/")
BINDING = "./diagnostics/pages_source_binding_v0.json"
HTML = tuple("./" + path + "index.html" for path in ("", *TARGETS))
FILES = ("18019645823.zip", "18046817927.zip", LANDING + ".txt",
         "observation.json", "verification.json")
MANIFEST_SHA256 = "ac71e8cb9d84a90c7a2103af21b4e470b4291e1dbd8ad879b7a36899a3ac59bf"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(result):
    return (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()


def read(path, limit):
    need(path.is_file() and not path.is_symlink(), "expected regular file " + path.name)
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    need(len(raw) <= limit, "oversize " + path.name)
    return raw


def selected_bytes(folder):
    need(folder.is_dir() and not folder.is_symlink(), "evidence directory")
    need({p.name for p in folder.iterdir()} == set(FILES) | {"SHA256SUMS"}, "file set")
    manifest = read(folder / "SHA256SUMS", 1024)
    need(digest(manifest) == MANIFEST_SHA256, "manifest identity")
    files = {f: read(folder / f, 600000) for f in FILES}
    expected = "".join(f"{digest(files[f])}  {f}\n" for f in sorted(files)).encode()
    need(manifest == expected, "file identity")
    return files


def git_id(kind, raw):
    header = f"{kind} {len(raw)}".encode() + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def tree(obj):
    need(obj["truncated"] is False, "incomplete Git tree")
    entries = obj["entries"]
    listing = {p: (oid, mode) for p, oid, mode in entries}
    need(len(entries) == len(listing), "duplicate Git path")
    data = b"".join(mode.lstrip("0").encode() + b" " + path.encode() +
                    b"\0" + bytes.fromhex(oid) for path, oid, mode in entries)
    need(git_id("tree", data) == obj["sha"], "Git tree identity")
    return listing


def read_tar(raw):
    # Keep archive members in memory. Require canonical paths and unique entries.
    seen, directories, selected = set(), set(), {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        for member in tar:
            name = member.name
            path = PurePosixPath(name)
            need(not path.is_absolute() and ".." not in path.parts and "\\" not in name
                 and name in (".", "./" + path.as_posix()), "TAR path")
            need(name not in seen, "duplicate TAR member")
            seen.add(name)
            if member.isdir():
                directories.add(name)
            else:
                need(member.isreg(), "TAR member type")
                if name in HTML or name == BINDING:
                    need(0 < member.size <= 131072, "selected member size")
                    selected[name] = tar.extractfile(member).read()
    need(set(selected) == set(HTML) | {BINDING}, "missing TAR evidence")
    parents = {".", "./diagnostics", "./paradox", "./paradox/core", "./paradox/core/v0"}
    need(parents <= directories, "missing TAR directory")
    return selected


def publication(files, item):
    meta, job, commit = item["api_artifact"], item["job"], item["commit"]
    run, aid = item["run_id"], meta["id"]
    source = meta["workflow_run"]
    need(job["run_id"] == source["id"] == run and source["repository_id"] == 1061766508,
         "run identity")
    need(source["head_sha"] == commit, "build source")
    need(job["status"] == "completed" and job["conclusion"] == item["conclusion"] == "success",
         "run result")
    steps = [s["name"] for s in job["steps"]
             if s["status"] == "completed" and s["conclusion"] == "success"]
    need(steps == ["Upload Pages artifact", "Deploy to GitHub Pages"], "publication steps")
    log = "\n".join(item["job_excerpt"])
    need(f'"artifact_id": {aid},' in log and f'"pages_build_version": "{commit}"' in log,
         "deploy selection")
    need(f"Artifact download URL: https://github.com/{REPO}/actions/runs/{run}/artifacts/{aid}"
         in log, "upload URL")
    raw = files[f"{aid}.zip"]
    need(len(raw) == meta["size_in_bytes"], "ZIP length")
    need("sha256:" + digest(raw) == meta["digest"] and
         "SHA256 digest of uploaded artifact is " + digest(raw) in log, "ZIP digest")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.namelist() == ["artifact.tar"], "archive layout")
        need(z.getinfo("artifact.tar").file_size == 6942720, "TAR size")
        parts = read_tar(z.read("artifact.tar"))
    binding = json.loads(parts.pop(BINDING))
    publisher = binding["publisher"]
    need(binding["schema"] == "PULSE_pages_source_binding_v0"
         and binding["authority_effect"] == "none", "binding scope")
    need(publisher["repository"] == REPO and publisher["run_id"] == run
         and publisher["run_attempt"] == 1, "publisher identity")
    need(publisher["source_sha"] == binding["upstream"]["head_sha"] == commit, "source binding")
    return parts, dict(run_id=run, job_id=job["id"], artifact_id=aid, zip_sha256=digest(raw),
                       source_commit=commit, source_tree=binding["upstream_tree_sha"])


def reconstruct(files):
    record = json.loads(files["observation.json"])
    check = record["link_check"]
    need(record["repo"] == REPO and check["id"] == 52276542604
         and check["job"] == 161666099493 and check["conclusion"] == "failure", "link check")
    root, docs = record["trees"]
    need(tree(root)["docs"] == (docs["sha"], "040000"), "docs tree")
    listing = tree(docs)
    landing = files[LANDING + ".txt"]
    need(listing[LANDING] == (git_id("blob", landing), "100644"), "landing blob")
    prior, subsequent = record["publications"]
    need(prior["commit"] != check["commit"] == subsequent["commit"], "commit binding")
    before, first = publication(files, prior)
    after, second = publication(files, subsequent)
    need(second["source_tree"] == root["sha"], "deployed tree")
    need(before == after and after["./index.html"] == landing, "HTML identity")
    need(b"<base" not in landing.lower(), "base override")
    witnesses = []
    need(len(check["lines"]) == len(TARGETS), "link check log coverage")
    for row, (folder, line) in enumerate(zip(TARGETS, check["lines"], strict=True), 234):
        need(folder.split("/")[0] not in listing, "unexpected source directory")
        need(f'href="{folder}"'.encode() in landing.splitlines()[row-1], "relative link")
        need(f"/docs/{folder.rstrip('/')} (at {row}:19) | File not found." in line, "log")
        need(prior["started"] < line.split()[0] < subsequent["started"], "observation order")
        target = folder + "index.html"
        witnesses.append(dict(href=folder, source_path="docs/" + target, source_exists=False,
                              published_path=target, published_exists="./" + target in after))
    return {
        "schema": "rve_pages_layout_verification_v0",
        "authority_effect": "none",
        "link_check_run": check["id"],
        "source_commit": check["commit"],
        "source_tree": root["sha"],
        "source_file": "docs/" + LANDING,
        "publications": [first, second],
        "html_identical_across_builds": before == after,
        "source_and_published_landing_identical": after["./index.html"] == landing,
        "html": {k: {"size_bytes": len(v), "sha256": digest(v)} for k, v in after.items()},
        "representation": "document_bytes_and_relative_href",
        "target": "regular_index_html_at_relative_directory_in_given_tree",
        "witnesses": witnesses,
        "representation_sufficient_for_target": not any(
            row["source_exists"] != row["published_exists"] for row in witnesses),
        "historical_public_http_response": "unestablished",
    }


def verify(folder=DATA):
    files = selected_bytes(folder)
    result = encode(reconstruct(files))
    need(result == files["verification.json"], "verification record")
    return result


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write(verify())
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
        print(f"Evidence check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
