#!/usr/bin/env python3
"""Pure native-source transition subset over the unchanged scripted control core.

No process, syscall, signal, network operation or native collection is performed
by this module.  Events retain the existing raw control format.  A separate
outer journal binds task snapshots to consumed stops.  The selected network
setup and complete native source closure are deliberately closed; consequently
even a complete authored subset cannot authorize or establish native entry.

The legacy checker continues to own identity, birth, exec, filter and cleanup
interpretation.  Only the explicitly selected source-phase differences below
are added.  Legacy request/record origins and acceptance are never rewritten.
"""
from __future__ import annotations

import copy
import re
import struct

import check_required_gate_idempotence_containment_entry_v0 as legacy


SOURCE_BASE = "45475bfe027c6d5bd9e9bd89fea18559401ea1a8"
BWRAP_SOURCE_SHA256 = "3f17ee26057cae9d660801ca8d9ba84722f1bafdcd072d5151ee1c64eeeb15f4"
NETWORK_SOURCE_SHA256 = "1cfe04fcc38d33d5197feb96fc503d3fd51d234fb9392699a00bf4780ed6e9f0"
UNSHARE_USER = 0x10000000
U64 = (1 << 64) - 1
MISSING_NATIVE_OBLIGATIONS = (
    "selected_network_setup_source_closure",
    "complete_native_syscall_source_closure",
    "authenticated_bubblewrap_build_dependency_closure",
    "fresh_original_cryptographic_and_trust_policy_admission",
    "complete_same_observer_same_host_qualification",
    "selected_native_acquisition_and_provenance",
)

# These are restricted subsets of the old recorded ABI vocabulary, separated
# by source phase.  They do not purport to validate every filesystem/FD meaning.
# In particular a listed call is not a permission to start native execution.
HELPER_CALLS = frozenset((0, 1, 3, 5, 7, 8, 17, 72, 80, 102, 104, 107, 108,
                          110, 125, 157, 228, 322, 436))
LAUNCHER_CALLS = frozenset((0, 1, 2, 3, 5, 8, 9, 10, 11, 12, 13, 14, 16, 17,
    21, 28, 39, 56, 61, 63, 72, 79, 89, 97, 102, 104, 107, 108, 110, 125,
    137, 138, 157, 158, 186, 202, 217, 218, 228, 257, 262, 267, 273,
    290, 302, 318, 332, 334, 437))
MONITOR_CALLS = frozenset((0, 1, 3, 5, 7, 13, 14, 39, 72, 102, 104, 107,
                          108, 110, 125, 126, 157, 217, 228, 257, 262, 289))
SETUP_CALLS = frozenset((0, 1, 2, 3, 5, 8, 9, 10, 11, 12, 13, 14, 17, 21,
    28, 32, 33, 39, 40, 56, 63, 72, 79, 80, 81, 83, 87, 89, 90, 91, 95,
    97, 102, 104, 107, 108, 110, 125, 126, 137, 138, 155, 157, 161, 165,
    166, 186, 202, 217, 218, 228, 257, 258, 262, 267, 269, 272, 273,
    280, 281, 292, 293, 302, 318, 332, 334, 437))
REAPER_CALLS = frozenset((0, 1, 3, 5, 9, 10, 11, 12, 13, 14, 39, 61, 72,
                         125, 126, 157, 202, 217, 228, 257, 262, 273, 334))
TARGET_CALLS = frozenset((0, 1, 3, 5, 9, 10, 11, 12, 13, 14, 39, 59, 72,
                         125, 157, 202, 217, 228, 257, 262, 273, 334))
PHASE_CALLS = {"helper": HELPER_CALLS, "launcher_setup": LAUNCHER_CALLS,
    "monitor_setup": MONITOR_CALLS, "namespace_setup": SETUP_CALLS,
    "reaper_setup": REAPER_CALLS, "target_setup": TARGET_CALLS}
NETWORK_CALLS = frozenset((41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52,
                            53, 54, 55, 288, 299, 307))


def _need(condition, code):
    legacy.need(condition, "native_" + code)


def _uint(value, code, low=0, high=U64):
    _need(type(value) is int and low <= value <= high, code)
    return value


def _args(values):
    _need(type(values) in (tuple, list) and len(values) == 6, "argument_shape")
    return tuple(_uint(value, "argument_type") for value in values)


def _read(event, address, size, *, writable=False):
    legacy._mapping(event, address, size, writable=writable)
    return legacy._memory(event, address, size)


def _cstring(event, address, maximum=4096):
    """Use exactly one captured C string, including its terminating NUL."""
    _uint(address, "string_pointer", 1)
    rows = [row for row in event.get("memory", ()) if row.get("address") == address]
    _need(len(rows) == 1, "string_memory_missing")
    raw = legacy._unhex(rows[0].get("hex"), maximum)
    _need(raw.endswith(b"\0") and b"\0" not in raw[:-1], "string_framing")
    legacy._mapping(event, address, len(raw))
    return raw[:-1]


def new_progress():
    """Fresh private transition ledger; callers must not reuse mutable state."""
    return {"launcher_nnp": False, "launcher_wait": False,
        "dumpable_count": 0, "capset_count": 0, "unshare_count": 0,
        "userns_entered": False, "extra_userns_denied": False,
        "pivot_count": 0, "mkdir_count": 0, "umask_old": None,
        "umask_restored": False, "cap_drops": [[], []],
        "lifecycle_fd": None, "child_wait_fd": None,
        "barrier_written": False, "barrier_read": False, "barrier_closed": False,
        "signalfd": None, "l_park": False, "last_stop_seq": None}


def _capability_bounds():
    # These are reviewed limits of the selected binary and argument route,
    # never the replay host's current kernel/header capability constants.
    from required_gate_idempotence_containment_entry_capability_v0 import CAP_LAST_CAP, CALLS_PER_PASS
    return CAP_LAST_CAP, CALLS_PER_PASS


def _capability_prefix_valid(caps):
    _last, count = _capability_bounds()
    return (type(caps) is list and len(caps) <= count and
            all(type(row) is dict and set(row) == {"cap", "result"}
                and type(row["cap"]) is int and row["cap"] == index
                and type(row["result"]) is int and row["result"] in (0, -1, -22)
                for index, row in enumerate(caps)))


def _capability_pass_complete(progress, pass_index):
    _last, count = _capability_bounds()
    caps = progress["cap_drops"][pass_index]
    return _capability_prefix_valid(caps) and len(caps) == count


def _capability_status(event, code):
    try:
        status = legacy.parse_status(legacy._unhex(event.get("raw", {}).get("status")))
    except (ValueError, KeyError, TypeError) as exc:
        raise legacy.EntryError("native_" + code) from exc
    result = {}
    for name in ("CapEff", "CapPrm", "CapInh", "CapAmb", "CapBnd"):
        value = status.get(name)
        _need(type(value) is str and re.fullmatch(r"[0-9a-f]{16}", value), code)
        result[name] = int(value, 16)
    _need(result["CapEff"] & ~result["CapPrm"] == 0, code)
    _need(result["CapAmb"] & ~(result["CapPrm"] & result["CapInh"]) == 0, code)
    return result


def validate_native_call(*, role, phase, number, args, event, progress):
    """Validate an explicit source extension and return its return-check token.

    ``None`` means this is not an implemented extension, not that it is allowed.
    The live state separately enforces a finite phase vocabulary and the old
    control rules.  This pure API is also useful for focused authored controls;
    supplied progress/phase values cannot establish a native observation.
    """
    _need(role in ("L", "R", "T") and phase in PHASE_CALLS, "role_phase")
    expected_role = {"helper": "L", "launcher_setup": "L", "monitor_setup": "L",
        "namespace_setup": "R", "reaper_setup": "R", "target_setup": "T"}[phase]
    _need(role == expected_role, "role_phase")
    number = _uint(number, "syscall_number", 0, 0x3FFFFFFF)
    args = _args(args)
    _need(type(progress) is dict and set(progress) == set(new_progress()), "progress_shape")
    if number in NETWORK_CALLS or (number == 16 and role == "R"):
        _need(False, "network_setup_unqualified")
    if phase == "helper":
        return None
    if phase == "namespace_setup" and number in (95, 83, 155, 258):
        _need(_capability_pass_complete(progress, 0), "cap_drop_first_pass_incomplete")
    if number == 157 and args[0] == 38:
        _need(phase == "launcher_setup" and not progress["launcher_nnp"]
              and args[1:5] == (1, 0, 0, 0), "launcher_nnp_shape")
        return {"kind": "launcher_nnp"}
    if number == 157 and args[0] == 4:
        _need(phase in ("monitor_setup", "namespace_setup")
              and progress["dumpable_count"] == 0 and args[1:5] == (1, 0, 0, 0),
              "dumpable_shape")
        _need(progress["capset_count"] > 0, "dumpable_before_capset")
        if role == "R":
            _need(progress["extra_userns_denied"], "dumpable_before_userns_check")
        return {"kind": "dumpable"}
    if number == 157 and args[0] == 24:
        _need(phase == "namespace_setup" and not progress["extra_userns_denied"]
              and args[2:5] == (0, 0, 0), "cap_drop_shape")
        pass_index = 1 if progress["userns_entered"] else 0
        if pass_index == 0:
            _need(progress["pivot_count"] == 0 and progress["umask_old"] is None,
                  "cap_drop_first_pass_phase")
        else:
            _need(progress["unshare_count"] == 1 and progress["pivot_count"] == 2
                  and _capability_pass_complete(progress, 0), "cap_drop_second_pass_phase")
        caps = progress["cap_drops"][pass_index]
        last, _count = _capability_bounds()
        _need(_capability_prefix_valid(caps) and args[1] <= last
              and args[1] == len(caps), "cap_drop_order_or_bound")
        return {"kind": "cap_drop", "pass": pass_index, "cap": args[1],
                "capabilities_before": _capability_status(event, "cap_drop_entry_capabilities")}
    if number == 61 and role == "L":
        _need(phase == "launcher_setup" and progress["launcher_nnp"]
              and not progress["launcher_wait"] and args[0] & 0xFFFFFFFF == 0xFFFFFFFF
              and args[2] & 0xFFFFFFFF == 1 and args[3] == 0,
              "launcher_wait_shape")
        _read(event, args[1], 4, writable=True)
        return {"kind": "launcher_wait"}
    if number == 272:
        _need(phase == "namespace_setup" and args[0] == UNSHARE_USER
              and progress["pivot_count"] == 2 and progress["unshare_count"] < 2,
              "userns_transition_shape")
        which = progress["unshare_count"]
        _need(_capability_pass_complete(progress, which) and
              (which == 0 or progress["userns_entered"]), "userns_transition_order")
        return {"kind": "userns_create" if which == 0 else "userns_denial"}
    if number == 126:
        _need(phase in ("monitor_setup", "namespace_setup", "reaper_setup"), "capset_phase")
        header = _read(event, args[0], 8)
        data = _read(event, args[1], 24)
        _need(header == struct.pack("<II", 0x20080522, 0) and data == b"\0" * 24,
              "capset_selected_zero_fields")
        _need(progress["capset_count"] == (1 if phase == "reaper_setup" else 0), "capset_count")
        if phase == "namespace_setup":
            _need(progress["extra_userns_denied"], "capset_before_userns_check")
        return {"kind": "capset", "header_pointer": args[0], "data_pointer": args[1],
                "header": header.hex(), "data": data.hex()}
    if number == 95:
        _need(phase == "namespace_setup", "umask_phase")
        if progress["umask_old"] is None:
            _need(args[0] == 0 and progress["pivot_count"] == 0, "umask_initial")
            return {"kind": "umask_initial"}
        _need(progress["extra_userns_denied"] and progress["dumpable_count"] == 1
              and not progress["umask_restored"] and args[0] == progress["umask_old"],
              "umask_restore")
        return {"kind": "umask_restore"}
    if number == 83:
        _need(phase == "namespace_setup" and progress["umask_old"] is not None
              and not progress["userns_entered"], "mkdir_phase")
        selected = ((b"newroot", 0), (b"oldroot", 0), (b"proc", 1))
        index = progress["mkdir_count"]
        _need(index < len(selected), "mkdir_count")
        path, pivot = selected[index]
        _need(_cstring(event, args[0]) == path and args[1] == 0o755
              and progress["pivot_count"] == pivot, "mkdir_selected_path_mode")
        return {"kind": "mkdir"}
    if number == 258:
        _need(phase == "namespace_setup" and progress["pivot_count"] == 1
              and progress["mkdir_count"] == 3, "mkdirat_phase")
        path = _cstring(event, args[1])
        modes = {b".": 0o755, b"empty": 0o700, b"runtime": 0o700, b"bootstrap": 0o700}
        _need(path in modes and args[2] == modes[path] and 3 <= args[0] <= (1 << 20) - 1,
              "mkdirat_selected_component")
        return {"kind": "mkdirat", "parent_fd": args[0], "component": path.decode("ascii")}
    if number == 155:
        _need(phase == "namespace_setup" and progress["umask_old"] is not None
              and progress["pivot_count"] < 2, "pivot_phase")
        which = progress["pivot_count"]
        expected = ((b"/tmp", b"oldroot"), (b".", b"."))[which]
        _need((_cstring(event, args[0]), _cstring(event, args[1])) == expected
              and progress["mkdir_count"] == (2 if which == 0 else 3), "pivot_selected_paths")
        return {"kind": "pivot"}
    if number == 290:
        _need(phase == "launcher_setup" and progress["launcher_nnp"] and args[0] == 0,
              "eventfd_phase")
        if progress["lifecycle_fd"] is None:
            _need(not progress["launcher_wait"] and args[1] == 0x80800, "lifecycle_eventfd_flags")
            return {"kind": "lifecycle_eventfd"}
        _need(progress["launcher_wait"] and progress["child_wait_fd"] is None
              and args[1] == 0x80000, "barrier_eventfd_flags")
        return {"kind": "child_wait_eventfd"}
    if number == 289:
        _need(phase == "monitor_setup" and progress["barrier_written"] and progress["barrier_closed"]
              and progress["dumpable_count"] == 1 and progress["signalfd"] is None
              and args[0] & 0xFFFFFFFF == 0xFFFFFFFF and args[2] == 8
              and args[3] == 0x80800, "signalfd_shape")
        _need(_read(event, args[1], 8) == struct.pack("<Q", 1 << 16), "signalfd_sigchld_mask")
        return {"kind": "signalfd"}
    if number == 1 and phase == "monitor_setup" and args[0] == progress["child_wait_fd"]:
        _need(not progress["barrier_written"] and args[2] == 8
              and _read(event, args[1], 8) == struct.pack("<Q", 1), "child_barrier_write")
        return {"kind": "barrier_write"}
    if number == 0 and phase == "namespace_setup" and args[0] == progress["child_wait_fd"]:
        _need(not progress["barrier_read"] and args[2] == 8, "child_barrier_read")
        _read(event, args[1], 8, writable=True)
        return {"kind": "barrier_read", "pointer": args[1]}
    if number == 3 and phase in ("monitor_setup", "namespace_setup") \
            and args[0] == progress["child_wait_fd"] and not progress["barrier_closed"]:
        _need(progress["barrier_written"] if role == "L" else progress["barrier_read"],
              "child_barrier_close_before_io")
        return {"kind": "barrier_close"}
    if number == 7 and phase == "monitor_setup":
        _need(progress["barrier_written"] and progress["barrier_closed"] and progress["signalfd"] is not None
              and progress["lifecycle_fd"] is not None and args[1] == 2
              and args[2] & 0xFFFFFFFF == 0xFFFFFFFF, "monitor_poll_shape")
        first_fd, first_events, first_revents, second_fd, second_events, second_revents = \
            struct.unpack("<ihhihh", _read(event, args[0], 16, writable=True))
        _need((first_fd, second_fd) == (progress["signalfd"], progress["lifecycle_fd"])
              and first_fd != second_fd and first_events == second_events == 1
              and first_revents == second_revents == 0, "monitor_poll_descriptors")
        return {"kind": "monitor_poll"}
    return None


def apply_native_return(token, *, result, error, event, progress):
    """Apply a paired raw return to a private progress ledger after validation."""
    _need(type(result) is int and -(1 << 63) <= result < (1 << 63)
          and type(error) is int and error in (0, 1)
          and bool(error) == (-4095 <= result < 0), "return_shape")
    kind = token["kind"]
    if kind == "launcher_wait":
        _need(result == -10 and error == 1, "launcher_wait_unexpected_child_or_result")
        progress["launcher_wait"] = True
    elif kind == "cap_drop":
        _need((result == 0 and error == 0) or (result in (-1, -22) and error == 1),
              "cap_drop_result")
        pass_index, cap = token["pass"], token["cap"]
        last, _count = _capability_bounds()
        _need(type(pass_index) is int and pass_index in (0, 1)
              and type(cap) is int and 0 <= cap <= last, "cap_drop_return_token")
        caps = progress["cap_drops"][pass_index]
        _need(_capability_prefix_valid(caps) and cap == len(caps), "cap_drop_return_order")
        before = token["capabilities_before"]
        after = _capability_status(event, "cap_drop_exit_capabilities")
        expected = dict(before)
        if result == 0:
            _need(before["CapEff"] & (1 << 8), "cap_drop_success_without_setpcap")
            expected["CapBnd"] &= ~(1 << cap)
        _need(after["CapBnd"] == expected["CapBnd"], "cap_drop_exit_bounding_set")
        _need(after == expected, "cap_drop_exit_capabilities")
        # A tolerated EPERM/EINVAL is a recorded attempt, not a successful
        # removal. Do not infer that the whole bounding set became empty.
        caps.append({"cap": cap, "result": result})
    elif kind == "userns_denial":
        # The source requires failure, not a chosen errno.  Exact same-host
        # qualification must additionally bind its selected observed outcome.
        _need(error == 1 and -4095 <= result < 0, "extra_userns_creation_not_denied")
        progress["extra_userns_denied"] = True
        progress["unshare_count"] += 1
    elif kind == "umask_initial":
        _need(error == 0 and 0 <= result <= 0o777, "umask_result")
        progress["umask_old"] = result
    elif kind in ("lifecycle_eventfd", "child_wait_eventfd", "signalfd"):
        _need(error == 0 and 3 <= result <= (1 << 20) - 1, "descriptor_creation_result")
        live = [progress[k] for k in ("lifecycle_fd", "signalfd") if progress[k] is not None]
        if progress["child_wait_fd"] is not None and not progress["barrier_closed"]:
            live.append(progress["child_wait_fd"])
        _need(result not in live, "descriptor_creation_alias")
        progress[{"lifecycle_eventfd": "lifecycle_fd", "child_wait_eventfd": "child_wait_fd",
                  "signalfd": "signalfd"}[kind]] = result
    elif kind in ("barrier_write", "barrier_read"):
        _need(result == 8 and error == 0, "child_barrier_io_result")
        if kind == "barrier_read":
            _need(_read(event, token["pointer"], 8) == struct.pack("<Q", 1), "child_barrier_value")
            progress["barrier_read"] = True
        else:
            progress["barrier_written"] = True
    elif kind == "mkdirat":
        _need((result == 0 and error == 0) or (result == -17 and error == 1), "mkdirat_result")
    else:
        _need(kind in ("launcher_nnp", "dumpable", "capset", "userns_create",
              "umask_restore", "mkdir", "pivot", "barrier_close"), "return_token")
        _need(result == 0 and error == 0, "selected_operation_failed")
        if kind == "capset":
            _need(_read(event, token["header_pointer"], 8).hex() == token["header"]
                  and _read(event, token["data_pointer"], 24).hex() == token["data"],
                  "capset_submission_changed")
            status = legacy.parse_status(legacy._unhex(event.get("raw", {}).get("status")))
            # The selected PID-zero capset clears these three calling-thread sets.
            # Bounding and ambient sets have distinct semantics and are not
            # made prerequisites by this return observation.
            _need(all(status.get(name) == "0000000000000000"
                      for name in ("CapEff", "CapPrm", "CapInh")),
                  "capset_exit_capabilities")
            progress["capset_count"] += 1
        elif kind == "launcher_nnp":
            progress["launcher_nnp"] = True
        elif kind == "dumpable":
            progress["dumpable_count"] += 1
        elif kind == "userns_create":
            progress["userns_entered"] = True
            progress["unshare_count"] += 1
        elif kind == "umask_restore":
            progress["umask_restored"] = True
        elif kind == "mkdir":
            progress["mkdir_count"] += 1
        elif kind == "pivot":
            progress["pivot_count"] += 1
        elif kind == "barrier_close":
            progress["barrier_closed"] = True


class NativeTransitionState(legacy.TraceState):
    """Raw control replay with explicitly incomplete native source semantics.

    A caller must call ``can_resume`` before requesting a control action and
    must separately satisfy snapshot gates.  This state never grants permission
    to perform native execution; all origin/readiness/authority flags stay false.
    """

    def __init__(self, request, payloads, observer_pid):
        super().__init__(request, payloads, observer_pid)
        from required_gate_idempotence_containment_entry_capability_v0 import verify_arguments, verify_binary
        try:
            binary = verify_binary(self.payloads["native/bwrap"])
            arguments = verify_arguments(self.payloads["arguments.bin"])
            last, count = _capability_bounds()
            _need(binary["cap_last_cap"] == last
                  and binary["calls_per_pass_if_requested_words_zero"] == count
                  and arguments["requested_capability_words"] == [0, 0]
                  and arguments["calls_per_pass"] == count and arguments["pass_count"] == 2,
                  "capability_iteration_selection")
        except (ValueError, KeyError, TypeError) as exc:
            raise legacy.EntryError("native_capability_binary_selection") from exc
        # A newborn stop may precede acquisition and the parent's birth event.
        # Remember its first sample without granting task ownership.
        self._namespace_samples = {}
        self._launcher_ids = None
        self.native_progress = {}
        self._capability_last_exit = {}
        # A process-local read/write flag does not establish a handoff. This
        # private ledger links the inherited eventfd and both raw call epochs.
        # Dispatch, not an observed entry stop, permits a pending kernel write
        # to explain R's read; successful completion still needs both returns.
        self._barrier_handoff = {"fd": None, "writer_pid": None, "reader_pid": None,
            "write_entry_seq": None, "write_resume_seq": None, "write_return_seq": None,
            "read_entry_seq": None, "read_return_seq": None, "write_failed": False}

    def _progress(self, task):
        return self.native_progress.setdefault(task["pid"], new_progress())

    def _barrier_entry(self, event, task, kind, args):
        launcher = self.tasks.get(self.roles.get("L"))
        reaper = self.tasks.get(self.roles.get("R"))
        _need(launcher is not None and reaper is not None
              and reaper["parent"] == launcher["pid"] and launcher["clone_child"] == reaper["pid"]
              and self._progress(launcher)["child_wait_fd"] == args[0]
              and self._progress(reaper)["child_wait_fd"] == args[0],
              "child_barrier_handoff_identity")
        handoff = self._barrier_handoff
        identity = (args[0], launcher["pid"], reaper["pid"])
        if handoff["fd"] is None:
            handoff["fd"], handoff["writer_pid"], handoff["reader_pid"] = identity
        _need((handoff["fd"], handoff["writer_pid"], handoff["reader_pid"]) == identity,
              "child_barrier_handoff_changed")
        key = "write_entry_seq" if kind == "barrier_write" else "read_entry_seq"
        expected_pid = handoff["writer_pid" if kind == "barrier_write" else "reader_pid"]
        _need(task["pid"] == expected_pid and handoff[key] is None
              and not handoff["write_failed"], "child_barrier_handoff_entry")
        handoff[key] = event["seq"]

    def _consume(self, event):
        writer_resume = False
        if event["op"] == "resume":
            task = self.tasks.get(event["pid"])
            token = None if task is None else task.get("native_pending")
            if token is not None and token["kind"] == "barrier_write":
                handoff = self._barrier_handoff
                _need(task["pid"] == handoff["writer_pid"]
                      and handoff["write_entry_seq"] is not None
                      and handoff["write_entry_seq"] < event["seq"]
                      and handoff["write_resume_seq"] is None and not handoff["write_failed"],
                      "child_barrier_write_resume_order")
                writer_resume = True
        if event["op"] == "adopt" and event["pid"] in self.tasks:
            # Adoption changes the parent only. The inherited cleanup
            # checker still validates the reparenting, start and wait order.
            _, _, _, original_pids = self._namespace_samples[event["pid"]]
            status = legacy.parse_status(legacy._unhex(event["raw"]["status"]))
            _need(tuple(status.get("NSpid", "").split()) == original_pids
                  and tuple(status.get("NStgid", "").split()) == original_pids
                  and self._credentials(status) == self._launcher_ids, "namespace_adoption")
        super()._consume(event)
        if writer_resume:
            # Only a successfully validated control resume can permit kernel
            # progress; rejected request/signal/phase records never set this.
            self._barrier_handoff["write_resume_seq"] = event["seq"]

    def consume(self, event):
        # A rejected birth can still describe a new task. An already-owned
        # numeric PID must not let removal of the earlier identity discharge
        # this new obligation. Keep this additive quarantine stricter than the
        # frozen core while preserving its legitimate child-first join order.
        legacy.need(not self.finished, "consume_after_finish")
        tentative_owned_birth = False
        if type(event) is dict and event.get("op") == "wait":
            wait_status, pid = event.get("status"), event.get("pid")
            if type(wait_status) is int and wait_status in (legacy.EVENT_FORK, 0x0002057F, 0x0003057F):
                try:
                    raw = event.get("raw")
                    message = legacy._unhex(raw.get("event_message"), size=8) if type(raw) is dict else b""
                    child = struct.unpack("<Q", message)[0]
                    parent, existing = self.tasks.get(pid), self.tasks.get(child)
                    child_first = bool(wait_status == legacy.EVENT_FORK and existing is not None and parent is not None
                        and existing["role"] is None and existing["parent"] == pid
                        and existing["newborn"] and not existing["joined"]
                        and not existing["termination"] and parent["role"] in ("L", "R")
                        and parent["entry"] is not None and parent["entry"][0] == 56
                        and parent["clone_child"] is None)
                    tentative_owned_birth = child_first
                    if (not 2 <= child <= 2147483647 or child in (self.observer_pid, pid)
                            or (existing is not None and not child_first)
                            or any(task["clone_child"] == child for task in self.tasks.values())):
                        self.unidentified_birth = True
                except (legacy.EntryError, KeyError, TypeError, struct.error):
                    self.unidentified_birth = True
            elif type(wait_status) is int and wait_status == legacy.EVENT_STOP:
                if type(pid) is not int or not 2 <= pid <= 2147483647 or pid == self.observer_pid:
                    self.unidentified_birth = True
                elif pid in self.tasks:
                    task = self.tasks[pid]
                    initial_interrupt = (task["role"] == "L" and task["seized"]
                        and task["interrupted"] and not task["interrupt_consumed"])
                    first_newborn = task["role"] != "L" and not task["newborn"]
                    tentative_owned_birth = first_newborn
                    if task["stopped"] or task["termination"] or not (initial_interrupt or first_newborn):
                        self.unidentified_birth = True
        try:
            return super().consume(event)
        except legacy.EntryError:
            # Only a successfully admitted child-first join can discharge its
            # already-acquired identity. A failed joining observation retains
            # an unresolved identity obligation even if that PID is removed.
            if tentative_owned_birth:
                self.unidentified_birth = True
            raise

    @staticmethod
    def _phase(task):
        role = task["role"]
        if role == "L":
            return "helper" if task["execs"] == 0 else \
                "launcher_setup" if task["clone_result"] is None else "monitor_setup"
        if role == "R":
            return "namespace_setup" if task["clone_result"] is None else "reaper_setup"
        _need(role == "T", "unjoined_role")
        return "target_setup"

    @staticmethod
    def _credentials(status):
        ids = tuple(tuple(status.get(key, "").split()) for key in ("Uid", "Gid"))
        _need(all(len(row) == 4 and len(set(row)) == 1
                  and re.fullmatch(r"[1-9][0-9]{0,9}", row[0])
                  and int(row[0]) < (1 << 32) - 1 for row in ids), "namespace_credentials")
        return ids

    def _identity(self, pid, raw, *, stopped=False, traced=False):
        try:
            info, status = super()._identity(pid, raw, stopped=stopped, traced=traced)
        except legacy.EntryError:
            raise
        except ValueError:
            # Oversized proc integers can fail conversion before the normal
            # vector checks. Keep the first failure and outstanding cleanup.
            raise legacy.EntryError("native_namespace_identity_number") from None
        # One thread per role, one new PID namespace at L -> R. R -> T
        # stays in that namespace. Resolve child-first stops from the parent
        # already known to the trace, before a role has been assigned.
        parent = info["ppid"]
        if parent == self.observer_pid:
            role = "L"
        elif parent == self.roles.get("L"):
            role = "R"
        else:
            _need(parent == self.roles.get("R"), "namespace_parent")
            role = "T"
        pids = status.get("NSpid", "").split()
        _need(len(pids) == (1 if role == "L" else 2) and pids[0] == str(pid)
              and status.get("NStgid", "").split() == pids
              and all(re.fullmatch(r"[1-9][0-9]{0,9}", n) and int(n) <= 2147483647
                      for n in pids), "namespace_pid_vector")
        if role == "R":
            _need(pids[1] == "1", "namespace_reaper_pid")
        elif role == "T":
            _need(pids[1] != "1", "namespace_target_pid")
        # No --uid, --gid or devpts selection. The proc reader stays in
        # the observer's namespace across both user namespace transitions.
        ids = self._credentials(status)
        if self._launcher_ids is None:
            _need(role == "L" and not self.tasks, "namespace_launcher_missing")
            self._launcher_ids = ids
        _need(ids == self._launcher_ids, "namespace_credentials_changed")
        if "pidfd_info" in raw:
            # The existing authored pidfd samples carry the outer PID.
            # If a suffix is present, bind the entire vector to proc status.
            lines = legacy._unhex(raw["pidfd_info"]).decode("ascii").splitlines()
            vectors = [line.partition(":")[2].split() for line in lines if line.startswith("NSpid:")]
            _need(len(vectors) == 1 and vectors[0] in ([str(pid)], pids), "namespace_pidfd")
        sample = (role, parent, info["starttime"], tuple(pids))
        _need(self._namespace_samples.setdefault(pid, sample) == sample, "namespace_identity_changed")
        return info, status

    def _own(self, event):
        super()._own(event)
        self._progress(self.tasks[event["pid"]])

    def _join(self):
        super()._join()
        for task in self.tasks.values():
            if task["role"] == "R":
                parent = self.tasks.get(task["parent"])
                if parent is not None:
                    source, target = self._progress(parent), self._progress(task)
                    for name in ("lifecycle_fd", "child_wait_fd"):
                        if target[name] is None:
                            target[name] = source[name]

    def _entry(self, event, task, info, status):
        phase = self._phase(task)
        progress = self._progress(task)
        number, args = info["number"], info["args"]
        if phase == "namespace_setup" and progress["barrier_closed"]:
            # The selected source enters the first drop loop directly after
            # the child barrier and the second directly after userns creation.
            # An unrelated syscall cannot split a not-yet-completed pass.
            pass_index = 1 if progress["userns_entered"] else 0
            if not _capability_pass_complete(progress, pass_index):
                _need(number == 157 and args[0] == 24,
                      "cap_drop_first_pass_incomplete" if pass_index == 0
                      else "cap_drop_second_pass_incomplete")
        token = validate_native_call(role=task["role"], phase=phase, number=number,
            args=args, event=event, progress=progress)
        _need(number in PHASE_CALLS[phase], "syscall_outside_selected_phase")
        if phase != "helper" and number == 157 and token is None:
            _need(args[0] in (1, 22), "prctl_outside_selected_source")
            if args[0] == 1:
                _need(args[1:5] == (9, 0, 0, 0), "parent_death_signal")
        if number == 56:
            if task["role"] == "L":
                _need(progress["launcher_nnp"] and progress["launcher_wait"]
                      and progress["lifecycle_fd"] is not None and progress["child_wait_fd"] is not None,
                      "first_clone_source_prefix")
            elif task["role"] == "R":
                _need(progress["extra_userns_denied"] and progress["umask_restored"]
                      and progress["pivot_count"] == 2 and progress["dumpable_count"] == 1,
                      "second_clone_source_prefix")
        if token is None:
            return super()._entry(event, task, info, status)
        if task["exec_exit_pending"]:
            task["exec_exit_pending"] = False
        if task["newborn_return"]:
            task["entry"] = None
            task["newborn_return"] = False
        _need(task["entry"] is None and not task["r_park"] and not task["terminal_exec"]
              and not progress["l_park"], "extension_entry_order")
        if token["kind"] == "launcher_nnp":
            _need(task["guard"] and int(status["NoNewPrivs"]) == 1, "launcher_nnp_inherited_state")
        elif token["kind"] == "cap_drop":
            _need(progress["barrier_read"] and progress["barrier_closed"], "cap_drop_before_barrier")
            key = (task["pid"], token["pass"])
            previous = self._capability_last_exit.get(key)
            _need(previous is None if token["cap"] == 0 else
                  previous == token["capabilities_before"], "cap_drop_between_calls_changed")
        elif token["kind"] in ("barrier_write", "barrier_read"):
            self._barrier_entry(event, task, token["kind"], args)
        task["entry"], task["entry_ip_sp"] = (number, args), (info["ip"], info["sp"])
        task["native_pending"] = token
        if token["kind"] == "monitor_poll":
            progress["l_park"] = True

    def _exit(self, event, task, info, regs, status):
        token = task.get("native_pending")
        if token is None:
            return super()._exit(event, task, info, regs, status)
        _need(task["entry"] is not None, "extension_return_without_entry")
        number, args = task["entry"]
        _need(regs[15] == number and tuple(regs[index] for index in (14, 13, 12, 7, 9, 8)) == args,
              "extension_return_register_binding")
        _need(token["kind"] != "monitor_poll", "monitor_park_restarted")
        if token["kind"] in ("barrier_write", "barrier_read"):
            handoff = self._barrier_handoff
            if token["kind"] == "barrier_write":
                _need(handoff["write_resume_seq"] is not None
                      and handoff["write_resume_seq"] < event["seq"]
                      and handoff["write_return_seq"] is None,
                      "child_barrier_write_not_dispatched")
                if info["result"] != 8 or info["error"] != 0:
                    handoff["write_failed"] = True
            elif info["result"] == 8 and info["error"] == 0:
                _need(handoff["write_resume_seq"] is not None
                      and handoff["write_resume_seq"] < event["seq"]
                      and handoff["read_entry_seq"] is not None
                      and handoff["read_return_seq"] is None and not handoff["write_failed"],
                      "child_barrier_read_before_write_dispatch")
        apply_native_return(token, result=info["result"], error=info["error"], event=event,
                            progress=self._progress(task))
        if token["kind"] == "cap_drop":
            self._capability_last_exit[(task["pid"], token["pass"])] = _capability_status(
                event, "cap_drop_exit_capabilities")
        if token["kind"] in ("barrier_write", "barrier_read"):
            self._barrier_handoff["write_return_seq" if token["kind"] == "barrier_write"
                                  else "read_return_seq"] = event["seq"]
        if token["kind"] == "launcher_nnp":
            _need(int(status["NoNewPrivs"]) == 1, "launcher_nnp_return_state")
        task["native_pending"] = None
        task["entry"] = task["entry_ip_sp"] = None

    def _wait(self, event):
        existing = self.tasks.get(event["pid"])
        if existing is not None and event["status"] & 0x7F == 0x7F:
            # A rejected new stop must not leave the previous stop's identity
            # available for a subsequently supplied snapshot.
            self._progress(existing)["last_stop_seq"] = None
        super()._wait(event)
        task = self.tasks.get(event["pid"])
        if task is not None and task["stopped"] and event["status"] & 0x7F == 0x7F:
            self._progress(task)["last_stop_seq"] = event["seq"]

    def can_resume(self, pid, request="syscall"):
        if pid in self.tasks and self._progress(self.tasks[pid])["l_park"]:
            return False
        return super().can_resume(pid, request)

    def _subset_ready(self):
        if set(self.roles) != {"L", "R", "T"}:
            return False
        lp = self._progress(self.tasks[self.roles["L"]])
        rp = self._progress(self.tasks[self.roles["R"]])
        handoff = self._barrier_handoff
        return bool(handoff["write_return_seq"] is not None and handoff["read_return_seq"] is not None
            and not handoff["write_failed"]
            and lp["l_park"] and lp["launcher_nnp"] and lp["launcher_wait"]
            and lp["barrier_written"] and lp["barrier_closed"] and lp["dumpable_count"] == 1
            and rp["extra_userns_denied"] and rp["umask_restored"]
            and rp["pivot_count"] == 2 and rp["dumpable_count"] == 1
            and _capability_pass_complete(rp, 0) and _capability_pass_complete(rp, 1)
            and rp["barrier_read"] and rp["barrier_closed"])

    def _control_ready(self):
        return super()._control_ready() and self._subset_ready()

    def snapshot_context(self):
        """Return a detached view of consumed stop identities, never a verdict."""
        result = {}
        for role in ("L", "R", "T"):
            if role in self.roles:
                task = self.tasks[self.roles[role]]
                progress = self._progress(task)
                result[role] = {"role": role, "pid": task["pid"], "pidfd": task["pidfd"],
                    "starttime": task["starttime"], "stop_seq": progress["last_stop_seq"],
                    "stopped": bool(task["stopped"]), "terminal": bool(task["terminal_exec"]),
                    "r_park": bool(task["r_park"]), "l_park": bool(progress["l_park"]),
                    "phase": self._phase(task)}
        return copy.deepcopy(result)

    def finish(self):
        transition_failed = self.first_failure is not None
        result = super().finish()
        reaper = self.tasks.get(self.roles.get("R"))
        progress = None if reaper is None else self._progress(reaper)
        result["selected_capability_iterations_complete"] = bool(
            not transition_failed and progress is not None
            and _capability_pass_complete(progress, 0) and _capability_pass_complete(progress, 1))
        result["native_transition_subset_complete"] = bool(result["complete"] and self._subset_ready())
        result["native_transition_complete"] = False
        result["native_source_closure_complete"] = False
        result["native_execution_ready"] = False
        result["missing_native_obligations"] = list(MISSING_NATIVE_OBLIGATIONS)
        result["source_transitions"] = {role: copy.deepcopy(self._progress(self.tasks[pid]))
                                        for role, pid in sorted(self.roles.items())}
        return result


def analyze_native_events(events, *, request, payloads, observer_pid, stdout_bytes=b"", stderr_bytes=b""):
    """Reconstruct one authored transition subset; never collect or relabel it."""
    _need(type(events) in (list, tuple) and len(events) <= legacy.LIMITS["events"], "event_count")
    _need(type(stdout_bytes) is bytes and type(stderr_bytes) is bytes, "output_type")
    state = NativeTransitionState(request, payloads, observer_pid)
    if len(stdout_bytes) > legacy.LIMITS["stdout_bytes"] or len(stderr_bytes) > legacy.LIMITS["stderr_bytes"]:
        state._fail(0, "native_output_budget")
    for event in events:
        try:
            state.consume(event)
        except legacy.EntryError:
            pass
    return state.finish()
