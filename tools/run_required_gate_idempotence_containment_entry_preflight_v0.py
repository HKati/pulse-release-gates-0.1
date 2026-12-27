#!/usr/bin/env python3
"""Run the offline B2 preflight and its replay in separate restricted containers.

The outer controller uses the existing locked loader environment builder only.
The two PID 1 supervisors never run a selected launcher, probe, helper or model.
Only the child verifier records its own endpoints. A complete packet can
describe an incomplete observation. It never authorizes native execution.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import runpy
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import required_gate_idempotence_loader_resolution_hosted_v0 as host

io = host.io
SELF = "tools/run_required_gate_idempotence_containment_entry_preflight_v0.py"
WORKFLOW = ".github/workflows/required_gate_idempotence_containment_entry_preflight_v0.yml"
CHECKER = "tools/check_required_gate_idempotence_containment_entry_preflight_v0.py"
REPO = "HKati/pulse-release-gates-0.1"
PROFILE = "containment_entry_observer_hosted_preflight_v0"
ACK = "CHECK_B2_OBSERVER_ONLY"
POLICY = "1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953"
PINS = {
    "source_sha256": "0ce2695636d09f96d1a2d16be3c24f31474b3af5cbd13cf3cd19c39f20cd5b8e",
    "request_sha256": "cfe9e91c8c9b84fcbd8ea8e27c7c724043d860dcec50aab5e53c50edd658b339",
    "distribution_policy_sha256": "a42134bbe9cc26a0ce5d41a37004342962aed5493d630a7a1994bd02f07bd997",
    "accepted_policy_sha256": POLICY,
    "selection_sha256": "ebf3562fa99f8ca0bcfba12740489346acc92ab890ee0b6f9b76fdd83fb13bc8",
}
BOUNDARY = dict(full_host_qualification_completed=False, native_execution_observed=False,
                execution_authorized=False, release_authorized=False, b2_complete=False,
                model_call_count=0, operator_application_count=0, metric_pass=None, authority_effect="none")
# Exact 201-file input set at #3142, including archives and the offline builder.
# The two new carrier files are bound separately to the dispatch commit.
INPUTS_SHA256 = "37516393dd40e174d949bbe59291959e692ac9415ecffd9d21910034aa61378d"
EXTRA = (
    '.github/workflows/required_gate_idempotence_containment_startup_build_v0.yml',
    'docs/compute/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0.json',
    'docs/compute/required_gate_idempotence_containment_entry_native_v0/policy_v0.json',
    'docs/compute/required_gate_idempotence_containment_entry_native_v0/reviewed_sources_v0.json',
    'docs/compute/required_gate_idempotence_containment_entry_plan_v0/plan_v0.json',
    'docs/compute/required_gate_idempotence_containment_entry_plan_v0/source_bindings_v0.json',
    'docs/compute/required_gate_idempotence_containment_startup_build_v0/build_policy_v0.json',
    'docs/compute/required_gate_idempotence_containment_task_guard_v0/contract_v0.json',
    'preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/bubblewrap_0.12.0-1~deb13u1_amd64.buildinfo',
    'preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/linux-capability.h',
    'preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/linux-libc-dev_6.12.94-1_all.deb',
    'preservation/required_gate_idempotence_containment_entry_plan_v0/baseline_sources_aa7ca551_v0.zip',
    'preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0-1~deb13u1.debian.tar.xz',
    'preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0-1~deb13u1.dsc',
    'preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0.orig.tar.xz',
    'preservation/required_gate_idempotence_containment_entry_v0/startup_build_48668069644_1.zip',
    'preservation/required_gate_idempotence_entry_build_v0/run_43854478248_attempt_1/required-gate-idempotence-entry-build-43854478248-1.zip',
    'preservation/required_gate_idempotence_loader_resolution_v0/run_45881405789_attempt_1/control_evidence_v0.zip',
    'preservation/required_gate_idempotence_loader_resolution_v0/run_45881405789_attempt_1/verification_record_v0.json',
    'schemas/required_gate_idempotence_containment_entry_native_v0.schema.json',
    'schemas/required_gate_idempotence_containment_entry_plan_v0.schema.json',
    'schemas/required_gate_idempotence_containment_entry_v0.schema.json',
    'schemas/required_gate_idempotence_containment_startup_build_v0.schema.json',
    'schemas/required_gate_idempotence_containment_task_guard_v0.schema.json',
    'tools/build_required_gate_idempotence_containment_startup_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_admission_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_loopback_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_native_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_plan_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_preflight_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_snapshots_v0.py',
    'tools/check_required_gate_idempotence_containment_entry_v0.py',
    'tools/check_required_gate_idempotence_containment_startup_build_v0.py',
    'tools/check_required_gate_idempotence_containment_task_guard_v0.py',
    'tools/collect_required_gate_idempotence_containment_entry_native_v0.py',
    'tools/collect_required_gate_idempotence_containment_entry_v0.py',
    'tools/prepare_required_gate_idempotence_containment_entry_native_v0.py',
    'tools/prepare_required_gate_idempotence_containment_entry_v0.py',
    'tools/required_gate_idempotence_containment_entry_capability_v0.py',
    'tools/required_gate_idempotence_containment_entry_loopback_contract_v0.py',
    'tools/required_gate_idempotence_containment_entry_loopback_sources_v0.py',
    'tools/required_gate_idempotence_containment_entry_loopback_v0.py',
    'tools/required_gate_idempotence_containment_entry_native_observer_v0.py',
    'tools/required_gate_idempotence_containment_entry_native_state_v0.py',
    'tools/required_gate_idempotence_containment_entry_native_v0.py',
    'tools/required_gate_idempotence_containment_entry_v0.py',
    'tools/required_gate_idempotence_containment_startup_v0.c',
    'tools/required_gate_idempotence_containment_task_guard_v0.py',
)
ADMISSION = ("selection.json", "plan.json", "distribution.json", "rebuild.json", "receipt.json")
OBSERVER = ("before.json", "after.json", "openat2.json", "receipt.json")
LIMIT = 262144


def need(ok, code):
    if not ok:
        raise ValueError("observer_hosted_" + code)


def read(path, limit=LIMIT):
    return io.read_regular(Path(path), limit)


def write(path, value):
    io.write_new(Path(path), io.canonical(value))


def parse(raw):
    value = io._parse(raw)
    need(type(value) is dict and io.canonical(value) == raw, "control")
    return value


def context(env):
    fixed = {
        "GITHUB_REPOSITORY": REPO, "GITHUB_REPOSITORY_ID": "1061766508",
        "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_ACTOR": "HKati", "GITHUB_TRIGGERING_ACTOR": "HKati", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_WORKFLOW_REF": REPO + "/" + WORKFLOW + "@refs/heads/main",
        "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64", "ImageOS": "ubuntu24",
        "PULSE_ACCEPTED_POLICY_SHA256": POLICY, "PULSE_ACKNOWLEDGEMENT": ACK,
    }
    need(all(env.get(k) == v for k, v in fixed.items()), "context")
    commit = env.get("GITHUB_SHA", "")
    need(re.fullmatch("[0-9a-f]{40}", commit) and
         commit == env.get("GITHUB_WORKFLOW_SHA") == env.get("PULSE_SOURCE_COMMIT"), "commit")
    ids = {k: env.get(k, "") for k in ("GITHUB_RUN_ID", "GITHUB_RUN_NUMBER")}
    need(all(re.fullmatch("[1-9][0-9]{0,18}", x) for x in ids.values()), "run_id")
    version = env.get("ImageVersion", "")
    need(re.fullmatch("[a-zA-Z0-9._+-]{1,96}", version), "image_version")
    return dict(fixed, **ids, ImageVersion=version, source_commit=commit, profile=PROFILE,
                pins=PINS, boundary=BOUNDARY)


def sources(tree):
    files = {}
    for name in (*host.checker.SOURCE_PATHS, *EXTRA):
        need(name not in files, "duplicate_source")
        files[name] = io.binding(read(tree / name, 32 * 1024**2))
    need(io.sha(io.canonical(files)) == INPUTS_SHA256, "input_roster")
    for name in (WORKFLOW, SELF):
        files[name] = io.binding(read(tree / name))
    return files


def check_tree(raw, files):
    need(raw.endswith(b"\0"), "tree")
    selected = {n.encode(): n for n in files}
    checked = set()
    for item in raw[:-1].split(b"\0"):
        info, sep, path = item.partition(b"\t")
        need(sep, "tree_row")
        if path not in selected:
            continue
        name = selected[path]
        need(name not in checked and re.fullmatch(rb"100(644|755) blob [0-9a-f]{40}", info), "git_mode")
        data = read(ROOT / name, files[name]["size_bytes"])
        oid = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        need(info.split()[2].decode() == oid and io.binding(data) == files[name], "git_blob")
        checked.add(name)
    need(checked == set(files), "git_roster")


def snapshot(root, ctx):
    commit = ctx["source_commit"]
    args = ["git", "--no-pager", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-C", str(ROOT)]
    host._command(root, "head", [*args, "rev-parse", "--verify", "HEAD"], stdout_cap=128)
    need(read(root / "host-commands/head.stdout.bin", 128) == (commit + "\n").encode(), "checkout")
    host._command(root, "tree", [*args, "ls-tree", "-r", "-z", "--full-tree", commit])
    files = sources(ROOT)
    check_tree(read(root / "host-commands/tree.stdout.bin", 4 * 1024**2), files)
    write(root / "source-bindings.json", files)
    for name, binding in files.items():
        dest = root / "source" / name
        dest.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        io.write_new(dest, read(ROOT / name, binding["size_bytes"]))
    need(sources(root / "source") == files, "source_copy")
    return files


def verify_export(root, expected):
    # The uploader sees this directory only. Reject additions, directory
    # substitutions, aliases and changes to any evidence member.
    pending = [root]
    seen = set()
    directories = {str(Path(k).parent) for k in expected}
    while pending:
        parent = pending.pop()
        need(not parent.is_symlink() and parent.is_dir(), "export_directory")
        for path in parent.iterdir():
            key = path.relative_to(root).as_posix()
            need(not path.is_symlink(), "export_symlink")
            if path.is_dir():
                need(key in directories, "export_extra")
                pending.append(path)
            else:
                need(key in expected and path.stat().st_nlink == 1
                     and read(path, len(expected[key])) == expected[key], "export_file")
                seen.add(key)
    need(seen == set(expected), "export_missing")


def packet(directory, names):
    need(not directory.is_symlink() and {p.name for p in directory.iterdir()} == set(names), "members")
    files = {name: read(directory / name) for name in names}
    need(sum(map(len, files.values())) <= LIMIT, "packet_budget")
    return files


def evidence(directory):
    admission = packet(directory / "admission", ADMISSION)
    observation = packet(directory / "observer", OBSERVER)
    return {**{"admission/" + k: v for k, v in admission.items()},
            **{"observer/" + k: v for k, v in observation.items()}}


def bindings(files):
    return {name: io.binding(data) for name, data in files.items()}


def checked_receipt(files):
    # Reconnect both receipts to their exact external selection and all members.
    admitted, observed = (parse(files[k + "/receipt.json"]) for k in ("admission", "observer"))
    for name, row in (("admission", admitted), ("observer", observed)):
        members = {n.split("/")[1]: v for n, v in files.items()
                   if n.startswith(name + "/") and n != name + "/receipt.json"}
        need(io.canonical(row["members"]) == io.canonical(bindings(members)), "member_binding")
        need(row["input_checks_complete"] is True and all(
            io.canonical(row["boundary"][k]) == io.canonical(v) for k, v in BOUNDARY.items()), "boundary")
    need(io.sha(files["admission/selection.json"]) == PINS["selection_sha256"], "selection")
    need(observed["inputs"] == dict(PINS, receipt_sha256=io.sha(files["admission/receipt.json"])), "inputs")
    reasons = observed["incomplete_reasons"]
    need(type(reasons) is list and observed["preflight_complete"] is (not reasons)
         and observed["observer_endpoints_match"] is True
         and observed["openat2_receipt_matched"] is ("openat2_receipt_unavailable" not in reasons), "result")
    return observed


def handoff(files, selection):
    return {"selection": io.binding(io.canonical(selection)), "files": bindings(files), "boundary": BOUNDARY}


def child(phase, root, previous, work, python, control):
    # Imports requiring the selected wheels stay inside the verifier image.
    import prepare_required_gate_idempotence_containment_entry_native_v0 as prepare
    import check_required_gate_idempotence_containment_entry_preflight_v0 as preflight

    need(phase in ("record", "verify"), "phase")
    request = work / "request"
    prepare.prepare_directory(request)
    need(io.sha(read(request / "request.json")) == PINS["request_sha256"], "request")
    packet_root = root if phase == "record" else previous
    admission = packet_root / "admission"
    if phase == "record":
        args = {k: v for k, v in PINS.items() if k != "source_sha256"}
        preflight.admission.record(admission, request_dir=request, **args)
    else:
        expected = parse(read(control / "handoff.json"))
        need(io.canonical(handoff(evidence(previous), parse(read(control / "selection.json"))))
             == io.canonical(expected), "handoff")
    pins = dict(PINS, receipt_sha256=io.sha(read(admission / "receipt.json")))
    observer = packet_root / "observer"
    argv = [python, "-I", "-B", str(ROOT / CHECKER), phase, "--request-dir", str(request),
            "--admission-dir", str(admission), "--output-dir", str(observer)]
    if phase == "verify":
        pins["preflight_sha256"] = expected["files"]["observer/receipt.json"]["sha256"]
    for k, v in pins.items():
        argv.extend(("--" + k.replace("_", "-"), v))
    log = work / "log"
    result = io.run_command(argv, log, "observer", timeout_seconds=480, stream_cap=65536)
    rc = result["returncode"]
    if type(rc) is not int or rc not in (0, 1) or not host._success(dict(result, returncode=0)):
        diagnostic(log / "observer.stderr.bin", "child_exit")
    raw = read(log / "observer.stdout.bin")
    need(read(log / "observer.stderr.bin") == b"" and raw == read(observer / "receipt.json"), "child_output")
    files = evidence(packet_root)
    receipt = checked_receipt(files)
    need(rc == int(not receipt["preflight_complete"]), "exit_status")
    if phase == "verify":
        need(io.canonical(handoff(files, parse(read(control / "selection.json"))))
             == io.canonical(expected), "input_drift")
    io.write_new(root / "receipt.json", raw)
    return {"phase": phase, "receipt": io.binding(raw), "preflight_exit": rc, "files": bindings(files)}


def inner(phase):
    need(os.getpid() == 1 and str(ROOT) == "/repo" and sys.flags.isolated == 1, "supervisor")
    out, control = Path("/output"), Path("/control")
    selection = parse(read(control / "selection.json"))
    need(selection["sources"] == sources(ROOT) and selection["context"]["pins"] == PINS, "inner_source")
    # Import only the existing passive environment check. Its workflow CLI
    # is never entered. Recheck the installed bytes after the child returns.
    check = runpy.run_path(str(ROOT / host.CONFIG / "run.py"))["_environment_check"]
    build = check()
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        report = child(phase, out, Path("/input"), Path(tmp), host.PYTHON, control)
    need(io.canonical(check()) == io.canonical(build) and selection["sources"] == sources(ROOT), "inner_drift")
    write(out / "build.json", build)
    write(out / "phase.json", dict(report, selection=io.binding(io.canonical(selection)),
                                   build=io.binding(io.canonical(build)), boundary=BOUNDARY))


def plan(root, selection, phase, uid, gid):
    image = selection["image_id"]
    need(phase in ("record", "verify") and host.IMAGE_RE.fullmatch(image), "docker_selection")
    need(uid > 0 and gid > 0 and root.is_absolute() and root.resolve() == root
         and re.fullmatch(r"/[A-Za-z0-9_./-]+", str(root)), "mount_root")
    mounts = {"/repo": (str(root / "source"), False), "/control": (str(root / "control"), False),
              "/output": (str(root / phase), True)}
    if phase == "verify":
        mounts["/input"] = (str(root / "record"), False)
    return {"name": "pulse-b2-observer-" + selection["context"]["GITHUB_RUN_ID"] + "-1-" + phase,
            "owner": io.sha(io.canonical(selection)), "image": image, "user": f"{uid}:{gid}",
            "mounts": mounts, "command": ["-I", "-B", "/repo/" + SELF, phase]}


def create_args(spec, cidfile):
    args = ["docker", "create", "--cidfile", str(cidfile), "--platform", "linux/amd64", "--name", spec["name"],
            "--label", "org.pulsemech.b2.preflight=" + spec["owner"], "--user", spec["user"],
            "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--security-opt", "apparmor=docker-default",
            "--pids-limit", "64", "--memory", "1g", "--cpus", "1",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m", "--workdir", "/repo"]
    for target, (source, writable) in sorted(spec["mounts"].items()):
        args.extend(("--mount", f"type=bind,source={source},target={target}" + ("" if writable else ",readonly")))
    return [*args, "--entrypoint", host.PYTHON, spec["image"], *spec["command"]]


def owned(info, spec):
    need(type(info) is list and len(info) == 1, "inspect")
    item = info[0]
    need(host.CID_RE.fullmatch(item["Id"]) and item["Name"] == "/" + spec["name"]
         and item["Image"] == spec["image"]
         and item["Config"]["Labels"]["org.pulsemech.b2.preflight"] == spec["owner"], "ownership")
    return item


def prestart(item, spec, image_env):
    conf, opts = item["Config"], item["HostConfig"]
    need(item["State"]["Status"] == "created" and item["State"]["Running"] is False
         and conf["User"] == spec["user"] and conf["WorkingDir"] == "/repo"
         and conf["Entrypoint"] == [host.PYTHON] and conf["Cmd"] == spec["command"]
         and host._env_map(conf["Env"]) == host._env_map(image_env)
         and not any(conf.get(k) for k in ("Healthcheck", "Volumes", "Tty", "OpenStdin")), "container_config")
    need(opts["Privileged"] is False and opts["ReadonlyRootfs"] is True and opts["NetworkMode"] == "none"
         and opts["CapDrop"] == ["ALL"] and not opts.get("CapAdd")
         and opts["SecurityOpt"] in (["no-new-privileges", "apparmor=docker-default"],
                                     ["no-new-privileges=true", "apparmor=docker-default"])
         and item["AppArmorProfile"] == "docker-default" and opts["PidsLimit"] == 64
         and opts["Memory"] == 1024**3 and opts["NanoCpus"] == 10**9
         and opts["Tmpfs"] == {"/tmp": "rw,nosuid,nodev,size=64m"}
         and not any(opts.get(k) for k in ("Devices", "DeviceRequests", "Binds", "VolumesFrom", "PidMode",
                                           "UsernsMode", "UTSMode", "Init", "AutoRemove", "PortBindings"))
         and not any(opts.get(k) for k in ("DeviceCgroupRules", "Sysctls", "GroupAdd", "PublishAllPorts"))
         and opts.get("CgroupnsMode", "private") in ("", "private")
         and opts.get("IpcMode", "private") == "private"
         and opts.get("RestartPolicy", {}).get("Name", "no") in ("", "no"), "isolation")
    actual = {}
    for mount in item["Mounts"]:
        dest = mount["Destination"]
        need(mount["Type"] == "bind" and mount.get("Propagation", "rprivate") == "rprivate"
             and type(mount["RW"]) is bool and dest not in actual, "mount")
        actual[dest] = (mount["Source"], mount["RW"])
    need(actual == spec["mounts"], "mounts")
    if "Mounts" in opts:
        requested = {}
        for m in opts["Mounts"]:
            need(m["Type"] == "bind" and m["Target"] not in requested
                 and type(m.get("ReadOnly", False)) is bool
                 and m.get("BindOptions") in (None, {}, {"Propagation": "rprivate"}), "requested_mount")
            requested[m["Target"]] = (m["Source"], not m.get("ReadOnly", False))
        need(requested == actual, "mount_request")


def diagnostic(path, fallback):
    # Propagate one bounded code only. Never copy stderr, tracebacks, paths
    # or the host's environment into the artifact.
    try:
        msg = read(path, 160).decode("ascii").strip()
    except (OSError, UnicodeError, ValueError):
        msg = ""
    if re.fullmatch("(?:native_entry|observer_hosted|loader_resolution_hosted)_[a-z0-9_]{1,96}", msg):
        raise ValueError(msg)
    raise ValueError("observer_hosted_" + fallback)


def container(root, selection, phase):
    spec = plan(root, selection, phase, os.getuid(), os.getgid())
    need(os.getresuid() == (os.getuid(),) * 3 and os.getresgid() == (os.getgid(),) * 3, "user")
    (root / phase).mkdir(mode=0o700)
    image = host._json(root / "host-commands/image-inspect.stdout.bin", 4 * 1024**2)
    need(len(image) == 1 and image[0]["Id"] == spec["image"], "image_id")
    logs = root / "host-commands"
    cidfile = root / (phase + ".cid")
    need(not os.path.lexists(cidfile), "cidfile_exists")
    created = host._command(root, phase + "-create", create_args(spec, cidfile), require=False)
    need(os.path.lexists(cidfile), "create_failed")
    cid = read(cidfile, 128).decode("ascii").strip()
    need(host.CID_RE.fullmatch(cid), "cidfile")
    inspect = ["docker", "container", "inspect", cid]
    try:
        need(host._success(created) and
             read(logs / (phase + "-create.stdout.bin"), 128).decode("ascii").strip() == cid, "create_response")
        item = owned(host._command_json(root, phase + "-inspect", inspect), spec)
        need(item["Id"] == cid, "container_id")
        prestart(item, spec, image[0]["Config"]["Env"])
        started = host._command(root, phase + "-run", ["docker", "start", "--attach", cid], 960, require=False)
        final = owned(host._command_json(root, phase + "-end", inspect), spec)
        state = final["State"]
        need(final["Id"] == cid and state["Status"] == "exited" and state["OOMKilled"] is False
             and not state["Error"], "container_exit")
        if not host._success(started) or state["ExitCode"] != 0:
            diagnostic(logs / (phase + "-run.stderr.bin"), "phase_failed")
    finally:
        # A name collision cannot grant removal of a pre-existing container.
        current = owned(host._command_json(root, phase + "-owned", inspect, cleanup=True), spec)
        need(current["Id"] == cid, "cleanup_identity")
        host._command(root, phase + "-remove", ["docker", "rm", "--force", cid], cleanup=True)
        host._command(root, phase + "-absence",
                      ["docker", "ps", "-aq", "--no-trunc", "--filter", "id=" + cid], cleanup=True)
        need(not read(logs / (phase + "-absence.stdout.bin"), 128), "cleanup_absence")
    return cid


def check_phase(root, phase, selection, files):
    directory = root / phase
    build = read(directory / "build.json", host.CONTROL_LIMIT)
    host.checker.validate_build_record(parse(build), host.environment())
    receipt = checked_receipt(files)
    need(read(directory / "receipt.json") == files["observer/receipt.json"], "receipt_difference")
    expected = {"phase": phase, "receipt": io.binding(files["observer/receipt.json"]),
                "files": bindings(files), "preflight_exit": int(not receipt["preflight_complete"]),
                "selection": io.binding(io.canonical(selection)), "build": io.binding(build), "boundary": BOUNDARY}
    need(read(directory / "phase.json") == io.canonical(expected), "phase_report")
    return expected, build


def error_code(exc):
    code = getattr(exc, "code", str(exc))
    if type(code) is str and re.fullmatch("[a-z][a-z0-9_]{0,127}", code):
        return code
    return type(exc).__name__


def run(root, ctx):
    export = root / "staging"
    export.mkdir(mode=0o700)
    write(export / "context.json", ctx)
    retained = {"context.json": io.canonical(ctx)}
    stage = "source"
    try:
        files = snapshot(root, ctx)
        selected = host.environment()
        stage = "materials"
        materials = host._materials(root, selected)
        stage = "offline_build"
        image = host._build_image(root, selected, materials)
        image_record = host._json(root / "environment/selection.json")
        need(image_record["constructed_image_id"] == image and sources(root / "source") == files, "image")
        selection = {"context": ctx, "image_id": image, "image": image_record, "sources": files}
        control = root / "control"
        control.mkdir(mode=0o700)
        write(control / "selection.json", selection)
        write(export / "selection.json", selection)
        retained["selection.json"] = io.canonical(selection)
        stage = "record"
        first = container(root, selection, stage)
        frozen = evidence(root / "record")
        record, build = check_phase(root, stage, selection, frozen)
        transfer = handoff(frozen, selection)
        write(control / "handoff.json", transfer)
        write(export / "handoff.json", transfer)
        write(export / "record.json", record)
        io.write_new(export / "build.json", build)
        # Copy only the nine enumerated evidence files into the host-only
        # publication directory. No image, package, request ELF or host logs.
        for path, data in frozen.items():
            dest = export / path
            dest.parent.mkdir(mode=0o700, exist_ok=True)
            io.write_new(dest, data)
        retained.update({**frozen, "build.json": build, "handoff.json": io.canonical(transfer),
                         "record.json": io.canonical(record)})
        verify_export(export, retained)
        stage = "verify"
        second = container(root, selection, stage)
        need(first != second and frozen == evidence(root / "record"), "record_changed")
        verify, verified_build = check_phase(root, stage, selection, frozen)
        need(verified_build == build and check_phase(root, "record", selection, frozen) == (record, build),
             "build_changed")
        need(read(control / "selection.json") == io.canonical(selection)
             and read(control / "handoff.json") == io.canonical(transfer)
             and sources(ROOT) == files == sources(root / "source"), "final_selection")
        write(export / "verify.json", verify)
        receipt = checked_receipt(frozen)
        summary = {"profile": PROFILE, "context": ctx, "image_id": image, "containers": [first, second],
                   "selection": io.binding(io.canonical(selection)), "handoff": io.binding(io.canonical(transfer)),
                   "record": io.binding(io.canonical(record)), "verify": io.binding(io.canonical(verify)),
                   "preflight_complete": receipt["preflight_complete"], "receipts_identical": True,
                   "incomplete_reasons": receipt["incomplete_reasons"], "boundary": BOUNDARY}
        write(export / "summary.json", summary)
        verify_export(export, {**retained, "verify.json": io.canonical(verify),
                               "summary.json": io.canonical(summary)})
        need(not os.path.lexists(root / "evidence"), "export_exists")
        export.rename(root / "evidence")
        print(io.canonical(summary).decode("ascii"), end="")
        return int(not summary["preflight_complete"])
    except Exception as exc:
        # No success file on a rejected phase. Keep only a bounded diagnostic.
        failure = {"stage": stage, "error": error_code(exc), "boundary": BOUNDARY}
        # A damaged staging tree must never reach the upload step. Recreate
        # only the previously checked prefix from in-memory snapshots.
        output = root / "evidence"
        output.mkdir(mode=0o700)
        for key, raw in retained.items():
            dest = output / key
            dest.parent.mkdir(mode=0o700, exist_ok=True)
            io.write_new(dest, raw)
        write(output / "failure.json", failure)
        print(io.canonical(failure).decode("ascii"), file=sys.stderr)
        return 2


def main():
    os.umask(0o077)
    if sys.argv[1:] in (["record"], ["verify"]):
        inner(sys.argv[1])
        return 0
    need(sys.argv[1:] == ["host"], "mode")
    ctx = context(os.environ)
    temp = Path(os.environ["RUNNER_TEMP"])
    need(temp.is_absolute() and temp.resolve(strict=True) == temp, "temporary")
    root = temp / ("b2-observer-" + ctx["GITHUB_RUN_ID"] + "-1")
    root.mkdir(mode=0o700)
    host.STAGE_DEADLINE = time.monotonic() + 3000
    return run(root, ctx)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, TypeError, RuntimeError, OSError, OverflowError) as exc:
        print(error_code(exc), file=sys.stderr)
        raise SystemExit(2)
