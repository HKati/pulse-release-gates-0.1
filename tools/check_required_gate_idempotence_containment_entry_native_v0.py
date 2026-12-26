#!/usr/bin/env python3
"""Independent, data-only replay of authored native-entry development records.

This verifies a source-transition subset and raw snapshot relations. Authored
expected identities remain declared inputs, not evidence of physical execution.
No producer, fixture generator, native collector or host qualifier is imported.
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping
import json
from pathlib import Path
import stat
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_native_v0 as common
import check_required_gate_idempotence_containment_entry_v0 as legacy
import required_gate_idempotence_containment_entry_native_state_v0 as transitions
import check_required_gate_idempotence_containment_entry_snapshots_v0 as snapshots

need, keys, uint = common.need, common.keys, common.uint
RECORD_TYPE = "required_gate_idempotence_containment_entry_native_development_capture_v0"
REPORT_TYPE = "required_gate_idempotence_containment_entry_native_development_verification_v0"
CAPTURE_NAMES = ("capture.json", "events.json", "stdout.bin", "stderr.bin")
REQUEST_NAMES = ("request.json", "control-request.json", "startup-report.json",
                 *("payloads/" + name for name in sorted(legacy.PAYLOAD_BINDINGS)))
SELECTION_KEYS = {
    "helper_fds": {"fd_expectations"},
    "native_maps": {"kernel_mapping_names"},
    "terminal_task": {"fd_expectations", "credentials", "lifecycle_eventfd_id"},
    "l_monitor": {"fd_expectations", "lifecycle_eventfd_id"},
    "readonly_view": set(),
    "namespace_state": {"namespace_expectations", "first_userns_identity", "host_userns_identity",
                        "uid_map", "gid_map"},
    "filter_submission": set(),
}
REQUIRED_COVERAGE = frozenset(("helper_fds:L", "native_maps:L", "terminal_task:L",
    "terminal_task:R", "terminal_task:T", "l_monitor:L", "readonly_view:T",
    "namespace_state:R", "namespace_state:T", "filter_submission:R:entry",
    "filter_submission:R:return", "filter_submission:T:entry", "filter_submission:T:return"))


def _same(left, right, code):
    need(common.canonical(left) == common.canonical(right), code)


def validate_schema(kind, value):
    import jsonschema
    need(kind in ("request", "capture", "verification", "events", "analysis"), "schema_kind")
    schema = common.parse(common.read_regular(common.ROOT / common.SCHEMA_PATH, 1048576), 1048576)
    selected = {"$schema": schema["$schema"], "$ref": "#/$defs/" + kind, "$defs": schema["$defs"]}
    try:
        jsonschema.Draft202012Validator.check_schema(selected)
        jsonschema.Draft202012Validator(selected).validate(value)
    except (jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise common.NativeEntryError("schema_" + kind) from exc


def verify_request(*, request_bytes, control_request_bytes, startup_report_bytes, payloads,
                   expected_request_sha256):
    common.expected_digest(expected_request_sha256)
    need(common.binding(request_bytes)["sha256"] == expected_request_sha256, "expected_request_digest")
    need(isinstance(payloads, Mapping) and set(payloads) == set(legacy.PAYLOAD_BINDINGS), "payload_roster")
    before = common.source_inventory()
    request = common.parse(request_bytes, common.LIMITS["request_bytes"])
    control = legacy.verify_request(request_bytes=control_request_bytes, payloads=payloads,
        expected_request_sha256=common.binding(control_request_bytes)["sha256"])
    reviewed = common.verify_reviewed_sources(bwrap_elf=payloads["native/bwrap"],
                                             arguments_raw=payloads["arguments.bin"])
    need(common.binding(startup_report_bytes) == legacy.BUILD_REPORT_BINDING, "startup_report_selection")
    expected = {"record_type": common.REQUEST_TYPE, "profile": common.PROFILE,
        "target_profile": common.TARGET_PROFILE, "evidence_origin": common.ORIGIN,
        "execution_mode": "development", "control_request": common.binding(control_request_bytes),
        "startup_report": common.binding(startup_report_bytes),
        "payloads": [{"path": name, **common.binding(raw)} for name, raw in sorted(payloads.items())],
        "reviewed_inputs": reviewed, "sources": before, "limits": dict(common.LIMITS),
        "boundary": dict(common.BOUNDARY), "missing_native_obligations": list(common.MISSING_NATIVE_OBLIGATIONS)}
    _same(request, expected, "request_selection_or_origin")
    validate_schema("request", request)
    need(common.source_inventory() == before, "sources_changed_during_verification")
    return request, control


def _stop_kind(event):
    if event["status"] == legacy.EVENT_STOP:
        return "interrupt"
    if event["status"] == legacy.EVENT_EXEC:
        return "exec"
    need(event["status"] == legacy.SYSCALL_STOP, "snapshot_unselected_stop")
    info = common.unhex(event["raw"]["syscall_info"])
    need(info[0] in (1, 2), "snapshot_syscall_stop")
    return "syscall_entry" if info[0] == 1 else "syscall_exit"


def _namespace_relations(relations, status, rows):
    """Join verified handles and maps to the selected clone and credential route."""
    host = relations["host_userns_identity"]
    first = relations["first_userns_identity"]
    identities = relations["namespaces"]
    owners = relations["namespace_owners"]
    optional = set(identities) - snapshots.REQUIRED_NS
    need(not optional or optional == {"time", "time_for_children"}, "namespace_time_pair")
    # Namespace objects and user namespace owners must be regular nsfs
    # handles. Pairs of the same namespace type can name the same object.
    for row in rows:
        for field in ("statx", "owner_statx"):
            info = snapshots.parse_statx(common.unhex(row[field], size=256))
            need(stat.S_ISREG(info["mode"]), "namespace_handle_type")
    kinds = {}
    for name, obj in (("host_user", host), ("first_user", first), *identities.items()):
        need((obj["dev_major"], obj["dev_minor"]) == (first["dev_major"], first["dev_minor"]),
             "namespace_device")
        kind = name.removesuffix("_for_children")
        need(kinds.setdefault(obj["inode"], kind) == kind, "namespace_handle_alias")
    # CLONE_NEWUSER creates the first owner together with the other new
    # namespaces. The later user namespace is its child. Time is inherited.
    for name, owner in owners.items():
        need(owner == (host if name in optional else first), "namespace_owner_graph")
    for field, key in (("Uid", "uid_map"), ("Gid", "gid_map")):
        selected = status[field][0]
        need(relations[key] == [[selected, selected, 1]], "namespace_" + key + "_credentials")


def _coverage_key(snapshot):
    result = snapshot["kind"] + ":" + snapshot["role"]
    if snapshot["kind"] == "filter_submission":
        result += ":" + snapshot["data"]["phase"]
    return result


def _quarantine_rejected_control(state, control):
    """Outer-format failure must not erase a possibly created task's debt."""
    if type(control) is not dict:
        return
    if control.get("op") == "spawn":
        pid = control.get("pid")
        if type(pid) is int and 2 <= pid <= 2147483647 and pid not in state.tasks:
            state.observed_children.add(pid)
        else:
            state.unidentified_birth = True
    elif control.get("op") == "wait":
        if control.get("status") in (legacy.EVENT_FORK, 0x0002057F, 0x0003057F):
            raw = control.get("raw")
            try:
                child = struct.unpack("<Q", common.unhex(raw["event_message"], size=8))[0]
                need(2 <= child <= 2147483647, "quarantined_child_identity")
                existing = state.tasks.get(child)
                # This outer event has already failed. An acquired-but-unjoined
                # PID cannot gain the successful child-first join exception.
                if child in (state.observer_pid, control.get("pid")) or existing is not None:
                    state.unidentified_birth = True
                else:
                    state.observed_children.add(child)
            except (common.NativeEntryError, KeyError, TypeError, struct.error):
                state.unidentified_birth = True
        elif control.get("status") == legacy.EVENT_STOP:
            pid = control.get("pid")
            if type(pid) is int and 2 <= pid <= 2147483647 and pid not in state.tasks:
                state.observed_children.add(pid)
            elif type(pid) is not int or not 2 <= pid <= 2147483647:
                state.unidentified_birth = True
            elif pid in state.tasks:
                task = state.tasks[pid]
                initial_interrupt = (task["role"] == "L" and task["seized"] and task["interrupted"]
                    and not task["interrupt_consumed"] and not task["stopped"] and not task["termination"])
                if not initial_interrupt:
                    state.unidentified_birth = True


def analyze_stream(events, *, request, payloads, observer_pid, stdout_bytes=b"", stderr_bytes=b""):
    """Replay total order. Control indices and outer snapshot indices are distinct.

    A bad observation latches failure and closes further observation/resume. Raw
    cleanup controls still pass through the inherited owned-task cleanup ledger.
    No complete result can set a native, host, execution or authority flag.
    """
    state = _new_state(transitions.NativeTransitionState, events, request, payloads,
                       observer_pid, stdout_bytes, stderr_bytes)
    return _replay_stream(events, state, payloads, observer_pid, stdout_bytes, stderr_bytes)


def _new_state(state_type, events, request, payloads, observer_pid, stdout_bytes, stderr_bytes):
    """Internal shared input checks. Each public reader selects its own fixed interpreter."""
    need(type(events) in (list, tuple) and len(events) <= common.LIMITS["events"], "event_count")
    uint(observer_pid, "observer_pid", 2, 2147483647)
    need(type(stdout_bytes) is bytes and type(stderr_bytes) is bytes, "output_type")
    need(isinstance(payloads, Mapping), "payload_type")
    return state_type(request, payloads, observer_pid)


def _replay_stream(events, state, payloads, observer_pid, stdout_bytes, stderr_bytes):
    """Shared ordered observations, snapshot joins, failures and cleanup."""
    stop_events, inner_to_outer, resumes, observations, coverage = {}, {}, {}, [], {}
    filter_entries, helper, lifecycle, namespaces = {}, None, None, None
    launcher_signal_observation = None
    first_failure, cleanup_failures, joint = None, [], None
    previous_time, started, cleanup_time, used_bytes = -1, None, None, 2

    def fail(seq, code, cleanup=False):
        nonlocal first_failure
        failure = {"seq": seq, "code": str(code)}
        if first_failure is None:
            first_failure = failure
        state._fail(state.seq, str(code), cleanup=cleanup)
        if cleanup and failure not in cleanup_failures:
            cleanup_failures.append(failure)

    if stdout_bytes or stderr_bytes:
        fail(0, "native_entry_development_output_not_empty")
    for index, event in enumerate(events):
        consumed_control = False
        try:
            need(type(event) is dict and event.get("kind") in ("control", "snapshot", "joint_checkpoint"), "outer_event_kind")
            kind = event["kind"]
            keys(event, ("seq", "t_ns", "kind", "control" if kind == "control" else "snapshot" if kind == "snapshot" else "stops")
                 + (("selection",) if kind == "snapshot" else ()), "outer_event_shape")
            need(type(event["seq"]) is int and event["seq"] == index, "outer_event_sequence")
            timestamp = uint(event["t_ns"], "outer_event_time")
            need(timestamp >= previous_time, "outer_time_reversed")
            previous_time = timestamp
            if started is None:
                started = timestamp
            is_cleanup_start = kind == "control" and type(event["control"]) is dict \
                and event["control"].get("op") == "cleanup_begin"
            if state.cleanup:
                need(timestamp - cleanup_time <= common.LIMITS["cleanup_seconds"] * 10**9, "outer_cleanup_deadline")
            elif not is_cleanup_start:
                need(index < common.LIMITS["events"] - common.LIMITS["cleanup_event_reserve"], "outer_observation_event_budget")
                need(timestamp - started <= common.LIMITS["observation_seconds"] * 10**9, "outer_observation_deadline")
            used_bytes += len(common.canonical(event)) + 1
            available = common.LIMITS["capture_bytes"] - common.LIMITS["record_byte_reserve"]
            if not state.cleanup and not is_cleanup_start:
                available -= common.LIMITS["cleanup_byte_reserve"]
            need(used_bytes <= available, "outer_event_byte_budget")
            if kind == "control":
                control = event["control"]
                need(type(control) is dict and control.get("t_ns") == timestamp, "control_outer_time_binding")
                inner = state.seq
                inner_to_outer[inner] = index
                if is_cleanup_start:
                    cleanup_time = timestamp
                consumed_control = True
                state.consume(control)
                if control["op"] == "resume":
                    resumes[control["pid"]] = index
                    stop_events.pop(control["pid"], None)
                elif control["op"] == "wait" and control["status"] & 0x7F == 0x7F:
                    stop_events[control["pid"]] = (index, control)
                if state.first_failure is not None and first_failure is None:
                    fail(index, state.first_failure["code"])
                continue
            need(first_failure is None and not state.cleanup and joint is None, "snapshot_after_failure_cleanup_or_joint")
            contexts = state.snapshot_context()
            if kind == "joint_checkpoint":
                keys(event["stops"], ("L", "R", "T"), "joint_roles")
                need(set(contexts) == {"L", "R", "T"} and set(coverage) == REQUIRED_COVERAGE, "joint_snapshot_coverage")
                need(contexts["L"]["l_park"] and contexts["R"]["r_park"] and contexts["T"]["terminal"], "joint_park_states")
                for role, context in contexts.items():
                    need(context["stopped"] and type(context["stop_seq"]) is int, "joint_stop_not_held")
                    stop = inner_to_outer[context["stop_seq"]]
                    need(type(event["stops"][role]) is int and event["stops"][role] == stop, "joint_stop_binding")
                    need(coverage["terminal_task:" + role]["stop_seq"] == stop, "joint_terminal_snapshot_stale")
                need(coverage["l_monitor:L"]["stop_seq"] == event["stops"]["L"]
                     and coverage["readonly_view:T"]["stop_seq"] == event["stops"]["T"], "joint_relation_stale")
                for role in ("R", "T"):
                    need(coverage["namespace_state:" + role]["stop_seq"] == event["stops"][role],
                         "joint_namespace_stale")
                joint = {"seq": index, "stops": dict(event["stops"])}
                continue
            snapshot, selection = event["snapshot"], event["selection"]
            need(type(snapshot) is dict and snapshot.get("kind") in SELECTION_KEYS, "snapshot_kind")
            name, role = snapshot["kind"], snapshot.get("role")
            need(role in contexts, "snapshot_unowned_role")
            selected_keys = set(SELECTION_KEYS[name])
            if name == "terminal_task" and role == "T":
                selected_keys.remove("lifecycle_eventfd_id")
            keys(selection, selected_keys, "snapshot_selection_shape")
            task = contexts[role]
            need(task["stopped"] and type(task["stop_seq"]) is int, "snapshot_no_consumed_stop")
            pid = task["pid"]
            stop_seq, stop = stop_events[pid]
            need(inner_to_outer[task["stop_seq"]] == stop_seq, "snapshot_stop_epoch")
            context = {"role": role, "pid": pid, "starttime": task["starttime"],
                "parent_pid": state.tasks[pid]["parent"], "observer_pid": observer_pid,
                "stop_seq": stop_seq, "snapshot_seq": index, "last_resume_seq": resumes.get(pid, -1),
                "stop_kind": _stop_kind(stop), **selection}
            raw = stop["raw"]
            context["stop_regs_hex"] = raw.get("regs")
            if "syscall_info" in raw and context["stop_kind"] == "syscall_entry":
                context["syscall_number"] = struct.unpack_from("<Q", common.unhex(raw["syscall_info"]), 24)[0]
            # At one held stop, the identity/credential fields cannot be changed
            # by replacing the independently sampled before/after status pair.
            stopped_status = snapshots.parse_status(common.unhex(raw["status"]))
            sampled_status = snapshots.parse_status(common.unhex(snapshot["status_before"]))
            for field in snapshots.IDENTITY_STATUS_FIELDS:
                need(stopped_status[field] == sampled_status[field], "snapshot_control_status_binding")
            # NStgid is additional evidence in full traces. The standalone
            # snapshot reader also supports older, partial status records.
            group = [str(n) for n in stopped_status["NSpid"]]
            after = snapshots.parse_status(common.unhex(snapshot["status_after"]))
            need(all(sample.get("NStgid", "").split() == group
                     for sample in (stopped_status, sampled_status, after)),
                 "snapshot_namespace_thread_group")
            context["nspid"] = list(stopped_status["NSpid"])
            if name in ("native_maps", "l_monitor", "filter_submission"):
                need(snapshot["data"]["maps"] == raw.get("maps"), "snapshot_control_maps_binding")
            if name == "l_monitor":
                data = snapshot["data"]
                need(common.unhex(data["poll_array"], size=16)
                     == legacy._memory(stop, data["poll_address"], 16), "snapshot_control_poll_binding")
            if name == "filter_submission":
                data = snapshot["data"]
                need(data["syscall_info"] == raw.get("syscall_info"), "snapshot_control_syscall_binding")
                for address, memory in snapshots._memory_rows(data["memory"]):
                    need(legacy._memory(stop, address, len(memory)) == memory, "snapshot_control_memory_binding")
            if name == "helper_fds":
                need(task["phase"] == "helper" and state.release_count == 0, "helper_snapshot_after_release")
            elif name == "readonly_view":
                need(helper is not None, "view_without_helper_source")
                context["entry_source_identity"] = helper["relations"]["entry_source_identity"]
            elif name == "filter_submission" and snapshot["data"]["phase"] == "return":
                need(role in filter_entries, "filter_return_without_observed_entry")
                context["filter_entry"] = filter_entries[role]
            if name in ("terminal_task", "l_monitor"):
                need(helper is not None, "terminal_without_helper_fds")
                for fd in ("0", "1", "2"):
                    _same(selection["fd_expectations"][fd]["identity"], helper["relations"]["fd_objects"][fd], "terminal_stdio_replaced")
                if role != "T":
                    progress = state.native_progress[pid]
                    eventfd = str(progress["lifecycle_fd"])
                    need(selection["fd_expectations"].get(eventfd, {}).get("kind") == "eventfd", "lifecycle_fd_creation_binding")
                    if lifecycle is None:
                        lifecycle = (selection["lifecycle_eventfd_id"], selection["fd_expectations"][eventfd]["identity"])
                    _same([selection["lifecycle_eventfd_id"], selection["fd_expectations"][eventfd]["identity"]], list(lifecycle), "lifecycle_object_changed")
                if role == "L":
                    signal_fd = str(state.native_progress[pid]["signalfd"])
                    need(selection["fd_expectations"].get(signal_fd, {}).get("kind") == "signalfd", "signalfd_creation_binding")
                if name == "terminal_task":
                    need(task["l_park"] if role == "L" else task["r_park"] if role == "R" else task["terminal"], "terminal_snapshot_before_park")
            if name == "namespace_state":
                reaper = state.roles.get("R")
                need(reaper is not None and state.native_progress[reaper]["extra_userns_denied"], "namespace_before_selected_transition")
            result = snapshots.verify_snapshot(snapshot, context, payloads)
            label = _coverage_key(snapshot)
            need(label in REQUIRED_COVERAGE and label not in coverage, "snapshot_duplicate_or_unselected")
            if role == "L" and name in ("terminal_task", "l_monitor"):
                # Both groups describe the same held poll stop. The source
                # transition already binds the descriptor number; now join its
                # object identity from the successfully checked raw statx too.
                # Selection alone is not this witness. Either group may arrive
                # first, and a conflicting second group cannot enter coverage.
                signal_number = state.native_progress[pid]["signalfd"]
                signal_rows = [row for row in snapshot["data"]["fds"]["items"]
                               if row["fd"] == signal_number]
                need(len(signal_rows) == 1, "signalfd_verified_row")
                signal_object = snapshots.object_identity(snapshots.parse_statx(
                    common.unhex(signal_rows[0]["statx"], size=256)))
                signal_observation = {"pid": result["pid"], "starttime": result["starttime"],
                    "stop_seq": result["stop_seq"], "fd": signal_number, "object": signal_object}
                if launcher_signal_observation is None:
                    launcher_signal_observation = signal_observation
                else:
                    _same(signal_observation, launcher_signal_observation, "signalfd_object_changed")
            if name == "helper_fds":
                helper = result
            elif name == "filter_submission" and snapshot["data"]["phase"] == "entry":
                filter_entries[role] = result["relations"]["submission"]
            elif name == "namespace_state":
                _namespace_relations(result["relations"], stopped_status, snapshot["data"]["namespaces"])
                if namespaces is None:
                    namespaces = result["relations"]
                _same(namespaces, result["relations"], "namespace_roles_disagree")
            coverage[label] = result
            observations.append({"seq": index, **result})
        except (common.NativeEntryError, legacy.EntryError, KeyError, TypeError, IndexError, struct.error, ValueError) as exc:
            code = getattr(exc, "code", "native_entry_malformed_outer_event")
            fail(index, code, cleanup=state.cleanup)
            if not consumed_control and type(event) is dict:
                _quarantine_rejected_control(state, event.get("control"))
    control_result = state.finish()
    if control_result["first_failure"] is not None and first_failure is None:
        value = control_result["first_failure"]
        fail(inner_to_outer.get(value["seq"], len(events)), value["code"], cleanup=not control_result["cleanup_complete"])
    complete = bool(control_result["native_transition_subset_complete"] and first_failure is None
                    and joint is not None and set(coverage) == REQUIRED_COVERAGE)
    if not complete and first_failure is None:
        first_failure = {"seq": len(events), "code": "native_entry_development_snapshot_coverage_incomplete"}
    return {"development_checks_complete": complete, "outer_event_count": len(events),
        "first_failure": first_failure, "cleanup_failures": cleanup_failures,
        "control": control_result, "snapshot_observations": observations,
        "snapshot_coverage": sorted(coverage), "missing_snapshot_coverage": sorted(REQUIRED_COVERAGE - set(coverage)),
        "joint_development_checkpoint": joint, "declared_expected_inputs_origin": "authored_selection",
        "native_observation_accepted": False, "boundary": dict(common.BOUNDARY),
        "missing_native_obligations": list(common.MISSING_NATIVE_OBLIGATIONS)}


def verify_capture(*, record_bytes, events_bytes, stdout_bytes, stderr_bytes, request_bytes,
                   control_request_bytes, startup_report_bytes, payloads,
                   expected_request_sha256, expected_record_sha256):
    common.expected_digest(expected_record_sha256)
    need(common.binding(record_bytes)["sha256"] == expected_record_sha256, "expected_record_digest")
    _, control = verify_request(request_bytes=request_bytes, control_request_bytes=control_request_bytes,
        startup_report_bytes=startup_report_bytes, payloads=payloads, expected_request_sha256=expected_request_sha256)
    record = common.parse(record_bytes, common.LIMITS["record_byte_reserve"])
    keys(record, ("record_type", "profile", "evidence_origin", "execution_mode", "request", "events",
         "stdout", "stderr", "observer_pid", "analysis", "boundary"), "record_shape")
    need(record["record_type"] == RECORD_TYPE and record["profile"] == common.PROFILE
         and record["evidence_origin"] == common.ORIGIN and record["execution_mode"] == "development", "record_origin_or_type")
    _same(record["boundary"], common.BOUNDARY, "record_boundary")
    for name, raw in (("request", request_bytes), ("events", events_bytes), ("stdout", stdout_bytes), ("stderr", stderr_bytes)):
        _same(record[name], common.binding(raw), "record_" + name + "_binding")
    need(len(stdout_bytes) <= common.LIMITS["stdout_bytes"] and len(stderr_bytes) <= common.LIMITS["stderr_bytes"], "output_extent")
    need(sum(map(len, (record_bytes, events_bytes, stdout_bytes, stderr_bytes))) <= common.LIMITS["capture_bytes"], "capture_extent")
    events = common.parse(events_bytes)
    fresh = analyze_stream(events, request=control, payloads=payloads, observer_pid=record["observer_pid"],
                           stdout_bytes=stdout_bytes, stderr_bytes=stderr_bytes)
    _same(record["analysis"], fresh, "producer_analysis_disagrees")
    validate_schema("events", events)
    validate_schema("capture", record)
    report = {"record_type": REPORT_TYPE, "profile": common.PROFILE, "evidence_origin": common.ORIGIN,
        "request": common.binding(request_bytes), "capture": common.binding(record_bytes),
        "verification_status": "verified_authored_development" if fresh["development_checks_complete"] else "refused_authored_development",
        "analysis": fresh, "boundary": dict(common.BOUNDARY)}
    validate_schema("verification", report)
    return report


def read_request(directory, expected_sha256):
    from required_gate_idempotence_containment_entry_native_observer_v0 import read_packet
    common.expected_digest(expected_sha256)
    files = read_packet(directory, expected_names=REQUEST_NAMES)
    payloads = {name: files["payloads/" + name] for name in legacy.PAYLOAD_BINDINGS}
    verify_request(request_bytes=files["request.json"], control_request_bytes=files["control-request.json"],
        startup_report_bytes=files["startup-report.json"], payloads=payloads, expected_request_sha256=expected_sha256)
    return files, payloads


def verify_directory(*, request_dir, capture_dir, expected_request_sha256, expected_record_sha256):
    from required_gate_idempotence_containment_entry_native_observer_v0 import read_packet
    request_files, payloads = read_request(request_dir, expected_request_sha256)
    files = read_packet(capture_dir, expected_names=CAPTURE_NAMES)
    report = verify_capture(record_bytes=files["capture.json"], events_bytes=files["events.json"],
        stdout_bytes=files["stdout.bin"], stderr_bytes=files["stderr.bin"],
        request_bytes=request_files["request.json"], control_request_bytes=request_files["control-request.json"],
        startup_report_bytes=request_files["startup-report.json"], payloads=payloads,
        expected_request_sha256=expected_request_sha256, expected_record_sha256=expected_record_sha256)
    need(dict(read_packet(request_dir, expected_names=REQUEST_NAMES)) == dict(request_files)
         and dict(read_packet(capture_dir, expected_names=CAPTURE_NAMES)) == dict(files), "packet_changed_during_verification")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-dir", required=True)
    parser.add_argument("--capture-dir", required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--capture-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        report = verify_directory(request_dir=args.request_dir, capture_dir=args.capture_dir,
            expected_request_sha256=args.request_sha256, expected_record_sha256=args.capture_sha256)
        sys.stdout.buffer.write(common.canonical(report))
        return 0 if report["analysis"]["development_checks_complete"] else 1
    except (common.NativeEntryError, legacy.EntryError, OSError) as exc:
        sys.stderr.write(str(exc) + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
