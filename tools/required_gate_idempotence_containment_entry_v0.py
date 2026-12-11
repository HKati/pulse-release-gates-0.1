#!/usr/bin/env python3
"""Prepare selected bytes for scripted containment-entry control development.

Every selected executable is handled as data. This module cannot start a helper,
perform native qualification, or grant original-containment/release authority.
The recorded startup build is freshly checked, including its preserved files.
Original launcher bytes are selected from their fixed carrier; fresh original
signature admission and all native host/view obligations remain separate.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from types import MappingProxyType
from typing import Mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_plan_v0 as plan_check
import check_required_gate_idempotence_containment_startup_build_v0 as build_check

ROOT = Path(__file__).resolve().parents[1]
REQUEST_TYPE = "required_gate_idempotence_containment_entry_request_v0"
PROFILE = "linux_x86_64_containment_entry_control_v0"
PLAN_PATH = "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json"
PLAN_BINDING = {"size_bytes": 21284, "sha256": "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0"}
STARTUP_PATH = "preservation/required_gate_idempotence_containment_entry_v0/startup_build_48668069644_1.zip"
STARTUP_BINDING = {"size_bytes": 1480287, "sha256": "aa770c3ea2422e1b10a04937b4f316106c0a52347f3604f6a2c29b6cda5af22d"}
BUILD_RECORD_BINDING = {"size_bytes": 350632, "sha256": "f824ff423d93302da0d137599db2b0087447955ad69e0646189ce8cb309bffdc"}
BUILD_REPORT_BINDING = {"size_bytes": 5724, "sha256": "a2ddb134366914651e01f508187e02e3eb750e4569f6f00a514f0f478f6b7ac0"}
POLICY_SHA256 = "ae51b88a38167b731c036832a84d46c37d266b8c47d9b7269e81f3e45c305ff6"
HELPER_BINDING = {"size_bytes": 16552, "sha256": "8685dea24697a628c244f6fe9e2a0c43e38c95edcf1209e1c6912c3d0091a90a"}
POLICY_SOURCE_PATH = "tools/required_gate_idempotence_containment_policy_v0.py"
POLICY_SOURCE_BINDING = {"size_bytes": 3823, "sha256": "105c72f436d4c13d21da160eb185fa3fc17663a8e904b43b7c30f88691573a03"}
BUILD_MEMBERS = ("build.json", "compiler.elf", "policy.json", "build-1/helper.c",
                 "build-1/helper.elf", "build-2/helper.c", "build-2/helper.elf")
NEW_SOURCE_PATHS = (
    "tools/required_gate_idempotence_containment_entry_v0.py",
    "tools/prepare_required_gate_idempotence_containment_entry_v0.py",
    "tools/collect_required_gate_idempotence_containment_entry_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_v0.py",
    "schemas/required_gate_idempotence_containment_entry_v0.schema.json",
    POLICY_SOURCE_PATH,
)
SOURCE_PATHS = tuple(sorted(set(build_check.SOURCE_PATHS) | set(NEW_SOURCE_PATHS)))
PAYLOAD_NAMES = frozenset(("helper.elf", "arguments.bin", "entry.elf", "containment.bpf",
                          "task-guard.bpf", "native/bwrap", "native/ld-linux-x86-64.so.2",
                          "native/libc.so.6", "native/libcap.so.2", "native/libpcre2-8.so.0",
                          "native/libselinux.so.1"))
LIMITS = {"attempts": 1, "retries": 0, "tasks": 3, "births": 2, "events": 8192,
          "cleanup_event_reserve": 128, "observation_seconds": 30, "cleanup_seconds": 5,
          "stdout_bytes": 65536, "stderr_bytes": 4096, "capture_bytes": 33554432,
          "raw_read_bytes": 65536, "memory_bytes_per_stop": 1048576, "request_bytes": 262144}
BOUNDARY = {"diagnostic_only": True, "native_execution_observed": False,
            "startup_helper_execution_observed": False,
            "original_native_acquisition_performed": False,
            "full_host_qualification_completed": False, "namespace_view_qualified": False,
            "mount_view_qualified": False, "descriptor_view_qualified": False,
            "native_mapping_roster_qualified": False, "l_monitor_park_qualified": False,
            "full_joint_terminal_qualified": False, "containment_observed": False,
            "source_binary_equivalence_verified": False,
            "physical_execution_authenticated": False, "privileged_filter_readback": False,
            "original_signature_admitted": False, "execution_authorized": False,
            "b2_complete": False, "metric_pass": None, "authority_effect": "none"}
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
_FILE_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK


class EntryError(ValueError):
    def __init__(self, code):
        self.code = "containment_entry_" + code
        super().__init__(self.code)


def need(condition, code):
    if not condition:
        raise EntryError(code)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def binding(raw):
    need(type(raw) is bytes, "binding_type")
    return {"size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _bound(raw, selected, code):
    need(binding(raw) == selected, code)
    return raw


def source_inventory():
    return [{"path": path, **binding(build_check.read_file(ROOT / path, 1048576))}
            for path in SOURCE_PATHS]


def _fixed_file(path, selected):
    return _bound(build_check.read_file(ROOT / path, selected["size_bytes"]),
                  selected, "selected_file_changed")


def _startup_inputs():
    archive = _fixed_file(STARTUP_PATH, STARTUP_BINDING)
    files = plan_check._zip_members(archive, count_limit=22, decoded_limit=2 * 1024 * 1024,
                                   member_limit=2 * 1024 * 1024)
    need(len(files) == 22, "startup_archive_roster")
    selected = {name: files["build/" + name] for name in BUILD_MEMBERS}
    _bound(selected["build.json"], BUILD_RECORD_BINDING, "startup_record")
    _bound(selected["build-1/helper.elf"], HELPER_BINDING, "startup_helper")
    need(selected["build-1/helper.elf"] == selected["build-2/helper.elf"], "startup_build_equality")
    # Private, create-only reconstruction of original data files. Executable
    # permission is never set. No source/compiler/helper is executed here.
    with tempfile.TemporaryDirectory(prefix="pulse-entry-build-check-") as temporary:
        tree = Path(temporary)
        (tree / "build-1").mkdir(mode=0o700)
        (tree / "build-2").mkdir(mode=0o700)
        for name, data in selected.items():
            descriptor = os.open(tree / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC,
                                 0o600)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
        report = build_check.verify_preservation(output_dir=tree,
            record_bytes=selected["build.json"], expected_record_sha256=BUILD_RECORD_BINDING["sha256"],
            policy_bytes=selected["policy.json"], accepted_policy_sha256=POLICY_SHA256)
    report_bytes = canonical(report)
    _bound(report_bytes, BUILD_REPORT_BINDING, "fresh_startup_report")
    need(report["recorded_build_accepted"] is True and report["preservation_verified"] is True,
         "startup_not_accepted")
    need(files["reports/build-report-1.json"] == report_bytes
         == files["reports/build-report-2.json"], "startup_original_report_join")
    return selected["build-1/helper.elf"], report_bytes


def _original_payloads():
    selected = plan_check.SELECTION["original_native_inputs"]
    carrier = selected["carrier"]
    raw = _fixed_file(carrier["path"], {k: carrier[k] for k in ("size_bytes", "sha256")})
    original = plan_check._zip_members(raw, count_limit=128, decoded_limit=80 * 1024 * 1024,
                                      member_limit=64 * 1024 * 1024)
    payloads = {}
    for row in selected["members"]:
        payloads[row["member"]] = _bound(original[row["member"]],
            {k: row[k] for k in ("size_bytes", "sha256")}, "original_native_member")
    entry_row = plan_check.SELECTION["static_entry"]["members"][0]
    payloads["entry.elf"] = _bound(original["entry-build/build-1/entry"],
        {k: entry_row[k] for k in ("size_bytes", "sha256")}, "original_entry_member")
    need(payloads["entry.elf"] == original["entry-build/build-2/entry"], "original_entry_pair")
    plan_raw = _fixed_file(PLAN_PATH, PLAN_BINDING)
    plan = plan_check.parse(plan_raw)
    arguments = b"".join(token.encode("ascii") + b"\0" for token in plan["launch"]["arguments"])
    payloads["arguments.bin"] = _bound(arguments, plan["launch"]["arguments_bytes"], "argument_selection")
    policy_source = _fixed_file(POLICY_SOURCE_PATH, POLICY_SOURCE_BINDING)
    payloads["containment.bpf"], instruction_count = plan_check._bpf(policy_source)
    need(instruction_count == 145, "containment_instruction_count")
    selected_bpf = plan_check.SELECTION["existing_containment_policy"]["derived_classic_bpf"]
    _bound(payloads["containment.bpf"], {k: selected_bpf[k] for k in ("size_bytes", "sha256")},
           "containment_filter_selection")
    payloads["task-guard.bpf"] = bytes.fromhex(build_check.raw.EXPECTED_GUARD_HEX)
    need(len(payloads["task-guard.bpf"]) == 272, "task_guard_size")
    return payloads


@dataclass(frozen=True)
class PreparedEntry:
    request_bytes: bytes
    payloads: Mapping[str, bytes]
    startup_report_bytes: bytes


def prepare():
    """Reconstruct the one selected scripted-control request without execution."""
    sources_before = source_inventory()
    helper, startup_report = _startup_inputs()
    payloads = _original_payloads()
    payloads["helper.elf"] = helper
    request = {
        "record_type": REQUEST_TYPE, "profile": PROFILE,
        "execution_mode": "scripted", "evidence_origin": "authored_scripted_control",
        "payloads": [{"path": name, **binding(data)} for name, data in sorted(payloads.items())],
        "startup_build": {
            "source_commit": "baedbb32baa375f1dccd2bfea25ab69bbba04ca3",
            "run_id": 48668069644, "run_attempt": 1, "artifact_id": 16466495943,
            "archive": dict(STARTUP_BINDING), "record": dict(BUILD_RECORD_BINDING),
            "report": dict(BUILD_REPORT_BINDING)},
        "plan": {"path": PLAN_PATH, **PLAN_BINDING},
        "source_inventory": sources_before, "limits": dict(LIMITS), "boundary": dict(BOUNDARY)}
    need(source_inventory() == sources_before, "sources_changed_during_preparation")
    return PreparedEntry(canonical(request), MappingProxyType(payloads), startup_report)


def _open_directory(path):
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


def _file_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _read_at(directory, name, maximum):
    descriptor = os.open(name, _FILE_FLAGS, dir_fd=directory)
    try:
        before = os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "packet_file_type_or_size")
        data = bytearray()
        while len(data) <= maximum:
            block = os.read(descriptor, min(65536, maximum + 1 - len(data)))
            if not block:
                break
            data.extend(block)
        need(len(data) <= maximum and _file_identity(os.fstat(descriptor)) == _file_identity(before),
             "packet_file_changed")
        need(_file_identity(os.stat(name, dir_fd=directory, follow_symlinks=False))
             == _file_identity(before), "packet_file_replaced")
        return bytes(data)
    finally:
        os.close(descriptor)


def _verify_publication(path, owned, expected):
    # Rewalk the public name from '/', rather than checking only the already
    # opened parent: that parent itself may have been renamed/replaced.
    root = _open_directory(path)
    try:
        current = os.fstat(root)
        need((current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino),
             "published_directory_replaced")
        def verify(fd, prefix):
            remainder = {name[len(prefix):] for name in expected if name.startswith(prefix)}
            names = {name.split("/", 1)[0] for name in remainder}
            need(set(os.listdir(fd)) == names, "published_roster_changed")
            for name in sorted(names):
                full = prefix + name
                if full in expected:
                    need(_read_at(fd, name, len(expected[full])) == expected[full],
                         "published_file_changed")
                else:
                    child = os.open(name, _DIR_FLAGS, dir_fd=fd)
                    try:
                        verify(child, full + "/")
                    finally:
                        os.close(child)
        verify(root, "")
    finally:
        os.close(root)


def write_packet(prepared, output_directory):
    """Publish a create-only data packet through pinned directory descriptors."""
    need(type(prepared) is PreparedEntry, "prepared_type")
    need(type(prepared.payloads) in (dict, MappingProxyType), "prepared_payload_container")
    payloads = dict(prepared.payloads)
    need(set(payloads) == PAYLOAD_NAMES and all(type(raw) is bytes for raw in payloads.values()),
         "prepared_payload_roster")
    need(type(prepared.request_bytes) is bytes and 0 < len(prepared.request_bytes) <= LIMITS["request_bytes"],
         "prepared_request_extent")
    _bound(prepared.startup_report_bytes, BUILD_REPORT_BINDING, "prepared_startup_report")
    need(sum(len(raw) for raw in payloads.values()) <= 4 * 1024 * 1024, "prepared_payload_extent")
    output = Path(os.path.abspath(os.fspath(output_directory)))
    parent = _open_directory(output.parent)
    root = None
    try:
        os.mkdir(output.name, 0o700, dir_fd=parent)
        root = os.open(output.name, _DIR_FLAGS, dir_fd=parent)
        owned = os.fstat(root)
        files = {"request.json": prepared.request_bytes,
                 "startup-build-report.json": prepared.startup_report_bytes,
                 **{"payloads/" + name: raw for name, raw in payloads.items()}}
        for name, raw in sorted(files.items()):
            current = os.dup(root)
            try:
                parts = name.split("/")
                for part in parts[:-1]:
                    try:
                        os.mkdir(part, 0o700, dir_fd=current)
                    except FileExistsError:
                        pass
                    next_directory = os.open(part, _DIR_FLAGS, dir_fd=current)
                    os.close(current)
                    current = next_directory
                fd = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC
                             | os.O_NOFOLLOW, 0o600, dir_fd=current)
                with os.fdopen(fd, "wb") as stream:
                    stream.write(raw)
                need(_read_at(current, parts[-1], len(raw)) == raw, "packet_write_readback")
            finally:
                os.close(current)
        named = os.stat(output.name, dir_fd=parent, follow_symlinks=False)
        need((named.st_dev, named.st_ino) == (owned.st_dev, owned.st_ino), "packet_directory_replaced")
        _verify_publication(output, owned, files)
    finally:
        if root is not None:
            os.close(root)
        os.close(parent)


def read_packet(directory):
    """Read exactly the selected packet roster without symlinks or extra files."""
    root = _open_directory(directory)
    files = {}
    limit = 8 * 1024 * 1024
    total = 0
    try:
        def walk(fd, prefix=""):
            nonlocal total
            for name in sorted(os.listdir(fd)):
                path = prefix + name
                need(name not in (".", "..") and "/" not in name, "packet_path")
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    need(path in ("payloads", "payloads/native"), "packet_directory_roster")
                    child = os.open(name, _DIR_FLAGS, dir_fd=fd)
                    try:
                        walk(child, path + "/")
                    finally:
                        os.close(child)
                else:
                    need(len(files) < 13, "packet_member_limit")
                    files[path] = _read_at(fd, name, min(4 * 1024 * 1024, limit - total))
                    total += len(files[path])
        walk(root)
    finally:
        os.close(root)
    need(set(files) == {"request.json", "startup-build-report.json"}
         | {"payloads/" + name for name in PAYLOAD_NAMES}, "packet_roster")
    _bound(files["startup-build-report.json"], BUILD_REPORT_BINDING, "packet_startup_report")
    return PreparedEntry(files["request.json"], MappingProxyType(
        {name: files["payloads/" + name] for name in PAYLOAD_NAMES}), files["startup-build-report.json"])
