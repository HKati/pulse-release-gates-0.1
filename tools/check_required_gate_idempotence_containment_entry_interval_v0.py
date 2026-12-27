#!/usr/bin/env python3
"""Check direct-child events recorded during one fresh B2 offline replay.

Data-only. Read the selected sources and a closed packet, reconstruct the
six joins, then compare the receipt with the caller's independent digest.
Never start a verifier or operate on a recorded PID.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_required_gate_idempotence_containment_entry_preflight_result_v0 as prior

C = prior.C
packets = prior.observer.packets
NAMES = ("interval.json", "receipt.json")
PROFILE = "b2_entry_offline_direct_children_v0"
BASE = "a15437f180536da5b53d13649b4b5d5f21084367"
REPLAY_SHA256 = "c93273030c6b48dcdf43d746acf5bcf55493e7abeb25745ea083765b0bba31b1"
RESULT_SHA256 = "b6c914dd1ec5912b1fc364e764f350a784621d4321d3ee752ad0c1c4b35b1701"
ROLES = ("distribution_signature", "openssl_version", "positive_control",
         "negative_control", "libc6_attestation", "libc6_dbg_attestation")
EXIT_CODES = (0, 0, 0, 1, 0, 0)
NS = 1_000_000_000
MAX_NS = 480 * NS
MAX_WAITS = 1024
BOUNDARY = dict(prior.BOUNDARY, step5c_complete=False, continuous_observation_established=False,
                physical_execution_authenticated=False, runner_image_authenticated=False,
                original_acquisition_authorized=False, owner_policy_adoption_verified=False)
ERRORS = (ValueError, KeyError, TypeError, OSError, RuntimeError, OverflowError,
          AttributeError, IndexError, zipfile.BadZipFile)


def need(condition, reason):
    C.need(condition, "interval_" + reason)


def same(actual, expected, reason):
    need(C.canonical(actual) == C.canonical(expected), reason)


def selection(artifact, policy):
    archive, metadata = prior.inputs(prior.DIRECTORY, artifact, policy)
    raw = prior.contents(archive)
    prior.inspect(raw, prior.decode(metadata))
    replay = C.read_regular(Path(prior.__file__), 65536)
    reference = C.read_regular(prior.DIRECTORY / "verification_record_v0.json", 16384)
    need(prior.digest(replay) == REPLAY_SHA256 and prior.digest(reference) == RESULT_SHA256,
         "replay_reference")
    tools = {}
    for action in ("record", "check"):
        name = action + "_required_gate_idempotence_containment_entry_interval_v0.py"
        tools[name] = C.binding(C.read_regular(prior.ROOT / "tools" / name, 65536))
    return dict(replay_baseline=BASE, replay_checker=C.binding(replay), replay_result=C.binding(reference),
                artifact_sha256=artifact, accepted_policy_sha256=policy, roster_sha256=prior.ROSTER_SHA256,
                tools=tools)


def gpg_profile():
    # The archive selects verifier and input bytes, never live FD numbers.
    raw, _ = prior.inputs(prior.DIRECTORY, prior.ARTIFACT_SHA256, prior.PINS["accepted_policy_sha256"])
    evidence, = prior.decode(prior.contents(raw)["admission/distribution.json"])["signature_evidence"]
    return evidence["process_record"]


def commands():
    gpg = gpg_profile()
    argv = list(gpg["argv"])
    argv[8], argv[-2], argv[-1] = "keyring", "signature", "release"
    # Public inputs in key.der, message.bin, signature.bin order. The last
    # four invocations share argv. Their ordered inputs select distinct roles.
    kat = ("deb2ded39dc26fce0e6085b6fc34bf6b5941913bbfe2ea614113cff9e004c170",
           "454349e422f05297191ead13e21d3db520e5abef52055e4964b82fb213f593a1")
    key = "e52e75eeefe992c84f42d407e66181c186ca2a5ebfe69bed0fee56ea64bda516"
    checks = [
        [*kat, "4f6c8aac3951c1a998dce0fb3e1105e2457e53f409ef28ed0b072ddd43aefa72"],
        [*kat, "69921e84aec8765a8c5deae15ebb1720d3b36a2fbe48d6bcafef85e1677acadc"],
        [key, "fc3816be7123f704db4a46bad4c4c8b25a0def0186f23267749ca110768e4b67",
         "bd3832454a24606808c2d01672a5a3207599c9aaf0303b537f407a846c1b8b95"],
        [key, "6d633f4c6bd0ba28ef61251a28cbcd0b2c072ccd49a6ddff15aeb148563a4887",
         "fa5a39f1da1b1db4ede667e0505adf70d72edeca515bf96db5279dc522a326af"],
    ]
    exe = "/usr/bin/openssl"
    verify = [exe, "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", "key.der",
              "-rawin", "-in", "message.bin", "-sigfile", "signature.bin", "-provider", "default"]
    return [dict(argv=argv, inputs=gpg["inputs"]), dict(argv=[exe, "version"], inputs=[]),
            *(dict(argv=verify, inputs=inputs) for inputs in checks)]


def identity(row):
    C.keys(row, ("pid", "ppid", "start_ticks", "pidfd"), "interval_identity")
    C.uint(row["pid"], "interval_pid", 1, 4194304)
    C.uint(row["ppid"], "interval_ppid", 0, 4194304)
    C.uint(row["start_ticks"], "interval_start")
    fd = row["pidfd"]
    C.keys(fd, ("device", "inode", "pid", "ns_pid"), "interval_pidfd")
    C.uint(fd["device"], "interval_device")
    C.uint(fd["inode"], "interval_inode", 1)
    same([fd["pid"], fd["ns_pid"]], [row["pid"]] * 2, "pidfd_pid")
    return fd["device"], fd["inode"]


def faults(row):
    C.keys(row, ("minor", "major"), "interval_usage")
    return (C.uint(row["minor"], "interval_minor"), C.uint(row["major"], "interval_major"))


def derive(raw, selected):
    doc = C.parse(raw, 32768)
    need(C.canonical(doc) == raw, "canonical")
    C.keys(doc, ("profile", "selection", "runtime", "before", "children", "after"), "interval_fields")
    need(doc["profile"] == PROFILE, "profile")
    same(doc["selection"], selected, "selection")
    runtime = doc["runtime"]
    C.keys(runtime, ("cpython", "ticks_per_second", "openssl_sha256"), "interval_runtime")
    version = runtime["cpython"]
    need(type(version) is list and len(version) == 3, "python_version")
    C.uint(version[0], "interval_major_version", 3, 3)
    C.uint(version[1], "interval_minor_version", 11, 13)
    C.uint(version[2], "interval_patch_version", 0, 255)
    hz = C.uint(runtime["ticks_per_second"], "interval_ticks", 100, 100)
    C.expected_digest(runtime["openssl_sha256"])
    first, last = doc["before"], doc["after"]
    for end in (first, last):
        C.keys(end, ("boottime_ns", "process", "wait_errno", "child_faults"), "interval_endpoint")
        C.uint(end["boottime_ns"], "interval_time", 1)
        C.uint(end["wait_errno"], "interval_echild", 10, 10)
    parent = first["process"]
    handles = {identity(parent)}
    need(parent["pid"] != parent["ppid"], "self_parent")
    pids = {parent["pid"], parent["ppid"]}
    same(last["process"], parent, "parent_changed")
    t = first["boottime_ns"]
    need(parent["start_ticks"] <= t * hz // NS, "parent_start")
    need(0 < last["boottime_ns"] - t <= MAX_NS, "extent")
    usage = faults(first["child_faults"])
    children = doc["children"]
    need(type(children) is list and len(children) == len(ROLES), "count")
    gpg = gpg_profile()["verifier"]["sha256"]
    for i, (row, command) in enumerate(zip(children, commands(), strict=True)):
        C.keys(row, ("role", "command", "executable_sha256", "launch_ns", "bound_ns", "process",
                     "wait_ns", "wait_pid", "wait_status", "wait_calls", "exit_code", "reaped_ns",
                     "retired_pidfd", "bound_poll", "retired_poll", "wait_errno",
                     "faults_before_wait", "faults_after_wait"),
               "interval_child")
        need(row["role"] == ROLES[i], "role")
        same(row["command"], C.binding(C.canonical(command)), "command")
        need(row["executable_sha256"] == (gpg if i == 0 else runtime["openssl_sha256"]), "executable")
        for field in ("launch_ns", "bound_ns", "wait_ns", "reaped_ns"):
            t = C.uint(row[field], "interval_order", t + 1, last["boottime_ns"] - 1)
        child = row["process"]
        handle = identity(child)
        pid = child["pid"]
        need(pid not in pids and handle not in handles and handle[0] == parent["pidfd"]["device"]
             and child["ppid"] == parent["pid"], "lineage")
        pids.add(pid)
        handles.add(handle)
        need(row["launch_ns"] * hz // NS <= child["start_ticks"] <= row["bound_ns"] * hz // NS,
             "birth")
        C.uint(row["wait_calls"], "interval_wait_count", 1, MAX_WAITS)
        code = EXIT_CODES[i]
        same([row["wait_pid"], row["wait_status"], row["exit_code"], row["wait_errno"]],
             [pid, code << 8, code, 10], "wait_result")
        # Linux x86-64. Before wait, a zombie may already report POLLIN.
        # After wait require both POLLIN and POLLHUP on the retained pidfd.
        C.uint(row["bound_poll"], "interval_bound_poll", 0, 1)
        C.uint(row["retired_poll"], "interval_retired_poll", 17, 17)
        same(row["retired_pidfd"], dict(child["pidfd"], pid=-1, ns_pid=-1), "retired")
        need(faults(row["faults_before_wait"]) == usage, "unattributed_usage")
        newer = faults(row["faults_after_wait"])
        need(newer[0] > usage[0] and newer[1] >= usage[1], "child_usage")
        usage = newer
    need(faults(last["child_faults"]) == usage, "final_usage")
    return C.canonical(dict(profile=PROFILE, interval=C.binding(raw), selection=selected,
                            elapsed_ns=last["boottime_ns"] - first["boottime_ns"],
                            roles=list(ROLES), exit_codes=list(EXIT_CODES), reaped=len(children),
                            boundary=BOUNDARY))


def check(directory, artifact, policy, expected):
    C.expected_digest(expected)
    selected = selection(artifact, policy)
    files = packets.read_packet(directory, expected_names=NAMES)
    need(prior.digest(files["receipt.json"]) == expected, "external_receipt")
    result = derive(files["interval.json"], selected)
    need(result == files["receipt.json"], "receipt")
    return result


def cli(record=None, argv=None):
    parser = argparse.ArgumentParser(description=__doc__ if record is None else record.__doc__,
                                     allow_abbrev=False)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--accepted-policy-sha256", required=True)
    parser.add_argument("--packet-dir", required=True, type=Path)
    if record is None:
        parser.add_argument("--receipt-sha256", required=True)
    args = parser.parse_args(argv)
    params = args.packet_dir, args.artifact_sha256, args.accepted_policy_sha256
    try:
        raw = check(*params, args.receipt_sha256) if record is None else record(*params)
    except ERRORS as exc:
        print(getattr(exc, "code", "native_entry_interval_rejected"), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
