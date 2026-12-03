"""Offline v1 observer regressions; no compiler, probe or native backend runs.

The legacy journal builder supplies independently authored raw events. The ELF
below is synthetic data, not a compiled or executed probe. A separate preserved
real failure is read unchanged from its original archive and stays incomplete.
"""
from __future__ import annotations

import copy
import ctypes
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))
import check_required_gate_idempotence_containment_task_guard_qualification_v1 as checker
import qualify_required_gate_idempotence_containment_task_guard_v1 as producer

OLD_ARCHIVE = ROOT / (
    "docs/compute/required_gate_idempotence_containment_task_guard_acquisition_v1/"
    "preservation/acquisition_47079421949_1.zip")
SIGSYS_PENDING = "0000000040000000"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


@lru_cache(maxsize=1)
def helpers():
    # Import definitions only. In particular, never request the legacy fixture
    # that compiles a C probe. Its authored journal/backend helpers perform no
    # OS execution and do not call the checker to decide what events to author.
    return load_module("guard_v1_authored_journal_helpers",
                       ROOT / "tests/test_required_gate_idempotence_containment_v0.py")


@pytest.fixture(autouse=True)
def prohibit_native(monkeypatch):
    def forbidden(*_args, **_kwargs):
        pytest.fail("v1 offline regression attempted native execution or networking")
    for owner, name in ((subprocess, "run"), (subprocess, "Popen"),
                        (os, "fork"), (os, "execve"), (ctypes, "CDLL"),
                        (socket, "socket"), (producer, "NativeBackend")):
        monkeypatch.setattr(owner, name, forbidden)


@pytest.fixture
def probe():
    """Author a structural ELF fixture as bytes; never save executable code."""
    raw = bytearray(0x22C0)
    raw[:16] = b"\x7fELF\x02\x01\x01" + b"\0" * 9
    struct.pack_into("<HHIQQQIHHHHHH", raw, 16,
        2, 62, 1, 0x401000, 64, 0x2200, 0, 64, 56, 3, 64, 3, 2)
    for index, row in enumerate((
        (1, 5, 0x1000, 0x401000, 0, 1, 1, 4096),
        (1, 4, 0x2000, 0x402000, 0, 272, 272, 4096),
        (0x6474E551, 6, 0, 0, 0, 0, 0, 16),
    )):
        struct.pack_into("<IIQQQQQQ", raw, 64 + index * 56, *row)
    raw[0x1000] = 0xCC
    raw[0x2000:0x2110] = checker.GUARD_BYTES
    names = b"\0.pulse_task_guard\0.shstrtab\0"
    raw[0x2120:0x2120 + len(names)] = names
    struct.pack_into("<IIQQQQIIQQ", raw, 0x2240,
        1, 1, 2, 0x402000, 0x2000, 272, 0, 0, 8, 0)
    struct.pack_into("<IIQQQQIIQQ", raw, 0x2280,
        names.index(b".shstrtab"), 3, 0, 0, 0x2120, len(names), 0, 0, 1, 0)
    return bytes(raw)


def status_change(event, **changes):
    lines = bytes.fromhex(event["raw"]["status"]).decode("ascii").splitlines()
    fields = dict(line.split(":", 1) for line in lines)
    for key, value in changes.items():
        if value is None:
            fields.pop(key, None)
        else:
            fields[key] = "\t" + str(value)
    event["raw"]["status"] = "".join(
        key + ":" + value + "\n" for key, value in fields.items()).encode("ascii").hex()


def journal(case_id, probe_bytes, *, pending=True, core=True):
    legacy = helpers()

    class FatalJournal(legacy._ContainmentGuardQualificationJournal):
        def killed(self, pid, *, number=57, args=(0,) * 6, arch=0xC000003E):
            self.enter(pid, number, args, arch=arch)
            if pending:
                stop = self.leave(pid, number, args, result=number, arch=arch)
                status_change(stop, Seccomp=3, SigPnd=SIGSYS_PENDING,
                              ShdPnd="0000000000000000")
            self.resume(pid)
            self.wait(pid, 31 | (128 if core else 0))

    return FatalJournal(case_id, probe_bytes).complete()


def resequence(events):
    return helpers()._containment_guard_qualification_resequence(events)


def fatal_index(events):
    return next(i for i, event in enumerate(events)
                if event["op"] == "wait" and b"Seccomp:\t3\n" in
                bytes.fromhex(event.get("raw", {}).get("status", "")))


def replay(authored, events=None, module=checker):
    state = module.TraceState(authored.case_id, authored.observer, authored.probe)
    for event in authored.events if events is None else events:
        state.consume(copy.deepcopy(event))
    return state


def scripted_backend(probe_bytes, *, pending=True):
    legacy = helpers()

    class Backend(legacy._ScriptedContainmentGuardQualificationBackend):
        def source_inventory(self):
            return checker.source_inventory()

        def begin_case(self, case_id, probe_bytes, emit, deadline):
            assert probe_bytes == self.probe
            self.begun.append(case_id)
            authored = journal(case_id, probe_bytes, pending=pending)
            self.events = copy.deepcopy(authored.events)
            self.emit = emit
            for operation in ("spawn", "seize", "interrupt"):
                assert self.events[0]["op"] == operation
                self._emit_next()
            return authored.root

    return Backend(probe_bytes)


@lru_cache(maxsize=2)
def _completed_record(probe_bytes, pending):
    backend = scripted_backend(probe_bytes, pending=pending)
    result = producer.qualify(
        probe_bytes=probe_bytes,
        expected_probe_sha256=checker.binding(probe_bytes)["sha256"],
        expected_environment_sha256=checker.binding(checker.canonical(backend.context()))["sha256"],
        acknowledgement=producer.ACKNOWLEDGEMENT, backend=backend)
    assert result["status"] == "completed", result["failure"]
    assert backend.begun == list(range(1, 22))
    return result


def completed_record(probe_bytes, *, pending=True):
    # Construct each complete suite through the real scripted producer once.
    # Mutation cases get independent records and still run the offline checker.
    return copy.deepcopy(_completed_record(probe_bytes, pending))


def verify(record, module=checker):
    raw = module.canonical(record)
    return module.verify_record(
        record_bytes=raw, expected_record_sha256=module.binding(raw)["sha256"],
        expected_probe_sha256=record["probe"]["sha256"],
        expected_environment_sha256=module.binding(module.canonical(record["environment"]))["sha256"])


def test_v1_is_explicit_and_v0_sources_and_guard_are_frozen(probe):
    legacy = helpers().containment_guard_qualification_checker()
    assert producer.checker is checker
    assert checker.RECORD_TYPE.endswith("_v1") and checker.PROFILE.endswith("_v1")
    assert checker.REPORT_TYPE.endswith("_verification_v1")
    assert len(checker.SOURCE_PATHS) == len(set(checker.SOURCE_PATHS)) == 14
    assert tuple(sorted(checker.SOURCE_PATHS)) == checker.SOURCE_PATHS
    for path in (legacy.CHECKER_PATH, legacy.PRODUCER_PATH, legacy.SCHEMA_PATH):
        raw = (ROOT / path).read_bytes()
        assert checker.FROZEN_SOURCES[path] == (len(raw), hashlib.sha256(raw).hexdigest())
    assert checker.GUARD_BYTES == legacy.GUARD_BYTES
    assert checker.LIMITS == legacy.LIMITS and checker.BOUNDARY == legacy.BOUNDARY
    assert checker.verify_probe_elf(probe, expected_probe_sha256=checker.binding(probe)["sha256"])[
        "guard_address"] == 0x402000


@pytest.mark.parametrize("pending", [False, True])
@pytest.mark.parametrize("case_id", range(1, 22))
def test_raw_case_roster_reconstructs_both_terminal_paths(probe, case_id, pending):
    authored = journal(case_id, probe, pending=pending)
    state = replay(authored)
    assert state.finished and state.drained and state.terminal_ready
    expected = (3 if case_id == 20 else 1) if pending and 2 <= case_id <= 20 else 0
    assert sum(task["fatal_stop"] == "terminal" for task in state.tasks.values()) == expected


@pytest.mark.parametrize("core", [False, True])
def test_sigsys_terminal_is_a_signal_not_an_exit_code(probe, core):
    assert replay(journal(2, probe, core=core)).finished


def test_pending_state_is_not_success_and_allows_exactly_one_resume(probe):
    authored = journal(2, probe)
    at = fatal_index(authored.events)
    state = replay(authored, authored.events[:at + 1])
    task = state.tasks[authored.root]
    assert task["fatal_stop"] == "stopped" and task["entry"] == (57, (0,) * 6, checker.ARCH)
    assert task["negative_location"] == (0x401100, 0x7FFFFFFFE000)
    assert not state.terminal_ready and not state.finished
    assert state.can_resume(authored.root, "syscall")
    assert not state.can_resume(authored.root, "cont")
    state.consume(authored.events[at + 1])
    assert task["fatal_stop"] == "resumed" and not state.can_resume(authored.root)
    assert not state.finished and not state.terminal_ready
    state.consume(authored.events[at + 2])
    assert task["fatal_stop"] == "terminal" and state.terminal_ready
    assert not state.finished  # Actual pidfd hangup and wait drain still required.


@pytest.mark.parametrize("fault", [
    "missing_pending", "shared_pending_only", "wrong_pending", "extra_pending",
    "malformed_pending", "duplicate_pending", "mode_filter", "mode_disabled", "wrong_mode",
    "no_nnp", "wrong_filter_count", "wrong_result", "error_return", "wrong_arch",
    "wrong_orig_nr", "wrong_argument", "wrong_ip", "wrong_sp", "reused_task", "wrong_tracer",
])
def test_fatal_stop_requires_complete_matching_raw_evidence(probe, fault):
    authored = journal(2, probe)
    events = copy.deepcopy(authored.events)
    event = events[fatal_index(events)]
    if fault == "missing_pending": status_change(event, SigPnd=None)
    elif fault == "shared_pending_only":
        status_change(event, SigPnd="0000000000000000", ShdPnd=SIGSYS_PENDING)
    elif fault == "wrong_pending": status_change(event, SigPnd="0000000000000100")
    elif fault == "extra_pending": status_change(event, SigPnd="0000000040010000")
    elif fault == "malformed_pending": status_change(event, SigPnd="0x40000000")
    elif fault == "duplicate_pending":
        event["raw"]["status"] += ("SigPnd:\t" + SIGSYS_PENDING + "\n").encode().hex()
    elif fault in ("mode_filter", "mode_disabled", "wrong_mode"):
        status_change(event, Seccomp={"mode_filter": 2, "mode_disabled": 0, "wrong_mode": 4}[fault])
    elif fault == "no_nnp": status_change(event, NoNewPrivs=0)
    elif fault == "wrong_filter_count": status_change(event, Seccomp_filters=1)
    elif fault == "wrong_tracer": status_change(event, TracerPid=999)
    elif fault == "reused_task":
        event["raw"]["stat"] = helpers()._containment_guard_qualification_stat(
            authored.root, authored.observer, start=99999).hex()
    else:
        info, regs = bytearray.fromhex(event["raw"]["syscall_info"]), bytearray.fromhex(event["raw"]["regs"])
        if fault == "wrong_result":
            struct.pack_into("<q", info, 24, 999)
            struct.pack_into("<Q", regs, 10 * 8, 999)
        elif fault == "error_return": info[32] = 1
        elif fault == "wrong_arch": struct.pack_into("<I", info, 4, 0x40000003)
        elif fault == "wrong_orig_nr": struct.pack_into("<Q", regs, 15 * 8, 58)
        elif fault == "wrong_argument": struct.pack_into("<Q", regs, 14 * 8, 1)
        elif fault in ("wrong_ip", "wrong_sp"):
            offset, register = (8, 16) if fault == "wrong_ip" else (16, 19)
            value = struct.unpack_from("<Q", info, offset)[0] + 8
            struct.pack_into("<Q", info, offset, value)
            struct.pack_into("<Q", regs, register * 8, value)
        event["raw"]["syscall_info"], event["raw"]["regs"] = info.hex(), regs.hex()
    with pytest.raises(checker.QualificationError):
        replay(authored, events)


@pytest.mark.parametrize("fault", [
    "missing_resume", "double_resume", "cont_resume", "injected_sigsys", "injected_sigchld",
    "second_exit", "next_entry", "exec_event", "birth_event", "event_stop", "signal_stop",
    "sigkill", "exit_zero", "exit_code_31", "high_terminal_bits", "other_signal", "early_normal_cleanup",
])
def test_pending_task_can_only_resume_once_and_terminate_naturally(probe, fault):
    authored = journal(2, probe)
    events = copy.deepcopy(authored.events)
    at = fatal_index(events)
    if fault == "missing_resume": del events[at + 1]
    elif fault == "double_resume": events.insert(at + 2, copy.deepcopy(events[at + 1]))
    elif fault == "cont_resume": events[at + 1]["request"] = "cont"
    elif fault == "injected_sigsys": events[at + 1]["signal"] = 31
    elif fault == "injected_sigchld": events[at + 1]["signal"] = 17
    elif fault in ("sigkill", "exit_zero", "exit_code_31", "high_terminal_bits", "other_signal"):
        events[at + 2]["status"] = {"sigkill": 9, "exit_zero": 0, "exit_code_31": 31 << 8,
                                    "high_terminal_bits": 0x1001F,
                                    "other_signal": 15}[fault]
    elif fault == "early_normal_cleanup":
        del events[at + 1:at + 3]
    else:
        replacement = copy.deepcopy(events[at - 2] if fault == "next_entry" else events[at])
        if fault != "second_exit" and fault != "next_entry":
            replacement["status"] = {"exec_event": 0x4057F, "birth_event": 0x1057F,
                "event_stop": 0x80057F, "signal_stop": 0x1F7F}[fault]
        events.insert(at + 2, replacement)
    with pytest.raises(checker.QualificationError):
        replay(authored, resequence(events))


@pytest.mark.parametrize("case_id", [1, 21])
def test_pending_shape_does_not_authorize_an_unselected_negative_case(probe, case_id):
    authored = journal(case_id, probe)
    events = copy.deepcopy(authored.events)
    # Change an ordinary post-install getpid exit into the fatal shape. Its
    # entry is not one of this case/role/stage's selected negative operations.
    candidate = next(event for event in reversed(events) if event["op"] == "wait"
                     and "syscall_info" in event.get("raw", {})
                     and bytes.fromhex(event["raw"]["syscall_info"])[0] == 2)
    raw = bytearray.fromhex(candidate["raw"]["syscall_info"])
    regs = bytearray.fromhex(candidate["raw"]["regs"])
    number = struct.unpack_from("<Q", regs, 15 * 8)[0]
    struct.pack_into("<q", raw, 24, number)
    struct.pack_into("<Q", regs, 10 * 8, number)
    raw[32] = 0
    candidate["raw"]["syscall_info"], candidate["raw"]["regs"] = raw.hex(), regs.hex()
    status_change(candidate, Seccomp=3, SigPnd=SIGSYS_PENDING)
    with pytest.raises(checker.QualificationError):
        replay(authored, events)


@pytest.mark.parametrize("pending", [False, True])
def test_real_v1_producer_scripted_suite_and_fresh_offline_replay_agree(probe, pending):
    record = completed_record(probe, pending=pending)
    assert record["evidence_origin"] == "scripted_test_backend"
    offline = load_module("guard_v1_independent_offline_checker", TOOLS / Path(checker.CHECKER_PATH).name)
    assert offline is not producer.checker
    report = verify(copy.deepcopy(record), offline)
    assert report["status"] == "accepted_scripted_guard_probe_record"
    assert report["complete_guard_probe_sequence_verified"] is True
    assert report["native_guard_probe_record_verified"] is False
    assert report["case_count"] == 21
    for name, value in checker.BOUNDARY.items():
        assert report[name] == value


def test_v1_schema_has_its_exact_record_identity_and_fourteen_source_paths(probe):
    import jsonschema
    record = completed_record(probe)
    schema = json.loads((ROOT / checker.SCHEMA_PATH).read_bytes())
    validator = jsonschema.Draft202012Validator(schema)
    validator.check_schema(schema)
    validator.validate(record)
    validator.validate(verify(record))
    old = copy.deepcopy(record)
    old["record_type"] = old["record_type"].replace("_v1", "_v0")
    with pytest.raises(jsonschema.ValidationError): validator.validate(old)
    with pytest.raises(checker.QualificationError): verify(old)


@pytest.mark.parametrize("fault", ["missing_terminal", "case_deadline", "suite_deadline", "missing_case",
                                    "source_substitution", "cleanup_sigkill"])
def test_full_record_cannot_promote_an_unfinished_or_unbound_pending_path(probe, fault):
    record = completed_record(probe)
    case = record["cases"][1]
    at = fatal_index(case["events"])
    if fault == "missing_terminal":
        del case["events"][at + 2]
        for index, event in enumerate(case["events"]): event["seq"] = index
    elif fault == "case_deadline":
        # Preserve event order but move the terminal/cleanup past five seconds.
        shift = 5_000_000_000
        for following in record["cases"][1:]:
            following["finished_ns"] += shift
            if following is not case: following["started_ns"] += shift
            for event in following["events"]:
                if following is not case or event["seq"] >= at + 2: event["t_ns"] += shift
        record["timing"]["finished_ns"] += shift
    elif fault == "suite_deadline": record["timing"]["finished_ns"] += 300_000_000_000
    elif fault == "missing_case": record["cases"].pop()
    elif fault == "source_substitution": record["sources"][0]["sha256"] = "0" * 64
    elif fault == "cleanup_sigkill":
        events = case["events"]
        pid = events[at]["pid"]
        terminal = copy.deepcopy(events[at + 2])
        terminal["status"] = 9
        cleanup = {"op": "cleanup_begin", "reason": "failure"}
        kill = {"op": "pidfd_signal", "pid": pid, "pidfd": 10,
                "signal": 9, "result": 0, "errno": 0}
        case["events"] = events[:at + 1] + [cleanup, kill, terminal] + events[at + 4:]
        for index, event in enumerate(case["events"]):
            event["seq"], event["t_ns"] = index, case["started_ns"] + index * 1000
        case["finished_ns"] = case["events"][-1]["t_ns"] + 1000
    with pytest.raises(checker.QualificationError): verify(record)


def test_original_real_sigkill_record_stays_incomplete_and_v0_identity(probe):
    assert OLD_ARCHIVE.is_file(), "The unchanged original acquisition archive must be preserved"
    with zipfile.ZipFile(OLD_ARCHIVE) as archive:
        raw = archive.read("attempt/qualification.json")
    legacy = helpers().containment_guard_qualification_checker()
    record = legacy.parse(raw)
    assert record["status"] == "incomplete" and len(record["cases"]) == 2
    assert record["failure"] == "containment_guard_qualification_negative_syscall_returned"
    report = legacy.verify_record(
        record_bytes=raw, expected_record_sha256=legacy.binding(raw)["sha256"],
        expected_probe_sha256=record["probe"]["sha256"],
        expected_environment_sha256=legacy.binding(legacy.canonical(record["environment"]))["sha256"])
    assert report["status"] == "preserved_incomplete"
    assert not report["complete_guard_probe_sequence_verified"]
    assert not report["native_guard_probe_record_verified"]
    with pytest.raises(checker.QualificationError): verify(record)
    # Replay the real v0 events with the proposed v1 observer solely as data.
    # It may recognize the intermediate stop; the observed cleanup SIGKILL
    # still cannot complete the new state machine.
    state = checker.TraceState(2, record["observer"]["pid"], bytes.fromhex(record["probe"]["hex"]))
    for event in record["cases"][1]["events"]: state.consume(event)
    assert state.failure and state.drained and not state.finished
    task = next(iter(state.tasks.values()))
    assert task["fatal_stop"] == "stopped" and task["terminal"] == [9]
    # Relabeling/re-hashing the native failed prefix does not supply missing
    # cases, a natural SIGSYS terminal, or a v1 source-bound native invocation.
    upgraded = copy.deepcopy(record)
    upgraded["record_type"], upgraded["profile"] = checker.RECORD_TYPE, checker.PROFILE
    upgraded["status"], upgraded["failure"] = "completed", None
    upgraded["sources"] = checker.source_inventory()
    upgraded["sources_after"] = copy.deepcopy(upgraded["sources"])
    with pytest.raises(checker.QualificationError): verify(upgraded)


def test_v0_checker_still_rejects_the_new_pending_stop_language(probe):
    authored = journal(2, probe)
    legacy = helpers().containment_guard_qualification_checker()
    with pytest.raises(legacy.QualificationError, match="negative_syscall_returned"):
        replay(authored, module=legacy)
