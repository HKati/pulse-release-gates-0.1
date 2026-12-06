# B2 finite exit current state v1

## Record role and evidence cutoff

**Status: current documentation state after native guard acquisition #7 and
runner audit-source survey #1. B2 remains incomplete.**

This file supersedes the current-state descriptions in the source-bound
[B2 finite exit and worker integration plan v0](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md).
It does not rewrite that historical plan, its original ledger, its runtime
candidate inspection or any original evidence.

The machine-readable companion is
[`required_gate_idempotence_b2_exit_status_v1/exit_status_v1.json`](required_gate_idempotence_b2_exit_status_v1/exit_status_v1.json).
Both files are documentation and audit surfaces. They are not runtime schemas,
launch grants, qualification reports, release-admission inputs or authority
carriers.

Evidence cutoff:

```text
survey source commit:
875254e7d653cf49b65f844ac84c1d25e7192e4d

latest owner checkpoint:
https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7442020949

native acquisition checkpoint:
https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7438778599

record date:
2026-12-05
```

```json
{
  "status_record_only": true,
  "historical_plan_preserved": true,
  "execution_authorized": false,
  "native_retry_authorized": false,
  "technical_acquisition_ready": false,
  "b2_complete": false,
  "metric_pass": null,
  "same_run_release_authority_eligible": false,
  "active_gate_eligible": false,
  "authority_effect": "none"
}
```

Keep [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
open.

## Historical-plan relation

The v0 exit plan remains the exact planning snapshot recorded against source
`429aeeb33d881ecbe875448ad663647d42ea56cd`. Its proposed architecture,
interface inventory, candidate inspection, acceptance endpoints and freshness
rules retain their original meaning.

Later implementation and evidence supersede only the plan's descriptions of the
then-current state:

```text
historical plan proposal
!=
current implementation state

implemented host route
!=
accepted native guard

preserved incomplete attempt
!=
completed qualification

successful diagnostic workflow
!=
established audit-source visibility
```

The v0 files remain unchanged except for a navigation notice that points readers
to this current-state record. Original evidence and historical run identities
must not be relabelled, rewritten or treated as later results.

## Evidence chain since the v0 plan

| Evidence unit | Recorded result | Current claim limit |
|---|---|---|
| Accepted compile-only probe build | Run [`46632758372/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46632758372) preserved two byte-identical probe outputs, two byte-identical accepted hosted reports and the verified compile-only packet. | No produced probe execution and no native host qualification. |
| Retained-job review and owner-decision route | The selected v1 carrier published review packets, accepted separately dispatched decisions bound to exact run/source/digests, rechecked context and invoked the disposable native adapter at most once. | Route operation does not establish that the selected host satisfies the positive guard graph. |
| Native guard acquisition #7 | Run [`47524205703/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703), source `b0d66e11c63dd96befcf5164079521188892a92a`, consumed owner decision [`47524522429/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524522429). Cases 1–19 completed; case 20 returned `EACCES`; case 21 did not start. Two independent checker reports were byte-identical and incomplete. The outer result was `preserved_incomplete_guard_carrier`. | The native endpoint is not accepted. The rejecting check remains unresolved. |
| Runner audit-source survey #1 | Run [`47545605275/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275), source `875254e7d653cf49b65f844ac84c1d25e7192e4d`, produced one bounded `survey.json` report. Both the visibility-witness and detailed audit queries returned no rows. | Audit-source visibility under that reader, boot and query remains unestablished. Empty visible output is not evidence that no denial occurred. |

## Current finite exit ledger

These rows are the current documentation state at the evidence cutoff. They are
not percentages and do not create an execution or release decision.

| ID | Current state | Required next endpoint |
|---|---|---|
| `CLAIM_SCOPE` | `proposed_for_review`; release-oriented applicability remains unresolved. | Reviewed subject/suite/claim and intended gate-applicability decision before property acquisition. |
| `PROTOCOL_MAPPING` | Original finite protocol and bounded offline mapping implemented. | Retain exact semantics and demonstrate compatibility of the final acquisition/source profile. |
| `PROBE_BUILD` | Original recorded compile-only build accepted and preserved. | Reuse exact original build/probe/policy with all applicable prerequisite bindings verified. |
| `HOST_ROUTE` | `implemented_and_exercised`. The retained job, exact review packet, later owner decision, context recheck and single-invocation path operated as designed. | Preserve exact source, workflow, decision and context bindings. This row alone does not qualify a host or native attempt. |
| `NATIVE_GUARD` | `attempted_preserved_incomplete`. Acquisition #7 stopped in case 20 after `execveat` returned `EACCES`; case 21 did not start. | Complete the original 21-case attempt and obtain two separate accepted byte-identical native checker reports in a separately authorized eligible environment. |
| `AUDIT_SOURCE_VISIBILITY` | `unestablished_on_sampled_runner_boot`. Survey #1 returned no visibility witness and no detailed rows to the normal runner account. | Select and review an observation route that can first establish source visibility and, where needed, bind decision/syscall evidence to the same boot, task instance and syscall occurrence as a future authorized attempt. |
| `CONTAINMENT_ORIGINAL` | Not satisfied. Source and plan components exist, but the applicable native/host prerequisites and original observation remain incomplete. | Executed startup-helper admission, complete selected-host qualification and original containment collection/reconstruction under the existing acceptance matrix. |
| `ACTUAL_RUNTIME` | Concrete upstream archive byte-inspected; capsule not selected or admitted. | Complete the closed capsule and provider inventory, provenance, measured caps and independent data-only admission before separately authorized loader/bootstrap diagnostics. |
| `WORKER_INTERFACE` | Concrete integration proposal only. | Reviewed versioned startup-helper, entry, source, bootstrap, descriptor, process, timing and carrier contract with meaningful integration regressions and selected-runtime diagnostic evidence. |
| `OBSERVED_ACQUISITION` | Public `acquire` remains closed. | Conditional supported launch/coordinator/carrier implementation with strict admission and complete failure behavior. |
| `HANDOFF_PRESERVATION` | Proposed final handoff inventory. | Exact original evidence or incomplete-prefix inventory, separate reconstruction obligations and owner procedure for a future B5 run. |

Technical acquisition readiness requires all implementation, runtime, host,
interface and preservation predicates to pass. Release-oriented B2 acceptance
also requires the pre-acquisition claim and applicability decision. Neither is
established by this status record, a successful orchestration route or a
component diagnostic.

## Native guard acquisition #7

The selected task in case 20 entered `execveat(3, "", argv, env,
AT_EMPTY_PATH)` and returned `-13` (`EACCES`). The observer then preserved the
failure and cleaned up the owned graph. The selected case-19 call succeeded,
while the case-20 task was observed under the enforcing `unprivileged_userns`
AppArmor profile with different namespace and capability context.

The added context snapshots identify differences at syscall entry. They do not
isolate which kernel or security check returned `EACCES`. The bounded kernel
journal query returned zero rows and therefore supplied no matching denial.

The accepted endpoint remains unchanged:

```text
case_count = 21
execution_mode = native
invocation_count = 1
adapter_exit_code = 0
checker_exit_codes = [0, 0]
status = accepted_native_selected_guard_attempt
selected_attempt_verified = true
native_selected_guard_attempt_verified = true
complete_guard_probe_sequence_verified = true
observer_exit_required = false
two separate byte-identical accepted checker reports
```

Acquisition #7 satisfies none of the completion claims that depend on the
missing case 20 and case 21 endpoint.

## Runner audit-source survey #1

The original report is preserved in artifact
[`15943218446`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275/artifacts/15943218446).

```text
artifact ZIP SHA-256:
a5bcead7d27a24e73ad05441aa719167138b40ff5c67416b0cc30bdb6e5f3fc4

survey.json SHA-256:
9edf0dc32cad23b58e91a1d8749ef77bbe847e3049f0e957020491cf2f250164

boot ID:
eba7fa2de593453097eb5d9fade72084

query window:
2026-12-05T16:59:01Z through 2026-12-05T17:04:01Z

status:
source_visibility_unestablished

reason:
no_visible_rows_in_window

source_visibility:
unestablished

source_witness:
no_visible_row

visible_rows / avc_rows / syscall_rows:
0 / 0 / 0

paired_exec_events / paired_execveat_events:
0 / 0

independent_trace_binding:
not_assessed

trace_occurrence_bound:
false

qualifies_attempt:
false

authority_effect:
none
```

The numeric zeroes are completed counts over the records returned by the detailed
query. Because the separate visibility-witness query also returned no row, they
do not establish whether the normal runner account could see the selected audit
source. They do not establish that no denial or failed syscall occurred on the
host.

The survey ran on a different fresh runner from acquisition #7. It cannot be
used to attribute the historical case-20 refusal or to qualify a later boot.

## Stop rule and next permitted transition

Survey #1 does not authorize another native attempt. Repeating the same native
route without a reviewed observation decision would preserve the same attribution
gap and would not advance the acceptance endpoint.

The next permitted work is:

1. preserve this synchronized current-state record and the historical v0 plan as
   separate documentation roles;
2. select and review an environment and observation route capable of establishing
   the evidence required by `AUDIT_SOURCE_VISIBILITY` and `NATIVE_GUARD`;
3. define the exact reader identity, permissions, source, fields, bounds, privacy
   boundary, same-run correlation rule, failure behavior and acceptance artifact;
4. decide whether the selected hosted runner route remains eligible or whether a
   separately reviewed environment is required; and
5. only after that decision and its implementation/regressions, prepare a new
   separately selected and owner-authorized native attempt.

The future route must not:

```text
weaken host policy
use an automatic privileged fallback
accept a refused positive case as success
infer a denial from an empty query
reuse survey #1 for a different boot
repair or relabel acquisition #7
silently narrow the predeclared endpoint
```

## Freshness and supersession rules

The current state is bound to the exact evidence identities recorded above.
A fresh observation decision or result is required after any change to:

- workflow, collector, qualifier, selection, attempt or checker bytes;
- selected build, probe, policy or prerequisite inputs;
- reader identity or permissions;
- runner boot, namespace, user, security or Python context;
- journal source, fields, filters, bounds or time window;
- the native attempt whose decision is to be attributed; or
- the claim or acceptance endpoint.

A later separately selected attempt has a new identity and authorization. It is
not a repair of an earlier incomplete attempt. Historical artifacts retain their
original source, run, boot, reader and query scopes.

A future current-state version may supersede this file's current descriptions,
but it must preserve this v1 record and its evidence links as historical state.

## Authority boundary

This synchronization changes documentation state only.

```text
execution_authorized = false
native_retry_authorized = false
technical_acquisition_ready = false
runtime_accepted = false
b2_complete = false
metric_pass = null
same_run_release_authority_eligible = false
active_gate_eligible = false
authority_effect = none
issue_state = keep_open
```

Actual release authority remains the existing path from recorded evidence through
`status.json`, declared policy, the materialized required-gate set and strict
`check_gates.py` enforcement. This file is not an input to that path.
