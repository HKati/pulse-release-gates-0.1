#!/usr/bin/env python3
"""Data-only binding for the selected bubblewrap capability-drop iteration.

The original ELF, source archive, recorded build metadata, header package and
fixed arguments are read as bytes.  No compiler, package tool, disassembler,
subject or native syscall is executed.  The ELF check is a reviewed finite byte
witness, not a general disassembler or a source/binary equivalence proof.

The buildinfo signature is preserved but not authenticated.  Its dependency
declaration does not establish that the compiler consumed the selected header.
The independently pinned ELF bounds the zero-requested-mask loop at 41 calls;
the fixed --cap-drop ALL argument selection supplies that selected source route.
Nothing here authenticates a runtime bitmap or authorizes native collection.
"""
from __future__ import annotations

import hashlib
import io
import json
import lzma
from pathlib import PurePosixPath
import re
import stat
import struct
import tarfile
from types import MappingProxyType
import zipfile


CAP_LAST_CAP = 40
CALLS_PER_PASS = 41
PASS_COUNT = 2
SELECTION_PATH = "docs/compute/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0.json"
_PREFIX = "preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/"
BUILDINFO_PATH = _PREFIX + "bubblewrap_0.12.0-1~deb13u1_amd64.buildinfo"
HEADER_PACKAGE_PATH = _PREFIX + "linux-libc-dev_6.12.94-1_all.deb"
HEADER_PATH = _PREFIX + "linux-capability.h"
SOURCE_ARCHIVE_PATH = "preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0.orig.tar.xz"
ORIGINAL_ARCHIVE_PATH = "preservation/required_gate_idempotence_exec_stop_v0/original_inputs_v0.zip"
SOURCE_MEMBER = "bubblewrap-0.12.0/bubblewrap.c"
PACKAGE_MEMBER = "origin/bubblewrap_0.12.0-1~deb13u1_amd64.deb"
HEADER_MEMBER = "usr/include/linux/capability.h"

_BINDINGS = MappingProxyType({
    BUILDINFO_PATH: (7988, "0253bcb9174aa8ad3531bf65c826b27ad45b5e2e4358cd7825df4eaae3e95a61"),
    HEADER_PACKAGE_PATH: (2847668, "6183985d8fa4b97d277e8b55b10ad247bd98bc23aa8b531c1f79f05bfbf50997"),
    HEADER_PATH: (13523, "52ba398e069d5d0188434361ceaf3915256a01df205d331d23ea3536cd464ccd"),
    SOURCE_ARCHIVE_PATH: (126452, "9760d007363e3abba7c747489910f9f82d9fca53ba3bd3282e396fa3c97a3314"),
    ORIGINAL_ARCHIVE_PATH: (24816167, "70b57f9a40cb375e267e215b3704be21c9f6d8987cadc13d92dfcc8db56d9c8a"),
})
EVIDENCE_BINDINGS = MappingProxyType({
    path: MappingProxyType({"size_bytes": value[0], "sha256": value[1]})
    for path, value in _BINDINGS.items()
})
_ELF_BINDING = (80248, "573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f")
_PACKAGE_BINDING = (56876, "70aca4fa8daeacb677ec00e8063eb586f08ae3d94b1f11e684370b5524c43431")
_SOURCE_BINDING = (113001, "3f17ee26057cae9d660801ca8d9ba84722f1bafdcd072d5151ee1c64eeeb15f4")
_ARGUMENT_BINDING = (454, "52757caea06d247ac1cf3433c06974bdecba7ecb069e8759f07a91465c882847")
_LOOP = (0x5680, 350, "f04e3d5810d0a9ffd41a47f9beb6418a206bd7b27fa5141615201fc71478e426")
_WRAPPER = (0x5E00, 19, "e7c5c4d7f75b60b9b8ebbcfefcd69af43b87c83c46afb86cef7bc54ed6b5b5af")
_SOURCE_LOOP = (24412, 1614, "e830eff5ca3d7ad883475ed1036ec3d52b3f3a13e9a29a491d285f9314c6a899")
_SOURCE_WRAPPER = (26027, 213, "1c369a9d69b46a1bb34a142a8e27002d39218f6dffd38de080ae225d737ec862")
_MAX_TAR_BYTES = 16 * 1024 * 1024
_MAX_TAR_MEMBERS = 4096


class CapabilitySelectionError(ValueError):
    def __init__(self, code):
        value = str(code)
        self.code = value if value.startswith("native_entry_capability_") else "native_entry_capability_" + value
        super().__init__(self.code)


def _need(condition, code):
    if not condition:
        raise CapabilitySelectionError(code)


def _binding(raw):
    _need(type(raw) is bytes, "bytes_type")
    return {"size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _selected(raw, binding, code):
    _need(type(raw) is bytes and len(raw) == binding[0], code + "_extent")
    _need(hashlib.sha256(raw).hexdigest() == binding[1], code + "_digest")
    return raw


def _span_document(span):
    address, size, digest = span
    return {"file_offset": address, "virtual_address": address,
            "size_bytes": size, "sha256": digest}


def selection_document():
    """Return a detached closed selection; caller edits cannot change validation."""
    return {
        "record_type": "required_gate_idempotence_containment_entry_capability_selection_v0",
        "baseline_commit": "311ef8f50521c49e094790298ea82c6e97c8bb05",
        "selection_scope": "exact_selected_elf_zero_requested_capability_iteration",
        "source": {"member": SOURCE_MEMBER, "size_bytes": _SOURCE_BINDING[0], "sha256": _SOURCE_BINDING[1],
            "loop": {"offset": _SOURCE_LOOP[0], "size_bytes": _SOURCE_LOOP[1], "sha256": _SOURCE_LOOP[2]},
            "wrapper": {"offset": _SOURCE_WRAPPER[0], "size_bytes": _SOURCE_WRAPPER[1], "sha256": _SOURCE_WRAPPER[2]}},
        "evidence": [{"path": path, "size_bytes": data[0], "sha256": data[1]}
                     for path, data in sorted(_BINDINGS.items())],
        "buildinfo": {"path": BUILDINFO_PATH, "source": "bubblewrap", "version": "0.12.0-1~deb13u1",
            "architecture": "amd64", "declared_header_dependency": {"package": "linux-libc-dev", "version": "6.12.94-1"},
            "declared_libcap_dependency": {"package": "libcap-dev", "version": "1:2.75-10+deb13u1+b1"}},
        "bubblewrap_package": {"archive_member": PACKAGE_MEMBER, "size_bytes": _PACKAGE_BINDING[0],
            "sha256": _PACKAGE_BINDING[1], "elf_member": "usr/bin/bwrap"},
        "header": {"package_path": HEADER_PACKAGE_PATH, "member": HEADER_MEMBER, "path": HEADER_PATH,
            "cap_last_cap_alias": "CAP_CHECKPOINT_RESTORE", "cap_last_cap": CAP_LAST_CAP},
        "binary": {"size_bytes": _ELF_BINDING[0], "sha256": _ELF_BINDING[1], "machine": "ELF64-x86-64",
            "loop": _span_document(_LOOP), "wrapper": _span_document(_WRAPPER),
            "executable_load": {"file_offset": 0x3000, "virtual_address": 0x3000, "file_bytes": 0x9B51, "flags": 5},
            "prctl_plt_address": 0x3460, "prctl_got_address": 0x13E50,
            "requested_caps_address": 0x14130,
            "first_userns_call_address": 0x4D27, "second_userns_call_address": 0x4FAC},
        "arguments": {"size_bytes": _ARGUMENT_BINDING[0], "sha256": _ARGUMENT_BINDING[1],
            "required_option_pair": ["--cap-drop", "ALL"], "cap_add_allowed": False,
            "selected_requested_capability_words": [0, 0]},
        "iteration": {"first": 0, "last_inclusive": CAP_LAST_CAP, "calls_per_pass": CALLS_PER_PASS,
            "pass_count": PASS_COUNT, "prctl_option": 24, "allowed_raw_results": [0, -1, -22]},
        "retrieval_urls": {
            "buildinfo": "https://buildinfos.debian.net/buildinfo-pool/b/bubblewrap/bubblewrap_0.12.0-1~deb13u1_amd64.buildinfo",
            "header_package": "https://snapshot.debian.org/file/3ce41db3e9e4c73adc415c26ce4325b66f67586d"},
        "signature_verified": False, "authenticated_build_dependency_closure": False,
        "compiler_header_consumption_verified": False, "source_binary_equivalence_verified": False,
        "native_execution_observed": False, "runtime_requested_capabilities_observed": False,
        "authority_effect": "none",
    }


def _pairs(rows):
    result = {}
    for key, value in rows:
        _need(key not in result, "duplicate_json_key")
        result[key] = value
    return result


def _json(raw):
    _need(type(raw) is bytes and 0 < len(raw) <= 32768, "selection_extent")
    try:
        result = json.loads(raw.decode("ascii"), object_pairs_hook=_pairs,
                            parse_float=lambda _: (_ for _ in ()).throw(CapabilitySelectionError("json_number")),
                            parse_constant=lambda _: (_ for _ in ()).throw(CapabilitySelectionError("json_number")))
    except CapabilitySelectionError:
        raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise CapabilitySelectionError("selection_json") from exc
    _need(type(result) is dict, "selection_shape")
    expected = selection_document()
    # Canonical serialization makes bool/int substitutions distinguishable.
    _need(json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True) ==
          json.dumps(expected, sort_keys=True, separators=(",", ":"), ensure_ascii=True),
          "selection_changed")
    return result


def _name(value, *, root=False):
    _need(type(value) is str and 0 < len(value) <= 4096 and "\x00" not in value
          and "\\" not in value and not value.startswith("/"), "archive_name")
    if value.startswith("./"):
        value = value[2:]
    value = value.rstrip("/")
    if root and value in ("", "."):
        return "."
    parts = value.split("/")
    _need(all(part not in ("", ".", "..") for part in parts), "archive_name")
    return str(PurePosixPath(value))


def _xz(raw):
    _need(type(raw) is bytes and 0 < len(raw) <= 4 * 1024 * 1024, "xz_input_extent")
    try:
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 * 1024 * 1024)
        decoded = decoder.decompress(raw, max_length=_MAX_TAR_BYTES + 1)
    except (lzma.LZMAError, EOFError) as exc:
        raise CapabilitySelectionError("xz_decode") from exc
    _need(len(decoded) <= _MAX_TAR_BYTES and decoder.eof and not decoder.unused_data,
          "xz_decoded_extent_or_tail")
    return decoded


def _tar_member(compressed, selected_name, expected):
    raw = _xz(compressed)
    found = None
    names = set()
    selected_parts = selected_name.split("/")
    ancestors = {"/".join(selected_parts[:i]) for i in range(1, len(selected_parts))}
    try:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
            for index, info in enumerate(archive):
                _need(index < _MAX_TAR_MEMBERS, "tar_member_count")
                name = _name(info.name, root=True)
                _need(name not in names, "tar_duplicate_member")
                names.add(name)
                _need(type(info.size) is int and 0 <= info.size <= _MAX_TAR_BYTES,
                      "tar_member_extent")
                # The Debian header carrier has unrelated architecture links.
                # They are never followed; selected files and their ancestors
                # must have ordinary file/directory types.
                if name in ancestors or name == ".":
                    _need(info.isdir(), "tar_selected_ancestor_type")
                if name == selected_name:
                    _need(info.isfile() and not info.issym() and not info.islnk()
                          and info.size == expected[0], "tar_selected_type_or_extent")
                    stream = archive.extractfile(info)
                    _need(stream is not None, "tar_selected_missing")
                    found = stream.read(expected[0] + 1)
                    _need(len(found) == expected[0] and stream.read(1) == b"", "tar_selected_read")
    except CapabilitySelectionError:
        raise
    except (tarfile.TarError, OSError, EOFError, ValueError, UnicodeError) as exc:
        raise CapabilitySelectionError("tar_decode") from exc
    _need(found is not None, "tar_selected_missing")
    return _selected(found, expected, "tar_selected")


def _ar(raw):
    _need(type(raw) is bytes and 8 <= len(raw) <= 4 * 1024 * 1024
          and raw[:8] == b"!<arch>\n", "ar_header")
    result, offset = {}, 8
    while offset < len(raw):
        _need(len(result) < 8 and offset + 60 <= len(raw), "ar_extent")
        header = raw[offset:offset + 60]
        _need(header[58:] == b"`\n", "ar_member_header")
        try:
            name = header[:16].decode("ascii").rstrip().rstrip("/")
            size_text = header[48:58].decode("ascii").strip()
        except UnicodeError as exc:
            raise CapabilitySelectionError("ar_text") from exc
        _need(re.fullmatch(r"[0-9]+", size_text) is not None, "ar_size")
        size = int(size_text)
        _need(name in ("debian-binary", "control.tar.xz", "data.tar.xz") and name not in result,
              "ar_member_roster")
        start, end = offset + 60, offset + 60 + size
        _need(end <= len(raw) and (size % 2 == 0 or end < len(raw) and raw[end:end + 1] == b"\n"),
              "ar_member_extent")
        result[name] = raw[start:end]
        offset = end + size % 2
    _need(offset == len(raw) and set(result) == {"debian-binary", "control.tar.xz", "data.tar.xz"}
          and result["debian-binary"] == b"2.0\n", "ar_roster_or_version")
    return result


def _fields(raw):
    _need(type(raw) is bytes and 0 < len(raw) <= 65536, "fields_extent")
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise CapabilitySelectionError("fields_encoding") from exc
    _need("\x00" not in text and "\r" not in text, "fields_characters")
    fields, key = {}, None
    for line in text.splitlines():
        if line.startswith((" ", "\t")):
            _need(key is not None, "field_continuation")
            fields[key] += "\n" + line[1:]
            continue
        _need(":" in line, "field_shape")
        key, value = line.split(":", 1)
        _need(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", key) is not None and key not in fields,
              "duplicate_or_invalid_field")
        fields[key] = value.lstrip(" ")
    return fields


def _buildinfo(raw):
    prefix = b"-----BEGIN PGP SIGNED MESSAGE-----\nHash: SHA512\n\n"
    marker = b"\n-----BEGIN PGP SIGNATURE-----\n"
    _need(raw.startswith(prefix) and raw.count(marker) == 1
          and raw.endswith(b"-----END PGP SIGNATURE-----\n"), "buildinfo_framing")
    body = raw[len(prefix):raw.index(marker)]
    body = b"\n".join(line[2:] if line.startswith(b"- ") else line for line in body.split(b"\n"))
    fields = _fields(body)
    _need(fields.get("Format") == "1.0" and fields.get("Source") == "bubblewrap"
          and fields.get("Version") == "0.12.0-1~deb13u1"
          and fields.get("Architecture") == fields.get("Build-Architecture") == "amd64"
          and fields.get("Build-Origin") == "Debian", "buildinfo_subject")
    checksums = {}
    for line in fields.get("Checksums-Sha256", "").splitlines():
        if not line:
            continue
        parts = line.split()
        _need(len(parts) == 3 and re.fullmatch(r"[0-9a-f]{64}", parts[0]) is not None
              and re.fullmatch(r"[0-9]+", parts[1]) is not None and parts[2] not in checksums,
              "buildinfo_checksum_rows")
        checksums[parts[2]] = (int(parts[1]), parts[0])
    _need(checksums.get("bubblewrap_0.12.0-1~deb13u1_amd64.deb") == _PACKAGE_BINDING,
          "buildinfo_package_join")
    dependencies = {}
    for item in fields.get("Installed-Build-Depends", "").split(","):
        match = re.fullmatch(r"\s*([a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?) \(= ([^\s()]+)\)\s*", item)
        _need(match is not None and match[1] not in dependencies, "buildinfo_dependency_rows")
        dependencies[match[1]] = match[2]
    _need(dependencies.get("linux-libc-dev") == "6.12.94-1"
          and dependencies.get("libcap-dev") == "1:2.75-10+deb13u1+b1", "buildinfo_header_dependency")
    return fields


def _zip_selected(raw):
    selected = {PACKAGE_MEMBER: _PACKAGE_BINDING, "native/bwrap": _ELF_BINDING}
    result, names = {}, set()
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            _need(len(infos) <= 128 and sum(info.file_size for info in infos) <= 80 * 1024 * 1024,
                  "zip_extent")
            for info in infos:
                name = _name(info.filename)
                _need(name not in names, "zip_duplicate_member")
                names.add(name)
                if name not in selected:
                    continue
                expected = selected[name]
                mode = stat.S_IFMT(info.external_attr >> 16)
                _need(not info.is_dir() and mode in (0, stat.S_IFREG)
                      and not info.flag_bits & 1 and info.file_size == expected[0], "zip_selected_type_or_extent")
                with archive.open(info) as member:
                    result[name] = member.read(expected[0] + 1)
                    _need(member.read(1) == b"", "zip_selected_read")
                _selected(result[name], expected, "zip_selected")
    except CapabilitySelectionError:
        raise
    except (zipfile.BadZipFile, OSError, EOFError, RuntimeError, ValueError, NotImplementedError) as exc:
        raise CapabilitySelectionError("zip_decode") from exc
    _need(set(result) == set(selected), "zip_selected_roster")
    return result


def _elf_tables(raw):
    _need(raw[:16] == b"\x7fELF\x02\x01\x01" + b"\0" * 9, "elf_ident")
    header = struct.unpack_from("<HHIQQQIHHHHHH", raw, 16)
    kind, machine, version, _entry, phoff, shoff, flags, ehsize, phsize, phnum, shsize, shnum, shstr = header
    _need((kind, machine, version, flags, ehsize, phsize, shsize) == (3, 62, 1, 0, 64, 56, 64)
          and 0 < phnum <= 64 and 0 < shnum <= 128 and shstr < shnum
          and phoff >= 64 and phoff + phnum * phsize <= len(raw)
          and shoff >= 64 and shoff + shnum * shsize <= len(raw), "elf_header")
    programs = [struct.unpack_from("<IIQQQQQQ", raw, phoff + i * phsize) for i in range(phnum)]
    for kind, _flags, offset, _va, _pa, filesz, memsz, _align in programs:
        _need(offset + filesz <= len(raw) and (kind != 1 or filesz <= memsz), "elf_program_extent")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, shoff + i * shsize) for i in range(shnum)]
    for item in sections:
        _need(item[1] == 8 or item[4] + item[5] <= len(raw), "elf_section_extent")
    names_header = sections[shstr]
    _need(names_header[1] == 3, "elf_section_names")
    names = raw[names_header[4]:names_header[4] + names_header[5]]
    named = {}
    for index, item in enumerate(sections):
        offset = item[0]
        _need(offset < len(names), "elf_section_name_offset")
        end = names.find(b"\0", offset)
        _need(end >= offset, "elf_section_name_end")
        name = names[offset:end]
        _need(name not in named, "elf_duplicate_section")
        named[name] = (index, item)
    return programs, sections, named


def _executable_span(raw, programs, span):
    address, size, digest = span
    matches = [p for p in programs if p[0] == 1 and p[3] <= address
               and address + size <= p[3] + p[5]]
    _need(len(matches) == 1, "elf_span_load")
    p = matches[0]
    offset = p[2] + address - p[3]
    _need(p[1] == 5 and (p[2], p[3], p[5]) == (0x3000, 0x3000, 0x9B51)
          and offset == address, "elf_span_mapping")
    _selected(raw[offset:offset + size], (size, digest), "elf_span")
    return _span_document(span)


def _rel32(raw, address, opcode):
    _need(raw[address:address + 1] == bytes((opcode,)), "elf_branch_opcode")
    return address + 5 + struct.unpack_from("<i", raw, address + 1)[0]


def _prctl_relocation(raw, sections, named):
    _need(all(name in named for name in (b".dynsym", b".dynstr", b".rela.plt")), "elf_dynamic_sections")
    sym_index, sym = named[b".dynsym"]
    str_index, strings = named[b".dynstr"]
    _rel_index, relocations = named[b".rela.plt"]
    _need(sym[1] == 11 and sym[6] == str_index and sym[9] == 24 and sym[5] % 24 == 0
          and strings[1] == 3 and relocations[1] == 4 and relocations[6] == sym_index
          and relocations[9] == 24 and relocations[5] % 24 == 0, "elf_dynamic_shape")
    strraw = raw[strings[4]:strings[4] + strings[5]]
    targets = []
    for i in range(relocations[5] // 24):
        offset, info, addend = struct.unpack_from("<QQq", raw, relocations[4] + i * 24)
        if offset != 0x13E50:
            continue
        index, kind = info >> 32, info & 0xFFFFFFFF
        _need(kind == 7 and addend == 0 and index < sym[5] // 24, "elf_prctl_relocation")
        name, stinfo, other, section, value, size = struct.unpack_from("<IBBHQQ", raw, sym[4] + index * 24)
        _need(name < len(strraw), "elf_prctl_name")
        end = strraw.find(b"\0", name)
        _need(end >= name and strraw[name:end] == b"prctl" and
              (stinfo, other, section, value, size) == (0x12, 0, 0, 0, 0), "elf_prctl_symbol")
        targets.append(index)
    _need(len(targets) == 1 and raw[0x3460:0x3462] == b"\xff\x25"
          and 0x3466 + struct.unpack_from("<i", raw, 0x3462)[0] == 0x13E50, "elf_prctl_plt")


def verify_binary(bwrap_elf):
    """Verify fixed ELF code; the loop count is conditional on a zero bitmap."""
    raw = _selected(bwrap_elf, _ELF_BINDING, "elf")
    programs, sections, named = _elf_tables(raw)
    loop = _executable_span(raw, programs, _LOOP)
    wrapper = _executable_span(raw, programs, _WRAPPER)
    _prctl_relocation(raw, sections, named)
    _need(raw[0x568F:0x5691] == b"\x31\xdb" and raw[0x56F2:0x56F6] == b"\x48\x83\xc3\x01"
          and raw[0x56F6:0x56F9] == b"\x48\x83\xfb" and raw[0x56F9] == CALLS_PER_PASS
          and raw[0x56FA] == 0x75 and 0x56FC + struct.unpack_from("<b", raw, 0x56FB)[0] == 0x56A0,
          "elf_iteration")
    _need(raw[0x56DF:0x56E4] == b"\xbf\x18\x00\x00\x00"
          and _rel32(raw, 0x56E4, 0xE8) == 0x3460
          and raw[0x57A7:0x57AA] == b"\x83\xf8\x16"
          and raw[0x57B0:0x57B3] == b"\x83\xf8\x01", "elf_prctl_drop")
    _need(raw[0x5E00:0x5E07] == b"\x31\xd2\xbe\x01\x00\x00\x00"
          and raw[0x5E07:0x5E0A] == b"\x48\x8d\x3d"
          and 0x5E0E + struct.unpack_from("<i", raw, 0x5E0A)[0] == 0x14130
          and _rel32(raw, 0x5E0E, 0xE9) == 0x5680
          and _rel32(raw, 0x4D27, 0xE8) == 0x5E00
          and _rel32(raw, 0x4FAC, 0xE8) == 0x5E00, "elf_wrapper_and_calls")
    globals_ = [p for p in programs if p[0] == 1 and p[1] == 6 and
                p[3] + p[5] <= 0x14130 and 0x14138 <= p[3] + p[6]]
    _need(len(globals_) == 1, "elf_requested_caps_bss")
    return {"binary": _binding(raw), "loop": loop, "wrapper": wrapper,
            "cap_last_cap": raw[0x56F9] - 1,
            "calls_per_pass_if_requested_words_zero": raw[0x56F9],
            "prctl_option": 24, "allowed_drop_results": [0, -1, -22]}


def verify_arguments(arguments_raw):
    """Bind the complete selected argv and its explicit clear-all source route."""
    raw = _selected(arguments_raw, _ARGUMENT_BINDING, "arguments")
    _need(raw.endswith(b"\0") and b"\0\0" not in raw, "arguments_framing")
    values = raw[:-1].split(b"\0")
    _need(values.count(b"--") == 1, "arguments_separator")
    options = values[:values.index(b"--")]
    _need(options.count(b"--cap-drop") == 1 and b"--cap-add" not in options
          and options[options.index(b"--cap-drop") + 1:options.index(b"--cap-drop") + 2] == [b"ALL"]
          and options.count(b"--unshare-user") == 1 and options.count(b"--disable-userns") == 1,
          "arguments_capability_route")
    return {"arguments": _binding(raw), "requested_capability_words": [0, 0],
            "calls_per_pass": CALLS_PER_PASS, "pass_count": PASS_COUNT}


def _header_bound(raw):
    try:
        text = raw.decode("ascii")
    except UnicodeError as exc:
        raise CapabilitySelectionError("header_encoding") from exc
    wanted = {}
    for name in ("CAP_LAST_CAP", "CAP_CHECKPOINT_RESTORE"):
        values = re.findall(r"^\s*#define\s+" + name + r"\s+([^\r\n]+)$", text, re.MULTILINE)
        _need(len(values) == 1, "header_definitions")
        wanted[name] = values[0].strip()
    _need(wanted["CAP_LAST_CAP"] == "CAP_CHECKPOINT_RESTORE"
          and re.fullmatch(r"[0-9]+", wanted["CAP_CHECKPOINT_RESTORE"]) is not None,
          "header_alias")
    value = int(wanted["CAP_CHECKPOINT_RESTORE"])
    _need(value == CAP_LAST_CAP and value + 1 == CALLS_PER_PASS, "header_bound")
    return value


def verify_selection(*, bwrap_elf, arguments_raw, selection_raw, evidence):
    """Reconstruct all joins from exact caller-supplied bytes, without I/O."""
    _json(selection_raw)
    _need(type(evidence) is dict and set(evidence) == set(_BINDINGS), "evidence_roster")
    for path, selected in _BINDINGS.items():
        _selected(evidence[path], selected, "evidence")
    binary = verify_binary(bwrap_elf)
    arguments = verify_arguments(arguments_raw)
    buildinfo = evidence[BUILDINFO_PATH]
    _buildinfo(buildinfo)
    header_package = _ar(evidence[HEADER_PACKAGE_PATH])
    # Exact expected control members prevent loose package-name/version joins.
    control = _tar_member(header_package["control.tar.xz"], "control",
        (514, "85d25ff0ddf489c4ebdf12cbb24835d10aa9b69c05a5c98c86d2a00a4acca263"))
    header_fields = _fields(control)
    _need(header_fields.get("Package") == "linux-libc-dev" and header_fields.get("Source") == "linux"
          and header_fields.get("Version") == "6.12.94-1" and header_fields.get("Architecture") == "all",
          "header_package_identity")
    header = _tar_member(header_package["data.tar.xz"], HEADER_MEMBER, _BINDINGS[HEADER_PATH])
    _need(header == evidence[HEADER_PATH], "header_package_member_join")
    cap_last = _header_bound(header)
    selected_zip = _zip_selected(evidence[ORIGINAL_ARCHIVE_PATH])
    _need(selected_zip["native/bwrap"] == bwrap_elf, "selected_payload_join")
    original_package = selected_zip[PACKAGE_MEMBER]
    bwrap_package = _ar(original_package)
    package_elf = _tar_member(bwrap_package["data.tar.xz"], "usr/bin/bwrap", _ELF_BINDING)
    _need(package_elf == bwrap_elf, "package_elf_join")
    package_control = _tar_member(bwrap_package["control.tar.xz"], "control",
        (871, "3cd7c08c9b8816d7cc49a8cc1b944017281f0a20edf64bcd856965ea2132195f"))
    package_fields = _fields(package_control)
    _need(package_fields.get("Package") == "bubblewrap" and package_fields.get("Version") == "0.12.0-1~deb13u1"
          and package_fields.get("Architecture") == "amd64", "bubblewrap_package_identity")
    source = _tar_member(evidence[SOURCE_ARCHIVE_PATH], SOURCE_MEMBER, _SOURCE_BINDING)
    for span in (_SOURCE_LOOP, _SOURCE_WRAPPER):
        offset, size, digest = span
        _selected(source[offset:offset + size], (size, digest), "source_span")
    _need(cap_last == binary["cap_last_cap"] and cap_last + 1 == arguments["calls_per_pass"]
          == binary["calls_per_pass_if_requested_words_zero"], "header_binary_argument_bound")
    return {"record_type": "required_gate_idempotence_containment_entry_capability_verification_v0",
            "selection": _binding(selection_raw), "binary": binary, **arguments,
            "buildinfo": _binding(buildinfo), "header_package": _binding(evidence[HEADER_PACKAGE_PATH]),
            "header": _binding(header), "bubblewrap_package": _binding(original_package), "source": _binding(source),
            "selected_capability_iteration_bound": True,
            "build_record_package_matches": True, "build_record_header_dependency_matches": True,
            "header_package_member_matches": True,
            "signature_verified": False, "authenticated_build_dependency_closure": False,
            "compiler_header_consumption_verified": False,
            "source_binary_equivalence_verified": False, "native_execution_observed": False,
            "runtime_requested_capabilities_observed": False, "authority_effect": "none"}
