"""Preserve and execute the explicitly selected offline LRM runtime closure.

The caller binds this material before invoking run_core. A preserved dependency
is not trusted merely because the same package declares its digest: replay.py
also compares this closure with the independently installed trusted launcher.
"""

from __future__ import annotations

from importlib import metadata
import os
from pathlib import Path
import platform
import signal
import stat
import subprocess
import sys
import sysconfig
import tempfile
import unicodedata

from .impact import EVALUATOR_FILES
from .io import InputError, ROOT, canonical_bytes, relative_path, safe_read, sha256, strict_json


VERSION = "0.1.0"
MAX_PAYLOADS = 4096
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_FILE_BYTES = 16 * 1024 * 1024
CORE_NAMES = ("impact", "measurement", "verification")
REPLAY_FILES = tuple(sorted(set(EVALUATOR_FILES) | {
    "contracts/language_relation_measurement_v0_baseline.json",
    "schemas/language_relation_manifest_v0.schema.json",
    "schemas/language_relation_replay_receipt_v0.schema.json",
    "schemas/language_relation_diagnostic_v0.schema.json",
    "tools/replay_language_relations_v0.py",
    "tools/language_relation_v0/replay.py",
    "tools/language_relation_v0/replay_runtime.py",
    "tools/language_relation_v0/replay_worker.py",
    "tools/language_relation_v0/replay_publication.py",
}))
DEPENDENCY_ROOTS = {
    "attrs": {"attr", "attrs"},
    "jsonschema": {"jsonschema"},
    "jsonschema-specifications": {"jsonschema_specifications"},
    "referencing": {"referencing"},
    "rpds-py": {"rpds"},
    "typing-extensions": {"typing_extensions.py"},
}


def _identity(path: str, raw: bytes) -> dict:
    return {"path": path, "content_sha256": sha256(raw)}


def _runtime_identity() -> dict:
    """Pin the declared interpreter component inventory, not an entire OS."""
    if platform.python_implementation() != "CPython" or sys.platform != "linux":
        raise InputError("LRM replay v0 requires CPython on Linux")
    stdlib = Path(os.path.abspath(sysconfig.get_path("stdlib")))
    if any(path.is_symlink() for path in (stdlib, *stdlib.parents)):
        raise InputError("symlink standard-library import root is outside the replay profile")
    stdlib = stdlib.resolve(strict=True)
    components = []
    def unreadable(error):
        raise InputError("standard-library inventory cannot be read completely") from error
    for directory, directories, names in os.walk(stdlib, followlinks=False, onerror=unreadable):
        directories[:] = sorted(name for name in directories
                                if name not in {"site-packages", "__pycache__"})
        if any((Path(directory) / name).is_symlink() for name in directories):
            raise InputError("symlink standard-library import directory is outside the replay profile")
        for name in sorted(names):
            if name.endswith((".pyc", ".pyo")):
                raise InputError("standalone standard-library bytecode is outside the replay profile")
            if not name.endswith((".py", ".so")):
                continue
            path = Path(directory) / name
            locator = path.relative_to(stdlib).as_posix()
            components.append(_identity(locator, safe_read(stdlib, locator,
                                                           limit=64 * 1024 * 1024)))
    # Some Python distributions use an additional standard-library ZIP.
    zip_path = stdlib.parent / f"python{sys.version_info.major}{sys.version_info.minor}.zip"
    if zip_path.exists() or zip_path.is_symlink():
        components.append(_identity("stdlib_zip/" + zip_path.name,
                                    safe_read(zip_path.parent, zip_path.name,
                                              limit=64 * 1024 * 1024)))
    components.sort(key=lambda row: row["path"])
    executable = Path(sys.executable).resolve(strict=True)
    return {
        "implementation": platform.python_implementation(),
        "version": platform.python_version(),
        "cache_tag": sys.implementation.cache_tag,
        "soabi": sysconfig.get_config_var("SOABI"),
        "platform": sys.platform,
        "machine": platform.machine(),
        "byteorder": sys.byteorder,
        "unicode_version": unicodedata.unidata_version,
        "executable_sha256": sha256(safe_read(executable.parent, executable.name,
                                             limit=64 * 1024 * 1024)),
        "stdlib_sha256": sha256(canonical_bytes({"files": components})),
        "scope": ("Pinned CPython executable and standard-library Python source/extension "
                  "inventory, plus separately preserved third-party import material. "
                  "Operating-system and other shared-library behavior are not attested; "
                  "this is a declared offline runtime prerequisite, not a hermetic image."),
    }


def runtime_snapshot() -> dict:
    """Snapshot known code, metadata, resource schemas and native dependencies."""
    payloads: dict[str, bytes] = {}
    code_rows = []
    for locator in REPLAY_FILES:
        raw = safe_read(ROOT, locator, limit=MAX_FILE_BYTES)
        payloads["evaluator/" + locator] = raw
        code_rows.append(_identity(locator, raw))
    runner_ref = {"tool_id": "language_relation_replay_v0", "version": VERSION,
                  "content_sha256": sha256(canonical_bytes({"files": code_rows}))}
    dependencies = []
    for name, allowed_roots in sorted(DEPENDENCY_ROOTS.items()):
        try:
            distribution = metadata.distribution(name)
        except metadata.PackageNotFoundError as exc:
            raise InputError(f"missing trusted offline runtime dependency: {name}") from exc
        root = Path(distribution.locate_file("")).resolve(strict=True)
        inventory = distribution.files
        if not inventory:
            raise InputError(f"dependency has no installed file inventory: {name}")
        rows = []
        seen = set()
        for entry in sorted(inventory, key=str):
            locator = str(entry)
            parts = locator.split("/")
            # Console entry scripts, caches and site hooks are not the selected
            # import surface. Distribution metadata and resource files are.
            if parts[0] not in allowed_roots and not parts[0].endswith(".dist-info"):
                continue
            if "__pycache__" in parts or locator.endswith((".pyc", ".pyo", ".pth")):
                continue
            relative_path(locator)
            if locator in seen:
                raise InputError(f"duplicate dependency inventory path: {name}:{locator}")
            seen.add(locator)
            raw = safe_read(root, locator, limit=MAX_FILE_BYTES)
            destination = "dependencies/" + locator
            if destination in payloads:
                raise InputError(f"dependency import-path collision: {destination}")
            payloads[destination] = raw
            rows.append(_identity(locator, raw))
        if not rows or not all(any(row["path"] == selected or row["path"].startswith(selected + "/")
                                   for row in rows) for selected in allowed_roots):
            raise InputError(f"incomplete dependency import inventory: {name}")
        dependencies.append({"name": name, "version": distribution.version,
                             "content_sha256": sha256(canonical_bytes({"files": rows}))})
    runtime = _runtime_identity()
    environment = {"schema_version": "language_relation_replay_environment_v0",
                   "runtime": runtime, "dependencies": dependencies, "runner_ref": runner_ref}
    payloads["runtime/environment.json"] = canonical_bytes(environment)
    if len(payloads) > MAX_PAYLOADS or sum(map(len, payloads.values())) > MAX_TOTAL_BYTES:
        raise InputError("trusted runtime snapshot exceeds replay package bounds")
    return {"payloads": payloads, "dependencies": dependencies,
            "runtime": runtime, "runner_ref": runner_ref}


def run_core(payloads: dict[str, bytes], *, timeout_seconds: int = 60) -> dict[str, bytes]:
    """Run only preserved input/runtime material; never stage the saved results.

The high-level caller has already matched all executable material against the
trusted runtime and selected all external trust inputs. The worker receives no
saved report, oracle, manifest-controlled command or ambient site package.
"""
    if type(timeout_seconds) is not int or not 1 <= timeout_seconds <= 120:
        raise InputError("unsupported replay execution timeout")
    allowed = ("evaluator/", "dependencies/", "inputs/", "premises/", "runtime/")
    selected = {name: data for name, data in payloads.items() if name.startswith(allowed)}
    if (not selected or len(selected) > MAX_PAYLOADS
            or any(not isinstance(data, bytes) or len(data) > MAX_FILE_BYTES for data in selected.values())
            or sum(map(len, selected.values())) > MAX_TOTAL_BYTES):
        raise InputError("invalid or oversized replay execution snapshot")
    paths = {tuple(relative_path(name)) for name in selected}
    if any(path[:length] in paths for path in paths for length in range(1, len(path))):
        raise InputError("execution snapshot file/directory collision")
    if "inputs/input.json" not in selected or "runtime/options.json" not in selected:
        raise InputError("incomplete replay execution snapshot")
    with tempfile.TemporaryDirectory(prefix="pulse-lrm-replay-") as temporary:
        stage = Path(temporary).resolve(strict=True)
        for name in sorted(selected):
            target = stage.joinpath(*relative_path(name))
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(selected[name])
            target.chmod(0o600)
        worker = stage / "evaluator/tools/language_relation_v0/replay_worker.py"
        if not worker.is_file():
            raise InputError("preserved replay worker is missing")
        log = stage / "worker.log"
        # -B prevents writes but does not prevent cached-code reads. A fresh
        # private prefix prevents an unbound ambient stdlib cache from being
        # executed in place of the source inventory checked by the parent.
        command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                   "-X", "pycache_prefix=" + str(stage / "bytecode-cache"), str(worker)]
        with log.open("xb") as output:
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=output,
                                       stderr=subprocess.STDOUT, cwd=stage,
                                       env={"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
                                       start_new_session=True)
            try:
                code = process.wait(timeout=timeout_seconds)
            except subprocess.TimeoutExpired as exc:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                raise RuntimeError("preserved replay evaluator exceeded its execution time bound") from exc
        if code:
            try:
                detail = safe_read(stage, "worker.log", limit=64 * 1024).decode("utf-8", "replace")[:2000]
            except InputError:
                detail = "worker diagnostic output exceeded its byte bound"
            if code == 2:
                raise InputError("preserved evaluator rejected the input: " + detail)
            raise RuntimeError(f"preserved evaluator execution failed ({code}): {detail}")
        result = {}
        output = stage / "result"
        if not output.is_dir() or output.is_symlink():
            raise RuntimeError("preserved evaluator produced no result directory")
        if {p.name for p in output.iterdir()} != {name + ".json" for name in CORE_NAMES}:
            raise RuntimeError("preserved evaluator result inventory differs from the fixed core")
        for name in CORE_NAMES:
            raw = safe_read(output, name + ".json")
            strict_json(raw)
            result[name] = raw
        return result
