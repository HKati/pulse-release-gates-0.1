#!/usr/bin/env python3
"""Independently replay a finite, authored containment-entry control transcript.

This is a data-only task-control core.  It does not collect native evidence,
qualify a host or the namespace/mount/descriptor/native-mapping views, qualify
L's monitor park, or admit the original containment endpoint.  In particular,
an ordinary poll stop is never a substitute for the missing L-park proof.

Only the frozen, data-only startup-build checker is imported.  Neither the new
preparer/collector nor a fixture generator is imported.  Every verification
constructs a fresh state from the preserved event bytes; producer summaries
are compared with that reconstruction and cannot confer evidence or authority.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
from collections.abc import Mapping
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_startup_build_v0 as build_check

ROOT = Path(__file__).resolve().parents[1]
REQUEST_TYPE = "required_gate_idempotence_containment_entry_request_v0"
RECORD_TYPE = "required_gate_idempotence_containment_entry_capture_v0"
REPORT_TYPE = "required_gate_idempotence_containment_entry_verification_v0"
PROFILE = "linux_x86_64_containment_entry_control_v0"
SCHEMA_PATH = "schemas/required_gate_idempotence_containment_entry_v0.schema.json"
PLAN_PATH = "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json"
STARTUP_PATH = "preservation/required_gate_idempotence_containment_entry_v0/startup_build_48668069644_1.zip"
PLAN_BINDING = {"size_bytes": 21284, "sha256": "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0"}
STARTUP_BINDING = {"size_bytes": 1480287, "sha256": "aa770c3ea2422e1b10a04937b4f316106c0a52347f3604f6a2c29b6cda5af22d"}
BUILD_RECORD_BINDING = {"size_bytes": 350632, "sha256": "f824ff423d93302da0d137599db2b0087447955ad69e0646189ce8cb309bffdc"}
BUILD_REPORT_BINDING = {"size_bytes": 5724, "sha256": "a2ddb134366914651e01f508187e02e3eb750e4569f6f00a514f0f478f6b7ac0"}
BUILD_POLICY_SHA256 = "ae51b88a38167b731c036832a84d46c37d266b8c47d9b7269e81f3e45c305ff6"
BUILD_MEMBERS = ("build.json", "compiler.elf", "policy.json", "build-1/helper.c",
                 "build-1/helper.elf", "build-2/helper.c", "build-2/helper.elf")
PAYLOAD_BINDINGS = {
    "arguments.bin": (454, "52757caea06d247ac1cf3433c06974bdecba7ecb069e8759f07a91465c882847"),
    "containment.bpf": (1160, "9f3570a87b1fde59299d69d242496cbd9d2f1b1631a40dbc5ed8e4976edfa6ab"),
    "entry.elf": (9568, "7a21b2e4d60dc080149d9a919b604e39f6fb29be42d462e979b46d3c439b95ab"),
    "helper.elf": (16552, "8685dea24697a628c244f6fe9e2a0c43e38c95edcf1209e1c6912c3d0091a90a"),
    "native/bwrap": (80248, "573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f"),
    "native/ld-linux-x86-64.so.2": (225672, "c8438e4fde1934e61c88311633f00949ff645d5c04cdb8671fa3d78164d2f307"),
    "native/libc.so.6": (1995216, "9792e3cbb541c8f44c7acf5f14f4022ea62998ecc787d326bed4d8b6547dfd92"),
    "native/libcap.so.2": (47288, "41217b0af128444f66dee8adda52b2ceaf19da00e5b0b155e2b87b857671286b"),
    "native/libpcre2-8.so.0": (711216, "92e9b4167f9bbc237ca8f5526d82ee99ec9f8dbd0270ef1dd0ab24e2217f48e3"),
    "native/libselinux.so.1": (202984, "5cb5293b4e7590463b94f7b23152d54807a6a2ccaf8cac9e343908c6692c086c"),
    "task-guard.bpf": (272, "cc75cb083fb0f6b235eb429384dfb5aaffdd4653891eb2010cd0fd5b6939a51f"),
}
FROZEN_SOURCES = {
    ".github/workflows/required_gate_idempotence_containment_startup_build_v0.yml": (11662, "ece760f79afc9bb03aa7061635d551ffedb427e463137f591776cdec5c26e457"),
    PLAN_PATH: (21284, "dee57c7b8e4abf86227404ba4c9efc51ced69633e1128295a2d2cef8b78318e0"),
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json": (21350, "80190d88ac4e0b654cd8a315b67062aab171a24f81d9fa99108c6d7351930fd0"),
    "docs/compute/required_gate_idempotence_containment_startup_build_v0/build_policy_v0.json": (2961, "ae51b88a38167b731c036832a84d46c37d266b8c47d9b7269e81f3e45c305ff6"),
    "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json": (12962, "20a17df1c1307ef5113044335ee70b8aa96d7d68322f1acc1fe5e9a18ba8bf64"),
    "schemas/required_gate_idempotence_containment_entry_plan_v0.schema.json": (65002, "58f46b593fae80fe25ba1911b5aed5134a98d04f5d371e2bdeaebb680c9f28a3"),
    "schemas/required_gate_idempotence_containment_startup_build_v0.schema.json": (23425, "a1d2e06556357fbc7faaab128f10d005f52ede8430a8081a2974c8382dfe95d1"),
    "schemas/required_gate_idempotence_containment_task_guard_v0.schema.json": (116458, "97b753934024c4253a217ab9e906824d016d6144a27f615f7ed678dc5abada44"),
    "tools/build_required_gate_idempotence_containment_startup_v0.py": (34520, "e129a379882dc83c2daa0f7e541ce23d5d82c73fc03091caaa79c305567f7cc5"),
    "tools/check_required_gate_idempotence_containment_entry_plan_v0.py": (154932, "c8f3f70b1780dc14d8e8b6ef684714bbab6be8d691d5685558424610d1231167"),
    "tools/check_required_gate_idempotence_containment_startup_build_v0.py": (38415, "12d42b91b5680d4c4a3a6f1b444246e119f5d98a2ef5342056c64a96a76aa73f"),
    "tools/check_required_gate_idempotence_containment_task_guard_v0.py": (40713, "5be04d1fbf22c9de4ae0a93d9348ef0740568b68be9c3d60c6027dedb04085ad"),
    "tools/check_required_gate_idempotence_entry_task_guard_v0.py": (24395, "25fa48cc1824c0641fe0ba9265fbe3c698a3f36b19cb29adf212ffa8b049b58e"),
    "tools/required_gate_idempotence_containment_policy_v0.py": (3823, "105c72f436d4c13d21da160eb185fa3fc17663a8e904b43b7c30f88691573a03"),
    "tools/required_gate_idempotence_containment_startup_v0.c": (27461, "0ae15697c524fc13c2ac0f04d2a1c1d44c7e5952e6b285a4add2799a740d4409"),
    "tools/required_gate_idempotence_containment_task_guard_v0.py": (19568, "b073d370c8081337cb658929a53802bdbfa73d4f0bf4bf677dc716ef9dd76802"),
    "tools/required_gate_idempotence_entry_task_guard_v0.py": (23130, "7d739ea58aa248c6d1785882847ee1d45b9e32925514cc7b0cf510558fbdf83d"),
}
SOURCE_PATHS = tuple(sorted((*FROZEN_SOURCES,
    "tools/required_gate_idempotence_containment_entry_v0.py",
    "tools/prepare_required_gate_idempotence_containment_entry_v0.py",
    "tools/collect_required_gate_idempotence_containment_entry_v0.py",
    "tools/check_required_gate_idempotence_containment_entry_v0.py", SCHEMA_PATH)))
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
U64 = (1 << 64) - 1
ARCH = 0xC000003E
PTRACE_OPTIONS = 0x0010001F
EVENT_STOP = 0x0080057F
EVENT_FORK = 0x0001057F
EVENT_EXEC = 0x0004057F
SYSCALL_STOP = 0x0000857F
ENTRY_PATH = b"/runtime/bootstrap/containment-entry"
_HASH = re.compile(r"[0-9a-f]{64}\Z")
_CODE = re.compile(r"[a-z][a-z0-9_]{0,127}\Z")


class EntryError(ValueError):
    def __init__(self, code):
        self.code = code if code.startswith("containment_entry_") else "containment_entry_" + code
        super().__init__(self.code)


def need(condition, code):
    if not condition:
        raise EntryError(code)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def binding(value):
    need(type(value) is bytes, "binding_type")
    return {"size_bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}


def _keys(value, names, code):
    need(type(value) is dict and set(value) == set(names), code)


def _integer(value, code, low=0, high=U64):
    need(type(value) is int and low <= value <= high, code)
    return value


def _same(actual, expected, code):
    need(canonical(actual) == canonical(expected), code)


def _pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate_json_key")
        result[key] = value
    return result


def _not_integer(_value):
    raise EntryError("noninteger_json")


def parse(value, maximum=33554432):
    """Bounded JSON, rejecting duplicate keys, floats and non-finite numbers.

    Whitespace need not be canonical: record bindings preserve the exact input
    bytes, while semantic comparisons use a fresh canonical representation.
    """
    need(type(value) is bytes and 0 < len(value) <= maximum, "json_extent")
    try:
        parsed = json.loads(value.decode("ascii"), object_pairs_hook=_pairs,
                            parse_float=_not_integer, parse_constant=_not_integer)
    except EntryError:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise EntryError("invalid_json") from exc
    pending, count = [(parsed, 0)], 0
    while pending:
        item, depth = pending.pop()
        count += 1
        need(depth <= 20 and count <= 2000000, "json_structure")
        if type(item) is dict:
            need(all(type(key) is str and 0 < len(key) <= 128 for key in item), "json_key")
            pending.extend((child, depth + 1) for child in item.values())
        elif type(item) is list:
            need(len(item) <= 65536, "json_list")
            pending.extend((child, depth + 1) for child in item)
        elif type(item) is str:
            need(len(item) <= 524288, "json_string")
        else:
            need(item is None or type(item) is bool or
                 type(item) is int and -U64 <= item <= U64, "json_scalar")
    return parsed


def _unhex(value, maximum=65536, *, size=None, empty=False):
    need(type(value) is str and len(value) <= maximum * 2 and len(value) % 2 == 0
         and (bool(value) or empty) and re.fullmatch(r"[0-9a-f]*", value), "raw_hex")
    raw = bytes.fromhex(value)
    need(size is None or len(raw) == size, "raw_size")
    return raw


def source_inventory():
    rows = []
    for path in SOURCE_PATHS:
        data = build_check.read_file(ROOT / path, 1048576)
        descriptor = binding(data)
        if path in FROZEN_SOURCES:
            size, sha = FROZEN_SOURCES[path]
            need(descriptor == {"size_bytes": size, "sha256": sha}, "frozen_source_changed")
        rows.append({"path": path, **descriptor})
    return rows


def validate_request(request, payloads):
    """Cheap selected-byte/source admission, independent of producer objects."""
    _keys(request, ("record_type", "profile", "execution_mode", "evidence_origin", "payloads",
                    "startup_build", "plan", "source_inventory", "limits", "boundary"), "request_shape")
    need(request["record_type"] == REQUEST_TYPE and request["profile"] == PROFILE, "request_type")
    need(request["execution_mode"] == "scripted"
         and request["evidence_origin"] == "authored_scripted_control", "scripted_origin_required")
    _same(request["limits"], LIMITS, "request_limits")
    _same(request["boundary"], BOUNDARY, "request_boundary")
    need(isinstance(payloads, Mapping) and set(payloads) == set(PAYLOAD_BINDINGS), "payload_roster")
    rows = []
    for path, (size, sha) in sorted(PAYLOAD_BINDINGS.items()):
        need(binding(payloads[path]) == {"size_bytes": size, "sha256": sha}, "selected_payload_changed")
        rows.append({"path": path, "size_bytes": size, "sha256": sha})
    _same(request["payloads"], rows, "request_payload_binding")
    _same(request["plan"], {"path": PLAN_PATH, **PLAN_BINDING}, "request_plan")
    _same(request["startup_build"], {
        "source_commit": "baedbb32baa375f1dccd2bfea25ab69bbba04ca3",
        "run_id": 48668069644, "run_attempt": 1, "artifact_id": 16466495943,
        "archive": STARTUP_BINDING, "record": BUILD_RECORD_BINDING,
        "report": BUILD_REPORT_BINDING}, "request_startup_build")
    _same(request["source_inventory"], source_inventory(), "request_sources")
    need(len(canonical(request)) <= LIMITS["request_bytes"], "request_extent")
    return request


def _verify_startup_preservation():
    """Freshly check the actual seven files, never a saved report alone."""
    archive = build_check.read_file(ROOT / STARTUP_PATH, STARTUP_BINDING["size_bytes"])
    need(binding(archive) == STARTUP_BINDING, "startup_archive_changed")
    try:
        with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
            infos = zipped.infolist()
            names = [item.filename for item in infos]
            need(len(infos) == 22 and len(set(names)) == len(names), "startup_archive_roster")
            need(sum(item.file_size for item in infos) <= 2 * 1024 * 1024
                 and all(0 <= item.file_size <= 2 * 1024 * 1024
                         and not item.flag_bits & 1 and not item.is_dir() for item in infos),
                 "startup_archive_extent")
            expected = {"build/" + name for name in BUILD_MEMBERS}
            need({name for name in names if name.startswith("build/")} == expected,
                 "startup_build_roster")
            files = {name: zipped.read("build/" + name) for name in BUILD_MEMBERS}
            reports = [zipped.read("reports/build-report-1.json"),
                       zipped.read("reports/build-report-2.json")]
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        if isinstance(exc, EntryError):
            raise
        raise EntryError("startup_archive_invalid") from exc
    need(binding(files["build.json"]) == BUILD_RECORD_BINDING, "startup_build_record")
    need(files["build-1/helper.elf"] == files["build-2/helper.elf"], "startup_build_pair")
    need(binding(files["build-1/helper.elf"]) == {
        "size_bytes": PAYLOAD_BINDINGS["helper.elf"][0],
        "sha256": PAYLOAD_BINDINGS["helper.elf"][1]}, "startup_build_helper")
    with tempfile.TemporaryDirectory(prefix="pulse-entry-independent-check-") as temporary:
        tree = Path(temporary)
        (tree / "build-1").mkdir(mode=0o700)
        (tree / "build-2").mkdir(mode=0o700)
        for name, data in files.items():
            fd = os.open(tree / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
        report = build_check.verify_preservation(output_dir=tree,
            record_bytes=files["build.json"], expected_record_sha256=BUILD_RECORD_BINDING["sha256"],
            policy_bytes=files["policy.json"], accepted_policy_sha256=BUILD_POLICY_SHA256)
    encoded = canonical(report)
    need(binding(encoded) == BUILD_REPORT_BINDING and reports == [encoded, encoded], "startup_report_join")
    need(report["recorded_build_accepted"] is True and report["preservation_verified"] is True,
         "startup_preservation_rejected")
    return encoded


def verify_request(*, request_bytes, payloads, expected_request_sha256=None):
    need(type(request_bytes) is bytes and 0 < len(request_bytes) <= LIMITS["request_bytes"], "request_extent")
    if expected_request_sha256 is not None:
        need(type(expected_request_sha256) is str and _HASH.fullmatch(expected_request_sha256)
             and binding(request_bytes)["sha256"] == expected_request_sha256, "expected_request_digest")
    request = validate_request(parse(request_bytes, LIMITS["request_bytes"]), payloads)
    validate_schema("request", request)
    before = source_inventory()
    _verify_startup_preservation()
    need(source_inventory() == before == request["source_inventory"], "sources_changed_during_verification")
    return request


def validate_schema(kind, value):
    """Validate the shipped closed schema with local-only definition refs."""
    import jsonschema
    need(kind in ("request", "capture", "verification", "events"), "schema_kind")
    schema = parse(build_check.read_file(ROOT / SCHEMA_PATH, 1048576), 1048576)
    selected = {"$schema": schema["$schema"], "$ref": "#/$defs/" + kind,
                "$defs": schema["$defs"]}
    try:
        jsonschema.Draft202012Validator.check_schema(selected)
        jsonschema.Draft202012Validator(selected).validate(value)
    except (jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise EntryError("schema_" + kind) from exc


def parse_stat(raw):
    need(type(raw) is bytes and 0 < len(raw) <= 65536 and b"\0" not in raw, "stat_extent")
    try:
        end = raw.rindex(b") ")
        prefix = raw[:end].split(b" (", 1)
        fields = raw[end + 2:].split()
        need(len(prefix) == 2 and len(fields) >= 22, "stat_fields")
        result = {"pid": int(prefix[0]), "state": fields[0].decode("ascii"),
                  "ppid": int(fields[1]), "threads": int(fields[17]), "starttime": int(fields[19])}
        _integer(result["pid"], "stat_pid", 2, 2147483647)
        _integer(result["ppid"], "stat_parent", 1, 2147483647)
        _integer(result["starttime"], "stat_starttime", 1)
        need(result["threads"] == 1 and result["state"] in ("R", "S", "D", "T", "t", "Z"), "stat_task")
        return result
    except (ValueError, UnicodeError, IndexError) as exc:
        if isinstance(exc, EntryError):
            raise
        raise EntryError("stat_invalid") from exc


def parse_status(raw):
    try:
        fields = {}
        for line in raw.decode("ascii").splitlines():
            name, value = line.split(":", 1)
            need(name not in fields, "status_duplicate")
            fields[name] = value.strip()
        for name in ("Pid", "Tgid", "PPid", "TracerPid", "Threads", "NoNewPrivs", "Seccomp", "Seccomp_filters"):
            need(name in fields and re.fullmatch(r"[0-9]+", fields[name]), "status_fields")
        need(int(fields["NoNewPrivs"]) in (0, 1) and int(fields["Seccomp"]) in (0, 1, 2), "status_security")
        if "NSpid" in fields:
            pids = fields["NSpid"].split()
            need(1 <= len(pids) <= 3 and all(re.fullmatch(r"[1-9][0-9]*", item) for item in pids), "status_nspid")
        return fields
    except (UnicodeError, ValueError) as exc:
        if isinstance(exc, EntryError):
            raise
        raise EntryError("status_invalid") from exc


def syscall_info(raw):
    need(len(raw) in (24, 33, 80), "syscall_info_extent")
    op, arch, ip, sp = struct.unpack_from("<B3xIQQ", raw)
    need(raw[1:4] == b"\0" * 3 and arch == ARCH and ip > 0 and sp > 0, "syscall_info_abi")
    result = {"op": op, "arch": arch, "ip": ip, "sp": sp}
    if op == 1:
        need(len(raw) == 80, "syscall_entry_extent")
        values = struct.unpack_from("<7Q", raw, 24)
        result.update(number=values[0], args=values[1:])
    elif op == 2:
        need(len(raw) == 33 and raw[32] in (0, 1), "syscall_exit_extent")
        result.update(result=struct.unpack_from("<q", raw, 24)[0], error=raw[32])
        need(bool(result["error"]) == (-4095 <= result["result"] < 0), "syscall_error_flag")
    else:
        need(op == 0 and len(raw) == 24, "syscall_info_operation")
    return result


def _memory(event, address, extent):
    _integer(address, "memory_address", 1, U64 - extent)
    found = [row for row in event["memory"] if row["address"] == address]
    need(len(found) == 1, "memory_missing")
    return _unhex(found[0]["hex"], size=extent)


def _mapping(event, address, extent, *, writable=False, readonly=False):
    raw = _unhex(event["raw"].get("maps"))
    found = []
    try:
        for line in raw.decode("ascii").splitlines():
            fields = line.split()
            need(len(fields) >= 5 and re.fullmatch(r"[r-][w-][x-][ps]", fields[1]), "maps_line")
            ends = fields[0].split("-")
            need(len(ends) == 2 and all(re.fullmatch(r"[0-9a-f]+", item) for item in ends), "maps_range")
            low, high = map(lambda value: int(value, 16), ends)
            need(0 <= low < high <= U64, "maps_bounds")
            if low <= address and address + extent <= high:
                need(fields[1][0] == "r" and (not writable or fields[1][1] == "w")
                     and (not readonly or fields[1][1:] == "--p" or
                          readonly and fields[1][1:] == "-xp"), "memory_mapping_permissions")
                found.append(line)
    except (ValueError, UnicodeError) as exc:
        if isinstance(exc, EntryError):
            raise
        raise EntryError("maps_invalid") from exc
    need(len(found) == 1, "memory_mapping_count")
    return found[0]


def _vector(event, address, expected):
    pointers = struct.unpack("<" + "Q" * (len(expected) + 1),
                             _memory(event, address, (len(expected) + 1) * 8))
    need(pointers[-1] == 0 and len(set(pointers[:-1])) == len(expected), "exec_vector_shape")
    for pointer, value in zip(pointers, expected):
        need(_memory(event, pointer, len(value) + 1) == value + b"\0", "exec_vector_bytes")


EVENT_FIELDS = {
    "spawn": ("pid", "pidfd", "raw"), "acquire": ("pid", "pidfd", "raw"),
    "seize": ("pid", "options"), "interrupt": ("pid",),
    "release": ("pid", "token_hex", "eof"),
    "wait": ("pid", "status", "raw", "memory"),
    "resume": ("pid", "request", "signal"), "cleanup_begin": ("reason",),
    "adopt": ("pid", "raw"),
    "pidfd_signal": ("pid", "pidfd", "signal", "result", "errno"),
    "pidfd_poll": ("pid", "pidfd", "revents"), "wait_drained": ("errno",),
    "failure": ("code", "errno"),
}
CLEANUP_OPS = frozenset(("cleanup_begin", "adopt", "pidfd_signal", "pidfd_poll", "wait_drained", "wait", "failure"))


def validate_event_structure(event):
    need(type(event) is dict and type(event.get("op")) is str
         and event["op"] in EVENT_FIELDS, "event_operation")
    op = event["op"]
    _keys(event, ("seq", "t_ns", "op", *EVENT_FIELDS[op]), "event_shape")
    _integer(event["seq"], "event_sequence", 0, LIMITS["events"] - 1)
    _integer(event["t_ns"], "event_time")
    if "pid" in event:
        _integer(event["pid"], "event_pid", 2, 2147483647)
    if "pidfd" in event:
        _integer(event["pidfd"], "event_pidfd", 3, (1 << 20) - 1)
    if "errno" in event:
        _integer(event["errno"], "event_errno", 0, 4095)
    if op in ("spawn", "acquire", "adopt"):
        _keys(event["raw"], ("stat", "status") if op == "adopt"
              else ("stat", "status", "pidfd_info", "exe"), "identity_raw_shape")
        for name, raw in event["raw"].items():
            _unhex(raw, 262144 if name == "exe" else 65536)
    elif op == "seize":
        need(type(event["options"]) is int and event["options"] == PTRACE_OPTIONS, "seize_options")
    elif op == "release":
        need(event["token_hex"] == b"PULSEv0\n".hex() and event["eof"] is True, "barrier_token_and_eof")
    elif op == "resume":
        need(event["request"] == "syscall" and type(event["signal"]) is int and event["signal"] == 0,
             "resume_operation")
    elif op == "cleanup_begin":
        need(event["reason"] in ("normal", "failure"), "cleanup_reason")
    elif op == "pidfd_signal":
        need(type(event["signal"]) is int and event["signal"] == 9
             and type(event["result"]) is int and event["result"] in (-1, 0), "cleanup_signal_shape")
    elif op == "pidfd_poll":
        _integer(event["revents"], "pidfd_revents", 0, 65535)
    elif op == "wait_drained":
        need(event["errno"] == 10, "wait_drained_errno")
    elif op == "failure":
        need(type(event["code"]) is str and _CODE.fullmatch(event["code"]), "failure_code")
    elif op == "wait":
        _integer(event["status"], "wait_status", 0, (1 << 32) - 1)
        need(type(event["raw"]) is dict and set(event["raw"]) <= {
            "stat", "status", "regs", "syscall_info", "event_message", "maps", "exe", "cmdline", "environ"},
            "wait_raw_shape")
        for name, raw in event["raw"].items():
            _unhex(raw, 262144 if name == "exe" else 65536)
        need(type(event["memory"]) is list and len(event["memory"]) <= 16, "memory_roster")
        addresses, total, ranges = set(), 0, []
        for row in event["memory"]:
            _keys(row, ("address", "hex"), "memory_shape")
            address = _integer(row["address"], "memory_address", 1)
            need(address not in addresses, "memory_duplicate")
            addresses.add(address)
            data = _unhex(row["hex"])
            need(address <= U64 - len(data), "memory_range")
            for other_address, other_data in ranges:
                low, high = max(address, other_address), min(address + len(data), other_address + len(other_data))
                if low < high:
                    need(data[low - address:high - address] == other_data[low - other_address:high - other_address],
                         "memory_overlap_contradiction")
            ranges.append((address, data))
            total += len(data)
        need(total <= LIMITS["memory_bytes_per_stop"], "memory_budget")


class TraceState:
    """Finite pure replay, also usable for checks before scripted continuations.

    ``consume`` preserves the first failed sequence and raises EntryError.  A
    caller can append cleanup records after that failure.  ``finish`` never
    upgrades a failed prefix; cleanup failures are reported independently.
    """
    def __init__(self, request, payloads, observer_pid):
        self.request = validate_request(request, payloads)
        self.payloads = dict(payloads)
        self.observer_pid = _integer(observer_pid, "observer_pid", 2, 2147483647)
        self.tasks, self.roles, self.pending = {}, {}, {}
        self.observed_children, self.unidentified_birth = set(), False
        self.seq, self.time, self.started, self.encoded_bytes = 0, 0, None, 0
        self.birth_count, self.release_count = 0, 0
        self.first_failure, self.cleanup_time = None, None
        self.cleanup, self.drained, self.finished = False, False, False
        self.cleanup_failures, self.signals = [], []
        self.task_control_complete = False
        self.entry_address = struct.unpack_from("<Q", self.payloads["entry.elf"], 24)[0]

    def _fail(self, seq, code, *, cleanup=False):
        code = EntryError(code).code
        if self.first_failure is None:
            self.first_failure = {"seq": seq, "code": code}
        if cleanup and code not in self.cleanup_failures:
            self.cleanup_failures.append(code)

    def _task(self, pid):
        need(pid in self.tasks, "unowned_task")
        return self.tasks[pid]

    def _identity(self, pid, raw, *, stopped=False, traced=False):
        need("stat" in raw and "status" in raw, "task_identity_missing")
        info, status = parse_stat(_unhex(raw["stat"])), parse_status(_unhex(raw["status"]))
        need(info["pid"] == pid and int(status["Pid"]) == pid and int(status["Tgid"]) == pid
             and int(status["PPid"]) == info["ppid"] and int(status["Threads"]) == 1, "task_identity")
        if "NSpid" in status:
            need(int(status["NSpid"].split()[0]) == pid, "task_namespace_identity")
        if stopped:
            need(info["state"] == "t", "task_not_ptrace_stopped")
        if traced:
            need(int(status["TracerPid"]) == self.observer_pid, "task_tracer")
        if pid in self.tasks:
            task = self.tasks[pid]
            need(info["starttime"] == task["starttime"], "pid_reused")
            expected_parent = self.observer_pid if task["adopted"] else task["parent"]
            need(info["ppid"] == expected_parent, "task_parent")
        return info, status

    def _own(self, event):
        pid, pidfd, initial = event["pid"], event["pidfd"], event["op"] == "spawn"
        need(not self.cleanup and pid != self.observer_pid and pid not in self.tasks
             and len(self.tasks) < 3 and all(task["pidfd"] != pidfd for task in self.tasks.values()),
             "owned_identity")
        info, status = self._identity(pid, event["raw"])
        if initial:
            need(not self.tasks and self.seq == 1 and info["ppid"] == self.observer_pid
                 and int(status["TracerPid"]) == 0, "spawn_order_or_parent")
            for name in ("Uid", "Gid"):
                values = status.get(name, "").split()
                need(len(values) == 4 and all(re.fullmatch(r"[0-9]+", item) for item in values)
                     and int(values[0]) > 0 and len(set(values)) == 1, "spawn_credentials")
            for name in ("CapEff", "CapPrm", "CapInh"):
                need(re.fullmatch(r"[0-9a-fA-F]{16}", status.get(name, ""))
                     and int(status[name], 16) == 0, "spawn_capabilities")
        else:
            need(pid in self.pending or any(task["clone_child"] == pid for task in self.tasks.values()),
                 "acquire_without_birth_notification")
            need(info["state"] == "t" and int(status["TracerPid"]) == self.observer_pid,
                 "acquire_not_inherited_stop")
        need(_unhex(event["raw"]["exe"], 262144) == self.payloads["helper.elf" if initial else "native/bwrap"],
             "owned_executable_bytes")
        try:
            fields = {}
            for line in _unhex(event["raw"]["pidfd_info"]).decode("ascii").splitlines():
                key, value = line.split(":", 1)
                need(key not in fields, "pidfd_info_duplicate")
                fields[key] = value.strip()
            need(fields.get("Pid") == str(pid) and re.fullmatch(r"[0-7]+", fields.get("flags", ""))
                 and int(fields["flags"], 8) & os.O_CLOEXEC, "pidfd_identity")
        except (ValueError, UnicodeError) as exc:
            if isinstance(exc, EntryError):
                raise
            raise EntryError("pidfd_info_invalid") from exc
        task = {"pid": pid, "pidfd": pidfd, "starttime": info["starttime"], "parent": info["ppid"],
                "role": "L" if initial else None, "stopped": False, "seized": False,
                "interrupted": False, "interrupt_consumed": False, "newborn": False, "joined": initial,
                "entry": None, "entry_ip_sp": None, "execs": 0, "exec_exit_pending": False,
                "clone_child": None, "clone_result": None, "ctid": None, "ctid_checked": False,
                "nnp_set": False, "guard": False, "filter_count": None, "install": None,
                "filter_submissions": 0, "filter_successes": 0, "containment": False,
                "terminal_exec": False, "r_park": False, "last_status": status,
                "newborn_return": not initial, "termination": [], "hup": False,
                "adopted": False, "adoption_reap_pending": False}
        self.tasks[pid] = task
        if initial:
            self.roles["L"] = pid
        if pid in self.pending:
            self._wait(self.pending.pop(pid))
        self._join()

    def _join(self):
        for parent in list(self.tasks.values()):
            child_pid = parent["clone_child"]
            if child_pid is None or child_pid not in self.tasks:
                continue
            child = self.tasks[child_pid]
            role = "R" if parent["role"] == "L" else "T"
            need(child["parent"] == parent["pid"] and child["role"] in (None, role), "birth_parent_or_role")
            need(role not in self.roles or self.roles[role] == child_pid, "role_reassignment")
            if child["role"] is None:
                child["role"] = role
                self.roles[role] = child_pid
                child["guard"], child["filter_count"] = parent["guard"], parent["filter_count"]
                child["ctid"] = parent["ctid"] if role == "T" else None
                child["entry"] = parent["entry"]
            if child["newborn"] and not child["joined"]:
                status = child["last_status"]
                need(int(status["NoNewPrivs"]) == 1 and int(status["Seccomp"]) == 2
                     and int(status["Seccomp_filters"]) == parent["filter_count"], "newborn_guard_inheritance")
                if role == "T":
                    self._check_ctid(child, child["newborn_event"])
                child["joined"] = True

    def can_resume(self, pid, request="syscall"):
        task = self._task(pid)
        if request != "syscall" or self.first_failure is not None or self.cleanup or not task["stopped"]:
            return False
        if not task["joined"] or task["termination"] or task["terminal_exec"] or task["r_park"]:
            return False
        if task["role"] == "L" and (not task["interrupt_consumed"] or self.release_count != 1):
            return False
        if task["clone_child"] is not None:
            child = self.tasks.get(task["clone_child"])
            if child is None or not child["joined"]:
                return False
        if task["role"] == "T":
            reaper = self.tasks.get(self.roles.get("R"))
            if reaper is None or not reaper["containment"] or not reaper["r_park"]:
                return False
        return True

    def _check_ctid(self, task, event):
        status = parse_status(_unhex(event["raw"]["status"]))
        pids = status.get("NSpid", "").split()
        need(len(pids) >= 2, "child_namespace_pid_missing")
        address = task["ctid"]
        need(address is not None, "child_tid_unbound")
        _mapping(event, address, 4, writable=True)
        need(struct.unpack("<I", _memory(event, address, 4))[0] == int(pids[-1]), "child_tid_value")
        task["ctid_checked"] = True

    def _filter_entry(self, event, task, args, status):
        need(args[0:2] == (22, 2) and args[2] > 0 and task["install"] is None
             and task["filter_submissions"] == 0 and int(status["NoNewPrivs"]) == 1, "filter_submission")
        if task["role"] == "L":
            need(task["execs"] == 0 and task["nnp_set"] and args[3:] == (0, 0, 0), "startup_guard_order")
            expected = self.payloads["task-guard.bpf"]
        else:
            need(task["role"] in ("R", "T") and self.birth_count == 2 and task["guard"]
                 and not task["containment"] and
                 (task["role"] == "T" or task["clone_result"] is not None), "containment_filter_order")
            expected = self.payloads["containment.bpf"]
        header = _memory(event, args[2], 16)
        length, pointer = struct.unpack("<H6xQ", header)
        # sock_fprog's six ABI padding bytes are captured for entry/return
        # continuity, but the kernel does not assign them zero semantics.
        need(length * 8 == len(expected)
             and _memory(event, pointer, len(expected)) == expected, "filter_program_bytes")
        mapping = _mapping(event, pointer, len(expected), readonly=task["role"] == "L")
        task["install"] = (args[2], pointer, header, expected, mapping, int(status["Seccomp_filters"]))
        task["filter_submissions"] += 1

    def _entry(self, event, task, info, status):
        if task["exec_exit_pending"]:
            task["exec_exit_pending"] = False
        if task["newborn_return"]:
            task["entry"] = None
            task["newborn_return"] = False
        need(task["entry"] is None and not task["r_park"] and not task["terminal_exec"], "syscall_entry_order")
        number, args = info["number"], info["args"]
        need(number < 0x40000000 and number not in (57, 58, 317, 425, 426, 427, 435), "unselected_task_or_filter_syscall")
        if number == 56:
            need(task["guard"] and task["clone_child"] is None and task["clone_result"] is None,
                 "clone_guard_or_count")
            if task["role"] == "L":
                need(task["execs"] == 1 and self.birth_count == 0 and args[:2] == (0x7E020011, 0), "clone_l_shape")
                # The raw-clone wrapper passes only two arguments.  Ignored
                # registers are captured, but are deliberately not zeroed.
            else:
                need(task["role"] == "R" and self.birth_count == 1 and not task["containment"]
                     and args[:3] == (0x01200011, 0, 0) and args[3] > 0 and args[4] == 0,
                     "clone_r_shape")
                _mapping(event, args[3], 4, writable=True)
                _memory(event, args[3], 4)  # Bind existing TLS bytes; never prefill them.
                task["ctid"] = args[3]
        elif number == 157:
            if args[0] == 22:
                self._filter_entry(event, task, args, status)
            elif args[0] == 38:
                need(task["role"] == "L" and not task["guard"] and not task["nnp_set"]
                     and args[1:] == (1, 0, 0, 0, 0), "nnp_submission")
            else:
                need(args[0] in (1, 2, 21, 39), "unselected_prctl")
                if args[0] in (21, 39):
                    need(args[1:] == (0, 0, 0, 0, 0), "prctl_readback_arguments")
        elif number == 322:
            need(task["role"] == "L" and task["guard"] and task["execs"] == 0
                 and args[0] == 6 and args[4:] == (4096, 0), "launcher_exec_shape")
            need(_memory(event, args[1], 1) == b"\0", "launcher_exec_path")
            _vector(event, args[2], (b"bubblewrap", b"--args", b"3"))
            _vector(event, args[3], (b"LC_ALL=C", b"TZ=UTC"))
        elif number == 59:
            need(task["role"] == "T" and task["containment"] and task["execs"] == 0
                 and task["ctid_checked"], "entry_exec_order")
            need(_memory(event, args[0], len(ENTRY_PATH) + 1) == ENTRY_PATH + b"\0", "entry_exec_path")
            _vector(event, args[1], (ENTRY_PATH, b"worker"))
            _vector(event, args[2], (b"LC_ALL=C", b"TZ=UTC", b"PWD=/empty"))
        elif number == 61:
            need(task["role"] == "R" and task["containment"] and task["clone_result"] is not None
                 and args[0] & 0xFFFFFFFF == 0xFFFFFFFF and args[1] > 0
                 and args[2] & 0xFFFFFFFF == 0 and args[3] == 0, "r_wait4_park_shape")
            _mapping(event, args[1], 4, writable=True)
            _memory(event, args[1], 4)
            task["r_park"] = True
        else:
            # Ordinary native ABI calls are recorded and paired, but this
            # narrow unit does not qualify their filesystem/FD/mount meaning.
            need(number in (0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 21,
                24, 28, 32, 33, 39, 40, 63, 72, 73, 79, 80, 81, 87, 89, 90, 91,
                97, 102, 104, 107, 108, 110, 125, 137, 138, 158, 161, 165, 166,
                186, 202, 217, 218, 228, 230, 231, 257, 262, 267, 269, 271,
                273, 280, 281, 289, 290, 292, 293, 302, 318, 332, 334, 436, 437),
                "unselected_syscall")
        task["entry"] = (number, args)
        task["entry_ip_sp"] = (info["ip"], info["sp"])

    def _exit(self, event, task, info, regs, status):
        if task["exec_exit_pending"]:
            need(task["entry"] is None and info["result"] == 0 and info["error"] == 0,
                 "launcher_exec_exit")
            task["exec_exit_pending"] = False
            return
        need(task["entry"] is not None, "syscall_exit_without_entry")
        number, args = task["entry"]
        need(regs[15] == number and tuple(regs[index] for index in (14, 13, 12, 7, 9, 8)) == args,
             "syscall_exit_register_binding")
        result = info["result"]
        if task["newborn_return"]:
            need(number == 56 and result == 0 and info["error"] == 0 and task["joined"], "newborn_clone_return")
            if task["role"] == "T":
                self._check_ctid(task, event)
            task["newborn_return"] = False
        elif number == 56:
            child = self.tasks.get(task["clone_child"])
            need(child is not None and child["joined"] and info["error"] == 0, "clone_return_without_join")
            expected = child["pid"] if task["role"] == "L" else int(child["last_status"]["NSpid"].split()[-1])
            need(result == expected and result > 0, "clone_return_identity")
            task["clone_result"] = result
        elif number == 157 and args[0] == 22:
            need(result == 0 and info["error"] == 0 and task["install"] is not None, "filter_failed")
            header_address, pointer, header, expected, mapping, count = task["install"]
            need(_memory(event, header_address, 16) == header
                 and _memory(event, pointer, len(expected)) == expected
                 and _mapping(event, pointer, len(expected), readonly=task["role"] == "L") == mapping,
                 "filter_submission_changed")
            need(int(status["NoNewPrivs"]) == 1 and int(status["Seccomp"]) == 2
                 and int(status["Seccomp_filters"]) == count + 1, "filter_return_state")
            task["guard"] = True
            task["containment"] = task["role"] in ("R", "T")
            task["filter_count"] = count + 1
            task["filter_successes"] += 1
        elif number in (59, 322):
            need(False, "exec_failed_or_missing_event")
        elif number == 61:
            need(False, "r_park_restarted")
        elif number == 157:
            expected = 1 if args[0] == 39 else 2 if args[0] == 21 else 0
            need(result == expected and info["error"] == 0, "prctl_result")
            if args[0] == 38:
                task["nnp_set"] = True
        task["entry"] = None
        task["entry_ip_sp"] = None

    def _exec(self, event, task, regs):
        need(task["entry"] is not None and task["execs"] == 0, "unexpected_exec_event")
        number, _args = task["entry"]
        role = task["role"]
        need((role == "L" and number == 322 and task["guard"])
             or (role == "T" and number == 59 and task["containment"]), "exec_role_or_syscall")
        need(struct.unpack("<Q", _unhex(event["raw"].get("event_message"), size=8))[0] == task["pid"],
             "exec_old_tid")
        need(_unhex(event["raw"].get("exe"), 262144) == self.payloads["native/bwrap" if role == "L" else "entry.elf"],
             "exec_image_bytes")
        args = (b"bubblewrap", b"--args", b"3") if role == "L" else (ENTRY_PATH, b"worker")
        env = (b"LC_ALL=C", b"TZ=UTC") if role == "L" else (b"LC_ALL=C", b"TZ=UTC", b"PWD=/empty")
        need(_unhex(event["raw"].get("cmdline")) == b"\0".join(args) + b"\0"
             and _unhex(event["raw"].get("environ")) == b"\0".join(env) + b"\0", "exec_observed_vectors")
        need(regs[16] > 0 and regs[19] > 0 and regs[18] & 0x100 == 0, "exec_registers")
        if role == "T":
            need(regs[16] == self.entry_address, "terminal_entry_rip")
            task["terminal_exec"] = True
        else:
            task["exec_exit_pending"] = True
        task["execs"] += 1
        task["entry"] = None

    def _wait(self, event):
        pid, wait_status = event["pid"], event["status"]
        if pid not in self.tasks:
            need(not self.cleanup and wait_status == EVENT_STOP and pid not in self.pending
                 and len(self.pending) < 2 and len(self.tasks) + len(self.pending) < 3,
                 "unknown_wait")
            observed, child_status = self._identity(pid, event["raw"], stopped=True, traced=True)
            parent = self.tasks.get(observed["ppid"])
            need(parent is not None and parent["role"] in ("L", "R") and parent["guard"]
                 and parent["entry"] is not None and parent["entry"][0] == 56
                 and parent["clone_child"] in (None, pid)
                 and (not parent["stopped"] or parent["clone_child"] == pid), "newborn_before_clone")
            need(int(child_status["NoNewPrivs"]) == 1 and int(child_status["Seccomp"]) == 2
                 and int(child_status["Seccomp_filters"]) == parent["filter_count"], "newborn_guard_inheritance")
            if parent["role"] == "R":
                self._check_ctid({"ctid": parent["ctid"]}, event)
            _unhex(event["raw"].get("regs"), size=216)
            self.pending[pid] = event
            return
        task = self.tasks[pid]
        if wait_status & 0x7F != 0x7F:
            need(self.cleanup and pid in self.signals and wait_status == 9, "unexpected_termination")
            need(not event["raw"] and not event["memory"], "terminal_wait_raw_shape")
            need(not task["termination"] or task["adoption_reap_pending"], "duplicate_terminal_wait")
            need(len(task["termination"]) < 2, "terminal_wait_count")
            task["termination"].append(wait_status)
            task["adoption_reap_pending"] = False
            task["stopped"] = False
            return
        need(not self.cleanup and not task["stopped"] and not task["termination"], "wait_stop_order")
        info, status = self._identity(pid, event["raw"], stopped=True, traced=True)
        regs = struct.unpack("<27Q", _unhex(event["raw"].get("regs"), size=216))
        task["stopped"], task["last_status"] = True, status
        if wait_status == EVENT_STOP:
            if task["role"] == "L":
                need(task["seized"] and task["interrupted"] and not task["interrupt_consumed"], "interrupt_stop_order")
                task["interrupt_consumed"] = True
            else:
                need(not task["newborn"], "duplicate_newborn_stop")
                task["newborn"] = True
                task["newborn_event"] = event
                self._join()
        elif wait_status == EVENT_FORK:
            need(task["role"] in ("L", "R") and task["entry"] is not None
                 and task["entry"][0] == 56 and task["clone_child"] is None
                 and self.birth_count == (0 if task["role"] == "L" else 1), "unexpected_birth")
            need(regs[15] == 56 and tuple(regs[index] for index in (14, 13, 12, 7, 9, 8)) == task["entry"][1],
                 "birth_register_binding")
            child_pid = struct.unpack("<Q", _unhex(event["raw"].get("event_message"), size=8))[0]
            _integer(child_pid, "birth_child_pid", 2, 2147483647)
            need(child_pid != self.observer_pid and child_pid != pid
                 and all(other["clone_child"] != child_pid for other in self.tasks.values()), "birth_child_reused")
            existing = self.tasks.get(child_pid)
            need(existing is None or existing["role"] is None, "birth_child_reused")
            task["clone_child"] = child_pid
            self.birth_count += 1
            self._join()
        elif wait_status == EVENT_EXEC:
            self._exec(event, task, regs)
        elif wait_status == SYSCALL_STOP:
            info = syscall_info(_unhex(event["raw"].get("syscall_info")))
            need(info["op"] in (1, 2) and regs[16] == info["ip"] and regs[19] == info["sp"], "syscall_register_location")
            if info["op"] == 1:
                need(regs[15] == info["number"] and tuple(regs[index] for index in (14, 13, 12, 7, 9, 8)) == info["args"],
                     "syscall_register_arguments")
                self._entry(event, task, info, status)
            else:
                need(regs[10] == info["result"] & U64, "syscall_register_result")
                self._exit(event, task, info, regs, status)
        else:
            need(False, "unexpected_wait_status")
        if wait_status != SYSCALL_STOP and "syscall_info" in event["raw"]:
            other = syscall_info(_unhex(event["raw"]["syscall_info"]))
            need(other["op"] == 0 and other["ip"] == regs[16] and other["sp"] == regs[19], "event_syscall_info")
        if task["guard"]:
            need(int(status["NoNewPrivs"]) == 1 and int(status["Seccomp"]) == 2
                 and int(status["Seccomp_filters"]) == task["filter_count"], "guard_state_changed")

    def _control_ready(self):
        if set(self.roles) != {"L", "R", "T"} or self.birth_count != 2 or self.release_count != 1 or self.pending:
            return False
        launcher, reaper, target = (self.tasks[self.roles[role]] for role in ("L", "R", "T"))
        return (all(task["stopped"] and task["joined"] and task["filter_successes"] == 1
                    for task in (launcher, reaper, target))
                and launcher["execs"] == 1 and launcher["clone_result"] is not None
                and reaper["clone_result"] is not None and reaper["r_park"]
                and target["terminal_exec"] and target["ctid_checked"])

    def _consume(self, event):
        op = event["op"]
        if op == "cleanup_begin":
            need(not self.cleanup and not self.drained, "duplicate_cleanup")
            self.task_control_complete = self._control_ready()
            self.cleanup, self.cleanup_time = True, event["t_ns"]
            if event["reason"] == "normal":
                need(event["t_ns"] - self.started <= LIMITS["observation_seconds"] * 1000000000,
                     "observation_deadline")
                need(self.first_failure is None and self.task_control_complete, "terminal_control_incomplete")
            elif self.first_failure is None:
                self._fail(event["seq"], "authored_abort")
            return
        if op == "failure":
            self._fail(event["seq"], event["code"], cleanup=self.cleanup)
            return
        need(not self.drained, "event_after_drained_wait")
        if self.cleanup:
            need(op in CLEANUP_OPS, "control_during_cleanup")
        else:
            need(self.first_failure is None, "observation_after_failure")
        if op in ("spawn", "acquire"):
            self._own(event)
        elif op == "seize":
            task = self._task(event["pid"])
            need(task["role"] == "L" and not task["seized"] and not task["stopped"], "seize_order")
            task["seized"] = True
        elif op == "interrupt":
            task = self._task(event["pid"])
            need(task["role"] == "L" and task["seized"] and not task["interrupted"]
                 and not task["stopped"], "interrupt_order")
            task["interrupted"] = True
        elif op == "release":
            task = self._task(event["pid"])
            need(task["role"] == "L" and task["interrupt_consumed"] and task["stopped"]
                 and self.release_count == 0, "barrier_release_order")
            self.release_count += 1
        elif op == "resume":
            need(self.can_resume(event["pid"], event["request"]), "resume_not_permitted")
            self.tasks[event["pid"]]["stopped"] = False
        elif op == "wait":
            self._wait(event)
        elif op == "adopt":
            need(self.cleanup, "adoption_before_cleanup")
            task = self._task(event["pid"])
            parent = self.tasks.get(task["parent"])
            need(parent is not None and parent["termination"] and task["termination"]
                 and not task["adopted"] and not task["hup"], "adoption_order")
            info = parse_stat(_unhex(event["raw"]["stat"]))
            status = parse_status(_unhex(event["raw"]["status"]))
            need(info["pid"] == task["pid"] and info["starttime"] == task["starttime"]
                 and info["ppid"] == self.observer_pid and info["threads"] == 1
                 and int(status["Pid"]) == task["pid"] and int(status["Tgid"]) == task["pid"]
                 and int(status["PPid"]) == self.observer_pid and int(status["Threads"]) == 1,
                 "adoption_identity")
            task["adopted"], task["adoption_reap_pending"] = True, True
        elif op == "pidfd_signal":
            need(self.cleanup, "signal_before_cleanup")
            task = self._task(event["pid"])
            expected = list(reversed(self.tasks))[len(self.signals):]
            need(expected and event["pid"] == expected[0] and event["pidfd"] == task["pidfd"], "cleanup_owned_signal_order")
            need(event["result"] == 0 and event["errno"] == 0, "cleanup_signal_failed")
            self.signals.append(event["pid"])
        elif op == "pidfd_poll":
            need(self.cleanup, "pidfd_poll_before_cleanup")
            task = self._task(event["pid"])
            need(event["pidfd"] == task["pidfd"] and event["pid"] in self.signals and not task["hup"], "pidfd_poll_identity")
            need(event["revents"] in (0, 1, 16, 17), "pidfd_poll_error")
            if event["revents"] & 16:
                need(task["termination"] and not task["adoption_reap_pending"], "pidfd_hup_without_termination")
                task["hup"] = True
        elif op == "wait_drained":
            need(self.cleanup and len(self.signals) == len(self.tasks) and not self.pending
                 and not self.unidentified_birth and self.observed_children <= set(self.tasks)
                 and all(task["termination"] and task["hup"] and not task["adoption_reap_pending"]
                         for task in self.tasks.values()), "drained_before_owned_removal")
            self.drained = True
        else:
            need(False, "unhandled_event")

    def consume(self, event):
        need(not self.finished, "consume_after_finish")
        index = self.seq
        self.seq += 1
        cleanup_context = self.cleanup
        try:
            # Initial creation also incurs cleanup before its executable,
            # identity, pidfd or event shape can be admitted.  Quarantine is
            # not ownership.  An invalid or already-owned PID is ambiguous;
            # an existing task's removal must not discharge another spawn.
            if type(event) is dict and event.get("op") == "spawn":
                pid = event.get("pid")
                if type(pid) is int and 2 <= pid <= 2147483647 and pid not in self.tasks:
                    self.observed_children.add(pid)
                else:
                    self.unidentified_birth = True
            # A rejected birth can still describe a created task.  Retain
            # its quarantine obligation before any semantic gate rejects the
            # event, so cleanup cannot silently forget an unacquired child.
            if (type(event) is dict and event.get("op") == "wait"
                    and type(event.get("status")) is int
                    and event["status"] in (EVENT_FORK, 0x0002057F, 0x0003057F)):
                raw = event.get("raw")
                message = raw.get("event_message") if type(raw) is dict else None
                if type(message) is str and re.fullmatch(r"[0-9a-f]{16}", message):
                    child = struct.unpack("<Q", bytes.fromhex(message))[0]
                    if 2 <= child <= 2147483647:
                        self.observed_children.add(child)
                    else:
                        self.unidentified_birth = True
                else:
                    self.unidentified_birth = True
            if (type(event) is dict and event.get("op") == "wait" and event.get("status") == EVENT_STOP
                    and type(event.get("pid")) is int and 2 <= event["pid"] <= 2147483647
                    and event["pid"] not in self.tasks):
                self.observed_children.add(event["pid"])
            validate_event_structure(event)
            need(event["seq"] == index, "event_sequence")
            if self.started is None:
                self.started = event["t_ns"]
            need(event["t_ns"] >= self.time, "time_reversed")
            self.time = event["t_ns"]
            self.encoded_bytes += len(canonical(event))
            need(self.encoded_bytes <= LIMITS["capture_bytes"] - LIMITS["request_bytes"], "capture_budget")
            if self.cleanup:
                need(event["t_ns"] - self.cleanup_time <= LIMITS["cleanup_seconds"] * 1000000000, "cleanup_deadline")
            elif event["op"] != "cleanup_begin":
                need(index < LIMITS["events"] - LIMITS["cleanup_event_reserve"], "observation_event_budget")
                need(event["t_ns"] - self.started <= LIMITS["observation_seconds"] * 1000000000, "observation_deadline")
            self._consume(event)
        except (EntryError, KeyError, IndexError, TypeError, UnicodeError, struct.error, OverflowError) as exc:
            failure = exc if isinstance(exc, EntryError) else EntryError("malformed_raw_event")
            self._fail(index, failure.code, cleanup=cleanup_context)
            raise failure from None

    def finish(self):
        self.finished = True
        if not self.cleanup:
            self.task_control_complete = self._control_ready()
        cleanup_complete = (self.cleanup and self.drained and not self.cleanup_failures
                            and len(self.signals) == len(self.tasks) and not self.pending
                            and not self.unidentified_birth and self.observed_children <= set(self.tasks)
                            and all(task["termination"] and task["hup"] for task in self.tasks.values()))
        if not cleanup_complete:
            if self.unidentified_birth or not self.observed_children <= set(self.tasks):
                self._fail(self.seq, "unaccounted_birth_identity", cleanup=True)
            self._fail(self.seq, "cleanup_incomplete", cleanup=True)
        if not self.task_control_complete and self.first_failure is None:
            self._fail(self.seq, "terminal_control_incomplete")
        roles = {}
        for role in ("L", "R", "T"):
            if role in self.roles:
                task = self.tasks[self.roles[role]]
                roles[role] = {"pid": task["pid"], "pidfd": task["pidfd"], "starttime": task["starttime"],
                    "parent_pid": task["parent"], "exec_count": task["execs"],
                    "filter_submissions": task["filter_submissions"], "filter_successes": task["filter_successes"],
                    "terminal_exec_stop": task["terminal_exec"], "r_wait4_park": task["r_park"],
                    "termination_wait_count": len(task["termination"]), "pidfd_hup": task["hup"]}
        return {"complete": self.task_control_complete and cleanup_complete and self.first_failure is None,
                "task_control_complete": self.task_control_complete,
                "cleanup_complete": bool(cleanup_complete), "observer_pid": self.observer_pid,
                "first_failure": self.first_failure, "cleanup_failures": list(self.cleanup_failures),
                "event_count": self.seq, "birth_count": self.birth_count, "release_count": self.release_count,
                "roles": roles, "boundary": dict(BOUNDARY)}


def analyze_events(events, *, request, payloads, observer_pid=None, stdout_bytes=b"", stderr_bytes=b""):
    need(type(events) in (list, tuple) and len(events) <= LIMITS["events"], "event_count")
    need(type(stdout_bytes) is bytes and type(stderr_bytes) is bytes, "output_type")
    if observer_pid is None:
        try:
            need(events and events[0]["op"] == "spawn", "observer_identity_missing")
            observer_pid = parse_stat(_unhex(events[0]["raw"]["stat"]))["ppid"]
        except (KeyError, TypeError, IndexError) as exc:
            raise EntryError("observer_identity_missing") from exc
    state = TraceState(request, payloads, observer_pid)
    if len(stdout_bytes) > LIMITS["stdout_bytes"] or len(stderr_bytes) > LIMITS["stderr_bytes"]:
        state._fail(0, "output_budget")
    for event in events:
        try:
            state.consume(event)
        except EntryError:
            pass
    return state.finish()


def verify_record(*, record_bytes, request_bytes, payloads, events_bytes, stdout_bytes=b"", stderr_bytes=b"",
                  expected_record_sha256=None, expected_request_sha256=None):
    need(type(record_bytes) is bytes and 0 < len(record_bytes) <= LIMITS["request_bytes"], "record_extent")
    if expected_record_sha256 is not None:
        need(type(expected_record_sha256) is str and _HASH.fullmatch(expected_record_sha256)
             and binding(record_bytes)["sha256"] == expected_record_sha256, "expected_record_digest")
    request = verify_request(request_bytes=request_bytes, payloads=payloads,
                             expected_request_sha256=expected_request_sha256)
    record = parse(record_bytes, LIMITS["request_bytes"])
    _keys(record, ("record_type", "profile", "execution_mode", "evidence_origin", "request", "events",
                   "stdout", "stderr", "observer_pid", "analysis", "boundary"), "record_shape")
    need(record["record_type"] == RECORD_TYPE and record["profile"] == PROFILE, "record_type")
    need(record["execution_mode"] == "scripted" and record["evidence_origin"] == "authored_scripted_control",
         "record_native_relabel")
    _same(record["boundary"], BOUNDARY, "record_boundary")
    validate_schema("capture", record)
    for name, raw in (("request", request_bytes), ("events", events_bytes), ("stdout", stdout_bytes), ("stderr", stderr_bytes)):
        _same(record[name], binding(raw), name + "_record_binding")
    need(sum(map(len, (record_bytes, events_bytes, stdout_bytes, stderr_bytes))) <= LIMITS["capture_bytes"], "capture_budget")
    fresh = analyze_events(parse(events_bytes, LIMITS["capture_bytes"]), request=request, payloads=payloads,
        observer_pid=record["observer_pid"], stdout_bytes=stdout_bytes, stderr_bytes=stderr_bytes)
    _same(record["analysis"], fresh, "record_summary_mismatch")
    _same(source_inventory(), request["source_inventory"], "sources_changed_during_replay")
    report = {"record_type": REPORT_TYPE, "profile": PROFILE, "record": binding(record_bytes),
            "request": binding(request_bytes), "events": binding(events_bytes),
            "analysis": fresh, "boundary": dict(BOUNDARY), "record_verified": True}
    validate_schema("verification", report)
    return report


def read_payloads(directory):
    """Read the exact closed 11-file packet without following path symlinks."""
    path = Path(directory).absolute()
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    native = None
    try:
        for part in path.parts[1:]:
            next_fd = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        before = os.fstat(fd)
        need(set(os.listdir(fd)) == {name for name in PAYLOAD_BINDINGS if "/" not in name} | {"native"}, "payload_directory_roster")
        native = os.open("native", flags, dir_fd=fd)
        native_before = os.fstat(native)
        need(set(os.listdir(native)) == {name.split("/")[1] for name in PAYLOAD_BINDINGS if name.startswith("native/")},
             "native_payload_roster")
        values = {name: build_check.read_file(path / name, size) for name, (size, _) in PAYLOAD_BINDINGS.items()}
        after = os.stat(path, follow_symlinks=False)
        native_after = os.stat("native", dir_fd=fd, follow_symlinks=False)
        need((before.st_dev, before.st_ino) == (after.st_dev, after.st_ino)
             and (native_before.st_dev, native_before.st_ino) == (native_after.st_dev, native_after.st_ino),
             "payload_directory_replaced")
        need(set(os.listdir(fd)) == {name for name in PAYLOAD_BINDINGS if "/" not in name} | {"native"}
             and set(os.listdir(native)) == {name.split("/")[1] for name in PAYLOAD_BINDINGS if name.startswith("native/")},
             "payload_directory_changed")
        return values
    finally:
        if native is not None:
            os.close(native)
        os.close(fd)


def read_output_file(path, maximum):
    """Read a bounded stdout/stderr file; an empty regular file is valid.

    The frozen build reader requires a nonempty input because its inputs are
    code and control files.  Output streams need the same path and identity
    guarantees with a zero-byte lower bound.  Reuse only its frozen path walk
    and identity tuple, without changing that reader's acceptance language.
    """
    _integer(maximum, "output_read_limit", 1, LIMITS["stdout_bytes"])
    path, parent, descriptors = build_check._parent(path)
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=parent)
        descriptors.append(fd)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "output_file_type_or_size")
        data = bytearray()
        while len(data) <= maximum:
            block = os.read(fd, min(65536, maximum + 1 - len(data)))
            if not block:
                break
            data.extend(block)
        need(len(data) == before.st_size
             and build_check._identity(os.fstat(fd)) == build_check._identity(before),
             "output_file_changed")
        _, fresh_parent, fresh = build_check._parent(path)
        try:
            current = os.stat(path.name, dir_fd=fresh_parent, follow_symlinks=False)
            need(build_check._identity(current) == build_check._identity(before), "output_path_changed")
        finally:
            for descriptor in reversed(fresh):
                os.close(descriptor)
        return bytes(data)
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("request", "payloads-dir", "record", "events", "stdout", "stderr",
                 "expected-record-sha256", "expected-request-sha256", "out"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    try:
        report = verify_record(
            record_bytes=build_check.read_file(args.record, LIMITS["request_bytes"]),
            expected_record_sha256=args.expected_record_sha256,
            request_bytes=build_check.read_file(args.request, LIMITS["request_bytes"]),
            expected_request_sha256=args.expected_request_sha256,
            payloads=read_payloads(args.payloads_dir),
            events_bytes=build_check.read_file(args.events, LIMITS["capture_bytes"]),
            stdout_bytes=read_output_file(args.stdout, LIMITS["stdout_bytes"]),
            stderr_bytes=read_output_file(args.stderr, LIMITS["stderr_bytes"]))
        build_check.write_new(args.out, canonical(report))
        print(canonical(report).decode("ascii"), end="")
        return 0 if report["analysis"]["complete"] else 1
    except (ValueError, OSError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
