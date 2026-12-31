#!/usr/bin/env python3
"""Check a bounded authored B2 cleanup prefix using only evidence through its cut.

The packet itself must end at the cut. No subject runs and no recovery
operation is chosen. A consistent partial observation remains incomplete.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_cleanup_evidence_v0 as evidence
import required_gate_idempotence_containment_entry_cleanup_prefix_v0 as prefix

C, order = evidence.C, evidence.order
PROFILE = "b2_authored_cleanup_cut_v0"
READER = "tools/check_required_gate_idempotence_containment_entry_cleanup_cut_v0.py"
PREFIX_READER = "tools/required_gate_idempotence_containment_entry_cleanup_prefix_v0.py"
EOF = "containment_entry_cleanup_incomplete"


def _need(condition, reason):
    C.need(condition, "cleanup_cut_" + reason)


def _tag(profile, word):
    # A reversible update. Only L's individual retirement changes the
    # direction of the state. A grouped row always contributes one tick.
    modulus = prefix.MODULUS[profile]
    state = 0
    for name in word:
        state = (-state if name == "retire_L" else state + 1) % modulus
    return state


def history_tag(profile, word):
    """Encode the order of a valid name prefix. This is not a data check."""
    prefix.project(profile, 0, word)
    return _tag(profile, word)


def recover_history(profile, begin_seq, ledger, tag):
    """Recover names only, conditional on a valid summary and its tag."""
    table = prefix._languages(profile)
    C.uint(tag, "cleanup_cut_history_tag", high=prefix.MODULUS[profile] - 1)
    key = C.canonical(ledger)
    choices = [word for word in table if _tag(profile, word) == tag
               and C.canonical(prefix._ledger(word, begin_seq)) == key]
    _need(len(choices) == 1, "history_summary")
    return choices[0]


def _replay_status(events, record):
    """The sole allowed partial diagnostic must be EOF on both clocks."""
    analysis = record["analysis"]
    control = analysis["control"]
    outer = len(events)
    inner = sum(row["kind"] == "control" for row in events)
    complete = record["authored_order_complete"]
    end = None if complete else dict(seq=outer, code=EOF)
    # A rejected outer row may never enter the control interpreter. Report
    # the original failure before checking counts or projecting a ledger.
    first = analysis["first_failure"]
    if first is not None and first != end:
        raise C.NativeEntryError(f"cleanup_cut_replay_failure_at_{first['seq']}_{first['code']}")
    _need(first == end and analysis["cleanup_failures"] == ([] if complete else [end])
          and control["first_failure"] == (None if complete else dict(seq=inner, code=EOF))
          and control["cleanup_failures"] == ([] if complete else [EOF]), "replay_failure")
    _need(analysis["outer_event_count"] == outer and control["event_count"] == inner, "extent")
    _need(type(complete) is bool and analysis["development_checks_complete"] is complete
          and control["cleanup_complete"] is complete and control["complete"] is complete
          and control["native_transition_subset_complete"] is complete, "completion")
    _need(control["task_control_complete"] is True and record["loopback"]["complete_prefix"] is True
          and analysis["missing_snapshot_coverage"] == []
          and analysis["joint_development_checkpoint"] is not None, "setup")
    return end


def _offer(task):
    return dict(pid=task["pid"], uid=task["uids"][0], signo=17, code=2, status=9)


def _retired(task):
    return dict(pidfd=dict(task["pidfd"], pid=-1, ns_pid=[-1]), poll=17, peek={"errno": 10})


def _observation(name, tasks, owner):
    # Evaluate only the named row, after validating its membership in the
    # strict step language. No synthetic wait or retirement closes a prefix.
    if name == "drain":
        return dict(observer_pid=owner, wait_errno=10,
                    handles={role: _retired(task) for role, task in tasks.items()})
    op, role = name.split("_")
    task = tasks[role]
    pid = task["pid"]
    if op == "signal":
        return dict(pid=pid, pidfd=task["pidfd"], signal=9, result=0)
    if op in ("trace", "parent"):
        return dict(offered=_offer(task), waited_pid=pid, status=9)
    if op == "retire":
        gone = _retired(task)
        return dict(offered=_offer(tasks["R"]), child=gone) if role == "T" else gone
    _need(op in ("readable", "adopt"), "operation")
    zombie = dict(task, state="Z", tracer=0, poll=1, peek={"errno": 10})
    return dict(zombie, ppid=owner, peek=_offer(task)) if op == "adopt" else zombie


def _steps(tail, tasks, owner, steps):
    """Join each outer anchor to its actual control, even on equal ledgers."""
    _need(type(steps) is list and len(steps) == len(tail), "step_count")
    by_pid = {task["pid"]: role for role, task in tasks.items()}
    at = {}
    pending = None
    for row, step in zip(tail, steps):
        event = row["control"]
        op = event["op"]
        if op == "wait_drained":
            name = "drain"
        else:
            role = by_pid[event["pid"]]
            if op == "wait":
                verb = "parent" if role == "L" or "trace_" + role in at else "trace"
            elif op == "pidfd_poll":
                verb = "readable" if event["revents"] == 1 else "retire"
            else:
                verb = {"pidfd_signal": "signal", "adopt": "adopt"}[op]
            name = verb + "_" + role
        at[name] = row["seq"]
        value = _observation(name, tasks, owner)
        evidence.same(step, dict(at=row["seq"], kind=name, value=value), name)
        if name in ("retire_T", "adopt_R"):
            tracer = name == "retire_T"
            pending = dict(at=row["seq"], scope="global" if tracer else "pidfd",
                           wait="trace_R" if tracer else "parent_R",
                           offered=value["offered" if tracer else "peek"])
        elif name in ("trace_R", "parent_R"):
            _need(pending is not None and pending["wait"] == name
                  and pending["offered"] == value["offered"], "offer")
            pending = None
    return at, pending


def _join(events, record, witness):
    """Internal join after reconstruction of exactly these packet bytes."""
    end = _replay_status(events, record)
    C.keys(witness, ("profile", "record_sha256", "events_sha256", "handles", "joint", "steps"),
           "cleanup_cut_fields")
    _need(witness["profile"] == evidence.PROFILE, "witness_profile")
    _need(witness["record_sha256"] == C.binding(C.canonical(record))["sha256"]
          and witness["events_sha256"] == record["events"]["sha256"], "parent_binding")
    tasks, joint = evidence._joint(events, record, witness)
    tail = events[joint + 1:]
    _need(1 <= len(tail) <= 15 and all(row["kind"] == "control" for row in tail), "tail")
    controls = [row["control"] for row in tail]
    roles = record["analysis"]["control"]["roles"]
    projection = prefix.from_controls(controls, roles, record["cleanup_order"])
    _need(projection["word_complete"] is record["authored_order_complete"], "terminal")
    at, pending = _steps(tail[1:], tasks, record["observer_pid"], witness["steps"])
    decoded = prefix.recover(prefix.STEPS, projection["begin_seq"], projection["ledger"], projection["phase"])
    _need(all(projection[k] == v for k, v in decoded.items()), "continuation")
    word = tuple(at)
    tag = history_tag(prefix.STEPS, word)
    recovered = recover_history(prefix.STEPS, projection["begin_seq"], projection["ledger"], tag)
    _need(recovered == word, "history")
    terminal = None
    if projection["word_complete"]:
        terminal = evidence._join(events, record, witness)
        _need(pending is None and terminal["global_drain_at"] == at["drain"], "drain")
    return dict(begin_at=tail[0]["seq"], last_at=tail[-1]["seq"], anchors=at,
                pending_reaper_offer=pending, projection=projection, history_tag=tag,
                first_failure=end, terminal_evidence=terminal)


def _sources():
    return [dict(path=path, **C.binding(C.read_regular(C.ROOT / path, 1048576)))
            for path in (READER, evidence.READER, PREFIX_READER)]


def verify(directory, record_sha256, witness_file, witness_sha256,
           reader_sha256, evidence_sha256, prefix_sha256, **bindings):
    """Read the selected packet and supplement without writing any files."""
    sources = _sources()
    for source, pin in zip(sources, (reader_sha256, evidence_sha256, prefix_sha256)):
        _need(source["sha256"] == C.expected_digest(pin), "reader_digest")
    raw = C.read_regular(witness_file, evidence.LIMIT)
    order._bound(raw, witness_sha256, "cut_witness")
    witness = C.parse(raw, evidence.LIMIT)
    _need(raw == C.canonical(witness), "canonical")
    record_raw = order.verify(directory, record_sha256, **bindings)
    record = C.parse(record_raw)

    def read_packet():
        return order.route.packets.read_packet(directory, expected_names=order.route.NAMES)

    packet = read_packet()
    _need(packet["record.json"] == record_raw and C.binding(packet["events.json"]) == record["events"]
          and C.binding(packet["selection.json"]) == record["selection"], "packet_changed")
    facts = _join(C.parse(packet["events.json"]), record, witness)
    report = C.canonical(dict(profile=PROFILE, origin=C.ORIGIN, boundary=C.BOUNDARY,
                              readers=sources, order_record=C.binding(record_raw), events=record["events"],
                              observer_pid=record["observer_pid"], witness=C.binding(raw),
                              authored_prefix_consistent=True,
                              authored_evidence_complete=record["authored_order_complete"],
                              native_cleanup_verified=False, pid_namespace_teardown_verified=False,
                              step5c_complete=False, **facts))
    _need(sum(map(len, packet.values())) + len(raw) + len(report) <= C.LIMITS["capture_bytes"], "budget")
    _need(_sources() == sources and C.read_regular(witness_file, evidence.LIMIT) == raw
          and read_packet() == packet, "drift")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("request-dir", "packet-dir", "witness-file"):
        parser.add_argument("--" + name, required=True, type=Path)
    for name in ("request", "selection", "events", "record", "witness", "reader", "evidence", "prefix"):
        parser.add_argument("--" + name + "-sha256", required=True)
    parser.add_argument("--observer-pid", required=True, type=int)
    args = vars(parser.parse_args(argv))
    try:
        raw = verify(args.pop("packet_dir"), **args)
        complete = C.parse(raw)["authored_evidence_complete"]
    except (ValueError, KeyError, TypeError, OSError, OverflowError, IndexError) as exc:
        print(getattr(exc, "code", "cleanup_cut_invalid_input"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
