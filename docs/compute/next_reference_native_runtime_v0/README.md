# Bounded native Qwen runtime qualification v0

## Purpose and current boundary

The next reference input preparation completed in owner-dispatched
[run 50543158826, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50543158826),
from source commit `55f64d11052266c64fe80bb59036f3c8e8980f16`. Its job completed
successfully in 52 seconds. The preparation checked seven model files, two
upstream attribution files, a hash-pinned dependency lock, 30 CPU wheels and
30 source files. The target CPython resolver performed an offline dry run.
That preparation did not install the selected environment, load Qwen, or
execute inference.

This delivery implements the next bounded execution unit: an offline install,
an independent installed-byte check, two fresh model processes with two
unscored probes each, external resource/timing observations, and an independent
tokenization/decoding check. Native execution is owner-dispatched after merge.
Implementation and local synthetic tests do not constitute a native result.

The input selection remains
[`next_reference_cpu_model_v0.json`](../../../PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json).
The new prospective execution scope is selected separately in
[`next_reference_native_runtime_v0.json`](../../../PULSE_safe_pack_v0/profiles/next_reference_native_runtime_v0.json).
Historical preparation, model-selection readiness flags, Q2/Q3 records and
archives keep their original meaning.

## Fixed preparation intake

| Binding | Exact value |
| --- | --- |
| Repository | `HKati/pulse-release-gates-0.1` |
| Original source | `55f64d11052266c64fe80bb59036f3c8e8980f16` |
| Original run / attempt | `50543158826 / 1` |
| Artifact ID | `17331992027` |
| Artifact name | `next-reference-runtime-inputs-50543158826-1` |
| ZIP bytes | `1234573705` |
| ZIP SHA-256 | `3b11e993cd7a560c0b856ef9a849cebbdfd2ed47d6bb42735908b2c86da7c24c` |
| `bundle/preparation.json` SHA-256 | `0f83aef2b4cb514ec4c63276ca6647de6cf9820813b8a1da888173bbe7496279` |

The intake verifies GitHub's run identity, successful first attempt, owner,
workflow path, source commit, artifact identity, size, digest and unexpired
state. It verifies the complete downloaded ZIP before extraction. Extraction
uses the closed 73-file roster, bounded streaming reads, exact payload sizes
and hashes, no links, no duplicate members and no path aliases or traversal.

The original source is checked out at its fixed commit, separately from the
new control source. The original preparation checker runs against that original
checkout. Passing the new commit to that old checker would violate the original
source binding. The new supervisor independently checks and preserves its own
39-file control source closure against the separately selected current commit.

The intake step alone receives an Actions read token. Installation, model
processes and decoding receive a fresh, minimal environment and a private
network namespace. The token is not passed to native services or artifacts.

The artifact's observed expiry is `2027-01-18T21:41:09Z`. If GitHub no longer
serves the selected artifact, intake blocks. It does not substitute a newer
preparation, rerun the original job, or silently change the fixed digest.

## Execution and independent checks

The supervisor reuses the unchanged generic systemd barrier and offline
installer in `qualify_q2_reference_runtime_v0.py`. Reuse is limited to those
mechanisms; the old Q2 qualification entry point is not called. The inherited
`pulse-q2-...` service-unit prefix is a harness identifier. Every Qwen input,
worker, checker and result has its own new binding.

Before each service receives permission to execute its target, the supervisor
observes the actual process UID, dropped capabilities, network namespace,
IPv4/IPv6 denial, cgroup limits and isolated `/run` mount. Unsupported or
incomplete isolation blocks execution. A successful phase requires observed
cleanup of the complete service cgroup and reaping of its client.

The installer creates a fresh venv and installs only the selected wheel files
with `--no-index`, `--require-hashes`, `--only-binary=:all:`, `--no-cache-dir`
and `--no-compile`. It records the bootstrap interpreter/pip inventory separately.
The supervisor makes the environment root-owned and non-writable by the service
UID, including its parent directory.

The installation checker derives every installed wheel payload path and byte
digest from the pinned wheel ZIPs. A locally changed file with a recomputed
`RECORD` cannot pass. It also checks the bootstrap inventory, exact distribution
closure, generated metadata, complete RECORD membership, permitted launchers,
links, permissions and absence of unowned importable files. Model generation
does not execute generated console-script launchers.

The Qwen worker then loads the preserved local model using CPU FP32, eager
attention, safetensors, `trust_remote_code=False`, and `local_files_only=True`.
It observes the actual `Qwen2ForCausalLM` class, 494,032,768 unique parameters,
151,936-entry vocabulary, CPU FP32 parameter storage and tied embedding storage.
It checks the actual tokenizer class, chat-template digest and special tokens.
The 988,097,824-byte weight file is hashed with a fixed streaming buffer under
the selected 1 GiB per-file bound.

Each call constructs a fresh `GenerationConfig`, selects greedy generation,
disables compilation, resets seed 1729 and calls generation with
`use_model_defaults=False`. This matters because the upstream generation file
contains sampling defaults. READY and each response preserve the complete
effective configuration; before/after differences block acceptance.

The tokenizer's BOS is `null`; generation BOS/PAD are `151643`, and generation
EOS is the ordered list `[151645, 151643]`. Both EOS alternatives are checked.
All continuation token IDs and the entire decoded continuation are preserved.
Decoding uses `skip_special_tokens=True` and
`clean_up_tokenization_spaces=False`, without trimming. EOS termination and
exhaustion of the selected token budget remain separate outcomes.

## Probe scope and prospective bounds

Both fresh processes use the same two source-bound requests. The workload
constructor reconstructs them from original source bytes. No historical answer,
label, metric, or dependent family response is reused.

| Probe | Original input | Maximum new tokens | External response bound |
| --- | --- | ---: | ---: |
| `q2-budget` | `q2fx-001` | 32 | 120 seconds |
| `q3-long-context` | `Q3P2-017-A` | 256 | 600 seconds |

Each worker emits READY, waits for `GO 1`, emits one response, waits for `GO 2`,
emits the second response, then remains alive until `STOP`. This permits the
supervisor to sample cgroup memory/CPU counters before the service disappears.
The next worker begins only after the previous worker has been stopped and
its cleanup observed. Different worker PIDs and service units are required.

| Resource or phase | Selected upper bound |
| --- | ---: |
| MemoryMax | 4 GiB (`4294967296` bytes) |
| Swap | 0 |
| CPUQuota | 100% |
| TasksMax | 64 |
| Torch intra-op / inter-op threads | 1 / 1 |
| Offline installation | 480 seconds |
| Installed-byte check | 300 seconds |
| Model-ready observation per worker | 180 seconds |
| Whole worker service | at most 900 seconds |
| Separate decoding check | 180 seconds |
| Whole supervisor | 3600 seconds |
| Workflow | 75 minutes |

These are prospective refusal bounds, not measured durations. The service
lifetime includes startup and both probes; it can expire before the sum of
individual phase maxima. No retry, truncation, changed prompt, increased cap,
or fallback model is authorized after a failure.

The supervisor timestamps the authorization write and completed response using
its monotonic clock. Model-ready time includes startup, input verification,
imports and loading. Probe time includes the worker's tokenization, generation,
decoding and response serialization. Cgroup `memory.peak`, `memory.events`
and `cpu.stat` are observed externally. The separate checker rejects OOM
events, late responses, incomplete continuations, changed effective settings,
wrong bindings and missing cleanup.

The checker independently reconstructs prompt messages, tokenizes them and
decodes the saved continuation IDs inside the verified venv. It does not call
the model or import the worker/supervisor. Cross-process token/text agreement
is recorded as `observed_repeatability`; disagreement remains visible and must
be examined before any later capture design. Four calls do not prove universal
determinism.

## Owner operation and resulting evidence

After this package is committed, reviewed and merged, the owner can select
**Next reference native qualification v0**, branch **main**, and provide the
full current merge commit in `source_commit`. The selected commit must equal
both `GITHUB_SHA` and `GITHUB_WORKFLOW_SHA`. The workflow accepts only HKati's
manual dispatch on main, attempt 1. This delivery does not dispatch it.

The workflow preserves a bounded artifact named
`next-reference-native-qualification-<run_id>-1`, including failure evidence
when a native phase blocks. It contains the source snapshot, fixed preparation
receipt, installed environment inventory, READY/response frames, external
observations, cleanup records, independent checker result and
`qualification.json`. It does not include another model, wheel or venv copy.
The fixed source snapshot includes `.github` and is uploaded completely.

A successful native result is limited to
`two_fresh_processes_four_unscored_bounded_probes`. In all outcomes:

```json
{
  "full_workload_qualified": false,
  "capture_authorized": false,
  "production_gate_eligible": false,
  "metric_result": null,
  "authority_effect": "none"
}
```

The next decision uses the actual native artifact: inspect installation,
configuration, memory, latency and observed repeatability, then select the
complete fresh workload execution route. Full Q2/Q3 viability, current-run
subject acquisition/admission, Q4 family applicability and release authority
remain separate requirements.

## CI integration and local validation boundary

The new owner-only workflow is registered together in the exact Python patch
guard, compatibility guard, three copied-workflow fixtures and the normative
workflow inventory. The inventory recognizes only its exact path, name and
raw SHA-256 as `audit_preservation`; changed, renamed, linked or unclassified
neighbor workflows remain rejected. Release-authority flags remain false.

The four new test modules are attached through the existing suite-contract
companion entry point. The pinned `ci/tools-tests.list` and
`ci/pytest-tests.list` remain byte-identical. CI does not download the model or
run native inference. Tests use explicitly synthetic archives, wheels,
framework objects and host observations to exercise rejection and lifecycle
paths. Local checks run on CPython 3.12.16; the native workflow enforces
CPython 3.11.16 on Ubuntu 24.04 x86_64.

The original 1.23 GB artifact download was unavailable through the current
connector during preparation of this delivery. Its GitHub metadata and job log
were read; the complete original artifact was not independently downloaded
locally. The new native workflow therefore performs mandatory original ZIP and
payload verification before installation. No native success record is included
in this code delivery.
