# B2 selected native guard acquisition v1: seccomp fatal-stop observation

## Scope and current result

This revision corrects the observation of a narrowly defined intermediate
syscall-exit stop after a forbidden syscall has entered seccomp's fatal path.
It introduces explicit v1 qualification, selection, attempt and retained-job
carrier identities. It preserves the original v0 implementation, original
compile-only build, policy and failed acquisition bytes.

Development validation uses data-only reconstruction and scripted process
backends. It supplies no new native qualification. The complete 21-case endpoint
must still be obtained in a fresh selected job with a later, exact owner
decision. A successful old decision cannot authorize that new job.

```text
runtime_accepted = false
b2_complete = false
metric_pass = null
authority_effect = none
```

Keep [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.
The remaining obligations are recorded in the
[finite B2 exit plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md).

## Original failed acquisition, preserved without reinterpretation

The original [acquisition 47079421949 / 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47079421949)
used source `1637f920647bc31f264e5d9eb44aa81c629cc8bf`.
The later [owner decision 47081727639 / 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47081727639)
completed successfully and was consumed before the review deadline. The
controller recorded one adapter invocation, fresh context verification and a
control-plane recheck. This attempt failed during native observation.

The acquisition failure was `guard_carrier_native_adapter_failed`; the inner
qualification failure was
`containment_guard_qualification_negative_syscall_returned`.
Only two case records were present out of the required 21. Case 1 completed;
case 2, the forbidden `fork` case, ended with observer cleanup.

The second case's original events record the following sequence:

| Sequence | Recorded event | Relevant original values |
|---|---|---|
| 116 | Successful guard installation | `NoNewPrivs=1`, `Seccomp=2`, one filter |
| 134 | Forbidden syscall entry | x86-64 `fork`, number 57, six zero arguments |
| 135 | Tracer resumes the selected task | `syscall`, signal 0 |
| 136 | Intermediate syscall-exit stop | result 57, `is_error=0`, unchanged instruction/stack pointers, `Seccomp=3`, `SigPnd=0000000040000000` |
| 137 | Observer starts failure cleanup | No natural terminal status recorded yet |
| 138 | Observer sends `SIGKILL` | signal 9, successful pidfd signal call |
| 140 | Task terminates | wait status 9 |

The old checker rejected sequence 136 and the producer killed the task during
cleanup. The recorded `SIGKILL` cannot establish the expected natural `SIGSYS`
termination. The original acquisition therefore remains incomplete under both
the historical interpretation and this correction. No missing tail is inferred
or synthesized for the original record.

The upstream
[seccomp implementation](https://linux.googlesource.com/linux/kernel/git/torvalds/linux/+/cdb3033e191fd03da2d7da23b9cd448dfa180a8e/kernel/seccomp.c)
and the [March 2026 ptrace discussion](https://lkml.iu.edu/2603.2/13568.html)
describe a fatal seccomp path with register rollback and an intermediate exit
stop before `SIGSYS`. They explain why the recorded result can equal the
original syscall number. They do not authenticate the hosted kernel binary or
replace the required terminal observation.

### Original archives

All four archives below retain their exact downloaded bytes. They are data for
reconstruction, never executable inputs for development tests.

| File in the preservation directory | Bytes | SHA-256 |
|---|---:|---|
| `acquisition_47079421949_1.zip` | 20010228 | `95a766932eaffa51b50f13c143a97cfa05255c0dde22358ad4f2af079479c18c` |
| `review_47079421949_1.zip` | 272179 | `e095b7a729274d284ea7f1a03f0e0b8c23d3b23771ee59d0cadfea075dd6f4cd` |
| `decision_47081727639_1.zip` | 1149 | `61e61889f4600e15d96cb61164f80027d036e873515c87b532049bf7d21641d3` |
| `verification_47079421949_1.zip` | 1618 | `2b5c464769f10c6f7a5cd005bcb19f1031a106bab822f124b4c9bc3ad080306a` |

Directory:
[`required_gate_idempotence_containment_task_guard_acquisition_v1/preservation/`](required_gate_idempotence_containment_task_guard_acquisition_v1/preservation/).
The [checksum file](required_gate_idempotence_containment_task_guard_acquisition_v1/preservation/SHA256SUMS.txt)
lists the original digests. The original outer result verifies the preserved
58-member inventory and explicitly reports `prefix_preservation_only`.
Its unchecked decision-count default is not evidence that no decision arrived;
the original decision files and controller observations record its consumption.

## The v1 observation rule

`TraceState` may retain a fatal-pending state for one task only after that task
has reached a valid forbidden syscall entry under the verified installed guard.
The intermediate stop must satisfy all of the following relationships:

- The case, task identity, task role, stage, tracer and start time remain bound
  to the already observed negative entry.
- The syscall ABI, original number and arguments agree with that entry and the
  raw registers; instruction and stack pointers retain the selected values.
- The exit observation reports the original syscall number with no error flag,
  matching the narrowly supported rollback form.
- `NoNewPrivs` remains one, the installed filter count is unchanged,
  `Seccomp` is three, and `SigPnd` is exactly the `SIGSYS` bit.
- There is at most one such intermediate stop per task. The next resume for
  that task must be `PTRACE_SYSCALL` with signal zero.
- The next wait event for that task must be natural `SIGSYS` termination
  (wait status 31 or 159). A normal exit code 31 is a different status and fails.

The pending state itself never passes a case. Any other next stop for that
task, a repeated intermediate exit, birth or exec event, another syscall entry,
changed resume request/signal, another terminal signal, timeout, or cleanup kill
leaves qualification incomplete. Existing valid events from other tasks retain
their original graph rules; an unrelated task cannot discharge the pending
task's obligation. The previously supported direct entry-to-`SIGSYS` path remains
valid.

Both the producer's online checker and independent offline reconstruction use
this rule. The 21-case roster, original probe, original policy, per-case and
suite time limits, cleanup requirements, one-attempt bound and zero-retry rule
remain in force.

## Historical build admission and new observer binding

The retained [compile-only build 46632758372 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
was produced at source `623207c1eee4a8bd60bf54c9972787136e61dc4c`.
Its original request binds the entire historical 16-file selection/build source
inventory. Replacing the v0 observer and refreshing a hash would change that
inventory and invalidate historical reconstruction.

V1 therefore keeps the original build-admission checker and all frozen v0
source bytes intact. The unchanged admission preparer reconstructs the original
archive and obtains two fresh, byte-identical historical build reports. V1
selection records that build provenance separately from the corrected observer,
adapter and current selected context. The explicit
[observer admission policy](required_gate_idempotence_containment_task_guard_selection_v1/observer_admission_policy_v1.json)
binds the selected original build and the new route. A different build, probe,
policy, report or source inventory fails admission.

The original probe is reused as bytes only after that verification. This change
does not invoke a compiler or grant a native observation to an old artifact.
New v1 record/profile identities and versioned artifact names prevent a v0
selection, attempt, review or owner-decision packet from standing in for a v1
packet. The retained carrier's source inventory also binds the transitive
historical entry-plan checker used during admission.

## Active files

| Responsibility | V1 implementation |
|---|---|
| Raw qualification checker | [check qualification](../../tools/check_required_gate_idempotence_containment_task_guard_qualification_v1.py) |
| Observation producer | [qualifier](../../tools/qualify_required_gate_idempotence_containment_task_guard_v1.py) |
| Historical admission plus fresh selection | [selection checker](../../tools/check_required_gate_idempotence_containment_task_guard_selection_v1.py), [selection preparer](../../tools/prepare_required_gate_idempotence_containment_task_guard_selection_v1.py) |
| Selected single attempt | [attempt checker](../../tools/check_required_gate_idempotence_containment_task_guard_attempt_v1.py), [attempt runner](../../tools/run_required_gate_idempotence_containment_task_guard_attempt_v1.py) |
| Retained job and exact owner decision | [carrier contracts](../../tools/required_gate_idempotence_containment_task_guard_carrier_v1.py), [controller](../../tools/run_required_gate_idempotence_containment_task_guard_acquisition_v1.py), [outer checker](../../tools/check_required_gate_idempotence_containment_task_guard_acquisition_v1.py) |
| Separate manual workflows | [acquisition v1](../../.github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v1.yml), [owner decision v1](../../.github/workflows/required_gate_idempotence_containment_task_guard_decision_v1.yml) |

The [v0 hosted procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_HOSTED_v0.md)
remains the historical description of the old route. Use the v1 workflow pair
below for a newly reviewed attempt after this correction has been merged.

## Owner procedure after merge

First verify the merged `main` SHA and the source-bound correction. A fresh
workflow dispatch uses attempt one. The failed historical run is terminal;
its **Re-run jobs** action cannot provide a new selected attempt.

### 1. Prepare and retain a fresh context

Open **B2 containment task-guard selected acquisition v1**.

| Input | Value |
|---|---|
| Branch | `main` |
| `expected_source_commit` | Full reviewed merged `main` commit containing both v1 workflows |
| `acknowledgement` | `PREPARE_CONTAINMENT_TASK_GUARD_REVIEW_ONLY` |

This prepares and publishes a fresh review packet while keeping that same job
alive. It does not yet approve native execution. The review artifact is named
`required-gate-containment-task-guard-review-v1-<run_id>-1`.

### 2. Review while the first job is waiting

Inspect the original published selection, historical build admission, v1
observer bindings, selected environment and review manifest. The finite window
is at most 120 minutes after verified publication, constrained by the job's
reserved deadline. Do not wait for the acquisition job to finish before giving
the separate decision. If the context expires, preserve the result and prepare
a fresh run and review; no late decision revives the old context.

### 3. Publish the exact later decision

Open **B2 containment task-guard owner decision v1**, while the reviewed
acquisition job remains alive. Keep `main` at the reviewed source through the
decision and final verification.

| Input | Value |
|---|---|
| Branch | `main` |
| `target_run_id` | The new waiting acquisition run's ID |
| `target_run_attempt` | `1` |
| `target_source_commit` | The same full reviewed source commit |
| `selection_sha256` | Digest of that run's original `selection.json` |
| `review_manifest_sha256` | Digest of that run's original `review-manifest.json` |
| `decision` | `approve` only for an accepted review; otherwise `reject` |
| `acknowledgement` | `QUALIFY_CONTAINMENT_TASK_GUARD_ONLY` for approval; `REJECT_CONTAINMENT_TASK_GUARD_ONLY` for rejection |

The controller verifies the later completed v1 decision and original artifact
through the GitHub control plane, rechecks source and context, then consumes at
most one native invocation. Tokens remain in the controller; selection and
native subprocesses receive the same minimal environment without credentials.

### 4. Check the original endpoint and preservation

A green decision workflow only records the owner decision. Native acceptance
requires the acquisition's full 21-case endpoint, actual successful producer
exit, two independent accepted attempt-checker results and the outer result
`verified_recorded_native_guard_carrier`. These are conjunctive requirements;
an accepted-looking report cannot override a failing exit or missing evidence.

Preserve both final artifacts:

```text
required-gate-containment-task-guard-acquisition-v1-<run_id>-1
required-gate-containment-task-guard-verification-v1-<run_id>-1
```

An incomplete prefix remains `preserved_incomplete_guard_carrier`. Forced host
loss or cancellation can still prevent complete publication. Preserved API JSON
does not independently authenticate the owner or the physical invocation count.
An accepted selected guard result applies to its recorded context; it does not
qualify a later job or complete the original containment/runtime route.

## Offline validation and CI scope

The v1 suites exercise authored valid/invalid transcripts, actual producer
control flow with scripted backends, independent raw reconstruction, source and
build admission, version isolation, exact decision chronology, expiry and
context drift, one-invocation behavior, cleanup failures and preservation.
They also retain the original failed trace as failed evidence.

The new workflow bytes receive exact normative-inventory classifications.
Changed bytes or aliases do not inherit them. The five v1 offline suites run
once through the already registered inventory test. The 190-entry tools and
41-entry pytest manifests are unchanged.

The synthetic R2 source fixture excludes only the four exact preservation ZIP
paths listed above, in addition to its historical exclusions. Sidecars, aliases
and unrelated ZIPs remain source entries, and any newly declared R2 dependency
on an excluded path fails the fixture. The production 8 MiB source-entry limit
is unchanged.

The next experimental result needed is a fresh, owner-reviewed native endpoint
under v1. After that result is reconstructed, the next obligations remain the
executed startup-helper admission, complete applicable host qualification and
original containment acquisition/reconstruction described by the finite plan.
