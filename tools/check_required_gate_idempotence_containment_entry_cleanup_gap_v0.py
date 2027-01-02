#!/usr/bin/env python3
"""Data-only wait deletion analysis on the three fixed cleanup controls.

No partial packet is a substitute for an original. The decoder sees a family
and an ordered subsequence of roles. Only named comparisons add side data.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations
import json
from pathlib import Path
import sys
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_subreaper_result_v0 as U
import check_required_gate_idempotence_containment_entry_traced_cleanup_result_v0 as T
import check_required_gate_idempotence_containment_entry_pid_namespace_result_v0 as N

C = U.C
PROFILE = "b2_cleanup_wait_gap_v0"
# A role's first and second waits may be distinct even with identical status.
# Phases below come from the obligations of the replayed control. The poll
# comparison is derived separately from each surviving event's own sample.
CONTROLS = {
    "untraced": (U, "reap", "ACB", ("ABC", "ACB", "BAC", "BCA", "CAB", "CBA"), ""),
    "traced": (T, "wait", "CCBAB", ("CBCAB", "CBCBA", "CCBAB", "CCBBA"), "BC"),
    "pid_namespace": (N, "wait", "CBAB", ("CBAB", "CBBA"), "BC"),
}


@dataclass(frozen=True)
class Case:
    family: str
    word: str
    lost: tuple[int, ...]       # one-based terminal-wait ordinals
    visible: str
    missing: tuple[str, ...]    # sorted role/phase labels, not ordered raw rows
    retained_masks: tuple[int, ...]

    @property
    def slots(self):
        return tuple(i for i in range(1, len(self.word) + 1) if i not in self.lost)

    @property
    def trace_flags(self):
        pairs = set(zip(self.visible, self.retained_masks, strict=True))
        return int(("B", 1) in pairs) + 2 * int(("C", 1) in pairs)

    @property
    def order_code(self):
        index = CONTROLS[self.family][3].index(self.word)
        if self.family == "untraced":
            return index
        if self.family == "pid_namespace":
            return 2 * index + (self.trace_flags & 1)
        return 4 * index + self.trace_flags


def _source(reader):
    before = reader.verify(reader.DIRECTORY, reader.ARTIFACT_SHA256)
    bound = json.loads(before)
    archive, _ = reader.inputs(reader.DIRECTORY, reader.ARTIFACT_SHA256)
    C.need(C.binding(archive) == bound["archive"], "gap_archive_binding")
    packet = reader.contents(archive)["packet/events.json"]
    C.need(C.binding(packet) == bound["members"]["packet/events.json"], "gap_event_binding")
    return before, json.loads(packet)["events"]


def _labels(family, events, slots):
    reader, kind, _, _, traced = CONTROLS[family]
    if kind == "wait":
        joint = events[11]["value"]
        tasks = joint["tasks"] if reader is N else joint
        names = {task["pid"]: role for role, task in tasks.items()}
    word, labels, masks = "", [], []
    for pos in slots:
        value = events[pos]["value"]
        role = value["role"] if kind == "reap" else names[value["waited_pid"]]
        tracer = role in traced and role not in word
        mask = value["poll"] if kind == "reap" else value["after"]["poll"]
        C.need(mask == (1 if tracer else 17), "gap_phase_poll")
        word += role
        labels.append(role + (":tracer" if tracer else ":parent"))
        masks.append(mask)
    return word, labels, masks


def _require_count_rejection(reader, events):
    try:
        reader.S.replay(events)
    except C.NativeEntryError as exc:
        C.need(exc.code.endswith("_event_count"), "gap_unexpected_rejection")
        return
    raise C.NativeEntryError("gap_unexpected_acceptance")


def _project(family, word, labels, masks, slots, events):
    reader = CONTROLS[family][0]
    for pattern in range(1 << len(word)):
        lost = tuple(i+1 for i in range(len(word)) if pattern & (1 << i))
        if lost:
            # Even a correct inference cannot fill a hole in the evidence.
            omitted = {slots[i-1] for i in lost}
            partial = [row for i, row in enumerate(events) if i not in omitted]
            _require_count_rejection(reader, [dict(r, seq=i) for i, r in enumerate(partial)])
        keep = [i for i in range(len(word)) if i+1 not in lost]
        yield Case(family, word, lost, "".join(word[i] for i in keep),
                   tuple(sorted(labels[i-1] for i in lost)), tuple(masks[i] for i in keep))


def enumerate_control(family):
    reader, kind, measured, expected, _ = CONTROLS[family]
    before, events = _source(reader)
    slots = [i for i, row in enumerate(events) if row["kind"] == kind]
    C.need(len(slots) == len(measured), "gap_slot_count")
    cases, words = [], []
    # Vary only the payloads in the fixed wait slots, as in section 25.
    for index, values in enumerate(permutations(events[i]["value"] for i in slots)):
        candidate = events.copy()
        for i, value in zip(slots, values, strict=True):
            candidate[i] = dict(events[i], value=value)
        try:
            reader.S.replay(candidate)
        except C.NativeEntryError as exc:
            C.need(index > 0 and exc.code.endswith(("_terminal", "_unowned_or_duplicate_wait")),
                   "gap_order_replay")
            continue
        word, labels, masks = _labels(family, candidate, slots)
        C.need(index != 0 or word == measured, "gap_original_order")
        words.append(word)
        cases.extend(_project(family, word, labels, masks, slots, candidate))
    C.need(tuple(sorted(words)) == expected, "gap_order_roster")
    meta = dict(run_id=reader.RUN_ID, attempt=1, archive_sha256=reader.ARTIFACT_SHA256,
                measured_order=measured, synthetic_orders=sorted(set(words) - {measured}),
                wait_event_indices=slots, permutations=index+1)
    return before, meta, cases


def _buckets(cases, extra):
    groups = defaultdict(list)
    for case in cases:
        groups[case.family, case.visible, extra(case)].append(case)
    return groups.values()


def _counts(groups, target):
    blocks = [(len(group), len({target(c) for c in group})) for group in groups]
    return dict(resolved=sum(n for n, k in blocks if k == 1),
                max_alternatives=max(k for _, k in blocks))


def summarize(cases):
    # A decision is counted for every instance in a constant-target group.
    # An ambiguous group contributes no decisions, even for its majority.
    base = _buckets(cases, lambda c: None)

    def tagged(c):
        return c.missing

    def history(c):
        return c.word, c.lost

    def augmented(extra, target):
        return _counts(_buckets(cases, extra), target)["resolved"]

    return dict(instances=len(cases), distinct_observations=len(base),
                role_multiset=_counts(base, lambda c: tuple(t[0] for t in c.missing)),
                typed_multiset=_counts(base, tagged), order_and_slots=_counts(base, history),
                typed_with_tracer_parity=augmented(lambda c: c.retained_masks.count(1) % 2, tagged),
                typed_with_tracer_flags=augmented(lambda c: c.trace_flags, tagged),
                order_with_slot_sum_mod4=augmented(lambda c: sum(c.slots) % 4, history),
                order_with_slots=augmented(lambda c: c.slots, history),
                order_with_masks=augmented(lambda c: c.retained_masks, history),
                order_with_order_code=augmented(lambda c: c.order_code, history))


def strata(cases):
    return {"one_loss": summarize([c for c in cases if len(c.lost) == 1]),
            "any_loss": summarize([c for c in cases if c.lost]),
            "including_intact": summarize(cases)}


def analyze():
    sources, stats, cases, first = {}, {}, [], {}
    for family in CONTROLS:
        first[family], sources[family], rows = enumerate_control(family)
        stats[family] = strata(rows)
        cases.extend(rows)
    stats["combined"] = strata(cases)
    one = stats["combined"]["one_loss"]
    all_rows = stats["combined"]["including_intact"]
    C.need(one["typed_with_tracer_parity"] == one["order_with_slot_sum_mod4"] == one["instances"]
           and all_rows["typed_with_tracer_flags"] == all_rows["order_with_order_code"] == len(cases)
           and all(0 <= c.order_code < 16 for c in cases), "gap_side_observation")
    for family, (reader, *_) in CONTROLS.items():
        C.need(reader.verify(reader.DIRECTORY, reader.ARTIFACT_SHA256) == first[family],
               "gap_input_drift")
    return dict(profile=PROFILE, sources=sources, results=stats,
                rejected_incomplete_streams=sum(bool(c.lost) for c in cases),
                boundary=dict(offline_only=True, loss_injected_in_memory=True, raw_receipt_restored=False,
                              actual_interruption_observed=False, fallback_verified=False,
                              native_cleanup_verified=False, native_retry_authorized=False,
                              b2_complete=False, step5c_complete=False, metric_pass=None,
                              release_authorized=False, authority_effect="none"))


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args:
        return 2
    try:
        data = C.canonical(analyze())
    except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError,
            OverflowError, zipfile.BadZipFile, EOFError, zlib.error):
        return 2
    sys.stdout.buffer.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
