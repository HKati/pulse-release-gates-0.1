#!/usr/bin/env python3
"""WP2L: observe one fixed WP2K format-check process; never admit evidence.

capture requires --execute-local and a caller-pinned request. verify is read-only
and checks retained bytes/declarations, not the authenticity of a past process.
Linux/CPython >=3.11; trusted installation/host/parent directories are assumed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import selectors
import signal
import stat
import subprocess
import sys
import time
from typing import Any

PROFILE = "wp2k-local-format-capture-v1"
REQUEST_SCHEMA = "anchor_integrity_format_capture_request_v0_1"
CAPTURE_SCHEMA = "anchor_integrity_format_capture_v0_1"
CHECKER_PATH = "scripts/check_anchor_integrity_v0_contract.py"
CHECKER_SHA256 = "a582220227295330bb00c8be67335f2590ce4edc391faed543e612e47346b180"
ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT = 8 * 1024 * 1024
MAX_CONTROL = 64 * 1024
MAX_PYTHON = 64 * 1024 * 1024
MAX_STREAM = 64 * 1024
CLEANUP_SECONDS = 1.0
CHILD_ENV = {"LANG": "C", "LC_ALL": "C", "TZ": "UTC"}
LOGICAL_ARGV = ["<pinned-python>", "-I", "-S", "-B", "checker.py", "--in", "input.json"]
FILES = ("request.json", "input.json", "checker.py", "runtime.json", "intent.json",
         "stdout.bin", "stderr.bin")
SUCCESS = (b"[OK] anchor_integrity_v0 format contract check passed; "
           b"profile=legacy-v0-strict-format-v1; scope=format_only; "
           b"evidence_verification=not_run; authority_effect=none\n")
# The pinned checker also exits 1 on file access errors. Only its JSON
# rejections and the framed contract diagnostics carry a format verdict.
JSON_REJECTIONS = frozenset(
    b"::error::anchor_integrity_v0: " + code + b"\n" for code in (
        b"duplicate_json_key", b"non_finite_json_number", b"numeric_token_limit",
        b"invalid_json_number", b"input_depth_limit", b"invalid_json_nesting", b"invalid_json",
    )
)
FAILED_HEADER = b"::error::anchor_integrity_v0 format contract check FAILED\n"
DIAGNOSTIC_LIMIT = b"::error::Diagnostic limit reached; further errors may be omitted."
DIAGNOSTIC = re.compile(
    rb"::error::(?:document root must be an object|schema must be 'anchor_integrity_v0'|"
    rb"(?:state|meta|inputs|invariants|recommendation|evidence)?"
    rb"(?:[.][a-z_]+|\[[0-9]+\])* "
    rb"(?:has unexpected keys|missing required key: [a-z_]+|must be [ -~]+))"
)
BOUNDARY = {
    "candidate_status": "diagnostic_only", "authority_effect": "none",
    "release_authority_activation": False, "accepted_as_execution_evidence": False,
    "accepted_as_semantic_support": False, "accepted_as_independent_anchor": False,
    "capture_authenticated": False,
}
STATES = {"completed", "failed", "timed_out", "output_limit", "not_started", "capture_error"}
REASONS = {None, "spawn_failed", "timeout", "output_limit", "unexpected_process_result",
           "capture_io_error", "cleanup_incomplete"}


class Rejected(ValueError):
    """Fixed machine code, without untrusted input or exception text."""


def _need(condition: bool, code: str) -> None:
    if not condition:
        raise Rejected(code)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def _shape(value: Any, keys: set[str]) -> None:
    _need(type(value) is dict and set(value) == keys, "invalid_object_shape")


def _integer(value: Any, minimum: int, maximum: int) -> None:
    _need(type(value) is int and minimum <= value <= maximum, "invalid_integer")


def _digest(value: Any) -> None:
    _need(type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
          "invalid_digest")


def _identifier(value: Any) -> None:
    _need(type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value)
          is not None, "invalid_identifier")


def _decode(raw: bytes) -> dict[str, Any]:
    _need(len(raw) <= MAX_CONTROL, "control_size_limit")
    depth = 0
    quoted = escaped = False
    for b in raw:
        if quoted:
            if escaped:
                escaped = False
            elif b == 92:
                escaped = True
            elif b == 34:
                quoted = False
        elif b == 34:
            quoted = True
        elif b in (91, 123):
            depth += 1
            _need(depth <= 16, "control_depth_limit")
        elif b in (93, 125):
            depth -= 1
            _need(depth >= 0, "invalid_control_json")
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        value: dict[str, Any] = {}
        for key, item in items:
            _need(key not in value, "duplicate_control_key")
            value[key] = item
        return value
    def invalid_number(_token: str) -> None:
        raise Rejected("non_integer_control_number")
    def integer(token: str) -> int:
        _need(len(token) <= 32, "control_number_limit")
        return int(token)
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                           parse_int=integer, parse_float=invalid_number,
                           parse_constant=invalid_number)
    except Rejected:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Rejected("invalid_control_json") from exc
    _need(type(value) is dict, "invalid_control_root")
    return value


def _identity(st: os.stat_result) -> tuple[int, ...]:
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def _read(path: Path, limit: int) -> bytes:
    _need(not path.is_symlink(), "symlink_rejected")
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    try:
        fd = os.open(path, flags)
        try:
            before = os.fstat(fd)
            _need(stat.S_ISREG(before.st_mode), "not_regular")
            _need(before.st_size <= limit, "file_size_limit")
            with os.fdopen(fd, "rb", closefd=False) as stream:
                raw = stream.read(limit + 1)
            after = os.fstat(fd)
            _need(len(raw) <= limit, "file_size_limit")
            _need(_identity(before) == _identity(after) and len(raw) == after.st_size,
                  "file_changed_during_read")
        finally:
            os.close(fd)
    except OSError as exc:
        raise Rejected("file_unavailable") from exc
    return raw


def _write_new(path: Path, raw: bytes) -> None:
    # Fixed child names in a newly reserved private directory; never overwrite.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _descriptor(raw: bytes) -> dict[str, Any]:
    return {"byte_length": len(raw), "sha256": _sha(raw)}


def _check_descriptor(value: Any, limit: int) -> None:
    _shape(value, {"byte_length", "sha256"})
    _integer(value["byte_length"], 0, limit)
    _digest(value["sha256"])


def _host() -> None:
    _need(sys.platform.startswith("linux") and sys.implementation.name == "cpython"
          and sys.version_info >= (3, 11)
          and all(hasattr(os, n) for n in ("O_NOFOLLOW", "O_NONBLOCK", "killpg")),
          "unsupported_host")


def runtime_identity() -> dict[str, Any]:
    """Observation of this installation, not a trusted runtime enrollment."""
    _host()
    executable = Path(sys.executable).resolve(strict=True)
    raw = _read(executable, MAX_PYTHON)
    return {"executable": str(executable), **_descriptor(raw),
            "implementation": sys.implementation.name,
            "version": list(sys.version_info[:3]), "system": "Linux",
            "machine": platform.machine(), "closure_verified": False}


def _validate_request(request: dict[str, Any]) -> None:
    _shape(request, {"schema_version", "profile", "execution_id", "challenge", "subject",
                     "input", "checker_sha256", "python", "limits"})
    _need(request["schema_version"] == REQUEST_SCHEMA and request["profile"] == PROFILE,
          "unsupported_profile")
    _identifier(request["execution_id"])
    _digest(request["challenge"])
    _shape(request["subject"], {"subject_id", "run_id"})
    _identifier(request["subject"]["subject_id"])
    if request["subject"]["run_id"] is not None:
        _identifier(request["subject"]["run_id"])
    _check_descriptor(request["input"], MAX_INPUT)
    _check_descriptor(request["python"], MAX_PYTHON)
    _need(request["python"]["byte_length"] > 0, "empty_interpreter")
    _need(request["checker_sha256"] == CHECKER_SHA256, "checker_not_allowlisted")
    limits = request["limits"]
    _shape(limits, {"timeout_ms", "stdout_bytes", "stderr_bytes"})
    _integer(limits["timeout_ms"], 100, 10_000)
    _integer(limits["stdout_bytes"], 0, MAX_STREAM)
    _integer(limits["stderr_bytes"], 1, MAX_STREAM)


def _result(returncode: int | None, stdout: bytes, stderr: bytes) -> str | None:
    if stdout:
        return None
    if returncode == 0 and stderr == SUCCESS:
        return "valid"
    if returncode != 1:
        return None
    if stderr in JSON_REJECTIONS:
        return "invalid"
    if not (stderr.startswith(FAILED_HEADER) and stderr.endswith(b"\n")) or b"[OK]" in stderr:
        return None
    lines = stderr[len(FAILED_HEADER):-1].split(b"\n")
    if len(lines) == 65 and lines[-1] == DIAGNOSTIC_LIMIT:
        lines.pop()
    elif len(lines) >= 64:
        return None
    return "invalid" if all(DIAGNOSTIC.fullmatch(line) for line in lines) else None


def _observe(executable: str, directory: Path, limits: dict[str, int]) -> dict[str, Any]:
    """One fixed invocation. Dual pipes are drained incrementally with byte limits.

    This is not a general runner API: only the installed allowlisted checker is
    staged by capture(). Tests inject controlled processes at the Popen boundary.
    """
    start = time.monotonic_ns()
    deadline = start + limits["timeout_ms"] * 1_000_000
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    eof = {"stdout": False, "stderr": False}
    truncated = {"stdout": False, "stderr": False}
    state, reason, process = "completed", None, None
    returncode = None
    cleanup_complete = True
    sel = selectors.DefaultSelector()
    try:
        try:
            process = subprocess.Popen(
                [executable, *LOGICAL_ARGV[1:]], cwd=directory,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                env=dict(CHILD_ENV), shell=False, close_fds=True,
                start_new_session=True, umask=0o077,
            )
        except (OSError, ValueError):
            state, reason = "not_started", "spawn_failed"
        if process is not None:
            for name in ("stdout", "stderr"):
                pipe = getattr(process, name)
                os.set_blocking(pipe.fileno(), False)
                sel.register(pipe, selectors.EVENT_READ, name)
            while sel.get_map() or process.poll() is None:
                remaining = (deadline - time.monotonic_ns()) / 1e9
                if remaining <= 0:
                    state, reason = "timed_out", "timeout"
                    break
                events = sel.select(min(remaining, 0.05)) if sel.get_map() else ()
                if not events and not sel.get_map():
                    time.sleep(min(remaining, 0.01))
                for key, _mask in events:
                    name = key.data
                    room = limits[name + "_bytes"] - len(buffers[name])
                    try:
                        chunk = os.read(key.fileobj.fileno(), min(8192, room + 1))
                    except BlockingIOError:
                        continue
                    if not chunk:
                        eof[name] = True
                        sel.unregister(key.fileobj)
                    else:
                        buffers[name].extend(chunk[:room])
                        if len(chunk) > room:
                            truncated[name] = True
                            state, reason = "output_limit", "output_limit"
                            break
                if state != "completed":
                    break
            if state == "completed":
                returncode = process.wait(timeout=max(0.001, (deadline - time.monotonic_ns()) / 1e9))
    except subprocess.TimeoutExpired:
        state, reason = "timed_out", "timeout"
    except (OSError, ValueError):
        state, reason = "capture_error", "capture_io_error"
    except BaseException:
        state, reason = "capture_error", "capture_io_error"
        raise
    finally:
        sel.close()
        if process is not None:
            if state != "completed":
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                except OSError:
                    cleanup_complete = False
            for name in ("stdout", "stderr"):
                pipe = getattr(process, name)
                if pipe is not None:
                    pipe.close()
            try:
                returncode = process.wait(timeout=CLEANUP_SECONDS)
            except subprocess.TimeoutExpired:
                cleanup_complete = False
            if not cleanup_complete:
                state, reason = "capture_error", "cleanup_incomplete"
    elapsed = time.monotonic_ns() - start
    if state == "completed" and elapsed > limits["timeout_ms"] * 1_000_000:
        state, reason = "timed_out", "timeout"
    stdout, stderr = bytes(buffers["stdout"]), bytes(buffers["stderr"])
    result = None
    if state == "completed":
        result = _result(returncode, stdout, stderr)
        if result is None:
            state, reason = "failed", "unexpected_process_result"
    complete = process is not None and all(eof.values()) and not any(truncated.values())
    return {"state": state, "reason": reason, "started": process is not None,
            "pid": process.pid if process is not None else None,
            "exit_code": returncode, "duration_ns": elapsed,
            "cleanup_complete": cleanup_complete, "format_result": result,
            "streams_complete": complete, "truncated": truncated,
            "stdout": stdout, "stderr": stderr}


def _intent(request: dict[str, Any], request_raw: bytes, runtime_raw: bytes) -> dict[str, Any]:
    return {"schema_version": "anchor_integrity_local_intent_v0_1",
            "profile": PROFILE, "execution_id": request["execution_id"],
            "challenge": request["challenge"], "request_sha256": _sha(request_raw),
            "runtime_sha256": _sha(runtime_raw), "input": request["input"],
            "checker_sha256": CHECKER_SHA256, "logical_argv": LOGICAL_ARGV,
            "environment": CHILD_ENV, "event": "local_intent_before_spawn",
            "external_precommitment_established": False}


def capture(request_path: Path, expected_request_sha256: str, input_path: Path,
            out: Path, *, execute_local: bool = False) -> dict[str, Any]:
    _need(execute_local is True, "explicit_local_execution_required")
    _host()
    _digest(expected_request_sha256)
    raw_request = _read(request_path, MAX_CONTROL)
    _need(_sha(raw_request) == expected_request_sha256, "request_digest_mismatch")
    request = _decode(raw_request)
    _validate_request(request)
    _need(not os.path.samefile(request_path, input_path), "input_role_alias")
    raw_input = _read(input_path, MAX_INPUT)
    _need(_descriptor(raw_input) == request["input"], "input_binding_mismatch")
    raw_checker = _read(ROOT / CHECKER_PATH, MAX_CONTROL)
    _need(_sha(raw_checker) == CHECKER_SHA256, "installed_checker_mismatch")
    runtime = runtime_identity()
    _need({k: runtime[k] for k in ("byte_length", "sha256")} == request["python"],
          "interpreter_binding_mismatch")
    _need(not out.is_symlink() and not out.exists(), "output_already_exists")
    _need(out.parent.is_dir(), "output_parent_missing")
    out.mkdir(mode=0o700, exist_ok=False)
    raw_runtime = _json(runtime)
    materials = {"request.json": raw_request, "input.json": raw_input,
                 "checker.py": raw_checker, "runtime.json": raw_runtime,
                 "intent.json": _json(_intent(request, raw_request, raw_runtime))}
    for name, raw in materials.items():
        _write_new(out / name, raw)
    # intent.json is flushed before this single attempt. This is local ordering,
    # NOT independent precommitment, freshness or a global anti-replay registry.
    observation = _observe(runtime["executable"], out.resolve(), request["limits"])
    for name, expected in materials.items():
        _need(_read(out / name, max(len(expected), 1)) == expected, "retained_material_changed")
    for stream in ("stdout", "stderr"):
        raw = observation.pop(stream)
        materials[stream + ".bin"] = raw
        _write_new(out / (stream + ".bin"), raw)
    result = {"schema_version": CAPTURE_SCHEMA, "profile": PROFILE,
              **BOUNDARY, "observation_basis": ("local_process_observation" if observation["started"]
                  else "local_preflight_and_spawn_failure"),
              "execution_id": request["execution_id"], "challenge": request["challenge"],
              "subject": request["subject"], "request_sha256": expected_request_sha256,
              "logical_argv": LOGICAL_ARGV, "environment": CHILD_ENV,
              "files": {name: _descriptor(materials[name]) for name in FILES},
              "process": observation,
              "observer_authentication": {"status": "not_run", "result": None},
              "runtime_closure_verification": {"status": "not_run", "result": None},
              "freshness_verification": {"status": "not_run", "result": None}}
    _validate_capture(result, request, materials)
    _write_new(out / "capture.json", _json(result))
    return result


def _validate_capture(report: dict[str, Any], request: dict[str, Any],
                      materials: dict[str, bytes]) -> None:
    _shape(report, {"schema_version", "profile", *BOUNDARY, "observation_basis", "execution_id",
                    "challenge", "subject", "request_sha256", "logical_argv", "environment",
                    "files", "process", "observer_authentication", "runtime_closure_verification",
                    "freshness_verification"})
    _need(report["schema_version"] == CAPTURE_SCHEMA and report["profile"] == PROFILE,
          "unsupported_capture")
    for key, expected in BOUNDARY.items():
        _need(type(report[key]) is type(expected) and report[key] == expected, "boundary_promotion")
    _need(report["observation_basis"] in ("local_process_observation", "local_preflight_and_spawn_failure"),
          "invalid_observation_basis")
    for key in ("execution_id", "challenge", "subject"):
        _need(report[key] == request[key], "capture_scope_mismatch")
    _need(report["request_sha256"] == _sha(materials["request.json"]), "capture_request_mismatch")
    _need(report["logical_argv"] == LOGICAL_ARGV and report["environment"] == CHILD_ENV,
          "invocation_mismatch")
    for key in ("observer_authentication", "runtime_closure_verification", "freshness_verification"):
        _need(report[key] == {"status": "not_run", "result": None}, "unperformed_check_promoted")
    _shape(report["files"], set(FILES))
    for name in FILES:
        _check_descriptor(report["files"][name], MAX_INPUT)
        _need(report["files"][name] == _descriptor(materials[name]), "capture_file_mismatch")
    _need(report["files"]["input.json"] == request["input"], "capture_input_mismatch")
    _need(_sha(materials["checker.py"]) == CHECKER_SHA256, "capture_checker_mismatch")
    runtime = _decode(materials["runtime.json"])
    _shape(runtime, {"executable", "byte_length", "sha256", "implementation", "version",
                     "system", "machine", "closure_verified"})
    _check_descriptor({k: runtime[k] for k in ("byte_length", "sha256")}, MAX_PYTHON)
    _need({k: runtime[k] for k in ("byte_length", "sha256")} == request["python"],
          "capture_runtime_mismatch")
    _need(type(runtime["executable"]) is str and runtime["executable"].startswith("/")
          and len(runtime["executable"]) <= 4096 and "\0" not in runtime["executable"],
          "invalid_runtime_path")
    _need(runtime["closure_verified"] is False and runtime["implementation"] == "cpython"
          and runtime["system"] == "Linux" and type(runtime["machine"]) is str
          and len(runtime["machine"]) <= 128, "invalid_runtime_metadata")
    version = runtime["version"]
    _need(type(version) is list and len(version) == 3, "invalid_runtime_version")
    for part in version:
        _integer(part, 0, 999)
    _need(version[0] == 3 and version[1] >= 11, "unsupported_runtime_version")
    _need(materials["intent.json"] == _json(_intent(request, materials["request.json"],
                                                     materials["runtime.json"])),
          "intent_binding_mismatch")
    process = report["process"]
    _shape(process, {"state", "reason", "started", "pid", "exit_code", "duration_ns",
                     "cleanup_complete", "format_result", "streams_complete", "truncated"})
    _need(type(process["state"]) is str and process["state"] in STATES, "invalid_process_state")
    _need(process["reason"] is None or type(process["reason"]) is str, "invalid_process_reason")
    _need(process["reason"] in REASONS, "invalid_process_reason")
    for key in ("started", "cleanup_complete", "streams_complete"):
        _need(type(process[key]) is bool, "invalid_process_flag")
    _integer(process["duration_ns"], 0, 86_400_000_000_000)
    _shape(process["truncated"], {"stdout", "stderr"})
    for name in ("stdout", "stderr"):
        _need(type(process["truncated"][name]) is bool, "invalid_stream_flag")
        _need(len(materials[name + ".bin"]) <= request["limits"][name + "_bytes"],
              "retained_stream_limit")
    if process["exit_code"] is not None:
        _integer(process["exit_code"], -255, 255)
    if process["pid"] is not None:
        _integer(process["pid"], 1, 2**31 - 1)
    _need((process["pid"] is not None) == process["started"], "pid_started_mismatch")
    _need(report["observation_basis"] == ("local_process_observation" if process["started"]
          else "local_preflight_and_spawn_failure"), "observation_started_mismatch")
    if not process["started"]:
        _need(process["state"] == "not_started" and process["reason"] == "spawn_failed"
              and process["exit_code"] is None and not process["streams_complete"]
              and all(not materials[n + ".bin"] for n in ("stdout", "stderr")),
              "invalid_not_started_state")
    else:
        _need(process["state"] != "not_started", "invalid_started_state")
        _need(not process["cleanup_complete"] or process["exit_code"] is not None,
              "missing_reaped_exit")
    limited = any(process["truncated"].values())
    if limited:
        # The observer stops at the first excess byte, after storing the full prefix.
        _need(sum(process["truncated"].values()) == 1, "multiple_stream_overflows")
        stream = next(name for name, flag in process["truncated"].items() if flag)
        _need(len(materials[stream + ".bin"]) == request["limits"][stream + "_bytes"],
              "overflow_prefix_mismatch")
        _need(not process["streams_complete"] and (process["state"] == "output_limit"
              or process["reason"] == "cleanup_incomplete"),
              "truncation_promoted")
    _need(process["cleanup_complete"] == (process["reason"] != "cleanup_incomplete"),
          "cleanup_result_mismatch")
    deadline_ns = request["limits"]["timeout_ms"] * 1_000_000
    if process["state"] == "timed_out":
        _need(process["duration_ns"] >= deadline_ns, "premature_timeout")
    elif process["state"] in ("completed", "failed"):
        _need(process["duration_ns"] <= deadline_ns, "completed_time_limit")
    if process["state"] == "completed":
        expected = _result(process["exit_code"], materials["stdout.bin"], materials["stderr.bin"])
        _need(process["started"] and process["cleanup_complete"] and process["streams_complete"]
              and not limited and process["reason"] is None and expected is not None
              and process["format_result"] == expected, "invalid_completed_result")
    else:
        _need(process["format_result"] is None and process["reason"] is not None,
              "incomplete_result_promoted")
        reasons = {"failed": "unexpected_process_result", "timed_out": "timeout",
                   "output_limit": "output_limit", "not_started": "spawn_failed"}
        if process["state"] in reasons:
            _need(process["reason"] == reasons[process["state"]], "state_reason_mismatch")
        if process["state"] == "failed":
            _need(process["streams_complete"] and process["exit_code"] is not None
                  and _result(process["exit_code"], materials["stdout.bin"], materials["stderr.bin"]) is None,
                  "invalid_failure_result")
        if process["state"] == "capture_error":
            _need(process["reason"] in ("capture_io_error", "cleanup_incomplete"),
                  "invalid_capture_error_reason")
        if process["state"] == "output_limit":
            _need(limited, "missing_stream_overflow")


def verify(root: Path, expected_capture_sha256: str,
           expected_request_sha256: str) -> dict[str, Any]:
    """No process execution and no import of a retained source file."""
    _host()
    _digest(expected_capture_sha256)
    _digest(expected_request_sha256)
    _need(root.is_dir() and not root.is_symlink(), "invalid_capture_root")
    names: set[str] = set()
    allowed = {*FILES, "capture.json"}
    with os.scandir(root) as entries:
        for entry in entries:
            _need(entry.name in allowed and entry.name not in names, "capture_inventory_mismatch")
            names.add(entry.name)
    _need(names == allowed, "capture_inventory_mismatch")
    identities = set()
    for name in (*FILES, "capture.json"):
        info = (root / name).lstat()
        identity = (info.st_dev, info.st_ino)
        _need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and identity not in identities,
              "capture_file_alias_or_type")
        identities.add(identity)
    raw_capture = _read(root / "capture.json", MAX_CONTROL)
    _need(_sha(raw_capture) == expected_capture_sha256, "capture_digest_mismatch")
    report = _decode(raw_capture)
    materials = {}
    for name in FILES:
        limit = MAX_INPUT if name == "input.json" else MAX_CONTROL
        materials[name] = _read(root / name, limit)
    _need(_sha(materials["request.json"]) == expected_request_sha256, "request_digest_mismatch")
    request = _decode(materials["request.json"])
    _validate_request(request)
    _validate_capture(report, request, materials)
    return {"status": "LOCAL_FORMAT_CAPTURE_CONSISTENT", **BOUNDARY,
            "request_sha256": expected_request_sha256,
            "capture_sha256": expected_capture_sha256,
            "execution_id": request["execution_id"], "process_state": report["process"]["state"],
            "format_result_declaration": report["process"]["format_result"],
            "historical_execution_authenticated": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("runtime", allow_abbrev=False, help="Inspect this interpreter; not trusted enrollment")
    c = sub.add_parser("capture", allow_abbrev=False, help="Explicitly run only the fixed WP2K checker")
    c.add_argument("--execute-local", action="store_true")
    c.add_argument("--request", type=Path, required=True)
    c.add_argument("--expected-request-sha256", required=True)
    c.add_argument("--input", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    v = sub.add_parser("verify", allow_abbrev=False, help="Read-only local byte/contract consistency")
    v.add_argument("--capture-root", type=Path, required=True)
    v.add_argument("--expected-capture-sha256", required=True)
    v.add_argument("--expected-request-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "runtime":
            result = runtime_identity()
            code = 0
        elif args.command == "capture":
            report = capture(args.request, args.expected_request_sha256, args.input,
                             args.out, execute_local=args.execute_local)
            code = 0 if report["process"]["state"] == "completed" else 1
            result = {"status": "LOCAL_FORMAT_EXECUTION_CAPTURED" if code == 0
                      else "LOCAL_FORMAT_EXECUTION_INCOMPLETE", **BOUNDARY,
                      "capture_sha256": _sha(_json(report)),
                      "request_sha256": report["request_sha256"],
                      "process_state": report["process"]["state"],
                      "format_result": report["process"]["format_result"]}
        else:
            result = verify(args.capture_root, args.expected_capture_sha256,
                            args.expected_request_sha256)
            code = 0
        sys.stdout.buffer.write(_json(result))
        return code
    except Rejected as exc:
        sys.stderr.write(f"anchor_format_capture: {exc}\n")
        return 2
    except (OSError, ValueError, OverflowError, RecursionError):
        sys.stderr.write("anchor_format_capture: local_io_or_runtime_error\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
