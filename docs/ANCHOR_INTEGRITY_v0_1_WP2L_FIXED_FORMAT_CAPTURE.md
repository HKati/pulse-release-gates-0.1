# Anchor Integrity WP2L — local capture of a fixed format check

| Field | Value |
|---|---|
| Preparation base | `eef159007c88f1cd147913d2e056a91612173640` |
| Profile | `wp2k-local-format-capture-v1` |
| Scope | `format_only` |
| Authority | `authority_effect=none` |
| Evidence acceptance | `accepted_as_execution_evidence=false` |

## What WP2L observes

The [local collector](../tools/capture_anchor_format_execution_v0_1.py) runs
one installed [WP2K checker](../scripts/check_anchor_integrity_v0_contract.py)
against one input. It records the actual exit code, output bytes, local elapsed
time and termination state. A completed check may accept or reject the format.
The collector does not infer a verdict from the input or accept a requested verdict.

The only accepted checker source has SHA-256
`a582220227295330bb00c8be67335f2590ce4edc391faed543e612e47346b180`.
A change to those bytes requires review of the profile and pin. The collector
uses the standard library on Linux with CPython 3.11 or later in the 3.x series.

## Request and consent

Supply a [closed request](../schemas/anchor_integrity_format_capture_request_v0_1.schema.json)
and its expected SHA-256 separately. The request binds the execution ID,
32-byte hex challenge, subject and run labels, input length and digest, checker
digest, current Python executable length and digest, and time and output limits.
It cannot select an executable path, script, command arguments, environment,
working directory, retry policy or signing key.

The `runtime` subcommand reports the resolved executable of the current
interpreter. Pinning this observation assumes a trusted host and installation.
Library modules, native extensions, shared libraries and the loader remain
outside the measured runtime identity.

The `capture` subcommand requires the full `--execute-local` flag. Abbreviated
options are rejected. Preflight checks run before output creation and launch.
The `runtime` and `verify` subcommands never launch the checker.

## One attempt

1. Check the external request pin and the input, checker and interpreter bytes.
2. Reserve a new private attempt directory. Existing files, directories and
   final symlinks at the output path are rejected.
3. Save `request.json`, `input.json`, `checker.py` and `runtime.json`. Write
   and fsync `intent.json` before launching the child.
4. Run the fixed command below. Drain both pipes incrementally.
5. Check the original retained materials again. Save `stdout.bin` and
   `stderr.bin`, including partial output from failed attempts.
6. Validate the [capture](../schemas/anchor_integrity_format_capture_v0_1.schema.json)
   and write `capture.json` last.

```text
<pinned current Python> -I -S -B checker.py --in input.json
```

The child starts in a new process session with stdin connected to the null
device, extra descriptors closed and no shell. It receives only `LANG=C`,
`LC_ALL=C` and `TZ=UTC`. The process can still access host resources under the
current user. The flags do not provide OS sandboxing or network isolation.

There is **no automatic retry**. A failed or interrupted write can leave a
partial directory. Preserve that attempt and use a new directory for any
separately requested run. Local fsync ordering does not establish external
precommitment or crash-atomic publication. Raw input, diagnostic output and
local paths may be sensitive. Use shareable inputs and review retained outputs
before sharing them.

## Limits and terminal states

The input limit is 8 MiB, the interpreter file limit is 64 MiB and the
per-control or checker source file limit is 64 KiB. Control JSON requires
unique decoded keys, nesting depth at most 16 and integer tokens of at most
32 characters. The collector hands the artifact to the checker as bytes,
including malformed JSON.

The deadline is 100–10,000 ms. The stdout budget is 0–65,536 bytes and the
stderr budget is 1–65,536 bytes. The first excess byte stops collection.
Only that stream is marked truncated and its retained prefix fills its budget.
On timeout, overflow or a capture error the observer attempts to kill the
process group and reap the child. Monotonic time includes startup and cleanup.
OS scheduling and process creation can delay the observer beyond its deadline.

| Process state | Format result | Interpretation |
|---|---|---|
| `completed`, exit 0 | `valid` | Empty stdout and the exact WP2K success line on stderr. |
| `completed`, exit 1 | `invalid` | Empty stdout and a recognized JSON rejection or a framed WP2K contract failure. |
| `failed` | null | Unexpected exit, inaccessible or changed input, or unrecognized output. |
| `timed_out` | null | The elapsed time reached the deadline. |
| `output_limit` | null | One stream exceeded its byte budget. |
| `not_started` | null | No process handle, PID, exit code or complete streams were observed. |
| `capture_error` | null | Capture I/O failed or cleanup could not be completed. |

For a contract failure the reader checks the header, diagnostic framing and
the mandatory limit trailer at 64 messages. File access diagnostics and unknown
single-line errors cannot provide a format rejection. The reader does not
recompute the checker's judgment from the input.

Collector exit 0 means the observation completed, including an observed
format rejection. Exit 1 means a failed or incomplete attempt was recorded.
Exit 2 covers a rejected request, unsupported host, CLI error or local I/O
failure. PID and timing may vary on each run.

## Offline verification

Supply the expected capture and request SHA-256 values independently. The
verifier checks the exact eight-file inventory, regular-file identities,
retained bytes, scope, request, checker, runtime, intent and terminal state.
It rejects links, duplicate file identities, impossible exit/result pairs,
premature timeouts, truncated prefixes below budget and inconsistent cleanup
claims. It never imports or runs the retained checker or the recorded interpreter.

`LOCAL_FORMAT_CAPTURE_CONSISTENT` describes internal consistency and can apply
to incomplete attempts. Inspect `process_state` and `format_result_declaration`
separately. Anyone able to fabricate the entire record and supply fresh pins
can produce a coherent account of events. Neither the schema nor a successful
verification authenticates historical execution.

Every capture and summary preserves these fields.

```text
candidate_status=diagnostic_only
authority_effect=none
release_authority_activation=false
accepted_as_execution_evidence=false
accepted_as_semantic_support=false
accepted_as_independent_anchor=false
capture_authenticated=false
```

Observer authentication, runtime closure and freshness remain `not_run` with
null results. The challenge and subject/run labels are supplied by the caller.
Directory uniqueness does not establish global freshness or prevent replay.

This is **not a WP2F receipt**. The [WP2F execution contract](ANCHOR_INTEGRITY_v0_1_WP2F_EXECUTION_CONTRACT.md)
and [WP2G signature checks](ANCHOR_INTEGRITY_v0_1_WP2G_RECEIPT_SIGNATURES.md)
remain separate. WP2L contributes a local observation and controls relevant
to P3 and P6. It leaves signed record compatibility (P1), observer enrollment
(P2), authenticated observation (P3), runtime closure (P4), external commitment
and replay policy (P5), and independently preserved reference controls (P6)
open for this profile. A format result establishes no claim support, independent
anchor, release permission or measured reduction in hallucinations.

## Reproduce both synthetic controls

Run from the reviewed repository root on Linux. The following example makes
two local attempts using the [valid input](../examples/anchor_integrity_v0_1/wp2l_format_capture/valid.json)
and the [invalid Boolean epoch](../examples/anchor_integrity_v0_1/wp2l_format_capture/invalid_boolean_epoch.json).
The demo accepts the observed local runtime, generates its own pins and uses
fixed test challenges. Retain the printed directory if you need the raw records.

```sh
python - <<'PY'
import hashlib, json, pathlib, subprocess, sys, tempfile

work = pathlib.Path(tempfile.mkdtemp(prefix="wp2l-"))
print(work, flush=True)
tool = [sys.executable, "tools/capture_anchor_format_execution_v0_1.py"]
examples = pathlib.Path("examples/anchor_integrity_v0_1/wp2l_format_capture")
runtime = json.loads(subprocess.check_output([*tool, "runtime"]))
for index, (name, expected) in enumerate([("valid", "valid"), ("invalid_boolean_epoch", "invalid")]):
    artifact = examples / (name + ".json")
    raw = artifact.read_bytes()
    request = {
        "schema_version": "anchor_integrity_format_capture_request_v0_1",
        "profile": "wp2k-local-format-capture-v1",
        "execution_id": "synthetic-" + name, "challenge": ("c1", "c2")[index] * 32,
        "subject": {"subject_id": "synthetic-format-artifact", "run_id": None},
        "input": {"byte_length": len(raw), "sha256": hashlib.sha256(raw).hexdigest()},
        "checker_sha256": "a582220227295330bb00c8be67335f2590ce4edc391faed543e612e47346b180",
        "python": {k: runtime[k] for k in ("byte_length", "sha256")},
        "limits": {"timeout_ms": 10000, "stdout_bytes": 0, "stderr_bytes": 65536},
    }
    encoded = (json.dumps(request, sort_keys=True, indent=2) + "\n").encode()
    path = work / (name + ".request.json")
    path.write_bytes(encoded)
    pin = hashlib.sha256(encoded).hexdigest()
    out = work / name
    summary = json.loads(subprocess.check_output([
        *tool, "capture", "--execute-local", "--request", path,
        "--expected-request-sha256", pin, "--input", artifact, "--out", out,
    ]))
    checked = json.loads(subprocess.check_output([
        *tool, "verify", "--capture-root", out,
        "--expected-capture-sha256", summary["capture_sha256"],
        "--expected-request-sha256", pin,
    ]))
    process = json.loads((out / "capture.json").read_bytes())["process"]
    assert process["exit_code"] == index
    assert checked["process_state"] == "completed"
    assert checked["format_result_declaration"] == expected
    assert checked["accepted_as_execution_evidence"] is False
    print(name, process["exit_code"], checked["status"], expected)
PY
```

## Regression coverage

Run `python tests/test_anchor_integrity_v0_1_contract.py` for the whole module
or `python -m pytest -q tests/test_anchor_integrity_v0_1_contract.py -k wp2l`
for just the collector. The existing module appears once in each unchanged
CI manifest (192 tools and 45 targeted entries at the preparation base).
Tests distinguish real checker observations on synthetic inputs from injected
process failures and edited records. No workflow dispatch, model call, observer
enrollment or production execution is part of this package.
