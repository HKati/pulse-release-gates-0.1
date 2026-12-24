"""Fresh-directory, no-follow publication of bounded replay artifacts."""

from __future__ import annotations

import os
from pathlib import Path

from .io import InputError, relative_path


def _identity(info: os.stat_result) -> tuple[int, int]:
    return info.st_dev, info.st_ino


def publish(directory: Path, payloads: dict[str, bytes], *, terminal: str) -> None:
    """Publish the terminal manifest/receipt last; roll back only owned entries."""
    if not payloads or len(payloads) > 4097 or terminal not in payloads:
        raise InputError("invalid replay publication inventory")
    entries = {}
    total = 0
    for locator, raw in payloads.items():
        if not isinstance(locator, str) or not isinstance(raw, bytes):
            raise InputError("invalid replay publication payload")
        parts = tuple(relative_path(locator))
        if len(parts) > 64 or len(locator) > 4096 or len(raw) > 16 * 1024 * 1024:
            raise InputError("replay publication payload bound exceeded")
        entries[parts] = raw
        total += len(raw)
    if total > 64 * 1024 * 1024:
        raise InputError("replay publication total byte bound exceeded")
    directories = {parts[:depth] for parts in entries for depth in range(1, len(parts))}
    if directories.intersection(entries):
        raise InputError("replay publication file/directory collision")
    terminal_parts = tuple(relative_path(terminal))
    directory = Path(os.path.abspath(directory))
    if any(part.is_symlink() for part in (directory, *directory.parents)):
        raise InputError("symlink replay output path is not permitted")
    try:
        directory.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise InputError("output directory already exists; choose a fresh path") from exc
    root_identity = _identity(directory.stat(follow_symlinks=False))
    descriptors = {}
    owned_directories = []
    owned_files = []
    try:
        root_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        descriptors[()] = root_fd
        if _identity(os.fstat(root_fd)) != root_identity:
            raise OSError("output directory changed before replay publication")
        for parts in sorted(directories, key=lambda path: (len(path), path)):
            parent, name = parts[:-1], parts[-1]
            os.mkdir(name, mode=0o700, dir_fd=descriptors[parent])
            identity = _identity(os.stat(name, dir_fd=descriptors[parent], follow_symlinks=False))
            owned_directories.append((parts, identity))
            child_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                               dir_fd=descriptors[parent])
            descriptors[parts] = child_fd
            if _identity(os.fstat(child_fd)) != identity:
                raise OSError("output directory changed during replay publication")
        for parts in sorted(entries, key=lambda path: (path == terminal_parts, path)):
            parent, name = parts[:-1], parts[-1]
            descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=descriptors[parent])
            owned_files.append((parts, _identity(os.fstat(descriptor))))
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(entries[parts])
                stream.flush()
                os.fsync(stream.fileno())
        for parts, identity in [*owned_directories, *owned_files]:
            info = os.stat(parts[-1], dir_fd=descriptors[parts[:-1]], follow_symlinks=False)
            if _identity(info) != identity:
                raise OSError("output entry changed during replay publication")
        for parts in sorted(descriptors, key=len, reverse=True):
            os.fsync(descriptors[parts])
        if _identity(directory.stat(follow_symlinks=False)) != root_identity:
            raise OSError("output directory moved during replay publication")
    except BaseException:
        for parts, identity in reversed(owned_files):
            try:
                info = os.stat(parts[-1], dir_fd=descriptors[parts[:-1]], follow_symlinks=False)
                if _identity(info) == identity:
                    os.unlink(parts[-1], dir_fd=descriptors[parts[:-1]])
            except OSError:
                pass
        for parts, identity in reversed(owned_directories):
            try:
                info = os.stat(parts[-1], dir_fd=descriptors[parts[:-1]], follow_symlinks=False)
                if _identity(info) == identity:
                    os.rmdir(parts[-1], dir_fd=descriptors[parts[:-1]])
            except OSError:
                pass
        try:
            if _identity(directory.stat(follow_symlinks=False)) == root_identity:
                directory.rmdir()
        except OSError:
            pass
        raise
    finally:
        for descriptor in descriptors.values():
            os.close(descriptor)
