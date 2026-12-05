"""Offline audit correlation. All kernel journal input is authored test data."""
import copy
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import collect_b2_exec_audit_v1 as audit


BOOT = "f16498553906428eb43a21638e00ec61"
OFFSET = 1_790_000_000 * audit.NS
WINDOW = (100 * audit.NS, 100 * audit.NS + 800_000)
PID = 300
SOURCE = "a" * 40


def sha(data):
    return hashlib.sha256(data).hexdigest()


def original():
    stat_line = b"300 (worker) t " + b"0 " * 18 + b"888 0"
    status = b"Pid:\t300\nTracerPid:\t221\n"
    header = b"\x00\x00\x00" + struct.pack("<IQQ", 0xc000003e, 128, 512)
    entry = b"\x01" + header + struct.pack("<7Q", 322, 3, 4097, 0, 0, 4096, 0)
    end = b"\x02" + header + struct.pack("<qB", -13, 1)
    raw = dict(stat=stat_line.hex(), status=status.hex(), syscall_info=end.hex())
    lo, hi = WINDOW
    events = [
        dict(op="wait", seq=2, pid=PID, t_ns=lo, raw={"syscall_info": entry.hex()},
             memory=[{"address": 4097, "hex": "00"}]),
        dict(op="resume", seq=3, pid=PID, t_ns=lo + 100),
        dict(op="wait", seq=4, pid=PID + 1, t_ns=lo + 200, raw={}),
        dict(op="wait", seq=5, pid=PID, t_ns=hi + 100, raw=raw),
    ]
    q = dict(record_type="required_gate_idempotence_containment_task_guard_qualification_v1",
             environment={"boot_id": BOOT}, observer={"pid": 221},
             probe={"sha256": sha(b"probe"), "hex": b"probe".hex()},
             cases=[dict(case_id=20, failure="containment_guard_qualification_exec_failed",
                         started_ns=lo - 1000, finished_ns=hi + 1000, events=events)])
    def obs(text):
        return {"status": "captured", "hex": text.encode().hex()}
    diag = dict(record_type="containment_guard_exec_access_diagnostic_v1", pid=PID,
                case_id=20, result=-13, errno=13, diagnostic_only=True, qualifies_attempt=False,
                authority_effect="none", observer_pid=221, probe_sha256=sha(b"probe"),
                starttime=888, captured_ns=hi, syscall_info_hex=end.hex(),
                stat_sha256=sha(stat_line), status_sha256=sha(status),
                observations={"attr/apparmor/current": obs(audit.PROFILE + " (enforce)\n"),
                              "fd/3": obs(audit.OBJECT + " (deleted)")})
    return diag, q


def row():
    message = (f'audit: type=1400 audit(1790000100.000:100): apparmor="DENIED" '
               f'operation="exec" profile="{audit.PROFILE}" name="{audit.OBJECT}" '
               'pid=300 requested_mask="x" denied_mask="x" comm="private-comm"')
    return {"_BOOT_ID": BOOT, "_TRANSPORT": "kernel", "SYSLOG_FACILITY": "0",
            audit.SOURCE_TIME: str(WINDOW[0] // 1000 + 200), "MESSAGE": message}


def test_one_bound_denial_is_minimized():
    d, q = original()
    window = audit.selected_window(d, q, BOOT)
    assert window == WINDOW
    report = audit.correlate([row()], window, OFFSET, PID)
    assert report["status"] == "matching_denial_recorded"
    assert report["event"]["audit_serial"] == 100
    assert "private-comm" not in json.dumps(report)
    assert "MESSAGE" not in report["event"]
    item = row()
    item["MESSAGE"] = item["MESSAGE"].replace(f'"{audit.OBJECT}"',
                                               (audit.OBJECT + " (deleted)").encode().hex().upper())
    assert audit.correlate([item], window, OFFSET, PID)["status"] == "matching_denial_recorded"


@pytest.mark.parametrize("field,old,new", [
    ("MESSAGE", "pid=300", "pid=301"), ("MESSAGE", "DENIED", "ALLOWED"),
    ("MESSAGE", 'operation="exec"', 'operation="open"'), ("MESSAGE", audit.PROFILE, "other"),
    ("MESSAGE", audit.OBJECT, audit.OBJECT + "-other"), ("MESSAGE", 'denied_mask="x"', 'denied_mask="r"'),
    ("MESSAGE", 'requested_mask="x"', 'requested_mask="r"'), ("MESSAGE", "1790000100", "1790000099"),
    ("MESSAGE", "type=1400", "type=1300"), ("MESSAGE", "audit: ", "fake: audit: "),
    (audit.SOURCE_TIME, "100000200", "100001200"),
])
def test_wrong_audit_context_does_not_match(field, old, new):
    item = row()
    item[field] = item[field].replace(old, new)
    assert audit.correlate([item], WINDOW, OFFSET, PID)["status"] == "cause_unresolved"


def test_missing_ambiguous_or_malformed_rows():
    assert audit.correlate([], WINDOW, OFFSET, PID)["reason"] == "no_matching_record"
    assert audit.correlate([row(), row()], WINDOW, OFFSET, PID)["reason"] == "multiple_matches"
    for suffix in (" pid=300", ' broken"'):
        item = row()
        item["MESSAGE"] += suffix
        with pytest.raises(audit.Unavailable):
            audit.correlate([item], WINDOW, OFFSET, PID)


@pytest.mark.parametrize("matches,expected_status", [
    (0, "cause_unresolved"), (1, "matching_denial_recorded"), (2, "cause_unresolved")
])
def test_counts_distinguish_returned_in_window_and_matching_rows(matches, expected_status):
    # This source microsecond begins at the upper endpoint but extends past it.
    outside = {**row(), audit.SOURCE_TIME: str(WINDOW[1] // 1000)}
    unrelated = {**row(), "MESSAGE": "unrelated private kernel message"}
    rows = [outside, unrelated] + [row() for _ in range(matches)]
    report = audit.correlate(rows, WINDOW, OFFSET, PID)
    assert report["journal_rows_returned"] == matches + 2
    assert report["source_window_rows"] == matches + 1
    assert report["matching_rows"] == matches
    assert report["status"] == expected_status
    assert "unrelated private kernel message" not in json.dumps(report)


@pytest.mark.parametrize("place,key,value", [
    ("diag", "case_id", 19), ("diag", "result", 0), ("diag", "errno", 1), ("diag", "pid", 301),
    ("diag", "observer_pid", 200), ("diag", "starttime", 889), ("diag", "stat_sha256", "9" * 64),
    ("diag", "status_sha256", "0" * 64), ("diag", "probe_sha256", "1" * 64),
    ("diag", "syscall_info_hex", "00"), ("diag", "captured_ns", WINDOW[0] - 1),
    ("diag", "qualifies_attempt", True), ("probe", "hex", "aa"),
    ("environment", "boot_id", "0" * 32), ("case", "failure", "unrelated"),
    ("obs", "fd/3", {"status": "unavailable"}), ("obs", "attr/apparmor/current", {"status": "unavailable"}),
    ("entry", "memory", []),
])
def test_trace_and_original_diagnostic_must_agree(place, key, value):
    d, q = original()
    c = q["cases"][0]
    targets = {"diag": d, "probe": q["probe"], "environment": q["environment"], "case": c,
               "obs": d["observations"], "entry": c["events"][0]}
    targets[place][key] = value
    with pytest.raises(audit.Unavailable):
        audit.selected_window(d, q, BOOT)


def test_intervening_stop_or_repeated_pair_is_ambiguous():
    for duplicate in (False, True):
        d, q = original()
        events = q["cases"][0]["events"]
        if duplicate:
            events.extend(copy.deepcopy(events))
        else:
            events[2]["pid"] = PID
        with pytest.raises(audit.Unavailable):
            audit.selected_window(d, q, BOOT)


@pytest.mark.parametrize("field,value", [("_BOOT_ID", "0" * 32), ("_TRANSPORT", "syslog"),
                         ("SYSLOG_FACILITY", "1"), (audit.SOURCE_TIME, "unknown"), ("MESSAGE", None)])
def test_journal_rejects_wrong_provenance_or_missing_data(monkeypatch, field, value):
    data = row()
    data[field] = value
    def fake(args, **kwargs):
        assert args[0] == "/usr/bin/journalctl" and "--boot=" + BOOT in args
        assert "GH_TOKEN" not in kwargs["env"] and kwargs["timeout"] == 8
        kwargs["stdout"].write(json.dumps(data).encode() + b"\n")
        return subprocess.CompletedProcess(args, 0)
    monkeypatch.setattr(audit.subprocess, "run", fake)
    with pytest.raises(audit.Unavailable):
        audit.journal(BOOT, (0, 1))


@pytest.mark.parametrize("size,rows,rc", [(audit.LIMIT + 1, 0, 0), (0, 65, 0), (0, 0, 1)])
def test_journal_limits_and_reader_failures(monkeypatch, size, rows, rc):
    def fake(args, **kwargs):
        kwargs["stdout"].write(b"x" * size + (json.dumps(row()).encode() + b"\n") * rows)
        return subprocess.CompletedProcess(args, rc)
    monkeypatch.setattr(audit.subprocess, "run", fake)
    with pytest.raises(audit.Unavailable):
        audit.journal(BOOT, (0, 1))


def invoke(monkeypatch, tmp_path, mode):
    args = ["collect_b2_exec_audit_v1", mode, "--packet", str(tmp_path), "--out", str(tmp_path)]
    monkeypatch.setattr(sys, "argv", args)
    rc = audit.main()
    return rc, json.loads((tmp_path / (mode + ".json")).read_text())


@pytest.fixture
def packet(tmp_path):
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    d, q = original()
    q["environment"]["boot_id"] = boot
    for name, obj in [("workflow-start.json", {"repository": "HKati/pulse-release-gates-0.1",
                        "source_commit": SOURCE, "run_attempt": 1, "run_id": 12}),
                      ("logs/native-attempt.stderr", d), ("attempt/qualification.json", q)]:
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(obj))
    return tmp_path


@pytest.mark.parametrize("rows", [[], OSError(), subprocess.TimeoutExpired("journalctl", 8)])
def test_empty_or_inaccessible_preflight_stops_before_review(monkeypatch, packet, rows):
    def read(*_):
        if isinstance(rows, Exception):
            raise rows
        return rows
    monkeypatch.setattr(audit, "journal", read)
    rc, report = invoke(monkeypatch, packet, "preflight")
    assert rc == 1 and report["status"] == "evidence_unavailable" and report["qualifies_attempt"] is False


@pytest.mark.parametrize("scenario", ["match", "empty", "offset", "source", "missing", "oversize",
                                      "symlink", "success", "not_reached", "malformed", "query_failed"])
def test_preflight_and_collection_lifecycle(monkeypatch, packet, scenario):
    def read(boot, window=None):
        if window:
            assert window == (1790000099, 1790000103)
            if scenario == "malformed":
                valid = row()
                return [valid, {**valid, "MESSAGE": valid["MESSAGE"] + " pid=300"}]
            if scenario == "query_failed":
                raise OSError("query unavailable")
        return [] if window and scenario == "empty" else [row()]
    monkeypatch.setattr(audit, "journal", read)
    monkeypatch.setattr(audit, "clock_offset", lambda: OFFSET)
    rc, pre = invoke(monkeypatch, packet, "preflight")
    assert rc == 0 and pre["status"] == "kernel_journal_readable"
    assert not {"journal_rows_returned", "source_window_rows", "matching_rows"}.intersection(pre)
    path = packet / "logs/native-attempt.stderr"
    if scenario in ("success", "not_reached"):
        qual = packet / "attempt/qualification.json"
        q = json.loads(qual.read_text())
        q["cases"][0]["failure"] = None
        if scenario == "not_reached":
            q["cases"].clear()
        qual.write_text(json.dumps(q))
        path.unlink()
    elif scenario == "offset":
        monkeypatch.setattr(audit, "clock_offset", lambda: OFFSET + 1_000_000)
    elif scenario == "source":
        pre["run_id"] += 1
        (packet / "preflight.json").write_text(json.dumps(pre))
    elif scenario == "missing":
        path.unlink()
    elif scenario == "oversize":
        path.write_bytes(b"a" * 4097)
    elif scenario == "symlink":
        path.unlink()
        path.symlink_to(packet / "workflow-start.json")
    rc, report = invoke(monkeypatch, packet, "collect")
    assert rc == 0 and report["authority_effect"] == "none" and report["qualifies_attempt"] is False
    assert report["status"] == {"match": "matching_denial_recorded", "empty": "cause_unresolved",
                                "success": "not_applicable", "not_reached": "not_applicable"}.get(
        scenario, "evidence_unavailable")
    counts = (report["journal_rows_returned"], report["source_window_rows"], report["matching_rows"])
    expected_counts = {"match": (1, 1, 1), "empty": (0, 0, 0), "malformed": (2, 2, None)}
    assert counts == expected_counts.get(scenario, (None, None, None))
    if scenario == "malformed":
        assert report["reason"] == "duplicate_audit_field" and "event" not in report
    if scenario == "match":
        assert report["diagnostic_sha256"] == sha(path.read_bytes())


def test_workflow_order_artifact_and_helper_identity():
    workflow = next((ROOT / ".github/workflows").glob("*task_guard_acquisition_v1.yml"))
    steps = yaml.load(workflow.read_text(), Loader=yaml.BaseLoader)["jobs"]["acquire"]["steps"]
    by_id = {s["id"]: i for i, s in enumerate(steps) if "id" in s}
    assert by_id["checkout"] < by_id["audit_preflight"] < by_id["prepare"] < by_id["review"]
    assert by_id["acquire"] < by_id["verify"] < by_id["audit_collect"]
    helper_hash = sha(Path(audit.__file__).read_bytes())
    for name in ("audit_preflight", "audit_collect"):
        step = steps[by_id[name]]
        assert helper_hash in step["run"] and "GH_TOKEN" not in step.get("env", {})
    assert "always()" not in steps[by_id["prepare"]].get("if", "")
    upload = next(s for s in steps if "exec-audit" in s.get("with", {}).get("name", ""))
    assert upload["with"]["path"].endswith("/*.json")
    assert "always()" in upload["if"] and upload["with"]["overwrite"] == "false"
