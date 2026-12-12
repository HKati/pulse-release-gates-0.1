#!/usr/bin/env python3
"""Data-only, stop-bound parsers for the B2 native-entry snapshot contract.

Nothing in this module opens /proc, invokes a subject, or grants execution
authority.  The caller supplies preserved bytes and a context reconstructed from
the ordered control ledger.  A context is not a user-selectable admission policy.
In particular, object expectations must come from earlier independently checked
creation/transfer observations, not the snapshot producer's summary.

``verify_snapshot(snapshot, context, payloads)`` uses the closed envelope below:
kind, role, pid, starttime, stop_seq, stat_before, status_before, stat_after,
status_after, data.  The four proc fields are lowercase hex.  ``context`` contains
role, pid, starttime, parent_pid, observer_pid, stop_seq, stop_kind, snapshot_seq
and last_resume_seq.  Kind-specific expectations are documented at each helper.
The coordinator must bind snapshot_seq to this exact record in its journal.
Every read in one group occurs while that consumed stop remains held.
"""
from __future__ import annotations

import re
import stat
import struct
from collections.abc import Mapping

import required_gate_idempotence_containment_entry_native_v0 as common

need = common.need
U32 = (1 << 32) - 1
U64 = (1 << 64) - 1
PAGE = 4096
RAW_LIMIT = 65536
CAPTURE_LIMIT = 33554432
ENTRY_PATH = "/runtime/bootstrap/containment-entry"
NS_TYPES = {"mnt": 0x20000, "cgroup": 0x2000000, "uts": 0x4000000,
            "ipc": 0x8000000, "user": 0x10000000, "pid": 0x20000000,
            "pid_for_children": 0x20000000, "net": 0x40000000,
            "time": 0x80, "time_for_children": 0x80}
REQUIRED_NS = frozenset(("mnt", "cgroup", "uts", "ipc", "user", "pid",
                         "pid_for_children", "net"))
ENVELOPE_KEYS = frozenset(("kind", "role", "pid", "starttime", "stop_seq",
    "stat_before", "status_before", "stat_after", "status_after", "data"))
SNAPSHOT_DATA_KEYS = {
    "terminal_task": frozenset(("fds", "cmdline", "environ")),
    "helper_fds": frozenset(("fds",)),
    "native_maps": frozenset(("maps", "backings")),
    "readonly_view": frozenset(("mountinfo", "view", "root_statx", "cwd_statx",
                                "exe_statx", "exe_chunks")),
    "l_monitor": frozenset(("fds", "regs", "maps", "poll_address", "poll_array")),
    "namespace_state": frozenset(("namespaces", "namespace_dirents", "uid_map",
                                  "gid_map", "setgroups")),
    "filter_submission": frozenset(("phase", "regs", "syscall_info", "maps", "memory")),
}
CAP_FIELDS = ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")
IDENTITY_STATUS_FIELDS = ("Pid", "Tgid", "PPid", "TracerPid", "Threads", "NSpid",
                          "Uid", "Gid", *CAP_FIELDS, "NoNewPrivs", "Seccomp", "Seccomp_filters")


def _keys(value, keys, code):
    need(type(value) is dict and set(value) == set(keys), code)


def _uint(value, code, minimum=0, maximum=U64):
    need(type(value) is int and minimum <= value <= maximum, code)
    return value


def _hex(value, maximum=RAW_LIMIT, *, empty=False, size=None):
    need(type(value) is str and len(value) % 2 == 0 and len(value) <= maximum * 2
         and re.fullmatch(r"[0-9a-f]*", value) is not None
         and (bool(value) or empty), "snapshot_raw_hex")
    raw = bytes.fromhex(value)
    need(size is None or len(raw) == size, "snapshot_raw_size")
    return raw


def _ascii(raw, code, maximum=RAW_LIMIT, *, empty=False):
    need(type(raw) is bytes and len(raw) <= maximum and (bool(raw) or empty)
         and b"\x00" not in raw and b"\r" not in raw, code)
    try:
        return raw.decode("ascii")
    except UnicodeError:
        need(False, code)


def _decimal(token, code, *, signed=False, maximum=U64):
    need(type(token) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)" if signed
         else r"(?:0|[1-9][0-9]*)", token) is not None, code)
    value = int(token)
    need((-maximum <= value if signed else value >= 0) and value <= maximum, code)
    return value


def parse_stat(raw):
    """Parse the selected 52-field Linux proc stat layout, including tricky comm."""
    text = _ascii(raw, "snapshot_stat_encoding")
    need(text.endswith("\n"), "snapshot_stat_newline")
    opening, closing = text.find(" ("), text.rfind(") ")
    need(opening > 0 and closing > opening + 1, "snapshot_stat_comm")
    pid = _decimal(text[:opening], "snapshot_stat_pid", maximum=2147483647)
    tail = text[closing + 2:].strip().split()
    need(len(tail) == 50 and tail[0] in "RSDZTtXxKWPI", "snapshot_stat_fields")
    numbers = [_decimal(item, "snapshot_stat_integer", signed=True) for item in tail[1:]]
    need(pid > 0 and numbers[0] >= 0 and numbers[16] >= 1 and numbers[18] >= 0,
         "snapshot_stat_identity")
    return {"pid": pid, "comm": text[opening + 2:closing], "state": tail[0],
            "ppid": numbers[0], "threads": numbers[16], "starttime": numbers[18]}


def parse_status(raw):
    text = _ascii(raw, "snapshot_status_encoding")
    need(text.endswith("\n"), "snapshot_status_newline")
    fields = {}
    for line in text.splitlines():
        need(":" in line, "snapshot_status_line")
        key, value = line.split(":", 1)
        need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9()]*", key) is not None
             and key not in fields and value.startswith(("\t", " ")),
             "snapshot_status_key")
        fields[key] = value.strip()
    need(set(IDENTITY_STATUS_FIELDS) <= set(fields) and "State" in fields,
         "snapshot_status_required")
    for key in ("Pid", "Tgid", "PPid", "TracerPid", "Threads", "NoNewPrivs", "Seccomp", "Seccomp_filters"):
        fields[key] = _decimal(fields[key], "snapshot_status_integer", maximum=U32)
    for key in ("Uid", "Gid"):
        values = fields[key].split()
        need(len(values) == 4, "snapshot_status_ids")
        fields[key] = tuple(_decimal(item, "snapshot_status_id", maximum=U32) for item in values)
    ids = fields["NSpid"].split()
    need(1 <= len(ids) <= 32, "snapshot_status_nspid")
    fields["NSpid"] = tuple(_decimal(item, "snapshot_status_nspid", maximum=2147483647) for item in ids)
    need(all(fields["NSpid"]), "snapshot_status_nspid")
    for key in CAP_FIELDS:
        need(re.fullmatch(r"[0-9a-fA-F]{16}", fields[key]) is not None, "snapshot_status_capability")
        fields[key] = int(fields[key], 16)
    need(fields["NoNewPrivs"] in (0, 1) and fields["Seccomp"] in (0, 1, 2),
         "snapshot_status_security_mode")
    return fields


def parse_id_map(raw):
    text = _ascii(raw, "snapshot_id_map_encoding")
    need(text.endswith("\n"), "snapshot_id_map_newline")
    rows = []
    for line in text.splitlines():
        words = line.split()
        need(len(words) == 3 and len(rows) < 340, "snapshot_id_map_row")
        inside, outside, count = (_decimal(word, "snapshot_id_map_integer", maximum=U32)
                                  for word in words)
        need(count > 0 and inside + count <= 1 << 32 and outside + count <= 1 << 32,
             "snapshot_id_map_extent")
        for previous in rows:
            need(inside + count <= previous[0] or previous[0] + previous[2] <= inside,
                 "snapshot_id_map_inside_overlap")
            need(outside + count <= previous[1] or previous[1] + previous[2] <= outside,
                 "snapshot_id_map_outside_overlap")
        rows.append((inside, outside, count))
    need(bool(rows), "snapshot_id_map_empty")
    return tuple(rows)


def parse_maps(raw):
    text = _ascii(raw, "snapshot_maps_encoding")
    need(text.endswith("\n"), "snapshot_maps_newline")
    rows = []
    pattern = re.compile(r"([0-9a-f]+)-([0-9a-f]+) ([r-][w-][x-][ps]) ([0-9a-f]+) ([0-9a-f]+):([0-9a-f]+) ([0-9]+)(?: +(.*))?")
    for line in text.splitlines():
        match = pattern.fullmatch(line)
        need(match is not None and len(rows) < 1024, "snapshot_maps_row")
        start, end, perms, offset, major, minor, inode, path = match.groups()
        row = {"start": int(start, 16), "end": int(end, 16), "perms": perms,
               "offset": int(offset, 16), "dev_major": int(major, 16),
               "dev_minor": int(minor, 16), "inode": int(inode), "path": path or ""}
        need(0 < row["start"] < row["end"] <= U64 and row["end"] - row["start"] <= (1 << 47)
             and row["offset"] <= U64 and row["dev_major"] <= U32 and row["dev_minor"] <= U32
             and row["inode"] <= U64 and row["start"] % PAGE == row["end"] % PAGE == row["offset"] % PAGE == 0,
             "snapshot_maps_extent")
        need(not rows or rows[-1]["end"] <= row["start"], "snapshot_maps_overlap_or_order")
        rows.append(row)
    need(bool(rows), "snapshot_maps_empty")
    return rows


def _proc_path(value):
    need(type(value) is str and bool(value), "snapshot_path")
    output, index = "", 0
    while index < len(value):
        if value[index] == "\\":
            escape = value[index + 1:index + 4]
            need(len(escape) == 3 and escape in ("040", "011", "012", "134"), "snapshot_path_escape")
            output += chr(int(escape, 8))
            index += 4
        else:
            output += value[index]
            index += 1
    need(output.startswith("/") and "\x00" not in output
         and all(part not in (".", "..") for part in output.split("/")[1:])
         and (output == "/" or not output.endswith("/")) and "//" not in output,
         "snapshot_path_components")
    return output


def parse_mountinfo(raw):
    text = _ascii(raw, "snapshot_mountinfo_encoding")
    need(text.endswith("\n"), "snapshot_mountinfo_newline")
    result, ids = [], set()
    for line in text.splitlines():
        fields = line.split(" ")
        need("" not in fields and fields.count("-") == 1 and len(result) < 256,
             "snapshot_mountinfo_fields")
        separator = fields.index("-")
        need(separator >= 6 and len(fields) == separator + 4, "snapshot_mountinfo_separator")
        identity = _decimal(fields[0], "snapshot_mount_id", maximum=U32)
        parent = _decimal(fields[1], "snapshot_mount_parent", maximum=U32)
        device = fields[2].split(":")
        need(len(device) == 2 and identity > 0 and identity not in ids, "snapshot_mount_identity")
        major, minor = (_decimal(part, "snapshot_mount_device", maximum=U32) for part in device)
        options, super_options = fields[5].split(","), fields[-1].split(",")
        need(len(options) == len(set(options)) and len(super_options) == len(set(super_options))
             and all(options) and all(super_options) and len({"ro", "rw"} & set(options)) == 1,
             "snapshot_mount_options")
        optional = fields[6:separator]
        need(len(optional) == len(set(optional)), "snapshot_mount_optional_duplicate")
        ids.add(identity)
        result.append({"mount_id": identity, "parent_id": parent, "dev_major": major,
            "dev_minor": minor, "root": _proc_path(fields[3]), "mountpoint": _proc_path(fields[4]),
            "options": tuple(options), "optional": tuple(optional), "fs_type": fields[-3],
            "source": fields[-2], "super_options": tuple(super_options)})
    need(bool(result), "snapshot_mountinfo_empty")
    return result


def parse_fdinfo(raw):
    text = _ascii(raw, "snapshot_fdinfo_encoding")
    need(text.endswith("\n"), "snapshot_fdinfo_newline")
    fields = {}
    for line in text.splitlines():
        need(":" in line, "snapshot_fdinfo_line")
        name, value = line.split(":", 1)
        need(re.fullmatch(r"[a-z][a-z0-9_-]*", name) is not None and name not in fields,
             "snapshot_fdinfo_key")
        fields[name] = value.strip()
    need({"pos", "flags", "mnt_id", "ino"} <= set(fields), "snapshot_fdinfo_required")
    for name in ("pos", "mnt_id", "ino", "eventfd-id", "eventfd-semaphore"):
        if name in fields:
            fields[name] = _decimal(fields[name], "snapshot_fdinfo_integer")
    need(re.fullmatch(r"[0-7]+", fields["flags"]) is not None, "snapshot_fdinfo_flags")
    fields["flags"] = int(fields["flags"], 8)
    need(fields["flags"] <= U32, "snapshot_fdinfo_flags_extent")
    for name in ("eventfd-count", "sigmask"):
        if name in fields:
            need(re.fullmatch(r"[0-9a-fA-F]{1,16}", fields[name]) is not None,
                 "snapshot_fdinfo_hex")
            fields[name] = int(fields[name], 16)
    if "eventfd-semaphore" in fields:
        need(fields["eventfd-semaphore"] in (0, 1), "snapshot_eventfd_semaphore")
    return fields


def parse_environment(raw):
    need(type(raw) is bytes and 0 < len(raw) <= RAW_LIMIT and raw.endswith(b"\0"),
         "snapshot_environment_extent")
    fields = {}
    for item in raw[:-1].split(b"\0"):
        need(b"=" in item, "snapshot_environment_entry")
        name, value = item.split(b"=", 1)
        need(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*", name) is not None and name not in fields,
             "snapshot_environment_duplicate_or_name")
        fields[name] = value
    return fields


def parse_statx(raw):
    """Decode the fixed Linux statx prefix; preserve future tail without guessing."""
    need(type(raw) is bytes and len(raw) == 256, "snapshot_statx_extent")
    mask, blocksize, attributes, nlink, uid, gid, mode = struct.unpack_from("<IIQIIIH", raw)
    need(mask & 0x13DF == 0x13DF, "snapshot_statx_required_mask")
    inode, size, blocks, attribute_mask = struct.unpack_from("<QQQQ", raw, 32)
    rmajor, rminor, major, minor = struct.unpack_from("<IIII", raw, 128)
    mount_id = struct.unpack_from("<Q", raw, 144)[0]
    need(inode > 0 and mount_id > 0 and mode & 0xF000 in
         (0, stat.S_IFREG, stat.S_IFDIR, stat.S_IFLNK, stat.S_IFIFO, stat.S_IFCHR,
          stat.S_IFBLK, stat.S_IFSOCK), "snapshot_statx_type")
    return {"mask": mask, "blocksize": blocksize, "attributes": attributes,
        "nlink": nlink, "uid": uid, "gid": gid, "mode": mode, "inode": inode,
        "size": size, "blocks": blocks, "attributes_mask": attribute_mask,
        "rdev_major": rmajor, "rdev_minor": rminor, "dev_major": major,
        "dev_minor": minor, "mount_id": mount_id,
        "mtime": raw[112:128].hex(), "ctime": raw[96:112].hex()}


def parse_dirents(raw):
    """Decode Linux getdents64 records; duplicate names and malformed padding fail."""
    need(type(raw) is bytes and len(raw) <= RAW_LIMIT, "snapshot_dirents_extent")
    result, names, cursor = [], set(), 0
    while cursor < len(raw):
        need(len(raw) - cursor >= 24, "snapshot_dirent_short")
        inode, cookie, reclen, dtype = struct.unpack_from("<QqHB", raw, cursor)
        need(inode > 0 and reclen >= 24 and reclen % 8 == 0 and cursor + reclen <= len(raw)
             and dtype in (0, 1, 2, 4, 6, 8, 10, 12), "snapshot_dirent_header")
        name_field = raw[cursor + 19:cursor + reclen]
        end = name_field.find(b"\0")
        need(end > 0, "snapshot_dirent_name_termination")
        name = name_field[:end]
        # getdents padding is unspecified. Do not assign zero semantics to it.
        need(b"/" not in name and name not in names and len(name) <= 255,
             "snapshot_dirent_name")
        names.add(name)
        result.append({"inode": inode, "cookie": cookie, "type": dtype, "name": name})
        cursor += reclen
    return result


def _directory(group):
    _keys(group, ("chunks", "eof_result"), "snapshot_directory_shape")
    need(type(group["chunks"]) is list and len(group["chunks"]) <= 64
         and type(group["eof_result"]) is int and group["eof_result"] == 0,
         "snapshot_directory_eof")
    entries, seen = [], set()
    for encoded in group["chunks"]:
        for row in parse_dirents(_hex(encoded)):
            need(row["name"] not in seen, "snapshot_directory_duplicate")
            seen.add(row["name"])
            entries.append(row)
    need({b".", b".."} <= seen, "snapshot_directory_dots")
    return entries


def object_identity(info):
    return {name: info[name] for name in ("dev_major", "dev_minor", "inode")}


def _same_object(left, right):
    return object_identity(left) == object_identity(right)


def _expected_object(actual, expected, code):
    _keys(expected, ("dev_major", "dev_minor", "inode"), code)
    for name in expected:
        _uint(expected[name], code, minimum=1 if name == "inode" else 0)
    need(object_identity(actual) == expected, code)


def _stable_statx(before, after):
    names = ("dev_major", "dev_minor", "inode", "mode", "uid", "gid", "size",
             "nlink", "mount_id", "mtime", "ctime")
    need(all(before[name] == after[name] for name in names), "snapshot_file_changed")


def _chunks(rows, maximum):
    need(type(rows) is list and len(rows) <= 512, "snapshot_content_chunks")
    result = bytearray()
    for row in rows:
        _keys(row, ("offset", "hex"), "snapshot_content_chunk_shape")
        need(type(row["offset"]) is int and row["offset"] == len(result),
             "snapshot_content_chunk_offset")
        block = _hex(row["hex"])
        need(len(result) + len(block) <= maximum, "snapshot_content_extent")
        result.extend(block)
    return bytes(result)


def _mapping_at(maps, address, length, *, writable=False):
    _uint(address, "snapshot_memory_address", 1)
    _uint(length, "snapshot_memory_length", 1, RAW_LIMIT)
    need(address <= U64 - length, "snapshot_memory_overflow")
    matches = [row for row in maps if row["start"] <= address and address + length <= row["end"]]
    need(len(matches) == 1 and matches[0]["perms"][0] == "r"
         and (not writable or matches[0]["perms"][1] == "w"), "snapshot_memory_mapping")
    return matches[0]


def _registers(raw):
    need(len(raw) == 216, "snapshot_register_extent")
    values = struct.unpack("<27Q", raw)
    return {"number": values[15], "args": tuple(values[index] for index in (14, 13, 12, 7, 9, 8)),
            "result": values[10], "ip": values[16], "sp": values[19], "flags": values[18]}


def _task_binding(snapshot, context):
    for name in ("role", "pid", "starttime", "stop_seq"):
        need(snapshot[name] == context.get(name), "snapshot_stop_binding")
    need(snapshot["role"] in ("L", "R", "T"), "snapshot_role")
    _uint(snapshot["pid"], "snapshot_pid", 2, 2147483647)
    _uint(snapshot["starttime"], "snapshot_starttime")
    _uint(snapshot["stop_seq"], "snapshot_stop_sequence")
    _uint(context.get("snapshot_seq"), "snapshot_journal_sequence")
    need(type(context.get("last_resume_seq")) is int
         and -1 <= context["last_resume_seq"] < snapshot["stop_seq"] < context["snapshot_seq"],
         "snapshot_stop_not_held")
    _uint(context.get("observer_pid"), "snapshot_observer", 2, 2147483647)
    _uint(context.get("parent_pid"), "snapshot_parent", 1, 2147483647)
    samples = []
    for phase in ("before", "after"):
        proc_stat = parse_stat(_hex(snapshot["stat_" + phase]))
        status = parse_status(_hex(snapshot["status_" + phase]))
        need(proc_stat["pid"] == snapshot["pid"] == status["Pid"] == status["Tgid"]
             and proc_stat["starttime"] == snapshot["starttime"]
             and proc_stat["ppid"] == status["PPid"] == context["parent_pid"]
             and proc_stat["threads"] == status["Threads"] == 1
             and proc_stat["state"] == "t" and status["State"] == "t (tracing stop)"
             and status["TracerPid"] == context["observer_pid"]
             and status["NSpid"][0] == snapshot["pid"], "snapshot_task_identity")
        samples.append(status)
    need(all(samples[0][name] == samples[1][name] for name in IDENTITY_STATUS_FIELDS),
         "snapshot_task_state_changed")
    if "nspid" in context:
        need(samples[0]["NSpid"] == tuple(context["nspid"]), "snapshot_namespace_pid")
    return samples[0]


def _fd_table(group, context, role, *, helper=False):
    """Expected descriptor identities originate in the checked ownership ledger.

    context['fd_expectations'] maps decimal fd strings to {kind, identity}; extra
    fields are prohibited. kind is stdin/stdout/stderr/eventfd/signalfd or, at
    helper barrier only, arguments/entry/filter/launcher/barrier.
    """
    _keys(group, ("directory", "items"), "snapshot_fds_shape")
    entries = _directory(group["directory"])
    names = {row["name"] for row in entries} - {b".", b".."}
    need(all(re.fullmatch(rb"(?:0|[1-9][0-9]*)", name) is not None for name in names),
         "snapshot_fd_directory_name")
    need(all(row["type"] == (4 if row["name"] in (b".", b"..") else 10)
             for row in entries), "snapshot_fd_directory_type")
    items = group["items"]
    expected = context.get("fd_expectations")
    need(type(items) is list and type(expected) is dict and len(items) <= 8,
         "snapshot_fd_expectations")
    need({name.decode("ascii") for name in names} == set(expected), "snapshot_fd_complete_roster")
    result, kinds = {}, set()
    for item in items:
        _keys(item, ("fd", "link", "fdinfo", "statx", "getfd_result", "getfl_result",
                     "seals_result", "content_chunks"), "snapshot_fd_shape")
        fd = _uint(item["fd"], "snapshot_fd_number", 0, 1048575)
        need(fd not in result and str(fd) in expected, "snapshot_fd_duplicate_or_unselected")
        specification = expected[str(fd)]
        _keys(specification, ("kind", "identity"), "snapshot_fd_specification")
        kind = specification["kind"]
        need(type(kind) is str and kind not in kinds, "snapshot_fd_role_duplicate")
        kinds.add(kind)
        info = parse_fdinfo(_hex(item["fdinfo"]))
        attributes = parse_statx(_hex(item["statx"], size=256))
        _expected_object(attributes, specification["identity"], "snapshot_fd_object")
        need(info["ino"] == attributes["inode"] and info["mnt_id"] == attributes["mount_id"],
             "snapshot_fdinfo_object")
        getfd = _uint(item["getfd_result"], "snapshot_getfd", 0, 1)
        getfl = _uint(item["getfl_result"], "snapshot_getfl", 0, U32)
        need(info["flags"] == getfl | (0o2000000 if getfd else 0), "snapshot_fd_flags")
        link = _hex(item["link"])
        need(b"\0" not in link and b"\n" not in link, "snapshot_fd_link")
        access = getfl & 3
        if kind in ("stdin", "arguments", "entry", "filter", "launcher"):
            need(stat.S_ISREG(attributes["mode"]) and not attributes["mode"] & 0o6000
                 and access == 0 and getfl & ~0o100000 == 0 and info["pos"] == 0
                 and type(item["seals_result"]) is int and item["seals_result"] == 15,
                 "snapshot_sealed_fd")
            need(link.startswith(b"/memfd:") or link.startswith(b"memfd:"), "snapshot_memfd_link")
            need(getfd == int(kind == "launcher"), "snapshot_regular_cloexec")
        elif kind in ("stdout", "stderr", "barrier"):
            need(stat.S_ISFIFO(attributes["mode"]) and access == (0 if kind == "barrier" else 1)
                 and getfl & 0o4000 and getfl & ~(3 | 0o4000 | 0o100000) == 0
                 and getfd == int(kind == "barrier")
                 and link == ("pipe:[%d]" % attributes["inode"]).encode("ascii")
                 and item["seals_result"] is None and item["content_chunks"] == [],
                 "snapshot_pipe_fd")
        elif kind == "eventfd":
            need(link == b"anon_inode:[eventfd]" and access == 2 and getfd == 1
                 and getfl & 0o4000 and getfl & ~(3 | 0o4000 | 0o100000) == 0
                 and stat.S_IFMT(attributes["mode"]) == 0 and info.get("eventfd-semaphore") == 0
                 and info.get("eventfd-count") == 0
                 and info.get("eventfd-id") == context.get("lifecycle_eventfd_id")
                 and type(context.get("lifecycle_eventfd_id")) is int
                 and item["seals_result"] is None and item["content_chunks"] == [],
                 "snapshot_eventfd_identity")
        elif kind == "signalfd":
            need(link == b"anon_inode:[signalfd]" and access == 2 and getfd == 1
                 and getfl & 0o4000 and getfl & ~(3 | 0o4000 | 0o100000) == 0
                 and stat.S_IFMT(attributes["mode"]) == 0 and info.get("sigmask") == 1 << 16
                 and item["seals_result"] is None and item["content_chunks"] == [],
                 "snapshot_signalfd")
        else:
            need(False, "snapshot_fd_unknown_role")
        result[fd] = {"kind": kind, "object": object_identity(attributes), "statx": attributes,
                      "fdinfo": info, "content_chunks": item["content_chunks"]}
    required = ({"stdin", "stdout", "stderr", "arguments", "entry", "filter", "launcher", "barrier"}
                if helper else {"stdin", "stdout", "stderr"} |
                ({"eventfd", "signalfd"} if role == "L" else {"eventfd"} if role == "R" else set()))
    need(kinds == required and set(result) == {int(name) for name in names}, "snapshot_fd_roles")
    need(all(result.get(fd, {}).get("kind") == kind for fd, kind in ((0, "stdin"), (1, "stdout"), (2, "stderr"))),
         "snapshot_stdio_numbers")
    identities = [tuple(row["object"].values()) for row in result.values() if row["kind"] not in ("eventfd", "signalfd")]
    need(len(identities) == len(set(identities)), "snapshot_fd_object_alias")
    return result


def _terminal(data, context, payloads, status):
    role = context["role"]
    need(context["stop_kind"] == ("exec" if role == "T" else "syscall_entry"), "snapshot_terminal_stop")
    need(status["NoNewPrivs"] == 1 and status["Seccomp"] == 2
         and status["Seccomp_filters"] >= (1 if role == "L" else 2),
         "snapshot_terminal_filter_layers")
    if role != "T":
        need(type(context.get("syscall_number")) is int
             and context["syscall_number"] == (7 if role == "L" else 61), "snapshot_terminal_syscall")
    table = _fd_table(data["fds"], context, role)
    need(_chunks(table[0]["content_chunks"], 0) == b"" and table[0]["statx"]["size"] == 0,
         "snapshot_stdin_empty")
    if role == "T":
        need(parse_environment(_hex(data["environ"])) == {b"LC_ALL": b"C", b"TZ": b"UTC", b"PWD": b"/empty"}
             and _hex(data["cmdline"]) == ENTRY_PATH.encode("ascii") + b"\0worker\0",
             "snapshot_terminal_vectors")
        need(all(status[field] == 0 for field in CAP_FIELDS) and status["NoNewPrivs"] == 1
             and status["Seccomp"] == 2, "snapshot_terminal_credentials")
    else:
        # proc environ is mm->env_start/env_end from the launcher exec. R's
        # later libc setenv(PWD) changes its live vector but does not update
        # that proc range. Only T's successful exec makes PWD part of its
        # observed initial environment. This is not R live-vector readback.
        need(_hex(data["cmdline"]) == b"bubblewrap\0--args\0" + b"3\0"
             and parse_environment(_hex(data["environ"])) == {b"LC_ALL": b"C", b"TZ": b"UTC"},
             "snapshot_launcher_vectors")
    expected = context.get("credentials")
    _keys(expected, ("Uid", "Gid", *CAP_FIELDS, "NoNewPrivs", "Seccomp", "Seccomp_filters"), "snapshot_credentials_selection")
    for name, value in expected.items():
        if name in ("Uid", "Gid"):
            need(type(value) in (tuple, list) and len(value) == 4 and all(type(v) is int for v in value)
                 and status[name] == tuple(value), "snapshot_selected_credentials")
        else:
            need(type(value) is int and status[name] == value, "snapshot_selected_credentials")
    return {"fd_numbers": sorted(table), "fd_objects": {str(fd): row["object"] for fd, row in table.items()},
            "credentials": {name: list(status[name]) if name in ("Uid", "Gid") else status[name] for name in expected}}


def _helper(data, context, payloads, status):
    need(context["role"] == "L" and context["stop_kind"] in ("interrupt", "syscall_entry"), "snapshot_helper_stop")
    table = _fd_table(data["fds"], context, "L", helper=True)
    need(set(table) == set(range(8)), "snapshot_helper_fd_numbers")
    selection = {0: ("stdin", b""), 3: ("arguments", payloads["arguments.bin"]),
        4: ("entry", payloads["entry.elf"]), 5: ("filter", payloads["containment.bpf"]),
        6: ("launcher", payloads["native/bwrap"])}
    need(table[7]["kind"] == "barrier", "snapshot_helper_barrier_fd")
    for fd, (kind, expected) in selection.items():
        row = table[fd]
        need(row["kind"] == kind and row["statx"]["size"] == len(expected)
             and _chunks(row["content_chunks"], len(expected)) == expected, "snapshot_helper_fd_bytes")
    need(len(set(status["Uid"])) == len(set(status["Gid"])) == 1
         and status["Uid"][0] > 0 and status["Gid"][0] > 0
         and all(status[name] == 0 for name in ("CapEff", "CapPrm", "CapInh")),
         "snapshot_helper_credentials")
    need(all(row["statx"]["uid"] == status["Uid"][0] and row["statx"]["gid"] == status["Gid"][0]
             for row in table.values()), "snapshot_helper_object_owner")
    return {"fd_numbers": list(range(8)), "entry_source_identity": table[4]["object"],
            "fd_objects": {str(fd): row["object"] for fd, row in table.items()}}


def _elf_loads(raw):
    need(len(raw) >= 64 and raw[:7] == b"\x7fELF\x02\x01\x01", "snapshot_elf_header")
    etype, machine, version = struct.unpack_from("<HHI", raw, 16)
    phoff = struct.unpack_from("<Q", raw, 32)[0]
    ehsize, phsize, phnum = struct.unpack_from("<HHH", raw, 52)
    need(etype in (2, 3) and machine == 62 and version == 1 and ehsize == 64
         and phsize == 56 and 1 <= phnum <= 128 and phoff <= len(raw)
         and phnum * phsize <= len(raw) - phoff, "snapshot_elf_program_headers")
    loads = []
    for index in range(phnum):
        kind, flags, offset, address, _physical, filesz, memsz, alignment = struct.unpack_from("<IIQQQQQQ", raw, phoff + index * phsize)
        if kind == 1:
            need(flags & ~7 == 0 and filesz <= memsz and offset <= len(raw)
                 and filesz <= len(raw) - offset and address <= U64 - memsz
                 and alignment in (0, 1, PAGE, 2097152) and address % PAGE == offset % PAGE,
                 "snapshot_elf_load")
            loads.append({"offset": offset, "address": address, "filesz": filesz, "memsz": memsz, "flags": flags})
    need(bool(loads), "snapshot_elf_no_load")
    return loads


def _native_maps(data, context, payloads, status):
    need(context["role"] == "L" and context["stop_kind"] == "syscall_entry"
         and context.get("syscall_number") == 56, "snapshot_native_map_checkpoint")
    maps = parse_maps(_hex(data["maps"]))
    expected = {name for name in payloads if name.startswith("native/")}
    need(expected == {"native/bwrap", "native/ld-linux-x86-64.so.2", "native/libc.so.6",
                      "native/libcap.so.2", "native/libpcre2-8.so.0", "native/libselinux.so.1"},
         "snapshot_native_payload_roster")
    need(type(data["backings"]) is list and len(data["backings"]) == len(expected), "snapshot_native_backing_roster")
    objects, paths = {}, set()
    for backing in data["backings"]:
        _keys(backing, ("payload", "statx_before", "statx_after", "content_chunks"), "snapshot_native_backing_shape")
        path = backing["payload"]
        need(type(path) is str and path in expected and path not in paths, "snapshot_native_backing_path")
        before, after = (parse_statx(_hex(backing[key], size=256)) for key in ("statx_before", "statx_after"))
        _stable_statx(before, after)
        need(stat.S_ISREG(before["mode"]) and before["size"] == len(payloads[path])
             and _chunks(backing["content_chunks"], len(payloads[path])) == payloads[path],
             "snapshot_native_backing_bytes")
        identity = (before["dev_major"], before["dev_minor"], before["inode"])
        need(identity not in objects, "snapshot_native_backing_alias")
        objects[identity] = {"payload": path, "loads": _elf_loads(payloads[path]), "biases": set(),
                             "mapped": 0, "executable": False, "mappings": []}
        paths.add(path)
    kernel = context.get("kernel_mapping_names")
    need(type(kernel) in (tuple, list) and set(kernel) <= {"[vdso]", "[vvar]", "[vvar_vclock]", "[vsyscall]"}
         and "[vdso]" in kernel and len(kernel) == len(set(kernel)), "snapshot_kernel_mapping_selection")
    seen_kernel, seen_named_anonymous, anonymous = set(), set(), []
    for mapping in maps:
        need(not (mapping["perms"][1] == "w" and mapping["perms"][2] == "x"), "snapshot_writable_executable_mapping")
        identity = (mapping["dev_major"], mapping["dev_minor"], mapping["inode"])
        if mapping["inode"]:
            need(identity in objects and mapping["perms"][3] == "p", "snapshot_unselected_native_mapping")
            obj = objects[identity]
            candidates = []
            for segment in obj["loads"]:
                start_offset = segment["offset"] // PAGE * PAGE
                end_offset = (segment["offset"] + segment["filesz"] + PAGE - 1) // PAGE * PAGE
                if start_offset <= mapping["offset"] < end_offset:
                    permissions = (4 if mapping["perms"][0] == "r" else 0) | (2 if mapping["perms"][1] == "w" else 0) | (1 if mapping["perms"][2] == "x" else 0)
                    if (permissions & ~segment["flags"] == 0
                            and permissions & (segment["flags"] & 5) == segment["flags"] & 5
                            and mapping["end"] - mapping["start"] <= end_offset - mapping["offset"]):
                        bias = mapping["start"] - (segment["address"] // PAGE * PAGE + mapping["offset"] - start_offset)
                        if bias >= 0 and bias % PAGE == 0:
                            candidates.append(bias)
            need(bool(candidates), "snapshot_native_load_relation")
            obj["biases"] = set(candidates) if not obj["mapped"] else obj["biases"] & set(candidates)
            need(bool(obj["biases"]), "snapshot_native_load_bias")
            obj["mapped"] += 1
            obj["executable"] |= mapping["perms"][2] == "x"
            obj["mappings"].append(mapping)
        elif mapping["path"] in kernel:
            need(mapping["path"] not in seen_kernel and mapping["perms"][1] != "w",
                 "snapshot_kernel_mapping")
            seen_kernel.add(mapping["path"])
        else:
            need(mapping["path"] in ("", "[heap]", "[stack]") and mapping["perms"] in ("r--p", "rw-p", "---p")
                 and mapping["dev_major"] == mapping["dev_minor"] == mapping["offset"] == 0,
                 "snapshot_anonymous_mapping")
            anonymous.append(mapping)
            if mapping["path"]:
                need(mapping["path"] not in seen_named_anonymous, "snapshot_anonymous_named_duplicate")
                seen_named_anonymous.add(mapping["path"])
    need("[stack]" in seen_named_anonymous and seen_kernel == set(kernel)
         and all(obj["mapped"] and obj["executable"] and len(obj["biases"]) == 1 for obj in objects.values()),
         "snapshot_native_mapping_incomplete")
    def covered(start, end, intervals):
        """Union coverage permits adjacent RELRO/protection-split mappings."""
        cursor = start
        for low, high in sorted(intervals):
            if high <= cursor or low >= end:
                continue
            if low > cursor:
                return False
            cursor = min(end, high)
            if cursor == end:
                return True
        return cursor == end

    bss_ranges = []
    for obj in objects.values():
        bias = next(iter(obj["biases"]))
        for segment in obj["loads"]:
            start = bias + segment["address"] // PAGE * PAGE
            file_end = bias + (segment["address"] + segment["filesz"] + PAGE - 1) // PAGE * PAGE
            memory_end = bias + (segment["address"] + segment["memsz"] + PAGE - 1) // PAGE * PAGE
            need(memory_end <= U64, "snapshot_native_load_address_overflow")
            if segment["filesz"]:
                need(covered(start, file_end, [(row["start"], row["end"]) for row in obj["mappings"]]),
                     "snapshot_native_load_pages_missing")
            else:
                # A zero-file-size LOAD has no file-backed first page.
                file_end = start
            if memory_end > file_end:
                candidates = []
                for row in anonymous:
                    permissions = (4 if row["perms"][0] == "r" else 0) | (2 if row["perms"][1] == "w" else 0)
                    if (row["path"] != "[stack]" and permissions & ~segment["flags"] == 0
                            and permissions & (segment["flags"] & 4) == segment["flags"] & 4):
                        candidates.append((row["start"], row["end"]))
                need(covered(file_end, memory_end, candidates), "snapshot_native_bss_pages_missing")
                bss_ranges.append((file_end, memory_end))
    # Read-only anonymous pages are admitted here only as the declared ELF
    # memory tail; they are not a new generic anonymous mapping allowance.
    for row in anonymous:
        if row["perms"] == "r--p":
            need(covered(row["start"], row["end"], bss_ranges), "snapshot_unselected_readonly_anonymous")
    return {"mapped_payloads": sorted(paths), "mapping_count": len(maps),
            "load_biases": {obj["payload"]: next(iter(obj["biases"])) for obj in objects.values()},
            "file_load_pages_complete": True, "anonymous_bss_pages_complete": True}


def _readonly_view(data, context, payloads, status):
    need(context["role"] == "T" and context["stop_kind"] == "exec", "snapshot_view_stop")
    mounts = parse_mountinfo(_hex(data["mountinfo"]))
    need(len(mounts) == 2 and {row["mountpoint"] for row in mounts} == {"/", ENTRY_PATH},
         "snapshot_mount_roster")
    by_mount = {row["mountpoint"]: row for row in mounts}
    root_mount, entry_mount = by_mount["/"], by_mount[ENTRY_PATH]
    need(all("ro" in row["options"] and row["fs_type"] == "tmpfs" and not row["optional"] for row in mounts)
         and root_mount["root"] == "/" and entry_mount["parent_id"] == root_mount["mount_id"]
         and root_mount["mount_id"] != entry_mount["mount_id"], "snapshot_effective_readonly_mounts")
    expected_paths = {"/", "/empty", "/runtime", "/runtime/bootstrap", ENTRY_PATH}
    need(type(data["view"]) is list and len(data["view"]) == 5, "snapshot_view_roster")
    rows = {}
    for row in data["view"]:
        _keys(row, ("path", "statx_before", "statx_after", "content_chunks", "directory"), "snapshot_view_entry_shape")
        path = row["path"]
        need(type(path) is str and path in expected_paths and path not in rows, "snapshot_view_path")
        before, after = (parse_statx(_hex(row[key], size=256)) for key in ("statx_before", "statx_after"))
        _stable_statx(before, after)
        is_entry = path == ENTRY_PATH
        need(before["mode"] == (stat.S_IFREG | 0o500 if is_entry else stat.S_IFDIR | 0o700)
             and before["mount_id"] == (entry_mount if is_entry else root_mount)["mount_id"]
             and before["uid"] == status["Uid"][3] and before["gid"] == status["Gid"][3],
             "snapshot_view_mode_owner_mount")
        need((before["dev_major"], before["dev_minor"]) ==
             ((entry_mount if is_entry else root_mount)["dev_major"], (entry_mount if is_entry else root_mount)["dev_minor"]),
             "snapshot_view_mount_device")
        if is_entry:
            need(row["directory"] is None and before["size"] == len(payloads["entry.elf"])
                 and before["nlink"] == 0
                 and _chunks(row["content_chunks"], len(payloads["entry.elf"])) == payloads["entry.elf"],
                 "snapshot_view_entry_bytes")
        else:
            need(row["content_chunks"] == [], "snapshot_directory_content")
        rows[path] = {"stat": before, "directory": row["directory"]}
    need(set(rows) == expected_paths and len({tuple(object_identity(row["stat"]).values()) for row in rows.values()}) == 5,
         "snapshot_view_object_alias")
    for path, row in rows.items():
        if path == ENTRY_PATH:
            continue
        entries = _directory(row["directory"])
        children = {candidate.rsplit("/", 1)[-1]: candidate for candidate in rows if candidate != "/" and
                    (candidate.rsplit("/", 1)[0] or "/") == path}
        observed = {entry["name"].decode("ascii"): entry for entry in entries}
        need(set(observed) == {".", "..", *children}, "snapshot_view_directory_roster")
        parent = path.rsplit("/", 1)[0] or "/"
        need(observed["."]["inode"] == row["stat"]["inode"] and observed["."]["type"] == 4
             and observed[".."]["inode"] == rows[parent]["stat"]["inode"] and observed[".."]["type"] == 4,
             "snapshot_view_dot_identity")
        for name, child in children.items():
            # A mountpoint's getdents inode belongs to the covered dentry, not
            # necessarily to the mounted object. Its type/name are still bound;
            # the observed mount and opened statx supply the mounted identity.
            need(observed[name]["type"] == (8 if child == ENTRY_PATH else 4), "snapshot_view_dirent_type")
            if child != ENTRY_PATH:
                need(observed[name]["inode"] == rows[child]["stat"]["inode"], "snapshot_view_child_identity")
    root, cwd, executable = (parse_statx(_hex(data[key], size=256)) for key in ("root_statx", "cwd_statx", "exe_statx"))
    for actual, expected in ((root, rows["/"]["stat"]), (cwd, rows["/empty"]["stat"]), (executable, rows[ENTRY_PATH]["stat"])):
        _stable_statx(actual, expected)
    need(_chunks(data["exe_chunks"], len(payloads["entry.elf"])) == payloads["entry.elf"], "snapshot_actual_executable_bytes")
    _expected_object(rows[ENTRY_PATH]["stat"], object_identity(executable), "snapshot_exec_file_relation")
    source = context.get("entry_source_identity")
    _keys(source, ("dev_major", "dev_minor", "inode"), "snapshot_entry_source_identity")
    for name in source:
        _uint(source[name], "snapshot_entry_source_identity", 1 if name == "inode" else 0)
    need(object_identity(executable) != source, "snapshot_source_memfd_confused_with_copy")
    return {"view_paths": sorted(rows), "entry_source_identity": dict(source),
            "installed_entry_identity": object_identity(executable), "root_mount_id": root_mount["mount_id"],
            "entry_mount_id": entry_mount["mount_id"], "executable": common.binding(payloads["entry.elf"])}


def _monitor(data, context, payloads, status):
    need(context["role"] == "L" and context["stop_kind"] == "syscall_entry", "snapshot_monitor_stop")
    raw_regs = _hex(data["regs"], size=216)
    need(data["regs"] == context.get("stop_regs_hex"), "snapshot_monitor_register_stop_binding")
    regs = _registers(raw_regs)
    need(regs["number"] == 7 and regs["args"][1] == 2 and regs["args"][2] & U32 == U32
         and data["poll_address"] == regs["args"][0], "snapshot_monitor_poll_arguments")
    _mapping_at(parse_maps(_hex(data["maps"])), data["poll_address"], 16, writable=True)
    first_fd, first_events, first_revents, second_fd, second_events, second_revents = struct.unpack("<ihhihh", _hex(data["poll_array"], size=16))
    need(first_events == second_events == 1 and first_revents == second_revents == 0
         and first_fd != second_fd, "snapshot_monitor_poll_array")
    table = _fd_table(data["fds"], context, "L")
    need(table.get(first_fd, {}).get("kind") == "signalfd"
         and table.get(second_fd, {}).get("kind") == "eventfd", "snapshot_monitor_poll_objects")
    return {"signalfd": first_fd, "eventfd": second_fd,
            "lifecycle_eventfd_id": table[second_fd]["fdinfo"]["eventfd-id"],
            "poll_address": data["poll_address"], "poll_timeout": -1}


def _namespace(data, context, payloads, status):
    need(context["role"] in ("R", "T"), "snapshot_namespace_role")
    need(context["stop_kind"] == ("exec" if context["role"] == "T" else "syscall_entry"),
         "snapshot_namespace_terminal_stop")
    if context["role"] == "R":
        need(type(context.get("syscall_number")) is int and context["syscall_number"] == 61,
             "snapshot_namespace_reaper_stop")
    expected = context.get("namespace_expectations")
    need(type(expected) is dict and REQUIRED_NS <= set(expected) <= set(NS_TYPES),
         "snapshot_namespace_selection")
    directory = _directory(data["namespace_dirents"])
    need(all(row["type"] == (4 if row["name"] in (b".", b"..") else 10)
             for row in directory), "snapshot_namespace_directory_type")
    names = {row["name"] for row in directory} - {b".", b".."}
    need(names == {name.encode("ascii") for name in expected}, "snapshot_namespace_directory_roster")
    need(type(data["namespaces"]) is list and len(data["namespaces"]) == len(expected), "snapshot_namespace_roster")
    observed, observed_owners = {}, {}
    for row in data["namespaces"]:
        _keys(row, ("name", "link", "statx", "nstype_result", "owner_statx"), "snapshot_namespace_shape")
        name = row["name"]
        need(type(name) is str and name in expected and name not in observed, "snapshot_namespace_name")
        selection = expected[name]
        _keys(selection, ("identity", "owner_identity"), "snapshot_namespace_expected_shape")
        info = parse_statx(_hex(row["statx"], size=256))
        owner = parse_statx(_hex(row["owner_statx"], size=256))
        _expected_object(info, selection["identity"], "snapshot_namespace_handle")
        _expected_object(owner, selection["owner_identity"], "snapshot_namespace_owner")
        need(type(row["nstype_result"]) is int and row["nstype_result"] == NS_TYPES[name]
             and _hex(row["link"]) == (name.removesuffix("_for_children") + ":[%d]" % info["inode"]).encode("ascii"),
             "snapshot_namespace_type_link")
        observed[name] = object_identity(info)
        observed_owners[name] = object_identity(owner)
    uid_map, gid_map = parse_id_map(_hex(data["uid_map"])), parse_id_map(_hex(data["gid_map"]))
    selected_maps = []
    for key in ("uid_map", "gid_map"):
        selected = context.get(key)
        need(type(selected) in (tuple, list) and 1 <= len(selected) <= 340,
             "snapshot_selected_id_map")
        for row in selected:
            need(type(row) in (tuple, list) and len(row) == 3
                 and all(type(value) is int and 0 <= value <= U32 for value in row)
                 and row[2] > 0, "snapshot_selected_id_map")
        selected_maps.append(tuple(tuple(row) for row in selected))
    need(uid_map == selected_maps[0]
         and gid_map == selected_maps[1]
         and _hex(data["setgroups"]) == b"deny\n", "snapshot_namespace_maps")
    _keys(context.get("first_userns_identity"), ("dev_major", "dev_minor", "inode"), "snapshot_first_userns_identity")
    _keys(context.get("host_userns_identity"), ("dev_major", "dev_minor", "inode"), "snapshot_host_userns_identity")
    for key in ("first_userns_identity", "host_userns_identity"):
        for name, value in context[key].items():
            _uint(value, "snapshot_userns_identity_value", 1 if name == "inode" else 0)
    need(observed["user"] != context["first_userns_identity"] != context["host_userns_identity"]
         and observed["user"] != context["host_userns_identity"]
         and expected["user"]["owner_identity"] == context["first_userns_identity"],
         "snapshot_final_userns_relation")
    need(observed["pid"] == observed["pid_for_children"], "snapshot_pid_namespace_relation")
    return {"namespaces": observed, "namespace_owners": observed_owners,
            "first_userns_identity": dict(context["first_userns_identity"]),
            "host_userns_identity": dict(context["host_userns_identity"]),
            "uid_map": [list(row) for row in uid_map],
            "gid_map": [list(row) for row in gid_map], "setgroups": "deny"}


def _memory_rows(rows):
    need(type(rows) is list and 1 <= len(rows) <= 16, "snapshot_memory_roster")
    result, total = [], 0
    for row in rows:
        _keys(row, ("address", "hex"), "snapshot_memory_shape")
        address = _uint(row["address"], "snapshot_memory_address", 1)
        raw = _hex(row["hex"])
        need(address <= U64 - len(raw), "snapshot_memory_overflow")
        for old_address, old_raw in result:
            low, high = max(address, old_address), min(address + len(raw), old_address + len(old_raw))
            if low < high:
                need(raw[low - address:high - address] == old_raw[low - old_address:high - old_address],
                     "snapshot_memory_contradiction")
        result.append((address, raw))
        total += len(raw)
    need(total <= 1048576, "snapshot_memory_budget")
    return result


def _memory_at(rows, address, size):
    matches = [raw[address - base:address - base + size] for base, raw in rows
               if base <= address and address + size <= base + len(raw)]
    need(bool(matches) and all(item == matches[0] for item in matches), "snapshot_memory_missing")
    return matches[0]


def _filter(data, context, payloads, status):
    need(context["role"] in ("R", "T") and data["phase"] in ("entry", "return"), "snapshot_filter_role_phase")
    need(context["stop_kind"] == ("syscall_entry" if data["phase"] == "entry" else "syscall_exit")
         and data["regs"] == context.get("stop_regs_hex"), "snapshot_filter_stop")
    regs = _registers(_hex(data["regs"], size=216))
    syscall = _hex(data["syscall_info"])
    need(len(syscall) >= 24 and struct.unpack_from("<I", syscall, 4)[0] == 0xC000003E
         and struct.unpack_from("<QQ", syscall, 8) == (regs["ip"], regs["sp"]), "snapshot_filter_syscall_abi")
    memory, maps = _memory_rows(data["memory"]), parse_maps(_hex(data["maps"]))
    need(regs["number"] == 157 and regs["args"][:2] == (22, 2) and regs["args"][2] > 0
         and status["NoNewPrivs"] == 1, "snapshot_filter_arguments")
    header_address = regs["args"][2]
    header = _memory_at(memory, header_address, 16)
    length, pointer = struct.unpack("<H6xQ", header)
    need(length * 8 == len(payloads["containment.bpf"]) == 1160 and pointer > 0,
         "snapshot_filter_program_extent")
    program = _memory_at(memory, pointer, length * 8)
    need(program == payloads["containment.bpf"], "snapshot_filter_program_bytes")
    mapping = _mapping_at(maps, pointer, len(program))
    header_mapping = _mapping_at(maps, header_address, 16)
    witness = {"role": context["role"], "pid": context["pid"], "starttime": context["starttime"],
        "entry_stop_seq": context["stop_seq"], "header_address": header_address, "program_address": pointer,
        "header": header.hex(), "program": common.binding(program), "mapping": mapping,
        "header_mapping": header_mapping, "args": list(regs["args"]), "ip": regs["ip"], "sp": regs["sp"],
        "filter_count_before": status["Seccomp_filters"]}
    if data["phase"] == "entry":
        need(len(syscall) == 80 and syscall[0] == 1 and struct.unpack_from("<Q6Q", syscall, 24) == (regs["number"], *regs["args"])
             and status["Seccomp"] == 2 and status["Seccomp_filters"] >= 1, "snapshot_filter_syscall_entry")
        return {"phase": "entry", "submission": witness}
    need(len(syscall) == 33 and syscall[0] == 2 and struct.unpack_from("<qB", syscall, 24) == (0, 0)
         and regs["result"] == 0 and status["Seccomp"] == 2, "snapshot_filter_syscall_return")
    previous = context.get("filter_entry")
    _keys(previous, set(witness), "snapshot_filter_entry_witness")
    need(type(previous["entry_stop_seq"]) is int and previous["entry_stop_seq"] < context["stop_seq"]
         and type(previous["filter_count_before"]) is int
         and status["Seccomp_filters"] == previous["filter_count_before"] + 1,
         "snapshot_filter_state_transition")
    need(common.canonical({name: previous[name] for name in witness if name not in ("entry_stop_seq", "filter_count_before")})
         == common.canonical({name: value for name, value in witness.items() if name not in ("entry_stop_seq", "filter_count_before")}),
         "snapshot_filter_submission_continuity")
    return {"phase": "return", "entry_stop_seq": previous["entry_stop_seq"],
            "successful_selected_submission": True, "program": common.binding(program),
            "filter_count_after": status["Seccomp_filters"]}


_CHECKERS = {"terminal_task": _terminal, "helper_fds": _helper, "native_maps": _native_maps,
             "readonly_view": _readonly_view, "l_monitor": _monitor, "namespace_state": _namespace,
             "filter_submission": _filter}


def verify_snapshot(snapshot, context, payloads):
    """Reconstruct one raw group. This never accepts a complete native attempt.

    Additional context:
    - terminal_task: fd_expectations, credentials; lifecycle_eventfd_id and the
      consumed syscall_number (7 for L, 61 for R) for L/R. cmdline/environ are
      raw proc bytes; they do not read back a later libc-modified environment.
    - helper_fds: fd_expectations with the eight fixed roles.
    - native_maps: syscall_number=56, kernel_mapping_names selected by qualifier.
    - readonly_view: entry_source_identity from accepted helper-fd evidence.
    - l_monitor: fd_expectations, lifecycle_eventfd_id, stop_regs_hex.
    - namespace_state: namespace_expectations, first/host_userns_identity and
      uid_map/gid_map from checked transition/ownership observations; R also
      requires consumed syscall_number=61 at its reaper stop.
    - filter_submission: stop_regs_hex and, on return, prior filter_entry witness.
    """
    _keys(snapshot, ENVELOPE_KEYS, "snapshot_shape")
    need(type(context) is dict and isinstance(payloads, Mapping), "snapshot_inputs")
    kind = snapshot["kind"]
    need(type(kind) is str and kind in _CHECKERS, "snapshot_kind")
    _keys(snapshot["data"], SNAPSHOT_DATA_KEYS[kind], "snapshot_data_shape")
    need(len(common.canonical(snapshot)) <= CAPTURE_LIMIT, "snapshot_serialized_extent")
    status = _task_binding(snapshot, context)
    derived = _CHECKERS[kind](snapshot["data"], context, payloads, status)
    return {"kind": kind, "role": snapshot["role"], "pid": snapshot["pid"],
            "starttime": snapshot["starttime"], "stop_seq": snapshot["stop_seq"],
            "snapshot": common.binding(common.canonical(snapshot)), "relations": derived,
            "native_observation_accepted": False, "physical_execution_authenticated": False,
            "b2_complete": False, "metric_pass": None, "authority_effect": "none"}
