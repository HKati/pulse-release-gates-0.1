"""Data-only replay of one staged L/R/T cleanup in the authored entry model.

Reuse native source transitions and the frozen control event grammar. The
staged profile represents only the ordering and identity fields available in
that grammar. Keep the three original control archives in their own formats.
This module has no launch, signal, wait, proc read or collection path.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_loopback_v0 as route
import check_required_gate_idempotence_containment_entry_native_v0 as entry
import required_gate_idempotence_containment_entry_loopback_v0 as loopback

core = entry.legacy
C = entry.common
PROFILE = "b2_authored_pid_namespace_cleanup_order_v0"
READER = "tools/required_gate_idempotence_containment_entry_cleanup_order_v0.py"
HELD_FIELDS = (*entry.snapshots.CAP_FIELDS, "NoNewPrivs", "Seccomp", "Seccomp_filters")


def _need(condition, reason):
    core.need(condition, "cleanup_order_" + reason)


class CleanupOrderState(loopback.LoopbackState):
    """Check a staged normal prefix. Failed attempts retain their cleanup debt."""

    def __init__(self, request, payloads, observer_pid):
        super().__init__(request, payloads, observer_pid)
        self._staged = False
        self._readable = set()
        self._waits = []
        self._adoption = None

    def _adopt_reaper(self, event, task):
        # The old scripted path requires a consumed L wait here. A new
        # parent sample can precede that wait. It can never discharge L.
        launcher = self.tasks[self.roles["L"]]
        pid = task["pid"]
        _need(task["role"] == "R" and task["joined"] and task["parent"] == launcher["pid"]
              and launcher["clone_child"] == pid and launcher["pid"] in self.signals
              and task["termination"] == [9] and pid in self._readable
              and not task["adopted"] and not task["hup"], "adoption_order")
        raw = event["raw"]
        stat = core.parse_stat(core._unhex(raw["stat"]))
        status = core.parse_status(core._unhex(raw["status"]))
        observer = self.observer_pid
        _need(stat == dict(pid=pid, state="Z", ppid=observer, threads=1, starttime=task["starttime"])
              and status["Pid"] == status["Tgid"] == str(pid)
              and status["PPid"] == str(observer) and status["Threads"] == "1"
              and status["TracerPid"] == "0" and status.get("State", "").split()[:1] == ["Z"],
              "adoption_identity")
        role, parent, start, vector = self._namespace_samples[pid]
        _need((role, parent, start) == ("R", launcher["pid"], task["starttime"])
              and tuple(status.get("NSpid", "").split()) == vector
              and tuple(status.get("NStgid", "").split()) == vector
              and self._credentials(status) == self._launcher_ids, "adoption_lineage")
        # This authored profile holds the selected security fields fixed.
        # Termination waits carry no replacement status for the held stop.
        held = task["last_status"]
        _need(all(name in held and status.get(name) == held[name] for name in HELD_FIELDS),
              "adoption_status_changed")
        task["adopted"] = task["adoption_reap_pending"] = True
        self._adoption = event["seq"]

    def _consume(self, event):
        try:
            self._consume_order(event)
        except core.EntryError:
            raise
        except ValueError:
            # Even a failed prefix can carry oversized decimal fields in
            # an inherited adoption record. Keep the primary failure.
            raise core.EntryError("cleanup_order_invalid_value") from None

    def _consume_order(self, event):
        op = event["op"]
        if not self.cleanup:
            super()._consume(event)
            if op == "cleanup_begin" and event["reason"] == "normal":
                self._staged = True
            return
        if not self._staged or self.drained or op not in ("pidfd_signal", "pidfd_poll", "wait", "adopt"):
            return super()._consume(event)

        # The enclosing consume() has already checked structure, sequence,
        # byte bounds and deadline. All four operations require ownership.
        task = self._task(event["pid"])
        role = task["role"]
        target, reaper = self.roles["T"], self.roles["R"]
        if op == "adopt":
            return self._adopt_reaper(event, task)
        if op == "pidfd_signal" and role in ("R", "L"):
            child = target if role == "R" else reaper
            _need(child in self._readable, "missing_tracer_sample")
        if op == "wait" and role == "R":
            _need(self.tasks[target]["hup"], "target_retirement_pending")
        if op == "pidfd_poll":
            if event["revents"] == 1:
                _need(role in ("T", "R") and task["termination"] == [9]
                      and not task["adopted"], "tracer_sample")
            else:
                _need(event["revents"] == 17, "removal_sample")
                if role == "T":
                    _need(reaper in self.signals, "target_removal_before_reaper_signal")
                if role == "R":
                    _need(task["adopted"] and not task["adoption_reap_pending"],
                          "reaper_parent_wait_pending")
        super()._consume(event)
        if op == "pidfd_poll" and event["revents"] == 1:
            self._readable.add(task["pid"])
        if op == "wait":
            self._waits.append((event["seq"], role))

    def staged_ledger(self):
        # A failed or partial setup uses the inherited failure cleanup path.
        # Its diagnostics cannot supply a staged ledger.
        if not self._staged:
            return None
        pending = []
        removals = []
        for role, pid in self.roles.items():
            task = self.tasks[pid]
            if not task["termination"] or (role == "R" and (
                    not task["adopted"] or task["adoption_reap_pending"])):
                pending.append(role)
            if not task["hup"]:
                removals.append(role)
        return {
            "waits": [list(row) for row in self._waits],
            "reaper_adoption_seq": self._adoption,
            "pending_waits": sorted(pending),
            "pending_removals": sorted(removals),
            "global_wait_drained": self.drained,
        }


def analyze(events, request, payloads, observer_pid):
    """Check a complete authored stream, including its loopback and joint stops."""
    state = entry._new_state(CleanupOrderState, events, request, payloads, observer_pid, b"", b"")
    # The shared schema leaves nested FD selections open. Check the shape
    # before the shared lifecycle and signal joins read individual rows.
    for row in events:
        if type(row) is dict and row.get("kind") == "snapshot" and type(row.get("selection")) is dict:
            if "fd_expectations" in row["selection"]:
                fds = row["selection"]["fd_expectations"]
                _need(type(fds) is dict and all(type(item) is dict for item in fds.values()),
                      "fd_expectations")
    analysis = entry._replay_stream(events, state, payloads, observer_pid, b"", b"")
    network = state.loopback_observation()
    ledger = state.staged_ledger()
    complete = bool(analysis["development_checks_complete"] and network["complete_prefix"]
                    and ledger is not None and ledger["global_wait_drained"]
                    and not ledger["pending_waits"] and not ledger["pending_removals"])
    return {
        "profile": PROFILE,
        "authored_order_complete": complete,
        "cleanup_order": ledger,
        "loopback": network,
        "analysis": analysis,
        "native_cleanup_verified": False,
        "pid_namespace_teardown_verified": False,
        "step5c_complete": False,
    }


def _reader():
    raw = C.read_regular(C.ROOT / READER, 1048576)
    return {"path": READER, **C.binding(raw)}


def _bound(raw, expected, what):
    C.expected_digest(expected)
    _need(C.binding(raw)["sha256"] == expected, what + "_digest")


def select(request_dir, request_sha256, observer_pid):
    """Reuse the checked route and bind this additional reader separately."""
    reader = _reader()
    base, request, payloads = route.select(request_dir, request_sha256, observer_pid)
    raw = C.canonical({
        "record_type": "containment_entry_cleanup_order_selection_v0",
        "profile": PROFILE, "reader": reader, "loopback_selection": C.parse(base),
    })
    _need(_reader() == reader and len(raw) <= C.LIMITS["request_bytes"], "selection_changed_or_oversize")
    return raw, request, payloads


def reconstruct(*, request_dir, request_sha256, observer_pid, selection_sha256, events_sha256, events_raw):
    """Rebuild the three packet members from externally selected inputs."""
    _bound(events_raw, events_sha256, "events")
    events = C.parse(events_raw, C.LIMITS["capture_bytes"] - C.LIMITS["record_byte_reserve"])
    _need(type(events) is list and len(events) <= C.LIMITS["events"], "events_extent")
    selection, request, payloads = select(request_dir, request_sha256, observer_pid)
    _bound(selection, selection_sha256, "selection")
    entry.validate_schema("events", events)
    result = analyze(events, request, payloads, observer_pid)
    entry.validate_schema("analysis", result["analysis"])
    index = result["loopback"]["interface_index"]
    if index is not None:
        contract = C.parse(selection)["loopback_selection"]["network_contract"]
        route.sources.contract.check_interpreter(contract, loopback, index)
    raw = C.canonical({
        "record_type": "containment_entry_cleanup_order_authored_record_v0",
        "origin": C.ORIGIN, "boundary": C.BOUNDARY,
        "request_sha256": request_sha256, "observer_pid": observer_pid,
        "selection": C.binding(selection), "events": C.binding(events_raw), **result,
    })
    _need(len(raw) + len(selection) <= C.LIMITS["record_byte_reserve"], "record_budget")
    current, _, _ = select(request_dir, request_sha256, observer_pid)
    _need(current == selection, "selection_drift")
    return {"selection.json": selection, "events.json": events_raw, "record.json": raw}


def verify(directory, record_sha256, **bindings):
    """Accept only the replayed bytes, including any incomplete cleanup."""
    files = route.packets.read_packet(directory, expected_names=route.NAMES)
    _bound(files["record.json"], record_sha256, "record")
    expected = reconstruct(events_raw=files["events.json"], **bindings)
    _need(files == expected, "reconstruction_mismatch")
    _need(route.packets.read_packet(directory, expected_names=route.NAMES) == files, "packet_drift")
    return expected["record.json"]


def record(directory, events_file, **bindings):
    raw = C.read_regular(events_file, C.LIMITS["capture_bytes"])
    files = reconstruct(events_raw=raw, **bindings)
    _need(C.read_regular(events_file, C.LIMITS["capture_bytes"]) == raw, "events_changed")
    route.packets.publish_packet(directory, files, expected_names=route.NAMES)
    return verify(directory, C.binding(files["record.json"])["sha256"], **bindings)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("select", "record", "verify"):
        command = sub.add_parser(mode, allow_abbrev=False)
        command.add_argument("--request-dir", required=True, type=Path)
        command.add_argument("--request-sha256", required=True)
        command.add_argument("--observer-pid", required=True, type=int)
        if mode != "select":
            command.add_argument("--selection-sha256", required=True)
            command.add_argument("--events-sha256", required=True)
            command.add_argument("--packet-dir", required=True, type=Path)
        if mode == "record":
            command.add_argument("--events-file", required=True, type=Path)
        if mode == "verify":
            command.add_argument("--record-sha256", required=True)
    args = vars(parser.parse_args(argv))
    action = args.pop("action")
    try:
        if action == "select":
            raw, _, _ = select(**args)
            sys.stdout.buffer.write(raw)
            return 0
        directory = args.pop("packet_dir")
        raw = (record if action == "record" else verify)(directory, **args)
        sys.stdout.buffer.write(raw)
        return 0 if C.parse(raw)["authored_order_complete"] else 1
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        print(getattr(exc, "code", "cleanup_order_invalid_input"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
