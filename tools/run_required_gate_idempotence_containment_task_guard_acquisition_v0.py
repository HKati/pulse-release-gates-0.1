#!/usr/bin/env python3
"""Bound one retained GitHub job around a separately approved guard attempt.

Preparation and context inspection are read-only. Only ``await-and-run`` can
invoke the unchanged native adapter, in one disposable subprocess, after a
later completed owner decision was retrieved from the GitHub control plane.
No response field authenticates itself: this controller supplies authenticated
HTTPS retrieval; the independent checker reconstructs recorded relationships.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import selectors
import signal
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_task_guard_carrier_v0 as carrier

ROOT = Path(__file__).resolve().parents[1]
PREPARE_ACK = "PREPARE_CONTAINMENT_TASK_GUARD_REVIEW_ONLY"
API_ROOT = "https://api.github.com"
API_PREFIX = "/repos/" + carrier.REPOSITORY
REPOSITORY_ID = 1061766508
POLL_SECONDS = 30
MAX_POLLS = 245
MAX_RUNS = 1000
MAX_DECISIONS = 32
DECISION_ZIP_LIMIT = 1024 * 1024
REVIEW_ZIP_LIMIT = 16 * 1024 * 1024
LOG_LIMIT = 1024 * 1024
NATIVE_SECONDS = 300
CHECK_SECONDS = 300
MINIMAL_ENVIRONMENT = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "TZ": "UTC"}
SELECTION_TOOL = "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py"
SELECTION_CHECKER = "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py"
NATIVE_ADAPTER = "tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py"
ATTEMPT_CHECKER = "tools/check_required_gate_idempotence_containment_task_guard_attempt_v0.py"
_CODE = re.compile(r"[a-z][a-z0-9_]{0,127}\Z")


def need(condition, code):
    carrier.need(condition, code)


def failure_code(exc):
    value = getattr(exc, "code", None)
    return value if type(value) is str and _CODE.fullmatch(value) else "guard_carrier_controller_failed"


def _now():
    return int(time.time())


def _root(path):
    result = Path(path).absolute()
    need(result.is_absolute() and ".." not in result.parts and result.resolve(strict=True) == result,
         "packet_path")
    need(result != ROOT and ROOT not in result.parents, "packet_inside_checkout")
    info = result.stat()
    need(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
         and stat.S_IMODE(info.st_mode) == 0o700, "packet_ownership")
    return result


def _directory(packet, name):
    carrier.relative_path(name)
    path = packet / name
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
    descriptors = [os.open(packet, flags)]
    try:
        for component in Path(name).parts:
            try:
                os.mkdir(component, 0o700, dir_fd=descriptors[-1])
            except FileExistsError:
                pass
            descriptors.append(os.open(component, flags, dir_fd=descriptors[-1]))
            info = os.fstat(descriptors[-1])
            need(stat.S_IMODE(info.st_mode) == 0o700 and info.st_uid == os.geteuid(), "output_directory")
        need(path.resolve(strict=True) == path, "output_directory_path")
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
    return path


def _write(packet, name, value, maximum=carrier.CONTROL_LIMIT):
    carrier.relative_path(name)
    if "/" in name:
        _directory(packet, str(Path(name).parent))
    carrier.write_new(packet / name, value if type(value) is bytes else carrier.canonical(value), maximum=maximum)


def _read(packet, name, maximum=carrier.CONTROL_LIMIT):
    carrier.relative_path(name)
    return carrier.read_file(packet / name, maximum)


def _json(packet, name):
    return carrier.parse(_read(packet, name), require_canonical=True)


def _python():
    path = Path(sys.executable).resolve(strict=True)
    raw = carrier.read_file(path, 64 * 1024 * 1024)
    return {"path": str(path), **carrier.binding(raw)}


def _command(tool, *arguments):
    return [_python()["path"], "-I", "-B", str(ROOT / tool), *map(str, arguments)]


def _context(environ=None, expected_source=None):
    env = os.environ if environ is None else environ
    origin = carrier.origin_from_environment(env)
    need(env.get("GITHUB_REPOSITORY_ID") == str(REPOSITORY_ID), "repository_id")
    need(env.get("PULSE_GUARD_ACQUISITION_ACKNOWLEDGEMENT") == PREPARE_ACK,
         "preparation_acknowledgement")
    if expected_source is not None:
        need(expected_source == origin["source_commit"], "expected_source")
    return origin


def run_process(command, *, packet, label, timeout, environment=None):
    """Drain bounded outputs and end a disposable process group on timeout.

The caller consumes its one native invocation before entering this function.
There is no retry. In particular, killing a timed-out native observer is not
reported as successful cleanup or qualification.
"""
    need(type(timeout) is int and 0 < timeout <= CHECK_SECONDS, "process_timeout")
    need(re.fullmatch(r"[a-z0-9-]{1,64}", label) is not None, "log_label")
    env = dict(MINIMAL_ENVIRONMENT if environment is None else environment)
    need(env == MINIMAL_ENVIRONMENT, "subprocess_environment")
    logs = _directory(packet, "logs")
    descriptors = {}
    process = None
    selector = selectors.DefaultSelector()
    deadline = time.monotonic() + timeout
    reason = None
    try:
        for name in ("stdout", "stderr"):
            path = logs / (label + "." + name)
            descriptors[name] = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                                        os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   close_fds=True, start_new_session=True)
        totals = {"stdout": 0, "stderr": 0}
        for name in totals:
            stream = getattr(process, name)
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ, name)
        while selector.get_map() or process.poll() is None:
            if time.monotonic() >= deadline:
                reason = reason or "guard_carrier_process_timeout"
            if reason is not None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=10)
                break
            for key, _ in selector.select(min(0.25, max(0, deadline - time.monotonic()))):
                block = os.read(key.fileobj.fileno(), 65536)
                if not block:
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
                    continue
                name = key.data
                remaining = max(0, LOG_LIMIT - totals[name])
                chunk = block[:remaining]
                view = memoryview(chunk)
                while view:
                    count = os.write(descriptors[name], view)
                    need(count > 0, "log_short_write")
                    view = view[count:]
                totals[name] += len(block)
                if totals[name] > LOG_LIMIT:
                    reason = "guard_carrier_process_output_limit"
        code = process.wait(timeout=10)
        if reason is not None:
            _write(packet, "logs/" + label + ".failure.json", {"failure": reason, "exit_code": code})
            return 124 if reason.endswith("timeout") else 125
        return code
    finally:
        selector.close()
        if process is not None:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=10)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
        for fd in descriptors.values():
            os.fsync(fd)
            os.close(fd)


def _inputs(packet):
    import prepare_required_gate_idempotence_containment_task_guard_acquisition_v0 as admission
    value = _json(packet, "review/prerequisite-admission.json")
    admission.verify_admission(value, value["source_commit"])
    for member, field in (("build_record.json", "build_record_sha256"),
                          ("probe.elf", "probe_sha256"), ("policy.json", "policy_sha256")):
        need(carrier.binding(_read(packet, "review/" + member))["sha256"] == value[field],
             "admitted_input_binding")
    return value


def _input_arguments(packet, admitted):
    return ["--build-record", packet / "review/build_record.json",
            "--expected-build-record-sha256", admitted["build_record_sha256"],
            "--probe", packet / "review/probe.elf",
            "--expected-probe-sha256", admitted["probe_sha256"],
            "--policy", packet / "review/policy.json",
            "--accepted-policy-sha256", admitted["policy_sha256"]]


def _source_checkout(packet, origin, stage, runner):
    """Check the reviewed checkout without changing Git or repository files."""
    for label, arguments, expected in (
            ("head", ["rev-parse", "HEAD"], (origin["source_commit"] + "\n").encode("ascii")),
            ("status", ["status", "--porcelain=v1", "--untracked-files=all"], b"")):
        log = "source-" + stage + "-" + label
        code = runner(["/usr/bin/git", "-C", str(ROOT), *arguments], packet=packet,
                      label=log, timeout=30)
        need(code == 0 and _read(packet, "logs/" + log + ".stdout") == expected,
             "checkout_changed")


def _finish(packet, origin, *, status="incomplete", phase="preparation", failure="guard_carrier_prefix_incomplete",
            adapter_invocation_count=0, adapter_exit_code=None, checker_exit_codes=None,
            control_plane_revalidated=False, context_rechecked=False, selected_decision_run_id=None,
            decision_observation_completed_at=None, now=_now):
    files = carrier.read_directory_packet(packet)
    record = carrier.make_acquisition_record(origin=origin, status=status, phase=phase, failure=failure,
        adapter_invocation_count=adapter_invocation_count, adapter_exit_code=adapter_exit_code,
        checker_exit_codes=[] if checker_exit_codes is None else checker_exit_codes,
        control_plane_revalidated=control_plane_revalidated, context_rechecked=context_rechecked,
        finished_at=now(), files=files, selected_decision_run_id=selected_decision_run_id,
        decision_observation_completed_at=decision_observation_completed_at)
    _write(packet, "acquisition.json", record)
    return record


def preserve_prefix(packet, *, expected_source, environ=None, now=_now):
    packet = _root(packet)
    if (packet / "acquisition.json").exists():
        carrier.validate_acquisition_record(_json(packet, "acquisition.json"))
        return
    origin = _context(environ, expected_source)
    consumed = int((packet / "invocation.json").exists())
    _finish(packet, origin, phase="native" if consumed else "preparation",
            adapter_invocation_count=consumed, now=now)


def prepare(packet, *, expected_source, job_started_at, environ=None, runner=run_process, now=_now):
    packet = _root(packet)
    origin = _context(environ, expected_source)
    need(not (packet / "state.json").exists() and not (packet / "acquisition.json").exists(),
         "preparation_already_consumed")
    try:
        carrier.integer(job_started_at, 1)
        need(job_started_at <= now() <= job_started_at + carrier.PREPARATION_SECONDS, "preparation_deadline")
        admitted = _inputs(packet)
        need(admitted["source_commit"] == origin["source_commit"], "admission_source")
        _source_checkout(packet, origin, "prepare", runner)
        base = _input_arguments(packet, admitted)
        result = runner(_command(SELECTION_TOOL, *base, "--out", packet / "review/selection.json"),
                        packet=packet, label="selection", timeout=CHECK_SECONDS)
        need(result == 0, "selection_process_failed")
        selected_sha = carrier.binding(_read(packet, "review/selection.json"))["sha256"]
        result = runner(_command(SELECTION_CHECKER, "selection", *base,
                        "--selection", packet / "review/selection.json", "--expected-selection-sha256", selected_sha,
                        "--out", packet / "review/selection-verification.json"),
                        packet=packet, label="selection-check", timeout=CHECK_SECONDS)
        need(result == 0, "selection_checker_failed")
        report = _json(packet, "review/selection-verification.json")
        need(report.get("status") == "accepted_recorded_guard_selection"
             and report.get("selection_verified") is True, "selection_report")
        files = carrier.read_directory_packet(packet)
        manifest = carrier.make_review_manifest(origin, now(), job_started_at, files)
        _write(packet, "review/review-manifest.json", manifest)
        _write(packet, "state.json", {"origin": origin, "review_manifest_sha256":
               carrier.binding(carrier.canonical(manifest))["sha256"],
               "python": _python(), "environment": dict(MINIMAL_ENVIRONMENT)})
        return manifest
    except BaseException as exc:
        _finish(packet, origin, failure=failure_code(exc), now=now)
        raise


def _prepared(packet, environ=None):
    origin = _context(environ)
    state = _json(packet, "state.json")
    carrier.keys(state, ("origin", "review_manifest_sha256", "python", "environment"), "state_shape")
    carrier.same(state["origin"], origin, "state_origin")
    carrier.same(state["python"], _python(), "python_changed")
    carrier.same(state["environment"], MINIMAL_ENVIRONMENT, "environment_changed")
    raw = _read(packet, "review/review-manifest.json")
    need(carrier.binding(raw)["sha256"] == state["review_manifest_sha256"], "review_manifest_changed")
    files = {name: _read(packet, name) for name in carrier.REVIEW_FILES}
    manifest = carrier.validate_review_manifest(raw, files)
    carrier.same(manifest["origin"], origin, "review_origin")
    admitted = _inputs(packet)
    need(admitted["source_commit"] == origin["source_commit"], "admission_source")
    target = {"target_run_id": origin["run_id"], "target_run_attempt": 1,
              "target_source_commit": origin["source_commit"],
              "selection_sha256": carrier.binding(files["review/selection.json"])["sha256"],
              "review_manifest_sha256": state["review_manifest_sha256"]}
    return origin, manifest, target, admitted


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GitHub:
    """Read-only bounded GitHub API, with credentials never sent to redirects."""
    def __init__(self, token):
        need(type(token) is str and 0 < len(token) <= 8192 and "\n" not in token, "api_token")
        self._token = token
        self._opener = urllib.request.build_opener(_NoRedirect())
        self._deadline = None

    def set_deadline(self, utc_deadline):
        remaining = utc_deadline - _now()
        need(remaining > 0, "api_deadline")
        self._deadline = time.monotonic() + remaining

    def _timeout(self):
        if self._deadline is None:
            return 30
        remaining = self._deadline - time.monotonic()
        need(remaining > 0, "api_deadline")
        return min(30, remaining)

    @staticmethod
    def _body(response, limit):
        raw = response.read(limit + 1)
        need(len(raw) <= limit, "api_body_extent")
        return raw

    def _request(self, path):
        need(type(path) is str and path.startswith(API_PREFIX + "/")
             and "#" not in path and "\n" not in path, "api_path")
        return urllib.request.Request(API_ROOT + path, headers={
            "Authorization": "Bearer " + self._token, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "pulse-b2-guard-carrier-v0"})

    def json(self, path):
        try:
            with self._opener.open(self._request(path), timeout=self._timeout()) as response:
                need(response.status == 200, "api_status")
                return carrier.parse(self._body(response, carrier.CONTROL_LIMIT))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            raise carrier.CarrierError("api_read_failed") from exc

    def artifact_zip(self, artifact_id, *, limit=DECISION_ZIP_LIMIT):
        carrier.integer(artifact_id, 1)
        carrier.integer(limit, 1, REVIEW_ZIP_LIMIT, "artifact_download_limit")
        path = API_PREFIX + "/actions/artifacts/" + str(artifact_id) + "/zip"
        try:
            with self._opener.open(self._request(path), timeout=self._timeout()) as response:
                need(response.status == 200, "artifact_download_status")
                return self._body(response, limit)
        except urllib.error.HTTPError as exc:
            need(exc.code in (301, 302, 303, 307, 308), "artifact_download_status")
            location = exc.headers.get("Location", "")
        except (urllib.error.URLError, TimeoutError) as exc:
            raise carrier.CarrierError("artifact_download_failed") from exc
        for _ in range(3):
            url = urllib.parse.urlsplit(location)
            host = url.hostname or ""
            need(url.scheme == "https" and url.port in (None, 443) and url.username is None
                 and url.password is None and not url.fragment
                 and any(host.endswith("." + suffix) for suffix in
                         ("blob.core.windows.net", "actions.githubusercontent.com", "githubusercontent.com")),
                 "artifact_redirect")
            # A fresh request intentionally has no Authorization header.
            request = urllib.request.Request(location, headers={"User-Agent": "pulse-b2-guard-carrier-v0"})
            try:
                with self._opener.open(request, timeout=self._timeout()) as response:
                    need(response.status == 200, "artifact_download_status")
                    return self._body(response, limit)
            except urllib.error.HTTPError as exc:
                need(exc.code in (301, 302, 303, 307, 308), "artifact_download_status")
                location = exc.headers.get("Location", "")
            except (urllib.error.URLError, TimeoutError) as exc:
                raise carrier.CarrierError("artifact_download_failed") from exc
        raise carrier.CarrierError("artifact_redirect_count")


def _client(environ=None):
    env = os.environ if environ is None else environ
    return GitHub(env.get("GH_TOKEN", ""))


def _run(client, origin):
    # Read the current run, not the historical attempt-1 endpoint: a later
    # rerun must not be hidden behind its originally successful first attempt.
    run = client.json(API_PREFIX + "/actions/runs/" + str(origin["run_id"]))
    carrier.validate_run(run, origin)
    need(run.get("status") == "in_progress", "retained_job_not_running")
    for key in ("repository", "head_repository"):
        need(run[key].get("id") == REPOSITORY_ID, "api_repository_id")
    return run


def publish(packet, *, artifact_id, artifact_digest, client=None, environ=None, now=_now):
    packet = _root(packet)
    origin, manifest, target, _ = _prepared(packet, environ)
    need(not (packet / "publication-observation.json").exists(), "publication_already_consumed")
    client = _client(environ) if client is None else client
    try:
        if isinstance(client, GitHub):
            client.set_deadline(manifest["job_deadline"] - carrier.NATIVE_RESERVE_SECONDS)
        run = _run(client, origin)
        metadata = client.json(API_PREFIX + "/actions/artifacts/" + str(carrier.integer(artifact_id, 1)))
        created = carrier.validate_artifact(metadata, origin, "review")
        digest = artifact_digest.removeprefix("sha256:")
        carrier.digest(digest)
        need(metadata["id"] == artifact_id and metadata["digest"] == "sha256:" + digest,
             "review_upload_receipt")
        archive = client.artifact_zip(artifact_id, limit=REVIEW_ZIP_LIMIT)
        review_files = {name: _read(packet, name) for name in (*carrier.REVIEW_FILES, "review/review-manifest.json")}
        carrier.verify_review_archive(archive, metadata, review_files)
        _write(packet, "review-artifact.zip", archive, maximum=REVIEW_ZIP_LIMIT)
        published = now()
        need(manifest["prepared_at"] <= created <= published < carrier.timestamp(metadata["expires_at"]),
             "review_publication_timeline")
        carrier.review_deadline(manifest, published)
        _write(packet, "acquisition-run.json", run)
        _write(packet, "publication.json", metadata)
        _write(packet, "publication-observation.json", {"observed_at": published,
               "artifact_id": artifact_id, "artifact_sha256": digest,
               "review_manifest_sha256": target["review_manifest_sha256"]})
        values = {**target, "decision": "approve", "acknowledgement": carrier.APPROVE_ACK}
        message = ("## B2 guard review ready\n\nReview the uploaded original selection packet before "
                   "dispatching the separate decision workflow from the same source commit.\n\n```json\n" +
                   json.dumps(values, indent=2) + "\n```\n\nThe held job stops at its review deadline. "
                   "A changed source requires a new reviewed run.\n")
        print(message, flush=True)
        env = os.environ if environ is None else environ
        summary = env.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as stream:
                stream.write(message)
        return published
    except BaseException as exc:
        _finish(packet, origin, phase="review", failure=failure_code(exc), now=now)
        raise


def _decision_bytes(raw, metadata):
    need(type(raw) is bytes and 0 < len(raw) <= DECISION_ZIP_LIMIT
         and metadata.get("size_in_bytes") == len(raw)
         and metadata.get("digest") == "sha256:" + hashlib.sha256(raw).hexdigest(), "decision_zip_binding")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = archive.infolist()
            need(len(names) == 1, "decision_zip_members")
            info = names[0]
            mode = (info.external_attr >> 16) & 0xFFFF
            need(info.filename == "decision.json" and not info.is_dir() and not info.flag_bits & 1
                 and not stat.S_ISLNK(mode) and stat.S_IFMT(mode) in (0, stat.S_IFREG)
                 and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                 and 0 < info.file_size <= 65536, "decision_zip_member")
            data = archive.read(info)
            need(len(data) == info.file_size, "decision_zip_size")
            carrier.parse(data, 65536, require_canonical=True)
            return data
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise carrier.CarrierError("decision_zip_invalid") from exc


def _decision_runs(client, published):
    stamp = datetime.fromtimestamp(published, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path = API_PREFIX + "/actions/workflows/" + Path(carrier.DECISION_WORKFLOW).name + "/runs?"
    runs, total = [], None
    for page in range(1, MAX_RUNS // 100 + 1):
        query = urllib.parse.urlencode({"event": "workflow_dispatch", "branch": "main",
                                      "created": ">=" + stamp, "per_page": 100, "page": page})
        value = client.json(path + query)
        count = carrier.integer(value.get("total_count"), 0, MAX_RUNS, "decision_scan_extent")
        need(type(value.get("workflow_runs")) is list and len(value["workflow_runs"]) <= 100,
             "decision_scan_shape")
        if total is None:
            total = count
        else:
            need(count == total, "decision_scan_changed")
        runs.extend(value["workflow_runs"])
        if len(runs) >= total:
            break
    need(len(runs) == total and len({row.get("id") for row in runs}) == len(runs), "decision_scan_complete")
    return runs


def scan_decisions(client, *, target, published, deadline, now=_now, prior=None):
    """Read all bounded later decision runs; pending runs postpone invocation.

No finite scan is a global atomic revocation ledger. A second scan is performed
after context recheck; decisions arriving after invocation cannot revoke it.
"""
    started_at = carrier.integer(now(), 1)
    need(published < started_at <= deadline, "review_deadline")
    entries, pending = prior if prior is not None else {}, []
    previously_eligible = set(entries)
    revalidated = set()
    observed = _decision_runs(client, published)
    for listed in observed:
        run_id = carrier.integer(listed.get("id"), 1)
        # Listing fields only identify which exact response to retrieve next.
        run = client.json(API_PREFIX + "/actions/runs/" + str(run_id))
        if run.get("status") != "completed":
            pending.append(run_id)
            continue
        collection = client.json(API_PREFIX + "/actions/runs/" + str(run_id) + "/artifacts?per_page=100")
        count = carrier.integer(collection.get("total_count"), 0, 100, "decision_artifact_count")
        artifacts = collection.get("artifacts")
        need(type(artifacts) is list and len(artifacts) == count, "decision_artifact_listing")
        candidates = [a for a in artifacts if a.get("name") == carrier.artifact_name("decision", run_id)]
        if not candidates:
            continue
        need(len(candidates) == 1 and count == 1, "decision_artifact_ambiguity")
        artifact_id = carrier.integer(candidates[0].get("id"), 1)
        metadata = client.json(API_PREFIX + "/actions/artifacts/" + str(artifact_id))
        need(metadata.get("id") == artifact_id, "decision_artifact_identity")
        archive = client.artifact_zip(metadata["id"])
        raw = _decision_bytes(archive, metadata)
        record = carrier.parse(raw, 65536, require_canonical=True)
        if type(record.get("target")) is not dict or record["target"].get("target_run_id") != target["target_run_id"]:
            continue
        current = {"decision.json": raw, "run.json": carrier.canonical(run),
                   "artifact.json": carrier.canonical(metadata), "artifact.zip": archive}
        if run_id in entries:
            need(entries[run_id] == current, "decision_changed")
        entries[run_id] = current
        need(len(entries) <= MAX_DECISIONS, "decision_count_limit")
        revalidated.add(run_id)
    need(previously_eligible <= revalidated, "previous_decision_unavailable")
    # A decision can finish while its API responses are being retrieved. Bind
    # every retrieved response to the actual end of this scan, never its start.
    completed_at = carrier.integer(now(), 1)
    need(started_at <= completed_at <= deadline, "review_deadline")
    for run_id in sorted(revalidated):
        current = entries[run_id]
        record = carrier.parse(current["decision.json"], 65536, require_canonical=True)
        run = carrier.parse(current["run.json"])
        metadata = carrier.parse(current["artifact.json"])
        carrier.validate_decision(record, target, run, metadata, published, deadline, completed_at)
        need(record["origin"]["run_id"] == run_id, "listed_decision_identity")
    decisions = [carrier.parse(row["decision.json"])["decision"] for row in entries.values()]
    result = "wait" if pending or not decisions else "approve"
    if "reject" in decisions:
        result = "conflict" if "approve" in decisions else "reject"
    return entries, result, {"observed_at": completed_at, "run_ids": [row["id"] for row in observed],
                             "pending_run_ids": pending, "eligible_run_ids": sorted(entries), "result": result}


def _preserve_decisions(packet, entries):
    for run_id, files in sorted(entries.items()):
        for name, raw in files.items():
            path = "decisions/" + str(run_id) + "/" + name
            if (packet / path).exists():
                need(_read(packet, path) == raw, "preserved_decision_changed")
            else:
                _write(packet, path, raw)


def await_and_run(packet, *, client=None, environ=None, runner=run_process, now=_now, sleep=time.sleep):
    packet = _root(packet)
    origin = _context(environ)
    need(not (packet / "acquisition.json").exists() and not (packet / "invocation.json").exists()
         and not (packet / "attempt").exists(), "invocation_already_consumed")
    state = {"phase": "review", "adapter_invocation_count": 0, "adapter_exit_code": None,
             "checker_exit_codes": [], "control_plane_revalidated": False, "context_rechecked": False,
             "selected_decision_run_id": None, "decision_observation_completed_at": None}
    entries, observations = {}, []
    try:
        origin, manifest, target, admitted = _prepared(packet, environ)
        publication = _json(packet, "publication-observation.json")
        carrier.keys(publication, ("observed_at", "artifact_id", "artifact_sha256", "review_manifest_sha256"),
                     "publication_observation_shape")
        need(publication["review_manifest_sha256"] == target["review_manifest_sha256"], "publication_manifest")
        published = carrier.integer(publication["observed_at"], 1)
        deadline = carrier.review_deadline(manifest, published)
        client = _client(environ) if client is None else client
        if isinstance(client, GitHub):
            client.set_deadline(deadline)
        monotonic_deadline = time.monotonic() + max(0, deadline - now())
        for index in range(MAX_POLLS):
            need(now() <= deadline and time.monotonic() <= monotonic_deadline, "review_expired")
            if now() <= published:
                sleep(1)
                continue
            entries, result, observed = scan_decisions(client, target=target, published=published,
                deadline=deadline, now=now, prior=entries)
            observations.append(observed)
            _preserve_decisions(packet, entries)
            if result in ("reject", "conflict"):
                raise carrier.CarrierError("owner_rejected" if result == "reject" else "contradictory_decisions")
            if result == "approve":
                state["phase"] = "decision"
                state["selected_decision_run_id"] = min(entries)
                # Revalidate sources and selected interpreter after the review.
                _prepared(packet, environ)
                run = _run(client, origin)
                metadata = client.json(API_PREFIX + "/actions/artifacts/" + str(publication["artifact_id"]))
                carrier.validate_artifact(metadata, origin, "review")
                need(metadata["digest"] == "sha256:" + publication["artifact_sha256"], "review_artifact_changed")
                state["control_plane_revalidated"] = True
                _write(packet, "acquisition-run-rechecked.json", run)
                _write(packet, "publication-rechecked.json", metadata)
                code = runner(_command("tools/run_required_gate_idempotence_containment_task_guard_acquisition_v0.py",
                              "context", "--out", packet / "context-recheck.json"),
                              packet=packet, label="context-recheck", timeout=CHECK_SECONDS)
                need(code == 0, "context_recheck_failed")
                carrier.same(_json(packet, "context-recheck.json"), _json(packet, "review/selection.json")["environment"],
                             "context_changed_after_review")
                state["context_rechecked"] = True
                # Close the review interval with one more actual API scan.
                entries, final_result, observed = scan_decisions(client, target=target, published=published,
                    deadline=deadline, now=now, prior=entries)
                observations.append(observed)
                _preserve_decisions(packet, entries)
                need(final_result == "approve", "decision_changed_before_invocation")
                state["decision_observation_completed_at"] = observed["observed_at"]
                break
            sleep(min(POLL_SECONDS, max(1, deadline - now())))
        else:
            raise carrier.CarrierError("review_poll_limit")
        need(now() <= deadline and manifest["job_deadline"] - now() >= carrier.NATIVE_RESERVE_SECONDS,
             "native_reserve")
        _prepared(packet, environ)
        _source_checkout(packet, origin, "before-native", runner)
        need(now() <= deadline and manifest["job_deadline"] - now() >= carrier.NATIVE_RESERVE_SECONDS,
             "native_reserve")
        state["phase"] = "native"
        # This create-only record consumes the one launch before Popen. Neither
        # a failed launch nor an interrupted controller can retry it.
        _write(packet, "invocation.json", {"invocation_ordinal": 1, "started_at": now(),
               "selected_decision_run_id": state["selected_decision_run_id"],
               "review_manifest_sha256": target["review_manifest_sha256"]})
        state["adapter_invocation_count"] = 1
        arguments = ["--selection", packet / "review/selection.json", "--expected-selection-sha256",
                     target["selection_sha256"], *_input_arguments(packet, admitted)]
        state["adapter_exit_code"] = runner(_command(NATIVE_ADAPTER, *arguments,
            "--acknowledgement", carrier.APPROVE_ACK, "--out", packet / "attempt"),
            packet=packet, label="native-attempt", timeout=NATIVE_SECONDS)
        state["phase"] = "verification"
        if (packet / "attempt/request.json").is_file() and (packet / "attempt/attempt.json").is_file():
            request_hash = carrier.binding(_read(packet, "attempt/request.json"))["sha256"]
            attempt_hash = carrier.binding(_read(packet, "attempt/attempt.json"))["sha256"]
            _directory(packet, "checks")
            for index in (1, 2):
                command = _command(ATTEMPT_CHECKER, "--bundle", packet / "attempt",
                    "--expected-attempt-sha256", attempt_hash, "--expected-request-sha256", request_hash,
                    "--expected-selection-sha256", target["selection_sha256"],
                    "--expected-build-record-sha256", admitted["build_record_sha256"],
                    "--expected-probe-sha256", admitted["probe_sha256"],
                    "--accepted-policy-sha256", admitted["policy_sha256"],
                    "--out", packet / ("checks/attempt-" + str(index) + ".json"))
                state["checker_exit_codes"].append(runner(command, packet=packet,
                    label="attempt-check-" + str(index), timeout=CHECK_SECONDS))
        need(state["adapter_exit_code"] == 0, "native_adapter_failed")
        need(state["checker_exit_codes"] == [0, 0], "attempt_checkers_failed")
        first = _read(packet, "checks/attempt-1.json")
        need(first == _read(packet, "checks/attempt-2.json"), "attempt_checker_reports_differ")
        report = carrier.parse(first)
        need(report.get("status") == "accepted_native_selected_guard_attempt"
             and report.get("selected_attempt_verified") is True
             and report.get("native_selected_guard_attempt_verified") is True
             and report.get("complete_guard_probe_sequence_verified") is True
             and report.get("observer_exit_required") is False
             and report.get("execution_mode") == "native"
             and type(report.get("invocation_count")) is int and report["invocation_count"] == 1
             and type(report.get("qualification_report")) is dict
             and type(report["qualification_report"].get("case_count")) is int
             and report["qualification_report"]["case_count"] == 21, "native_acceptance_report")
        _source_checkout(packet, origin, "after-verification", runner)
        _prepared(packet, environ)
        need(now() <= manifest["job_deadline"], "job_deadline")
        state["phase"] = "complete"
        _write(packet, "api/decision-observations.json", {"observations": observations})
        return _finish(packet, origin, status="completed", failure=None, now=now, **state)
    except BaseException as exc:
        if state["phase"] == "complete":
            state["phase"] = "verification"
        _preserve_decisions(packet, entries)
        if not (packet / "api/decision-observations.json").exists():
            _write(packet, "api/decision-observations.json", {"observations": observations})
        return _finish(packet, origin, failure=failure_code(exc), now=now, **state)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "publish", "await-and-run", "preserve-prefix"):
        command = commands.add_parser(name)
        command.add_argument("--packet", required=True, type=Path)
        if name in ("prepare", "preserve-prefix"):
            command.add_argument("--expected-source-commit", required=True)
        if name == "prepare":
            command.add_argument("--job-started-at", required=True, type=int)
        if name == "publish":
            command.add_argument("--review-artifact-id", required=True, type=int)
            command.add_argument("--review-artifact-digest", required=True)
    commands.add_parser("context").add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    os.umask(0o077)
    try:
        if args.command == "prepare":
            prepare(args.packet, expected_source=args.expected_source_commit, job_started_at=args.job_started_at)
        elif args.command == "publish":
            publish(args.packet, artifact_id=args.review_artifact_id, artifact_digest=args.review_artifact_digest)
        elif args.command == "await-and-run":
            record = await_and_run(args.packet)
            return 0 if record["status"] == "completed" else 1
        elif args.command == "preserve-prefix":
            preserve_prefix(args.packet, expected_source=args.expected_source_commit)
        else:
            import prepare_required_gate_idempotence_containment_task_guard_selection_v0 as selection_preparer
            carrier.write_new(args.out, carrier.canonical(selection_preparer.read_environment()))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(failure_code(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
