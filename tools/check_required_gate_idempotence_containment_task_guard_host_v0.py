#!/usr/bin/env python3
"""Reconstruct a bounded, data-only host survey; never qualify or execute a host.

The expected digest selects original record bytes. Source equality and recorded
relationships do not authenticate the kernel, GitHub, compiler or interpreter.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "as_is_github_host_read_only_v0"
RECORD_TYPE = "required_gate_idempotence_containment_task_guard_host_survey_v0"
REPORT_TYPE = "required_gate_idempotence_containment_task_guard_host_verification_v0"
ACK = "OBSERVE_CONTAINMENT_TASK_GUARD_HOST_ONLY"
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_task_guard_host_survey_v0.yml"
WORKFLOW_NAME = "B2 containment task-guard host survey v0"
SCHEMA_PATH = "schemas/required_gate_idempotence_containment_task_guard_host_v0.schema.json"
SOURCE_PATHS = tuple(sorted((WORKFLOW, SCHEMA_PATH,
    "tools/observe_required_gate_idempotence_containment_task_guard_host_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_host_v0.py")))
RECORD_LIMIT = 1048576
BINARY_LIMIT = 67108864
SOURCE_LIMIT = 1048576
NAMESPACES = ("cgroup", "ipc", "mnt", "net", "pid", "pid_for_children",
              "time", "time_for_children", "user", "uts")
# Missing optional controls are observations, not an inferred permissive policy.
READ_SPECS = (
    ("status", "/proc/{pid}/status", 65536, True),
    ("children", "/proc/{pid}/task/{pid}/children", 65536, True),
    ("lsm_label", "/proc/{pid}/attr/current", 4096, True),
    ("cgroup", "/proc/{pid}/cgroup", 65536, False),
    ("boot_id", "/proc/sys/kernel/random/boot_id", 128, True),
    ("unprivileged_userns_clone", "/proc/sys/kernel/unprivileged_userns_clone", 128, False),
    ("max_user_namespaces", "/proc/sys/user/max_user_namespaces", 128, False),
    ("ptrace_scope", "/proc/sys/kernel/yama/ptrace_scope", 128, False),
    ("apparmor_userns", "/proc/sys/kernel/apparmor_restrict_unprivileged_userns", 128, False),
    ("apparmor_unconfined", "/proc/sys/kernel/apparmor_restrict_unprivileged_unconfined", 128, False),
    ("apparmor_enabled", "/sys/module/apparmor/parameters/enabled", 128, False),
    ("active_lsms", "/sys/kernel/security/lsm", 4096, False),
    ("os_release", "/etc/os-release", 65536, False),
)
CANDIDATES = {"python": ("/usr/bin/python3", "python.elf"),
              "compiler": ("/usr/bin/gcc", "compiler.elf")}
GITHUB_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REPOSITORY_ID",
    "GITHUB_EVENT_NAME", "GITHUB_REF", "GITHUB_SHA", "GITHUB_WORKFLOW_SHA",
    "GITHUB_WORKFLOW_REF", "GITHUB_WORKFLOW", "GITHUB_RUN_ID", "GITHUB_RUN_NUMBER",
    "GITHUB_RUN_ATTEMPT", "GITHUB_ACTOR", "GITHUB_TRIGGERING_ACTOR",
    "RUNNER_OS", "RUNNER_ARCH", "ImageOS", "ImageVersion")
BOUNDARY = {
    "namespace_birth_support": "unknown", "host_qualified": False,
    "native_execution_ready": False, "execution_authorized": False,
    "independently_accepted_toolchain": False, "compiler_invoked": False,
    "probe_executed": False, "native_qualification_performed": False,
    "physical_observation_authenticated": False, "github_identity_authenticated": False,
    "compiler_closure_verified": False, "observer_runtime_closure_verified": False,
    "b2_complete": False, "metric_pass": None, "authority_effect": "none",
}
OUTCOMES = ("read", "missing", "denied", "unreadable", "too_large", "changed", "not_regular")
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW
READ_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK


class SurveyError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def need(value, code):
    if not value:
        raise SurveyError(code)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def binding(raw):
    return {"size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def keys(value, names, code):
    need(type(value) is dict and set(value) == set(names), code)


def integer(value, minimum=0, maximum=2**63 - 1):
    return type(value) is int and minimum <= value <= maximum


def digest(value, length=64):
    return type(value) is str and re.fullmatch("[0-9a-f]{" + str(length) + "}", value) is not None


def absolute(value):
    return (type(value) is str and 1 < len(value) <= 4096 and value.startswith("/")
            and "\x00" not in value and os.path.normpath(value) == value
            and ".." not in Path(value).parts and "//" not in value)


def _pairs(pairs):
    result = {}
    for name, value in pairs:
        need(name not in result, "survey_duplicate_key")
        result[name] = value
    return result


def _noninteger(_value):
    raise SurveyError("survey_noninteger_number")


def parse(raw):
    need(type(raw) is bytes and 0 < len(raw) <= RECORD_LIMIT, "survey_record_extent")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                          parse_float=_noninteger, parse_constant=_noninteger)
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, SurveyError):
            raise
        raise SurveyError("survey_json") from None


def open_parent(path):
    value = os.fspath(path)
    need(absolute(value), "survey_absolute_normal_path")
    parts = Path(value).parts
    current = os.open("/", DIRECTORY_FLAGS)
    try:
        for part in parts[1:-1]:
            child = os.open(part, DIRECTORY_FLAGS, dir_fd=current)
            os.close(current)
            current = child
        return current, parts[-1]
    except BaseException:
        os.close(current)
        raise


def snapshot(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def read_fd(fd, maximum, *, private=False):
    before = os.fstat(fd)
    need(stat.S_ISREG(before.st_mode), "survey_not_regular")
    if private:
        need(before.st_nlink == 1 and not before.st_mode & 0o7000, "survey_file_identity")
    need(0 <= before.st_size <= maximum, "survey_too_large")
    chunks = bytearray()
    while len(chunks) <= maximum:
        block = os.read(fd, min(65536, maximum + 1 - len(chunks)))
        if not block:
            break
        chunks.extend(block)
        need(len(chunks) <= maximum, "survey_too_large")
    need(snapshot(before) == snapshot(os.fstat(fd)), "survey_read_changed")
    return bytes(chunks), before


def read_file(path, maximum, *, private=False):
    parent, name = open_parent(path)
    descriptor = None
    try:
        descriptor = os.open(name, READ_FLAGS, dir_fd=parent)
        raw, before = read_fd(descriptor, maximum, private=private)
        need(snapshot(before) == snapshot(os.stat(name, dir_fd=parent, follow_symlinks=False)),
             "survey_read_replaced")
        return raw
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent)


def directory_is_current(path, directory):
    parent, name = open_parent(path)
    try:
        current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        selected = os.fstat(directory)
        need(stat.S_ISDIR(current.st_mode) and (current.st_dev, current.st_ino) ==
             (selected.st_dev, selected.st_ino), "survey_directory_replaced")
    finally:
        os.close(parent)


def write_at(directory, name, raw):
    """Create only in the caller's pinned directory, never through its public path."""
    need(type(raw) is bytes and len(raw) <= BINARY_LIMIT, "survey_output_extent")
    need(type(name) is str and name not in ("", ".", "..") and "/" not in name
         and "\x00" not in name, "survey_output_leaf")
    descriptor = None
    try:
        descriptor = os.open(name, os.O_RDWR | os.O_CREAT | os.O_EXCL |
                             os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=directory)
        selected = os.fstat(descriptor)
        pending = memoryview(raw)
        while pending:
            count = os.write(descriptor, pending)
            need(count > 0, "survey_short_write")
            pending = pending[count:]
        os.fsync(descriptor)
        os.lseek(descriptor, 0, os.SEEK_SET)
        retained, _info = read_fd(descriptor, max(1, len(raw)), private=True)
        need(retained == raw, "survey_output_changed")
        public = os.stat(name, dir_fd=directory, follow_symlinks=False)
        need((public.st_dev, public.st_ino, public.st_nlink) ==
             (selected.st_dev, selected.st_ino, 1), "survey_output_replaced")
        os.fsync(directory)
    finally:
        if descriptor is not None:
            os.close(descriptor)


def write_new(path, raw):
    parent, name = open_parent(path)
    try:
        write_at(parent, name, raw)
        directory_is_current(str(Path(path).parent), parent)
    finally:
        os.close(parent)


def source_inventory(source_inputs=None):
    if source_inputs is None:
        source_inputs = {name: read_file(str(ROOT / name), SOURCE_LIMIT, private=True)
                         for name in SOURCE_PATHS}
    keys(source_inputs, SOURCE_PATHS, "survey_source_roster")
    result = []
    for name in SOURCE_PATHS:
        raw = source_inputs[name]
        need(type(raw) is bytes and 0 < len(raw) <= SOURCE_LIMIT, "survey_source_extent")
        result.append({"path": name, **binding(raw)})
    return result


def _readout(row, path, maximum):
    keys(row, ("path", "outcome", "errno", "hex"), "survey_readout_shape")
    need(row["path"] == path and row["outcome"] in OUTCOMES, "survey_readout_identity")
    if row["outcome"] != "read":
        need(row["hex"] is None and (row["errno"] is None or integer(row["errno"], 1, 4095)),
             "survey_readout_error")
        return None
    value = row["hex"]
    need(row["errno"] is None and type(value) is str and len(value) <= maximum * 2
         and len(value) % 2 == 0 and re.fullmatch("[0-9a-f]*", value) is not None,
         "survey_readout_bytes")
    return bytes.fromhex(value)


def _context(value):
    keys(value, ("platform", "uname", "byteorder", "pointer_bytes", "page_size",
                 "python_version", "pid", "uid", "euid", "gid", "egid",
                 "sigchld_default", "fds_valid", "threads", "current_python_path",
                 "current_python_binding"), "survey_context_shape")
    keys(value["uname"], ("sysname", "release", "version", "machine"), "survey_uname")
    for text in (value["platform"], value["byteorder"], *value["uname"].values()):
        need(type(text) is str and 0 < len(text) <= 4096 and "\x00" not in text,
             "survey_context_text")
    for key in ("pid", "pointer_bytes", "page_size"):
        need(integer(value[key], 1), "survey_context_integer")
    for key in ("uid", "euid", "gid", "egid"):
        need(integer(value[key]), "survey_context_ids")
    need(type(value["python_version"]) is list and len(value["python_version"]) == 3
         and all(integer(part, 0, 65535) for part in value["python_version"]), "survey_python_version")
    need(type(value["sigchld_default"]) is bool and type(value["fds_valid"]) is list
         and len(value["fds_valid"]) == 3 and all(type(x) is bool for x in value["fds_valid"]),
         "survey_observer_state")
    threads = value["threads"]
    need(threads is None or (type(threads) is list and 0 <= len(threads) <= 65536
         and all(integer(x, 1) for x in threads) and threads == sorted(set(threads))),
         "survey_thread_shape")
    need(value["current_python_path"] is None or absolute(value["current_python_path"]),
         "survey_current_python_path")
    selected = value["current_python_binding"]
    if selected is not None:
        keys(selected, ("size_bytes", "sha256"), "survey_current_python_binding")
        need(integer(selected["size_bytes"], 1, BINARY_LIMIT) and digest(selected["sha256"]),
             "survey_current_python_binding")


def _status(raw):
    try:
        rows = {}
        for line in raw.decode("ascii").splitlines():
            name, sep, value = line.partition(":")
            need(sep and name not in rows, "survey_status_format")
            rows[name] = value.strip()
        return rows
    except UnicodeError:
        raise SurveyError("survey_status_encoding") from None


def _readonly_preconditions(context, raw, candidates):
    required = ("status", "children", "boot_id", "lsm_label")
    if any(raw[name] is None for name in required) or candidates["python"]["outcome"] != "read":
        return None
    rows = _status(raw["status"])
    try:
        uid, gid = [int(x) for x in rows["Uid"].split()], [int(x) for x in rows["Gid"].split()]
        need(len(uid) == len(gid) == 4, "survey_status_ids")
        need((uid[0], uid[1], gid[0], gid[1], int(rows["Pid"])) ==
             (context["uid"], context["euid"], context["gid"], context["egid"], context["pid"]),
             "survey_status_context_mismatch")
        caps_zero = all(int(rows[name], 16) == 0 for name in ("CapEff", "CapPrm", "CapInh"))
        children = raw["children"].decode("ascii").split()
        need(all(re.fullmatch("[1-9][0-9]*", x) for x in children), "survey_children")
        boot = raw["boot_id"].decode("ascii").strip()
        need(re.fullmatch("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", boot) is not None,
             "survey_boot_id")
        return (context["platform"] == "linux" and context["uname"]["sysname"] == "Linux"
            and context["uname"]["machine"] == "x86_64" and context["byteorder"] == "little"
            and context["pointer_bytes"] == 8 and context["page_size"] == 4096
            and context["uid"] == context["euid"] > 0
            and context["gid"] == context["egid"] > 0 and caps_zero
            and context["sigchld_default"] and all(context["fds_valid"])
            and context["threads"] == [context["pid"]] and int(rows["Threads"]) == 1
            and not children and context["current_python_binding"] == candidates["python"]["binding"]
            and context["current_python_path"] == candidates["python"]["canonical_path"])
    except (KeyError, ValueError, UnicodeError):
        raise SurveyError("survey_status_preconditions") from None


def _github(value, source_commit):
    keys(value, GITHUB_FIELDS, "survey_github_shape")
    need(all(type(x) is str and len(x) <= 4096 and "\x00" not in x for x in value.values()),
         "survey_github_text")
    expected = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": "HKati/pulse-release-gates-0.1",
        "GITHUB_REPOSITORY_ID": "1061766508", "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": source_commit,
        "GITHUB_WORKFLOW_SHA": source_commit, "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_WORKFLOW_REF": "HKati/pulse-release-gates-0.1/" + WORKFLOW + "@refs/heads/main",
        "GITHUB_WORKFLOW": WORKFLOW_NAME, "GITHUB_ACTOR": "HKati", "GITHUB_TRIGGERING_ACTOR": "HKati",
        "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64", "ImageOS": "ubuntu24"}
    return (all(value[name] == selected for name, selected in expected.items())
            and all(re.fullmatch("[1-9][0-9]*", value[name]) is not None
                    for name in ("GITHUB_RUN_ID", "GITHUB_RUN_NUMBER"))
            and bool(value["ImageVersion"]))


def verify_record(record_bytes, binary_inputs, *, expected_record_sha256,
                  expected_source_commit, source_inputs=None):
    need(digest(expected_record_sha256) and digest(expected_source_commit, 40), "survey_expected_binding")
    need(binding(record_bytes)["sha256"] == expected_record_sha256, "survey_record_digest")
    value = parse(record_bytes)
    keys(value, ("record_type", "profile", "evidence_origin", "source_commit", "acknowledgement",
                 "context", "github", "readouts", "namespaces", "candidates", "sources", "boundary"),
         "survey_record_shape")
    need(value["record_type"] == RECORD_TYPE and value["profile"] == PROFILE
         and value["evidence_origin"] in ("recorded_read_only_host", "scripted")
         and value["source_commit"] == expected_source_commit and value["acknowledgement"] == ACK,
         "survey_record_identity")
    need(canonical(value["boundary"]) == canonical(BOUNDARY), "survey_boundary")
    need(canonical(value["sources"]) == canonical(source_inventory(source_inputs)), "survey_source_binding")
    context = value["context"]
    _context(context)
    keys(value["readouts"], [x[0] for x in READ_SPECS], "survey_readout_roster")
    raw = {name: _readout(value["readouts"][name], path.format(pid=context["pid"]), limit)
           for name, path, limit, _required in READ_SPECS}
    missing = [name for name, _path, _limit, required in READ_SPECS if required and raw[name] is None]
    keys(value["namespaces"], NAMESPACES, "survey_namespace_roster")
    for name, row in value["namespaces"].items():
        keys(row, ("outcome", "value", "errno"), "survey_namespace_shape")
        need(row["outcome"] in ("read", "missing", "denied", "unreadable"), "survey_namespace_outcome")
        if row["outcome"] == "read":
            prefix = {"pid_for_children": "pid", "time_for_children": "time"}.get(name, name)
            need(row["errno"] is None and type(row["value"]) is str
                 and re.fullmatch(prefix + r":\[[1-9][0-9]*\]", row["value"]) is not None,
                 "survey_namespace_identity")
        else:
            need(row["value"] is None and (row["errno"] is None or integer(row["errno"], 1, 4095)),
                 "survey_namespace_error")
            if name not in ("time", "time_for_children"):
                missing.append("namespace:" + name)
    keys(value["candidates"], CANDIDATES, "survey_candidate_roster")
    need(type(binary_inputs) is dict, "survey_binary_inputs")
    expected_members = set()
    candidate_elf = {}
    for name, (requested, filename) in CANDIDATES.items():
        row = value["candidates"][name]
        keys(row, ("requested_path", "canonical_path", "outcome", "errno", "file", "binding", "stat"),
             "survey_candidate_shape")
        need(row["requested_path"] == requested and row["file"] == filename
             and row["outcome"] in OUTCOMES, "survey_candidate_identity")
        need(row["canonical_path"] is None or absolute(row["canonical_path"]), "survey_candidate_path")
        if row["outcome"] != "read":
            need(row["binding"] is None and row["stat"] is None
                 and (row["errno"] is None or integer(row["errno"], 1, 4095)), "survey_candidate_error")
            missing.append("candidate:" + name)
            candidate_elf[name] = None
            continue
        need(row["errno"] is None and row["canonical_path"] is not None, "survey_candidate_read")
        expected_members.add(filename)
        data = binary_inputs.get(filename)
        need(type(data) is bytes and 0 < len(data) <= BINARY_LIMIT, "survey_candidate_extent")
        need(canonical(row["binding"]) == canonical(binding(data)), "survey_candidate_digest")
        keys(row["stat"], ("mode", "uid", "gid", "nlink"), "survey_candidate_stat")
        need(all(integer(x) for x in row["stat"].values()) and row["stat"]["nlink"] > 0
             and stat.S_ISREG(row["stat"]["mode"]), "survey_candidate_stat")
        candidate_elf[name] = (len(data) >= 64 and data[:7] == b"\x7fELF\x02\x01\x01"
            and data[18:20] == b"\x3e\x00" and row["stat"]["nlink"] == 1
            and bool(row["stat"]["mode"] & 0o111) and not row["stat"]["mode"] & 0o6000)
    need(set(binary_inputs) == expected_members, "survey_bundle_members")
    github_consistent = _github(value["github"], expected_source_commit)
    if not github_consistent:
        missing.append("github_context")
    if context["current_python_binding"] is None or context["current_python_path"] is None:
        missing.append("current_python")
    if context["threads"] is None:
        missing.append("thread_inventory")
    complete = not missing
    scripted = value["evidence_origin"] == "scripted"
    status = (("accepted_scripted_host_survey" if scripted else "accepted_recorded_host_survey")
              if complete else ("preserved_incomplete_scripted_host_survey" if scripted
                                else "preserved_incomplete_host_survey"))
    return {"record_type": REPORT_TYPE, "profile": PROFILE, "status": status,
        "evidence_origin": value["evidence_origin"], "source_commit": expected_source_commit,
        "record": binding(record_bytes), "survey_record_verified": True,
        "source_bindings_verified": True, "read_only_observation_complete": complete,
        "recorded_github_context_consistent": github_consistent,
        "missing_required_observations": sorted(missing),
        "recorded_read_only_preconditions_satisfied": _readonly_preconditions(context, raw, value["candidates"]),
        "candidate_elf_x86_64": candidate_elf, **BOUNDARY}


def verify_bundle(bundle, **arguments):
    parent, name = open_parent(bundle)
    directory = None
    try:
        directory = os.open(name, DIRECTORY_FLAGS, dir_fd=parent)
        selected = os.fstat(directory)
        members = set(os.listdir(directory))
        need("host-survey.json" in members and members <= {"host-survey.json", "python.elf", "compiler.elf"},
             "survey_bundle_members")
        raw_files, observed_files = {}, {}
        for leaf in sorted(members):
            descriptor = os.open(leaf, READ_FLAGS, dir_fd=directory)
            try:
                raw, before = read_fd(descriptor, RECORD_LIMIT if leaf == "host-survey.json" else BINARY_LIMIT,
                                      private=True)
                need(snapshot(before) == snapshot(os.stat(leaf, dir_fd=directory, follow_symlinks=False)),
                     "survey_bundle_replaced")
                raw_files[leaf] = raw
                observed_files[leaf] = snapshot(before)
            finally:
                os.close(descriptor)
        record = raw_files.pop("host-survey.json")
        report = verify_record(record, raw_files, **arguments)
        need(set(os.listdir(directory)) == members, "survey_bundle_changed")
        for leaf, observed in observed_files.items():
            need(snapshot(os.stat(leaf, dir_fd=directory, follow_symlinks=False)) == observed,
                 "survey_bundle_changed")
        current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        need((current.st_dev, current.st_ino) == (selected.st_dev, selected.st_ino), "survey_bundle_replaced")
        directory_is_current(bundle, directory)
        return report
    finally:
        if directory is not None:
            os.close(directory)
        os.close(parent)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--expected-record-sha256", required=True)
    parser.add_argument("--expected-source-commit", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        # Reports belong outside the original flat bundle.
        need(absolute(args.out) and absolute(args.bundle)
             and Path(args.bundle) not in Path(args.out).parents, "survey_report_outside_bundle")
        report = verify_bundle(args.bundle, expected_record_sha256=args.expected_record_sha256,
                               expected_source_commit=args.expected_source_commit)
        write_new(args.out, canonical(report))
        return 0 if report["read_only_observation_complete"] else 1
    except (SurveyError, OSError, ValueError, RecursionError) as exc:
        code = exc.code if isinstance(exc, SurveyError) else "survey_verification_failed"
        print(code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
