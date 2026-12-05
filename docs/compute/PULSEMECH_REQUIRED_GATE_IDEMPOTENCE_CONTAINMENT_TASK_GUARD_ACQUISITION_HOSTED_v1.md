# B2 selected native guard acquisition v1: seccomp fatal-stop observation

## Scope and current result

This revision corrects the observation of a narrowly defined intermediate
syscall-exit stop after a forbidden syscall has entered seccomp's fatal path.
It introduces explicit v1 qualification, selection, attempt and retained-job
carrier identities. It preserves the original v0 implementation, original
compile-only build, policy and failed acquisition bytes.

Scripted and offline validation does not supply native qualification. Actual
owner-dispatched v1 attempts are preserved below. The latest selected attempt,
acquisition `47524205703/1`, completed cases 1–19, returned `EACCES` in case 20
and did not start case 21. Audit-source survey `47545605275/1` then left source
visibility unestablished for the sampled normal runner account. The complete
21-case endpoint remains required, but no new native attempt is authorized until
a reviewed environment and observation-route decision exists. A successful old
decision cannot authorize a new job.

```text
runtime_accepted = false
b2_complete = false
metric_pass = null
authority_effect = none
```

Keep [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.
The evidence-bound current state is recorded in the
[B2 finite exit current state v1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md).
The [finite B2 exit plan v0](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md)
remains a source-bound historical planning snapshot.

## V1 self-exec refusal and bounded diagnostics

The later [v1 acquisition 47163044209 / 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47163044209)
used source `02b1013da73e15e106885be4d21456b74d82d80f` and consumed the successful
[owner decision 47174031093 / 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47174031093)
before its review deadline. The controller recorded one native adapter
invocation and successful context/control-plane rechecks. Its final adapter
exit and both attempt-checker exits were one. The original acquisition remains
`incomplete` with `guard_carrier_native_adapter_failed`.

Replaying the unchanged original events through the exact v1 `TraceState`
finishes cases 1 through 19. In particular, case 2 records the expected natural
`SIGSYS` after the intermediate fatal-pending stop. This establishes that the
earlier observation correction handled that recorded sequence; it does not
complete the whole guard qualification.

Case 20, `graph_inheritance`, records the following selected-task sequence:

| Sequence | Original observation |
|---|---|
| 174 | Task 3315 enters `execveat(3, "", argv, env, AT_EMPTY_PATH)` |
| 178 | The syscall returns `-13`, with `is_error=1`: `EACCES` |
| 179 | The observer begins failure cleanup |
| 180–182 | One owned pidfd `SIGKILL` request for each remaining task |
| 191 | The wait queue is drained; no unresolved task is recorded |

The qualification failure is `containment_guard_qualification_exec_failed`.
Only 20 case records exist; case 21 did not start. At the failed stop the
outer-visible UID/GID fields are 1001, `NoNewPrivs=1`, `Seccomp=2` and one filter
is installed. The same probe's case-19 self-exec succeeded before the namespace
graph. These observations do not identify which kernel or security-policy
check returned `EACCES`. The original trace lacks the child's namespace maps,
current LSM label and descriptor-3 metadata at that stop. Neither a permission
change nor a namespace-map or security-policy change follows from this evidence.

### Original v1 evidence identities

The four original archives were downloaded and their bytes verified. They are
retained together in the separate review/evidence package for this diagnostic
change; no reconstructed ZIP replaces an original archive. The GitHub artifact
links below remain subject to the workflow's retention period.

| Original artifact | Bytes | SHA-256 |
|---|---:|---|
| [Acquisition](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47163044209/artifacts/15758114544) | 26066186 | `5b7e7b7ae3eeb61156d0b3457e24ac8f76e45bff815985f9efb6fdbd73197b53` |
| [Review](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47163044209/artifacts/15753978147) | 287577 | `93e2953a65a49eea0a96718ba695676ce0657b4a01e13f553e1052300ab37956` |
| [Decision](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47174031093/artifacts/15759103670) | 1149 | `3f7177064053594542679f8103bc1d80c22f523cb4c152481351c70070586e5a` |
| [Verification](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47163044209/artifacts/15760511011) | 1618 | `a1f9958812941deb50593a8a2ced3bc124c51ced79e96ba84a4a64c45825bd24` |

The original `attempt/qualification.json` is 6691600 bytes, SHA-256
`6044c999190a1f3599738fc7e314a99e7a06f00d75862b156271d0061bc55417`.
Separate offline attempt and outer checks reproduced the uploaded reports
byte-for-byte as `preserved_incomplete_selected_guard_attempt` and
`preserved_incomplete_guard_carrier`. These are preservation results, not native
acceptance or missing-tail reconstruction.

### Diagnostic collection and publication

The refusal diagnostic makes one best-effort collection per suite, only
after a selected fd-3 self-exec returns a negative errno in case 19, 20 or 21.
The task must still be stopped, tracked and bound to its pinned proc directory.
The record binds its case, task/starttime, observer, probe digest, original
stat/status digests and raw syscall-exit information.

The fixed read roster is:

| Observation | Read limit |
|---|---:|
| `uid_map`, `gid_map` | 128 bytes each |
| `setgroups` | 32 bytes |
| `attr/current`, `attr/apparmor/current` | 256 bytes each |
| `fdinfo/3` | 256 bytes |
| `ns/user`, `ns/mnt` links | 64 bytes each |
| `fd/3` link | 128 bytes |
| `fd/3` metadata | Device, inode, mode, owner/group IDs and size only |

Proc reads retain the nonblocking/no-follow flags. The fd-3 magic link is
followed only for file metadata. The extension neither opens that executable
for content nor changes permissions, namespace mappings, capabilities, LSM
policy, syscall returns or process memory. It performs no extra probe
invocation or retry.

Collection has a cooperative 100 ms budget bounded by the existing case
deadline. Time is checked before operations and within bounded reads; this
cannot preempt an individual kernel operation and is not a hard latency
guarantee. Read errors and oversized fields are explicitly unavailable. If the
serialized record exceeds 4096 bytes, lower-priority observations are marked
omitted until the identity-bearing record fits.

Publication occurs after the existing cleanup and descriptor closure. It uses
one nonblocking write of at most 4096 bytes to adapter stderr, then restores the
previous blocking flag. A short write, interruption or unavailable stderr can
lose part or all of this diagnostic; there is no retry. The controller already
retains this channel as `logs/native-attempt.stderr` in the acquisition packet.
The probe's own `stderr_hex` remains a separate, unchanged field.

The diagnostic is labelled `diagnostic_only=true`, `qualifies_attempt=false`
and `authority_effect=none`. It is not inserted into qualification records or
accepted by a checker as evidence of completion. Collection/publication errors
cannot replace the original `exec_failed` failure or prevent owned cleanup.

This producer-only change remains on the v1 workflow pair with a newly selected
source commit and fresh owner decision. Probe bytes, historical v0 contracts,
v1 checkers, schemas, accepted event language, all 21 cases and the one-invocation
limit remain unchanged. The next run is intended to collect the missing access
evidence; the underlying refusal is not claimed to be repaired.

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

Preserve the qualification and verification artifacts:

```text
required-gate-containment-task-guard-acquisition-v1-<run_id>-1
required-gate-containment-task-guard-verification-v1-<run_id>-1
```

An incomplete prefix remains `preserved_incomplete_guard_carrier`. Forced host
loss or cancellation can still prevent complete publication. Preserved API JSON
does not independently authenticate the owner or the physical invocation count.
An accepted selected guard result applies to its recorded context; it does not
qualify a later job or complete the original containment/runtime route.

## Case-20 AppArmor audit diagnostic

[Acquisition 47309756064/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47309756064)
reached case 20 after owner approval. Its diagnostic records EACCES from the
selected fd-3 exec and the enforcing profile `unprivileged_userns`. The
preserved acquisition ZIP has SHA-256
`7d90cddbc0f1250098287e52154d12e5a0214afda120a90269b83a5c0b65709f`.
It contains no matching kernel audit record. Attribution remains open.

On the next manual acquisition, preflight requires one visible kernel-facility
journal entry from this boot with a kernel source timestamp. Missing access
stops the job before review publication. A readable journal establishes access
to that transport only. Ubuntu may deliver audit records elsewhere or suppress
them. The workflow uses the runner account's current access.

After an acquisition, inspect the separate artifact
`required-gate-containment-task-guard-exec-audit-v1-<run_id>-1`.
Its preflight and collection JSON identify the run, commit and boot. Collection
reads up to 64 kernel records in a narrow wall-clock interval, with an eight-
second and 256 KiB output limit. It publishes only the correlation result and
selected fields. Kernel receipt time alone is insufficient. A positive
correlation requires the audit wall time and kernel source time to agree with
the original exec interval, plus an exact PID, operation, enforcing profile,
selected memfd name and execute masks. The process start time and original
stop hashes bind the trace-side identity. The journal comparison binds the
object by name; it supplies no independent inode or probe-byte attestation.

| Result | Interpretation |
| --- | --- |
| `matching_denial_recorded` | A single matching AppArmor exec denial was recorded for this interval. This adds diagnostic evidence for this case only. |
| `not_applicable` | The same-boot qualification contains no recorded case-20 exec failure. |
| `cause_unresolved` | Zero or multiple rows satisfied the correlation. Audit delivery, timing and naming differences can affect visibility. |
| `evidence_unavailable` | Check the reason in the JSON. The preflight, native diagnostic, original trace or bounded journal query was missing, incomplete or unsuitable. |

If preflight stops or attribution remains unresolved, inspect the reason
before planning another run. The qualification endpoint, #2879 and release
authority are decided by their existing contracts.

## Comparing the selected exec in cases 19 and 20

[B2 acquisition 47454476879/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47454476879)
used source `ac3904aa6ac579b36faf319ca26386757e37663f` and consumed
[owner decision 47454927322/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47454927322).
Case 19 reached the selected exec entry at event 142 and returned zero at
event 146. The case-20 grandchild reached its entry at event 176 and returned
`EACCES` at event 178. Case 21 did not start. The kernel journal preflight
passed. The [original audit report](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47454476879/artifacts/15904582067)
recorded `cause_unresolved` with reason `no_matching_record`. That report
omits the journal-row counts and the original acquisition predates entry
snapshots. Those observations are unknown for this run.

### Reading the entry snapshots

For a fresh acquisition, open `logs/native-attempt.stdout` in the acquisition
ZIP. The adapter can publish up to two newline-terminated JSON records of type
`containment_guard_selected_exec_entry_diagnostic_v1`, one for case 19's
original task and one for case 20's grandchild. Both observations
use the selected fd-3 exec entry stop, before the observer resumes the
task. Each reads the same bounded fields listed under **Diagnostic collection
and publication**. They include the user and mount namespace links, UID/GID
maps, security labels and fd-3 identity and metadata.

Join each complete line to its own case in `attempt/qualification.json`
using the case, PID, task start time, observer PID, probe digest, raw syscall
entry bytes, and hashes of the stopped task's stat and status bytes. The
archived status bytes carry the task's observed UID, GID, NoNewPrivs and
seccomp fields. The capture timestamp falls between
the task's preceding resume and the timestamp of its entry wait event. Read the
subsequent exec event or syscall return from that case's transcript to
establish the outcome. Compare the same field across cases only when both
records report it as captured. A captured empty mapping has zero bytes.
An unavailable, omitted, missing or truncated observation supplies no value.

The observer uses the existing pinned proc descriptor and a cooperative
100 ms read budget within the case deadline for each snapshot. It attempts
one nonblocking write of at most 4096 bytes per selected case after cleanup.
The kernel may return a short write. The original refusal record remains in
`logs/native-attempt.stderr`. The probe's own output stays in its case record.
The entry snapshots are diagnostic only (`qualifies_attempt=false`,
`authority_effect=none`).

### Reading the case-20 journal counts

Open `collect.json` in the separate exec-audit artifact.

| Field | What it counts |
|---|---|
| `journal_rows_returned` | All rows returned by the bounded, validated journal query for this boot. |
| `source_window_rows` | Returned rows whose entire source-time microsecond lies inside the original syscall interval. |
| `matching_rows` | Rows satisfying every existing audit identity, timing, operation and permission check. |

A complete result of `0 / 0 / 0` means the bounded query returned no rows.
A result of `1 / 1 / 0` means one row fell inside the interval and failed the
full match. Exactly one match is required for `matching_denial_recorded`.
A failed query leaves all counts null. If processing stops after a count
is established, that count is retained and unestablished counts remain null.
Historical reports without these fields have unknown counts. A missing
or ambiguous match leaves the cause of the refusal open.

## Read-only survey of the runner audit source

[Acquisition 47524205703/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703)
recorded case 20 returning `EACCES`. Its [audit artifact](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703/artifacts/15934378082)
contains zero returned kernel rows, zero rows inside the source interval and
zero full matches. That query selected `_TRANSPORT=kernel`, facility 0. The
[issue checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7438778599)
retains the unresolved cause.

The separate [B2 runner audit source survey v0](../../.github/workflows/b2_runner_audit_source_survey_v0.yml)
samples the existing system journal on one fresh Ubuntu 24.04 runner. The
owner dispatches this workflow on `main` with the full reviewed commit in
`expected_source_commit`. Use a new dispatch for each sample. It has one job
with a five-minute limit. Its only measurement is a read under the runner
account. No task-guard probe or owner-decision workflow is involved.

Both queries select the same boot and the same five-minute journal time
window, with `_TRANSPORT=audit` and `SYSLOG_FACILITY=4`. The first looks for
one row of any audit type as evidence of visibility. The second reads at
most 256 usable AVC/SYSCALL rows. An extra row detects overflow. Each query
has an eight-second timeout. Reported time bounds describe the journal
query. The collector does not use journal receipt time as an execution
timestamp.

Open `survey.json` in the artifact
`b2-runner-audit-source-survey-v0-<run_id>-1`. The report carries the source
commit, run, attempt, queried boot and time window. The workflow summary
shows selected counts. Only aggregate observations and run metadata are
published.

| Report field | Interpretation |
|---|---|
| `source_visibility`, `source_witness` | A valid row establishes visibility in the sampled view. A successful empty read gives no proof that an audit channel is disabled or that all records are accessible. |
| `visible_rows`, `avc_rows`, `syscall_rows` | Returned detail rows and their type counts. A different audit type can establish visibility while all three detail counts are zero. |
| `paired_exec_events` | Unique observed groups with one AppArmor exec denial and one matching failed x86-64 execve or execveat returning `-13`. Boot, audit source timestamp, serial and subject PID agree within each pair. Both permission masks include execute. |
| `paired_execveat_events` | Subset with x86-64 syscall 322. It can concern any executable in the sampled boot. |
| `ambiguous_event_groups`, `unpaired_candidate_groups` | Candidate groups with competing records, or without a matching companion in the visible set. |
| `source_monotonic_rows`, `paired_exec_events_with_source_monotonic_on_both_rows` | Presence of a well-formed source monotonic field. These counts do not establish task lifetime, timestamp accuracy or agreement with a separate observer. |

A numeric zero records a completed count over the visible sample. A null
marks a count that could not be established. A valid source witness remains
recorded even if a later detailed read exceeds its bounds. A successful
workflow means the survey report was produced. Read its `status` and
`reason` to determine what it observed.

For a positive execveat pair, the next question is whether a decision and
syscall pair could also be tied to a particular independently observed task
instance and call. For an empty, incomplete or ambiguous sample, the
corresponding question remains open. The survey runs on a different machine
from acquisition #7. It grants no native qualification or release authority.

### Survey #1 result and stop rule

Owner-dispatched survey
[`47545605275/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275)
ran at source `875254e7d653cf49b65f844ac84c1d25e7192e4d` and published artifact
[`15943218446`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275/artifacts/15943218446).
The original artifact ZIP has SHA-256
`a5bcead7d27a24e73ad05441aa719167138b40ff5c67416b0cc30bdb6e5f3fc4`;
its `survey.json` has SHA-256
`9edf0dc32cad23b58e91a1d8749ef77bbe847e3049f0e957020491cf2f250164`.

The visibility-witness and detailed queries both returned no rows on boot
`eba7fa2de593453097eb5d9fade72084` during the selected five-minute window.
The report records `source_visibility_unestablished`,
`source_visibility=unestablished`, `source_witness=no_visible_row`, zero detail
rows and zero pairs. The zeroes describe the returned detail set; they do not
establish that no denial or failed syscall occurred on the host.

Survey #1 ran on a different machine from acquisition #7 and supplies no
historical attribution. It does not authorize another native attempt. The next
permitted transition is a reviewed environment and observation-route decision
that fixes the reader, permissions, evidence source, same-run correlation rule,
privacy boundary, failure behavior, acceptance artifact and freshness rule.
The exact state and supersession boundary are retained in the
[current B2 status record](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md)
and the
[owner checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7442020949).

## Offline validation and CI scope

The v1 suites exercise authored valid/invalid transcripts, actual producer
control flow with scripted backends, independent raw reconstruction, source and
build admission, version isolation, exact decision chronology, expiry and
context drift, one-invocation behavior, cleanup failures and preservation.
They also retain the original failed trace as failed evidence.

The new workflow bytes receive exact normative-inventory classifications.
Changed bytes or aliases do not inherit them. The seven v1 offline suites run
once through the already registered inventory test. The 190-entry tools and
41-entry pytest manifests are unchanged.

The synthetic R2 source fixture excludes only the four exact preservation ZIP
paths listed above, in addition to its historical exclusions. Sidecars, aliases
and unrelated ZIPs remain source entries, and any newly declared R2 dependency
on an excluded path fails the fixture. The production 8 MiB source-entry limit
is unchanged.

The next decision needed is a reviewed environment and observation route.
Survey #1 did not establish audit-source visibility and does not authorize a
fresh native endpoint. Only after that decision, its implementation and its
applicable regressions may a separately selected owner-reviewed native attempt
be prepared. Later obligations still include executed startup-helper admission,
complete applicable host qualification and original containment
acquisition/reconstruction.
