"""Rebuild the two selected B2 requests from original bytes with the v0 data APIs."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

BASE = "3bfd068d1bfd2fa8116004dd1b495940c45e41c3"
RUNTIME = "preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6"
NATIVE_INPUTS = "6c6eb0531a667826919ddefa9f8c9c0a40d9ad9160c43c876f7324c8cd32f172"
OWNER_ZIP = "1a8c5777e3b70e1890bca5d0eac01d1fa50ab25803da18c17ae7bf344e213080"
PHASE_PINS = {
    "worker": "b1b4cafeacb5e14c6599eb18dc24c44ebc97969c11e829545b147109c0314ca7",
    "collector": "0de29b36668705e0fc4c4edabac78f80654171ee0c481c83eff6630616b93385",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(comparison, message):
    if not comparison:
        raise ValueError(message)


def member(raw, name):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(archive.namelist().count(name) == 1, f"Missing or duplicate member: {name}")
        return archive.read(name)


def git_bytes(repo, path):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo),
                                    "cat-file", "blob", BASE + ":" + path])


def original_members(repo, carrier, members):
    raw = git_bytes(repo, carrier["path"])
    require(len(raw) == carrier["size_bytes"] and digest(raw) == carrier["sha256"], carrier["path"])
    parts = []
    for row in members:
        part = member(raw, row["member"])
        require(len(part) == row["size_bytes"] and digest(part) == row["sha256"], row["member"])
        parts.append(part)
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("repository", "records", "capsule", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    repo = args.repository.resolve(strict=True)
    records = args.records
    os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_OPTIONAL_LOCKS="0")
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    require(head == BASE, "Use the trusted baseline checkout at " + BASE)

    inputs = (records / "native_inputs.json").read_bytes()
    require(digest(inputs) == NATIVE_INPUTS, "Native input manifest digest mismatch")
    inputs = json.loads(inputs)
    historical = inputs["source_inventory"]
    inventory = git_bytes(repo, historical["path"])
    require(digest(inventory) == historical["sha256"], "Historical source inventory digest mismatch")
    inventory = json.loads(inventory)
    native = inventory["original_native_inputs"]
    entry = inventory["static_entry"]
    launcher, = original_members(repo, native["carrier"], [native["members"][0]])
    first_entry, second_entry = original_members(repo, entry["build_carrier"], entry["members"])
    require(first_entry == second_entry, "The preserved entry builds differ")

    pins = inputs["original_control_sha256"]
    raw_capsule = args.capsule.read_bytes()
    if digest(raw_capsule) == OWNER_ZIP:
        raw_capsule = member(raw_capsule, "runtime_capsule.zip")
    require(digest(raw_capsule) == pins["capsule"], "Selected capsule digest mismatch")
    controls = {"capsule": raw_capsule}
    for name in ("runtime-selection", "operator-selection", "bootstrap-selection", "bootstrap-plan"):
        path = RUNTIME + "/" + name.replace("-", "_") + ".json"
        controls[name] = git_bytes(repo, path)
        require(digest(controls[name]) == pins[name], "Original control digest mismatch: " + name)

    # Only verifier code from the trusted checkout is imported. Archived ELF files stay bytes.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(repo / "tools"))
    import required_gate_idempotence_containment_v0 as containment

    bootstrap_args = {"repository_root": repo}
    for name in ("runtime-selection", "operator-selection", "capsule", "bootstrap-selection"):
        key = name.replace("-", "_")
        bootstrap_args[key + "_bytes"] = controls[name]
        bootstrap_args["expected_" + key + "_sha256"] = pins[name]
    prepared_bootstrap = containment.bootstrap.prepare_bootstrap(**bootstrap_args)
    containment.bootstrap.verify_bootstrap_plan(plan_bytes=controls["bootstrap-plan"],
        expected_plan_sha256=pins["bootstrap-plan"], **bootstrap_args)

    args.output.mkdir()
    requests = {}
    prepared = {}
    for phase, pin in PHASE_PINS.items():
        selection = (records / (phase + "_selection.json")).read_bytes()
        prepared[phase] = containment.prepare_containment(
            bootstrap_prepared=prepared_bootstrap, expected_bootstrap_plan_sha256=pins["bootstrap-plan"],
            selection_bytes=selection, expected_selection_sha256=pin,
            launcher_bytes=launcher, entry_bytes=first_entry)
        request = prepared[phase].request_bytes
        request_name = phase + "_request.json"
        require(request == (records / request_name).read_bytes(), phase + " request differs")
        (args.output / request_name).write_bytes(request)
        requests[phase] = request
        report = containment.verify_request(prepared[phase], request_bytes=request,
                                            expected_request_sha256=digest(request))
        require(report["status"] == "accepted" and report["boundary_request_verified"] is True,
                phase + " request failed verification")
        check_name = phase + "_check.json"
        raw = containment.canonical(report)
        require(raw == (records / check_name).read_bytes(), phase + " verification report differs")
        (args.output / check_name).write_bytes(raw)

    try:
        containment.verify_request(prepared["collector"], request_bytes=requests["worker"],
                                   expected_request_sha256=digest(requests["worker"]))
    except containment.ContainmentError as exc:
        require(exc.code == "containment_request_reconstruction_mismatch", "Wrong crossed-phase rejection")
        negative = containment.canonical({
            "record_type": "required_gate_idempotence_containment_verification_v0",
            "status": "rejected", "error_code": exc.code, **containment.BOUNDARY})
    else:
        raise ValueError("Collector selection accepted a worker request")
    expected = records / "crossed_phase_check.json"
    require(negative == expected.read_bytes(), "Crossed-phase report differs")
    (args.output / expected.name).write_bytes(negative)
    print("Both original requests and the crossed-phase rejection reproduced.")


if __name__ == "__main__":
    main()
