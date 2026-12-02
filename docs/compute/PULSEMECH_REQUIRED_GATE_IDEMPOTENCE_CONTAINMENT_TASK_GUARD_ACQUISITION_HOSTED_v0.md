# B2 selected native task-guard acquisition carrier v0

Status: implemented retained-job acquisition route; actual selected native
execution and acceptance remain pending. Development base:
`95ecf35fe9285505a1ab392e5ab98107903318c6`, following the
[finite B2 exit plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md).

This unit supplies both manual workflows, original-input admission, the bounded
controller, a closed outer record and an independent data-only checker. It
connects the existing selection, native-attempt and qualification contracts.
It does not replace those contracts or execute an attempt during development.
Public property acquisition remains `observed_acquisition_not_ready`.

## Accepted input and remaining endpoint

Reuse the exact original
[compile-only build from run `46632758372/1`](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md).
Its source is `623207c1eee4a8bd60bf54c9972787136e61dc4c`. The preserved archive is
`required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46632758372_1.zip`
relative to this directory: 18,432,062 bytes, SHA-256
`abd4d799f13b7360379f2849bb716ab1c98cd043281dc8db00b2c12637fd61e9`.

The admission helper checks that archive's exact identity, complete original
member roster, selected build record, probe, policy and reports. All fourteen
original prerequisite bindings must be present and unchanged. Two fresh
data-only build-checker processes must exit successfully and reconstruct the
same original accepted report. Admission is written only after these checks.
An old accepted report alone cannot substitute for a missing prerequisite.
This route does not compile another probe.

The existing selection preparer then observes the current job's context using
the selected interpreter. The initial workflow acknowledgement permits this
preparation and the review wait. Native use requires a later completed owner
decision binding the exact published selection and review manifest.

An accepted selected native endpoint requires the unchanged full 21-case suite,
one native adapter invocation, adapter exit code 0, both attempt-checker exit
codes 0 and byte-identical reconstructed reports with all of:

```text
status = accepted_native_selected_guard_attempt
execution_mode = native
invocation_count = 1
selected_attempt_verified = true
native_selected_guard_attempt_verified = true
complete_guard_probe_sequence_verified = true
observer_exit_required = false
```

The outer complete result is `verified_recorded_native_guard_carrier`. A
preserved incomplete prefix is `preserved_incomplete_guard_carrier`; that
classification supplies no accepted native result. Neither classification
completes B2 or qualifies another job's context.

## Implementation map

| Component | Responsibility |
| --- | --- |
| [Acquisition workflow](../../.github/workflows/required_gate_idempotence_containment_task_guard_acquisition_v0.yml) | Keep one `ubuntu-24.04` job alive through preparation, publication, owner review, the bounded attempt and preservation. |
| [Decision workflow](../../.github/workflows/required_gate_idempotence_containment_task_guard_decision_v0.yml) | Publish one later `approve` or `reject` record for an exact target; execute no probe. |
| [Original-input admission](../../tools/prepare_required_gate_idempotence_containment_task_guard_acquisition_v0.py) | Retain and recheck the original build and all selected prerequisites before selection. |
| [Controller](../../tools/run_required_gate_idempotence_containment_task_guard_acquisition_v0.py) | Maintain source and context continuity, retrieve GitHub records and original artifacts, wait finitely and consume at most one native invocation. |
| [Shared carrier contract](../../tools/required_gate_idempotence_containment_task_guard_carrier_v0.py) | Validate exact origins, targets, manifests, decisions, timing and bounded inventories. |
| [Outer checker](../../tools/check_required_gate_idempotence_containment_task_guard_acquisition_v0.py) | Reconstruct the recorded complete or incomplete packet without executing its contents or contacting GitHub. |
| [Closed schema](../../schemas/required_gate_idempotence_containment_task_guard_acquisition_v0.schema.json) | Declare the outer record shape and explicit authority boundaries. |

The existing [manual acquisition procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md)
and its source, policy, selection, attempt and qualification versions retain
their meanings. The new carrier has its own source inventory and does not
silently widen a pinned v0 contract.

## Owner procedure after merge

This section describes a later owner operation. Merging this implementation or
passing its scripted regressions is not that operation's execution evidence.

### 1. Select the merged source and start preparation

Finish any intended merges first. Record the full current `main` commit that
contains both new workflows. Keep `main` at that exact commit until the separate
decision workflow has completed; do not merge another PR in this interval. The
decision workflow must execute from the same commit as the acquisition
workflow. A later unrelated merge does not invalidate
the historical compile-only build, but it changes the new workflow source that
must be selected.

Open **B2 containment task-guard selected acquisition v0** and use **Run
workflow**, with:

| Field | Value |
| --- | --- |
| Branch | `main` |
| `expected_source_commit` | Full reviewed current `main` SHA containing this implementation. |
| `acknowledgement` | `PREPARE_CONTAINMENT_TASK_GUARD_REVIEW_ONLY` |

The development base at the top of this document is not a future dispatch SHA.
Do not substitute it for the post-merge source. Use a new run, attempt 1; the
route rejects a rerun. The guard checks the exact repository and numeric ID,
owner, actor, triggering actor, event, main ref, workflow path, workflow SHA and
execution source. Checkout credentials are not persisted.

Preparation uses `/usr/bin/python3.12` on the selected runner, verifies that
executable's path, and binds its actual bytes and environment in the fresh
selection. An Ubuntu label, the compile-only host profile or an earlier survey
does not establish native namespace capability.

### 2. Review the published packet while the job remains alive

The acquisition publishes:

```text
required-gate-containment-task-guard-review-<run_id>-1
```

Its nine exact root members are:

```text
build-report-1.json
build-report-2.json
build_record.json
policy.json
prerequisite-admission.json
probe.elf
selection-verification.json
selection.json
review-manifest.json
```

Review the original selection, selected context and interpreter, prerequisite
admission, source inventory and declared native scope. The controller downloads
the original published ZIP and verifies its API digest, size, member roster and
byte equality with the locally selected review files before waiting for a
decision. It then writes the exact decision inputs to the acquisition job's
step summary. Use those original values; do not copy a previous run's target.

The job allows at most 30 minutes from its recorded preparation start to create
the selection, at most 120 minutes after verified publication for review, and
reserves at least 30 minutes before its 180-minute recorded deadline for the
attempt, checking and preservation. The actual deadline is the earlier of the
review limit and the reserved job deadline. Infrastructure cancellation can end
the job sooner. If review cannot finish within that window, preserve the
incomplete result and later select a new run and context.

### 3. Publish one exact owner decision

Open **B2 containment task-guard owner decision v0**, use **Run workflow** from
the same selected `main` source, and copy the target values from the held job:

| Field | Value |
| --- | --- |
| `target_run_id` | The held acquisition run ID. |
| `target_run_attempt` | `1` |
| `target_source_commit` | The held acquisition's exact selected source SHA. |
| `selection_sha256` | SHA-256 of the original reviewed `selection.json`. |
| `review_manifest_sha256` | SHA-256 of the original reviewed `review-manifest.json`. |
| `decision` | `approve` only after review; otherwise `reject`. Default: `reject`. |
| `acknowledgement` for approval | `QUALIFY_CONTAINMENT_TASK_GUARD_ONLY` |
| `acknowledgement` for rejection | `REJECT_CONTAINMENT_TASK_GUARD_ONLY` |

The decision workflow records data and uploads its original `decision.json`.
It does not execute the selected probe. The held controller independently reads
the completed decision run and artifact through the GitHub API. Both must
belong to the exact owner/repository, first attempt, source, workflow and target.
The decision must be later than verified review publication and within the
finite review window. A copied acknowledgement or a locally authored JSON file
does not satisfy that control-plane check.

The controller considers the bounded visible decision set, preserves the exact
original decision artifacts and rejects a matching rejection or conflicting
decision. An unfinished visible decision postpones invocation. Previously
observed eligible decisions cannot silently disappear. After the final fresh
scan, the controller rechecks the local source and remaining time reserve,
then consumes the invocation. A decision arriving after the final scan may not
be observed before invocation. This is a bounded observation of GitHub state,
not a globally atomic decision ledger: a later decision cannot revoke an
already consumed invocation. To reject before execution, publish the rejection while the
acquisition is still waiting, rather than racing an approval.

### 4. Inspect the final original packet and independent report

After the final source, publication, decision and context rechecks, the
controller writes a create-exclusive invocation marker before launching the
unchanged native adapter in one disposable process. The adapter receives the
same minimal environment used for selection, without the API credential. There
is no automatic second invocation or privileged fallback.

The final artifacts are:

```text
required-gate-containment-task-guard-acquisition-<run_id>-1
required-gate-containment-task-guard-verification-<run_id>-1
```

Retain both original ZIPs, their digests and run identity. The acquisition packet
contains the original build ZIP, review files and original published review ZIP,
decision records and original ZIPs, preserved API observations, source/context
rechecks, invocation marker, available native attempt, logs, checker outputs and
the sealed `acquisition.json`. The separate verification artifact contains the
selected acquisition-record digest, outer report and actual checker exit code.

The outer checker rechecks the exact packet inventory and source bindings;
reconstructs the published review archive, decision targets and timeline;
requires the final context, run, publication and invocation records; and invokes
the existing build, selection and native-attempt verifiers as data-only Python
functions. It checks the full native endpoint and equality of the two preserved
attempt-checker reports. A nonzero adapter/checker exit, incomplete suite or
unresolved observer termination cannot be promoted by an accepted-looking file.

## Bounded failure and trust

| Condition | Result |
| --- | --- |
| Missing or changed original prerequisite | Stop before native use; retain available admission prefix. |
| No completed matching approval before the deadline | Stop with an incomplete packet and zero native invocations. |
| Detected before invocation: rejection, conflicting decision, expired artifact, changed source/context or a rerun | Refuse consumption of the native invocation. |
| Timeout, output overflow or native observer termination | Preserve the available prefix; do not retry or report successful native cleanup. |
| Incomplete native sequence or nonzero adapter/checker exit | Retain the failure; no complete native carrier acceptance. |
| Forced cancellation or host loss | Final preservation may be incomplete or absent; `always()` uploads are not a guarantee of recovery. |

The controller limits individual native/checker subprocesses to 300 seconds
and each output stream to 1 MiB. Original admission checkers have their own
600-second and 64-KiB combined-output bounds. The carrier permits at most 512
files, 64 MiB per file and 256 MiB total; control JSON has tighter bounds.
Decision enumeration is limited to 1,000 visible runs and 32 matching decisions.
Bound overruns are refusals, not reasons to retry or weaken acceptance.

Authenticated HTTPS retrieval uses the selected GitHub token only inside the
controller. Artifact redirects receive a fresh request without that token.
The route explicitly trusts the GitHub control plane for the recorded workflow,
actor and artifact relationships. Preserved API JSON and a data-only checker do
not independently authenticate the owner, the API responses or the physical
number of invocations. The exclusive local marker enforces controller behavior
within this run; it is not external physical execution attestation.

The selected native result also retains the existing observer/kernel trust
boundary. The recorded host survey left positive namespace births unresolved.
If the original positive graph is refused, preserve that environmental result
and make an explicit new environment selection. Do not treat refusal as success,
install missing dependencies automatically, relax host policy or broaden the
native acceptance contract after observing a failure.

## Validation and finite B2 handoff

Focused tests cover original archive/admission bindings, first-attempt and
owner/source/target restrictions, decision ordering and conflict handling,
original artifact reconstruction, timeouts, context/source drift, invocation
consumption, incomplete preservation, complete-record joins and mutation
rejection. Native-positive paths use explicitly scripted stand-ins. They are
development regressions, not an actual guard observation.

The exact two workflow byte identities are classified by the normative
inventory. Altered copies and aliases remain unclassified. New regression
suites are called through the already registered inventory test; the existing
190-entry tools and 41-entry pytest manifests are unchanged.

This implementation advances `HOST_ROUTE` from proposal to a concrete route
ready for review and a separately dispatched attempt. `NATIVE_GUARD` remains
pending until its actual endpoint passes. `CONTAINMENT_ORIGINAL` still requires
the startup-helper admission, remaining complete same-context host qualification
and original containment collection/reconstruction. A terminated guard job's
qualification does not apply to a later job or observer; that later route must
perform its own applicable fresh qualification. The reusable probe bytes and
live host qualification have different lifetimes.

The real runtime, versioned worker interfaces, supported property acquisition,
B3/B4 integration and separately selected B5 reference retain the endpoints in
the finite exit plan. No runtime, property measurement or release is accepted
by this unit. Keep `b2_complete=false`, `metric_pass=null`,
`authority_effect=none`, and
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.
