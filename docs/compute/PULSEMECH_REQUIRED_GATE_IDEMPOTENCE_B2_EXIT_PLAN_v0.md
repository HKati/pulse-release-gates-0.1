# B2 finite exit and worker integration plan v0

> **Historical planning snapshot — superseded for current status**
>
> This document remains the source-bound B2 exit plan recorded at
> `429aeeb33d881ecbe875448ad663647d42ea56cd`. It is not the current B2
> operational status. Use the
> [B2 finite exit current state v1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md)
> and the latest
> [evidence-bound owner checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7442020949)
> for current state, unresolved conditions and the next permitted transition.
> Later evidence supersedes only this plan's current-state descriptions; it does
> not rewrite the historical plan, its original ledger or its evidence.

## Status and source boundary

**Status: concrete integration proposal and current evidence ledger. B2 remains incomplete.**

This planning unit is based on repository source
`429aeeb33d881ecbe875448ad663647d42ea56cd`, following the accepted recorded
compile-only preservation in [#3075](https://github.com/HKati/pulse-release-gates-0.1/pull/3075).
It consolidates the remaining route from the selected component protocol to a
supported observed acquisition. It adds a byte-inspected real CPython candidate
and a preferred execution architecture for review. It does not declare either
candidate acceptance or design acceptance.

The [exit ledger](required_gate_idempotence_b2_exit_plan_v0/exit_plan_v0.json)
and [runtime candidate inspection](required_gate_idempotence_b2_exit_plan_v0/runtime_candidate_v0.json)
are documentation companions. They are not runtime schemas, launch grants,
qualification reports or inputs accepted by a release-authority reader.

```json
{
  "planning_record_only": true,
  "execution_authorized": false,
  "technical_acquisition_ready": false,
  "b2_complete": false,
  "metric_pass": null,
  "authority_effect": "none"
}
```

This unit makes the remaining decisions and implementation boundaries reviewable
together. It supplies no execution grant, native acquisition, selected-runtime
acceptance, property result, gate activation or issue completion. New work enters
the ledger only with an identified dependency on a predeclared claim, a concrete
acceptance artifact and an explicit freshness rule. Keep
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.

## Original stage boundaries

The [accepted unit plan](PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#186-ordered-implementation-units-and-acceptance-conditions)
and [original protocol proposal](required_gate_idempotence_protocol_v0/protocol_proposal_v0.json)
remain unchanged.

| Stage | Required result | Boundary retained here |
| --- | --- | --- |
| B2 | Concrete finite subject/operator/case protocol and supported observation mapping; semantics, intended applicability, privacy, sources and expected occurrences fixed before acquisition. | Technical preparation and component qualifications do not themselves complete B2. |
| B3 | Property-specific calculation and independent reconstruction, including valid-positive and valid-negative cases and invalid-evidence rejection. | Synthetic development controls are not actual observations. |
| B4 | Dedicated intake, dispatcher and independent candidate admission, including current-run/source applicability and exact preservation. | An intended applicability rationale is not implemented release admission. |
| B5 | Separately selected and owner-authorized actual reference, preservation and independent reconstruction. | Reference validity does not require a positive metric; a valid negative remains negative. |

The original proposal already required recoverable source/runtime closure before
the actual reference. This plan consolidates that work rather than treating it
as a new implicit requirement. The
[November 29 owner checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7253917818)
also retains guard, full-host, containment and CPython/bootstrap obligations.

There are two distinct applicability decisions. B2 needs a reviewed claim,
subject/suite boundary and intended gate-applicability rationale before actual
property acquisition. B4 later implements and verifies current-run release
eligibility. This split avoids requiring completed B4 admission before B2 while
also preventing an unresolved applicability question from disappearing into B4.

## Proposed claim decision before property acquisition

This planning record retains the selected EPF snapshot-sanitizer composition
protocol and its original twelve cases. It proposes a finite implementation
route for that component. It does not accept the component as sufficient
evidence for `psf_idempotence_ok`. Before actual property acquisition, a reviewed
decision must fix the intended subject/suite boundary and gate-applicability
rationale. Current-run release admission remains a separate B4 obligation. A
component-only result may retain its narrow scientific meaning without
establishing release-oriented B2 acceptance or gate eligibility.

The proposed decision preserves:

- Protocol `epf_snapshot_idempotence_v0` and the selected implementation of
  `sanitize_snapshot_for_log`.
- Projection `F(x) = sanitize_snapshot_for_log(x, fixed_configuration)[0]`;
  metadata is preserved as diagnostics and remains outside the compared state.
- The original configuration, twelve authored public inputs and 24 distinct
  planned applications, with no case replacement or top-up.
- The actual first-output-to-second-input consumption relation and exact
  canonical snapshot-byte equality.
- The finite claim `F(F(x)) = F(x)` under the selected conditions. It does not
  establish general model safety, useful data retention or sanitization efficacy.

The [historical invariant notes](../STATUS_INVARIANTS_NOTES.md) describe
repeatability; the [selected protocol](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_PROTOCOL_v0.md#composition-and-exact-comparison)
explicitly distinguishes it from this composition property. The
[gate registry](../../pulse_gate_registry_v0.yml) alone does not establish that
this component suite is sufficient for the canonical gate.

The claim decision remains `proposed_for_review`. Before property acquisition,
record the intended gate scope and the reviewed rationale, or explicitly select
a narrower component-reference objective with its remaining release obligations.
That narrower choice must not silently replace the release-oriented B2 target.

## Existing evidence and reusable implementation

| Existing result | Evidence and reusable part | Claim limit |
| --- | --- | --- |
| Selected protocol and observation mapping | [Protocol](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_PROTOCOL_v0.md), [observation adapter](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_OBSERVATION_v0.md), existing compute analyzer and relation evaluator. | Recorded byte/consumption relationships do not establish physical execution or metric PASS. |
| Bounded worker/process primitives | [Acquisition](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_ACQUISITION_v0.md); bounded inputs/outputs, limits, cleanup and synthetic orchestration. | Public observed acquisition remains unconditionally closed. |
| Original launcher/entry/loader observations | [Entry-stop](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_ENTRY_STOP_GITHUB_v0.md), [original-loader resolution](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_RESOLUTION_HOSTED_v0.md). | Exact terminated children and selected objects only; these are not live prefixes or resolution evidence for a new CPython capsule. |
| Guard components | [Qualification](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_QUALIFICATION_v0.md), [selection](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_SELECTION_v0.md), [attempt adapter/checker](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ATTEMPT_v0.md). | Implemented and scripted validation is not the pending native selected attempt. |
| Accepted recorded compile-only build | [Run 46632758372 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md), source `623207c1eee4a8bd60bf54c9972787136e61dc4c`. | Two fixed builds and two accepted hosted checks; no produced probe execution. |

The original build ZIP has SHA-256
`abd4d799f13b7360379f2849bb716ab1c98cd043281dc8db00b2c12637fd61e9`.
Each selected probe has SHA-256
`51d4e643782e0ac92b69a9089a0b5f0b089f2cbe8d4dfa0e765508cd5f278aad`.
The [selection checker](../../tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py)
verifies the build/source/policy relationships separately from the fresh host
selection. A documentation commit alone is not a new-build trigger. Changed
selected source bytes or policy are different conditions and require the
corresponding new verification or build.

The accepted checkpoint also records a review-access limit: seven large
historical prerequisite carriers were unavailable for a fresh local full
build-checker replay. The original hosted checks remain distinct from that
incomplete local replay. Later admission still requires access to the full
original prerequisite inputs; no missing data may be waived.

## Concrete runtime candidate: inspected, not admitted

A read-only inspection has identified a real upstream archive candidate:

| Field | Inspected value |
| --- | --- |
| Project / release | `astral-sh/python-build-standalone` / `20260929` |
| Asset | `cpython-3.11.16+20260929-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz` |
| GitHub release asset ID | `598636901` |
| Original archive bytes | 30,792,219 |
| Original archive SHA-256 | `f05084f3fbd7a0c7ed762ea6fd2455976a463952bb5c3253fc6cdc777f84728d` |
| Regular files / regular bytes | 3,858 / 82,149,430 |
| Tar members / symbolic links | 4,907 / 1,049 |
| ELF members inspected as data | 10 |
| Python executable member | `python/bin/python3.11`, 21,750,104 bytes |
| Python executable SHA-256 | `e3cb8a51823871aa727c536610be96cd7351378dd3344c5cb6c84eacd959f12b` |

Sources: [upstream release](https://github.com/astral-sh/python-build-standalone/releases/tag/20260929),
[asset metadata](https://api.github.com/repos/astral-sh/python-build-standalone/releases/assets/598636901),
[original archive](https://github.com/astral-sh/python-build-standalone/releases/download/20260929/cpython-3.11.16%2B20260929-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz).
The archive digest was recomputed from downloaded bytes and matched the release
API digest. No candidate executable or package code was run, no installer was
invoked, and no archive member was installed or extracted into a runtime tree.
This is a static candidate inspection, not a build attestation or runtime test.

The raw archive cannot be accepted unchanged as a v0 runtime capsule:

1. The current capsule requires an explicit regular-file inventory; the upstream
   archive contains symbolic links. Every selected alias or materialized copy
   needs an explicit original-byte mapping and permitted destination.
2. The archive contains bytecode and a startup `.pth` file that are incompatible
   with the selected capsule rules. A reviewed closed selection must account for
   omitted files; a blanket cleanup command is not an acquisition policy.
3. The required PyYAML, jsonschema, referencing, rpds, attrs,
   jsonschema_specifications and typing_extensions providers are absent. They
   need independently selected original distributions, exact versions/digests,
   module/resource providers, metadata and licenses.
4. The Python ELF requests `/lib64/ld-linux-x86-64.so.2` and six native libraries:
   `libpthread.so.0`, `libdl.so.2`, `libutil.so.1`, `librt.so.1`, `libm.so.6` and
   `libc.so.6`. The archive does not supply these selected loader/library payloads.
5. The full archive includes additional ELF obligations, including a path-bearing
   `DT_NEEDED` entry in `libpython3.so` and Tcl library objects without SONAMEs.
   A selected exclusion or a different provider layout requires explicit review.
6. Filename/header identity and static ELF inspection do not establish the
   interpreter's actual version, Unicode behavior, builtin/frozen providers,
   bootstrap success, dynamic dependency consumption or resource/timing fit.

The current [runtime contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_RUNTIME_v0.md)
permits at most 4,096 payload files, 128 MiB per payload, 256 MiB decoded capsule
including controls and 384 MiB archive bytes. The
[bootstrap view](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_BOOTSTRAP_v0.md) permits 8,192
files / 512 MiB. The upstream regular-file count leaves only 238 against the
4,096-file cap before additional selected dependencies. This arithmetic is not
evidence that the final capsule fits. Measure the complete final inventory.

The preferred next runtime task is a closed selection/provenance/provider
manifest for this exact candidate plus the required original dependency
payloads, followed by data-only capsule checks. Preserve the upstream archive's
identity separately from any newly assembled capsule. If the current contract
cannot represent the required selection, review a distinct version before
execution; do not broaden old pinned limits or relabel authored examples.

## Preferred native guard carrier for review

The preferred hosted design retains one GitHub-hosted job and VM across fresh
context selection, review and the single native attempt. It reuses the existing
qualifier, selection checker, attempt adapter and two independent offline
checker invocations. It is not implemented by this documentation unit.

The [manual procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md#owner-checkpoint-2-admit-this-one-native-attempt)
requires review of the actual selection before a separate native acknowledgement.
GitHub [environment protection](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
is evaluated before a job is sent to a runner, while standard
[hosted jobs](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
receive fresh virtual machines. A preparation job followed by an approved new
job does not preserve the previously selected context.

The proposed finite sequence is:

1. Bind the exact acquisition source and unchanged accepted build inputs. Obtain
   all original prerequisites and perform data-only admission before native use.
2. In the retained job, finish environment setup, generate the fresh selection
   and its independent report, then upload the exact review packet.
3. Keep that job alive for a bounded, predeclared review interval. The review
   packet identifies repository, source commit, target workflow/run/attempt,
   selection digest, build/probe/policy digests and context identity.
4. Receive a later owner-dispatched decision bound to those exact identities.
   A separate decision workflow may publish the decision artifact. Verify its
   fixed workflow/source, actor, event, first attempt, completed result and exact
   target tuple under the declared GitHub control-plane trust. Free text or an
   acknowledgement string alone is not authenticated approval.
5. Reject a wrong, early, stale, duplicate, denied or expired decision before any
   native invocation. Recheck source, selected Python, input bytes and required
   boot/namespace/security context after review. A context mismatch means zero
   native invocations.
6. Invoke the unchanged selected-attempt adapter at most once as its disposable
   observer. Preserve any incomplete prefix; no automatic retry or top-up.
7. Run two separate offline checkers, inspect their actual acceptance fields,
   and preserve the original evidence, outcomes and reports.

For the first proposed version, both manual workflows must run at the same
reviewed source commit. The controller checks the owner `HKati`, the exact
repository and workflow identities, `workflow_dispatch`, `main` and attempt 1
under the declared GitHub control-plane trust. A source change during the review
window does not silently retarget either run. A decision at a different source
is rejected before native invocation.

The decision-only workflow has these proposed inputs:

| Input | Bound value |
| --- | --- |
| `target_run_id` / `target_run_attempt` | Exact held acquisition run; attempt must be 1. |
| `target_source_commit` | Full reviewed acquisition source SHA. |
| `selection_sha256` | Exact published original selection. |
| `review_manifest_sha256` | Exact published original review inventory. |
| `decision` | Fixed `approve` or `reject` value. |
| `acknowledgement` | Existing narrow native acknowledgement, required for approval. |

The proposed controller has distinct preparation, review-published, awaiting-
decision, decision-accepted, native-invoked, verification-completed and
preservation-completed states. Preparation failure, owner rejection, expiry,
invalid decision, context change, incomplete native result, rejected replay and
incomplete publication remain distinct terminal outcomes. These proposed states
are not added to old v0 schemas. Contradictory eligible decisions seen before
invocation stop the controller. After invocation begins, a later decision cannot
retroactively revoke it; this is not a global atomic decision ledger.

Keep API/artifact credentials in the controller environment. Selection and native
subprocesses receive the same explicitly selected minimal environment without
those credentials. Invoke the adapter as a disposable subprocess; do not import
its fatal path into a persistent controller and catch its exit.

Modern [Actions artifacts](https://github.com/actions/toolkit/blob/main/packages/artifact/README.md)
can be downloaded after upload before the workflow ends. The read side of the
decision channel needs only the applicable Actions read access. No repository
content write is needed for this proposal. Its exact permissions, workflow and
controller file inventory must be reviewed together before implementation.

The initial timing proposal is a 180-minute job cap, a preparation deadline of
30 minutes from controller start, at most 120 minutes of review waiting after
publication, and at least 30 minutes remaining before any native invocation.
The review deadline is the earlier of publication plus 120 minutes and job
deadline minus 30 minutes. These are maximum orchestration caps, not expected
run durations or measured adequacy claims. Before accepting the implementation,
demonstrate that admission, the existing native operation, both checkers,
publication and cleanup fit their intervals. The qualifier's 120-second
observation budget is not the whole job budget. Respect the hosted
[job limit](https://docs.github.com/en/actions/reference/limits) and the
[cancellation behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation).
Host loss or forced termination may leave an incomplete prefix; an `always()`
upload does not guarantee complete preservation after loss of the host.

A persistent reviewed Linux environment remains an alternative to this hosted
carrier, using the existing manual procedure. No such alternative host is
selected here, and implementing both routes is not a prerequisite.

### Native guard endpoint and stop rule

The selected attempt needs the existing complete 21-case native suite,
`execution_mode=native`, `invocation_count=1`, adapter exit code 0, both checker
exit codes 0, `accepted_native_selected_guard_attempt`,
`selected_attempt_verified=true`, `native_selected_guard_attempt_verified=true`,
`complete_guard_probe_sequence_verified=true`, `observer_exit_required=false`,
and two separate accepted byte-identical checker reports. Incomplete or
scripted reports cannot satisfy that endpoint.

The [recorded host survey](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_RUN_46313538130_v0.md)
retains `namespace_birth_support=unknown` and an AppArmor restriction on
unprivileged user namespaces. A runner label or prior loader result is not proof
that the two required positive namespace births work. If the selected positive
graph fails, preserve the attempt and make an explicit environment decision.
There is no automatic privileged fallback, host-policy weakening or acceptance
of a refused positive case as success.

## Worker integration contract to settle before implementation

The preferred architecture keeps the coordinator outside the subject as an
explicitly trusted observer. It launches one fresh contained worker for each of
the 24 applications, preserves each first output and supplies its exact bytes to
the paired second worker. The worker does not need to create further tasks.

This requires a separate reviewed continuation/worker-execution profile. The
historical minimal-entry observation ends at T's first executable entry and
forbids continuing that terminated attempt. Its evidence cannot be resumed or
reinterpreted as a Python bootstrap observation.

The proposed new profile identity is `contained_snapshot_worker_v1`; it does not
exist in executable code or schemas at the baseline. Its proposed descriptor
roster is explicit stdin/stdout/stderr on 0/1/2, sealed request on 3, and sealed
input on 4. A new reviewed entry closes descriptors 5 and above. After consuming
and closing request FD 3, the worker verifies the remaining allowlist and closes
all other descriptors with the selected fail-closed range mechanism before its
computation restriction. The worker program is an exact selected regular file
at a fixed readonly path in the runtime view. The subject view keeps `/proc`
absent, and worker task creation remains denied. Descriptor remapping, inherited
pipe ends, closure errors and source identity require focused regressions.

The following interface obligations are jointly required. Their proposed
solutions are not implemented or accepted by this plan.

| Interface | Baseline conflict | Proposed resolution and required proof |
| --- | --- | --- |
| Worker program entry | The process primitive starts `/proc/self/fd/<workerFD>`; the contained view has no `/proc`. | Bind exact worker bytes to an explicit readonly program path in the selected view. Verify path/object identity and source selection before the new profile's launch. |
| Worker FD cleanup | The worker itself enumerates `/proc/self/fd`; replacing only its command-line path is insufficient. | Use an explicit allowlisted descriptor roster and bounded descriptor closure without `/proc`; test unexpected descriptors, inherited ends, closure failures and input retention. |
| Input and request descriptors | The static entry closes every FD above 2. The earlier startup helper fixes FD 3/4 to its old argument/entry payloads, uses FD 5/6/7 for policy/launcher/barrier, and closes FD 8 and above. | Version the startup-helper, launcher and entry descriptor contract together, including their build/source bindings. Reserve request/input FD 3/4 through the child path; assign arguments, entry, policy, launcher, barrier and selected runtime-view inputs to a disjoint, fully enumerated initial roster. Bind flags, seals, offsets, object identities, consumption and closure at each phase; independently verify that T receives exactly the selected FD 0-4 roster. Preserve the old helper and entry contracts and their pinned payload digests. |
| Source preparation | `prepare_selection()` pins v0 worker, collector and process paths and installed bytes. | Add an explicit reviewed acquisition/source-profile version for the selected new implementation. Retain the original protocol's mathematical meaning and old source identities; do not swap a path under the old selection. |
| Bootstrap module inventory | The fixed bootstrap probe names the v0 worker/acquisition/process modules and validates an exact module list. | Bind any new profile's modules and resource providers in a separately reviewed bootstrap contract. A v0 bootstrap result does not qualify different modules. |
| Subject process identity | The current receipt uses the direct child returned by `Popen`; a contained launcher may introduce L/R before Python T. | Bind the actual Python T host PID, start identity and observer-visible context to the recorded occurrence. Never use L/R or a repeating inner namespace PID as the unique subject identity. Check all 24 required identities. |
| Executable identity | With an explicit loader, the kernel exec object may be the loader while CPython is a separately selected mapped object. | Bind both original loader and CPython bytes to the actual exec/mapping observations and receipt interpreter identity. A copied interpreter digest is insufficient. |
| Process graph | The current worker sandbox forbids task creation. | The outer coordinator creates each owned execution domain. Reuse the reviewed L/R/T graph within its declared scope; no extra worker task creation or hidden child reuse. |
| Timing and resource limits | The current acquisition measures the runner call against the 5-second per-application budget; a separate 30-second containment setup ceiling cannot simply be added. | Account for the whole selected per-application lifecycle under the declared 5-second and 180-second suite budgets, or review an explicit protocol revision before acquisition. No limit changes after observing a failure. |
| Output consumption | The second input is only known after the first actual output exists. | Preserve the first canonical bytes/state/producer occurrence, pass that exact carrier to the paired worker, and use the existing observation adapter to reject substitutions. |
| Carrier bounds and digest order | The existing observation carrier is bounded and cannot absorb an arbitrary runtime or native transcript. | Keep large runtime/containment evidence in explicitly bound outer carriers, retain an acyclic hash order, and measure the final source/member/byte inventory against the unchanged adapter caps. |
| Incomplete evidence and cleanup | A launcher exit alone does not prove all owned tasks were reaped or all outputs preserved. | Reconstruct the owned graph, final removal and exact complete/incomplete evidence inventory; preserve the first failing prefix and forbid resume, retry and fabricated completion. |

Implementation sources:
[worker](../../tools/required_gate_idempotence_worker_v0.py),
[process primitive](../../tools/required_gate_idempotence_process_v0.py),
[acquisition/source preparation](../../tools/acquire_required_gate_idempotence_v0.py),
[bootstrap module inventory](../../tools/required_gate_idempotence_bootstrap_probe_v0.py),
[fixed startup helper](../../tools/required_gate_idempotence_containment_startup_v0.c),
[static entry](../../tools/required_gate_idempotence_containment_entry_v0.c),
[observation checker](../../tools/check_required_gate_idempotence_observation_v0.py),
and the [entry plan's selected-bootstrap boundary](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#selected-bootstrap-remains-a-separate-integration).

The existing observation adapter's role-based mapping may be reusable with a
new source profile while retaining its record shape. That compatibility must be
demonstrated with exact positive/negative cases; it is not assumed from similar
field names. Reuse the existing analyzer/relation engine rather than adding a
second general analysis path.

The current adapter permits 6-32 source records, at most 123 ZIP members,
512 KiB per member, 2 MiB decoded contents and a 4 MiB archive. These are separate
from runtime capsule limits. The final implementation inventory must fit or
require a separately reviewed format revision before acquisition. The larger
runtime and containment evidence belongs in the explicit outer carrier.

## Finite exit ledger

The JSON companion gives each row its predecessors, current evidence, acceptance
artifact, allowed claim and freshness trigger. These rows identify the remaining
known work at the selected source. They are not percentage estimates.

| ID | Current state | Required endpoint |
| --- | --- | --- |
| `CLAIM_SCOPE` | Proposed; applicability unresolved. | Reviewed subject/suite/claim and intended gate-applicability decision before property acquisition. |
| `PROTOCOL_MAPPING` | Original finite protocol and bounded offline mapping implemented. | Retain exact semantics and demonstrate compatibility of the final acquisition/source profile. |
| `PROBE_BUILD` | Original recorded build accepted; later full prerequisite replay required. | Reuse exact original build/probe/policy with all selected bindings verified. |
| `HOST_ROUTE` | Preferred retained-job design proposed. | One reviewed and implemented route with selection-bound later decision, context continuity and finite lifecycle. |
| `NATIVE_GUARD` | Actual selected attempt pending. | Complete original 21-case attempt and independent accepted native reports. |
| `CONTAINMENT_ORIGINAL` | Source/plan components implemented; actual remaining route pending. | Executed startup-helper admission, complete selected host qualification and original containment collection/reconstruction under the existing 14-case acceptance matrix. |
| `ACTUAL_RUNTIME` | Concrete upstream archive byte-inspected; capsule not selected/admitted. | Complete selected capsule, original provenance/provider mapping, measured caps and independent data-only admission; separately authorized actual selected-loader and finite CPython-bootstrap diagnostics with original observations and independent reconstruction, executing zero property applications. |
| `WORKER_INTERFACE` | Concrete integration proposal with twelve identified interface obligations. | Reviewed versioned startup-helper/entry/source/bootstrap/descriptor/process/timing/carrier contract and meaningful integration regressions, with the actual selected-runtime diagnostic evidence required by `ACTUAL_RUNTIME`. |
| `OBSERVED_ACQUISITION` | Public `acquire` remains closed. | Conditional supported launch/coordinator/carrier implementation with strict admission and complete failure behavior. |
| `HANDOFF_PRESERVATION` | Proposed final handoff inventory. | Exact original evidence/prefix inventory, separate reconstruction obligations and owner procedure for a future B5 run. |

Technical acquisition readiness requires all implementation, runtime, host,
interface and preservation predicates to pass. Release-oriented B2 acceptance
also requires the pre-acquisition claim/applicability decision. Neither is
established by a parseable ledger, a proposed design or a successful component
qualification alone. A later actual run still needs separate owner authorization.

The public [acquisition CLI](../../tools/acquire_required_gate_idempotence_v0.py)
currently rejects `acquire` with `observed_acquisition_not_ready`. This unit does
not remove that rejection. Its eventual replacement must be the reviewed
conditional implementation, not a caller assertion, status edit or new flag.

## Four coordinated work packages

| Package | Concrete output | Completion criterion |
| --- | --- | --- |
| 1. Complete route and decisions | Claim decision, candidate/provider selection, worker interfaces, host route, timing and trust boundary. | All selected decisions have reviewable acceptance evidence and complete affected-interface inventories. This document proposes them; it does not mark the package accepted. |
| 2. Host and original containment | Native guard, startup-helper/build admission, remaining full-host qualification, original collector and independent reconstruction. | The predeclared native and original-observation predicates pass. A preserved environmental blocker is a stop outcome: this package remains blocked and requires an explicit new selection. |
| 3. Real runtime and worker | Selected capsule, readonly view, loader/bootstrap observations and the new worker-execution profile. | The complete selected runtime/worker path passes its source, provider, identity, lifecycle and resource obligations. |
| 4. Acquisition handoff | Supported 24-application coordinator, record mapping, rejection cases, preservation and independent handoff. | Correct evidence is consumable and omissions/substitutions/partial attempts are rejected without manufacturing a positive result. |

These are functional work packages, not promised PR counts. Each implementation
change must include its complete coupled source/profile/checker/fixture/inventory
updates and only the regressions needed for its changed boundaries. Existing
registered test modules and common compute analysis should be reused where
appropriate. No CI manifest or workflow changes are made by this planning unit.

## Parallel B3 development and later B4/B5

B3 implementation can proceed against the fixed protocol/codec and supported
record shape using explicitly synthetic positive/negative controls. Require
independent canonical comparison, all twelve pairs, exact consumption and
rejection of omissions, substitutions and forged verdicts. The checker must
reconstruct the property rather than trust the producer's summary.

B3 development does not authorize actual acquisition or convert a fixture into
an observation. B4 still needs the coordinated intake and independent
current-run/source/subject admission. B5 still needs the separately selected
actual reference, preserved original evidence and independent reconstruction.
A valid negative may complete a truthful reference record while remaining
metric FAIL and release-blocking.

```mermaid
flowchart TD
    A["Reviewed claim and complete interface plan"]
    B["Native host and containment"]
    C["Real runtime and worker"]
    D["B3 calculation and independent checker"]
    E["B2 supported acquisition handoff"]
    F["B4 current-run release integration"]
    G["B5 separately authorized actual reference"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    E --> F
    D --> F
    F --> G
```

This is the proposed development dependency schedule. Actual authority remains
the existing recorded evidence, status, declared policy, required-gate set and
final `check_gates.py` path.

## Reuse, freshness and scope control

| Object or condition | Reuse rule | Freshness trigger |
| --- | --- | --- |
| Original compile-only build | Exact accepted record, probe, policy and selected source bytes with full prerequisite verification. | Changed selected inputs/policy/source; an unrelated main commit is not enough. |
| Host selection and native capability | Historical records retain their original scope. | New boot, namespace, user/security/Python context or other selected condition requires fresh selection and applicable qualification. |
| Historical loader/entry captures | Preserve exact original objects and stopped attempts as evidence. | New runtime/loader/provider objects need their own declared applicability and observation. No resumption of terminated children. |
| Runtime candidate archive | Reuse exact original bytes and static inspection by digest. | Different upstream asset bytes or a changed closed selection/provider inventory requires fresh data checks. |
| Synthetic B3 controls | Reuse as identified development controls. | Protocol/codec/profile changes require corresponding regressions. They never become actual observations. |
| Incomplete attempts | Preserve original failure and prefix without changing the result. | A later separately selected attempt has a new identity and authorization; it is not a repair of the old attempt. |

The original containment route requires the applicable same-observer/same-host
qualification before its original attempt. A guard checkpoint from a terminated
job does not qualify a later job or observer. The final original/worker carrier
must include its own required fresh admission and qualification in the concrete
attempt. The reusable probe bytes and fresh observer/host qualification have
different lifetimes.

The [containment plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#two-separate-selected-filter-installations)
already states selected-program observations under declared observer and kernel
trust. The accepted build policy retains declared builder trust and does not
claim full compiler closure or physical authentication. Fix these scoped trust
choices explicitly. A broader compiler/kernel/hypervisor proof is not an
automatic new prerequisite unless a predeclared claim actually requires it.

Any added ledger obligation must identify its affected claim, exact missing
evidence, dependent rows, acceptance artifact and freshness rule. Preserve older
versions and original evidence; do not silently widen pinned contracts to admit
new inputs. A necessary new requirement can be reviewed openly without turning
every discovered limitation into an indefinite infrastructure project.

## Change inventory and validation scope

This unit changes exactly six repository files:

| Path | Change |
| --- | --- |
| `docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md` | Add this current proposal, finite ledger explanation and complete known interface inventory. |
| `docs/compute/required_gate_idempotence_b2_exit_plan_v0/exit_plan_v0.json` | Add the documentation-only dependency, acceptance and freshness ledger. |
| `docs/compute/required_gate_idempotence_b2_exit_plan_v0/runtime_candidate_v0.json` | Add the exact upstream candidate identity, data-only inspection and admission blockers. |
| `README.md` | Insert a narrow current planning follow-up; retain all earlier dated snapshots and the accepted compile-only record. |
| `docs/INDEX.md` | Add the pending operational target and candidate-inspection links. |
| `CHANGELOG.md` | Add one root changelog entry. |

Validation for this unit covers exact baseline identities, JSON parsing and
cross-references, acyclic planning dependencies, source/path/link consistency,
bounded documentation edits, archive-inspection reproducibility and package
integrity. It is not a native qualification, selected-runtime test, property
measurement or full repository CI result. No production code, existing schema,
policy, workflow, original artifact or test manifest changes in this unit.

The original Q2 FAIL, pending Q3 measurement/integration, twelve unsupported
classifications and broader Step 5C/5D obligations retain their meanings.
