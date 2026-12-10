#!/usr/bin/env python3
"""Verify one recorded compile-only containment startup-helper build as data.

This independent checker never imports the producer and never executes a helper.
It binds the original authored recipe and source identities, checks two output
ELFs using the preserved static checker, and optionally verifies the raw evidence
files. Recorded compiler observations and repeated bytes are limited evidence:
no source/binary equivalence, authenticated provenance, prior admission replay,
host qualification, native retry, or worker-interface acceptance is implied.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys

import jsonschema

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_task_guard_v0 as raw

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "linux_x86_64_containment_startup_build_v0"
BUILD_TYPE = "required_gate_idempotence_containment_startup_build_v0"
BUILD_RECORD_TYPE = BUILD_TYPE
BUILD_REPORT_TYPE = "required_gate_idempotence_containment_startup_build_verification_v0"
POLICY_TYPE = "required_gate_idempotence_containment_startup_build_policy_v0"
BUILD_ACK = "BUILD_CONTAINMENT_STARTUP_ONLY"
BUILD_IDS = ("build-1", "build-2")
SOURCE_PATH = "tools/required_gate_idempotence_containment_startup_v0.c"
HELPER_PATH = SOURCE_PATH
CONTRACT_PATH = "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json"
BUILD_PATH = "tools/build_required_gate_idempotence_containment_startup_v0.py"
CHECKER_PATH = "tools/check_required_gate_idempotence_containment_startup_build_v0.py"
SCHEMA_PATH = "schemas/required_gate_idempotence_containment_startup_build_v0.schema.json"
POLICY_PATH = "docs/compute/required_gate_idempotence_containment_startup_build_v0/build_policy_v0.json"
WORKFLOW_PATH = ".github/workflows/required_gate_idempotence_containment_startup_build_v0.yml"
SCHEMA_ID = "urn:pulsemech:required-gate-idempotence-containment-startup-build:v0"
# Original authored identities, not selectable replacement sources. Reading
# these files does not reconstruct or admit their original native prerequisites.
FROZEN_SOURCES = {'docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json': (21284,
                                                                                   'dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0'),
 'docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json': (21350,
                                                                                              '80190d88ac4e0b654cd8a315b67062aab171a24f81d9fa99108c6d7351930fd0'),
 'docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json': (12962,
                                                                                       '20a17df1c1307ef5113044335ee70b8aa96d7d68322f1acc1fe5e9a18ba8bf64'),
 'schemas/required_gate_idempotence_containment_entry_plan_v0.schema.json': (65002,
                                                                             '58f46b593fae80fe25ba1911b5aed5134a98d04f5d371e2bdeaebb680c9f28a3'),
 'schemas/required_gate_idempotence_containment_task_guard_v0.schema.json': (116458,
                                                                             '97b753934024c4253a217ab9e906824d016d6144a27f615f7ed678dc5abada44'),
 'tools/check_required_gate_idempotence_containment_entry_plan_v0.py': (154932,
                                                                        'c8f3f70b1780dc14d8e8b6ef684714bbab6be8d691d5685558424610d1231167'),
 'tools/check_required_gate_idempotence_containment_task_guard_v0.py': (40713,
                                                                        '5be04d1fbf22c9de4ae0a93d9348ef0740568b68be9c3d60c6027dedb04085ad'),
 'tools/check_required_gate_idempotence_entry_task_guard_v0.py': (24395,
                                                                  '25fa48cc1824c0641fe0ba9265fbe3c698a3f36b19cb29adf212ffa8b049b58e'),
 'tools/required_gate_idempotence_containment_startup_v0.c': (27461,
                                                              '0ae15697c524fc13c2ac0f04d2a1c1d44c7e5952e6b285a4add2799a740d4409'),
 'tools/required_gate_idempotence_containment_task_guard_v0.py': (19568,
                                                                  'b073d370c8081337cb658929a53802bdbfa73d4f0bf4bf677dc716ef9dd76802'),
 'tools/required_gate_idempotence_entry_task_guard_v0.py': (23130,
                                                            '7d739ea58aa248c6d1785882847ee1d45b9e32925514cc7b0cf510558fbdf83d')}
SOURCE_PATHS = tuple(sorted((*FROZEN_SOURCES, BUILD_PATH, CHECKER_PATH,
                            SCHEMA_PATH, POLICY_PATH, WORKFLOW_PATH)))
CC_FLAGS = (
    "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-ffreestanding",
    "-fno-builtin", "-fno-stack-protector", "-fno-pie", "-no-pie",
    "-fno-asynchronous-unwind-tables", "-fno-unwind-tables", "-nostdlib", "-static",
    "-Wl,--build-id=none", "-Wl,-z,noexecstack", "-Wl,-e,_start",
)
BUILD_ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC",
             "SOURCE_DATE_EPOCH": "0", "TMPDIR": "."}
BUILD_LIMITS = {"builds": 2, "retries": 0, "build_seconds": 30, "cleanup_seconds": 5,
                "stdout_bytes": 65536, "stderr_bytes": 65536, "helper_bytes": 262144,
                "compiler_bytes": 67108864, "record_bytes": 2097152}
SOURCE_HELPER = {"path": SOURCE_PATH, "size_bytes": FROZEN_SOURCES[SOURCE_PATH][0],
                 "sha256": FROZEN_SOURCES[SOURCE_PATH][1]}
HELPER_SOURCE = SOURCE_HELPER
SOURCE_SCOPE = "pinned_authored_recipe_and_source_identity_only"
BOUNDARY = {'authenticated_build_provenance': False,
 'authority_effect': 'none',
 'b2_complete': False,
 'complete_runtime_closure_verified': False,
 'containment_observed': False,
 'execution_authorized': False,
 'execution_ready': False,
 'guard_installation_observed': False,
 'guard_policy_bytes_verified': False,
 'helper_execution_observed': False,
 'host_environment_qualified': False,
 'metric_pass': None,
 'native_acquisition_performed': False,
 'native_collector_implemented': False,
 'native_qualifier_implemented': False,
 'original_launcher_executed': False,
 'prerequisite_plan_reconstructed': False,
 'production_gate_eligible': False,
 'selected_runtime_admitted': False,
 'source_binary_equivalence_verified': False,
 'startup_source_contract_verified': False,
 'whole_runtime_issue': {'keep_open': True, 'number': 2879}}
BOUNDARY.update({
    "helper_output_executed": False,
    "compiler_closure_verified": False,
    "compiler_execution_authenticated": False,
    "build_provenance_authenticated": False,
    "container_image_authenticated": False,
    "outer_security_policy_authenticated": False,
    "native_qualification_performed": False,
    "native_execution_ready": False,
    "native_retry_authorized": False,
    "worker_interface_accepted": False,
})
POLICY = {
    "record_type": POLICY_TYPE,
    "profile": PROFILE,
    "policy_id": "recorded_repeated_startup_build_under_selected_compiler_v0",
    "record_status": "authored_limited_build_acceptance_policy",
    "scope": "fixed_authored_containment_startup_helper_only",
    "source_contract_scope": SOURCE_SCOPE,
    "helper_source": SOURCE_HELPER,
    "recipe": {"flags": list(CC_FLAGS), "source_name": "helper.c", "output_name": "helper.elf",
               "build_ids": list(BUILD_IDS), "environment": BUILD_ENV,
               "compiler_selection": "external_canonical_path_and_sha256",
               "compiler_execution": "pinned_readonly_regular_file_descriptor",
               "compiler_dependencies": "unverified_declared_builder_trust"},
    "limits": BUILD_LIMITS,
    "acceptance": {"completed_build_record_required": True,
                   "two_distinct_owned_build_directories": True,
                   "actual_helper_bytes_equal": True,
                   "fresh_elf_and_guard_check": True,
                   "source_and_selected_compiler_unchanged": True,
                   "build_origin_preserved": True,
                   "scripted_build_accepted_as_recorded": False,
                   "raw_preservation_verified_independently": True,
                   "evidence_trust": "recorded_process_and_file_observations_not_physical_authentication"},
    "boundary": BOUNDARY,
}
_HASH = re.compile(r"[0-9a-f]{64}\Z")
_CODE = re.compile(r"[a-z][a-z0-9_]{0,127}\Z")
_IDENTIFIER = re.compile(r"[0-9a-f]{32}\Z")
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
_READ_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK


class BuildError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


# Compatibility for the established safe-file helper API.
SelectionError = BuildError


def need(condition, code):
    if not condition:
        raise BuildError(code if code.startswith("containment_startup_build_")
                             else "containment_startup_build_" + code)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def binding(value):
    need(type(value) is bytes, "bytes_required")
    return {"size_bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}


def _keys(value, names, code):
    need(type(value) is dict and set(value) == set(names), code)


def _same(value, expected, code):
    need(canonical(value) == canonical(expected), code)


def _integer(value, low, high, code):
    need(type(value) is int and low <= value <= high, code)


def _digest(value, code="digest"):
    need(type(value) is str and _HASH.fullmatch(value) is not None, code)


def _hex(value, maximum, *, empty=False):
    need(type(value) is str and (empty or bool(value)) and len(value) <= 2 * maximum
         and len(value) % 2 == 0 and re.fullmatch(r"[0-9a-f]*", value) is not None,
         "hex_bytes")
    return bytes.fromhex(value)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate_key")
        result[key] = value
    return result


def _noninteger(_value):
    raise BuildError("containment_startup_build_noninteger_json")


def parse(data, maximum=2097152):
    need(type(data) is bytes and 0 < len(data) <= maximum, "json_extent")
    try:
        value = json.loads(data.decode("ascii"), object_pairs_hook=_pairs,
                           parse_float=_noninteger, parse_constant=_noninteger)
    except BuildError:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise BuildError("containment_startup_build_invalid_json") from exc
    need(type(value) is dict, "json_object")
    pending, count = [(value, 0)], 0
    while pending:
        item, depth = pending.pop()
        count += 1
        need(depth <= 24 and count <= 20000, "json_complexity")
        if type(item) is dict:
            need(all(type(key) is str and 0 < len(key) <= 128 for key in item), "json_key")
            pending.extend((child, depth + 1) for child in item.values())
        elif type(item) is list:
            need(len(item) <= 4096, "json_list")
            pending.extend((child, depth + 1) for child in item)
        elif type(item) is str:
            need(len(item) <= 524288, "json_string")
        else:
            need(item is None or type(item) is bool or
                 type(item) is int and -(1 << 64) < item < (1 << 64), "json_scalar")
    need(canonical(value) == data, "noncanonical_json")
    return value


def _bound(data, expected_sha256, maximum, code):
    _digest(expected_sha256, code + "_digest")
    need(type(data) is bytes and 0 < len(data) <= maximum
         and binding(data)["sha256"] == expected_sha256, code + "_binding")


def _path(value):
    need(type(value) is str and 1 < len(value) <= 4096 and value.startswith("/")
         and re.fullmatch(r"/[A-Za-z0-9_.+/-]+", value) is not None
         and all(part not in ("", ".", "..") for part in value.split("/")[1:]),
         "compiler_path")


def _compiler(value):
    _keys(value, ("path", "size_bytes", "sha256"), "compiler_shape")
    _path(value["path"])
    _integer(value["size_bytes"], 64, BUILD_LIMITS["compiler_bytes"], "compiler_extent")
    _digest(value["sha256"], "compiler_digest")


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_uid, info.st_gid, info.st_mtime_ns, info.st_ctime_ns)


def _parent(path):
    path = Path(path)
    need(".." not in path.parts and "\x00" not in str(path), "file_path")
    path = path.absolute()
    need(path.name not in ("", ".", ".."), "file_path")
    descriptors = []
    try:
        parent = os.open(path.anchor, _DIR_FLAGS)
        descriptors.append(parent)
        for part in path.parts[1:-1]:
            parent = os.open(part, _DIR_FLAGS, dir_fd=parent)
            descriptors.append(parent)
        return path, parent, descriptors
    except BaseException:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
        raise


def read_file(path, maximum):
    _integer(maximum, 1, 67108864, "read_limit")
    path, parent, descriptors = _parent(path)
    try:
        fd = os.open(path.name, _READ_FLAGS, dir_fd=parent)
        descriptors.append(fd)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 < before.st_size <= maximum, "input_file")
        data = bytearray()
        while len(data) <= maximum:
            block = os.read(fd, min(65536, maximum + 1 - len(data)))
            if not block:
                break
            data.extend(block)
        need(len(data) == before.st_size and _identity(os.fstat(fd)) == _identity(before),
             "input_changed")
        _, fresh_parent, fresh = _parent(path)
        try:
            current = os.stat(path.name, dir_fd=fresh_parent, follow_symlinks=False)
            need(_identity(current) == _identity(before), "input_path_changed")
        finally:
            for descriptor in reversed(fresh):
                os.close(descriptor)
        return bytes(data)
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def _invalidate_owned_output(path, selected, fd=None):
    """Invalidate only the new inode, including after an ambiguous close error."""
    if selected is None:
        return
    identity = selected.st_dev, selected.st_ino
    if fd is not None:
        try:
            current = os.fstat(fd)
            if (current.st_dev, current.st_ino) == identity:
                os.ftruncate(fd, 0)
                os.fsync(fd)
                return
        except OSError:
            pass
    opened = []
    try:
        path, parent, opened = _parent(path)
        reopened = os.open(path.name, os.O_WRONLY | os.O_CLOEXEC | os.O_NOFOLLOW |
                           os.O_NONBLOCK, dir_fd=parent)
        opened.append(reopened)
        current = os.fstat(reopened)
        if stat.S_ISREG(current.st_mode) and (current.st_dev, current.st_ino) == identity:
            os.ftruncate(reopened, 0)
            os.fsync(reopened)
    except (OSError, BuildError):
        pass
    finally:
        for descriptor in reversed(opened):
            try:
                os.close(descriptor)
            except OSError:
                pass


def write_new(path, data):
    need(type(data) is bytes and 0 < len(data) <= BUILD_LIMITS["record_bytes"], "output_extent")
    path, parent, descriptors = _parent(path)
    fd = before = None
    try:
        fd = os.open(path.name, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC |
                     os.O_NOFOLLOW, 0o600, dir_fd=parent)
        descriptors.append(fd)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and stat.S_IMODE(before.st_mode) == 0o600 and before.st_uid == os.geteuid(),
             "output_identity")
        rest = memoryview(data)
        while rest:
            count = os.write(fd, rest)
            need(count > 0, "output_short_write")
            rest = rest[count:]
        os.fsync(fd)
        need(os.pread(fd, len(data) + 1, 0) == data and read_file(path, len(data)) == data,
             "output_readback")
        current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        public = os.stat(path, follow_symlinks=False)
        need((current.st_dev, current.st_ino, current.st_nlink, current.st_size) ==
             (before.st_dev, before.st_ino, 1, len(data)) and
             (public.st_dev, public.st_ino, public.st_nlink, public.st_size) ==
             (before.st_dev, before.st_ino, 1, len(data)), "output_replaced")
    except BaseException:
        _invalidate_owned_output(path, before, fd)
        raise
    finally:
        active_error = sys.exc_info()[1]
        close_failure = None
        for descriptor in reversed(descriptors):
            try:
                os.close(descriptor)
            except BaseException as exc:
                close_failure = close_failure or exc
        if close_failure is not None:
            _invalidate_owned_output(path, before, fd)
            if active_error is None:
                raise close_failure


def validate_schema(kind, value):
    """Use the installed closed schema; all references must remain local."""
    schema = parse(read_file(ROOT / SCHEMA_PATH, 1048576), 1048576)
    need(schema.get("$id") == SCHEMA_ID and
         schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "schema_identity")
    need(kind in schema.get("$defs", {}), "schema_definition")
    pending = [schema]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            if "$ref" in item:
                need(type(item["$ref"]) is str and item["$ref"].startswith("#/$defs/"),
                     "schema_external_reference")
            need("$dynamicRef" not in item and "$recursiveRef" not in item, "schema_dynamic_reference")
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
    selected = {"$schema": schema["$schema"], "$defs": schema["$defs"],
                "$ref": "#/$defs/" + kind}
    try:
        jsonschema.Draft202012Validator.check_schema(selected)
        jsonschema.Draft202012Validator(selected).validate(value)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise BuildError("containment_startup_build_schema_" + kind) from exc


def verify_policy(*, policy_bytes, accepted_policy_sha256):
    _bound(policy_bytes, accepted_policy_sha256, 65536, "accepted_policy")
    value = parse(policy_bytes, 65536)
    _same(value, POLICY, "policy_semantics")
    validate_schema("policy", value)
    return value


def source_bytes(root=ROOT):
    selected = {path: read_file(Path(root) / path, 1048576) for path in SOURCE_PATHS}
    source_inventory(inputs=selected)
    return selected


def source_inventory(inputs=None, root=ROOT):
    selected = source_bytes(root) if inputs is None else dict(inputs)
    _keys(selected, SOURCE_PATHS, "source_roster")
    for path in SOURCE_PATHS:
        need(type(selected[path]) is bytes and 0 < len(selected[path]) <= 1048576, "source_extent")
    for path, (size, sha) in FROZEN_SOURCES.items():
        _same(binding(selected[path]), {"size_bytes": size, "sha256": sha}, "frozen_source_changed")
    need(selected[POLICY_PATH] == canonical(POLICY), "policy_source_changed")
    return [{"path": path, **binding(selected[path])} for path in SOURCE_PATHS]


def _verify_original_recipe(selected):
    # The entire authored contract is frozen above. Only this narrow recipe and
    # its installed source identities are used here; verify_contract() and the
    # old carrier-admission chain are deliberately not invoked or claimed.
    contract = parse(selected[CONTRACT_PATH], 65536)
    expected = {"compiler": "gcc", "compiler_runtime_closure_selected": False,
                "entry_symbol": "_start", "flags": list(CC_FLAGS),
                "guard_section": ".pulse_task_guard",
                "kind": "compile_only_recipe_not_authenticated_toolchain",
                "native_qualification_satisfied_by_compilation": False,
                "output_is_executed": False, "source": SOURCE_PATH}
    need(contract.get("record_type") == "required_gate_idempotence_containment_task_guard_contract_v0",
         "authored_contract_type")
    _same(contract["build_selection"], expected, "original_recipe_changed")
    _same(raw.BUILD_SELECTION, expected, "installed_static_checker_recipe_changed")
    for row in contract["source_files"]:
        _same(binding(selected[row["path"]]),
              {key: row[key] for key in ("size_bytes", "sha256")}, "authored_source_changed")


def verify_sources(inputs=None):
    selected = source_bytes() if inputs is None else dict(inputs)
    inventory = source_inventory(inputs=selected)
    need(selected == source_bytes(), "source_snapshot_mismatch")
    _verify_original_recipe(selected)
    need(selected == source_bytes(), "source_changed_during_verification")
    return inventory


def _inventory_shape(value, *, allow_empty=False):
    need(type(value) is list, "inventory_shape")
    if allow_empty and value == []:
        return
    need(len(value) == len(SOURCE_PATHS), "inventory_extent")
    for expected, row in zip(SOURCE_PATHS, value):
        _keys(row, ("path", "size_bytes", "sha256"), "inventory_row")
        need(row["path"] == expected, "inventory_order")
        _integer(row["size_bytes"], 1, 1048576, "inventory_file_size")
        _digest(row["sha256"], "inventory_file_digest")


def _request_value(compiler, policy_bytes, inventory):
    _compiler(compiler)
    return {"profile": PROFILE, "source": copy.deepcopy(SOURCE_HELPER),
            "compiler": copy.deepcopy(compiler),
            "argv": [compiler["path"], *CC_FLAGS, "helper.c", "-o", "helper.elf"],
            "environment": dict(BUILD_ENV), "limits": dict(BUILD_LIMITS),
            "policy": binding(policy_bytes), "sources": copy.deepcopy(inventory)}


def derive_build_request(*, compiler, policy_bytes, accepted_policy_sha256, source_inputs=None):
    verify_policy(policy_bytes=policy_bytes, accepted_policy_sha256=accepted_policy_sha256)
    result = _request_value(compiler, policy_bytes, verify_sources(source_inputs))
    validate_schema("request", result)
    return result


def verify_helper_elf(helper, *, expected_helper_sha256):
    """Inspect ELF shape/guard bytes only, using the unchanged static checker."""
    try:
        result = raw.verify_compiled_helper(helper, expected_elf_sha256=expected_helper_sha256)
    except raw.ContractError as exc:
        raise BuildError("containment_startup_build_helper_elf_" + exc.code) from exc
    need(result["static_shape_verified"] is True and result["guard_section_bytes_verified"] is True
         and result["source_binary_equivalence_verified"] is False
         and result["authenticated_build_provenance"] is False
         and result["native_execution_performed"] is False, "static_checker_scope")
    return result


def _failure(value, *, optional=False):
    need(optional and value is None or type(value) is str and _CODE.fullmatch(value) is not None,
         "failure_code")


def _process(value):
    _keys(value, ("pid", "exit_code", "elapsed_ns", "timed_out", "stdout_overflow",
                  "stderr_overflow", "reaped"), "process_shape")
    _integer(value["pid"], 1, (1 << 31) - 1, "process_pid")
    if value["exit_code"] is not None:
        _integer(value["exit_code"], -255, 255, "process_exit")
    _integer(value["elapsed_ns"], 0, (1 << 64) - 1, "process_elapsed")
    for name in ("timed_out", "stdout_overflow", "stderr_overflow", "reaped"):
        need(type(value[name]) is bool, "process_boolean")
    need(not value["reaped"] or value["exit_code"] is not None, "process_reap_status")
    return (value["exit_code"] == 0 and value["reaped"] is True
            and 0 < value["elapsed_ns"] <= BUILD_LIMITS["build_seconds"] * 1000000000
            and not any(value[name] for name in ("timed_out", "stdout_overflow", "stderr_overflow")))


def _build_row(row, index, request, source):
    _keys(row, ("build_id", "argv", "environment", "source_hex", "source_after_hex",
                "process", "stdout_hex", "stderr_hex", "helper_hex", "directory_verified"), "build_row_shape")
    need(row["build_id"] == BUILD_IDS[index], "build_order")
    _same(row["argv"], request["argv"], "build_argv")
    _same(row["environment"], BUILD_ENV, "build_environment")
    need(_hex(row["source_hex"], 65536) == source, "build_source")
    after = None if row["source_after_hex"] is None else _hex(row["source_after_hex"], 65536, empty=True)
    _hex(row["stdout_hex"], BUILD_LIMITS["stdout_bytes"], empty=True)
    _hex(row["stderr_hex"], BUILD_LIMITS["stderr_bytes"], empty=True)
    need(type(row["directory_verified"]) is bool, "build_directory_boolean")
    helper = None if row["helper_hex"] is None else _hex(row["helper_hex"], BUILD_LIMITS["helper_bytes"], empty=True)
    complete = _process(row["process"]) and after == source and row["directory_verified"] and bool(helper)
    if complete:
        try:
            verify_helper_elf(helper, expected_helper_sha256=binding(helper)["sha256"])
        except BuildError:
            complete = False
    return bool(complete), helper


def verify_build_record(*, record_bytes, expected_record_sha256, policy_bytes,
                        accepted_policy_sha256, source_inputs=None):
    verify_policy(policy_bytes=policy_bytes, accepted_policy_sha256=accepted_policy_sha256)
    _bound(record_bytes, expected_record_sha256, BUILD_LIMITS["record_bytes"], "build_record")
    record = parse(record_bytes)
    validate_schema("build_record", record)
    _keys(record, ("record_type", "profile", "attempt_id", "status", "evidence_origin",
                   "request", "source_hex", "compiler_after", "sources_after", "builds",
                   "failure", "cleanup_failures", "boundary"), "build_record_shape")
    need(record["record_type"] == BUILD_TYPE and record["profile"] == PROFILE, "build_record_type")
    need(type(record["attempt_id"]) is str and _IDENTIFIER.fullmatch(record["attempt_id"]), "build_attempt_id")
    need(record["status"] in ("completed", "incomplete"), "build_status")
    need(record["evidence_origin"] in ("recorded_compile_only", "scripted_build_backend"), "build_origin")
    _same(record["boundary"], BOUNDARY, "build_boundary")
    _failure(record["failure"], optional=True)
    need(type(record["cleanup_failures"]) is list and len(record["cleanup_failures"]) <= 64, "cleanup_failures")
    for failure in record["cleanup_failures"]:
        _failure(failure)
    complete = record["status"] == "completed"
    need(record["failure"] is None and not record["cleanup_failures"] if complete
         else record["failure"] is not None, "build_failure_status")
    inventory = verify_sources(source_inputs)
    _keys(record["request"], ("profile", "source", "compiler", "argv", "environment",
                             "limits", "policy", "sources"), "build_request_shape")
    expected_request = _request_value(record["request"]["compiler"], policy_bytes, inventory)
    _same(record["request"], expected_request, "build_request_selection")
    source = _hex(record["source_hex"], 65536)
    _same(binding(source), {key: SOURCE_HELPER[key] for key in ("size_bytes", "sha256")}, "source_binding")
    _inventory_shape(record["sources_after"], allow_empty=not complete)
    if record["compiler_after"] is not None:
        _compiler(record["compiler_after"])
    if complete:
        _same(record["sources_after"], inventory, "sources_changed")
        _same(record["compiler_after"], expected_request["compiler"], "compiler_changed")
    builds = record["builds"]
    need(type(builds) is list and 0 <= len(builds) <= 2 and (not complete or len(builds) == 2), "build_count")
    outputs = []
    for index, row in enumerate(builds):
        row_complete, helper = _build_row(row, index, expected_request, source)
        need(row_complete or not complete and index == len(builds) - 1, "build_prefix_incomplete")
        outputs.append(helper)
    if complete:
        need(outputs[0] == outputs[1], "repeated_helper_bytes_differ")
    need(source_inventory() == inventory, "sources_changed_during_reconstruction")
    recorded = complete and record["evidence_origin"] == "recorded_compile_only"
    status = ("verified_recorded_startup_build" if recorded else "verified_scripted_startup_build") if complete else "preserved_incomplete_startup_build"
    report = {"record_type": BUILD_REPORT_TYPE, "profile": PROFILE, "status": status,
              "record": binding(record_bytes), "policy": binding(policy_bytes),
              "helper": binding(outputs[0]) if complete else None, "build_count": len(builds),
              "build_record_verified": recorded, "structural_record_verified": complete,
              "recorded_compile_only": recorded, "recorded_build_accepted": False,
              "evidence_origin": record["evidence_origin"], "sources": inventory,
              "source_contract_scope": SOURCE_SCOPE, "source_recipe_verified": True,
              "static_shape_verified": complete, "guard_section_bytes_verified": complete,
              "preservation_verified": False, "preservation_files": [], **BOUNDARY}
    validate_schema("report", report)
    return report


def _verify_compiler_bytes(data, selected):
    _same(binding(data), {key: selected[key] for key in ("size_bytes", "sha256")}, "preserved_compiler_binding")
    need(len(data) >= 64 and data[:7] == b"\x7fELF\x02\x01\x01", "preserved_compiler_elf")
    kind, machine, version = struct.unpack_from("<HHI", data, 16)
    need(kind in (2, 3) and machine == 62 and version == 1, "preserved_compiler_elf")


def _snapshot_preservation(output_dir):
    """Read an explicitly closed shallow evidence tree without following links."""
    directory = Path(output_dir).absolute()
    _, parent, descriptors = _parent(directory)
    files, identities, directory_ids, child_names = {}, {}, {}, {}
    try:
        root_fd = os.open(directory.name, _DIR_FLAGS, dir_fd=parent)
        descriptors.append(root_fd)
        selected = os.fstat(root_fd)
        need(stat.S_ISDIR(selected.st_mode), "preservation_directory")
        root_identity = selected.st_dev, selected.st_ino
        directory_ids[""] = root_identity
        root_names = set(os.listdir(root_fd))
        need({"build.json", "policy.json", "compiler.elf"} <= root_names and
             root_names <= {"build.json", "policy.json", "compiler.elf", *BUILD_IDS},
             "preservation_root_roster")
        dirs = [name for name in BUILD_IDS if name in root_names]
        need(dirs == list(BUILD_IDS[:len(dirs)]), "preservation_build_prefix")
        selected_files = [(name, root_fd) for name in ("build.json", "policy.json", "compiler.elf")]
        for build_id in dirs:
            child_fd = os.open(build_id, _DIR_FLAGS, dir_fd=root_fd)
            descriptors.append(child_fd)
            info = os.fstat(child_fd)
            child_identity = info.st_dev, info.st_ino
            need(child_identity not in directory_ids.values(), "preservation_directory_alias")
            directory_ids[build_id] = child_identity
            names = set(os.listdir(child_fd))
            need(names <= {"helper.c", "helper.elf"} and "helper.c" in names,
                 "preservation_build_roster")
            child_names[build_id] = names, child_fd
            selected_files.extend((build_id + "/" + name, child_fd) for name in sorted(names))
        for name, fd_parent in selected_files:
            leaf = name.rsplit("/", 1)[-1]
            fd = os.open(leaf, _READ_FLAGS, dir_fd=fd_parent)
            descriptors.append(fd)
            before = os.fstat(fd)
            maximum = (BUILD_LIMITS["compiler_bytes"] if name == "compiler.elf" else
                       BUILD_LIMITS["record_bytes"] if name == "build.json" else
                       BUILD_LIMITS["helper_bytes"] if name.endswith(".elf") else 65536)
            need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
                 not before.st_mode & (stat.S_ISUID | stat.S_ISGID) and
                 0 <= before.st_size <= maximum, "preservation_file")
            inode = before.st_dev, before.st_ino
            need(inode not in identities.values(), "preservation_file_alias")
            data = bytearray()
            while len(data) <= maximum:
                block = os.read(fd, min(65536, maximum + 1 - len(data)))
                if not block:
                    break
                data.extend(block)
            need(len(data) == before.st_size and _identity(os.fstat(fd)) == _identity(before),
                 "preservation_file_changed")
            need(_identity(os.stat(leaf, dir_fd=fd_parent, follow_symlinks=False)) == _identity(before),
                 "preservation_file_replaced")
            files[name] = bytes(data)
            identities[name] = inode
        # Re-open through the public name: pinned descriptors alone cannot prove
        # that the published tree is still the tree whose bytes were read.
        _, fresh_parent, fresh = _parent(directory)
        try:
            current = os.stat(directory.name, dir_fd=fresh_parent, follow_symlinks=False)
            need(stat.S_ISDIR(current.st_mode) and (current.st_dev, current.st_ino) == root_identity,
                 "preservation_root_replaced")
        finally:
            for fd in reversed(fresh):
                os.close(fd)
        need(set(os.listdir(root_fd)) == root_names, "preservation_root_changed")
        for build_id in dirs:
            current = os.stat(build_id, dir_fd=root_fd, follow_symlinks=False)
            need(stat.S_ISDIR(current.st_mode) and
                 (current.st_dev, current.st_ino) == directory_ids[build_id], "preservation_directory_replaced")
            names, child_fd = child_names[build_id]
            need(set(os.listdir(child_fd)) == names, "preservation_build_changed")
        return files, dirs
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


def verify_preservation(*, output_dir, record_bytes, expected_record_sha256, policy_bytes,
                        accepted_policy_sha256, source_inputs=None):
    """Bind actual preserved source, compiler and output files to a fresh report."""
    report = verify_build_record(record_bytes=record_bytes,
        expected_record_sha256=expected_record_sha256, policy_bytes=policy_bytes,
        accepted_policy_sha256=accepted_policy_sha256, source_inputs=source_inputs)
    record = parse(record_bytes)
    files, dirs = _snapshot_preservation(output_dir)
    need(files["build.json"] == record_bytes, "preserved_record_mismatch")
    need(files["policy.json"] == policy_bytes, "preserved_policy_mismatch")
    _verify_compiler_bytes(files["compiler.elf"], record["request"]["compiler"])
    complete = record["status"] == "completed"
    rows = record["builds"]
    need(len(rows) <= len(dirs) <= min(2, len(rows) + (0 if complete else 1)),
         "preserved_build_count")
    source = bytes.fromhex(record["source_hex"])
    for index, build_id in enumerate(dirs):
        source_name, elf_name = build_id + "/helper.c", build_id + "/helper.elf"
        if index < len(rows):
            row = rows[index]
            after = source if row["source_after_hex"] is None else bytes.fromhex(row["source_after_hex"])
            need(files[source_name] == after, "preserved_source_mismatch")
            if row["helper_hex"] is None:
                need(elf_name not in files, "preserved_unbound_helper")
            else:
                expected = bytes.fromhex(row["helper_hex"])
                need(files.get(elf_name) == expected, "preserved_helper_mismatch")
                if complete:
                    verify_helper_elf(files[elf_name], expected_helper_sha256=binding(expected)["sha256"])
        else:
            need(not complete and files[source_name] == source and elf_name not in files,
                 "preserved_unspawned_build")
    # Compare a second byte snapshot to detect cross-file replacement or change.
    # Every code-bearing member is opened only as data and is never executed.
    after_files, after_dirs = _snapshot_preservation(output_dir)
    need(after_files == files and after_dirs == dirs, "preservation_changed_during_verification")
    need(source_inventory() == report["sources"], "sources_changed_during_preservation")
    report["preservation_verified"] = True
    if report["recorded_compile_only"]:
        report["recorded_build_accepted"] = True
        report["status"] = "accepted_recorded_startup_build"
    report["preservation_files"] = [{"path": path, **binding(data)} for path, data in sorted(files.items())]
    validate_schema("report", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True)
    parser.add_argument("--expected-record-sha256", required=True)
    parser.add_argument("--policy", required=True)
    parser.add_argument("--accepted-policy-sha256", required=True)
    parser.add_argument("--preservation-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        report = verify_preservation(output_dir=args.preservation_dir,
            record_bytes=read_file(args.record, BUILD_LIMITS["record_bytes"]),
            expected_record_sha256=args.expected_record_sha256,
            policy_bytes=read_file(args.policy, 65536),
            accepted_policy_sha256=args.accepted_policy_sha256)
        write_new(args.out, canonical(report))
    except (BuildError, OSError, ValueError) as exc:
        print(getattr(exc, "code", "containment_startup_build_verification_failed"), file=sys.stderr)
        return 1
    return 0 if report["recorded_build_accepted"] and report["preservation_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
