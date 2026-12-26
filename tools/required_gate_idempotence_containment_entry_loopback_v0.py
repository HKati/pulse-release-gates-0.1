"""Strict, data-only Linux x86-64 loopback trace for the selected B2 entry.

This specialization of the existing authored interpreter checks the extra
R-side calls in their original positions. It only reads recorded stop bytes.
There is no socket, network operation, execution or new generic permission.
"""
from __future__ import annotations

import re
import struct

import required_gate_idempotence_containment_entry_native_state_v0 as base

# bubblewrap network.c and the selected glibc success path. The two
# adjacent getpid calls represent distinct source occurrences.
STEPS = (
    ("bind_pid", 39), ("lookup_socket", 41), ("lookup_index", 16),
    ("lookup_close", 3), ("route_socket", 41), ("route_bind", 49),
    ("address_pid", 39), ("address_send", 44), ("address_reply", 45),
    ("address_reply_pid", 39), ("link_pid", 39), ("link_send", 44),
    ("link_reply", 45), ("link_reply_pid", 39), ("route_close", 3),
)
LOOKUP_SOCKET = (1, 0x80002, 0)
ROUTE_SOCKET = (16, 0x80003, 0)
INDEX_IOCTL = 0x8933
BUFFER_BYTES = 1024
_NAME = b"lo" + bytes(14)
_KERNEL = struct.pack("<HHII", 16, 0, 0, 0)
_SOURCE = struct.pack("<HHII", 16, 0, 1, 0)


def _require(ok, reason):
    base._need(ok, "loopback_" + reason)


def _request(seq, index):
    # Reconstruct the expected bytes from the observed SIOCGIFINDEX return.
    # No message, index or identifier is supplied by the packet summary.
    if seq == 0:
        body = struct.pack("<BBBBI", 2, 8, 0x80, 254, index)
        for attribute in (2, 1):  # IFA_LOCAL then IFA_ADDRESS
            body += struct.pack("<HH4s", 8, attribute, b"\x7f\0\0\x01")
        return struct.pack("<IHHII", 40, 20, 0x605, 0, 1) + body
    _require(seq == 1, "sequence")
    return struct.pack("<IHHII", 32, 16, 5, 1, 1) + struct.pack("<BBHiII", 0, 0, 0, index, 1, 1)


def _ack(request):
    # One NLMSG_ERROR success, NLM_F_CAPPED, errno zero, exact echoed header.
    return struct.pack("<IHH", 36, 2, 0x100) + request[8:16] + bytes(4) + request[:16]


def _windows(event, *windows):
    """No unclaimed, overlapping, padded or out-of-map memory samples."""
    _require(len(event["memory"]) == len(windows), "memory_roster")
    ranges = []
    observed = []
    for address, length, extent, writable in windows:
        _require(0 < address <= base.U64 - extent and 0 < length <= extent,
                 "memory_bounds")
        _require(all(address >= end or address + extent <= start for start, end in ranges),
                 "overlapping_buffers")
        ranges.append((address, address + extent))
        base.legacy._mapping(event, address, extent, writable=writable)
        observed.append(base.legacy._memory(event, address, length))
    return observed


class LoopbackState(base.NativeTransitionState):
    """Exactly one contiguous R route, after pass zero and before filesystem setup."""

    def __init__(self, request, payloads, observer_pid):
        super().__init__(request, payloads, observer_pid)
        self.count = 0
        self.lookup_fd = self.route_fd = self.index = None
        self.pending_loopback = None
        self.send_buffer = None
        self.ns_pids = None
        self.ids = None

    def _namespace(self, event, task, status, *, anchor=False):
        ns = status.get("NSpid", "").split()
        _require(task["role"] == "R" and task["pid"] == self.roles.get("R")
                 and len(ns) >= 2 and ns[0] == str(task["pid"]) and ns[-1] == "1"
                 and status.get("NStgid", "").split() == ns, "namespace_pid")
        _require(all(re.fullmatch(r"[1-9][0-9]{0,9}", n) and int(n) <= 2147483647
                     for n in ns), "namespace_numbers")
        ids = tuple(tuple(status.get(k, "").split()) for k in ("Uid", "Gid"))
        _require(all(len(row) == 4 and all(re.fullmatch(r"0|[1-9][0-9]{0,9}", n)
                     and int(n) < 2**32 - 1 for n in row) for row in ids), "credentials")
        if anchor:
            _require(self.ns_pids is None, "duplicate_anchor")
            self.ns_pids, self.ids = tuple(ns), ids
        _require((tuple(ns), ids) == (self.ns_pids, self.ids), "identity_changed")
        _require(base._capability_status(event, "loopback_capability_status")
                 == self._capability_last_exit.get((task["pid"], 0)), "capabilities_changed")

    def _entry(self, event, task, info, status):
        if self._phase(task) != "namespace_setup":
            return super()._entry(event, task, info, status)
        progress = self._progress(task)
        if not (progress["barrier_closed"] and base._capability_pass_complete(progress, 0)):
            return super()._entry(event, task, info, status)
        if self.count == len(STEPS):
            if progress["umask_old"] is None:
                _require(info["number"] == 95, "expected_initial_umask")
                self._namespace(event, task, status)
            return super()._entry(event, task, info, status)
        _require(progress["barrier_read"] and not progress["userns_entered"]
                 and progress["umask_old"] is None and not progress["pivot_count"]
                 and not task["newborn_return"] and not task["exec_exit_pending"]
                 and not task["r_park"] and not task["terminal_exec"]
                 and task["entry"] is None and task.get("native_pending") is None
                 and self.pending_loopback is None, "entry_phase")
        self._namespace(event, task, status)
        name, number = STEPS[self.count]
        args = base._args(info["args"])
        _require(info["number"] == number, "expected_" + name)
        self._inputs(event, number, name, args)
        task["entry"] = (number, args)
        task["entry_ip_sp"] = (info["ip"], info["sp"])
        self.pending_loopback = (task["pid"], task["starttime"], event["seq"], self.count)

    def _inputs(self, event, number, name, args):
        if number == 16:
            _require(args[:2] == (self.lookup_fd, INDEX_IOCTL), "lookup_ioctl")
            # Only the name is initialized on entry. Do not retain ifreq padding.
            value, = _windows(event, (args[2], 16, 40, True))
            _require(value == _NAME, "interface_name")
        elif number == 49:
            _require(args[0] == self.route_fd and args[2] == 12, "bind_arguments")
            address, = _windows(event, (args[1], 12, 12, False))
            _require(address == _SOURCE, "bind_address")
        elif number == 44:
            # The selected loopback_setup uses the same buffer for both
            # requests. Bind the observed base, never a fixture address.
            if name == "address_send" and self.send_buffer is None:
                self.send_buffer = args[1]
            _require(args[1] == self.send_buffer, "send_buffer_changed")
            # Require writable coverage of the selected array. Capture
            # just the initialized message, never unrelated stack bytes.
            _require(0 < args[1] <= base.U64 - BUFFER_BYTES, "send_buffer_bounds")
            base.legacy._mapping(event, args[1], BUFFER_BYTES, writable=True)
            expected = _request(0 if name == "address_send" else 1, self.index)
            _require(args[0] == self.route_fd and args[2:4] == (len(expected), 0)
                     and args[5] == 12, "send_arguments")
            payload, target = _windows(event, (args[1], len(expected), len(expected), False),
                                       (args[4], 12, 12, False))
            _require(target == _KERNEL and payload == expected, "request_bytes")
        else:
            _windows(event)
            if number == 41:
                expected = LOOKUP_SOCKET if name == "lookup_socket" else ROUTE_SOCKET
                _require(args[:3] == expected, "socket_kind")
            elif number == 3:
                fd = self.lookup_fd if name == "lookup_close" else self.route_fd
                _require(args[0] == fd, "close_descriptor")
            elif number == 45:
                _require(args[0] == self.route_fd and args[2:] == (BUFFER_BYTES, 0, 0, 0)
                         and 0 < args[1] <= base.U64 - BUFFER_BYTES, "receive_arguments")
                base.legacy._mapping(event, args[1], BUFFER_BYTES, writable=True)
            else:
                _require(number == 39, "unknown_operation")

    def _exit(self, event, task, info, regs, status):
        pending = self.pending_loopback
        if pending is None or task["pid"] != pending[0]:
            token = task.get("native_pending") or {}
            super()._exit(event, task, info, regs, status)
            if (token.get("kind") == "cap_drop" and token["pass"] == 0
                    and base._capability_pass_complete(self._progress(task), 0)):
                self._namespace(event, task, status, anchor=True)
            return
        self._namespace(event, task, status)
        _require(task["starttime"] == pending[1] and pending[2] < event["seq"]
                 and pending[3] == self.count and task["entry"] is not None, "exit_order")
        name, number = STEPS[self.count]
        original, args = task["entry"]
        _require(number == original == regs[15] and task["entry_ip_sp"] == (info["ip"], info["sp"])
                 and tuple(regs[i] for i in (14, 13, 12, 7, 9, 8)) == args,
                 "return_registers")
        result = info["result"]
        _require(info["error"] == 0 and result >= 0, "failed_" + name)
        if number == 16:
            value, = _windows(event, (args[2], 20, 40, True))
            index = struct.unpack_from("<i", value, 16)[0]
            _require(result == 0 and value[:16] == _NAME and index > 0, "interface_index")
            self.index = index
        elif number == 45:
            ack = _ack(_request(0 if name == "address_reply" else 1, self.index))
            _require(result == len(ack), "ack_length")
            payload, = _windows(event, (args[1], len(ack), BUFFER_BYTES, True))
            _require(payload == ack, "ack_bytes")
        elif number == 41:
            _windows(event)
            # Original entry and seccomp payloads remain live. A closed
            # lookup descriptor number is recycled for the route socket.
            _require(3 <= result < (1 << 20)
                     and result not in (4, 5, self._progress(task)["lifecycle_fd"]),
                     "descriptor_collision")
            if name == "lookup_socket":
                self.lookup_fd = result
            else:
                # No intervening descriptor allocation on the selected single-thread path.
                _require(result == self.lookup_fd, "descriptor_reuse")
                self.route_fd = result
        else:
            self._inputs(event, number, name, args)
            expected = 1 if number == 39 else args[2] if number == 44 else 0
            _require(result == expected, "return_" + name)
        self.count += 1
        self.pending_loopback = None
        task["entry"] = task["entry_ip_sp"] = None

    def _subset_ready(self):
        return self.count == len(STEPS) and self.pending_loopback is None and super()._subset_ready()

    def loopback_observation(self):
        return {"completed_call_pairs": self.count,
                "lookup_fd": self.lookup_fd, "route_fd": self.route_fd,
                "interface_index": self.index,
                "namespace_pid": None if self.ns_pids is None else int(self.ns_pids[-1]),
                "complete_prefix": self.count == len(STEPS) and self.pending_loopback is None}
