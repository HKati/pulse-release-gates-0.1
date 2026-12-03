#!/usr/bin/env python3
"""Pure-data v1 contracts and decision writer for one retained B2 guard job.

There is deliberately no native adapter, process runner or network client here.
GitHub API response bytes can establish recorded relationships only. Their
authenticity is supplied by the controller's authenticated HTTPS retrieval, not
by a JSON field, an acknowledgement string or this offline module.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OWNER = "HKati"
REPOSITORY = "HKati/pulse-release-gates-0.1"
REPOSITORY_ID = 1061766508
ACQUISITION_WORKFLOW = ".github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v1.yml"
DECISION_WORKFLOW = ".github/workflows/required_gate_idempotence_containment_task_guard_decision_v1.yml"
PROFILE = "retained_github_job_containment_task_guard_v1"
REVIEW_TYPE = "required_gate_idempotence_containment_task_guard_review_manifest_v1"
DECISION_TYPE = "required_gate_idempotence_containment_task_guard_owner_decision_v1"
ACQUISITION_TYPE = "required_gate_idempotence_containment_task_guard_acquisition_v1"
REPORT_TYPE = "required_gate_idempotence_containment_task_guard_acquisition_verification_v1"
APPROVE_ACK = "QUALIFY_CONTAINMENT_TASK_GUARD_ONLY"
REJECT_ACK = "REJECT_CONTAINMENT_TASK_GUARD_ONLY"
JOB_SECONDS = 10800
PREPARATION_SECONDS = 1800
REVIEW_SECONDS = 7200
NATIVE_RESERVE_SECONDS = 1800
CONTROL_LIMIT = 2097152
FILE_LIMIT = 64 * 1024 * 1024
PACKET_LIMIT = 256 * 1024 * 1024
MEMBER_LIMIT = 512
REVIEW_FILES = (
    "review/build-report-1.json", "review/build-report-2.json",
    "review/build_record.json", "review/policy.json",
    "review/prerequisite-admission.json", "review/probe.elf",
    "review/selection-verification.json", "review/selection.json",
)
# The historical v0 chain remains intact; v1 binds its active observer route separately.
SOURCE_PATHS = (
    ".github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v0.yml",
    ".github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v1.yml",
    ".github/workflows/required_gate_idempotence_containment_task_guard_decision_v0.yml",
    ".github/workflows/required_gate_idempotence_containment_task_guard_decision_v1.yml",
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json",
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json",
    "docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json",
    "docs/compute/required_gate_idempotence_containment_task_guard_selection_v1/observer_admission_policy_v1.json",
    "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json",
    "schemas/required_gate_idempotence_containment_task_guard_acquisition_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_acquisition_v1.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_attempt_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_attempt_v1.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_qualification_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_qualification_v1.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_selection_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_selection_v1.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_v0.schema.json",
    "tools/build_required_gate_idempotence_containment_task_probe_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_plan_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_acquisition_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_acquisition_v1.py",
    "tools/check_required_gate_idempotence_containment_task_guard_attempt_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_attempt_v1.py",
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v1.py",
    "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_selection_v1.py",
    "tools/check_required_gate_idempotence_containment_task_guard_v0.py",
    "tools/prepare_required_gate_idempotence_containment_task_guard_acquisition_v0.py",
    "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py",
    "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v1.py",
    "tools/qualify_required_gate_idempotence_containment_task_guard_v0.py",
    "tools/qualify_required_gate_idempotence_containment_task_guard_v1.py",
    "tools/required_gate_idempotence_containment_startup_v0.c",
    "tools/required_gate_idempotence_containment_task_guard_carrier_v0.py",
    "tools/required_gate_idempotence_containment_task_guard_carrier_v1.py",
    "tools/required_gate_idempotence_containment_task_guard_v0.py",
    "tools/required_gate_idempotence_containment_task_probe_v0.c",
    "tools/run_required_gate_idempotence_containment_task_guard_acquisition_v0.py",
    "tools/run_required_gate_idempotence_containment_task_guard_acquisition_v1.py",
    "tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py",
    "tools/run_required_gate_idempotence_containment_task_guard_attempt_v1.py",
)
ORIGIN_FIELDS = (
    "repository", "repository_owner", "actor", "triggering_actor", "event_name",
    "ref", "source_commit", "workflow_sha", "workflow_ref", "run_id", "run_attempt",
)
TARGET_FIELDS = (
    "target_run_id", "target_run_attempt", "target_source_commit",
    "selection_sha256", "review_manifest_sha256",
)
BOUNDARY = {
    "trust_basis": "recorded_github_control_plane_and_selected_original_evidence",
    "github_response_authenticity_independently_verified": False,
    "owner_identity_authenticated": False,
    "physical_invocation_count_authenticated": False,
    "global_atomic_decision_ledger": False,
    "runtime_accepted": False,
    "b2_complete": False,
    "metric_pass": None,
    "authority_effect": "none",
}
_HASH = re.compile(r"[0-9a-f]{64}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_CODE = re.compile(r"[a-z][a-z0-9_]{0,127}\Z")
_TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
_READ_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK


class CarrierError(ValueError):
    def __init__(self, code):
        self.code = code if code.startswith("guard_carrier_") else "guard_carrier_" + code
        super().__init__(self.code)


def need(condition, code):
    if not condition:
        raise CarrierError(code)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def binding(value):
    need(type(value) is bytes, "bytes_required")
    return {"size_bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}


def keys(value, expected, code):
    need(type(value) is dict and set(value) == set(expected), code)


def integer(value, low=0, high=2**63 - 1, code="integer"):
    need(type(value) is int and low <= value <= high, code)
    return value


def digest(value, *, commit=False):
    need(type(value) is str and ( _COMMIT if commit else _HASH).fullmatch(value) is not None,
         "commit" if commit else "digest")
    return value


def same(value, expected, code):
    try:
        need(canonical(value) == canonical(expected), code)
    except (TypeError, ValueError, RecursionError, OverflowError) as exc:
        if isinstance(exc, CarrierError):
            raise
        raise CarrierError(code) from exc


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate_key")
        result[key] = value
    return result


def _noninteger(_value):
    raise CarrierError("noninteger_json")


def parse(value, maximum=CONTROL_LIMIT, *, require_canonical=False):
    """Bound JSON, rejecting duplicate keys, non-integer numbers and deep trees."""
    need(type(value) is bytes and 0 < len(value) <= maximum, "json_extent")
    try:
        result = json.loads(value.decode("utf-8"), object_pairs_hook=_pairs,
                            parse_float=_noninteger, parse_constant=_noninteger)
    except CarrierError:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise CarrierError("json_invalid") from exc
    need(type(result) is dict, "json_object")
    pending, count = [(result, 0)], 0
    while pending:
        node, depth = pending.pop()
        count += 1
        need(depth <= 24 and count <= 100000, "json_complexity")
        if type(node) is dict:
            need(all(type(k) is str and 0 < len(k) <= 1024 for k in node), "json_key")
            pending.extend((child, depth + 1) for child in node.values())
        elif type(node) is list:
            need(len(node) <= 4096, "json_list")
            pending.extend((child, depth + 1) for child in node)
        elif type(node) is str:
            need(len(node) <= 524288, "json_string")
        else:
            need(node is None or type(node) is bool or
                 type(node) is int and -(2**63) <= node < 2**64, "json_scalar")
    if require_canonical:
        need(canonical(result) == value, "noncanonical_json")
    return result


def timestamp(value):
    need(type(value) is str and _TIMESTAMP.fullmatch(value) is not None, "timestamp")
    try:
        return int(datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    except ValueError as exc:
        raise CarrierError("timestamp") from exc


def relative_path(value):
    need(type(value) is str and 0 < len(value) <= 512 and "\\" not in value
         and "\x00" not in value and not value.startswith("/")
         and re.fullmatch(r"[A-Za-z0-9_./-]+", value) is not None
         and all(part not in ("", ".", "..") for part in value.split("/"))
         and str(PurePosixPath(value)) == value, "member_path")
    return value


def validate_origin(origin, role="acquisition"):
    keys(origin, ORIGIN_FIELDS, "origin_shape")
    need(role in ("acquisition", "decision"), "workflow_role")
    workflow = ACQUISITION_WORKFLOW if role == "acquisition" else DECISION_WORKFLOW
    for name in ("repository_owner", "actor", "triggering_actor"):
        need(origin[name] == OWNER, "owner")
    need(origin["repository"] == REPOSITORY and origin["event_name"] == "workflow_dispatch"
         and origin["ref"] == "refs/heads/main", "origin_context")
    digest(origin["source_commit"], commit=True)
    need(origin["workflow_sha"] == origin["source_commit"]
         and origin["workflow_ref"] == REPOSITORY + "/" + workflow + "@refs/heads/main", "workflow_source")
    integer(origin["run_id"], 1)
    need(type(origin["run_attempt"]) is int and origin["run_attempt"] == 1, "first_attempt")
    return origin


def origin_from_environment(environment=None, role="acquisition"):
    env = os.environ if environment is None else environment
    mapping = {
        "repository": "GITHUB_REPOSITORY", "repository_owner": "GITHUB_REPOSITORY_OWNER",
        "actor": "GITHUB_ACTOR", "triggering_actor": "GITHUB_TRIGGERING_ACTOR",
        "event_name": "GITHUB_EVENT_NAME", "ref": "GITHUB_REF", "source_commit": "GITHUB_SHA",
        "workflow_sha": "GITHUB_WORKFLOW_SHA", "workflow_ref": "GITHUB_WORKFLOW_REF",
    }
    value = {name: env.get(key) for name, key in mapping.items()}
    for name, key in (("run_id", "GITHUB_RUN_ID"), ("run_attempt", "GITHUB_RUN_ATTEMPT")):
        text = env.get(key, "")
        need(type(text) is str and re.fullmatch(r"[1-9][0-9]{0,18}", text) is not None, "environment_run")
        value[name] = int(text)
    need(env.get("GITHUB_ACTIONS") == "true", "github_actions")
    return validate_origin(value, role)


def validate_target(target):
    keys(target, TARGET_FIELDS, "target_shape")
    integer(target["target_run_id"], 1)
    need(type(target["target_run_attempt"]) is int and target["target_run_attempt"] == 1,
         "target_attempt")
    digest(target["target_source_commit"], commit=True)
    digest(target["selection_sha256"])
    digest(target["review_manifest_sha256"])
    return target


def validate_run(run, origin, role="acquisition", *, complete=False):
    """Validate API response relationships, never authenticate response bytes."""
    validate_origin(origin, role)
    need(type(run) is dict, "run_object")
    workflow = ACQUISITION_WORKFLOW if role == "acquisition" else DECISION_WORKFLOW
    need(run.get("id") == origin["run_id"] and type(run.get("id")) is int
         and run.get("run_attempt") == 1 and type(run.get("run_attempt")) is int,
         "run_identity")
    need(run.get("event") == "workflow_dispatch" and run.get("head_branch") == "main"
         and run.get("head_sha") == origin["source_commit"] and run.get("path") == workflow,
         "run_source")
    for name in ("actor", "triggering_actor"):
        need(type(run.get(name)) is dict and run[name].get("login") == OWNER, "run_owner")
    for name in ("repository", "head_repository"):
        need(type(run.get(name)) is dict and run[name].get("full_name") == REPOSITORY
             and type(run[name].get("id")) is int and run[name]["id"] == REPOSITORY_ID,
             "run_repository")
    if complete:
        need(run.get("status") == "completed" and run.get("conclusion") == "success", "decision_run_completion")
    else:
        need(run.get("status") in ("in_progress", "completed"), "acquisition_run_status")
    created = timestamp(run.get("created_at"))
    started = timestamp(run.get("run_started_at"))
    updated = timestamp(run.get("updated_at"))
    need(created <= started <= updated, "run_timeline")
    return {"created_at": created, "started_at": started, "updated_at": updated}


def artifact_name(role, run_id, run_attempt=1):
    need(role in ("review", "decision"), "artifact_role")
    integer(run_id, 1)
    need(type(run_attempt) is int and run_attempt == 1, "artifact_attempt")
    return "required-gate-containment-task-guard-" + role + "-v1-" + str(run_id) + "-1"


def validate_artifact(artifact, origin, role):
    need(type(artifact) is dict, "artifact_object")
    integer(artifact.get("id"), 1)
    need(artifact.get("name") == artifact_name(role, origin["run_id"])
         and artifact.get("expired") is False, "artifact_identity")
    integer(artifact.get("size_in_bytes"), 1, 64 * 1024 * 1024, "artifact_extent")
    value = artifact.get("digest")
    need(type(value) is str and value.startswith("sha256:"), "artifact_digest")
    digest(value[7:])
    workflow_run = artifact.get("workflow_run")
    need(type(workflow_run) is dict and type(workflow_run.get("id")) is int
         and workflow_run["id"] == origin["run_id"]
         and workflow_run.get("head_sha") == origin["source_commit"]
         and workflow_run.get("head_branch") == "main", "artifact_run")
    for name in ("repository_id", "head_repository_id"):
        need(type(workflow_run.get(name)) is int and workflow_run[name] == REPOSITORY_ID,
             "artifact_repository")
    created = timestamp(artifact.get("created_at"))
    expires = timestamp(artifact.get("expires_at"))
    need(created < expires, "artifact_timeline")
    return created


def verify_review_archive(raw, metadata, files):
    """Bind the actual published ZIP to the exact original review bytes."""
    need(type(raw) is bytes and 0 < len(raw) <= 16 * 1024 * 1024, "review_zip_extent")
    need(metadata.get("digest") == "sha256:" + binding(raw)["sha256"]
         and type(metadata.get("size_in_bytes")) is int
         and metadata["size_in_bytes"] == len(raw), "review_zip_binding")
    paths = (*REVIEW_FILES, "review/review-manifest.json")
    need(all(name in files for name in paths), "review_originals_missing")
    expected = {name.removeprefix("review/"): files[name] for name in paths}
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            need(len(infos) == len(expected) and {info.filename for info in infos} == set(expected),
                 "review_zip_inventory")
            need(sum(info.file_size for info in infos) <= 16 * 1024 * 1024, "review_zip_decoded_extent")
            for info in infos:
                mode = (info.external_attr >> 16) & 0xFFFF
                need(not info.is_dir() and not info.flag_bits & 1
                     and stat.S_IFMT(mode) in (0, stat.S_IFREG)
                     and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                     and 0 < info.file_size <= CONTROL_LIMIT, "review_zip_member")
                need(archive.read(info) == expected[info.filename], "review_zip_content")
    except CarrierError:
        raise
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise CarrierError("review_zip_invalid") from exc
    return binding(raw)


def make_decision(origin, target, decision, acknowledgement):
    validate_origin(origin, "decision")
    validate_target(target)
    need(origin["run_id"] != target["target_run_id"]
         and origin["source_commit"] == target["target_source_commit"], "separate_decision_source")
    need(decision in ("approve", "reject"), "decision_value")
    need(acknowledgement == (APPROVE_ACK if decision == "approve" else REJECT_ACK), "decision_acknowledgement")
    return {"record_type": DECISION_TYPE, "profile": PROFILE,
            "origin": dict(origin), "target": dict(target), "decision": decision,
            "acknowledgement": acknowledgement}


def validate_decision(record, target, run, artifact, published_at, deadline, now):
    keys(record, ("record_type", "profile", "origin", "target", "decision", "acknowledgement"), "decision_shape")
    expected = make_decision(record["origin"], record["target"], record["decision"], record["acknowledgement"])
    same(record, expected, "decision_record")
    same(record["target"], validate_target(target), "decision_target")
    for value in (published_at, deadline, now):
        integer(value, 1)
    need(published_at < deadline and published_at < now <= deadline, "decision_deadline")
    times = validate_run(run, record["origin"], "decision", complete=True)
    created = validate_artifact(artifact, record["origin"], "decision")
    need(published_at < times["created_at"] <= times["started_at"] <= created <= times["updated_at"]
         <= now and created < timestamp(artifact["expires_at"]), "decision_timeline")
    need(now < timestamp(artifact["expires_at"]), "decision_artifact_expired")
    return record["decision"]


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _open_parent(path):
    path = Path(path).absolute()
    need(".." not in path.parts, "path_normalization")
    opened = []
    try:
        parent = os.open(path.anchor, _DIRECTORY_FLAGS)
        opened.append(parent)
        for component in path.parts[1:-1]:
            parent = os.open(component, _DIRECTORY_FLAGS, dir_fd=parent)
            opened.append(parent)
        return path, parent, opened
    except BaseException:
        for fd in reversed(opened):
            os.close(fd)
        raise


def read_file(path, maximum=FILE_LIMIT):
    path, parent, opened = _open_parent(path)
    try:
        fd = os.open(path.name, _READ_FLAGS, dir_fd=parent)
        opened.append(fd)
        info = os.fstat(fd)
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
             and 0 <= info.st_size <= maximum, "input_file")
        data = bytearray()
        while len(data) <= maximum:
            chunk = os.read(fd, min(65536, maximum + 1 - len(data)))
            if not chunk:
                break
            data.extend(chunk)
        need(len(data) == info.st_size and _identity(os.fstat(fd)) == _identity(info)
             and _identity(os.stat(path.name, dir_fd=parent, follow_symlinks=False)) == _identity(info), "input_changed")
        return bytes(data)
    finally:
        for fd in reversed(opened):
            os.close(fd)


def write_new(path, data, maximum=CONTROL_LIMIT):
    integer(maximum, 1, FILE_LIMIT, "output_limit")
    need(type(data) is bytes and 0 < len(data) <= maximum, "output_extent")
    path, parent, opened = _open_parent(path)
    fd = None
    try:
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        opened.append(fd)
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            need(written > 0, "short_write")
            view = view[written:]
        os.fsync(fd)
        info = os.fstat(fd)
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size == len(data), "output_identity")
        need(_identity(os.stat(path.name, dir_fd=parent, follow_symlinks=False)) == _identity(info), "output_replaced")
        os.fsync(parent)
        public_path, public_parent, public_opened = _open_parent(path)
        try:
            need(_identity(os.stat(public_path.name, dir_fd=public_parent, follow_symlinks=False)) == _identity(info),
                 "output_path_changed")
        finally:
            for public_fd in reversed(public_opened):
                os.close(public_fd)
    except BaseException:
        # A partial control file must not survive as a valid commit record.
        # Truncate only the inode created by this call, never a replacement.
        if fd is not None:
            try:
                os.ftruncate(fd, 0)
                os.fsync(fd)
            except OSError:
                pass
        raise
    finally:
        for fd in reversed(opened):
            os.close(fd)


def source_inventory(source_inputs=None, root=ROOT):
    inputs = ({name: read_file(Path(root) / name, CONTROL_LIMIT) for name in SOURCE_PATHS}
              if source_inputs is None else source_inputs)
    need(type(inputs) is dict and set(inputs) == set(SOURCE_PATHS), "source_set")
    return [{"path": name, **binding(inputs[name])} for name in SOURCE_PATHS]


def inventory(files):
    need(type(files) is dict and len(files) <= MEMBER_LIMIT, "member_count")
    total = 0
    result = {}
    for name in sorted(files):
        relative_path(name)
        data = files[name]
        need(type(data) is bytes and len(data) <= FILE_LIMIT, "member_extent")
        total += len(data)
        result[name] = binding(data)
    need(total <= PACKET_LIMIT, "packet_extent")
    return result


def read_directory_packet(path, exclude=("acquisition.json",)):
    """Snapshot bounded regular files through no-follow directory descriptors."""
    path, parent, opened = _open_parent(path)
    result, total = {}, 0
    directory = None
    try:
        directory = os.open(path.name, _DIRECTORY_FLAGS, dir_fd=parent)
        root_identity = _identity(os.fstat(directory))

        def walk(fd, prefix, depth):
            nonlocal total
            need(depth <= 8, "packet_depth")
            before = os.fstat(fd)
            names = sorted(os.listdir(fd))
            need(len(names) <= MEMBER_LIMIT, "member_count")
            for name in names:
                full = prefix + name
                relative_path(full)
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    child = os.open(name, _DIRECTORY_FLAGS, dir_fd=fd)
                    try:
                        need(_identity(os.fstat(child)) == _identity(info), "packet_directory_changed")
                        walk(child, full + "/", depth + 1)
                        need(_identity(os.stat(name, dir_fd=fd, follow_symlinks=False)) == _identity(info),
                             "packet_directory_changed")
                    finally:
                        os.close(child)
                    continue
                need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "packet_member_kind")
                if full in exclude:
                    continue
                need(0 <= info.st_size <= FILE_LIMIT and len(result) < MEMBER_LIMIT, "member_extent")
                member = os.open(name, _READ_FLAGS, dir_fd=fd)
                try:
                    need(_identity(os.fstat(member)) == _identity(info), "packet_member_changed")
                    raw = bytearray()
                    while len(raw) <= FILE_LIMIT:
                        chunk = os.read(member, min(65536, FILE_LIMIT + 1 - len(raw)))
                        if not chunk:
                            break
                        raw.extend(chunk)
                    need(len(raw) == info.st_size and _identity(os.fstat(member)) == _identity(info)
                         and _identity(os.stat(name, dir_fd=fd, follow_symlinks=False)) == _identity(info),
                         "packet_member_changed")
                    result[full] = bytes(raw)
                    total += len(raw)
                    need(total <= PACKET_LIMIT, "packet_extent")
                finally:
                    os.close(member)
            need(sorted(os.listdir(fd)) == names and _identity(os.fstat(fd)) == _identity(before),
                 "packet_directory_changed")

        walk(directory, "", 0)
        need(_identity(os.fstat(directory)) == root_identity, "packet_directory_changed")
        current_path, current_parent, current_opened = _open_parent(path)
        try:
            need(_identity(os.stat(current_path.name, dir_fd=current_parent, follow_symlinks=False)) == root_identity,
                 "packet_path_changed")
        finally:
            for fd in reversed(current_opened):
                os.close(fd)
        return result
    finally:
        if directory is not None:
            os.close(directory)
        for fd in reversed(opened):
            os.close(fd)


def make_review_manifest(origin, prepared_at, job_started_at, files, source_inputs=None):
    validate_origin(origin)
    integer(prepared_at, 1)
    integer(job_started_at, 1)
    need(job_started_at <= prepared_at <= job_started_at + PREPARATION_SECONDS, "preparation_deadline")
    need(type(files) is dict and all(name in files for name in REVIEW_FILES), "review_files")
    selected = {name: files[name] for name in REVIEW_FILES}
    return {"record_type": REVIEW_TYPE, "profile": PROFILE, "origin": dict(origin),
            "prepared_at": prepared_at, "job_started_at": job_started_at,
            "job_deadline": job_started_at + JOB_SECONDS, "files": inventory(selected),
            "sources": source_inventory(source_inputs), "boundary": dict(BOUNDARY)}


def validate_review_manifest(raw, files, source_inputs=None):
    value = parse(raw, require_canonical=True)
    keys(value, ("record_type", "profile", "origin", "prepared_at", "job_started_at",
                 "job_deadline", "files", "sources", "boundary"), "review_manifest_shape")
    expected = make_review_manifest(value["origin"], value["prepared_at"], value["job_started_at"], files, source_inputs)
    same(value, expected, "review_manifest_relationship")
    return value


def review_deadline(manifest, published_at):
    integer(published_at, 1)
    need(manifest["prepared_at"] <= published_at < manifest["job_deadline"] - NATIVE_RESERVE_SECONDS,
         "publication_deadline")
    return min(published_at + REVIEW_SECONDS, manifest["job_deadline"] - NATIVE_RESERVE_SECONDS)


def make_acquisition_record(*, origin, status, phase, failure, adapter_invocation_count,
                            adapter_exit_code, checker_exit_codes, control_plane_revalidated,
                            context_rechecked, finished_at, files, selected_decision_run_id=None,
                            decision_observation_completed_at=None):
    value = {"record_type": ACQUISITION_TYPE, "profile": PROFILE, "origin": dict(origin),
             "status": status, "phase": phase, "failure": failure,
             "adapter_invocation_count": adapter_invocation_count, "adapter_exit_code": adapter_exit_code,
             "checker_exit_codes": checker_exit_codes, "control_plane_revalidated": control_plane_revalidated,
             "context_rechecked": context_rechecked, "finished_at": finished_at,
             "selected_decision_run_id": selected_decision_run_id,
             "decision_observation_completed_at": decision_observation_completed_at,
             "files": inventory(files), "boundary": dict(BOUNDARY)}
    validate_acquisition_record(value)
    return value


def validate_acquisition_record(value):
    keys(value, ("record_type", "profile", "origin", "status", "phase", "failure", "adapter_invocation_count",
                 "adapter_exit_code", "checker_exit_codes", "control_plane_revalidated", "context_rechecked",
                 "finished_at", "selected_decision_run_id", "decision_observation_completed_at", "files", "boundary"),
         "acquisition_shape")
    need(value["record_type"] == ACQUISITION_TYPE and value["profile"] == PROFILE, "acquisition_type")
    validate_origin(value["origin"])
    need(value["status"] in ("completed", "incomplete") and value["phase"] in
         ("preparation", "review", "decision", "native", "verification", "complete"), "acquisition_status")
    integer(value["adapter_invocation_count"], 0, 1, "adapter_invocation_count")
    if value["adapter_exit_code"] is not None:
        integer(value["adapter_exit_code"], -255, 255, "adapter_exit_code")
    need(type(value["checker_exit_codes"]) is list and len(value["checker_exit_codes"]) <= 2, "checker_exit_codes")
    for code in value["checker_exit_codes"]:
        integer(code, -255, 255, "checker_exit_code")
    for name in ("control_plane_revalidated", "context_rechecked"):
        need(type(value[name]) is bool, name)
    integer(value["finished_at"], 1)
    for name in ("selected_decision_run_id", "decision_observation_completed_at"):
        if value[name] is not None:
            integer(value[name], 1)
    if value["decision_observation_completed_at"] is not None:
        need(value["decision_observation_completed_at"] <= value["finished_at"], "observation_timeline")
    need(type(value["files"]) is dict and len(value["files"]) <= MEMBER_LIMIT, "acquisition_inventory")
    for name, item in value["files"].items():
        relative_path(name)
        keys(item, ("size_bytes", "sha256"), "member_binding")
        integer(item["size_bytes"], 0, FILE_LIMIT, "member_size")
        digest(item["sha256"])
    same(value["boundary"], BOUNDARY, "boundary")
    complete = value["status"] == "completed"
    if complete:
        need(value["phase"] == "complete" and value["failure"] is None
             and value["adapter_invocation_count"] == 1 and value["adapter_exit_code"] == 0
             and value["checker_exit_codes"] == [0, 0] and value["control_plane_revalidated"]
             and value["context_rechecked"] and value["selected_decision_run_id"] is not None
             and value["decision_observation_completed_at"] is not None, "complete_relationship")
    else:
        need(type(value["failure"]) is str and _CODE.fullmatch(value["failure"]) is not None
             and value["phase"] != "complete", "incomplete_failure")
    if value["adapter_invocation_count"] == 0:
        need(value["adapter_exit_code"] is None and not value["checker_exit_codes"] and not complete,
             "zero_invocation_relationship")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    decision = commands.add_parser("decision", help="Write data only; never execute a guard")
    decision.add_argument("--target-run-id", required=True, type=int)
    decision.add_argument("--target-run-attempt", required=True, type=int)
    decision.add_argument("--target-source-commit", required=True)
    decision.add_argument("--selection-sha256", required=True)
    decision.add_argument("--review-manifest-sha256", required=True)
    decision.add_argument("--decision", required=True, choices=("approve", "reject"))
    decision.add_argument("--acknowledgement", required=True)
    decision.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        target = {name: getattr(args, name) for name in TARGET_FIELDS}
        record = make_decision(origin_from_environment(role="decision"), target, args.decision, args.acknowledgement)
        path, parent, opened = _open_parent(args.out_dir)
        try:
            os.mkdir(path.name, 0o700, dir_fd=parent)
        finally:
            for fd in reversed(opened):
                os.close(fd)
        write_new(path / "decision.json", canonical(record))
    except (CarrierError, OSError) as exc:
        print(getattr(exc, "code", "guard_carrier_decision_io"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
