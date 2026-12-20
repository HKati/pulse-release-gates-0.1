# Full fresh Qwen workload execution v0

## Observed prerequisite

The owner-dispatched [native qualification run 50647111545, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50647111545)
completed successfully on 2026-12-20 from source
`632cc0a277621ac143d01f50740348fff7421a5d`. Its job ran for 3 minutes 3 seconds.
It installed the preserved CPU environment offline, loaded Qwen in two fresh
processes, generated four unscored probe responses, observed resource use and
cleanup, and independently checked installation bytes and tokenization/decoding.

The original artifact is preserved unchanged as
[`native-qualification-50647111545-1.zip`](../../../PULSE_safe_pack_v0/examples/next_reference_full_workload_v0/native-qualification-50647111545-1.zip).
Its 1,320,043 bytes have SHA-256
`fe4b8b96ec9fa0de9da5a5e319647c3b0d834149c83c361a8fd682f6c17559e2`.
The ZIP contains 76 files, including the final qualification record and its
75-entry evidence inventory. The source snapshot contains 39 files bound to
the exact executed commit. A derived reader summary with record digests is in
[`native-qualification-observed.json`](native-qualification-observed.json).

| Observed quantity | Worker 1 | Worker 2 |
| --- | ---: | ---: |
| PID | 2598 | 2620 |
| Startup and model-ready time | 8.232274924 s | 8.104870514 s |
| Q2 probe elapsed time | 0.750623806 s | 0.744479808 s |
| Q3 probe elapsed time | 21.889550138 s | 21.744365031 s |
| Cgroup memory peak | 2,421,387,264 bytes | 2,420,723,712 bytes |
| Q2 input / continuation tokens | 55 / 2 | 55 / 2 |
| Q3 input / continuation tokens | 837 / 86 | 837 / 86 |
| Exit code | 0 | 0 |

Both services had complete observed cleanup and zero memory-event counters,
including OOM. Their complete effective configurations, token sequences and
decoded text agreed. The actual `cpu.stat` records include
`core_sched.force_idle_usec: 0`; the corrected counter reader accepted and
preserved that field. Both probe types stopped at EOS before their respective
32/256-token limits.

The local archive review checked the ZIP, every evidence entry, the source Git
blobs and the preserved cross-process outputs. The compact archive excludes
model weights, wheels and the installed venv. Consequently, this archive review
does not rerun inference or reproduce the runner's installed-byte and tokenizer
checks locally. The recorded native result establishes the four-probe scope;
maximum-budget runtime and all 354 fresh calls remain unobserved at this commit.

## New execution unit

This delivery implements the next dependency: all 150 Q2 and 204 Q3 calls as a
fresh, unscored Qwen workload, with a separate profile, controller, worker,
independent checker and manual workflow. The successful native archive is a
fixed prerequisite. Its records keep their original four-probe interpretation.

The original preparation stays pinned to run `50543158826 / 1`, source
`55f64d11052266c64fe80bb59036f3c8e8980f16` and artifact `17331992027`.
Its 1,234,573,705-byte ZIP has SHA-256
`3b11e993cd7a560c0b856ef9a849cebbdfd2ed47d6bb42735908b2c86da7c24c`.
The intake checks the GitHub identity, successful first attempt, owner, source,
artifact digest, size and availability before extraction. It receives the only
Actions read token. The original source is checked out separately, and the
original preparation checker runs against that source. Installation and native
services receive a minimal environment without the token and with network
access denied by the observed service boundary.

The new source inventory binds the current control commit, its complete helper
closure, the new profile and workflow, and the original qualification ZIP.
The new profile is
[`next_reference_full_workload_v0.json`](../../../PULSE_safe_pack_v0/profiles/next_reference_full_workload_v0.json).
The model remains the pinned Qwen2.5-0.5B-Instruct selection: CPU FP32, eager
attention, one intra-op and one inter-op thread, greedy generation and seed
1729. The original seven model files and 30 CPU wheels remain selected.

### Fixed workload and worker order

| Segment | Input membership and order | Fresh workers | Calls per worker | Calls |
| --- | --- | ---: | ---: | ---: |
| Q2 | `q2fx-001` through `q2fx-050`; repeats 1, 2, 3 consecutively per group | 5 | 30 | 150 |
| Q3 | All 204 constructor inputs in their exact source order, including `Q3P2-098-L` | 17 | 12 | 204 |
| Total | Q2 followed by Q3 | 22 | fixed by segment | 354 |

Every Q2 worker holds ten complete three-repeat groups. Every Q3 worker holds
twelve consecutive inputs. This schedule is fixed before model execution.
There is no subset, retry, resume, replacement, padding, reordering or
outcome-selected worker boundary. Historical requests provide input provenance;
the new Qwen requests and their 354 occurrences have new model/profile-bound
identities. Historical answers and probe outputs are not used as new responses.

Each worker loads a fresh model and emits READY with its fixed membership,
observed runtime and complete generation configuration. The controller sends
`GO <global ordinal>` for the exact next occurrence. Each call resets the seed,
uses fresh input tensors and a fresh generation configuration, and carries no
conversation history or past-key-value state from an earlier call. The response
preserves full input token IDs, continuation IDs, decoded text and UTF-8 bytes,
EOS/budget stop reason, and before/after effective configuration.

After the worker's exact count, the controller samples cgroup memory and CPU
counters while the process remains alive, sends STOP, requires an empty output
tail and exit zero, and observes complete cleanup before starting the next
worker. All 22 worker PIDs and service units must be distinct. The inherited
`pulse-q2-...` service prefix identifies the unchanged generic containment
harness; the full-workload records have their own types and bindings.

### Prospective refusal bounds

| Resource or phase | Bound |
| --- | ---: |
| Per-service memory / swap | 4 GiB / 0 |
| CPU quota / task count | 100% / 64 |
| Installation / installation check | 480 s / 300 s |
| Model-ready observation per worker | 180 s |
| Individual Q2 / Q3 call | 120 s / 600 s |
| Each complete worker service | 900 s |
| Separate independent decoding check | 180 s |
| Whole controller, including preparation and checks | 18,000 s (5 hours) |
| GitHub Actions job | 330 minutes |

These are preselected stopping limits, not expected durations. A worker can
reach its 900-second limit before the sum of its individual call limits. The
whole controller can reach its five-hour limit before all worker ceilings are
used. Either event stops the run and preserves partial failure evidence without
claiming full completion. The previous native profile, its 900-second service
check and the generic harness's limits are unchanged.

## Independent result verification

The checker does not import the full worker or controller. It reconstructs the
complete workload from the original source, compares the exact 354-occurrence
and 22-worker roster, and requires externally supplied current-source, run and
record digests. It verifies the immutable qualification prerequisite, original
preparation receipt, current source inventory and installed environment.

Inside the independently checked venv, it retokenizes every prompt and decodes
every continuation. It checks full generation settings, request and process
bindings, continuation completeness, EOS/budget semantics, exact record order,
external monotonic timings, resource bounds, exit status, empty tails and
cleanup before the next worker. Source and installation inventories are checked
again after verification. Missing, extra, duplicated, reordered or rebound
records fail verification.

The result's `full_workload_completed` property describes this new finite
execution only. Q2 repeatability is reported as an observation. Neither property
is a metric result or a release decision. The result retains
`capture_authorized=false`, `production_gate_eligible=false`,
`metric_result=null` and `authority_effect=none`. The workflow is explicitly
classified as `audit_preservation` without required-gate, attestation or release
participation; a changed file or a copy under another path requires review.

## Owner execution after merge

1. Open [Next reference full workload v0](https://github.com/HKati/pulse-release-gates-0.1/actions/workflows/next_reference_full_workload_v0.yml).
2. Select `main` and enter the exact full current `main` commit in `source_commit`.
3. Start a fresh manual run as `HKati`. The workflow requires attempt 1, both
   owner identities and equality of the selected source, `GITHUB_SHA` and
   `GITHUB_WORKFLOW_SHA`.
4. Review the run and the preserved
   `next-reference-full-workload-<run_id>-<attempt>` artifact. It contains the
   source and workload bindings, per-worker records, independent checker result
   and `full-workload.json`. Failure evidence is uploaded from the same bounded
   result directory. Model weights, wheels and the venv are not uploaded.

The preparation artifact's observed expiry is `2027-01-18T21:41:09Z`; if the
fixed artifact is no longer available, intake blocks. No new preparation is
silently substituted. New result artifacts have 30-day Actions retention and
must be preserved and independently reviewed before relying on them later.

## Remaining proof dependencies

A successful full-workload execution supplies fresh Qwen response evidence.
Separate work remains for dependent family requests, external evaluator
observations, Q1/refusal/sanitizer labels, native EPF/idempotence, Q4 population
and applicability checks, and current-run admission for the new subject. This
delivery does not close Step 5C/5D or change historical Q2/Q3/family results.

Local tests use synthetic runtimes and adversarial evidence to check protocol,
binding, failure and lifecycle behavior. They do not execute the 354-call model
workload or claim a native full-workload result. The five companion test modules
are registered through the existing required-suite entry; both fixed test-list
manifests retain their original bytes.
