#!/usr/bin/env python3
"""Selected inputs and safe data utilities for native-entry development v0.

This is a development protocol, not an authorized native request.  It preserves
the accepted scripted selection unchanged and gives new transition/snapshot
code an explicit separate origin.  No helper, compiler, probe or subject runs.
The complete host qualifier and native source/operation closure remain pending.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import tarfile
from types import MappingProxyType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_capability_v0 as capability

PROFILE = "linux_x86_64_containment_entry_native_development_v0"
TARGET_PROFILE = "linux_x86_64_original_bwrap_minimal_entry_exec_stop_v0"
REQUEST_TYPE = "required_gate_idempotence_containment_entry_native_development_request_v0"
BASE_COMMIT = "45475bfe027c6d5bd9e9bd89fea18559401ea1a8"
ORIGIN = "authored_native_entry_development_control"
POLICY_PATH = "docs/compute/required_gate_idempotence_containment_entry_native_v0/policy_v0.json"
REVIEW_PATH = "docs/compute/required_gate_idempotence_containment_entry_native_v0/reviewed_sources_v0.json"
SCHEMA_PATH = "schemas/required_gate_idempotence_containment_entry_native_v0.schema.json"
ARCHIVE_PATH = "preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0.orig.tar.xz"
ARCHIVE_BINDING = {"size_bytes": 126452, "sha256": "9760d007363e3abba7c747489910f9f82d9fca53ba3bd3282e396fa3c97a3314"}
REVIEWED_MEMBERS = {
    "bubblewrap-0.12.0/bubblewrap.c": {"size_bytes": 113001, "sha256": "3f17ee26057cae9d660801ca8d9ba84722f1bafdcd072d5151ee1c64eeeb15f4"},
    "bubblewrap-0.12.0/network.c": {"size_bytes": 5429, "sha256": "1cfe04fcc38d33d5197feb96fc503d3fd51d234fb9392699a00bf4780ed6e9f0"},
}
LIMITS = {"attempts": 1, "retries": 0, "tasks": 3, "births": 2,
          "events": 8192, "cleanup_event_reserve": 128,
          "observation_seconds": 30, "cleanup_seconds": 5,
          "stdout_bytes": 65536, "stderr_bytes": 4096,
          "capture_bytes": 33554432, "capture_members": 2048,
          "cleanup_byte_reserve": 262144, "record_byte_reserve": 262144,
          "raw_read_bytes": 65536, "memory_bytes_per_stop": 1048576,
          "request_bytes": 262144}
BOUNDARY = {"development_only": True, "native_execution_observed": False,
            "native_retry_authorized": False,
            "native_collection_available": False, "full_native_source_closure_reviewed": False,
            "full_host_qualification_completed": False, "original_signature_admitted": False,
            "startup_helper_execution_observed": False, "containment_observed": False,
            "physical_execution_authenticated": False, "source_binary_equivalence_verified": False,
            "privileged_filter_readback": False, "execution_authorized": False,
            "static_entry_instructions_executed": False, "selected_python_executed": False,
            "bootstrap_execution_observed": False, "operator_application_count": 0,
            "model_call_count": 0, "b2_complete": False, "metric_pass": None,
            "authority_effect": "none"}
MISSING_NATIVE_OBLIGATIONS = (
    "complete_native_source_and_syscall_closure",
    "selected_glibc_network_setup_closure",
    "authenticated_bubblewrap_build_dependency_closure",
    "fresh_original_signature_and_explicit_policy_admission",
    "complete_same_observer_same_host_qualification",
    "reviewed_original_attempt_transport_and_watchdog",
    "separate_owner_native_execution_decision",
)
SOURCE_PATHS = (
    "tools/required_gate_idempotence_containment_entry_native_v0.py",
    "tools/prepare_required_gate_idempotence_containment_entry_native_v0.py",
    "tools/required_gate_idempotence_containment_entry_native_state_v0.py",
    "tools/required_gate_idempotence_containment_entry_native_observer_v0.py",
    "tools/collect_required_gate_idempotence_containment_entry_native_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_snapshots_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_native_v0.py",
    "tools/required_gate_idempotence_containment_entry_capability_v0.py",
    SCHEMA_PATH, POLICY_PATH, REVIEW_PATH, capability.SELECTION_PATH,
)
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
_SHA = re.compile(r"[0-9a-f]{64}\Z")


class NativeEntryError(ValueError):
    def __init__(self, code):
        value = str(code)
        self.code = value if value.startswith("native_entry_") else "native_entry_" + value
        super().__init__(self.code)


def need(condition, code):
    if not condition:
        raise NativeEntryError(code)


def uint(value, code, low=0, high=(1 << 64) - 1):
    need(type(value) is int and low <= value <= high, code)
    return value


def canonical(value):
    try:
        return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                           allow_nan=False) + "\n").encode("ascii")
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise NativeEntryError("canonical_value") from exc


def binding(raw):
    need(type(raw) is bytes, "binding_type")
    return {"size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _pairs(rows):
    result = {}
    for key, value in rows:
        need(key not in result, "duplicate_json_key")
        result[key] = value
    return result


def _bad_number(_value):
    raise NativeEntryError("noninteger_json")


def parse(raw, maximum=33554432):
    need(type(raw) is bytes and 0 < len(raw) <= maximum, "json_extent")
    try:
        result = json.loads(raw.decode("ascii"), object_pairs_hook=_pairs,
                            parse_float=_bad_number, parse_constant=_bad_number)
    except NativeEntryError:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise NativeEntryError("invalid_json") from exc
    pending, count = [(result, 0)], 0
    while pending:
        item, depth = pending.pop()
        count += 1
        need(depth <= 24 and count <= 2000000, "json_structure")
        if type(item) is dict:
            need(all(type(k) is str and 0 < len(k) <= 128 for k in item), "json_key")
            pending.extend((v, depth + 1) for v in item.values())
        elif type(item) is list:
            need(len(item) <= 65536, "json_list")
            pending.extend((v, depth + 1) for v in item)
        elif type(item) is str:
            need(len(item) <= 4 * 1024 * 1024, "json_string")
        else:
            need(item is None or type(item) is bool or type(item) is int
                 and -(1 << 64) < item < (1 << 64), "json_scalar")
    return result


def keys(value, expected, code):
    need(type(value) is dict and set(value) == set(expected), code)


def unhex(value, maximum=65536, *, size=None, empty=False):
    need(type(value) is str and len(value) % 2 == 0 and len(value) <= maximum * 2
         and (bool(value) or empty) and re.fullmatch(r"[0-9a-f]*", value), "raw_hex")
    raw = bytes.fromhex(value)
    need(size is None or len(raw) == size, "raw_size")
    return raw


def expected_digest(value):
    need(type(value) is str and _SHA.fullmatch(value), "expected_digest")
    return value


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def open_directory(path):
    absolute = Path(os.path.abspath(os.fspath(path)))
    descriptor = os.open(absolute.anchor, _DIR_FLAGS)
    try:
        for part in absolute.parts[1:]:
            following = os.open(part, _DIR_FLAGS, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = following
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def read_regular(path, maximum, *, empty=False):
    uint(maximum, "file_limit", 1, 128 * 1024 * 1024)
    absolute = Path(os.path.abspath(os.fspath(path)))
    parent = open_directory(absolute.parent)
    fd = None
    try:
        fd = os.open(absolute.name, _FILE_FLAGS, dir_fd=parent)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and (0 if empty else 1) <= before.st_size <= maximum, "file_type_or_size")
        raw = bytearray()
        while len(raw) <= maximum:
            block = os.read(fd, min(65536, maximum + 1 - len(raw)))
            if not block:
                break
            raw.extend(block)
        need(len(raw) == before.st_size and len(raw) <= maximum
             and (bool(raw) or empty), "file_extent")
        need(_identity(os.fstat(fd)) == _identity(before)
             == _identity(os.stat(absolute.name, dir_fd=parent, follow_symlinks=False)), "file_changed")
        public_parent = open_directory(absolute.parent)
        try:
            need(_identity(os.fstat(public_parent))[:2] == _identity(os.fstat(parent))[:2], "parent_replaced")
            need(_identity(os.stat(absolute.name, dir_fd=public_parent, follow_symlinks=False))
                 == _identity(before), "public_file_replaced")
        finally:
            os.close(public_parent)
        return bytes(raw)
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def policy_document():
    return {"record_type": "required_gate_idempotence_containment_entry_native_development_policy_v0",
            "profile": PROFILE, "target_profile": TARGET_PROFILE, "limits": dict(LIMITS),
            "origin": ORIGIN, "boundary": dict(BOUNDARY),
            "missing_native_obligations": list(MISSING_NATIVE_OBLIGATIONS),
            "legacy_scripted_profile_unchanged": True,
            "source_transition_scope": ["launcher_nnp_reassertion", "source_dumpability",
                "selected_binary_bound_capability_drop_iterations", "launcher_prebirth_wait",
                "second_userns_transition_and_expected_denial", "selected_setup_calls"],
            "capability_iteration": {"selection_path": capability.SELECTION_PATH,
                "role": "R", "passes": 2, "first_capability": 0,
                "last_capability": capability.CAP_LAST_CAP,
                "calls_per_pass": capability.CALLS_PER_PASS,
                "result_scope": "complete_attempted_iteration",
                "allowed_returns": [0, -1, -22],
                "successful_return_status": "setpcap_effective_and_exact_capability_postcondition",
                "buildinfo_signature_verified": False,
                "authenticated_build_dependency_closure": False},
            "snapshot_scope": ["helper_fds", "native_maps", "namespace_state", "readonly_view",
                               "terminal_task", "l_monitor", "filter_submission"],
            "native_preflight": "reject_before_argument_inspection_or_side_effects"}


def reviewed_source_document():
    return {"record_type": "required_gate_idempotence_containment_entry_native_reviewed_sources_v0",
            "baseline_commit": BASE_COMMIT, "archive": {"path": ARCHIVE_PATH, **ARCHIVE_BINDING},
            "members": [{"member": k, **v} for k, v in sorted(REVIEWED_MEMBERS.items())],
            "review_scope": "source_transition_and_snapshot_development",
            "complete_native_source_closure": False,
            "network_source_reviewed_but_native_route_unqualified": True,
            "capability_selection": {"path": capability.SELECTION_PATH,
                "review_scope": "selected_binary_iteration_and_recorded_build_header",
                "buildinfo_signature_verified": False,
                "authenticated_build_dependency_closure": False},
            "source_binary_equivalence_verified": False, "authority_effect": "none"}


def verify_reviewed_sources(*, bwrap_elf, arguments_raw):
    policy_raw = read_regular(ROOT / POLICY_PATH, LIMITS["request_bytes"])
    review_raw = read_regular(ROOT / REVIEW_PATH, LIMITS["request_bytes"])
    need(canonical(parse(policy_raw)) == canonical(policy_document()), "policy_changed")
    need(canonical(parse(review_raw)) == canonical(reviewed_source_document()), "review_selection_changed")
    raw = read_regular(ROOT / ARCHIVE_PATH, ARCHIVE_BINDING["size_bytes"])
    need(binding(raw) == ARCHIVE_BINDING, "source_archive_changed")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        seen, found, total = set(), {}, 0
        for member in archive:
            need(member.name not in seen and len(seen) < 512, "source_archive_roster")
            seen.add(member.name)
            need(0 <= member.size <= 2 * 1024 * 1024, "source_member_extent")
            total += member.size
            need(total <= 8 * 1024 * 1024, "source_decoded_extent")
            if member.name in REVIEWED_MEMBERS:
                need(member.isfile() and not member.issym() and not member.islnk(), "source_member_type")
                stream = archive.extractfile(member)
                need(stream is not None, "source_member_missing")
                value = stream.read(member.size + 1)
                need(binding(value) == REVIEWED_MEMBERS[member.name], "source_member_changed")
                found[member.name] = value
        need(set(found) == set(REVIEWED_MEMBERS), "source_members_missing")
    evidence = {path: raw if path == ARCHIVE_PATH else
        read_regular(ROOT / path, selected["size_bytes"])
        for path, selected in capability.EVIDENCE_BINDINGS.items()}
    try:
        iteration = capability.verify_selection(bwrap_elf=bwrap_elf, arguments_raw=arguments_raw,
            selection_raw=read_regular(ROOT / capability.SELECTION_PATH, LIMITS["request_bytes"]),
            evidence=evidence)
    except capability.CapabilitySelectionError as exc:
        raise NativeEntryError(exc.code) from exc
    return {"policy": binding(policy_raw), "reviewed_sources": binding(review_raw),
            "archive": dict(ARCHIVE_BINDING), "members": sorted(found),
            "capability_iteration": iteration}


def source_inventory():
    return [{"path": path, **binding(read_regular(ROOT / path, 1048576))}
            for path in sorted(SOURCE_PATHS)]


@dataclass(frozen=True)
class PreparedNativeDevelopment:
    request_bytes: bytes
    control_request_bytes: bytes
    startup_report_bytes: bytes
    payloads: object


def prepare():
    """Fresh selected-byte/build reconstruction; never cryptographic/native admission."""
    import required_gate_idempotence_containment_entry_v0 as legacy
    import check_required_gate_idempotence_containment_entry_v0 as control
    before = source_inventory()
    prepared = legacy.prepare()
    control.verify_request(request_bytes=prepared.request_bytes, payloads=prepared.payloads,
                           expected_request_sha256=binding(prepared.request_bytes)["sha256"])
    reviewed = verify_reviewed_sources(bwrap_elf=prepared.payloads["native/bwrap"],
                                      arguments_raw=prepared.payloads["arguments.bin"])
    request = {"record_type": REQUEST_TYPE, "profile": PROFILE, "target_profile": TARGET_PROFILE,
        "evidence_origin": ORIGIN, "execution_mode": "development",
        "control_request": binding(prepared.request_bytes),
        "startup_report": binding(prepared.startup_report_bytes),
        "payloads": [{"path": name, **binding(value)} for name, value in sorted(prepared.payloads.items())],
        "reviewed_inputs": reviewed, "sources": before, "limits": dict(LIMITS),
        "boundary": dict(BOUNDARY), "missing_native_obligations": list(MISSING_NATIVE_OBLIGATIONS)}
    need(source_inventory() == before, "sources_changed_during_preparation")
    raw = canonical(request)
    need(len(raw) <= LIMITS["request_bytes"], "request_extent")
    return PreparedNativeDevelopment(raw, prepared.request_bytes, prepared.startup_report_bytes,
                                     MappingProxyType(dict(prepared.payloads)))


def packet_files(prepared):
    need(type(prepared) is PreparedNativeDevelopment, "prepared_type")
    return {"request.json": prepared.request_bytes, "control-request.json": prepared.control_request_bytes,
            "startup-report.json": prepared.startup_report_bytes,
            **{"payloads/" + name: raw for name, raw in prepared.payloads.items()}}


def collect_native(*args, **kwargs):
    """The complete qualification/transport contract has not been implemented."""
    raise NativeEntryError("native_collection_prerequisites_not_implemented_or_authorized")
