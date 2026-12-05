"""Read-only kernel-journal diagnostics for the retained B2 case-20 exec refusal."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import struct
import subprocess
import tempfile
import time
import uuid


LIMIT = 256 * 1024
MAX_ROWS = 64
NS = 1_000_000_000
OBJECT = "/memfd:pulse-containment-task-guard-v0"
PROFILE = "unprivileged_userns"
SOURCE_TIME = "_SOURCE_MONOTONIC_TIMESTAMP"
HEADER = re.compile(r'(?:audit: )?type=1400 audit\(([0-9]{1,12})\.([0-9]{3}):([0-9]{1,20})\):\s+')
TOKEN = re.compile(r'([a-zA-Z_][a-zA-Z0-9_]*)=("[^"\r\n]*"|[^\s"]+)(?:\s+|$)')


class Unavailable(ValueError):
    """A fixed, publishable reason for missing or ambiguous evidence."""


def require(value, reason):
    if not value:
        raise Unavailable(reason)


def json_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate_json_field")
        result[key] = value
    return result


def bounded_file(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        require(stat.S_ISREG(os.fstat(fd).st_mode), "invalid_input_file")
        data = stream.read(limit + 1)
    require(len(data) <= limit, "input_size_limit")
    return data


def clock_offset():
    before = time.monotonic_ns()
    wall = time.time_ns()
    after = time.monotonic_ns()
    require(after - before <= 200_000, "clock_sample_uncertain")
    return wall - (before + after) // 2


def journal(boot, window=None):
    fields = ["_BOOT_ID", "_TRANSPORT", "SYSLOG_FACILITY", SOURCE_TIME]
    args = ["/usr/bin/journalctl", "--quiet", "--no-pager", "--output=json", "--boot=" + boot]
    if window is None:
        args += ["--lines=1"]
    else:
        since, until = window
        fields.append("MESSAGE")
        args += ["--since=@" + str(since), "--until=@" + str(until), "--lines=" + str(MAX_ROWS + 1)]
    args += ["--output-fields=" + ",".join(fields), "_TRANSPORT=kernel", "SYSLOG_FACILITY=0"]

    def limit_output():
        resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT + 1, LIMIT + 1))

    with tempfile.TemporaryFile() as output:
        result = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL,
                                env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, timeout=8,
                                preexec_fn=limit_output, check=False)
        require(result.returncode == 0 and output.tell() <= LIMIT, "journal_unavailable_or_limited")
        output.seek(0)
        lines = output.read().splitlines()
    require(len(lines) <= MAX_ROWS, "journal_row_limit")
    rows = [json.loads(line, object_pairs_hook=json_object) for line in lines]
    for row in rows:
        require(row["_BOOT_ID"] == boot and row["_TRANSPORT"] == "kernel"
                and row["SYSLOG_FACILITY"] == "0" and re.fullmatch(r"[0-9]{1,18}", row[SOURCE_TIME]),
                "journal_origin_or_timestamp_unavailable")
        if window is not None:
            require(isinstance(row.get("MESSAGE"), str), "incomplete_message")
    return rows


def selected_window(d, q, boot):
    reason = "selected_refusal_unbound"
    require(q["record_type"] == "required_gate_idempotence_containment_task_guard_qualification_v1"
            and uuid.UUID(q["environment"]["boot_id"]).hex == boot, reason)
    require(d["record_type"] == "containment_guard_exec_access_diagnostic_v1"
            and d["case_id"] == 20 and d["result"] == -13 and d["errno"] == 13
            and d["diagnostic_only"] is True and d["qualifies_attempt"] is False
            and d["authority_effect"] == "none" and d["observer_pid"] == q["observer"]["pid"]
            and re.fullmatch("[0-9a-f]{64}", d["probe_sha256"])
            and d["probe_sha256"] == q["probe"]["sha256"]
            and d["probe_sha256"] == hashlib.sha256(bytes.fromhex(q["probe"]["hex"])).hexdigest(), reason)
    cases = [c for c in q["cases"] if c["case_id"] == 20]
    require(len(cases) == 1 and cases[0]["failure"] == "containment_guard_qualification_exec_failed", reason)
    obs = d["observations"]
    for key, value in (("attr/apparmor/current", PROFILE + " (enforce)\n"), ("fd/3", OBJECT + " (deleted)")):
        require(obs[key]["status"] == "captured" and bytes.fromhex(obs[key]["hex"]) == value.encode(), reason)
    pid = d["pid"]
    require(type(pid) is int and pid > 0, reason)
    stops = [e for e in cases[0]["events"] if e.get("pid") == pid and e["op"] == "wait"]
    windows = []
    for entry, end in zip(stops, stops[1:]):
        raw = end.get("raw", {})
        if raw.get("syscall_info") != d["syscall_info_hex"]:
            continue
        exit_info = bytes.fromhex(raw["syscall_info"])
        entry_info = bytes.fromhex(entry.get("raw", {}).get("syscall_info", ""))
        if (len(exit_info) != 33 or len(entry_info) != 80
                or exit_info[:8] != bytes.fromhex("020000003e0000c0")
                or entry_info[:8] != bytes.fromhex("010000003e0000c0")
                or struct.unpack_from("<qB", exit_info, 24) != (-13, 1)):
            continue
        nr, fd, path, _, _, flags, _ = struct.unpack_from("<7Q", entry_info, 24)
        if (nr, fd, flags) != (322, 3, 4096) or {"address": path, "hex": "00"} not in entry["memory"]:
            continue
        proc = bytes.fromhex(raw["stat"])
        status = bytes.fromhex(raw["status"])
        if (hashlib.sha256(proc).hexdigest() != d["stat_sha256"]
                or hashlib.sha256(status).hexdigest() != d["status_sha256"]):
            continue
        require(int(proc.split(b" (", 1)[0]) == pid
                and int(proc.rsplit(b") ", 1)[1].split()[19]) == d["starttime"], reason)
        require(re.findall(rb"(?m)^Pid:\s*(\d+)$", status) == [str(pid).encode()]
                and re.findall(rb"(?m)^TracerPid:\s*(\d+)$", status) == [str(d["observer_pid"]).encode()], reason)
        lo, hi = entry["t_ns"], d["captured_ns"]
        require(0 < cases[0]["started_ns"] <= lo <= hi <= end["t_ns"] <= cases[0]["finished_ns"]
                and hi - lo <= NS, reason)
        windows.append((lo, hi))
    require(len(windows) == 1, reason)
    return windows[0]


def audit_event(message):
    head = HEADER.match(message)
    if head is None:
        return None
    fields = {}
    pos = head.end()
    while pos < len(message):
        token = TOKEN.match(message, pos)
        require(token is not None, "unparsed_audit_record")
        key, value = token.groups()
        require(key not in fields, "duplicate_audit_field")
        fields[key] = value
        pos = token.end()
    seconds, millis, serial = map(int, head.groups())
    return fields, seconds * NS + millis * 1_000_000, serial


def audit_string(raw):
    if raw.startswith('"') and raw.endswith('"'):
        return raw[1:-1]
    if re.fullmatch(r"(?:[A-Fa-f0-9]{2})+", raw):
        return bytes.fromhex(raw).decode("ascii", errors="replace")
    return raw


def correlate(rows, window, offset, pid, *, report=None):
    if report is None:
        report = {}
    lo, hi = window
    report.update(journal_rows_returned=len(rows), source_window_rows=None, matching_rows=None)
    window_rows = []
    for row in rows:
        source_us = int(row[SOURCE_TIME])
        # Require the entire source-time microsecond to lie inside the original interval.
        if lo <= source_us * 1000 <= (source_us + 1) * 1000 - 1 <= hi:
            window_rows.append((source_us, row))
    report["source_window_rows"] = len(window_rows)

    hits = []
    for source_us, row in window_rows:
        parsed = audit_event(row["MESSAGE"])
        if parsed is None:
            continue
        fields, audit_ns, serial = parsed
        if (fields.get("apparmor") != '"DENIED"' or fields.get("operation") != '"exec"'
                or fields.get("pid") != str(pid) or audit_string(fields.get("profile", "")) != PROFILE):
            continue
        if audit_string(fields.get("name", "")) not in (OBJECT, OBJECT + " (deleted)"):
            continue
        masks = [audit_string(fields.get(key, "")) for key in ("requested_mask", "denied_mask")]
        if not all(re.fullmatch("[acdiklmpruwx]{1,12}", mask) and "x" in mask for mask in masks):
            continue
        # audit(SECONDS.MMM:SERIAL) is rounded down to a millisecond.
        if audit_ns > hi + offset + 200_000 or audit_ns + 999_999 < lo + offset - 200_000:
            continue
        hits.append({"audit_serial": serial, "source_monotonic_us": source_us, "profile": PROFILE,
                     "object": audit_string(fields["name"]), "operation": "exec",
                     "pid": pid, "requested_mask": masks[0], "denied_mask": masks[1]})
    report["matching_rows"] = len(hits)
    if len(hits) == 1:
        report.update(status="matching_denial_recorded", event=hits[0])
    else:
        report.update(status="cause_unresolved", reason="multiple_matches" if hits else "no_matching_record")
    return report


def collect(packet, boot, before, report):
    qual = bounded_file(packet / "attempt/qualification.json", 64 * 1024 * 1024)
    report["qualification_sha256"] = hashlib.sha256(qual).hexdigest()
    q = json.loads(qual, object_pairs_hook=json_object)
    require(q["record_type"] == "required_gate_idempotence_containment_task_guard_qualification_v1"
            and uuid.UUID(q["environment"]["boot_id"]).hex == boot, "qualification_identity_mismatch")
    cases = [case for case in q["cases"] if case["case_id"] == 20]
    require(len(cases) <= 1, "ambiguous_case")
    if not cases or cases[0]["failure"] != "containment_guard_qualification_exec_failed":
        report.update(status="not_applicable", reason="no_recorded_case20_exec_failure")
        return
    diag = bounded_file(packet / "logs/native-attempt.stderr", 4096)
    report["diagnostic_sha256"] = hashlib.sha256(diag).hexdigest()
    d = json.loads(diag, object_pairs_hook=json_object)
    window = selected_window(d, q, boot)
    offset = clock_offset()
    require(abs(offset - before["wall_minus_monotonic_ns"]) <= 200_000, "wall_clock_offset_changed")
    query = ((window[0] + offset) // NS - 1, (window[1] + offset) // NS + 3)
    report.update(case_id=20, pid=d["pid"], starttime=d["starttime"], window_ns=list(window))
    correlate(journal(boot, query), window, offset, d["pid"], report=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preflight", "collect"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--packet", type=Path, required=True)
    args = parser.parse_args()
    report = {"diagnostic_only": True, "qualifies_attempt": False, "authority_effect": "none",
              "record_type": "b2_exec_audit_" + args.mode + "_v1"}
    if args.mode == "collect":
        report.update(journal_rows_returned=None, source_window_rows=None, matching_rows=None)
    try:
        origin = json.loads(bounded_file(args.packet / "workflow-start.json", 4096), object_pairs_hook=json_object)
        require(origin["repository"] == "HKati/pulse-release-gates-0.1" and origin["run_attempt"] == 1
                and type(origin["run_id"]) is int and origin["run_id"] > 0
                and re.fullmatch("[0-9a-f]{40}", origin["source_commit"]), "invalid_workflow_origin")
        boot = uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip()).hex
        report.update(boot_id=boot, run_id=origin["run_id"], run_attempt=1, source_commit=origin["source_commit"])
        if args.mode == "preflight":
            require(len(journal(boot)) == 1, "no_visible_kernel_sample")
            report.update(status="kernel_journal_readable", wall_minus_monotonic_ns=clock_offset())
        else:
            before = json.loads(bounded_file(args.out / "preflight.json", 4096), object_pairs_hook=json_object)
            require(before["status"] == "kernel_journal_readable" and all(before[k] == report[k]
                    for k in ("boot_id", "run_id", "run_attempt", "source_commit")), "preflight_mismatch")
            collect(args.packet, boot, before, report)
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError, subprocess.TimeoutExpired) as exc:
        report.update(status="evidence_unavailable", reason=str(exc) if isinstance(exc, Unavailable)
                      else "input_or_journal_unavailable")
    with (args.out / (args.mode + ".json")).open("x", encoding="utf-8") as stream:
        json.dump(report, stream, sort_keys=True)
        stream.write("\n")
    print(args.mode, report["status"], report.get("reason", ""))
    return int(args.mode == "preflight" and report["status"] != "kernel_journal_readable")


if __name__ == "__main__":
    raise SystemExit(main())
