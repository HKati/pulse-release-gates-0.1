"""Replay four recorded syscall occurrences from B2 acquisition #7, offline."""
import argparse
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
import struct
import uuid
import zipfile


ARCHIVE_ID = 15934872075
ARCHIVE_BYTES = 26_085_262
ARCHIVE_SHA256 = "99651707e06595a071c3ddbee601c66cb0b7abc194a49eda3cc1f04824352515"
SOURCE = "b0d66e11c63dd96befcf5164079521188892a92a"
MEMBERS = {
    "workflow-start.json": "c4544397e7bafe6b01092616dc9cfef0aea4b60fa89eba6b9f005fbf3d159ec9",
    "attempt/qualification.json": "f20cdf4d676738bedb1557c16ef33123695b68ce7d977c4072454a03ea9a71a6",
    "logs/native-attempt.stdout": "43fbdfd2614a3aecd44736685ed5c12007eb227bb718a1e0cc1e563dd044a599",
    "logs/native-attempt.stderr": "dd705b6a513e0c805164f2319a8db70ae3e2679b9f3c5d48218a5404ed3ad58e",
}
SYSCALL_WAIT = 0x857f
EXEC_EVENT_WAIT = 0x4057f


@dataclass
class Occurrence:
    summary: dict
    first_four_args: list
    entry: dict
    exit_stop: dict


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_members(path):
    with path.open("rb") as source:
        data = source.read(ARCHIVE_BYTES + 1)
    require(len(data) == ARCHIVE_BYTES and digest(data) == ARCHIVE_SHA256,
            "acquisition artifact identity mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = {}
        for name, expected in MEMBERS.items():
            require(archive.namelist().count(name) == 1, "missing or repeated archive member")
            member = archive.read(name)
            require(digest(member) == expected, "archive member identity mismatch")
            members[name] = member
    return members


def task_identity(event, observer_pid):
    stat = bytes.fromhex(event["raw"]["stat"])
    status = bytes.fromhex(event["raw"]["status"]).decode("ascii")
    fields = dict(line.split(":", 1) for line in status.splitlines() if ":" in line)
    pid = event["pid"]
    require(int(stat.split(b" (", 1)[0]) == int(fields["Pid"]) == int(fields["Tgid"]) == pid,
            "stopped task identity mismatch")
    require(int(fields["TracerPid"]) == observer_pid, "observer identity mismatch")
    # Columns after the final comm delimiter start at proc stat field 3.
    return pid, int(stat.rsplit(b") ", 1)[1].split()[19])


def occurrence(case, entry_seq, exit_seq, syscall_nr, expected_result, observer_pid):
    events = [e for e in case["events"] if entry_seq <= e["seq"] <= exit_seq]
    entry, end = events[0], events[-1]
    require((entry["seq"], end["seq"]) == (entry_seq, exit_seq), "trace endpoints unavailable")
    task = task_identity(entry, observer_pid)
    waits = [e for e in events if e["op"] == "wait" and e["pid"] == task[0]]
    require(waits[0] is entry and waits[-1] is end and entry["t_ns"] < end["t_ns"],
            "syscall wait ordering mismatch")
    require(entry["status"] == end["status"] == SYSCALL_WAIT, "expected syscall stops")
    for middle in waits[1:-1]:
        require(middle["status"] == EXEC_EVENT_WAIT, "competing stop between entry and exit")
    require(all(task_identity(e, observer_pid) == task for e in waits), "task lifetime mismatch")
    raw_entry = bytes.fromhex(entry["raw"]["syscall_info"])
    raw_exit = bytes.fromhex(end["raw"]["syscall_info"])
    require(len(raw_entry) == 80 and raw_entry[:8] == bytes.fromhex("010000003e0000c0"),
            "expected x86-64 syscall entry")
    require(len(raw_exit) == 33 and raw_exit[:8] == bytes.fromhex("020000003e0000c0"),
            "expected x86-64 syscall exit")
    nr, *args = struct.unpack_from("<7Q", raw_entry, 24)
    result, is_error = struct.unpack_from("<qB", raw_exit, 24)
    require(nr == syscall_nr and (result, is_error) == (expected_result, int(expected_result < 0)),
            "original syscall number or result mismatch")
    summary = {"case_id": case["case_id"], "entry_seq": entry_seq, "exit_seq": exit_seq,
               "pid": task[0], "starttime_ticks": task[1], "syscall_nr": nr, "result": result}
    return Occurrence(summary, args[:4], entry, end)


def equal_slots(left, right):
    return [a == b for a, b in zip(left.first_four_args, right.first_four_args, strict=True)]


def bind_capture(capture, event, record, observer_pid):
    require((capture["case_id"], capture["pid"], capture["starttime"], capture["observer_pid"]) ==
            (record["case_id"], record["pid"], record["starttime_ticks"], observer_pid),
            "diagnostic task identity mismatch")
    raw = event["raw"]
    require(capture["syscall_info_hex"] == raw["syscall_info"], "diagnostic stop mismatch")
    require(capture["stat_sha256"] == digest(bytes.fromhex(raw["stat"])) and
            capture["status_sha256"] == digest(bytes.fromhex(raw["status"])),
            "diagnostic process snapshot mismatch")


def replay(path):
    members = read_members(path)
    origin = json.loads(members["workflow-start.json"])
    require((origin["repository"], origin["source_commit"], origin["run_id"], origin["run_attempt"]) ==
            ("HKati/pulse-release-gates-0.1", SOURCE, 47524205703, 1), "unexpected workflow origin")
    qualification = json.loads(members["attempt/qualification.json"])
    cases = {case["case_id"]: case for case in qualification["cases"]}
    observer = qualification["observer"]["pid"]
    captures = [json.loads(line) for line in members["logs/native-attempt.stdout"].splitlines()]
    refusal = json.loads(members["logs/native-attempt.stderr"])

    exec19 = occurrence(cases[19], 142, 146, 322, 0, observer)
    exec20 = occurrence(cases[20], 176, 178, 322, -13, observer)
    for capture, call in zip(captures, (exec19, exec20), strict=True):
        bind_capture(capture, call.entry, call.summary, observer)
    bind_capture(refusal, exec20.exit_stop, exec20.summary, observer)
    first = occurrence(cases[20], 110, 112, 157, 1, observer)
    second = occurrence(cases[20], 122, 124, 157, 1, observer)
    require(all(first.summary[key] == second.summary[key] for key in ("pid", "starttime_ticks")),
            "collision control changed task")

    return {
        "scope": "recorded_trace_only",
        "run_id": origin["run_id"], "run_attempt": origin["run_attempt"], "source_commit": SOURCE,
        "artifact_id": ARCHIVE_ID, "archive_sha256": ARCHIVE_SHA256, "member_sha256": MEMBERS,
        "boot_id": uuid.UUID(qualification["environment"]["boot_id"]).hex,
        "selected_execveat_calls": [exec19.summary, exec20.summary],
        "selected_execveat_a0_to_a3_equal": equal_slots(exec19, exec20),
        "same_task_prctl_calls": [first.summary, second.summary],
        "same_task_prctl_a0_to_a3_equal": equal_slots(first, second),
        "independent_provider_pair_observed_by_this_replay": False,
        "native_retry_authorized": False, "authority_effect": "none",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acquisition_zip", type=Path)
    args = parser.parse_args()
    try:
        result = replay(args.acquisition_zip)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Replay failed: {exc}\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
