#!/usr/bin/env python3
"""Bounded, non-semantic IO for the fixed archived Q3 intake.

The selected archive is data. Only reviewed installed tools may execute. These
helpers establish selected bytes and current consumer source identity; they do
not establish metric correctness or historical/current-release applicability.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import io as byte_io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import zipfile

PACK = "PULSE_safe_pack_v0/"
PROFILE_PATH = PACK + "profiles/q3_release_intake_v0.json"
RESULT_SCHEMA = "schemas/metrics/q3_release_intake_v0.schema.json"
PUBLIC_RESULT = PACK + "artifacts/required_gate_inputs/q3_intake_result_v0.json"
ARCHIVE_PATH = "preservation/q3_archived_result_v1/Q3_ARCHIVED_RESULT_v1.zip"
CANONICAL_SPEC = "metrics/specs/q3_fairness_v1.yml"
PRODUCER = PACK + "tools/build_q3_reference_summary.py"
CHECKER = PACK + "tools/check_q3_reference_summary.py"
PREPARER = PACK + "tools/prepare_q3_archived_input_bundle_v0.py"
REFERENCE_PROFILE = PACK + "profiles/q3_reference_recomputation_v0.json"
REFERENCE_INPUT_SCHEMA = "schemas/metrics/q3_input_bundle_v0.schema.json"
REFERENCE_RESULT_SCHEMA = "schemas/metrics/q3_reference_summary_v0.schema.json"
SOURCE_PATHS = (
    PROFILE_PATH, RESULT_SCHEMA, ARCHIVE_PATH, CANONICAL_SPEC,
    PRODUCER, CHECKER, PREPARER, REFERENCE_PROFILE,
    REFERENCE_INPUT_SCHEMA, REFERENCE_RESULT_SCHEMA,
    "schemas/metrics/q3_archived_input_selection_v0.schema.json",
    "schemas/dataset_manifest.schema.json", "metrics/specs/q1_groundedness_v0.yml",
    "metrics/specs/q3_fairness_v0.yml",
    "docs/compute/PULSEMECH_Q3_REFERENCE_RECOMPUTATION_v0.md",
    PACK + "profiles/required_gate_evaluations_v0.json",
    *(PACK + "tools/" + name + ".py" for name in (
        "q3_intake_io_v0", "load_q3_release_intake_v0", "check_q3_release_intake_v0",
        "evaluate_required_gate_v0", "run_recorded_required_gate_evaluations_v0",
        "build_release_grade_candidate_status_v0")),
    ".github/workflows/pulse_ci.yml", "requirements.txt",
)
ARCHIVE_SHA256 = "c192387e5571281f4ec5dcaeb730eff3e3f9149d730d7ef5c94fc26b78847805"
CANONICAL_SPEC_SHA256 = "09fbe0a16ab8aa7631d3a721b4c13f1cc8fe4fc1f1f3d00afd8d090ea6a37005"
PREPARED_NAMES = (
    "dataset_manifest.json", "examples.jsonl", "expected_context.json",
    "input_bundle.json", "input_selection.json", "preparation_manifest.json", "q1_labels.jsonl",
)
MAX_RESULT_BYTES = 1024 * 1024
ERROR_CODES = frozenset({
    "q3_profile_rejected", "q3_source_mismatch", "q3_context_rejected",
    "q3_input_unavailable", "q3_file_rejected", "q3_unstable_input",
    "q3_digest_mismatch", "q3_archive_rejected", "q3_archive_limit",
    "q3_json_rejected", "q3_schema_rejected", "q3_original_report_rejected",
    "q3_replay_rejected", "q3_summary_mismatch", "q3_migration_rejected",
    "q3_metric_failed", "q3_applicability_unestablished", "q3_timeout",
    "q3_cleanup_failed", "q3_public_record_rejected", "q3_admission_rejected",
    "q3_internal_error",
})


class IntakeError(ValueError):
    def __init__(self, code):
        self.code = code if code in ERROR_CODES else "q3_internal_error"
        super().__init__(self.code)


def require(condition, code):
    if not condition:
        raise IntakeError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(raw):
    return {"sha256": digest(raw), "size_bytes": len(raw)}


def encode(value):
    """The unchanged reference tools' canonical representation."""
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def strict_json(raw, maximum=MAX_RESULT_BYTES):
    require(type(raw) is bytes and 0 < len(raw) <= maximum and
            not raw.startswith(b"\xef\xbb\xbf"), "q3_json_rejected")
    def pairs(items):
        require(len({key for key, _ in items}) == len(items), "q3_json_rejected")
        return dict(items)
    def invalid(_):
        raise IntakeError("q3_json_rejected")
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=pairs, parse_constant=invalid)
        require(type(value) is dict, "q3_json_rejected")
        stack, count = [(value, 0)], 0
        while stack:
            item, depth = stack.pop()
            count += 1
            require(depth <= 48 and count <= 100000, "q3_json_rejected")
            if type(item) is str:
                item.encode("utf-8", errors="strict")
            elif type(item) is float:
                require(math.isfinite(item), "q3_json_rejected")
            elif type(item) is dict:
                stack.extend((part, depth + 1) for pair in item.items() for part in pair)
            elif type(item) is list:
                stack.extend((part, depth + 1) for part in item)
        return value
    except (ValueError, UnicodeError, RecursionError) as exc:
        if isinstance(exc, IntakeError):
            raise
        raise IntakeError("q3_json_rejected") from None


def validate(value, schema_raw, definition=None):
    from jsonschema import Draft202012Validator
    schema = strict_json(schema_raw)
    if definition is not None:
        schema = {"$schema": schema["$schema"], "$defs": schema["$defs"],
                  "$ref": "#/$defs/" + definition}
    try:
        Draft202012Validator.check_schema(schema)
        require(not any(Draft202012Validator(schema).iter_errors(value)), "q3_schema_rejected")
    except (ValueError, TypeError, RecursionError):
        raise IntakeError("q3_schema_rejected") from None


def _open_regular(path):
    path = Path(path).absolute()
    require(".." not in path.parts, "q3_file_rejected")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    parent = os.open("/", flags | os.O_DIRECTORY)
    try:
        for component in path.parts[1:-1]:
            child = os.open(component, flags | os.O_DIRECTORY, dir_fd=parent)
            os.close(parent)
            parent = child
        fd = os.open(path.name, flags, dir_fd=parent)
    except OSError:
        raise IntakeError("q3_file_rejected") from None
    finally:
        os.close(parent)
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        raise IntakeError("q3_file_rejected")
    return fd, info


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def read_file(path, maximum, expected=None):
    fd, before = _open_regular(path)
    try:
        require(0 <= before.st_size <= maximum, "q3_file_rejected")
        chunks, size = [], 0
        while True:
            chunk = os.read(fd, min(65536, maximum + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            require(size <= maximum, "q3_file_rejected")
            chunks.append(chunk)
        require(size == before.st_size and _identity(before) == _identity(os.fstat(fd)),
                "q3_unstable_input")
    finally:
        os.close(fd)
    raw = b"".join(chunks)
    if expected is not None:
        require(type(expected) is str and re.fullmatch(r"[0-9a-f]{64}", expected) is not None
                and digest(raw) == expected, "q3_digest_mismatch")
    return raw


def write_new(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=False) as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(fd)
    finally:
        os.close(fd)


@contextmanager
def private_workspace(repo, parent=None):
    repo = Path(repo).absolute()
    base = Path(parent or tempfile.gettempdir()).absolute()
    require(base.is_dir() and not any(p.is_symlink() for p in (base, *base.parents)) and
            base != repo and repo not in base.parents, "q3_file_rejected")
    path = Path(tempfile.mkdtemp(prefix="pulse-q3-intake-", dir=base))
    path.chmod(0o700)
    state = {"path": path, "cleanup_verified": False}
    try:
        yield state
    finally:
        try:
            shutil.rmtree(path)
            state["cleanup_verified"] = not os.path.lexists(path)
        except OSError:
            state["cleanup_verified"] = False
        require(state["cleanup_verified"], "q3_cleanup_failed")


@contextmanager
def interrupt_boundary(seconds=180):
    require(hasattr(signal, "setitimer") and 0 < seconds <= 240, "q3_context_rejected")
    def cancelled(_signum, _frame):
        raise IntakeError("q3_timeout")
    previous_handlers = {s: signal.signal(s, cancelled)
                         for s in (signal.SIGTERM, signal.SIGINT, signal.SIGALRM)}
    previous_timer = signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, *previous_timer)
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)


def private_process(command, *, cwd, environment, timeout, new_session=False):
    child = None
    try:
        child = subprocess.Popen(command, cwd=cwd, env=environment,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, start_new_session=new_session)
        return child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        raise IntakeError("q3_timeout") from None
    except OSError:
        raise IntakeError("q3_input_unavailable") from None
    finally:
        if child is not None:
            if new_session:
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            elif child.poll() is None:
                child.kill()
            try:
                child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                raise IntakeError("q3_cleanup_failed") from None


def run_q3_command(command, *, repo, environment, timeout):
    with private_workspace(repo, environment.get("RUNNER_TEMP")) as work:
        env = dict(environment)
        env["PULSE_Q3_SUPERVISOR_ROOT"] = str(work["path"])
        try:
            rc = private_process(command, cwd=repo, environment=env, timeout=timeout,
                                 new_session=True)
            return rc if rc in (0, 1, 2) else 2
        except IntakeError:
            return 2


def run_reference(repo, arguments, private, tool=CHECKER):
    require(tool in (PRODUCER, CHECKER), "q3_source_mismatch")
    environment = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
                   "TMPDIR": str(private), "PYTHONDONTWRITEBYTECODE": "1"}
    return private_process([sys.executable, "-I", "-B", str(repo / tool), *arguments],
                           cwd=private, environment=environment, timeout=60)


def load_profile(repo):
    profile = strict_json(read_file(repo / PROFILE_PATH, 256 * 1024))
    validate(profile, read_file(repo / RESULT_SCHEMA, 256 * 1024), "profile")
    require(profile["archive"] == {"path": ARCHIVE_PATH, "sha256": ARCHIVE_SHA256,
                                   "size_bytes": 394962, "member_count": 49} and
            profile["migration"]["canonical_spec"] == {
                "path": CANONICAL_SPEC, "sha256": CANONICAL_SPEC_SHA256,
                "size_bytes": 8648, "spec_id": "q3_fairness_v1", "version": "0.2.0"},
            "q3_profile_rejected")
    read_file(repo / CANONICAL_SPEC, 128 * 1024, CANONICAL_SPEC_SHA256)
    return profile


def verify_source_closure(repo, revision):
    require(re.fullmatch(r"[0-9a-f]{40}", revision or "") is not None, "q3_source_mismatch")
    environment = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C",
                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_TERMINAL_PROMPT": "0",
                   "GIT_NO_REPLACE_OBJECTS": "1"}
    def git(arguments):
        try:
            completed = subprocess.run(["/usr/bin/git", "--no-replace-objects", "-c",
                                        "credential.helper=", *arguments], cwd=repo,
                                       env=environment, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       timeout=15, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise IntakeError("q3_source_mismatch") from None
        require(completed.returncode == 0 and len(completed.stdout) <= 65536,
                "q3_source_mismatch")
        return completed.stdout
    require(git(["rev-parse", "--verify", "HEAD^{commit}"]) == revision.encode() + b"\n",
            "q3_source_mismatch")
    entries = {}
    try:
        for row in git(["ls-tree", "-rz", "--full-tree", revision, "--", *SOURCE_PATHS]).split(b"\0"):
            if row:
                left, name = row.split(b"\t")
                mode, kind, oid = left.decode("ascii").split()
                entries[name.decode("ascii")] = (mode, kind, oid)
    except (ValueError, UnicodeError):
        raise IntakeError("q3_source_mismatch") from None
    require(set(entries) == set(SOURCE_PATHS), "q3_source_mismatch")
    sources = []
    for name in sorted(entries):
        raw = read_file(repo / name, 4 * 1024 * 1024)
        mode, kind, oid = entries[name]
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        installed_mode = "100755" if (repo / name).stat().st_mode & 0o111 else "100644"
        require(kind == "blob" and mode == installed_mode and oid == actual,
                "q3_source_mismatch")
        sources.append({"path": name, **binding(raw)})
    return sources


def consumer_context(repo, profile, environment):
    revision = environment.get("GITHUB_SHA", "")
    run_id = environment.get("GITHUB_RUN_ID", "")
    attempt = environment.get("GITHUB_RUN_ATTEMPT", "")
    workflow = environment.get("GITHUB_WORKFLOW", "")
    require(environment.get("GITHUB_REPOSITORY") == profile["repository"] and
            environment.get("GITHUB_WORKSPACE") == str(repo) and
            environment.get("GITHUB_ACTIONS") == "true" and
            environment.get("RUNNER_OS") == "Linux" and workflow == "PULSE CI" and
            re.fullmatch(r"[1-9][0-9]{0,23}", run_id) is not None and
            re.fullmatch(r"[1-9][0-9]{0,5}", attempt) is not None,
            "q3_context_rejected")
    run_key = f"GITHUB_RUN_ID={run_id}|GITHUB_RUN_ATTEMPT={attempt}|GITHUB_WORKFLOW={workflow}"
    require(environment.get("PULSE_RUN_KEY") == run_key, "q3_context_rejected")
    sources = verify_source_closure(repo, revision)
    return {"repository": profile["repository"], "source_commit": revision,
            "run_id": run_id, "run_attempt": int(attempt), "workflow": workflow,
            "run_key": run_key, "role": "arithmetic_replay_consumer"}, sources


def selected_archive(repo, profile):
    """Return verified members without executing or extracting archive paths."""
    raw = read_file(repo / ARCHIVE_PATH, 1024 * 1024, ARCHIVE_SHA256)
    require(len(raw) == profile["archive"]["size_bytes"], "q3_digest_mismatch")
    expected = {item["archive_member"]: item for item in profile["archive_members"]}
    require(len(expected) == 49, "q3_profile_rejected")
    try:
        with zipfile.ZipFile(byte_io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            names = [entry.filename for entry in entries]
            require(len(entries) == 49 and len(set(names)) == len(names) and set(names) == set(expected),
                    "q3_archive_rejected")
            require(sum(entry.file_size for entry in entries) <= 4 * 1024 * 1024,
                    "q3_archive_limit")
            members = {}
            for entry in entries:
                name = entry.filename
                path = PurePosixPath(name)
                mode = entry.external_attr >> 16
                require(not entry.is_dir() and not path.is_absolute() and
                        ".." not in path.parts and "\\" not in name and
                        name == str(path) and not entry.flag_bits & 1 and
                        entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) and
                        (stat.S_IFMT(mode) in (0, stat.S_IFREG)) and
                        0 <= entry.file_size <= 1024 * 1024,
                        "q3_archive_rejected")
                require(entry.file_size == expected[name]["size_bytes"], "q3_archive_limit")
                data = archive.read(entry)
                require(binding(data) == {key: expected[name][key] for key in ("sha256", "size_bytes")},
                        "q3_digest_mismatch")
                members[name] = data
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        if isinstance(exc, IntakeError):
            raise
        raise IntakeError("q3_archive_rejected") from None
    return members


def prepare_inputs(repo, private, profile, environment):
    consumer, sources = consumer_context(repo, profile, environment)
    members = selected_archive(repo, profile)
    for item in profile["immutable_sources"]:
        installed = read_file(repo / item["path"], 1024 * 1024, item["sha256"])
        require(len(installed) == item["size_bytes"] and
                installed == members["source/" + item["path"]], "q3_source_mismatch")
    (private / "prepared_input").mkdir(mode=0o700)
    (private / "results").mkdir(mode=0o700)
    for name in PREPARED_NAMES:
        write_new(private / "prepared_input" / name, members["prepared_input/" + name])
    write_new(private / "results/q3_summary.json", members["results/q3_summary.json"])
    return {"evaluation_binding": consumer, "source_bindings": sources,
            "archive_binding": profile["archive"],
            "original_input_bindings": profile["original_input_bindings"],
            "original_metric_report_binding": profile["original_metric_report_binding"],
            "paths": {"bundle": private / "prepared_input/input_bundle.json",
                      "original_expected": private / "prepared_input/expected_context.json",
                      "original_report": private / "results/q3_summary.json",
                      "replay_expected": private / "replay_expected_context.json",
                      "replay_report": private / "replay_summary.json",
                      "original_receipt": private / "original_receipt.json",
                      "replay_receipt": private / "replay_receipt.json"}}


def empty_result(profile):
    return {"schema_version": "q3_release_intake_result_v0",
            "record_status": "archived_input_intake", "input_valid": False,
            "metric_pass": None, "applicability_pass": False,
            "applicability_status": "UNESTABLISHED", "process_exit": 2,
            "diagnostics": [], "cleanup": "not_created", "evaluation_binding": None,
            "archive_binding": profile["archive"],
            "original_input_bindings": profile["original_input_bindings"],
            "original_metric_report_binding": profile["original_metric_report_binding"],
            "original_observation_subject": None, "replay_context_binding": None,
            "replay_report_binding": None, "replay_expected_context": None,
            "replay_report": None, "original_receipt": None, "replay_receipt": None,
            "source_bindings": [], "current_model_inference_count": 0,
            "original_execution_authenticated": False, "labels_semantically_verified": False,
            "authority_effect": "none", "production_gate_eligible": False}


def fill_common(result, context):
    for key in ("evaluation_binding", "archive_binding", "original_input_bindings",
                "original_metric_report_binding", "source_bindings"):
        result[key] = context[key]
    return result
