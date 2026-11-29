#!/usr/bin/env python3
"""Observe an as-is host and preserve candidate tool bytes without executing them.

There is no compiler, probe, subprocess, network, ptrace, prctl, namespace or
policy-changing operation in this collector. Its only writes are create-only
files under a new private output directory. Observed hashes are not approvals.
"""
from __future__ import annotations

import argparse
import errno
import os
from pathlib import Path
import signal
import stat
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_task_guard_host_v0 as checker


def _failure(exc):
    if isinstance(exc, FileNotFoundError):
        return "missing", errno.ENOENT
    if isinstance(exc, PermissionError):
        return "denied", exc.errno
    if isinstance(exc, checker.SurveyError):
        return {"survey_too_large": "too_large", "survey_not_regular": "not_regular",
                "survey_read_changed": "changed", "survey_read_replaced": "changed",
                "survey_directory_replaced": "changed"}.get(
                    exc.code, "unreadable"), None
    return "unreadable", exc.errno if isinstance(exc, OSError) and exc.errno else None


def _read_apparmor_enabled():
    """Read only this fixed virtual attribute, bounded by actual returned bytes.

    Sysfs can advertise a page-sized st_size for a much shorter attribute. Keep
    that value in the stability comparison, but do not treat it as the returned
    content length. Ordinary files and all preserved evidence retain the
    unchanged checker's advertised-size admission rule.
    """
    path = "/sys/module/apparmor/parameters/enabled"
    maximum = 128
    parent, leaf = checker.open_parent(path)
    descriptor = None
    try:
        descriptor = os.open(leaf, checker.READ_FLAGS, dir_fd=parent)
        before = os.fstat(descriptor)
        checker.need(stat.S_ISREG(before.st_mode), "survey_not_regular")
        checker.need(before.st_size >= 0, "survey_too_large")
        raw = bytearray()
        while len(raw) <= maximum:
            block = os.read(descriptor, maximum + 1 - len(raw))
            if not block:
                break
            raw.extend(block)
            checker.need(len(raw) <= maximum, "survey_too_large")
        checker.need(checker.snapshot(before) == checker.snapshot(os.fstat(descriptor)),
                     "survey_read_changed")
        checker.need(checker.snapshot(before) == checker.snapshot(
            os.stat(leaf, dir_fd=parent, follow_symlinks=False)), "survey_read_replaced")
        checker.directory_is_current(str(Path(path).parent), parent)
        return bytes(raw)
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent)


class NativeReader:
    """A fixed read allowlist; no caller-selected executable or kernel operation."""
    def __init__(self):
        self.pid = os.getpid()

    def context(self):
        uname = os.uname()
        fds = []
        for descriptor in (0, 1, 2):
            try:
                os.fstat(descriptor)
                fds.append(True)
            except OSError:
                fds.append(False)
        try:
            parent, leaf = checker.open_parent("/proc/" + str(self.pid) + "/task")
            task = None
            try:
                task = os.open(leaf, checker.DIRECTORY_FLAGS, dir_fd=parent)
                names = os.listdir(task)
                checker.need(len(names) <= 65536 and all(name.isdecimal() for name in names),
                             "survey_thread_inventory")
                threads = sorted(int(name) for name in names)
            finally:
                if task is not None:
                    os.close(task)
                os.close(parent)
        except (OSError, checker.SurveyError):
            threads = None
        current_path = current_binding = None
        proc = descriptor = None
        try:
            # Follow only this current process's kernel-owned exe link. It is
            # not a path supplied by a record, environment variable or user.
            parent, leaf = checker.open_parent("/proc/" + str(self.pid))
            try:
                proc = os.open(leaf, checker.DIRECTORY_FLAGS, dir_fd=parent)
            finally:
                os.close(parent)
            current_path = os.readlink("exe", dir_fd=proc)
            checker.need(checker.absolute(current_path), "survey_current_python_path")
            descriptor = os.open("exe", os.O_RDONLY | os.O_CLOEXEC | os.O_NONBLOCK, dir_fd=proc)
            raw, _info = checker.read_fd(descriptor, checker.BINARY_LIMIT)
            checker.need(bool(raw), "survey_current_python_empty")
            current_binding = checker.binding(raw)
        except (OSError, checker.SurveyError):
            current_path = current_binding = None
        finally:
            if descriptor is not None:
                os.close(descriptor)
            if proc is not None:
                os.close(proc)
        return {"platform": sys.platform,
            "uname": {name: getattr(uname, name) for name in ("sysname", "release", "version", "machine")},
            "byteorder": sys.byteorder, "pointer_bytes": struct.calcsize("P"),
            "page_size": os.sysconf("SC_PAGE_SIZE"), "python_version": list(sys.version_info[:3]),
            "pid": self.pid, "uid": os.getuid(), "euid": os.geteuid(),
            "gid": os.getgid(), "egid": os.getegid(),
            "sigchld_default": signal.getsignal(signal.SIGCHLD) == signal.SIG_DFL,
            "fds_valid": fds, "threads": threads,
            "current_python_path": current_path, "current_python_binding": current_binding}

    def github(self):
        # Never copy the complete environment or authentication material.
        return {name: os.environ.get(name, "") for name in checker.GITHUB_FIELDS}

    def readout(self, name, requested, maximum):
        checker.need((name, requested, maximum) in
            {(n, path.format(pid=self.pid), bound) for n, path, bound, _required in checker.READ_SPECS},
            "survey_read_allowlist")
        row = {"path": requested, "outcome": "read", "errno": None, "hex": None}
        try:
            path = requested
            # Ubuntu may expose exactly this system-owned os-release alias.
            # Its target is limited to the two published conventional paths.
            if name == "os_release":
                path = os.path.realpath(requested, strict=True)
                checker.need(path in ("/etc/os-release", "/usr/lib/os-release"), "survey_os_release_target")
            if name == "apparmor_enabled":
                row["hex"] = _read_apparmor_enabled().hex()
            else:
                row["hex"] = checker.read_file(path, maximum).hex()
        except (OSError, checker.SurveyError) as exc:
            row["outcome"], row["errno"] = _failure(exc)
        return row

    def namespaces(self):
        result = {}
        directory = None
        failure = None
        try:
            parent, leaf = checker.open_parent("/proc/" + str(self.pid) + "/ns")
            try:
                directory = os.open(leaf, checker.DIRECTORY_FLAGS, dir_fd=parent)
            finally:
                os.close(parent)
        except OSError as exc:
            failure = _failure(exc)
        try:
            for name in checker.NAMESPACES:
                row = {"outcome": "read", "value": None, "errno": None}
                if failure is not None:
                    row["outcome"], row["errno"] = failure
                else:
                    try:
                        row["value"] = os.readlink(name, dir_fd=directory)
                    except OSError as exc:
                        row["outcome"], row["errno"] = _failure(exc)
                result[name] = row
            return result
        finally:
            if directory is not None:
                os.close(directory)

    def candidate(self, name):
        checker.need(name in checker.CANDIDATES, "survey_candidate_allowlist")
        requested, filename = checker.CANDIDATES[name]
        row = {"requested_path": requested, "canonical_path": None,
               "outcome": "read", "errno": None, "file": filename, "binding": None, "stat": None}
        parent = descriptor = None
        try:
            # This observes an alias; it does not accept the alias as a compiler
            # selection. Later build admission requires a separately accepted
            # canonical path and digest under the unchanged build policy.
            path = os.path.realpath(requested, strict=True)
            row["canonical_path"] = path
            parent, leaf = checker.open_parent(path)
            descriptor = os.open(leaf, checker.READ_FLAGS, dir_fd=parent)
            raw, info = checker.read_fd(descriptor, checker.BINARY_LIMIT)
            checker.need(bool(raw), "survey_candidate_empty")
            checker.need(checker.snapshot(info) == checker.snapshot(
                os.stat(leaf, dir_fd=parent, follow_symlinks=False)), "survey_read_replaced")
            checker.need(os.path.realpath(requested, strict=True) == path, "survey_read_replaced")
            row["binding"] = checker.binding(raw)
            row["stat"] = {"mode": info.st_mode, "uid": info.st_uid,
                           "gid": info.st_gid, "nlink": info.st_nlink}
            return row, raw
        except (OSError, checker.SurveyError) as exc:
            row["outcome"], row["errno"] = _failure(exc)
            return row, None
        finally:
            if descriptor is not None:
                os.close(descriptor)
            if parent is not None:
                os.close(parent)


def observe(*, expected_source_commit, acknowledgement, out_dir, reader=None, source_inputs=None):
    checker.need(acknowledgement == checker.ACK and checker.digest(expected_source_commit, 40),
                 "survey_acknowledgement_or_source")
    checker.need(reader is not None or source_inputs is None, "survey_scripted_source_requires_reader")
    checker.need(checker.absolute(os.fspath(out_dir)), "survey_absolute_normal_path")
    output = Path(out_dir)
    checker.need(output != checker.ROOT and checker.ROOT not in output.parents,
                 "survey_output_outside_checkout")
    sources = checker.source_inventory(source_inputs)
    parent, leaf = checker.open_parent(output)
    directory = None
    try:
        # Reserve before reading the host. Any later failure retains this prefix;
        # there is no second attempt, overwrite or synthetic replacement record.
        os.mkdir(leaf, 0o700, dir_fd=parent)
        directory = os.open(leaf, checker.DIRECTORY_FLAGS, dir_fd=parent)
        selected = os.fstat(directory)
        os.fsync(parent)
        actual = NativeReader() if reader is None else reader
        context = actual.context()
        readouts = {name: actual.readout(name, path.format(pid=context["pid"]), maximum)
                    for name, path, maximum, _required in checker.READ_SPECS}
        candidates, binaries = {}, {}
        for name, (_requested, filename) in checker.CANDIDATES.items():
            row, raw = actual.candidate(name)
            candidates[name] = row
            if raw is not None:
                checker.need(type(raw) is bytes and 0 < len(raw) <= checker.BINARY_LIMIT,
                             "survey_candidate_extent")
                binaries[filename] = raw
        value = {"record_type": checker.RECORD_TYPE, "profile": checker.PROFILE,
            "evidence_origin": "recorded_read_only_host" if reader is None else "scripted",
            "source_commit": expected_source_commit, "acknowledgement": acknowledgement,
            "context": context, "github": actual.github(), "readouts": readouts,
            "namespaces": actual.namespaces(), "candidates": candidates,
            "sources": sources, "boundary": dict(checker.BOUNDARY)}
        record = checker.canonical(value)
        checker.need(0 < len(record) <= checker.RECORD_LIMIT, "survey_record_extent")
        # Preserve original observations before semantic reconstruction. A
        # rejected record must remain inspectable with its original binaries.
        # Every create is relative to our pinned directory; replacement of the
        # public path can never redirect these writes into an unowned directory.
        for filename, raw in binaries.items():
            checker.directory_is_current(str(output), directory)
            checker.write_at(directory, filename, raw)
        checker.directory_is_current(str(output), directory)
        checker.write_at(directory, "host-survey.json", record)
        checker.directory_is_current(str(output), directory)
        current = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
        checker.need((current.st_dev, current.st_ino) == (selected.st_dev, selected.st_ino),
                     "survey_output_directory_replaced")
        checker.need(checker.canonical(checker.source_inventory(source_inputs)) == checker.canonical(sources),
                     "survey_source_changed")
        # Verify the bytes actually published, including the flat member roster.
        retained = checker.verify_bundle(str(output),
            expected_record_sha256=checker.binding(record)["sha256"],
            expected_source_commit=expected_source_commit, source_inputs=source_inputs)
        os.fsync(directory)
        return retained
    finally:
        if directory is not None:
            os.close(directory)
        os.close(parent)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-source-commit", required=True)
    parser.add_argument("--acknowledgement", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args(argv)
    os.umask(0o077)
    try:
        report = observe(expected_source_commit=args.expected_source_commit,
                         acknowledgement=args.acknowledgement, out_dir=args.out_dir)
        print(report["status"])
        return 0 if report["read_only_observation_complete"] else 1
    except (checker.SurveyError, OSError, ValueError, RecursionError) as exc:
        code = exc.code if isinstance(exc, checker.SurveyError) else "survey_observation_failed"
        print(code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
