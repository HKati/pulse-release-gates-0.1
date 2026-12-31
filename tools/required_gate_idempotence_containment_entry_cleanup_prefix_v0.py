#!/usr/bin/env python3
"""Offline continuation diagnostics for normal B2 cleanup.

Only the order of observation names is modeled. No prefix, including a
complete word, establishes task identity, a pending offer or live teardown.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import required_gate_idempotence_containment_entry_native_v0 as C

STEPS = "authored_steps"
ROWS = "control_rows"
FIXED = ("signal_T", "trace_T", "readable_T", "signal_R",
         "retire_T", "trace_R", "readable_R", "signal_L")
LEFT = ("parent_L", "retire_L")
RIGHT = ("adopt_R", "parent_R", "retire_R")
# A plus joins observations in the same recorded row. There is no cut
# between them. The original source sequence number belongs to the row.
GROUPED = ("signal_T", "trace_T+readable_T", "signal_R", "retire_T",
           "trace_R+readable_R", "signal_L")
MODULUS = {STEPS: 3, ROWS: 2}


def _need(condition, reason):
    C.need(condition, "cleanup_prefix_" + reason)


def _interleave(left, right):
    if not left or not right:
        yield left + right
        return
    for rest in _interleave(left[1:], right):
        yield left[:1] + rest
    for rest in _interleave(left, right[1:]):
        yield right[:1] + rest


def _languages(profile):
    """Index the exact sets of legal suffixes, including the empty suffix."""
    _need(type(profile) is str and profile in MODULUS, "profile")
    fixed, left, right = FIXED, LEFT, RIGHT
    if profile == ROWS:
        fixed, left, right = GROUPED, ("+".join(LEFT),), ("+".join(RIGHT),)
    table = defaultdict(set)
    for tail in _interleave(left, right):
        word = fixed + tail + ("drain",)
        for cut in range(len(word) + 1):
            table[word[:cut]].add(word[cut:])
    return {p: frozenset(s) for p, s in table.items()}


def _ledger(prefix, begin_seq):
    """Project onto section 25 fields, using the specified record clock."""
    C.uint(begin_seq, "cleanup_prefix_begin", high=(1 << 64) - 15)
    at = {step: i for i, row in enumerate(prefix, begin_seq + 1) for step in row.split("+")}
    return {
        "waits": [[i, name[-1]] for name, i in at.items() if name.startswith(("trace_", "parent_"))],
        "reaper_adoption_seq": at.get("adopt_R"),
        "pending_waits": [op[-1] for op in ("parent_L", "parent_R", "trace_T") if op not in at],
        "pending_removals": [r for r in "LRT" if "retire_" + r not in at],
        "global_wait_drained": "drain" in at,
    }


def _continuation(suffixes):
    return {
        "next_records": sorted({suffix[0] for suffix in suffixes if suffix}),
        "suffix_count": len(suffixes),
        "remaining_records": len(next(iter(suffixes))),
        "word_complete": suffixes == {()},
    }


def project(profile, begin_seq, prefix):
    """Accept an exact name prefix, including zero rows after normal begin."""
    table = _languages(profile)
    _need(type(prefix) in (tuple, list) and len(prefix) <= 14
          and all(type(s) is str for s in prefix) and tuple(prefix) in table, "order")
    prefix = tuple(prefix)
    return dict(profile=profile, begin_seq=begin_seq, record_count=len(prefix),
                phase=len(prefix) % MODULUS[profile], ledger=_ledger(prefix, begin_seq),
                **_continuation(table[prefix]))


def recover(profile, begin_seq, ledger, phase):
    """Decode a valid summary. This cannot authenticate its history."""
    table = _languages(profile)
    modulus = MODULUS[profile]
    C.uint(phase, "cleanup_prefix_phase", high=modulus - 1)
    _need(type(ledger) is dict, "ledger")
    key = C.canonical(ledger)
    choices = {suffixes for prefix, suffixes in table.items()
               if len(prefix) % modulus == phase and C.canonical(_ledger(prefix, begin_seq)) == key}
    _need(len(choices) == 1, "summary")
    return _continuation(choices.pop())


def from_controls(controls, roles, ledger):
    """Project a previously checked section 25 normal tail, including begin.

    Call only after upstream validation of every supplied control. This
    adapter checks order, indices, role references and the staged ledger.
    It cannot validate proc samples or turn a failed replay into a success.
    """
    _need(type(controls) in (list, tuple) and 1 <= len(controls) <= 15
          and all(type(e) is dict for e in controls), "controls")
    first = controls[0]
    _need(first.get("op") == "cleanup_begin" and first.get("reason") == "normal", "begin")
    begin = C.uint(first.get("seq"), "cleanup_prefix_begin", high=(1 << 64) - 15)
    C.keys(roles, ("L", "R", "T"), "cleanup_prefix_roles")
    by_pid, handles = {}, {}
    for role, subject in roles.items():
        _need(type(subject) is dict, "subject")
        pid = C.uint(subject.get("pid"), "cleanup_prefix_pid", 1)
        fd = C.uint(subject.get("pidfd"), "cleanup_prefix_pidfd")
        _need(pid not in by_pid and fd not in handles.values(), "alias")
        by_pid[pid], handles[role] = role, fd

    names = []
    for index, row in enumerate(controls[1:], begin + 1):
        _need(C.uint(row.get("seq"), "cleanup_prefix_seq") == index, "sequence")
        op = row.get("op")
        if op == "wait_drained":
            _need(C.uint(row.get("errno"), "cleanup_prefix_errno") == 10, "drain")
            names.append("drain")
            continue
        pid = C.uint(row.get("pid"), "cleanup_prefix_pid", 1)
        _need(pid in by_pid, "task")
        role = by_pid[pid]
        if op in ("pidfd_signal", "pidfd_poll"):
            _need(C.uint(row.get("pidfd"), "cleanup_prefix_fd") == handles[role], "handle")
        if op == "pidfd_signal":
            _need(C.canonical([row.get(k) for k in ("signal", "result", "errno")])
                  == C.canonical([9, 0, 0]), "signal")
            verb = "signal"
        elif op == "pidfd_poll":
            mask = C.uint(row.get("revents"), "cleanup_prefix_mask")
            _need(mask in (1, 17), "poll")
            verb = "readable" if mask == 1 else "retire"
        elif op == "wait":
            _need(C.uint(row.get("status"), "cleanup_prefix_status") == 9, "wait")
            verb = "parent" if role == "L" or "trace_" + role in names else "trace"
        else:
            _need(op == "adopt", "op")
            verb = "adopt"
        names.append(verb + "_" + role)
    result = project(STEPS, begin, names)
    _need(C.canonical(ledger) == C.canonical(result["ledger"]), "ledger")
    return result


def study(profile):
    """Count different future languages per ledger, then certify the residue."""
    table = _languages(profile)
    buckets = defaultdict(dict)
    for prefix, suffixes in table.items():
        buckets[C.canonical(_ledger(prefix, 0))][prefix] = suffixes
    widths = Counter(len(set(group.values())) for group in buckets.values())
    modulus = MODULUS[profile]
    _need(max(widths) == modulus, "lower_bound")
    witnesses = []
    for group in buckets.values():
        phases = defaultdict(set)
        for prefix, suffixes in group.items():
            phases[len(prefix) % modulus].add(suffixes)
        _need(all(len(s) == 1 for s in phases.values()), "upper_bound")
        if len(set(group.values())) > 1:
            witnesses.append(sorted({len(prefix) for prefix in group}))
    return dict(profile=profile, complete_words=len(table[()]), prefixes=len(table),
                incomplete_prefixes=len(table) - len(table[()]),
                continuation_languages=len(set(table.values())), ledgers=len(buckets),
                widths={str(n): count for n, count in sorted(widths.items())},
                ambiguous_record_counts=sorted(witnesses), minimum_phase_values=modulus,
                fixed_width_bits=(modulus - 1).bit_length())


def preserved(artifact_sha256):
    """Rebuild the pinned receipt, then project only original event boundaries."""
    import check_required_gate_idempotence_containment_entry_pid_namespace_result_v0 as archive

    raw, meta = archive.inputs(archive.DIRECTORY, artifact_sha256)
    members = archive.contents(raw)
    archive.inspect(members, C.parse(meta, 8192))
    packet = members["packet/events.json"]
    events = C.parse(packet, 32768)["events"]
    archive.compare_observations(events)
    by_pid = {task["pid"]: dict(A="L", B="R", C="T")[role]
              for role, task in events[11]["value"]["tasks"].items()}
    _need(events[12]["kind"] == "cleanup" and events[22]["kind"] == "restored", "bounds")
    names = []
    cuts = []
    for event in events[12:22]:
        seq, kind, value = event["seq"], event["kind"], event["value"]
        if kind.startswith("signal_"):
            names.append("signal_" + by_pid[value["pid"]])
        elif kind == "wait":
            role = by_pid[value["waited_pid"]]
            if value["prior"] is not None:
                _need(role == "R", "prior")
                names.append("adopt_R+parent_R+retire_R")
            elif role == "L":
                names.append("parent_L+retire_L")
            else:
                names.append("trace_" + role + "+readable_" + role)
        elif kind == "inner_exit":
            names.append("retire_T")
        elif kind == "drained":
            names.append("drain")
        else:
            _need(seq == 12 and kind == "cleanup", "row")
        result = project(ROWS, 12, names)
        _need(seq == 12 + len(names), "cut")
        decoded = recover(ROWS, 12, result["ledger"], result["phase"])
        _need(all(result[k] == v for k, v in decoded.items()), "decode")
        cuts.append(dict(seq=seq, **result))
    _need(cuts[-1]["word_complete"], "terminal")
    _need(archive.inputs(archive.DIRECTORY, artifact_sha256) == (raw, meta), "input_drift")
    return dict(run_id=archive.RUN_ID, attempt=1, receipt_reconstructed=True,
                source_inventory_rechecked=False, verification_record_compared=False,
                archive=C.binding(raw), metadata=C.binding(meta),
                events=C.binding(packet), recorded_rows=names, cuts=cuts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--artifact-sha256", help="also read the pinned section 24 control")
    args = parser.parse_args(argv)
    try:
        report = dict(record_type="b2_cleanup_prefix_study_v0", order_projection_only=True,
                      studies=[study(STEPS), study(ROWS)], native_cleanup_verified=False,
                      pid_namespace_teardown_verified=False, operator_application_count=0,
                      model_call_count=0, execution_authorized=False,
                      b2_complete=False, step5c_complete=False,
                      metric_pass=None, authority_effect="none")
        if args.artifact_sha256 is not None:
            report["preserved_control"] = preserved(args.artifact_sha256)
        sys.stdout.buffer.write(C.canonical(report))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
