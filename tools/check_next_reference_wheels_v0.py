#!/usr/bin/env python3
"""Read selected wheel metadata without extracting, installing or importing it.

This is target-specific metadata analysis, not a whole-wheel digest check or a
native pip resolution.  The caller must independently bind ``rows`` to the
reviewed selection and verify each complete wheel's SHA256 before relying on
this report.  PEP 440/508 parsing uses the host pip's vendored packaging only;
the selected packaging wheel is never placed on sys.path.
"""

from collections import Counter
from email import policy
from email.parser import BytesParser
import hashlib
import os
from pathlib import Path
import re
import stat
import struct
from urllib.parse import unquote, urlsplit
import zipfile

from pip._vendor.packaging.markers import Variable
from pip._vendor.packaging.requirements import InvalidRequirement, Requirement
from pip._vendor.packaging.specifiers import InvalidSpecifier, SpecifierSet
from pip._vendor.packaging.tags import compatible_tags, cpython_tags, parse_tag
from pip._vendor.packaging.utils import canonicalize_name, parse_wheel_filename
from pip._vendor.packaging.version import InvalidVersion, Version


ROOTS = {"jsonschema": "4.25.1", "rfc8785": "0.1.4", "torch": "2.8.0+cpu",
         "transformers": "4.57.6"}
DISTRIBUTIONS = frozenset((
    "attrs", "certifi", "charset-normalizer", "filelock", "fsspec", "hf-xet",
    "huggingface-hub", "idna", "jinja2", "jsonschema", "jsonschema-specifications",
    "markupsafe", "mpmath", "networkx", "numpy", "packaging", "pyyaml",
    "referencing", "regex", "requests", "rfc8785", "rpds-py", "safetensors",
    "sympy", "tokenizers", "torch", "tqdm", "transformers", "typing-extensions",
    "urllib3",
))
TARGET = {
    "extra": "", "implementation_name": "cpython", "implementation_version": "3.11.16",
    "os_name": "posix", "platform_machine": "x86_64",
    "platform_python_implementation": "CPython", "platform_system": "Linux",
    "python_full_version": "3.11.16", "python_version": "3.11", "sys_platform": "linux",
}
# Only platforms occurring in the selected CPU wheel set; independent of this host.
PLATFORMS = ("manylinux_2_28_x86_64", "manylinux_2_27_x86_64",
             "manylinux_2_17_x86_64", "manylinux2014_x86_64")
TARGET_TAGS = frozenset(cpython_tags((3, 11), ["cp311"], PLATFORMS)) | frozenset(
    compatible_tags((3, 11), "cp311", PLATFORMS))
ROW_FIELDS = {"filename", "distribution", "version", "size_bytes", "sha256", "url"}
SOURCE_HOSTS = {"files.pythonhosted.org", "download.pytorch.org", "download-r2.pytorch.org"}
MAX_WHEEL_BYTES = 256 * 1024 * 1024
MAX_METADATA_BYTES = 512 * 1024
MAX_WHEEL_METADATA_BYTES = 64 * 1024
MAX_CENTRAL_DIRECTORY_BYTES = 8 * 1024 * 1024
MAX_ZIP_ENTRIES = 20000
GPU_DISTRIBUTIONS = {"triton", "pytorch-triton", "torchvision", "torchaudio", "bitsandbytes",
                     "xformers", "flash-attn", "cupy"}


class WheelError(ValueError):
    """A rejected wheel or dependency graph; ``code`` is a stable diagnostic."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _require(condition, code):
    if not condition:
        raise WheelError(code)


def _gpu(name):
    return name in GPU_DISTRIBUTIONS or name.startswith(("nvidia-", "cuda-", "cupy-"))


def _no_symlink_path(path):
    result = Path(path).absolute()
    _require(".." not in result.parts, "wheel_parent_path")
    for component in (result, *result.parents):
        _require(not component.is_symlink(), "wheel_symlink_path")
    return result


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns, info.st_nlink)


def _validate_rows(rows):
    _require(type(rows) is list and len(rows) == 30, "wheel_selection_count")
    selected, filenames = {}, set()
    for row in rows:
        _require(type(row) is dict and set(row) == ROW_FIELDS, "wheel_row_fields")
        _require(all(type(row[key]) is str for key in ROW_FIELDS - {"size_bytes"}),
                 "wheel_row_types")
        name, filename = row["distribution"], row["filename"]
        _require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) is not None,
                 "wheel_distribution")
        _require(not _gpu(name), "wheel_gpu_dependency")
        _require(name not in selected and filename not in filenames, "wheel_duplicate_selection")
        _require(re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", filename) is not None,
                 "wheel_filename")
        _require(type(row["size_bytes"]) is int and 0 < row["size_bytes"] <= MAX_WHEEL_BYTES,
                 "wheel_size_limit")
        _require(re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) is not None, "wheel_sha256_format")
        try:
            parsed_name, parsed_version, build, tags = parse_wheel_filename(filename)
            row_version = Version(row["version"])
            url = urlsplit(row["url"])
        except (ValueError, InvalidVersion) as exc:
            raise WheelError("wheel_selection_format") from exc
        _require(parsed_name == name and str(parsed_version) == row["version"] == str(row_version)
                 and not build, "wheel_filename_identity")
        _require(bool(tags & TARGET_TAGS), "wheel_target_tag")
        _require(url.scheme == "https" and url.hostname in SOURCE_HOSTS and
                 not url.username and not url.password and url.port is None and
                 not url.query and not url.fragment and
                 unquote(url.path.rsplit("/", 1)[-1]) == filename, "wheel_source_url")
        selected[name] = {"row": row, "filename_tags": tags}
        filenames.add(filename)
    _require(set(selected) == DISTRIBUTIONS, "wheel_distribution_roster")
    _require(all(selected[name]["row"]["version"] == version for name, version in ROOTS.items()),
             "wheel_root_version")
    return selected, filenames


def _bounded_zip_directory(stream, file_size):
    """Bound the central directory before ZipFile allocates or parses it.

    The selected wheels are ordinary, single-volume ZIPs. ZIP64 is unnecessary
    for this <256 MiB/20,000-member policy and is rejected rather than expanded.
    """
    tail_size = min(file_size, 65535 + 22)
    stream.seek(file_size - tail_size)
    tail = stream.read(tail_size)
    position = tail.rfind(b"PK\x05\x06")
    _require(position >= 0 and len(tail) - position >= 22, "wheel_zip_end_record")
    values = struct.unpack_from("<4s4H2LH", tail, position)
    _, disk, directory_disk, disk_count, count, size, offset, comment_size = values
    _require(disk == directory_disk == 0 and disk_count == count and
             0 < count <= MAX_ZIP_ENTRIES and count != 65535,
             "wheel_zip_directory_count")
    _require(size <= MAX_CENTRAL_DIRECTORY_BYTES and offset + size ==
             file_size - tail_size + position and position + 22 + comment_size == len(tail),
             "wheel_zip_directory_size")
    stream.seek(0)
    return count


def _validate_zip_members(infos):
    names = set()
    for entry in infos:
        name = entry.filename
        _require(name == entry.orig_filename and len(name) <= 1024 and
                 not any(ord(character) < 32 for character in name) and
                 "\\" not in name and ":" not in name and not name.startswith("/"),
                 "wheel_zip_member_path")
        parts = name.rstrip("/").split("/")
        _require(all(part not in ("", ".", "..") for part in parts) and
                 (not name.endswith("/") or not name.endswith("//")), "wheel_zip_member_path")
        _require(name not in names, "wheel_zip_duplicate_member")
        names.add(name)
        kind = stat.S_IFMT(entry.external_attr >> 16)
        _require(kind in (0, stat.S_IFREG, stat.S_IFDIR) and
                 (kind != stat.S_IFDIR or entry.is_dir()) and
                 (kind != stat.S_IFREG or not entry.is_dir()), "wheel_zip_member_type")
        _require(not entry.flag_bits & 1 and entry.compress_type in
                 (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED), "wheel_zip_encoding")
        _require(entry.file_size >= 0 and entry.compress_size >= 0, "wheel_zip_member_size")
    # A directory and a file cannot occupy the same logical member path.
    _require(len({name.rstrip("/") for name in names}) == len(names),
             "wheel_zip_duplicate_member")
    return names


def _read_member(archive, member, maximum):
    entry = archive.getinfo(member)
    _require(0 < entry.file_size <= maximum and entry.compress_size <= maximum,
             "wheel_metadata_size")
    with archive.open(entry) as stream:
        raw = stream.read(maximum + 1)
    _require(len(raw) == entry.file_size and len(raw) <= maximum, "wheel_metadata_size")
    return raw


def _message(raw):
    try:
        raw.decode("utf-8", "strict")
        message = BytesParser(policy=policy.default).parsebytes(raw)
    except (ValueError, UnicodeError) as exc:
        raise WheelError("wheel_metadata_encoding") from exc
    _require(not message.defects, "wheel_metadata_headers")
    _require(all(not value.defects for _name, value in message.items()), "wheel_metadata_headers")
    return message


def _single(message, field, optional=False):
    values = message.get_all(field, [])
    _require(len(values) == 1 or (optional and not values), "wheel_metadata_header_count")
    return str(values[0]).strip() if values else None


def _marker_variables(node):
    if isinstance(node, Variable):
        return {node.value}
    if isinstance(node, (tuple, list)):
        result = set()
        for child in node:
            result.update(_marker_variables(child))
        return result
    return set()


def _inspect_one(directory, row, filename_tags):
    path = _no_symlink_path(directory / row["filename"])
    before = path.stat()
    _require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "wheel_regular_single_link")
    _require(before.st_size == row["size_bytes"], "wheel_file_size")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        _require(_identity(os.fstat(stream.fileno())) == _identity(before), "wheel_file_replaced")
        entry_count = _bounded_zip_directory(stream, before.st_size)
        with zipfile.ZipFile(stream) as archive:
            infos = archive.infolist()
            _require(len(infos) == entry_count, "wheel_zip_directory_count")
            names = _validate_zip_members(infos)
            info_prefix = "-".join(row["filename"].split("-")[:2]) + ".dist-info/"
            metadata_member, wheel_member = info_prefix + "METADATA", info_prefix + "WHEEL"
            _require({name for name in names if name.endswith(".dist-info/METADATA")} ==
                     {metadata_member} and
                     {name for name in names if name.endswith(".dist-info/WHEEL")} ==
                     {wheel_member}, "wheel_dist_info_identity")
            metadata_raw = _read_member(archive, metadata_member, MAX_METADATA_BYTES)
            wheel_raw = _read_member(archive, wheel_member, MAX_WHEEL_METADATA_BYTES)
        after = os.fstat(stream.fileno())
    _no_symlink_path(path)
    _require(_identity(before) == _identity(after) == _identity(path.stat()), "wheel_file_changed")
    metadata, wheel = _message(metadata_raw), _message(wheel_raw)
    _require(_single(metadata, "Metadata-Version") in {"1.0", "1.1", "1.2", "2.1", "2.2", "2.3", "2.4", "2.5"},
             "wheel_metadata_version")
    _require(canonicalize_name(_single(metadata, "Name")) == row["distribution"] and
             _single(metadata, "Version") == row["version"], "wheel_metadata_identity")
    _require(_single(wheel, "Wheel-Version") == "1.0", "wheel_format_version")
    pure = _single(wheel, "Root-Is-Purelib")
    _require(pure in ("true", "false") and
             (pure == "true") == all(tag.abi == "none" and tag.platform == "any"
                                      for tag in filename_tags), "wheel_purelib")
    raw_tags = [str(value) for value in wheel.get_all("Tag", [])]
    _require(raw_tags and len(raw_tags) == len(set(raw_tags)), "wheel_tag_headers")
    parsed_tags = set()
    try:
        for raw_tag in raw_tags:
            parsed_tags.update(parse_tag(raw_tag))
    except (ValueError, TypeError) as exc:
        raise WheelError("wheel_tag_headers") from exc
    _require(parsed_tags == filename_tags, "wheel_tag_identity")
    requires_python = _single(metadata, "Requires-Python", optional=True)
    try:
        _require(requires_python is None or
                 SpecifierSet(requires_python).contains(TARGET["python_full_version"], prereleases=True),
                 "wheel_requires_python")
    except InvalidSpecifier as exc:
        raise WheelError("wheel_requires_python") from exc
    requirements = []
    for value in metadata.get_all("Requires-Dist", []):
        raw_requirement = str(value)
        try:
            requirement = Requirement(raw_requirement)
        except InvalidRequirement as exc:
            raise WheelError("wheel_requirement_syntax") from exc
        _require(requirement.url is None, "wheel_url_dependency")
        if requirement.marker is not None:
            _require(_marker_variables(requirement.marker._markers) <= set(TARGET),
                     "wheel_unbound_marker")
        requirements.append((raw_requirement, requirement))
    extras = {canonicalize_name(str(value)) for value in metadata.get_all("Provides-Extra", [])}
    report = {
        "distribution": row["distribution"], "version": row["version"], "filename": row["filename"],
        "metadata_member": metadata_member, "metadata_size_bytes": len(metadata_raw),
        "metadata_sha256": hashlib.sha256(metadata_raw).hexdigest(),
        "wheel_metadata_member": wheel_member, "wheel_metadata_size_bytes": len(wheel_raw),
        "wheel_metadata_sha256": hashlib.sha256(wheel_raw).hexdigest(),
        "tags": sorted(str(tag) for tag in filename_tags), "requires_python": requires_python,
        "requires_dist_count": len(requirements), "provided_extras": sorted(extras),
    }
    return report, requirements, extras


def _active(requirement, extras):
    if requirement.marker is None:
        return True
    try:
        return any(requirement.marker.evaluate({**TARGET, "extra": extra}) for extra in {"", *extras})
    except (ValueError, KeyError) as exc:
        raise WheelError("wheel_marker_evaluation") from exc


def _dependency_graph(selected, inspected):
    requested = {name: set() for name in ROOTS}
    edges, changed = {}, True
    while changed:
        changed = False
        for name in sorted(requested):
            _report, requirements, provided_extras = inspected[name]
            _require(requested[name] <= provided_extras, "wheel_missing_extra")
            active_counts = Counter()
            for raw, requirement in requirements:
                if not _active(requirement, requested[name]):
                    continue
                active_counts[raw] += 1
                _require(active_counts[raw] == 1, "wheel_duplicate_active_requirement")
                dependency = canonicalize_name(requirement.name)
                _require(not _gpu(dependency), "wheel_gpu_dependency")
                _require(dependency in selected, "wheel_missing_dependency")
                version = selected[dependency]["row"]["version"]
                _require(requirement.specifier.contains(version, prereleases=True),
                         "wheel_dependency_version")
                extras = {canonicalize_name(extra) for extra in requirement.extras}
                if dependency not in requested:
                    requested[dependency] = set(extras)
                    changed = True
                elif not extras <= requested[dependency]:
                    requested[dependency].update(extras)
                    changed = True
                edges[(name, raw)] = {
                    "from": name, "to": dependency, "requirement": raw,
                    "selected_version": version, "requested_extras": sorted(extras),
                }
    _require(set(requested) == set(selected), "wheel_unused_selection")
    _require(len(edges) == 39, "wheel_dependency_edge_count")
    return [edges[key] for key in sorted(edges)]


def inspect_wheels(wheel_dir, rows):
    """Validate the 30 selected local wheels and their exact-target dependency graph.

    ``rows`` contains filename, distribution, version, size_bytes, sha256 and
    url for each selected wheel. The SHA256 field is syntax-checked only here;
    full byte verification belongs to the calling bundle checker. The return
    value is deterministic JSON-compatible data, with no installation or native
    resolver claim. Failures raise ``WheelError`` with a stable ``code``.
    """
    try:
        selected, filenames = _validate_rows(rows)
        directory = _no_symlink_path(wheel_dir)
        _require(directory.is_dir(), "wheel_directory")
        _require({path.name for path in directory.iterdir()} == filenames, "wheel_directory_roster")
        inspected = {name: _inspect_one(directory, entry["row"], entry["filename_tags"])
                     for name, entry in sorted(selected.items())}
        dependencies = _dependency_graph(selected, inspected)
    except WheelError:
        raise
    except (OSError, EOFError, ValueError, UnicodeError, zipfile.BadZipFile, RuntimeError) as exc:
        raise WheelError("wheel_read_error") from exc
    return {
        "record_type": "next_reference_wheel_metadata_check_v0",
        "target": dict(TARGET), "roots": dict(ROOTS), "wheel_count": len(inspected),
        "active_dependency_edge_count": len(dependencies), "active_dependencies": dependencies,
        "wheel_metadata": [inspected[name][0] for name in sorted(inspected)],
        "metadata_analysis_only": True, "full_wheel_sha256_verified": False,
        "native_resolution_performed": False, "installation_performed": False,
        "selected_wheel_code_imported": False, "inference_executed": False, "authority_effect": "none",
    }
