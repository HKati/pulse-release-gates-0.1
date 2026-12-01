#!/usr/bin/env python3
"""Prepare a selected compile-only host and check retained build files as data.

This helper never invokes a compiler, probe, subprocess, namespace operation or
native qualifier. A fixed authored profile requires an external dispatch digest.
It records fresh host identities; the historical survey is a review basis only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_task_guard_host_v0 as host
import observe_required_gate_idempotence_containment_task_guard_host_v0 as observer

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml"
WORKFLOW_NAME = "B2 containment task-probe compile-only build v0"
PROFILE_PATH = "docs/compute/required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v2.json"
PROFILE_SHA256 = "0df51e9214ae2d46cc31f11478bdf31873321ebea6d502f9d567794a51e67ae7"
PROFILE_RECORD_TYPE = "required_gate_idempotence_containment_task_probe_build_host_profile_v2"
PROFILE_ID = "ubuntu24_20261122_23_1_compile_only_v2"
# This is a fixed authored observation rule, not a kernel ABI range or a
# namespace-capacity claim. The original v0 profile retains its literal value
# and must be replayed through its pinned original source.
CURRENT_RUN_READOUTS = {
    "max_user_namespaces": {
        "required": True,
        "format": "canonical_positive_decimal_ascii_lf",
        "minimum": 1,
        "maximum": 2147483647,
        "comparison": "exact_between_preparation_and_endpoint",
        "scope": "compile_only_observation_not_namespace_capacity",
    },
}
# Only these complete observed tuples are authored alternatives. Their fields
# cannot be mixed, and one run must retain its exact tuple at both endpoints.
# This compile-only selection makes no claim of kernel or native equivalence.
CONTEXT_CHOICES = {
    "uname": {
        "required": True,
        "comparison": "exact_between_preparation_and_endpoint",
        "allowed": [
            {"sysname": "Linux", "release": "7.0.0-1020-azure",
             "version": "#21~24.04.2-Ubuntu SMP PREEMPT Tue Nov 10 01:36:36 UTC 2026",
             "machine": "x86_64"},
            {"sysname": "Linux", "release": "7.0.0-1018-aws",
             "version": "#19~24.04.1-Ubuntu SMP PREEMPT Thu Nov 12 17:17:32 UTC 2026",
             "machine": "x86_64"},
        ],
        "scope": "compile_only_observation_not_kernel_equivalence",
    },
}
HELPER_PATH = "tools/prepare_required_gate_idempotence_containment_task_probe_build_host_v0.py"
ACK = "BUILD_CONTAINMENT_TASK_PROBE_ONLY"
RECORD_TYPE = "required_gate_idempotence_containment_task_probe_build_host_v0"
REPORT_TYPE = "required_gate_idempotence_containment_task_probe_build_host_report_v0"
CORE_PATHS = (
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json",
    "docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json",
    "docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json",
    "docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json",
    "schemas/required_gate_idempotence_containment_task_guard_qualification_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_selection_v0.schema.json",
    "schemas/required_gate_idempotence_containment_task_guard_v0.schema.json",
    "tools/build_required_gate_idempotence_containment_task_probe_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_qualification_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py",
    "tools/check_required_gate_idempotence_containment_task_guard_v0.py",
    "tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py",
    "tools/qualify_required_gate_idempotence_containment_task_guard_v0.py",
    "tools/required_gate_idempotence_containment_startup_v0.c",
    "tools/required_gate_idempotence_containment_task_guard_v0.py",
    "tools/required_gate_idempotence_containment_task_probe_v0.c",
)
SOURCE_PATHS = tuple(sorted((*CORE_PATHS, WORKFLOW, PROFILE_PATH, HELPER_PATH,
    "tools/check_required_gate_idempotence_containment_task_guard_host_v0.py",
    "tools/observe_required_gate_idempotence_containment_task_guard_host_v0.py")))
BUILD_MEMBERS = ("policy.json", "build.json", "build-1/probe.c", "build-1/probe.elf",
                 "build-2/probe.c", "build-2/probe.elf")


def need(condition, code):
    host.need(condition, "build_host_" + code)


def same(left, right, code):
    need(host.canonical(left) == host.canonical(right), code)


def parse(raw, maximum=1048576):
    need(type(raw) is bytes and 0 < len(raw) <= maximum, "json_extent")
    try:
        value = json.loads(raw.decode("ascii"), object_pairs_hook=host._pairs,
                           parse_float=host._noninteger, parse_constant=host._noninteger)
        need(type(value) is dict and host.canonical(value) == raw, "canonical_json")
        return value
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise host.SurveyError("build_host_json") from None


def profile_bytes(accepted, raw=None):
    need(accepted == PROFILE_SHA256, "external_profile_selection")
    actual = host.read_file(str(ROOT / PROFILE_PATH), 65536, private=True) if raw is None else raw
    need(host.binding(actual)["sha256"] == accepted, "profile_digest")
    value = parse(actual, 65536)
    need(value["record_type"] == PROFILE_RECORD_TYPE and value["profile_id"] == PROFILE_ID
         and value["build_policy"]["acknowledgement"] == ACK
         and value["carrier"]["workflow_path"] == WORKFLOW
         and value["carrier"]["workflow_name"] == WORKFLOW_NAME, "profile_semantics")
    same(value["current_run_readouts"], CURRENT_RUN_READOUTS, "current_run_readout_rules")
    need(set(CURRENT_RUN_READOUTS).isdisjoint(value["raw_equals"]), "conflicting_readout_rules")
    same(value.get("context_choices"), CONTEXT_CHOICES, "context_choice_rules")
    need(set(CONTEXT_CHOICES).isdisjoint(value["context"]), "conflicting_context_rules")
    return actual, value


def inventory(inputs=None):
    values = ({name: host.read_file(str(ROOT / name), 1048576, private=True)
               for name in SOURCE_PATHS} if inputs is None else inputs)
    host.keys(values, SOURCE_PATHS, "build_host_source_roster")
    result = []
    for name in SOURCE_PATHS:
        raw = values[name]
        need(type(raw) is bytes and 0 < len(raw) <= 1048576, "source_extent")
        result.append({"path": name, **host.binding(raw)})
    return result


class NativeReader(observer.NativeReader):
    def dependencies(self):
        result = {}
        for name in ("jsonschema", "referencing"):
            try:
                spec = importlib.util.find_spec(name)
                origin = None if spec is None else spec.origin
                available = spec is not None and type(origin) is str and bool(origin)
            except (ImportError, AttributeError, ValueError):
                origin, available = None, False
            result[name] = {"location_available": available,
                            "origin": origin if available else None}
        return result


def validate_host(raw, binaries, *, expected_record_sha256, expected_source_commit,
                  accepted_profile_sha256, selected_profile=None, source_inputs=None):
    pbytes, profile = profile_bytes(accepted_profile_sha256, selected_profile)
    need(host.digest(expected_source_commit, 40) and host.digest(expected_record_sha256)
         and host.binding(raw)["sha256"] == expected_record_sha256, "record_binding")
    value = parse(raw)
    host.keys(value, ("record_type", "evidence_origin", "source_commit", "acknowledgement",
        "profile", "context", "github", "readouts", "namespaces", "candidates", "dependencies",
        "sources", "boundary"), "build_host_record_shape")
    need(value["record_type"] == RECORD_TYPE and value["source_commit"] == expected_source_commit
         and value["acknowledgement"] == ACK
         and value["evidence_origin"] in ("recorded_read_only_build_host", "scripted"),
         "record_identity")
    same(value["profile"], host.binding(pbytes), "profile_binding")
    same(value["boundary"], profile["boundary"], "boundary")
    same(value["sources"], inventory(source_inputs), "source_bindings")
    context = value["context"]
    host._context(context)
    host.keys(value["readouts"], [x[0] for x in host.READ_SPECS], "build_host_readout_roster")
    readouts = {name: host._readout(value["readouts"][name], path.format(pid=context["pid"]), limit)
                for name, path, limit, _required in host.READ_SPECS}
    mismatches = []
    for name, expected in profile["context"].items():
        if host.canonical(context[name]) != host.canonical(expected):
            mismatches.append("context:" + name)
    for name, rule in CONTEXT_CHOICES.items():
        if not any(host.canonical(context[name]) == host.canonical(allowed)
                   for allowed in rule["allowed"]):
            mismatches.append("context:" + name)
    if context["python_version"] != profile["python"]["version"]:
        mismatches.append("python_version")
    if context["threads"] != [context["pid"]]:
        mismatches.append("thread_inventory")
    if readouts["children"] != b"":
        mismatches.append("children")
    boot = readouts["boot_id"]
    if boot is None or re.fullmatch(rb"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\n", boot) is None:
        mismatches.append("boot_id")
    status = {} if readouts["status"] is None else host._status(readouts["status"])
    for name, expected in profile["status_fields"].items():
        if status.get(name) != expected:
            mismatches.append("status:" + name)
    for key, field in (("uid", "Uid"), ("gid", "Gid")):
        if status.get(field, "").split() != [str(context[key])] * 4:
            mismatches.append("status:" + field)
    if status.get("Pid") != str(context["pid"]) or status.get("Threads") != "1":
        mismatches.append("status_process")
    for name, expected in profile["raw_equals"].items():
        if readouts[name] != expected.encode("ascii"):
            mismatches.append("readout:" + name)
    quota = readouts["max_user_namespaces"]
    quota_rule = CURRENT_RUN_READOUTS["max_user_namespaces"]
    if (quota is None or re.fullmatch(rb"[1-9][0-9]{0,9}\n", quota) is None
            or not quota_rule["minimum"] <= int(quota[:-1]) <= quota_rule["maximum"]):
        mismatches.append("readout:max_user_namespaces")
    host.keys(value["namespaces"], host.NAMESPACES, "build_host_namespace_roster")
    for name, row in value["namespaces"].items():
        host.keys(row, ("outcome", "value", "errno"), "build_host_namespace_shape")
        prefix = {"pid_for_children": "pid", "time_for_children": "time"}.get(name, name)
        if (row["outcome"] != "read" or row["errno"] is not None
                or type(row["value"]) is not str
                or re.fullmatch(prefix + r":\[[1-9][0-9]*\]", row["value"]) is None):
            mismatches.append("namespace:" + name)
    host.keys(value["candidates"], host.CANDIDATES, "build_host_candidate_roster")
    members = set()
    for name, (requested, filename) in host.CANDIDATES.items():
        row = value["candidates"][name]
        host.keys(row, ("requested_path", "canonical_path", "outcome", "errno", "file", "binding", "stat"),
                  "build_host_candidate_shape")
        need(row["requested_path"] == requested and row["file"] == filename
             and row["outcome"] in host.OUTCOMES, "candidate_identity")
        if row["outcome"] != "read":
            need(row["binding"] is None and row["stat"] is None
                 and (row["errno"] is None or host.integer(row["errno"], 1, 4095)), "candidate_failure")
            mismatches.append("candidate:" + name)
            continue
        members.add(filename)
        need(filename in binaries and type(binaries[filename]) is bytes
             and 0 < len(binaries[filename]) <= host.BINARY_LIMIT, "candidate_extent")
        same(row["binding"], host.binding(binaries[filename]), "candidate_bytes")
        host.keys(row["stat"], ("mode", "uid", "gid", "nlink"), "build_host_candidate_stat")
        need(all(host.integer(x) for x in row["stat"].values()), "candidate_stat_types")
        selected = profile[name]
        if (row["canonical_path"] != selected["canonical_path"] or row["errno"] is not None
                or row["binding"] != {"size_bytes": selected["size_bytes"], "sha256": selected["sha256"]}
                or host.canonical(row["stat"]) != host.canonical(profile["tool_stat"])):
            mismatches.append("candidate:" + name)
    need(set(binaries) == members, "candidate_members")
    python = profile["python"]
    if (context["current_python_path"] != python["canonical_path"]
            or context["current_python_binding"] != {"size_bytes": python["size_bytes"], "sha256": python["sha256"]}):
        mismatches.append("current_python")
    github = value["github"]
    host.keys(github, host.GITHUB_FIELDS, "build_host_github_shape")
    need(all(type(x) is str and len(x) <= 4096 and "\x00" not in x for x in github.values()),
         "github_text")
    carrier = profile["carrier"]
    expected = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": carrier["repository"],
        "GITHUB_REPOSITORY_ID": carrier["repository_id"], "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REF": carrier["ref"], "GITHUB_SHA": expected_source_commit,
        "GITHUB_WORKFLOW_SHA": expected_source_commit, "GITHUB_RUN_ATTEMPT": carrier["run_attempt"],
        "GITHUB_WORKFLOW_REF": carrier["repository"] + "/" + WORKFLOW + "@" + carrier["ref"],
        "GITHUB_WORKFLOW": WORKFLOW_NAME, "GITHUB_ACTOR": carrier["actor"],
        "GITHUB_TRIGGERING_ACTOR": carrier["actor"], "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64",
        "ImageOS": carrier["image_os"], "ImageVersion": carrier["image_version"]}
    for name, selected in expected.items():
        if github[name] != selected:
            mismatches.append("github:" + name)
    for name in ("GITHUB_RUN_ID", "GITHUB_RUN_NUMBER"):
        if re.fullmatch("[1-9][0-9]*", github[name]) is None:
            mismatches.append("github:" + name)
    host.keys(value["dependencies"], ("jsonschema", "referencing"), "build_host_dependency_roster")
    for name, row in value["dependencies"].items():
        host.keys(row, ("location_available", "origin"), "build_host_dependency_shape")
        need(type(row["location_available"]) is bool and
             (row["origin"] is None if not row["location_available"] else
              type(row["origin"]) is str and 0 < len(row["origin"]) <= 4096 and "\x00" not in row["origin"]),
             "dependency_shape")
        if name in profile["dependencies"]["required_module_locations"] and not row["location_available"]:
            mismatches.append("dependency:" + name)
    matched = not mismatches
    recorded = value["evidence_origin"] == "recorded_read_only_build_host"
    return {"record_type": REPORT_TYPE,
        "status": ("matched_recorded_compile_only_host_profile" if recorded else
                   "matched_scripted_compile_only_host_profile") if matched else "preserved_nonmatching_compile_only_host",
        "record": host.binding(raw), "profile": host.binding(pbytes), "source_commit": expected_source_commit,
        "evidence_origin": value["evidence_origin"], "profile_matched": matched,
        "mismatches": sorted(set(mismatches)), "dependency_location_discovery_only": True,
        "sources": value["sources"], **profile["boundary"]}


def _read_at(directory, name, maximum):
    descriptor = os.open(name, host.READ_FLAGS, dir_fd=directory)
    try:
        raw, before = host.read_fd(descriptor, maximum, private=True)
        observed = host.snapshot(before)
        need(host.snapshot(os.stat(name, dir_fd=directory, follow_symlinks=False)) == observed,
             "input_replaced")
        return raw, observed
    finally:
        os.close(descriptor)


def read_host(directory, *, expected_record_sha256, expected_source_commit,
              accepted_profile_sha256, source_inputs=None):
    parent, leaf = host.open_parent(directory)
    fd = None
    try:
        fd = os.open(leaf, host.DIRECTORY_FLAGS, dir_fd=parent)
        members = set(os.listdir(fd))
        need({"host.json", "profile.json"} <= members
             and members <= {"host.json", "profile.json", "python.elf", "compiler.elf"}, "host_members")
        raw, observed = {}, {}
        for name in sorted(members):
            raw[name], observed[name] = _read_at(fd, name,
                host.BINARY_LIMIT if name.endswith(".elf") else 1048576)
        report = validate_host(raw["host.json"], {k: v for k, v in raw.items() if k.endswith(".elf")},
            expected_record_sha256=expected_record_sha256, expected_source_commit=expected_source_commit,
            accepted_profile_sha256=accepted_profile_sha256, selected_profile=raw["profile.json"],
            source_inputs=source_inputs)
        need(set(os.listdir(fd)) == members, "host_members_changed")
        for name, initial in raw.items():
            after, identity = _read_at(fd, name, max(1, len(initial)))
            need(after == initial and identity == observed[name], "host_member_changed")
        host.directory_is_current(directory, fd)
        return parse(raw["host.json"]), report
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def prepare(*, expected_source_commit, accepted_profile_sha256, acknowledgement, out_dir,
            reader=None, selected_profile=None, source_inputs=None):
    need(acknowledgement == ACK and host.digest(expected_source_commit, 40), "acknowledgement_or_source")
    need(reader is not None or (source_inputs is None and selected_profile is None), "scripted_inputs_require_reader")
    pbytes, profile = profile_bytes(accepted_profile_sha256, selected_profile)
    need(host.absolute(out_dir) and Path(out_dir) != ROOT and ROOT not in Path(out_dir).parents,
         "output_outside_checkout")
    sources = inventory(source_inputs)
    parent, leaf = host.open_parent(out_dir)
    fd = None
    try:
        os.mkdir(leaf, 0o700, dir_fd=parent)
        fd = os.open(leaf, host.DIRECTORY_FLAGS, dir_fd=parent)
        host.directory_is_current(out_dir, fd)
        host.write_at(fd, "profile.json", pbytes)
        actual = NativeReader() if reader is None else reader
        context = actual.context()
        readouts = {n: actual.readout(n, path.format(pid=context["pid"]), limit)
                    for n, path, limit, _required in host.READ_SPECS}
        candidates, binaries = {}, {}
        for name, (_requested, filename) in host.CANDIDATES.items():
            row, raw = actual.candidate(name)
            candidates[name] = row
            if raw is not None:
                binaries[filename] = raw
        value = {"record_type": RECORD_TYPE, "source_commit": expected_source_commit,
            "evidence_origin": "recorded_read_only_build_host" if reader is None else "scripted",
            "acknowledgement": acknowledgement, "profile": host.binding(pbytes), "sources": sources,
            "context": context, "readouts": readouts, "namespaces": actual.namespaces(),
            "github": actual.github(), "candidates": candidates, "dependencies": actual.dependencies(),
            "boundary": profile["boundary"]}
        record = host.canonical(value)
        need(0 < len(record) <= 1048576, "record_extent")
        for name, raw in (*binaries.items(), ("host.json", record)):
            host.directory_is_current(out_dir, fd)
            host.write_at(fd, name, raw)
        host.directory_is_current(out_dir, fd)
        same(inventory(source_inputs), sources, "sources_changed")
        _value, report = read_host(out_dir, expected_record_sha256=host.binding(record)["sha256"],
            expected_source_commit=expected_source_commit, accepted_profile_sha256=accepted_profile_sha256,
            source_inputs=source_inputs)
        os.fsync(fd)
        return report
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def _hex(value, limit):
    need(type(value) is str and 0 < len(value) <= limit * 2 and len(value) % 2 == 0
         and re.fullmatch("[0-9a-f]+", value) is not None, "build_hex")
    return bytes.fromhex(value)


def finish(*, host_dir, expected_host_record_sha256, expected_source_commit,
           accepted_profile_sha256, build_dir, expected_build_record_sha256,
           report_1, report_2, build_exit_code, check_1_exit_code, check_2_exit_code,
           endpoint_out_dir, endpoint_out_report,
           reader=None, source_inputs=None):
    need(all(type(x) is int and x == 0 for x in
             (build_exit_code, check_1_exit_code, check_2_exit_code)), "nonzero_outer_exit")
    need(reader is not None or source_inputs is None, "scripted_inputs_require_reader")
    original, preparation = read_host(host_dir, expected_record_sha256=expected_host_record_sha256,
        expected_source_commit=expected_source_commit, accepted_profile_sha256=accepted_profile_sha256,
        source_inputs=source_inputs)
    need(preparation["profile_matched"], "host_profile_not_matched")
    need(reader is not None or original["evidence_origin"] == "recorded_read_only_build_host",
         "scripted_host_not_recorded")
    pbytes, profile = profile_bytes(accepted_profile_sha256,
        host.read_file(str(Path(host_dir) / "profile.json"), 65536, private=True))
    # Preserve the complete fresh read-only endpoint before accepting it. The
    # same profile must match, while instance identity joins THIS prepared host
    # rather than the earlier survey. A helper PID change is expected.
    endpoint = Path(endpoint_out_dir)
    need(host.absolute(endpoint_out_dir) and all(endpoint != Path(p)
         and Path(p) not in endpoint.parents for p in (host_dir, build_dir)), "endpoint_outside_inputs")
    endpoint_report_path = Path(endpoint_out_report)
    need(host.absolute(endpoint_out_report) and all(endpoint_report_path != Path(p)
         and Path(p) not in endpoint_report_path.parents for p in (host_dir, build_dir, endpoint_out_dir)),
         "endpoint_report_outside_inputs")
    endpoint_report = prepare(expected_source_commit=expected_source_commit,
        accepted_profile_sha256=accepted_profile_sha256, acknowledgement=ACK,
        out_dir=endpoint_out_dir, reader=reader, selected_profile=pbytes if reader is not None else None,
        source_inputs=source_inputs)
    host.write_new(endpoint_out_report, host.canonical(endpoint_report))
    need(endpoint_report["profile_matched"], "endpoint_profile_not_matched")
    after, _checked_endpoint = read_host(endpoint_out_dir,
        expected_record_sha256=endpoint_report["record"]["sha256"],
        expected_source_commit=expected_source_commit, accepted_profile_sha256=accepted_profile_sha256,
        source_inputs=source_inputs)
    same(after["namespaces"], original["namespaces"], "namespaces_changed_since_preparation")
    same(after["readouts"]["boot_id"], original["readouts"]["boot_id"], "boot_changed_since_preparation")
    for name in CURRENT_RUN_READOUTS:
        same(after["readouts"][name], original["readouts"][name],
             "current_run_readout_changed_since_preparation:" + name)
    for name in CONTEXT_CHOICES:
        same(after["context"][name], original["context"][name],
             "context_choice_changed_since_preparation:" + name)
    same(after["github"], original["github"], "github_occurrence_changed")
    same(after["candidates"], original["candidates"], "tool_endpoint_changed")
    after_tools = after["candidates"]
    same(inventory(source_inputs), original["sources"], "source_endpoint_changed")
    parent, leaf = host.open_parent(build_dir)
    fd = None
    subdirectories = {}
    try:
        fd = os.open(leaf, host.DIRECTORY_FLAGS, dir_fd=parent)
        need(set(os.listdir(fd)) == {"policy.json", "build.json", "build-1", "build-2"}, "build_roster")
        for sub in ("build-1", "build-2"):
            subfd = os.open(sub, host.DIRECTORY_FLAGS, dir_fd=fd)
            subdirectories[sub] = (subfd, (os.fstat(subfd).st_dev, os.fstat(subfd).st_ino))
            need(set(os.listdir(subfd)) == {"probe.c", "probe.elf"}, "build_subroster")
        files, observed_files = {}, {}
        for name in BUILD_MEMBERS:
            sub, slash, member = name.partition("/")
            directory, leaf_name = (subdirectories[sub][0], member) if slash else (fd, name)
            files[name], observed_files[name] = _read_at(directory, leaf_name,
                2097152 if name == "build.json" else 262144)
        need(host.digest(expected_build_record_sha256)
             and host.binding(files["build.json"])["sha256"] == expected_build_record_sha256, "build_digest")
        record = parse(files["build.json"], 2097152)
        policy = parse(files["policy.json"], 65536)
        need(host.binding(files["policy.json"])["sha256"] == profile["build_policy"]["sha256"], "policy_digest")
        host.keys(record, ("record_type", "profile", "attempt_id", "status", "evidence_origin",
            "request", "source_hex", "compiler_after", "sources_after", "builds", "failure",
            "cleanup_failures", "boundary"), "build_host_build_record_shape")
        host.keys(record["request"], ("profile", "source", "compiler", "argv", "environment",
            "limits", "policy", "sources"), "build_host_build_request_shape")
        selected_compiler = {"path": profile["compiler"]["canonical_path"],
            "size_bytes": profile["compiler"]["size_bytes"], "sha256": profile["compiler"]["sha256"]}
        same(record["request"]["compiler"], selected_compiler, "external_compiler_selection")
        same(record["compiler_after"], selected_compiler, "compiler_after_selection")
        same(original["candidates"]["compiler"]["binding"],
             {k: selected_compiler[k] for k in ("size_bytes", "sha256")}, "prepared_compiler_selection")
        same(record["request"]["sources"], [row for row in original["sources"] if row["path"] in CORE_PATHS],
             "build_source_selection")
        same(record["sources_after"], record["request"]["sources"], "build_sources_after")
        need(record["status"] == "completed" and record["evidence_origin"] == "recorded_compile_only"
             and record["failure"] is None and record["cleanup_failures"] == []
             and type(record["builds"]) is list and len(record["builds"]) == 2, "completed_record_required")
        same(record["boundary"], policy["boundary"], "build_boundary")
        source = _hex(record["source_hex"], 65536)
        probe = None
        for index, row in enumerate(record["builds"], 1):
            host.keys(row, ("build_id", "argv", "environment", "source_hex", "source_after_hex",
                "process", "stdout_hex", "stderr_hex", "probe_hex", "directory_verified"), "build_host_build_row_shape")
            prefix = "build-" + str(index)
            need(row["build_id"] == prefix and row["directory_verified"] is True, "build_order")
            actual_probe = _hex(row["probe_hex"], 262144)
            need(files[prefix + "/probe.c"] == source == _hex(row["source_hex"], 65536)
                 == _hex(row["source_after_hex"], 65536), "retained_source_bytes")
            need(files[prefix + "/probe.elf"] == actual_probe, "retained_probe_bytes")
            need(probe is None or probe == actual_probe, "probe_outputs_differ")
            probe = actual_probe
        r1 = host.read_file(report_1, 2097152, private=True)
        r2 = host.read_file(report_2, 2097152, private=True)
        need(r1 == r2, "checker_reports_differ")
        report = parse(r1, 2097152)
        host.keys(report, ("record_type", "profile", "status", "record", "policy", "probe",
            "build_count", "build_record_verified", "recorded_compile_only", "evidence_origin",
            "sources", *policy["boundary"]), "build_host_report_shape")
        required = {"record_type": "required_gate_idempotence_containment_task_probe_build_verification_v0",
            "profile": "linux_x86_64_containment_task_guard_selection_v0",
            "status": "accepted_recorded_probe_build", "record": host.binding(files["build.json"]),
            "policy": host.binding(files["policy.json"]), "probe": host.binding(probe),
            "build_count": 2, "build_record_verified": True, "recorded_compile_only": True,
            "evidence_origin": "recorded_compile_only", "sources": record["request"]["sources"],
            **policy["boundary"]}
        same(report, required, "recorded_checker_acceptance")
        # Re-read all six public files and source bindings before issuing a
        # carrier receipt. They remain data, never executable commands.
        for name, raw in files.items():
            sub, slash, member = name.partition("/")
            directory, leaf_name = (subdirectories[sub][0], member) if slash else (fd, name)
            after, identity = _read_at(directory, leaf_name, max(1, len(raw)))
            need(after == raw and identity == observed_files[name], "retained_build_changed")
        need(set(os.listdir(fd)) == {"policy.json", "build.json", "build-1", "build-2"}, "build_roster_changed")
        for name, (subfd, identity) in subdirectories.items():
            current = os.stat(name, dir_fd=fd, follow_symlinks=False)
            need(stat.S_ISDIR(current.st_mode) and (current.st_dev, current.st_ino) == identity,
                 "build_directory_replaced")
            need(set(os.listdir(subfd)) == {"probe.c", "probe.elf"}, "build_subroster_changed")
        host.directory_is_current(build_dir, fd)
        same(inventory(source_inputs), original["sources"], "source_endpoint_changed")
        return {"record_type": "required_gate_idempotence_containment_task_probe_build_carrier_report_v0",
            "status": "verified_recorded_compile_only_packet" if reader is None else "verified_scripted_compile_only_packet",
            "source_commit": expected_source_commit, "host": preparation["record"],
            "endpoint_host": endpoint_report["record"],
            "profile": host.binding(pbytes), "build_record": host.binding(files["build.json"]),
            "checker_report": host.binding(r1), "probe": host.binding(probe),
            "builder_exit_code": 0, "checker_exit_codes": [0, 0],
            "retained_build_files_verified": True, "selected_compiler_relationship_verified": True,
            "tool_endpoints": after_tools, "fresh_context_endpoints_match": True,
            **profile["boundary"]}
    finally:
        for subfd, _identity in subdirectories.values():
            os.close(subfd)
        if fd is not None:
            os.close(fd)
        os.close(parent)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    pre = modes.add_parser("prepare")
    pre.add_argument("--acknowledgement", required=True)
    pre.add_argument("--out-dir", required=True)
    pre.add_argument("--out-report", required=True)
    done = modes.add_parser("finish")
    done.add_argument("--host-dir", required=True)
    done.add_argument("--expected-host-record-sha256", required=True)
    done.add_argument("--build-dir", required=True)
    done.add_argument("--expected-build-record-sha256", required=True)
    done.add_argument("--report-1", required=True)
    done.add_argument("--report-2", required=True)
    done.add_argument("--build-exit-code", type=int, required=True)
    done.add_argument("--check-1-exit-code", type=int, required=True)
    done.add_argument("--check-2-exit-code", type=int, required=True)
    done.add_argument("--endpoint-out-dir", required=True)
    done.add_argument("--endpoint-out-report", required=True)
    done.add_argument("--out-report", required=True)
    for command in (pre, done):
        command.add_argument("--expected-source-commit", required=True)
        command.add_argument("--accepted-host-profile-sha256", required=True)
    args = parser.parse_args(argv)
    os.umask(0o077)
    try:
        common = {"expected_source_commit": args.expected_source_commit,
                  "accepted_profile_sha256": args.accepted_host_profile_sha256}
        out_report = Path(args.out_report)
        need(host.absolute(str(out_report)), "absolute_report")
        protected = (args.out_dir,) if args.mode == "prepare" else (args.host_dir, args.build_dir, args.endpoint_out_dir)
        need(all(out_report != Path(p) and Path(p) not in out_report.parents for p in protected),
             "report_outside_inputs")
        if args.mode == "prepare":
            report = prepare(acknowledgement=args.acknowledgement, out_dir=args.out_dir, **common)
        else:
            report = finish(host_dir=args.host_dir, expected_host_record_sha256=args.expected_host_record_sha256,
                build_dir=args.build_dir, expected_build_record_sha256=args.expected_build_record_sha256,
                report_1=args.report_1, report_2=args.report_2, build_exit_code=args.build_exit_code,
                check_1_exit_code=args.check_1_exit_code, check_2_exit_code=args.check_2_exit_code,
                endpoint_out_dir=args.endpoint_out_dir, endpoint_out_report=args.endpoint_out_report, **common)
        host.write_new(str(out_report), host.canonical(report))
        print(report["status"])
        if args.mode == "prepare":
            return 0 if report["status"] == "matched_recorded_compile_only_host_profile" else 1
        return 0
    except (host.SurveyError, OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(getattr(exc, "code", "build_host_operation_failed"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
