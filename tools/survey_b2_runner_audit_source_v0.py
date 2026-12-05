#!/usr/bin/env python3
"""Survey existing audit records visible to the runner account. Publish only counts."""

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
import uuid
from collections import defaultdict
from pathlib import Path

WINDOW_SECONDS = 300
MAX_ROWS = 256
MAX_BYTES = 512 * 1024
TIMEOUT_SECONDS = 8
BOOT_ID_PATH = Path("/proc/sys/kernel/random/boot_id")

FIELDS = (
    "_BOOT_ID", "_TRANSPORT", "SYSLOG_FACILITY", "_AUDIT_TYPE",
    "_SOURCE_REALTIME_TIMESTAMP", "_SOURCE_MONOTONIC_TIMESTAMP", "_AUDIT_ID", "_PID",
    "_AUDIT_FIELD_APPARMOR", "_AUDIT_FIELD_OPERATION", "_AUDIT_FIELD_REQUESTED_MASK",
    "_AUDIT_FIELD_DENIED_MASK", "_AUDIT_FIELD_ARCH", "_AUDIT_FIELD_SYSCALL",
    "_AUDIT_FIELD_SUCCESS", "_AUDIT_FIELD_EXIT",
)
COUNTS = (
    "visible_rows", "exec_denial_rows", "failed_exec_syscall_rows",
    "paired_exec_events", "paired_execveat_events", "ambiguous_event_groups",
    "unpaired_candidate_groups", "avc_rows", "syscall_rows", "source_monotonic_rows",
    "paired_exec_events_with_source_monotonic_on_both_rows",
)


class Unavailable(ValueError):
    """A controlled diagnostic reason fit for publication."""


def require(condition, reason):
    if not condition:
        raise Unavailable(reason)


def report(status, reason, **counts):
    return {
        "record_type": "b2_runner_audit_source_survey_v0",
        "status": status,
        "reason": reason,
        "scope": "visible_current_boot_audit_facility4_window",
        "visible_rows_scope": "detail_query_avc_and_syscall_only",
        "source_visibility": "unestablished",
        "source_witness": "unavailable",
        "source_witness_reason": "not_queried",
        "query_window_seconds": WINDOW_SECONDS,
        "query_row_limit": MAX_ROWS,
        "diagnostic_only": True,
        "qualifies_attempt": False,
        "independent_trace_binding": "not_assessed",
        "trace_occurrence_bound": False,
        "visibility_completeness": "not_established",
        "authority_effect": "none",
        **{name: counts.get(name) for name in COUNTS},
    }


def field(row, name):
    value = row.get(name)
    require(type(value) is str and 0 < len(value) <= 128, "required_field_unavailable")
    return value


def positive_decimal(row, name, digits):
    value = field(row, name)
    require(re.fullmatch(r"[1-9][0-9]{0," + str(digits - 1) + "}", value), "invalid_event_identity")
    return value


def exec_mask(row, name):
    value = field(row, name)
    require(re.fullmatch(r'"[acdiklmpruwx]{1,12}"', value), "unsupported_mask_encoding")
    return "x" in value


def exec_denial(row):
    # v255's generic kernel audit fields retain the quotes from the audit payload.
    decision = field(row, "_AUDIT_FIELD_APPARMOR")
    if decision != '"DENIED"':
        require(decision in ('"ALLOWED"', '"AUDIT"', '"STATUS"', '"HINT"', '"ERROR"', '"KILLED"'),
                "unsupported_decision_encoding")
        return False
    operation = field(row, "_AUDIT_FIELD_OPERATION")
    require(re.fullmatch(r'"[A-Za-z0-9_.:-]{1,96}"', operation), "unsupported_operation_encoding")
    if operation != '"exec"':
        return False
    return exec_mask(row, "_AUDIT_FIELD_REQUESTED_MASK") and exec_mask(row, "_AUDIT_FIELD_DENIED_MASK")


def failed_exec_call(row):
    arch = field(row, "_AUDIT_FIELD_ARCH")
    number = field(row, "_AUDIT_FIELD_SYSCALL")
    require(re.fullmatch(r"[0-9a-fA-F]{8}", arch) and re.fullmatch(r"[0-9]{1,10}", number),
            "unsupported_syscall_encoding")
    if arch.lower() != "c000003e" or number not in ("59", "322"):
        return None
    success, result = field(row, "_AUDIT_FIELD_SUCCESS"), field(row, "_AUDIT_FIELD_EXIT")
    require(success in ("yes", "no") and re.fullmatch(r"-?[0-9]{1,20}", result),
            "unsupported_syscall_encoding")
    return number if (success, result) == ("no", "-13") else None


def check_origin(row, boot_id):
    require(isinstance(row, dict) and row.get("_BOOT_ID") == boot_id
            and row.get("_TRANSPORT") == "audit" and row.get("SYSLOG_FACILITY") == "4",
            "journal_origin_mismatch")


def _detail_counts(rows, boot_id):
    require(len(rows) <= MAX_ROWS, "row_limit_exceeded")
    counts = {"visible_rows": len(rows), "avc_rows": 0, "syscall_rows": 0}
    for row in rows:
        check_origin(row, boot_id)
        kind = field(row, "_AUDIT_TYPE")
        require(kind in ("1300", "1400"), "unexpected_detail_audit_type")
        counts["avc_rows" if kind == "1400" else "syscall_rows"] += 1
    return counts


def _count(rows, boot_id, detail_counts):
    counts = {**dict.fromkeys(COUNTS, 0), **detail_counts}
    groups = defaultdict(lambda: {"1400": [], "1300": []})
    for row in rows:
        monotonic = "_SOURCE_MONOTONIC_TIMESTAMP" in row
        if monotonic:
            stamp = field(row, "_SOURCE_MONOTONIC_TIMESTAMP")
            require(re.fullmatch(r"[0-9]{1,20}", stamp) and int(stamp) < (1 << 64),
                    "invalid_source_monotonic_timestamp")
            counts["source_monotonic_rows"] += 1
        kind = row["_AUDIT_TYPE"]
        timestamp = positive_decimal(row, "_SOURCE_REALTIME_TIMESTAMP", 20)
        require(int(timestamp) % 1000 == 0, "unsupported_audit_timestamp")
        serial = positive_decimal(row, "_AUDIT_ID", 20)
        key = (boot_id, timestamp, serial)
        if kind == "1400":
            candidate = exec_denial(row)
            counts["exec_denial_rows"] += int(candidate)
        else:
            candidate = failed_exec_call(row)
            counts["failed_exec_syscall_rows"] += int(candidate is not None)
        pid = positive_decimal(row, "_PID", 10) if candidate else None
        groups[key][kind].append((pid, candidate, monotonic))

    for group in groups.values():
        avcs, calls = group["1400"], group["1300"]
        if not any(candidate for _, candidate, _ in avcs + calls):
            continue
        if len(avcs) > 1 or len(calls) > 1:
            counts["ambiguous_event_groups"] += 1
        elif avcs and calls and avcs[0][1] and calls[0][1] and avcs[0][0] == calls[0][0]:
            counts["paired_exec_events"] += 1
            counts["paired_execveat_events"] += int(calls[0][1] == "322")
            if avcs[0][2] and calls[0][2]:
                counts["paired_exec_events_with_source_monotonic_on_both_rows"] += 1
        else:
            counts["unpaired_candidate_groups"] += 1
    return counts


def summarize(rows, boot_id):
    """Summarize an already decoded set of selected rows, or return unknown counts."""
    detail_counts = {}
    try:
        require(type(boot_id) is str and re.fullmatch(r"[0-9a-f]{32}", boot_id), "invalid_boot_id")
        detail_counts = _detail_counts(rows, boot_id)
        counts = _count(rows, boot_id, detail_counts)
    except Unavailable as error:
        result = report("evidence_unavailable", str(error), **detail_counts)
    else:
        if counts["paired_execveat_events"]:
            result = report("paired_execveat_observed", "same_subject_audit_pair", **counts)
        elif counts["paired_exec_events"]:
            result = report("paired_exec_observed", "same_subject_audit_pair", **counts)
        elif counts["visible_rows"]:
            result = report("audit_rows_visible", "no_unique_matching_audit_pair", **counts)
        else:
            result = report("source_visibility_unestablished", "no_visible_rows_in_window", **counts)
    if detail_counts.get("visible_rows"):
        result["source_visibility"] = "observed"
    return result


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate_json_field")
        result[key] = value
    return result


def limit_journal_output():
    import resource
    limit = MAX_BYTES + 1
    resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))


def read_journal(boot_id, since, until, *, presence=False):
    fields = ("_BOOT_ID", "_TRANSPORT", "SYSLOG_FACILITY") if presence else FIELDS
    row_limit = 1 if presence else MAX_ROWS + 1
    args = [
        "/usr/bin/journalctl", "--system", "--no-pager", "--output=json", "--boot=" + boot_id,
        "--since=@" + str(since), "--until=@" + str(until), "--lines=" + str(row_limit),
        "--output-fields=" + ",".join(fields), "_TRANSPORT=audit", "SYSLOG_FACILITY=4",
    ]
    if not presence:
        # Repeated values of one journal field are combined as alternatives.
        args.extend(("_AUDIT_TYPE=1300", "_AUDIT_TYPE=1400"))
    # Some journalctl versions suppress hints with JSON output. Visibility is
    # always limited to this account. Any warning actually emitted fails the read.
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        try:
            result = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=output, stderr=errors,
                                    env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                                    timeout=TIMEOUT_SECONDS, check=False, preexec_fn=limit_journal_output)
        except subprocess.TimeoutExpired as error:
            raise Unavailable("journal_timeout") from error
        except (OSError, subprocess.SubprocessError) as error:
            raise Unavailable("journal_query_unavailable") from error
        require(output.tell() <= MAX_BYTES and errors.tell() <= MAX_BYTES, "byte_limit_exceeded")
        require(result.returncode == 0, "journal_query_failed")
        require(errors.tell() == 0, "journal_visibility_or_reader_warning")
        output.seek(0)
        lines = output.read().splitlines()
    require(len(lines) <= (1 if presence else MAX_ROWS), "row_limit_exceeded")
    try:
        return [json.loads(line, object_pairs_hook=unique_keys) for line in lines]
    except Unavailable:
        raise
    except (ValueError, RecursionError) as error:
        raise Unavailable("invalid_journal_json") from error


def inspect_window(boot_id, since, until):
    try:
        witness = read_journal(boot_id, since, until, presence=True)
        require(len(witness) <= 1, "row_limit_exceeded")
        if witness:
            check_origin(witness[0], boot_id)
        witness_state = "row_observed" if witness else "no_visible_row"
        witness_reason = "selected_one_visible_row" if witness else "empty_visible_output"
    except Unavailable as error:
        witness_state, witness_reason = "unavailable", str(error)

    try:
        result = summarize(read_journal(boot_id, since, until), boot_id)
    except Unavailable as error:
        result = report("evidence_unavailable", str(error))
    result.update(source_witness=witness_state, source_witness_reason=witness_reason)
    if witness_state == "row_observed":
        result["source_visibility"] = "observed"
        if result["status"] == "source_visibility_unestablished":
            result.update(status="audit_rows_visible", reason="no_visible_avc_or_syscall_rows")
    return result


def survey():
    boot_id = None
    until = int(time.time())
    since = until - WINDOW_SECONDS
    try:
        require(os.geteuid() != 0, "elevated_reader_out_of_scope")
        boot_id = uuid.UUID(BOOT_ID_PATH.read_text(encoding="ascii").strip()).hex
    except Unavailable as error:
        result = report("evidence_unavailable", str(error))
    except (OSError, ValueError):
        result = report("evidence_unavailable", "boot_identity_unavailable")
    else:
        result = inspect_window(boot_id, since, until)
    return {**result, "boot_id": boot_id, "query_since_unix_s": since, "query_until_unix_s": until}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source-commit")
    parser.add_argument("--run-id")
    parser.add_argument("--run-attempt")
    args = parser.parse_args()
    origin = {}
    if any(value is not None for value in (args.source_commit, args.run_id, args.run_attempt)):
        if not (re.fullmatch(r"[0-9a-f]{40}", args.source_commit or "")
                and re.fullmatch(r"[1-9][0-9]{0,19}", args.run_id or "")
                and re.fullmatch(r"[1-9][0-9]{0,9}", args.run_attempt or "")):
            parser.error("supply a full source commit, numeric run ID and attempt together")
        origin = {"source_commit": args.source_commit, "run_id": int(args.run_id),
                  "run_attempt": int(args.run_attempt)}
    data = json.dumps({**survey(), **origin}, sort_keys=True, indent=2) + "\n"
    # Link a completed same-directory temporary file without replacing an existing report.
    fd, tmp = tempfile.mkstemp(prefix=".b2-audit-survey-", dir=args.out.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            output.write(data)
        os.link(tmp, args.out)
    finally:
        os.unlink(tmp)


if __name__ == "__main__":
    main()
