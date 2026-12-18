#!/usr/bin/env python3
"""Supply three exact archived inputs to one current required-gate consumer.

This wrapper reopens a fixed preserved artifact. It performs no acquisition,
projection, model inference, execution of archived code or network access.
Producer and admission invocations independently recover the same original
bytes into fresh private directories. Current consumers retain responsibility
for source admission, metric reconstruction and release applicability.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import io
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
import zlib

import q4_request_io_v0 as files


PACK = "PULSE_safe_pack_v0/"
PROFILE_PATH = PACK + "profiles/required_gate_family_archived_inputs_v0.json"
PROFILE_SHA256 = "3e76fc4b968c4b176c640472a1b6cebd6f5dfc8842794364b94fd5370266119e"
CONSUMERS = {
    "producer": PACK + "tools/run_recorded_required_gate_evaluations_v0.py",
    "admission": PACK + "tools/build_release_grade_candidate_status_v0.py",
}
INPUT_FILES = {
    "family_observations": ("family-observations.json", "PULSE_FAMILY_OBSERVATIONS_PATH",
                            "PULSE_FAMILY_OBSERVATIONS_SHA256"),
    "q4_plan": ("q4-plan.json", "PULSE_Q4_PLAN_PATH", "PULSE_Q4_PLAN_SHA256"),
    "q4_observations": ("q4-observations.json", "PULSE_Q4_OBSERVATIONS_PATH",
                        "PULSE_Q4_OBSERVATIONS_SHA256"),
}
MAX_ARCHIVE_BYTES = 4 * 1024 * 1024
MAX_MEMBER_BYTES = 8 * 1024 * 1024
MAX_DECODED_BYTES = 32 * 1024 * 1024
PRODUCER_ARGUMENTS = ("git_sha", "run_key", "repository", "release_candidate")


class ArchivedInputError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code):
    if not condition:
        raise ArchivedInputError(code)


def read_selected(path, maximum, *, size=None, sha256=None):
    """Use the existing bounded, regular-file, no-follow reader."""
    try:
        raw = files.read_file(path, maximum, sha256)
    except (files.Q4Error, OSError, ValueError, TypeError):
        raise ArchivedInputError("archived_input_file_rejected") from None
    require(size is None or len(raw) == size, "archived_input_size_mismatch")
    return raw


@contextmanager
def checked_archive(raw, *, member_count, names=None):
    """Bound the directory before reading any selected decompressed payload."""
    require(type(raw) is bytes and 0 < len(raw) <= MAX_ARCHIVE_BYTES,
            "archived_input_archive_rejected")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            require(not archive.comment and len(entries) == member_count <= 600,
                    "archived_input_archive_members")
            seen, total = set(), 0
            for entry in entries:
                name = entry.filename
                parts = PurePosixPath(name).parts
                mode = entry.external_attr >> 16
                require(name == entry.orig_filename and 0 < len(name) <= 256 and
                        name.isascii() and not name.startswith("/") and "\\" not in name and
                        "\x00" not in name and "//" not in name and
                        all(part not in ("", ".", "..") for part in name.split("/")) and
                        not entry.is_dir() and not entry.external_attr & 0x10 and
                        stat.S_IFMT(mode) in (0, stat.S_IFREG) and
                        not entry.flag_bits & 1 and
                        entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) and
                        0 <= entry.file_size <= MAX_MEMBER_BYTES and
                        0 <= entry.compress_size <= len(raw) and name not in seen,
                        "archived_input_archive_member_rejected")
                require(not any("/".join(parts[:index]) in seen
                                for index in range(1, len(parts))) and
                        not any(previous.startswith(name + "/") for previous in seen),
                        "archived_input_archive_alias")
                seen.add(name)
                total += entry.file_size
                require(total <= MAX_DECODED_BYTES, "archived_input_archive_size")
            require(names is None or seen == set(names), "archived_input_archive_members")
            yield archive
    except (OSError, ValueError, EOFError, RuntimeError, zlib.error, zipfile.BadZipFile,
            zipfile.LargeZipFile, NotImplementedError) as exc:
        if isinstance(exc, ArchivedInputError):
            raise
        raise ArchivedInputError("archived_input_archive_rejected") from None


def read_member(archive, selection):
    name, size = selection["member"], selection["size_bytes"]
    require(name in archive.namelist(), "archived_input_member_missing")
    info = archive.getinfo(name)
    require(info.file_size == size and 0 <= size <= MAX_MEMBER_BYTES,
            "archived_input_member_size")
    with archive.open(info, "r") as stream:
        raw = stream.read(size + 1)
    require(len(raw) == size and files.digest(raw) == selection["sha256"],
            "archived_input_member_binding")
    return raw


def load_selected_inputs(repo):
    """Return only the three original raw JSON members, without projection."""
    repo = Path(repo).absolute()
    profile_raw = read_selected(repo / PROFILE_PATH, 65536, sha256=PROFILE_SHA256)
    try:
        profile = files.strict_json(profile_raw, 65536)
    except files.Q4Error:
        raise ArchivedInputError("archived_input_profile_rejected") from None
    outer = profile["archive"]
    outer_raw = read_selected(repo / outer["path"], MAX_ARCHIVE_BYTES,
                              size=outer["size_bytes"], sha256=outer["sha256"])
    inner = profile["inner_archive"]
    with checked_archive(outer_raw, member_count=2, names=outer["members"]) as archive:
        inner_raw = read_member(archive, inner)
    with checked_archive(inner_raw, member_count=inner["member_count"]) as archive:
        result = {row["role"]: read_member(archive, row) for row in profile["inputs"]}
    require(set(result) == set(INPUT_FILES), "archived_input_profile_rejected")
    return result


def _arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--consumer", choices=tuple(CONSUMERS), required=True)
    parser.add_argument("--repo-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    for name in PRODUCER_ARGUMENTS:
        parser.add_argument("--" + name.replace("_", "-"))
    args = parser.parse_args(argv)
    supplied = [getattr(args, name) is not None for name in PRODUCER_ARGUMENTS]
    if args.consumer == "producer" and not all(supplied):
        parser.error("producer requires --git-sha, --run-key, --repository and --release-candidate")
    if args.consumer == "admission" and any(supplied):
        parser.error("admission does not accept producer context arguments")
    if any(getattr(args, name) is not None and not getattr(args, name)
           for name in PRODUCER_ARGUMENTS):
        parser.error("producer context arguments must be nonempty")
    return args


def _paths(args):
    repo = args.repo_root.absolute()
    require(".." not in repo.parts, "archived_input_repository_rejected")
    # Opening every existing component also rejects a symlinked repository.
    parent, _name = files._open_parent(repo / "unused-path-check")
    os.close(parent)
    output = args.out if args.out.is_absolute() else repo / args.out
    output = output.absolute()
    mutable = repo / PACK / "artifacts"
    require(".." not in output.parts and mutable in output.parents,
            "archived_input_output_rejected")
    for path in (output, *output.parents):
        if path == repo:
            break
        require(not path.is_symlink(), "archived_input_output_rejected")
        require(not path.exists() or (path.is_file() if path == output else path.is_dir()),
                "archived_input_output_rejected")
    if output.exists():
        require(output.stat().st_nlink == 1, "archived_input_output_rejected")
    child = repo / CONSUMERS[args.consumer]
    require(bool(read_selected(child, 4 * 1024 * 1024)), "archived_input_consumer_rejected")
    return repo, output, child


def _materialize(directory, inputs):
    result = {}
    for role, (name, path_key, hash_key) in INPUT_FILES.items():
        path, raw = directory / name, inputs[role]
        files.write_new(path, raw)
        result[path_key] = str(path)
        result[hash_key] = files.digest(raw)
    return result


def _run_child(command, repo, environment):
    return subprocess.run(command, cwd=repo, env=environment,
                          stdin=subprocess.DEVNULL, check=False).returncode


def run(args, *, environment=None):
    """Delegate to one fixed consumer; never persist selectors in the caller."""
    environment = dict(os.environ if environment is None else environment)
    directory = None
    returncode = 2
    try:
        require(not any(key.startswith(("PULSE_Q4_", "PULSE_FAMILY_"))
                        for key in environment), "archived_input_selector_conflict")
        repo, output, child = _paths(args)
        inputs = load_selected_inputs(repo)
        # Ignore ambient TMPDIR: selected raw inputs must never be placed under
        # mutable repository outputs which the consumer removes before use.
        directory = Path(tempfile.mkdtemp(prefix="pulse-archived-inputs-", dir="/tmp"))
        require(repo not in directory.parents and directory != repo and
                stat.S_IMODE(directory.stat().st_mode) == 0o700,
                "archived_input_temporary_directory_rejected")
        selected = _materialize(directory, inputs)
        child_environment = {**environment, **selected}
        command = [sys.executable, "-B", str(child), "--repo-root", str(repo),
                   "--out", str(output)]
        if args.consumer == "producer":
            for name in PRODUCER_ARGUMENTS:
                command.extend(("--" + name.replace("_", "-"), getattr(args, name)))
        returncode = _run_child(command, repo, child_environment)
        # Preserve normal exit codes and use the conventional shell status for
        # a child terminated by signal. No failure is converted into success.
        if returncode < 0:
            returncode = 128 - returncode
    except (ArchivedInputError, files.Q4Error, OSError, ValueError, TypeError,
            KeyError, zipfile.BadZipFile) as exc:
        code = exc.code if isinstance(exc, (ArchivedInputError, files.Q4Error)) else "archived_input_rejected"
        print("ERROR: " + code, file=sys.stderr)
    finally:
        if directory is not None:
            try:
                shutil.rmtree(directory)
                require(not directory.exists() and not directory.is_symlink(),
                        "archived_input_cleanup_failed")
            except (OSError, ArchivedInputError):
                print("ERROR: archived_input_cleanup_failed", file=sys.stderr)
                if returncode == 0:
                    returncode = 2
    return returncode


def main(argv=None):
    return run(_arguments(argv))


if __name__ == "__main__":
    raise SystemExit(main())
