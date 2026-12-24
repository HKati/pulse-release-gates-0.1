"""LRM-06 custody, exact offline recomputation and non-authority diagnostics.

The operator selects a manifest digest and any external acceptance stores.
Preserved reports and bundled trust copies are never premises of recomputation.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import stat
from uuid import uuid4

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource

from .comparator import _id
from .comparison_evidence import ComparisonTrust
from .impact import EVALUATOR_FILES, evaluator_reference
from .impact_evidence import ImpactTrust
from .io import (InputError, MAX_JSON_BYTES, MAX_SOURCE_BYTES, ROOT,
                 canonical_bytes, read_input, relative_path, safe_read, sha256,
                 strict_json, validate_schema)
from .replay_runtime import run_core, runtime_snapshot
from .trust import TrustStore, _external
from .verifier import PROFILE_ID, PROFILE_PATH, PROFILE_SHA256


MAX_PAYLOADS = 4096
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_DEPENDENCY_BYTES = 16 * 1024 * 1024
MAX_DIAGNOSTIC_BYTES = 8 * 1024 * 1024
CORE_NAMES = ("impact", "measurement", "verification")
CORE_PATHS = tuple("core/" + name + ".json" for name in CORE_NAMES)
ENTRYPOINT = "evaluator/tools/replay_language_relations_v0.py"
BASELINE_PATH = "contracts/language_relation_measurement_v0_baseline.json"
MANIFEST_SCHEMA = "language_relation_manifest_v0.schema.json"
RECEIPT_SCHEMA = "language_relation_replay_receipt_v0.schema.json"
DIAGNOSTIC_SCHEMA = "language_relation_diagnostic_v0.schema.json"
CHECK_IDS = ("manifest_binding", "payload_integrity", "evaluator_binding",
             "dependency_binding", "runtime_binding", "external_trust", "recomputation")
TRUST_LAYOUT = {
    "source": ("language_relation_trust_config_v0",
               ("inventory_files", "verification_files", "processing_files"), TrustStore),
    "comparison": ("language_relation_comparison_trust_config_v0", ("review_files",), ComparisonTrust),
    "impact": ("language_relation_impact_trust_config_v0", ("review_files", "observation_files"), ImpactTrust),
}


class _BindingFailure(ValueError):
    """Well-formed retained data does not satisfy a selected replay binding."""


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise InputError(reason)


def _bound(condition: bool, reason: str) -> None:
    if not condition:
        raise _BindingFailure(reason)


def _unavailable(uri: str):
    raise NoSuchResource(ref=uri)


def _validate(value: dict, name: str) -> None:
    names = {name, "language_relation_measurement_v0.schema.json",
             "language_relation_impact_v0.schema.json"}
    resources = []
    selected = None
    for filename in sorted(names):
        schema = strict_json(safe_read(ROOT / "schemas", filename))
        Draft202012Validator.check_schema(schema)
        resources.append((schema["$id"], Resource.from_contents(schema)))
        if filename == name:
            selected = schema
    registry = Registry(retrieve=_unavailable).with_resources(resources)
    try:
        error = next(Draft202012Validator(selected, registry=registry).iter_errors(value), None)
    except RecursionError as exc:
        raise InputError("replay schema validation depth exceeded") from exc
    if error is not None:
        location = "/".join(str(part) for part in error.absolute_path) or "<root>"
        raise InputError(f"{name}: schema violation at {location}: {error.validator}")


def _root(path: Path) -> Path:
    absolute = Path(os.path.abspath(path))
    _require(not any(part.is_symlink() for part in (absolute, *absolute.parents)),
             "symlinked replay/input root is not permitted")
    _require(absolute.is_dir(), "replay/input root must be an existing directory")
    return absolute.resolve(strict=True)


def _check_paths(paths) -> None:
    names = set(paths)
    _require(len(names) <= MAX_PAYLOADS + 1, "replay payload count limit exceeded")
    directories: set[str] = set()
    # Publication creates only these parents. Reserve the manifest file even
    # while validating a pre-manifest payload map, so pack and scan agree.
    file_count = len(names) + ("manifest.json" not in names)
    for name in names:
        _require(isinstance(name, str) and len(name) <= 4096, "replay path length limit exceeded")
        parts = relative_path(name)
        _require(len(parts) <= 64, "replay path depth limit exceeded")
        for index in range(1, len(parts)):
            parent = "/".join(parts[:index])
            _require(parent not in names, "replay file/directory locator collision")
            directories.add(parent)
            _require(file_count + len(directories) <= 2 * MAX_PAYLOADS + 1,
                     "replay entry count limit exceeded")


def _limit(path: str) -> int:
    if path.startswith("dependencies/"):
        return MAX_DEPENDENCY_BYTES
    if path.startswith("inputs/") and path != "inputs/input.json":
        return MAX_SOURCE_BYTES
    return MAX_JSON_BYTES


def _bounded_payloads(payloads: dict[str, bytes]) -> None:
    _check_paths(payloads)
    _require(len(payloads) <= MAX_PAYLOADS, "replay payload count limit exceeded")
    _require(all(isinstance(raw, bytes) and len(raw) <= _limit(path)
                 for path, raw in payloads.items()), "replay payload byte limit exceeded")
    _require(sum(map(len, payloads.values())) <= MAX_TOTAL_BYTES,
             "replay aggregate byte limit exceeded")


def _scan(root: Path) -> set[str]:
    """Inventory actual entries without following package-selected symlinks."""
    found: set[str] = set()
    count = 0

    def visit(descriptor: int, parents: tuple[str, ...]) -> None:
        nonlocal count
        _require(len(parents) <= 64, "replay directory depth limit exceeded")
        with os.scandir(descriptor) as iterator:
            for entry in iterator:
                count += 1
                _require(count <= 2 * MAX_PAYLOADS + 1, "replay entry count limit exceeded")
                path = "/".join((*parents, entry.name))
                relative_path(path)
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    child = os.open(entry.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                    dir_fd=descriptor)
                    try:
                        visit(child, (*parents, entry.name))
                    finally:
                        os.close(child)
                else:
                    _require(stat.S_ISREG(info.st_mode), "capsule contains a symlink or nonregular file")
                    found.add(path)
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        visit(descriptor, ())
    finally:
        os.close(descriptor)
    return found


def _source_roles(document: dict) -> dict[str, str]:
    validate_schema(document, "language_relation_input_v0.schema.json")
    roles = {}
    for source in document["sources"]:
        carrier = source["content"]
        if carrier["kind"] != "package_path":
            continue
        locator = carrier["path"]
        relative_path(locator)
        _require(locator != "input.json", "source locator collides with preserved input.json")
        path = "inputs/" + locator
        role = "context" if source["role"] == "context" else "source"
        # One byte carrier may bind multiple distinct source instances.
        roles[path] = "source" if role == "source" or roles.get(path) == "source" else "context"
    _check_paths(["inputs/input.json", *roles])
    return roles


def _trust_locators(config: dict, kind: str) -> list[str]:
    version, fields, _ = TRUST_LAYOUT[kind]
    _require(config.get("schema_version") == version, "unexpected external trust configuration kind")
    names = [row["path"] for field in fields for row in config[field]]
    _require(len(names) <= 128 and len(names) == len(set(names)),
             "duplicate or excessive external trust locators")
    _require("config.json" not in names, "trust record locator collides with preserved config.json")
    _check_paths(["config.json", *names])
    return names


def _trust_snapshot(configurations: dict[str, Path | None], forbidden_root: Path) -> dict[str, bytes]:
    result = {}
    for kind in sorted(TRUST_LAYOUT):
        supplied = configurations[kind]
        if supplied is None:
            continue
        path = _external(Path(supplied), forbidden_root)
        root = path.parent.resolve(strict=True)
        raw = safe_read(root, path.name)
        config = strict_json(raw)
        TRUST_LAYOUT[kind][2].load(path, forbidden_root)
        locators = _trust_locators(config, kind)
        prefix = "premises/" + kind + "/"
        result[prefix + "config.json"] = raw
        references = {ref["path"]: ref["content_sha256"]
                      for key in TRUST_LAYOUT[kind][1] for ref in config[key]}
        for locator in locators:
            _external(root.joinpath(*relative_path(locator)), forbidden_root)
            payload = safe_read(root, locator)
            _require(sha256(payload) == references[locator], "external trust payload changed or digest differs")
            result[prefix + locator] = payload
        _require(safe_read(root, path.name) == raw, "external trust configuration changed while preserving it")
    _bounded_payloads(result)
    return result


def _configurations(trust_config, comparison_trust_config, impact_trust_config) -> dict:
    return {"source": trust_config, "comparison": comparison_trust_config, "impact": impact_trust_config}


def _options(payloads: dict[str, bytes]) -> dict:
    value = strict_json(payloads["runtime/options.json"])
    _require(set(value) == {"schema_version", "with_impact", "trust_kinds"}
             and value["schema_version"] == "language_relation_replay_options_v0"
             and value["with_impact"] is True, "unsupported replay options")
    kinds = value["trust_kinds"]
    _require(isinstance(kinds, list) and all(isinstance(kind, str) for kind in kinds)
             and kinds == sorted(set(kinds)) and set(kinds) <= set(TRUST_LAYOUT),
             "invalid replay trust-kind inventory")
    _require(canonical_bytes(value) == payloads["runtime/options.json"],
             "replay options must use deterministic encoding")
    return value


def _runtime_role(path: str) -> str:
    if path.startswith("evaluator/schemas/"):
        return "schema"
    if path == "evaluator/" + PROFILE_PATH:
        return "profile"
    if path == "evaluator/" + BASELINE_PATH:
        return "reference_inventory"
    return "evaluator" if path.startswith("evaluator/") else "dependency"


def _roles(payloads: dict[str, bytes], runtime_payloads: dict[str, bytes]) -> dict[str, str]:
    _require("inputs/input.json" in payloads and "runtime/options.json" in payloads,
             "capsule input or replay options are missing")
    document = strict_json(payloads["inputs/input.json"])
    roles = {path: _runtime_role(path) for path in runtime_payloads}
    roles.update({"inputs/input.json": "input", "runtime/options.json": "dependency",
                  "core/verification.json": "verification", "core/measurement.json": "measurement",
                  "core/impact.json": "measurement"})
    roles.update(_source_roles(document))
    for kind in _options(payloads)["trust_kinds"]:
        prefix = "premises/" + kind + "/"
        config_path = prefix + "config.json"
        _bound(config_path in payloads, "preserved external trust configuration is missing")
        config = strict_json(payloads[config_path])
        schema = {"source": "language_relation_evidence_v0.schema.json",
                  "comparison": "language_relation_comparison_evidence_v0.schema.json",
                  "impact": "language_relation_impact_evidence_v0.schema.json"}[kind]
        _validate(config, schema)
        roles[config_path] = "reference_inventory"
        for locator in _trust_locators(config, kind):
            roles[prefix + locator] = "reference_inventory"
    _check_paths(roles)
    return roles


def _evaluator(snapshot: dict) -> dict:
    rows = [{"path": path, "content_sha256": sha256(snapshot["payloads"]["evaluator/" + path])}
            for path in EVALUATOR_FILES]
    expected = evaluator_reference()
    _require(sha256(canonical_bytes({"files": rows})) == expected["content_sha256"],
             "trusted evaluator changed during runtime snapshot")
    return expected


def _source_baseline(snapshot: dict) -> dict:
    baseline = strict_json(snapshot["payloads"]["evaluator/" + BASELINE_PATH])
    return {"repository": baseline["repository"],
            "commit_sha": baseline["source_baseline"]["commit"],
            "tree_sha": baseline["source_baseline"]["tree"]}


def _core_bindings(core: dict[str, dict]) -> dict[str, bytes]:
    """Check the recorded artifact relationship, without asserting execution."""
    _require(isinstance(core, dict) and set(core) == set(CORE_NAMES),
             "diagnostic requires all three core artifacts")
    encoded = {}
    for name in CORE_NAMES:
        _require(isinstance(core[name], dict), "core artifact must be an object")
        _validate(core[name], "language_relation_" + name + "_v0.schema.json")
        try:
            encoded[name] = canonical_bytes(core[name])
        except (ValueError, TypeError, RecursionError) as exc:
            raise InputError("core artifact is not encodable JSON") from exc
    verification = {"artifact_id": core["verification"]["verification_id"],
                    "content_sha256": sha256(encoded["verification"])}
    _require(core["measurement"]["verification_refs"] == [verification],
             "verification/measurement artifact binding mismatch")
    _require(core["measurement"]["input_ref"] == core["verification"]["input_ref"] == core["impact"]["input_ref"],
             "core artifacts refer to different input subjects")
    _require(core["measurement"]["profile_ref"] == core["verification"]["profile_ref"] == core["impact"]["profile_ref"],
             "core artifacts refer to different profiles")
    _require(core["measurement"]["evaluator_ref"] == core["verification"]["checker_ref"] == core["impact"]["evaluator_ref"],
             "core artifacts refer to different evaluators")
    impact_refs = {core["impact"]["impact_id"], "lrm04.artifact." + sha256(encoded["impact"])}
    bindings = {}
    for check in core["verification"]["checks"]:
        if check["check_id"].startswith("lrm04.artifact_binding."):
            _require(check["check_id"] not in bindings, "duplicate impact artifact binding check")
            bindings[check["check_id"]] = check
    expected = {_id("lrm04.artifact_binding", {"target_id": row["target_id"]}): row["target_id"]
                for row in core["measurement"]["results"]}
    _require(set(bindings) == set(expected), "impact artifact binding target inventory mismatch")
    for identifier, target in expected.items():
        check = bindings[identifier]
        _require(check["kind"] == "subject_binding" and check["status"] == "completed"
                 and check["result"] == "pass" and check["target_ids"] == [target]
                 and impact_refs <= set(check["evidence_refs"]),
                 "verification does not bind the exact impact artifact for every target")
    return encoded


def _core_objects(payloads: dict[str, bytes], *, input_raw: bytes, evaluator: dict) -> dict[str, dict]:
    _require(set(payloads) == set(CORE_NAMES), "worker did not return all three core artifacts")
    core = {}
    for name in CORE_NAMES:
        _require(isinstance(payloads[name], bytes), "worker artifact must be bytes")
        value = strict_json(payloads[name])
        core[name] = value
    encoded = _core_bindings(core)
    _require(encoded == payloads, "worker artifact is not deterministically encoded")
    document = strict_json(input_raw)
    expected_input = {"artifact_id": document["case_id"], "content_sha256": sha256(input_raw)}
    _require(all(core[name]["input_ref"] == expected_input for name in CORE_NAMES),
             "recomputed artifacts do not bind the preserved input subject")
    _require(core["verification"]["checker_ref"] == evaluator
             and all(core[name]["evaluator_ref"] == evaluator for name in ("measurement", "impact")),
             "recomputed artifacts do not bind the selected evaluator")
    expected_profile = {"profile_id": PROFILE_ID, "content_sha256": PROFILE_SHA256}
    _require(all(core[name]["profile_ref"] == expected_profile for name in CORE_NAMES),
             "recomputed artifacts do not bind the selected profile")
    return core


def build_capsule(input_path: Path, *, package_root: Path | None = None,
                  trust_config: Path | None = None, comparison_trust_config: Path | None = None,
                  impact_trust_config: Path | None = None, implementation_base: dict | None = None) -> dict[str, bytes]:
    """Preserve exact inputs/runtime and actual recomputed deterministic outputs."""
    input_path = Path(input_path)
    root = _root(package_root if package_root is not None else input_path.absolute().parent)
    raw = read_input(input_path, root)
    document = strict_json(raw)
    source_roles = _source_roles(document)
    snapshot = runtime_snapshot()
    evaluator = _evaluator(snapshot)
    payloads = dict(snapshot["payloads"])
    payloads["inputs/input.json"] = raw
    for path in sorted(source_roles):
        payloads[path] = safe_read(root, path.removeprefix("inputs/"), limit=MAX_SOURCE_BYTES)
    configurations = _configurations(trust_config, comparison_trust_config, impact_trust_config)
    payloads.update(_trust_snapshot(configurations, root))
    payloads["runtime/options.json"] = canonical_bytes({
        "schema_version": "language_relation_replay_options_v0", "with_impact": True,
        "trust_kinds": sorted(kind for kind, path in configurations.items() if path is not None)})
    _bounded_payloads(payloads)
    _require(read_input(input_path, root) == raw, "input changed during replay preservation")
    for path in source_roles:
        _require(safe_read(root, path.removeprefix("inputs/"), limit=MAX_SOURCE_BYTES) == payloads[path],
                 "source changed during replay preservation")
    computed = run_core(payloads)
    try:
        _core_objects(computed, input_raw=raw, evaluator=evaluator)
    except (InputError, KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("worker returned invalid deterministic artifacts") from exc
    payloads.update(("core/" + name + ".json", computed[name]) for name in CORE_NAMES)
    _bounded_payloads(payloads)
    roles = _roles(payloads, snapshot["payloads"])
    _require(set(roles) == set(payloads), "capsule closure is incomplete")
    rows = [{"path": path, "role": roles[path], "size_bytes": len(payloads[path]),
             "content_sha256": sha256(payloads[path])} for path in sorted(payloads)]
    manifest = {"schema_version": "language_relation_manifest_v0",
                "artifact_kind": "language_relation_manifest", "provenance": "measurement_package",
                "manifest_path": "manifest.json", "source_baseline": _source_baseline(snapshot),
                "implementation_base": deepcopy(implementation_base),
                "profile_ref": {"profile_id": PROFILE_ID, "content_sha256": PROFILE_SHA256},
                "evaluator_ref": evaluator, "payloads": rows,
                "replay": {"mode": "offline_deterministic", "entrypoint": ENTRYPOINT,
                           "deterministic_payload_paths": list(CORE_PATHS),
                           "receipt_path": "replay_receipt.json", "model_calls": False,
                           "dependencies": sorted(snapshot["dependencies"], key=lambda row: row["name"])},
                "authority_effect": "none", "release_authority_activation": False}
    manifest["manifest_id"] = "lrm06.manifest." + sha256(canonical_bytes(manifest))[:48]
    _validate(manifest, MANIFEST_SCHEMA)
    manifest_raw = canonical_bytes(manifest)
    _require(len(manifest_raw) <= MAX_JSON_BYTES
             and sum(map(len, payloads.values())) + len(manifest_raw) <= MAX_TOTAL_BYTES,
             "complete replay capsule byte limit exceeded")
    payloads["manifest.json"] = manifest_raw
    return payloads


def diagnostic_projection(core: dict[str, dict]) -> dict:
    """Retain complete measurement/impact structures and exact core references."""
    encoded = _core_bindings(core)
    value = {"schema_version": "language_relation_replay_diagnostic_v0",
             "artifact_kind": "language_relation_replay_diagnostic",
             "measurement": deepcopy(core["measurement"]), "impact": deepcopy(core["impact"]),
             "authority_effect": "none", "release_authority_activation": False}
    for name, field in (("verification", "verification_id"), ("measurement", "measurement_id"),
                        ("impact", "impact_id")):
        value[name + "_ref"] = {"artifact_id": core[name][field],
                                 "content_sha256": sha256(encoded[name])}
    _validate(value, DIAGNOSTIC_SCHEMA)
    _require(len(canonical_bytes(value)) <= MAX_DIAGNOSTIC_BYTES, "diagnostic output byte limit exceeded")
    return value


def diagnostic_markdown(diagnostic: dict) -> bytes:
    """A complete structured diagnostic, not a lossy graph or semantic PASS."""
    _validate(diagnostic, DIAGNOSTIC_SCHEMA)
    for name, field in (("measurement", "measurement_id"), ("impact", "impact_id")):
        expected = {"artifact_id": diagnostic[name][field],
                    "content_sha256": sha256(canonical_bytes(diagnostic[name]))}
        _require(diagnostic[name + "_ref"] == expected, "diagnostic embedded artifact reference mismatch")
    measurement, impact = diagnostic["measurement"], diagnostic["impact"]
    _require(measurement["verification_refs"] == [diagnostic["verification_ref"]],
             "diagnostic verification reference mismatch")
    _require(all(measurement[field] == impact[field]
                 for field in ("input_ref", "profile_ref", "evaluator_ref")),
             "diagnostic measurement/impact subject or evaluator mismatch")
    raw = canonical_bytes(diagnostic)
    _require(len(raw) <= MAX_DIAGNOSTIC_BYTES, "diagnostic output byte limit exceeded")
    header = ("# Language relation replay diagnostic\n\n"
              "The complete recomputed measurement and impact records follow. "
              "Their status axes, representation bases, claim scopes, unresolved "
              "states, witnesses and joint relations are retained unchanged.\n\n"
              "Replay equality concerns deterministic bytes. It does not establish "
              "source truth, relation preservation, observed consequences or release authority.\n\n"
              "The separate replay receipt records this execution's outcome.\n\n```json\n")
    return header.encode("utf-8") + raw + b"```\n"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _receipt(expected: str, actual: str, snapshot: dict, evaluator: dict) -> dict:
    return {"schema_version": "language_relation_replay_receipt_v0",
            "artifact_kind": "language_relation_replay_receipt", "receipt_id": "lrm06.replay." + uuid4().hex,
            "started_at": _utc_now(), "finished_at": _utc_now(),
            "manifest": {"expected_sha256": expected, "actual_sha256": actual, "manifest_id": None},
            "evaluator_ref": deepcopy(evaluator), "runner_ref": deepcopy(snapshot["runner_ref"]),
            "runtime": deepcopy(snapshot["runtime"]),
            "checks": [{"check_id": name, "status": "not_run", "result": None,
                        "reason": "Check not reached."} for name in CHECK_IDS],
            "artifacts": [], "outcome": "blocked", "reproduction_status": "not_tested",
            "model_calls": False, "authority_effect": "none", "release_authority_activation": False}


def _check(receipt: dict, name: str, result: str | None, reason: str | None = None,
           *, status: str = "completed") -> None:
    row = next(row for row in receipt["checks"] if row["check_id"] == name)
    row.update(status=status, result=result, reason=reason)


def _finish(receipt: dict, payloads: dict[str, bytes] | None = None) -> dict:
    receipt["finished_at"] = _utc_now()
    _validate(receipt, RECEIPT_SCHEMA)
    result = dict(payloads or {})
    result["replay_receipt.json"] = canonical_bytes(receipt)
    return {"receipt": receipt, "payloads": result}


def _capture_capsule(root: Path, manifest: dict, manifest_raw: bytes, snapshot: dict) -> dict[str, bytes]:
    rows = manifest["payloads"]
    names = [row["path"] for row in rows]
    _require(len(rows) <= MAX_PAYLOADS and len(names) == len(set(names)),
             "duplicate or excessive manifest payloads")
    _check_paths(["manifest.json", *names])
    _bound(names == sorted(names), "manifest payload inventory is not ordered by path")
    _require(all(row["size_bytes"] <= _limit(row["path"]) for row in rows)
             and sum(row["size_bytes"] for row in rows) + len(manifest_raw) <= MAX_TOTAL_BYTES,
             "declared capsule exceeds replay resource bounds")
    _bound(_scan(root) == set(names) | {"manifest.json"}, "capsule has missing or undeclared files")
    payloads = {}
    for row in rows:
        try:
            raw = safe_read(root, row["path"], limit=_limit(row["path"]))
        except FileNotFoundError as exc:
            raise _BindingFailure("manifest payload is missing") from exc
        _bound(len(raw) == row["size_bytes"] and sha256(raw) == row["content_sha256"],
               "manifest payload size/digest mismatch: " + row["path"])
        payloads[row["path"]] = raw
    _bounded_payloads(payloads)
    roles = _roles(payloads, snapshot["payloads"])
    _bound(set(roles) == set(payloads), "capsule has a missing or unrelated closure member")
    _bound(all(roles[row["path"]] == row["role"] for row in rows), "manifest payload role mismatch")
    _bound(safe_read(root, "manifest.json") == manifest_raw, "manifest changed while reading capsule")
    return payloads


def replay_capsule(capsule_root: Path, *, expected_manifest_sha256: str,
                   trust_config: Path | None = None, comparison_trust_config: Path | None = None,
                   impact_trust_config: Path | None = None) -> dict:
    """Return an execution receipt and actual replay diagnostics, never authority."""
    _require(isinstance(expected_manifest_sha256, str)
             and re.fullmatch(r"[0-9a-f]{64}", expected_manifest_sha256) is not None,
             "an independently selected lowercase manifest SHA-256 is required")
    root = _root(Path(capsule_root))
    try:
        manifest_raw = safe_read(root, "manifest.json")
    except FileNotFoundError as exc:
        raise InputError("capsule manifest is missing") from exc
    manifest = strict_json(manifest_raw)
    _validate(manifest, MANIFEST_SCHEMA)
    snapshot = runtime_snapshot()
    evaluator = _evaluator(snapshot)
    receipt = _receipt(expected_manifest_sha256, sha256(manifest_raw), snapshot, evaluator)
    current_check = "manifest_binding"
    try:
        _bound(sha256(manifest_raw) == expected_manifest_sha256, "selected manifest digest mismatch")
        _bound(manifest["provenance"] == "measurement_package", "synthetic contract example is not a replay package")
        receipt["manifest"]["manifest_id"] = manifest["manifest_id"]
        _check(receipt, current_check, "pass")

        current_check = "payload_integrity"
        payloads = _capture_capsule(root, manifest, manifest_raw, snapshot)
        _check(receipt, current_check, "pass")

        current_check = "evaluator_binding"
        expected_evaluator = {path: raw for path, raw in snapshot["payloads"].items()
                              if path.startswith("evaluator/")}
        actual_evaluator = {path: raw for path, raw in payloads.items() if path.startswith("evaluator/")}
        _bound(actual_evaluator == expected_evaluator, "preserved evaluator differs from trusted installed closure")
        _bound(manifest["evaluator_ref"] == evaluator, "declared evaluator identity mismatch")
        _bound(manifest["profile_ref"] == {"profile_id": PROFILE_ID, "content_sha256": PROFILE_SHA256},
               "declared profile identity mismatch")
        _bound(manifest["source_baseline"] == _source_baseline(snapshot), "historical source baseline mismatch")
        _bound(manifest["replay"]["entrypoint"] == ENTRYPOINT
               and manifest["replay"]["deterministic_payload_paths"] == list(CORE_PATHS),
               "unsupported entrypoint or deterministic output inventory")
        _check(receipt, current_check, "pass")

        current_check = "dependency_binding"
        expected_dependencies = {path: raw for path, raw in snapshot["payloads"].items()
                                 if path.startswith("dependencies/")}
        actual_dependencies = {path: raw for path, raw in payloads.items() if path.startswith("dependencies/")}
        _bound(actual_dependencies == expected_dependencies, "preserved dependencies differ from trusted installed closure")
        _bound(manifest["replay"]["dependencies"] == sorted(snapshot["dependencies"], key=lambda row: row["name"]),
               "declared dependency identities mismatch")
        _check(receipt, current_check, "pass")

        current_check = "runtime_binding"
        _bound(payloads["runtime/environment.json"] == snapshot["payloads"]["runtime/environment.json"],
               "declared Python/runtime/runner identity mismatch")
        _check(receipt, current_check, "pass")

        current_check = "external_trust"
        configurations = _configurations(trust_config, comparison_trust_config, impact_trust_config)
        _bound(sorted(kind for kind, path in configurations.items() if path is not None)
               == _options(payloads)["trust_kinds"], "missing or extra independently selected trust configuration")
        try:
            selected = _trust_snapshot(configurations, root)
        except (InputError, OSError, KeyError) as exc:
            raise _BindingFailure("independent external trust cannot be bound: " + str(exc)[:300]) from exc
        preserved = {path: raw for path, raw in payloads.items() if path.startswith("premises/")}
        _bound(selected == preserved, "independently selected trust differs from preserved custody copies")
        _check(receipt, current_check, "pass")
    except _BindingFailure as exc:
        _check(receipt, current_check, "fail", str(exc))
        return _finish(receipt)

    try:
        # Only input/runtime/premise bytes reach the worker. Stored reports are
        # comparison expectations and are never given to the measurement core.
        worker_payloads = {path: raw for path, raw in payloads.items() if not path.startswith("core/")}
        recomputed = run_core(worker_payloads)
        try:
            core = _core_objects(recomputed, input_raw=payloads["inputs/input.json"], evaluator=evaluator)
            diagnostic = diagnostic_projection(core)
        except (InputError, KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("worker returned invalid deterministic artifacts") from exc
        outputs = {name + ".json": recomputed[name] for name in CORE_NAMES}
        outputs["diagnostic.json"] = canonical_bytes(diagnostic)
        outputs["diagnostic.md"] = diagnostic_markdown(diagnostic)
        rows = [{"path": "core/" + name + ".json",
                 "expected_sha256": sha256(payloads["core/" + name + ".json"]),
                 "actual_sha256": sha256(recomputed[name]),
                 "matches": payloads["core/" + name + ".json"] == recomputed[name]} for name in CORE_NAMES]
        receipt["artifacts"] = rows
        receipt["outcome"] = "matched" if all(row["matches"] for row in rows) else "different"
        receipt["reproduction_status"] = "bounded_replay_only" if receipt["outcome"] == "matched" else "not_reproduced"
        _check(receipt, "recomputation", "pass", "All three deterministic artifacts were recomputed from preserved inputs.")
        return _finish(receipt, outputs)
    except (RuntimeError, OSError) as exc:
        receipt["outcome"] = "execution_error"
        receipt["reproduction_status"] = "not_reproduced"
        receipt["artifacts"] = []
        _check(receipt, "recomputation", None, str(exc)[:400] or "Replay execution did not complete.", status="incomplete")
        return _finish(receipt)
