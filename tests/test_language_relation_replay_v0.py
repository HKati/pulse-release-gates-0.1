"""LRM-06 replay, external-premise custody and diagnostic boundary regressions.

Reference representations and synthetic reviews below are test-controller
inputs. The preserved evaluator receives no corpus, oracle or expected labels.
"""

from __future__ import annotations

from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import jsonschema
import pytest
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.language_relation_v0 import replay as R
from tools.language_relation_v0.io import InputError, canonical_bytes, sha256, strict_json


SELF = "tests/test_language_relation_replay_v0.py"
CLI = ROOT / "tools/replay_language_relations_v0.py"
GATE_CLI = ROOT / "PULSE_safe_pack_v0/tools/check_gates.py"
CORE = ("verification", "measurement", "impact")
CHECKS = {"manifest_binding", "payload_integrity", "evaluator_binding",
          "dependency_binding", "runtime_binding", "external_trust", "recomputation"}
RECEIPT_SCHEMA = "language_relation_replay_receipt_v0.schema.json"
DIAGNOSTIC_SCHEMA = "language_relation_diagnostic_v0.schema.json"


def input_case(number=1):
    """Author a selected synthetic input before entering the replay runtime."""
    cases = json.loads((ROOT / "examples/language_relation_measurement_v0/cases.json").read_bytes())["cases"]
    return deepcopy(next(row for row in cases if row["case_id"] == f"LRM_REF_{number:02d}"))


def make_input(directory, number=1, *, value=None, raw=None):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "input.json"
    path.write_bytes(raw if raw is not None else canonical_bytes(input_case(number) if value is None else value))
    return path


def materialize(directory, payloads):
    directory.mkdir()
    for name, raw in payloads.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return directory


def selected_pin(payloads):
    return sha256(payloads["manifest.json"])


def replay_payloads(tmp_path, payloads, **options):
    directory = materialize(tmp_path / "capsule", payloads)
    return R.replay_capsule(directory, expected_manifest_sha256=selected_pin(payloads), **options)


def replace_payload(payloads, name, raw):
    value = dict(payloads)
    value[name] = raw
    manifest = strict_json(value["manifest.json"])
    row = next(row for row in manifest["payloads"] if row["path"] == name)
    row.update(size_bytes=len(raw), content_sha256=sha256(raw))
    value["manifest.json"] = canonical_bytes(manifest)
    return value


def replace_manifest(payloads, change):
    value = dict(payloads)
    manifest = strict_json(value["manifest.json"])
    change(manifest)
    value["manifest.json"] = canonical_bytes(manifest)
    return value


def schema_validator(name):
    schemas = [name, "language_relation_measurement_v0.schema.json",
               "language_relation_impact_v0.schema.json"]
    documents = [strict_json((ROOT / "schemas" / item).read_bytes()) for item in schemas]
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in documents)
    return jsonschema.Draft202012Validator(documents[0], registry=registry)


def assert_receipt(result, outcome):
    receipt = result["receipt"]
    schema_validator(RECEIPT_SCHEMA).validate(receipt)
    assert receipt["outcome"] == outcome
    assert {row["check_id"] for row in receipt["checks"]} == CHECKS
    assert len(receipt["checks"]) == len(CHECKS)
    assert receipt["model_calls"] is False
    assert receipt["authority_effect"] == "none"
    assert receipt["release_authority_activation"] is False
    assert result["payloads"]["replay_receipt.json"] == canonical_bytes(receipt)
    if outcome in {"matched", "different"}:
        assert {"verification.json", "measurement.json", "impact.json", "diagnostic.json", "diagnostic.md"} <= set(result["payloads"])
        assert all(row["status"] == "completed" and row["result"] == "pass" for row in receipt["checks"])
        assert len(receipt["artifacts"]) == 3
        assert any(not row["matches"] for row in receipt["artifacts"]) == (outcome == "different")
    else:
        assert receipt["artifacts"] == []
        assert not ({"verification.json", "measurement.json", "impact.json", "diagnostic.json"} & set(result["payloads"]))
    return receipt


def no_recomputation(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("binding failure reached evaluator execution")
    monkeypatch.setattr(R, "run_core", forbidden)


@pytest.fixture(scope="module")
def capsule_payloads(tmp_path_factory):
    source = tmp_path_factory.mktemp("lrm06_source")
    path = make_input(source)
    return R.build_capsule(path, package_root=source)


@pytest.fixture(scope="module")
def matched_result(tmp_path_factory, capsule_payloads):
    directory = materialize(tmp_path_factory.mktemp("lrm06_baseline") / "capsule", capsule_payloads)
    result = R.replay_capsule(directory, expected_manifest_sha256=selected_pin(capsule_payloads))
    assert_receipt(result, "matched")
    return result


@pytest.fixture(scope="module")
def trusted_capsule(tmp_path_factory):
    # These synthetic external acceptance records belong to the test controller.
    spec = importlib.util.spec_from_file_location(
        "lrm06_synthetic_impact_fixtures", ROOT / "tests/test_language_relation_impact_v0.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    directory = tmp_path_factory.mktemp("lrm06_external_premises")
    fixture = module.support_fixture(directory)
    options = {"trust_config": fixture["source_config"],
               "comparison_trust_config": fixture["comparison_config"],
               "impact_trust_config": fixture["impact_config"]}
    payloads = R.build_capsule(fixture["input_path"], package_root=fixture["package"], **options)
    return {"payloads": payloads, "options": options}


def test_capsule_closes_manifest_payload_inventory_and_preserves_input(capsule_payloads):
    manifest = strict_json(capsule_payloads["manifest.json"])
    schema = strict_json((ROOT / "schemas/language_relation_manifest_v0.schema.json").read_bytes())
    jsonschema.Draft202012Validator(schema).validate(manifest)
    paths = [row["path"] for row in manifest["payloads"]]
    assert paths == sorted(paths)
    assert len(paths) == len(set(paths))
    assert set(paths) == set(capsule_payloads) - {"manifest.json"}
    assert "replay_receipt.json" not in capsule_payloads
    assert manifest["replay"]["deterministic_payload_paths"] == [
        "core/impact.json", "core/measurement.json", "core/verification.json"]
    assert manifest["replay"]["entrypoint"] == "evaluator/tools/replay_language_relations_v0.py"
    assert manifest["replay"]["model_calls"] is False
    assert manifest["authority_effect"] == "none"
    assert manifest["release_authority_activation"] is False
    for row in manifest["payloads"]:
        raw = capsule_payloads[row["path"]]
        assert row["size_bytes"] == len(raw)
        assert row["content_sha256"] == sha256(raw)
    assert capsule_payloads["inputs/input.json"] == canonical_bytes(input_case())
    assert all(not name.endswith(("/expected.json", "/cases.json", "/contract_examples.json"))
               for name in capsule_payloads)


def test_actual_replay_recomputes_all_three_core_artifacts(matched_result, capsule_payloads):
    receipt = assert_receipt(matched_result, "matched")
    assert receipt["reproduction_status"] == "bounded_replay_only"
    for name in CORE:
        assert matched_result["payloads"][name + ".json"] == capsule_payloads["core/" + name + ".json"]
    report = strict_json(matched_result["payloads"]["measurement.json"])
    assert report["results"][0]["relation_state"] == "PRESERVED"
    assert report["results"][0]["claim_scope"] == "candidate_structures"
    assert report["status_axes"]["reproduction_status"] == "not_tested"


def test_rehashed_stored_report_cannot_substitute_for_actual_recomputation(tmp_path, capsule_payloads, monkeypatch):
    report = strict_json(capsule_payloads["core/measurement.json"])
    report["results"][0]["reason"] = "Synthetic tampered stored explanation."
    payloads = replace_payload(capsule_payloads, "core/measurement.json", canonical_bytes(report))
    actual_run = R.run_core
    calls = []
    def counted(*args, **kwargs):
        calls.append(True)
        return actual_run(*args, **kwargs)
    monkeypatch.setattr(R, "run_core", counted)
    result = replay_payloads(tmp_path, payloads)
    assert_receipt(result, "different")
    assert calls == [True]
    assert result["payloads"]["measurement.json"] == capsule_payloads["core/measurement.json"]
    assert strict_json(result["payloads"]["measurement.json"])["results"][0]["reason"] != report["results"][0]["reason"]


def test_rehashed_changed_input_recomputes_a_changed_relation(tmp_path, capsule_payloads):
    payloads = replace_payload(capsule_payloads, "inputs/input.json", canonical_bytes(input_case(3)))
    result = replay_payloads(tmp_path, payloads)
    assert_receipt(result, "different")
    measurement = strict_json(result["payloads"]["measurement.json"])
    assert measurement["results"][0]["relation_state"] == "CHANGED"
    assert measurement["input_ref"]["content_sha256"] == sha256(payloads["inputs/input.json"])


@pytest.mark.parametrize("number,state", [(3, "CHANGED"), (19, "UNDETERMINED")])
def test_matched_replay_is_not_a_preservation_or_semantic_pass(tmp_path, number, state):
    source = tmp_path / "source"
    payloads = R.build_capsule(make_input(source, number), package_root=source)
    result = replay_payloads(tmp_path, payloads)
    assert_receipt(result, "matched")
    report = strict_json(result["payloads"]["measurement.json"])
    assert report["results"][0]["relation_state"] == state
    assert report["results"][0]["representation_basis"] == "candidate_only"
    assert report["results"][0]["claim_scope"] == "candidate_structures"


def test_receipt_identity_changes_without_touching_the_original_core(tmp_path, capsule_payloads, matched_result):
    directory = materialize(tmp_path / "capsule", capsule_payloads)
    before = {name: (directory / name).read_bytes() for name in capsule_payloads}
    again = R.replay_capsule(directory, expected_manifest_sha256=selected_pin(capsule_payloads))
    receipt = assert_receipt(again, "matched")
    assert receipt["receipt_id"] != matched_result["receipt"]["receipt_id"]
    assert (receipt["started_at"], receipt["finished_at"]) != (
        matched_result["receipt"]["started_at"], matched_result["receipt"]["finished_at"])
    assert {name: (directory / name).read_bytes() for name in capsule_payloads} == before
    for name in CORE:
        assert again["payloads"][name + ".json"] == matched_result["payloads"][name + ".json"]


def test_expected_manifest_pin_is_an_explicit_independent_argument(tmp_path, capsule_payloads, monkeypatch):
    directory = materialize(tmp_path / "capsule", capsule_payloads)
    no_recomputation(monkeypatch)
    result = R.replay_capsule(directory, expected_manifest_sha256="0" * 64)
    receipt = assert_receipt(result, "blocked")
    assert receipt["manifest"]["expected_sha256"] != receipt["manifest"]["actual_sha256"]
    assert receipt["reproduction_status"] == "not_tested"


@pytest.mark.parametrize("pin", ["", "a" * 63, "a" * 65, "A" * 64, "not-a-digest"])
def test_malformed_external_pin_is_invalid_input(tmp_path, capsule_payloads, pin):
    directory = materialize(tmp_path / "capsule", capsule_payloads)
    with pytest.raises(InputError):
        R.replay_capsule(directory, expected_manifest_sha256=pin)


@pytest.mark.parametrize("name", ["inputs/input.json", "core/measurement.json", "runtime/options.json"])
def test_payload_byte_tampering_blocks_before_evaluator(tmp_path, capsule_payloads, monkeypatch, name):
    payloads = dict(capsule_payloads)
    payloads[name] += b" "
    no_recomputation(monkeypatch)
    assert_receipt(replay_payloads(tmp_path, payloads), "blocked")


@pytest.mark.parametrize("kind", ["evaluator", "profile", "schema", "dependency", "runtime"])
def test_rehashing_runtime_material_cannot_select_untrusted_code(tmp_path, capsule_payloads, monkeypatch, kind):
    if kind == "evaluator":
        path = "evaluator/tools/language_relation_v0/impact.py"
        raw = capsule_payloads[path] + b"\n# changed evaluator identity\n"
    elif kind == "profile":
        path = "evaluator/contracts/language_relation_profile_v0.json"
        raw = capsule_payloads[path] + b" "
    elif kind == "schema":
        path = "evaluator/schemas/language_relation_measurement_v0.schema.json"
        raw = capsule_payloads[path] + b" "
    elif kind == "dependency":
        path = next(p for p in capsule_payloads if p.startswith("dependencies/") and p.endswith(".py"))
        raw = capsule_payloads[path] + b"\n# changed dependency identity\n"
    else:
        path = "runtime/environment.json"
        value = strict_json(capsule_payloads[path])
        value["runtime"]["version"] = "0.0.0"
        raw = canonical_bytes(value)
    payloads = replace_payload(capsule_payloads, path, raw)
    no_recomputation(monkeypatch)
    assert_receipt(replay_payloads(tmp_path, payloads), "blocked")


@pytest.mark.parametrize("kind", ["evaluator_version", "evaluator_digest", "dependency_version", "entrypoint"])
def test_manifest_cannot_redirect_evaluator_or_version(tmp_path, capsule_payloads, monkeypatch, kind):
    def alter(manifest):
        if kind == "evaluator_version":
            manifest["evaluator_ref"]["version"] = "unselected-version"
        elif kind == "evaluator_digest":
            manifest["evaluator_ref"]["content_sha256"] = "0" * 64
        elif kind == "dependency_version":
            manifest["replay"]["dependencies"][0]["version"] = "unselected-version"
        else:
            manifest["replay"]["entrypoint"] = "evaluator/tools/unselected.py"
    payloads = replace_manifest(capsule_payloads, alter)
    no_recomputation(monkeypatch)
    try:
        result = replay_payloads(tmp_path, payloads)
    except InputError:
        assert kind == "entrypoint"
    else:
        assert_receipt(result, "blocked")


@pytest.mark.parametrize("fault", ["missing", "undeclared", "removed_from_manifest"])
def test_payload_inventory_must_be_complete_and_exact(tmp_path, capsule_payloads, monkeypatch, fault):
    payloads = dict(capsule_payloads)
    if fault == "missing":
        payloads.pop("evaluator/tools/language_relation_v0/impact.py")
    elif fault == "undeclared":
        payloads["unexpected.txt"] = b"unselected bytes"
    else:
        payloads = replace_manifest(payloads, lambda m: m["payloads"].__setitem__(
            slice(None), [r for r in m["payloads"] if r["path"] != "evaluator/tools/language_relation_v0/impact.py"]))
        payloads.pop("evaluator/tools/language_relation_v0/impact.py")
    no_recomputation(monkeypatch)
    assert_receipt(replay_payloads(tmp_path, payloads), "blocked")


@pytest.mark.parametrize("fault", ["duplicate_path", "traversal", "absolute", "backslash", "receipt_payload", "self_payload"])
def test_manifest_rejects_ambiguous_or_escaping_payload_inventory(tmp_path, capsule_payloads, fault):
    def alter(manifest):
        row = deepcopy(manifest["payloads"][0])
        names = {"traversal": "../outside", "absolute": "/outside", "backslash": "inputs\\outside",
                 "receipt_payload": "replay_receipt.json", "self_payload": "manifest.json"}
        if fault != "duplicate_path":
            row["path"] = names[fault]
        manifest["payloads"].append(row)
    payloads = replace_manifest(capsule_payloads, alter)
    with pytest.raises(InputError):
        replay_payloads(tmp_path, payloads)


@pytest.mark.parametrize("raw", [b'{"x":1,"x":2}', b'{"x":NaN}', b'[]', b'{', b'\xef\xbb\xbf{}'])
def test_manifest_requires_strict_json_object(tmp_path, capsule_payloads, raw):
    payloads = dict(capsule_payloads)
    payloads["manifest.json"] = raw
    with pytest.raises(InputError):
        replay_payloads(tmp_path, payloads)


@pytest.mark.parametrize("fault", ["file_symlink", "directory_symlink", "fifo"])
def test_capsule_cannot_read_linked_or_nonregular_payloads(tmp_path, capsule_payloads, fault):
    directory = materialize(tmp_path / "capsule", capsule_payloads)
    if fault == "directory_symlink":
        original = directory / "inputs"
        external = tmp_path / "outside-inputs"
        original.rename(external)
        original.symlink_to(external, target_is_directory=True)
    else:
        path = directory / "inputs/input.json"
        raw = path.read_bytes()
        path.unlink()
        if fault == "file_symlink":
            external = tmp_path / "outside-input.json"
            external.write_bytes(raw)
            path.symlink_to(external)
        else:
            os.mkfifo(path)
    with pytest.raises(InputError):
        R.replay_capsule(directory, expected_manifest_sha256=selected_pin(capsule_payloads))


def test_package_path_source_bytes_and_locator_are_preserved_exactly(tmp_path):
    source = tmp_path / "source"
    value = input_case()
    row = value["sources"][0]
    raw = row["content"]["text"].encode("utf-8")
    row["content"] = {"kind": "package_path", "path": "communications/original.txt"}
    path = make_input(source, value=value)
    (source / "communications").mkdir()
    (source / "communications/original.txt").write_bytes(raw)
    payloads = R.build_capsule(path, package_root=source)
    assert payloads["inputs/communications/original.txt"] == raw
    assert payloads["inputs/input.json"] == path.read_bytes()
    shutil.rmtree(source)
    assert_receipt(replay_payloads(tmp_path, payloads), "matched")


def test_input_bytes_are_not_silently_canonicalized(tmp_path):
    value = input_case()
    raw = json.dumps(value, ensure_ascii=False, indent=4).encode("utf-8")
    source = tmp_path / "source"
    path = make_input(source, raw=raw)
    payloads = R.build_capsule(path, package_root=source)
    assert payloads["inputs/input.json"] == raw
    assert strict_json(payloads["core/measurement.json"])["input_ref"]["content_sha256"] == sha256(raw)


def test_source_locator_cannot_collide_with_preserved_input(tmp_path):
    value = input_case()
    value["sources"][0]["content"] = {"kind": "package_path", "path": "input.json"}
    source = tmp_path / "source"
    path = make_input(source, value=value)
    with pytest.raises(InputError):
        R.build_capsule(path, package_root=source)


def test_snapshot_does_not_read_or_package_oracle_or_reference_annotations(tmp_path, monkeypatch):
    source = tmp_path / "source"
    path = make_input(source)
    original_read_bytes = Path.read_bytes
    original_read_text = Path.read_text
    def check(candidate):
        assert candidate.name not in {"expected.json", "cases.json", "contract_examples.json"}
    def guarded_bytes(candidate):
        check(candidate)
        return original_read_bytes(candidate)
    def guarded_text(candidate, *args, **kwargs):
        check(candidate)
        return original_read_text(candidate, *args, **kwargs)
    monkeypatch.setattr(Path, "read_bytes", guarded_bytes)
    monkeypatch.setattr(Path, "read_text", guarded_text)
    payloads = R.build_capsule(path, package_root=source)
    assert_receipt(replay_payloads(tmp_path, payloads), "matched")


def test_exact_external_source_comparison_and_impact_premises_replay(tmp_path, trusted_capsule):
    result = replay_payloads(tmp_path, trusted_capsule["payloads"], **trusted_capsule["options"])
    assert_receipt(result, "matched")
    report = strict_json(result["payloads"]["measurement.json"])
    assert report["results"][0]["representation_basis"] == "accepted_reference"
    assert report["results"][0]["claim_scope"] == "reference_interpretation"
    assert report["impacts"]
    assert report["support"] is not None
    assert report["support"]["grounded_claim_ids"]


@pytest.mark.parametrize("missing", ["trust_config", "comparison_trust_config", "impact_trust_config", "all"])
def test_preserved_premises_do_not_bootstrap_external_acceptance(tmp_path, trusted_capsule, monkeypatch, missing):
    options = dict(trusted_capsule["options"])
    if missing == "all":
        options.clear()
    else:
        options.pop(missing)
    no_recomputation(monkeypatch)
    assert_receipt(replay_payloads(tmp_path, trusted_capsule["payloads"], **options), "blocked")


@pytest.mark.parametrize("kind", ["source", "comparison", "impact"])
def test_custody_copy_inside_entire_capsule_cannot_be_external_config(tmp_path, trusted_capsule, monkeypatch, kind):
    payloads = trusted_capsule["payloads"]
    directory = materialize(tmp_path / "capsule", payloads)
    options = dict(trusted_capsule["options"])
    option = {"source": "trust_config", "comparison": "comparison_trust_config", "impact": "impact_trust_config"}[kind]
    options[option] = directory / "premises" / kind / "config.json"
    no_recomputation(monkeypatch)
    try:
        result = R.replay_capsule(directory, expected_manifest_sha256=selected_pin(payloads), **options)
    except InputError:
        pass
    else:
        assert_receipt(result, "blocked")


def relocated_trust(tmp_path, original):
    options = {}
    for option, path in original.items():
        target = tmp_path / option
        shutil.copytree(path.parent, target)
        options[option] = target / path.name
    return options


def test_independently_supplied_external_premises_can_be_relocated(tmp_path, trusted_capsule):
    options = relocated_trust(tmp_path, trusted_capsule["options"])
    result = replay_payloads(tmp_path, trusted_capsule["payloads"], **options)
    assert_receipt(result, "matched")


@pytest.mark.parametrize("fault", ["config_whitespace", "record_whitespace_rehashed", "symlink"])
def test_external_premise_identity_cannot_drift_from_preserved_bytes(tmp_path, trusted_capsule, monkeypatch, fault):
    options = relocated_trust(tmp_path, trusted_capsule["options"])
    config = options["trust_config"]
    if fault == "config_whitespace":
        config.write_bytes(config.read_bytes() + b" ")
    elif fault == "record_whitespace_rehashed":
        document = strict_json(config.read_bytes())
        row = document["verification_files"][0]
        record = config.parent / row["path"]
        raw = record.read_bytes() + b" "
        record.write_bytes(raw)
        row["content_sha256"] = sha256(raw)
        config.write_bytes(canonical_bytes(document))
    else:
        real = config.with_name("real_config.json")
        config.rename(real)
        config.symlink_to(real.name)
    no_recomputation(monkeypatch)
    try:
        result = replay_payloads(tmp_path, trusted_capsule["payloads"], **options)
    except InputError:
        assert fault == "symlink"
    else:
        assert_receipt(result, "blocked")


def test_unselected_extra_trust_cannot_strengthen_a_candidate_replay(tmp_path, capsule_payloads, trusted_capsule, monkeypatch):
    no_recomputation(monkeypatch)
    assert_receipt(replay_payloads(tmp_path, capsule_payloads,
        trust_config=trusted_capsule["options"]["trust_config"]), "blocked")


def test_evaluator_failure_produces_execution_error_without_fabricated_core(tmp_path, capsule_payloads, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("synthetic child execution failure")
    monkeypatch.setattr(R, "run_core", fail)
    result = replay_payloads(tmp_path, capsule_payloads)
    receipt = assert_receipt(result, "execution_error")
    assert receipt["reproduction_status"] == "not_reproduced"
    check = next(row for row in receipt["checks"] if row["check_id"] == "recomputation")
    assert check["status"] == "incomplete" and check["result"] is None


def test_worker_report_for_another_input_is_execution_error_not_replay_difference(tmp_path, capsule_payloads, monkeypatch):
    from tools.language_relation_v0.impact import measure_impact_bundle
    source = tmp_path / "other-input"
    path = make_input(source, 3)
    other = {name: canonical_bytes(value) for name, value in
             measure_impact_bundle(path, package_root=source).items()}
    monkeypatch.setattr(R, "run_core", lambda *args, **kwargs: other)
    assert_receipt(replay_payloads(tmp_path, capsule_payloads), "execution_error")


@pytest.mark.parametrize("fault", ["missing_artifact", "invalid_json"])
def test_incomplete_worker_output_cannot_publish_partial_success(tmp_path, capsule_payloads, monkeypatch, fault):
    result = {name: capsule_payloads["core/" + name + ".json"] for name in CORE}
    if fault == "missing_artifact":
        result.pop("impact")
    else:
        result["measurement"] = b'{"unfinished":'
    monkeypatch.setattr(R, "run_core", lambda *args, **kwargs: result)
    assert_receipt(replay_payloads(tmp_path, capsule_payloads), "execution_error")


def test_worker_sees_only_preserved_runtime_and_inputs_not_saved_results(capsule_payloads, monkeypatch, tmp_path):
    """Probe the lower-level worker boundary; altered code is not a valid capsule.

    High-level tests separately establish that a rehashed code change is blocked.
    This synthetic worker probe observes its actual import environment and files.
    """
    from tools.language_relation_v0.replay_runtime import run_core
    payloads = dict(capsule_payloads)
    payloads["evaluator/tools/language_relation_v0/impact.py"] = b'''from pathlib import Path
import sys
import jsonschema
import rpds

def measure_impact_bundle(input_path, *, package_root, **kwargs):
    stage = Path(package_root).parent
    data = {
        "isolated": sys.flags.isolated,
        "no_site": sys.flags.no_site,
        "no_bytecode": sys.dont_write_bytecode,
        "private_bytecode_cache": sys.pycache_prefix == str(stage / "bytecode-cache"),
        "stored_core_visible": (stage / "core").exists(),
        "manifest_visible": (stage / "manifest.json").exists(),
        "oracle_visible": (stage / "expected.json").exists(),
        "jsonschema_preserved": Path(jsonschema.__file__).is_relative_to(stage / "dependencies"),
        "rpds_preserved": Path(rpds.__file__).is_relative_to(stage / "dependencies"),
        "input_visible": Path(input_path).is_file(),
    }
    return {name: {"probe": data} for name in ("verification", "measurement", "impact")}
'''
    payloads["expected.json"] = b'{"forged": "oracle"}'
    ambient = tmp_path / "ambient"
    ambient.mkdir()
    (ambient / "sitecustomize.py").write_text('raise RuntimeError("ambient site hook ran")\n')
    monkeypatch.setenv("PYTHONPATH", str(ambient))
    result = run_core(payloads)
    probe = strict_json(result["measurement"])["probe"]
    assert probe == {"isolated": 1, "no_site": 1, "no_bytecode": True,
        "private_bytecode_cache": True,
        "stored_core_visible": False, "manifest_visible": False, "oracle_visible": False,
        "jsonschema_preserved": True, "rpds_preserved": True, "input_visible": True}


@pytest.mark.parametrize("operation", ["socket.socket()", "subprocess.run([sys.executable, '-c', 'pass'])"])
def test_worker_denies_network_and_further_process_execution(capsule_payloads, operation):
    from tools.language_relation_v0.replay_runtime import run_core
    payloads = dict(capsule_payloads)
    # Intentional lower-level synthetic evaluator probe, never accepted by replay_capsule.
    payloads["evaluator/tools/language_relation_v0/impact.py"] = (
        "import socket, subprocess, sys\n"
        "def measure_impact_bundle(*args, **kwargs):\n"
        "    " + operation + "\n"
        "    raise AssertionError('forbidden operation returned')\n"
    ).encode()
    with pytest.raises(RuntimeError, match="network or child execution"):
        run_core(payloads)


@pytest.mark.parametrize("fault", ["directory_symlink", "file_symlink", "sourceless_pyc", "sourceless_pyo"])
def test_runtime_identity_rejects_unbound_stdlib_import_paths(tmp_path, monkeypatch, fault):
    from tools.language_relation_v0 import replay_runtime as runtime
    stdlib = tmp_path / "synthetic-stdlib"
    stdlib.mkdir()
    (stdlib / "ordinary.py").write_bytes(b"BOUND = True\n")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "module.py").write_bytes(b"UNSELECTED = True\n")
    if fault == "directory_symlink":
        (stdlib / "linked_package").symlink_to(outside, target_is_directory=True)
    elif fault == "file_symlink":
        (stdlib / "linked.py").symlink_to(outside / "module.py")
    else:
        suffix = ".pyc" if fault == "sourceless_pyc" else ".pyo"
        (stdlib / ("orphan" + suffix)).write_bytes(b"unbound standalone bytecode")
    original_get_path = runtime.sysconfig.get_path
    def get_path(name, *args, **kwargs):
        return str(stdlib) if name == "stdlib" else original_get_path(name, *args, **kwargs)
    monkeypatch.setattr(runtime.sysconfig, "get_path", get_path)
    with pytest.raises(InputError):
        runtime._runtime_identity()


def test_diagnostic_projection_preserves_full_objects_and_boundaries(matched_result):
    core = {name: strict_json(matched_result["payloads"][name + ".json"]) for name in CORE}
    projection = R.diagnostic_projection(core)
    schema_validator(DIAGNOSTIC_SCHEMA).validate(projection)
    assert projection["measurement"] == core["measurement"]
    assert projection["impact"] == core["impact"]
    for name in CORE:
        assert projection[name + "_ref"]["content_sha256"] == sha256(canonical_bytes(core[name]))
    assert projection["authority_effect"] == "none"
    assert projection["release_authority_activation"] is False
    markdown = R.diagnostic_markdown(projection).decode("utf-8")
    assert "candidate_structures" in markdown and "candidate_only" in markdown
    assert "PRESERVED" in markdown and "none" in markdown


@pytest.mark.parametrize("foreign_artifact", CORE)
def test_diagnostic_projection_rejects_mixed_valid_input_subjects(tmp_path, matched_result, foreign_artifact):
    from tools.language_relation_v0.impact import measure_impact_bundle
    source = tmp_path / "other-input"
    other = measure_impact_bundle(make_input(source, 3), package_root=source)
    core = {name: strict_json(matched_result["payloads"][name + ".json"]) for name in CORE}
    core[foreign_artifact] = other[foreign_artifact]
    with pytest.raises(InputError):
        R.diagnostic_projection(core)


@pytest.mark.parametrize("fault", ["impact_id", "impact_body"])
def test_diagnostic_projection_requires_the_verified_impact_identity(matched_result, fault):
    core = {name: strict_json(matched_result["payloads"][name + ".json"]) for name in CORE}
    if fault == "impact_id":
        core["impact"]["impact_id"] += ".changed"
    else:
        core["impact"]["evidence_config_sha256"] = "0" * 64
    # Both changes keep the same source subject and satisfy the frozen schema.
    # The original verification's impact ID/hash binding must still reject them.
    schema = strict_json((ROOT / "schemas/language_relation_impact_v0.schema.json").read_bytes())
    jsonschema.Draft202012Validator(schema).validate(core["impact"])
    with pytest.raises(InputError):
        R.diagnostic_projection(core)


@pytest.mark.parametrize("fault", ["embedded_measurement", "embedded_impact", "measurement_ref"])
def test_markdown_export_rejects_stale_embedded_artifact_references(matched_result, fault):
    core = {name: strict_json(matched_result["payloads"][name + ".json"]) for name in CORE}
    diagnostic = R.diagnostic_projection(core)
    if fault == "embedded_measurement":
        diagnostic["measurement"]["results"][0]["reason"] = "Changed after projection binding."
    elif fault == "embedded_impact":
        diagnostic["impact"]["impact_id"] += ".changed"
    else:
        diagnostic["measurement_ref"]["content_sha256"] = "0" * 64
    with pytest.raises(InputError):
        R.diagnostic_markdown(diagnostic)


def test_diagnostic_keeps_unresolved_and_joint_impact_structure(tmp_path):
    source = tmp_path / "source"
    payloads = R.build_capsule(make_input(source, 5), package_root=source)
    core = {name: strict_json(payloads["core/" + name + ".json"]) for name in CORE}
    projection = R.diagnostic_projection(core)
    schema_validator(DIAGNOSTIC_SCHEMA).validate(projection)
    assert projection["measurement"]["unresolved"] == core["measurement"]["unresolved"]
    assert projection["measurement"]["witnesses"] == core["measurement"]["witnesses"]
    assert projection["measurement"]["introduced_relations"] == core["measurement"]["introduced_relations"]
    assert projection["impact"] == core["impact"]


@pytest.mark.parametrize("fault", ["omit_check", "duplicate_check", "omit_artifact", "binding_fail",
    "recomputation_not_run", "different_but_all_match", "blocked_with_artifacts",
    "execution_error_with_completed_recompute", "authority", "model_calls"])
def test_receipt_schema_rejects_forged_replay_success(matched_result, fault):
    receipt = deepcopy(matched_result["receipt"])
    if fault == "omit_check":
        receipt["checks"].pop()
    elif fault == "duplicate_check":
        receipt["checks"][-1] = deepcopy(receipt["checks"][0])
    elif fault == "omit_artifact":
        receipt["artifacts"].pop()
    elif fault == "binding_fail":
        receipt["checks"][0].update(result="fail", reason="synthetic failed binding")
    elif fault == "recomputation_not_run":
        check = next(row for row in receipt["checks"] if row["check_id"] == "recomputation")
        check.update(status="not_run", result=None, reason="not executed")
    elif fault == "different_but_all_match":
        receipt.update(outcome="different", reproduction_status="not_reproduced")
    elif fault == "blocked_with_artifacts":
        receipt.update(outcome="blocked", reproduction_status="not_tested")
    elif fault == "execution_error_with_completed_recompute":
        receipt.update(outcome="execution_error", reproduction_status="not_reproduced")
    elif fault == "authority":
        receipt["release_authority_activation"] = True
    else:
        receipt["model_calls"] = True
    assert not schema_validator(RECEIPT_SCHEMA).is_valid(receipt)


@pytest.mark.parametrize("fault", ["authority", "activation", "embedded_authority", "embedded_scope"])
def test_diagnostic_schema_prevents_authority_and_candidate_scope_promotion(matched_result, fault):
    core = {name: strict_json(matched_result["payloads"][name + ".json"]) for name in CORE}
    report = R.diagnostic_projection(core)
    if fault == "authority":
        report["authority_effect"] = "release_allow"
    elif fault == "activation":
        report["release_authority_activation"] = True
    elif fault == "embedded_authority":
        report["measurement"]["status_axes"]["authority_status"] = "release_allow"
    else:
        report["measurement"]["results"][0]["claim_scope"] = "controlled_source_profile"
    assert not schema_validator(DIAGNOSTIC_SCHEMA).is_valid(report)


@pytest.mark.parametrize("gates,expected", [({"fixed_required": True}, 0),
    ({"fixed_required": False}, 1), ({}, 2)])
def test_lrm_artifact_presence_and_content_cannot_change_normative_gate_result(tmp_path, matched_result, gates, expected):
    status = tmp_path / "status.json"
    original = canonical_bytes({"gates": gates})
    status.write_bytes(original)
    command = [sys.executable, str(GATE_CLI), "--status", str(status), "--require", "fixed_required"]
    def evaluate():
        completed = subprocess.run(command, cwd=tmp_path, capture_output=True, timeout=10)
        assert status.read_bytes() == original
        return completed.returncode, completed.stdout, completed.stderr
    baseline = evaluate()
    assert baseline[0] == expected
    diagnostics = tmp_path / "lrm-diagnostics"
    diagnostics.mkdir()
    for name, raw in matched_result["payloads"].items():
        (diagnostics / name).write_bytes(raw)
    assert evaluate() == baseline
    (diagnostics / "measurement.json").write_bytes(canonical_bytes({
        "gates": {"fixed_required": True}, "authority_effect": "release_allow",
        "release_authority_activation": True, "relation_state": "PRESERVED"}))
    assert evaluate() == baseline
    (diagnostics / "replay_receipt.json").write_bytes(b'{"outcome":"matched","broken":')
    assert evaluate() == baseline
    shutil.rmtree(diagnostics)
    assert evaluate() == baseline


def invoke_cli(*args, cwd=None):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=cwd or ROOT,
                          capture_output=True, text=True, timeout=90)


def test_cli_replays_relocated_capsule_without_original_source_path(tmp_path, capsule_payloads):
    directory = materialize(tmp_path / "relocated", capsule_payloads)
    output = tmp_path / "receipt"
    completed = invoke_cli("replay", "--capsule", directory, "--expected-manifest-sha256",
        selected_pin(capsule_payloads), "--output-dir", output, cwd=tmp_path)
    assert completed.returncode == 0, completed.stderr
    assert strict_json((output / "replay_receipt.json").read_bytes())["outcome"] == "matched"
    assert "matched" in completed.stdout
    assert (output / "measurement.json").read_bytes() == capsule_payloads["core/measurement.json"]


def test_cli_pack_prints_manifest_identity_and_refuses_existing_output(tmp_path):
    source = tmp_path / "source"
    path = make_input(source)
    output = tmp_path / "capsule"
    completed = invoke_cli("pack", "--input", path, "--package-root", source, "--output-dir", output)
    assert completed.returncode == 0, completed.stderr
    manifest_hash = sha256((output / "manifest.json").read_bytes())
    assert manifest_hash in completed.stdout
    sentinel = output / "owner.txt"
    sentinel.write_bytes(b"keep owner bytes")
    repeated = invoke_cli("pack", "--input", path, "--package-root", source, "--output-dir", output)
    assert repeated.returncode == 2
    assert sentinel.read_bytes() == b"keep owner bytes"


@pytest.mark.parametrize("fault,exit_code", [("different", 1), ("blocked", 2)])
def test_cli_separates_replay_difference_from_binding_failure(tmp_path, capsule_payloads, fault, exit_code):
    payloads = dict(capsule_payloads)
    if fault == "different":
        report = strict_json(payloads["core/measurement.json"])
        report["results"][0]["reason"] = "Tampered but structurally valid stored result."
        payloads = replace_payload(payloads, "core/measurement.json", canonical_bytes(report))
    directory = materialize(tmp_path / "capsule", payloads)
    pin = "0" * 64 if fault == "blocked" else selected_pin(payloads)
    output = tmp_path / "result"
    completed = invoke_cli("replay", "--capsule", directory, "--expected-manifest-sha256", pin,
                           "--output-dir", output)
    assert completed.returncode == exit_code, completed.stderr
    receipt = strict_json((output / "replay_receipt.json").read_bytes())
    assert receipt["outcome"] == fault


def test_publisher_partial_failure_rolls_back_only_owned_files(tmp_path, monkeypatch):
    from tools.language_relation_v0.replay_publication import publish
    original_open = os.open
    def fail_terminal(path, flags, *args, **kwargs):
        if os.fsdecode(path) == "replay_receipt.json" and flags & os.O_WRONLY:
            raise OSError("synthetic receipt publication failure")
        return original_open(path, flags, *args, **kwargs)
    monkeypatch.setattr(os, "open", fail_terminal)
    owner = tmp_path / "owner.txt"
    owner.write_bytes(b"unrelated owner bytes")
    output = tmp_path / "new-output"
    with pytest.raises(OSError):
        publish(output, {"nested/measurement.json": b"{}\n", "replay_receipt.json": b"{}\n"},
                terminal="replay_receipt.json")
    assert not output.exists()
    assert owner.read_bytes() == b"unrelated owner bytes"


def test_publisher_rejects_symlink_output_without_changing_target(tmp_path):
    from tools.language_relation_v0.replay_publication import publish
    owner = tmp_path / "owner"
    owner.mkdir()
    sentinel = owner / "keep"
    sentinel.write_bytes(b"owner")
    linked = tmp_path / "linked"
    linked.symlink_to(owner, target_is_directory=True)
    with pytest.raises((InputError, FileExistsError)):
        publish(linked, {"replay_receipt.json": b"{}\n"}, terminal="replay_receipt.json")
    assert sentinel.read_bytes() == b"owner"
    assert list(owner.iterdir()) == [sentinel]


def test_replay_module_registered_once_and_preserves_prior_lrm_modules():
    previous = ["tests/test_language_relation_" + name + "_v0.py" for name in
                ("contract", "input_verifier", "comparator", "impact", "candidate_evaluation")]
    for name, expected in (("tools-tests.list", 192), ("pytest-tests.list", 45)):
        entries = [line.split("#", 1)[0].strip() for line in (ROOT / "ci" / name).read_text().splitlines()]
        entries = [line for line in entries if line]
        assert len(entries) == len(set(entries)) == expected
        assert entries.count(SELF) == 1
        assert all(entries.count(path) == 1 for path in previous)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
