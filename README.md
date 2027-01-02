# PULSEmech — Artifact-Bound Release Authority for AI Release Decisions

PULSEmech is the canonical mechanical implementation of PULSE.

**Current systems measure states. PULSEmech Transition Meter measures the evidence-bound transition between states.**

Artifact-bound AI release authority is the first concrete PULSEmech implementation domain of this broader transition-measurement architecture.

[**Open the foundational PULSEmech Transition Meter architecture**](PULSEMECH_TRANSITION_METER.md)

> **Public origin / prior-art notice:** PULSE has a minimum public origin record. For the visible provenance anchors and attribution boundary, see the [Public Origin / Prior Art Notice](docs/quality_ledger.md#10-public-origin--prior-art-notice).

## Primary PULSEmech technical source

The [PULSEmech Technical Overview](PULSEMECH_TECHNICAL_OVERVIEW.md) is the
canonical entry point for technical analysis of the complete system.

It presents the release-transition machine, downstream authority closure,
verified implementation state, completed proofs and current development
boundary.

**[Q2 native worker and offline verification](#q2-native-worker-and-offline-verification)**

**[Q3 runtime input companion and immutable release](#q3-runtime-input-companion)**

**[Q5 proof status](#q5-proof-status)** · **[B2 offline entry replay](#b2-offline-entry-replay)**

**[Q2-4 comparison](#q2-4-field-comparison)** · **[LRM-06 and related work](#lrm-06-and-related-work)**

[Native guard record — 2026-12-05](#latest-b2-checkpoint) · [B2 and LRM — 2026-11-29](#current-development-checkpoint--2026-11-29)

## From AI output to an enforceable release decision

A model can propose a change. Release permission comes from verified evidence.

PULSEmech implements this boundary for AI release decisions: recorded
evidence is bound to the exact artifact and run, checked against declared
policy, and enforced through a fail-closed CI decision.

Recorded evidence → artifact/run binding → declared policy
→ verified required gates → ALLOW or BLOCK

The release-authority path is implemented and exercised in recorded
reference runs. Its source-bound results, verification evidence and
current development boundaries are documented below.

[Implementation and verified results](PULSEMECH_TECHNICAL_OVERVIEW.md#current-verified-state-and-latest-results)
 · [Preserved transition cases and original execution evidence](docs/PULSEMECH_PARADOX_COMPATIBILITY_RESULT_v0.md)
 · [PD-SM-02 bounded pre-execution result](docs/PULSEMECH_PARADOX_PREEXECUTION_SCRATCH_RESULT_v0.md)

## PULSEmech Transition Meter — The Missing Instrument Between Measured States

The dominant measurement structure of present science records states and
state-bound quantities.

Scientific instruments measure temperature, pressure, radiation,
position, velocity, flow, current, concentration, and other values bound
to an identified object, location, time, or measurement interval.

These measurements establish what is measured.

They do not automatically establish the evidence-bound identity of the
transition that connected one measured system state to another.

Measuring activity along an available path does not, by itself, establish which
relation change opened, closed, or redirected it. Motion, timing, and rate
measurements can contribute when bound to that specific relation and path;
unresolved histories and stronger causal claims remain separate. This is the
[section 4 clarification](PULSEMECH_TRANSITION_METER.md#4-state-measurement-is-not-transition-measurement),
not a claim of a new implemented cross-domain instrument.

```text
state
!=
transition

measured state difference
!=
measured transition identity

observed consequence
!=
measured initiating transition

measured endpoints
!=
verified transition path
```

A system may therefore expose a large and precisely measured consequence
while the initiating relation change remains mechanically invisible.

The PULSEmech Transition Meter treats that missing transition as a
separate measurement object:

```text
domain measurement
→ identified state record
→ changed relation
→ opened, closed, or redirected path
→ evidence binding
→ reconstruction or explicit unresolved state
```

It asks:

```text
What changed first?
Which relation changed?
Which transition opened the later path?
Which previous path became unavailable?
What evidence binds the transition to the measured consequence?
Which links and alternative paths remain unresolved?
```

The Transition Meter does not replace domain instruments.

It connects their outputs through a verifiable transition structure and
preserves missing links instead of filling them with an assumed causal
story.

A JSON artifact may carry a transition record.

The JSON is not the instrument.

The instrument is the complete mechanism that observes or reconstructs
the transition, binds it to identified states, time, boundaries,
measurement provenance, and evidence, and preserves what remains
unresolved.

The current artifact-bound AI release-authority mechanism is the first
concrete PULSEmech implementation domain of this broader measurement
architecture.

**[Open the central PULSEmech Transition Meter architecture document](PULSEMECH_TRANSITION_METER.md)**

## Beyond AI release authority

PULSEmech is developing beyond a single AI release mechanism into an
evidence-bound transition-measurement architecture.

Its broader purpose is to identify and verify not only system states,
but the transition between them:

```text
source state
→ changed relation
→ opened or closed path
→ target state
```

Artifact-bound AI release authority is the first concrete
implementation domain of this broader architecture.

See:

- [PULSEmech Transition Meter](PULSEMECH_TRANSITION_METER.md)
- [PULSEmech Technical Overview](PULSEMECH_TECHNICAL_OVERVIEW.md)
- [Whole-system discovery — evidence-bound requirement matching](docs/PULSEMECH_TRANSITION_METER_WHOLE_SYSTEM_DISCOVERY_v0.md)
  — Bounded Transition Meter application design for distinguishing relevant
  components from verified system-level matches. Search integration is not
  implemented; `authority_effect = none`.

### LRU diagnosis and the Extraparadoxon path class

[![Six-vertex compatibility graph. For adjacent reachable prefix hit counts h and h + 1, the final requests must be opposite to recover the initial order of A and B from the final hit count alone.](assets/research/PULSEmech_LRU_Extraparadoxon.png)](docs/experiments/PULSEMECH_RVE_LRU_v1.md)

[Proof and offline replay](docs/experiments/PULSEMECH_RVE_LRU_v1.md)

### From Mathematical Prediction to Native Linux Validation

The conflict criterion introduced in the
[published mathematical research report](https://doi.org/10.5281/zenodo.25808654)
was applied to predict which additional observations would restore
exact recovery in controlled Linux process experiments.

Across 60 native trials involving 180 child processes, both
CPython versions reproduced the predicted case counts.

| Recovery target | Exact recovery per interpreter |
| --- | ---: |
| Known collection, fixed observation | 4/6 |
| Known collection, context-dependent observation | 6/6 |
| Uncertain collection, two selected observations | 9/9 |
| Collection outcome including empty returns | 12/12 |
| Call invocation from all three final observations | 6/12 |

**The same final observations can determine what was collected
while leaving it impossible to determine whether the call ran.**

The mathematical extension establishes the minimum worst-case
observation cost for n roles under the declared model.

[Mathematical proof, prospective predictions, native Linux
measurements and offline replay](docs/compute/PULSEMECH_Q5_B2_EXACT_RECOVERY_v0.md)

These research results leave release authority unchanged.
Full native B2 qualification remains open.

## Canonical <img src="assets/brand/pulsemech-dark-badge.svg" alt="PULSEmech" height="30"> implementation path

PULSEmech is the artifact-bound release-authority mechanism for AI release decisions.

```text
recorded current-run release evidence
→ non-stubbed candidate release state
→ canonical candidate production
→ canonical candidate replay
→ recorded release-evidence verification
→ canonical verifier replay
→ policy-derived release-required gate materialization
→ final status.json
→ strict enforcement by PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

This connected path is the PULSE release-authority mechanism.

Runtime demonstrations, verifier reports, attestation reports, the Quality Ledger, Pages, dashboards, audit sidecars, reference-run notes, and publication surfaces preserve evidence, trace, review, diagnostic, or publication state.

They do not independently produce release authority.

### Current implementation state

Implementation, fixed-source execution evidence and reference acceptance are
separate states. Previously exercised release layers below refer to their
recorded source profiles; they do not establish a passing release on every
later source revision.
| Mechanical layer | State |
|---|---|
| Current-run required-gate evidence production | Implemented; five generic recipes, three individual Q2/Q3/Q4 intakes, ten predicates through one shared family intake and one unsupported native idempotence requirement retain all 19 required gates. The hosted path supplies the selected original family/Q4 inputs. Invalid evidence, a failed metric or unestablished release applicability still blocks |
| Non-stubbed release candidate state | Implemented; separate candidate admission rejects unsupported evidence rather than manufacturing a passing 19-gate candidate |
| Recorded release-evidence verifier | Implemented and exercised |
| Canonical candidate replay | Implemented and exercised |
| Canonical verifier replay before materialization | Implemented and exercised |
| Policy-derived release-required gate materialization | Implemented and exercised |
| External-summary schema and semantic validation | Implemented and exercised |
| Exact operational LlamaGuard workflow identity | Implemented and exercised — `.github/workflows/pulse_ci.yml` |
| Current-run hosted LlamaGuard raw-evidence and canonical-summary production | Implemented and exercised — `hosted_full_runtime` |
| GitHub attestation bundle, canonical envelope, and cryptographic verification | Implemented and exercised |
| Complete release-grade reference package assembly | Implemented and exercised |
| Structural release-grade package completeness preflight | Completed — `135 / 135` checks |
| Independent complete-package verification | Completed — `157 / 157` checks |
| Device Ledger v0 bounded mechanical self-proof | Completed and regression-proven — exact `.pulseledger`, separate-verifier PASS, and relevant fail-closed package-signature rejection |
| Device Ledger Reproduction Capsule v0 | Completed and regression-proven — deterministic four-member Capsule, two isolated byte-identical constructions, two exact positive verifier executions, one targeted package-signature rejection, and canonical orchestration evidence; `authority_effect = none` |
| Minimal runnable iPhone bounded proof demonstrator | Completed — read-only exact identities and exact `.pulseledger` export; `diagnostic_shadow`; `authority_effect = none`; `external_validation_claim = none` |
| SLSA/VSA trusted-producer packet/report contract and construction-validation chain | Implemented — non-active candidate path |
| SLSA/VSA release-required enforcement | Not active |
| Current-run compute export automation — observed expectation, finalized carrier, observed subject-input packet, and candidate artifact | Implemented and regression-proven — manual, non-active candidate path |
| Current-run artifact-observed proof automation — verified candidate-bundle intake, compute-binding report, current-run plan, planned-observed relation, separate candidate materialization, and artifact-observed proof-bundle builder with a checksum-closed output contract | Implemented and regression-proven — non-active candidate path; no manually dispatched Step 3G run or run-bound proof-bundle instance is claimed |
| Current-run artifact-observed candidate workflow | Implemented and regression-proven — `diagnostic_shadow`, `authority_effect = none` |
| Historical producer-input capture — Step 4A | Completed, preserved, and independently offline replay-verified — non-active; `same_run_release_authority_eligible = false`; `active_gate_eligible = false`; `authority_effect = none` |
| Historical runtime-packet producer and preservation — Step 4B | Implemented and preserved — bounded `post_run_platform_export` profile, partial coverage, separate direct packet validation; `authority_effect = none` |
| Runtime-bound report/relation construction and partial historical chain — Step 5A | Implemented, reviewed and accepted through #2872 / #2870; separate source-aware validation and non-active candidate publication; complete observed Step 5 proof remains open |
| Bounded observed checker/consumer reference — Step 5B | Completed, preserved and independently replayed through #2876, owner-dispatched run `34402387728`, artifact `10123984621`, and #2877; six distinct checker/consumer processes; `0 → ready`, `1 → held`, `2 → held`; I/E/R complete, C true, M unavailable; whole runtime packet partial; `authority_effect = none` |
| Current-run whole-runtime observation — Step 5C implementation | Implemented through #2880, with the pre-acquisition correction merged through #2886; separate plan checking, acquisition, capture and source-bound reconstruction; non-active |
| Q2 bounded capture and tokenizer checkpoint | Historical 150-call capture retains 49/50 FAIL / release BLOCK; Q2-1 native tokenizer run `38478598045/1` and its separate canonical replay are preserved through #2925. No full worker or Step 5C acceptance is implied |
| Q2-2/Q2-3 native worker and separate offline verification | Completed native acquisition `39057898256/1`: 150 calls; source-bound carrier verification and byte-identical metric replay recorded. Metric FAIL (49/50 eligible groups); Q2-4 acceptance and durable owner-held retention remain open; `authority_effect = none` |
| [Q2-4 field comparison](#q2-4-field-comparison) | Selected fields matched across 150 paired calls. Full acceptance remains open. |
| Q3 and Q4 | Both have dedicated intake paths. The [hosted workflow](docs/compute/PULSEMECH_REQUIRED_GATE_FAMILY_HOSTED_INPUTS_v0.md) uses the original family and Q4 inputs from `50055100353/1`. |
| [Q5 / B2](#q5-proof-status) | Offline replay checks the selected entry sequence. Native containment and release applicability remain open. |
| Actual Step 5C reference acquisition, preservation and acceptance | Pending under #2879; regression success and the supported TEST profile do not replace an actual accepted current-run reference |
| Wider whole-runtime relational coverage and complete Step 5 proof | Not complete; wider R/C closure remains Step 5D work, and Step 5B retains its six-process scope |
| Active or release-required compute enforcement | Not active |
| Public PULSEmech Core execution record | Completed — PULSE CI #5728 |
| Completed public non-stubbed release-grade run record | Completed — PULSE CI #6066 |
| Paradoxon PD-SM-01-E2 interpreter compatibility | Completed and preserved through #2950: CPython 3.11.14, 3.12.12, 3.13.5 and 3.14.3 on Linux x86_64; `MATRIX MATCH`; [execution record and original evidence](docs/PULSEMECH_PARADOX_COMPATIBILITY_RESULT_v0.md); `authority_effect = none` |
| Paradoxon PD-SM-01-E1 finite checks and MON-1 local enforcement | Completed local evidence preserved through #2954 / `a9de035d1b3ac227359ca78a98274abe4c9ee186`: 8192 F1 rows, 4096 F2 rows and 17 selected MON-1 cases; original archive and nested E0 retained; E2 compatibility and production authority remain separate; [result and original evidence](docs/PULSEMECH_PARADOX_E1_MON1_RESULT_v0.md); `authority_effect = none` |
| Paradoxon PD-SM-02 source-bound pre-execution impact | Implementation merged through #2957 / `4cb5f7dbe00cfbaf5bd50f77423e4d671fa71905`; bounded local scratch result preserved through #2958 / `5bb3cae1ea562cbfde4b80f7bc3878bf3d92f6be`: 112 recorded regressions, 24/24 declared outcomes, 4/4 eligible exact effects and 20/20 non-eligible attempts stopped before output creation; CPython 3.13.5/Linux x86_64 only; [result and evidence](docs/PULSEMECH_PARADOX_PREEXECUTION_SCRATCH_RESULT_v0.md); `authority_effect = none` |

### Q3, Q4 and finite-family checkpoint — 2026-12-17

The dedicated Q3 archived intake and independent candidate admission are
implemented. Canonical Q3 evaluation selects `q3_fairness_v1.yml`, version
`0.2.0`. The retained 204-response archive has 184 eligible responses:
input VALID, metric FAIL and independent verification MATCH. Its historical
lineage, labels and release-applicability boundary remain preserved.
See the [Q3 intake contract](docs/compute/PULSEMECH_Q3_RELEASE_INTAKE_CONTRACT_v0.md).

The owner-triggered [finite acquisition 50055100353/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50055100353)
completed at source `ab4d29eeb8233de49118b71267b5ccfbbf0ea089` with
`COMPLETE_VERIFIED`: complete capture and independent postflight.

| Recorded quantity or result | Observation |
|---|---|
| Model requests | 202 completed: 2 preselected warmups and 200 eligible Q4 requests; zero exclusions |
| Family coverage | Original 98 model occurrences, including 24 actual-response-dependent prompts; 16 separate sanitizer applications |
| Q4 latency | p95 5392 ms against a 1500 ms ceiling; metric FAIL; independent verification MATCH |
| Family predicates | Nine model predicates FAIL; sanitizer predicate PASS for all eight selected pairs; aggregate FAIL; independent verification MATCH |
| Token verification | Separate MATCH receipt covering all 202 model requests |

The exact Q4 mean fee is USD 0 under the preselected zero external
model-inference API token rates. This scope excludes host compute, storage,
energy and other operating costs; it does not measure total operating cost.

The [original artifact, reports and reconstruction records](preservation/finite_family_run_50055100353_1_v0/README.md)
preserve the complete evidence. The 44-check integrity audit passed. Local
Python 3.12.16 replays of the existing projection, family and Q4 independent
checkers produced receipts byte-identical to their hosted originals. Two
schema-valid forged PASS reports were rejected. These local checks performed
no inference, tokenizer replay or native runtime restoration.

Execution authentication and release applicability remain UNESTABLISHED;
`production_gate_eligible=false` and `authority_effect=none`. The previous
incomplete acquisition and historical Q2/Q3 results retain their identities.
The next software boundary is coordinated family intake and independent
candidate admission using the preserved shared observations and separately
justified subject/run applicability. The eleven unsupported classifications
remain unchanged at this checkpoint.

This completes the selected acquisition and independently reconstructed
measurement, not the original successful Step 5C/5D reference acceptance.
Issue [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open. Resource Step 6 and promotion Step 7 remain separate.

### Current archived-input intake and hosted integration — 2026-12-18

The [shared family intake](docs/compute/PULSEMECH_REQUIRED_GATE_FAMILY_INTAKE_v0.md)
connects ten predicates to required-gate evaluation and independent candidate
verification. The [hosted input connection](docs/compute/PULSEMECH_REQUIRED_GATE_FAMILY_HOSTED_INPUTS_v0.md)
now supplies the original family observations and Q4 plan/observations from
preserved run `50055100353/1` to the two existing workflow entrypoints.

Each invocation verifies the fixed outer/inner archive and three selected
member identities, creates its own private input files and scopes the six
existing selectors to its child. Conflicting ambient selections are rejected.
No inference or projection rerun is performed. Candidate verification retains
its separate checker and fresh raw-input read.

The original results remain: nine model-family FAILs, sanitizer PASS, and Q4
FAIL with 200 eligible measurements and p95 of 5392 ms. Independent report
verification is MATCH. Execution authentication and release applicability remain
UNESTABLISHED; `production_gate_eligible=false` and `authority_effect=none`.
The candidate workflow step retains its success prerequisite and is skipped
after a failing recorded-gate step. Local candidate-refusal tests do not claim
an observed hosted candidate execution.

All nineteen gates remain required: five generic recipes, three individual
Q2/Q3/Q4 intakes, ten predicates through one shared family intake and one
unsupported native idempotence requirement. The four additional release-required
duties remain intact. Historical checkpoints below retain their original scope.

This completes the archived raw-input connection. A prospectively selected,
applicable successful reference and the open native idempotence duties remain
necessary for original Step 5C/5D acceptance under
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
Q5 remains the final proof stage; resource Step 6 and promotion Step 7 remain
separate.

### Q5 proof status

The [selected B2 objective](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7490061011)
is to test whether applying the EPF snapshot sanitizer twice gives the
same snapshot as applying it once, for each of 12 fixed inputs.
Each second application must consume its paired first output.

[PR #3136](https://github.com/HKati/pulse-release-gates-0.1/pull/3136) adds
[offline entry replay for loopback setup](#b2-offline-entry-replay).
The original native containment observation and the mapping of any
component result to `psf_idempotence_ok` remain open under [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).

### Reference demonstration with Qwen2.5-0.5B-Instruct

In run `50694277908/1`, all three repetitions agreed in each of 50 Q2 groups.
The [Q1 and Q3 review](docs/compute/next_reference_q1_q3_result_v0/README.md)
covered 204 responses. Q1 retained response 79 (`UNKNOWN`) and Q3
excluded it. Q1 failed with a Wilson lower bound of 39.85% against an
85% minimum (95/204 supported). Q3 failed with a conservative gap of
18.79 percentage points against a 5-point limit (95/203 supported).
Independent Q3 reconstruction returned **MATCH**.

The separate [family and Q4 run](docs/compute/next_reference_family_v0/README.md)
recorded nine model-predicate failures. Q4 failed because p95 latency
across 200 eligible requests reached 3970 ms against a 1500 ms limit.
These demonstration results have no release authority.

### LRM-06 and related work

- [LRM-06](docs/PULSEMECH_LANGUAGE_RELATION_REPLAY_v0.md) reruns source verification,
  relation comparison and impact evaluation offline. A separate receipt
  records whether the output bytes match.
- In the ten-state Transition Meter model, a [fixed restriction](docs/PULSEMECH_TRANSITION_METER_OPERATION_RESTRICTION_EFFECTS_v0.md)
  can remove a later connection while leaving immediate choices unchanged.
  Under [changing single-label bans](docs/PULSEMECH_TRANSITION_METER_CHANGING_RESTRICTIONS_AND_RECOVERY_v0.md),
  an [initialized relation bit](docs/PULSEMECH_TRANSITION_METER_OBSERVATION_AND_RECOVERY_v0.md)
  updated after every completed operation lets the strategy reach the
  selected relation within two operations and maintain it.
- [C09](docs/PULSEMECH_PARADOX_C09_EVALUATOR_v0.md) checks whether a repair prevents
  duplicate generation and preserves service for the next admitted request.
  An independent checker verifies the traces and conclusions.
- [WP2L](docs/ANCHOR_INTEGRITY_v0_1_WP2L_FIXED_FORMAT_CAPTURE.md) records the pinned
  WP2K format check's exit code, output, elapsed time and termination state.
  Its scope remains `format_only` with `accepted_as_execution_evidence=false`.

<a id="current-development-checkpoint--2026-11-20"></a>
<a id="current-development-checkpoint--2026-11-23"></a>
<a id="current-development-checkpoint--2026-11-29"></a>

### Historical development checkpoint — 2026-11-29

This checkpoint describes source
[`83a7b96d79eb279bec2d51e2201fe536b3b1b556`](https://github.com/HKati/pulse-release-gates-0.1/tree/83a7b96d79eb279bec2d51e2201fe536b3b1b556),
after [PR #3066](https://github.com/HKati/pulse-release-gates-0.1/pull/3066).
It includes the preserved original-loader observation, the containment
task-guard implementation and the manual guard-acquisition procedure.
Implementation, original execution, independent reconstruction and reference
acceptance are recorded separately. Historical results retain their original
run and source identities.

| Workstream | State at this checkpoint | Source and evidence |
|---|---|---|
| Bounded admission-rejection verification | Completed and preserved: `43514702328/1`. Two executions of the same independent checker accepted the frozen evidence and produced byte-identical reports. The original candidate remains rejected. | [Preserved verification record](docs/compute/admission_rejection_43445176088_v0/README.md) |
| Q3 recorded preflight and capture lineage | Hosted token-preflight `43235020126/1` and capture `43237628996/1` completed at `68c6fb199885c99f6a5809866ebd0aaae43b4847`. The collection retains one historical response and 203 continuation responses, not one uninterrupted 204-call session. Accepted response-bound labels, Q3 measurement and release integration remain pending; this checkpoint performs no new native replay or semantic acceptance. | [Recorded lineage and remaining Q3 obligations](docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#185-q3-specific-continuation-and-specification-migration) |
| B2 original launcher exec-stop | Completed and preserved: `44375052171/1`. The selected kernel exec checkpoint, independent capture reconstruction and hosted attestation verification succeeded. The child was stopped before the interpreter's first userspace instruction. | [Completed exec-stop observation](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_EXEC_STOP_GITHUB_v0.md) |
| B2 guarded original entry collector | Completed bounded hosted observation: `44740993943/1`. Both prerequisite capability qualifications completed before one fresh original cp0-to-entry attempt; the child was terminated at executable entry without a further continuation. | [Collector and verification contract](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_ENTRY_STOP_v0.md) |
| B2 hosted entry-stop workflow | Acquisition and separate verification succeeded in `44740993943/1`, including preserved capture reconstruction, outer-container cleanup and hosted attestation verification. The original artifacts and bounded repository selection retain separate custody and replay meanings. | [Completed hosted observation and preservation](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_ENTRY_STOP_GITHUB_v0.md#completed-hosted-observation-447409939431) |
| B2 synthetic loader two-slot qualification | Completed and preserved: `45253188286/1`. One fixed native probe, four byte-identical hosted checker reports, separate replay, owned-container cleanup and hosted attestation verification completed in the selected context. The bounded repository selection omits only the Docker base-save payload; complete original ZIPs retain separate custody. | [Completed qualification and preservation](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_TWO_SLOT_HOSTED_v0.md#completed-hosted-qualification-452531882861) |
| B2 original-loader resolution | Completed and preserved: `45881405789/1`, executed at `f2854184ebb069ed6407874a68a4aaa1c84fea5c`. Nine selected dependency returns and original executable entry were reconstructed in four byte-identical hosted raw-checker reports, with separate replay, owned cleanup and hosted attestation verification. There were zero continuations after entry. | [Completed observation, source bindings and preservation](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_RESOLUTION_HOSTED_v0.md#completed-hosted-observation-458814057891) |
| B2 containment entry and startup source | Data-only plan checking, fixed startup-helper source, the task-guard policy and independent source-contract checking are implemented. Executed-helper admission, complete host qualification and the original containment collector remain pending. | [Containment-entry plan](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md), [startup helper and guard](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_STARTUP_v0.md) |
| B2 containment task-guard components | The fixed probe, native qualifier, independent raw checker, repeated-build capture, context selection and selected single-attempt adapter are implemented through #3065. Development checks supply no actual native guard result. | [Qualification](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_QUALIFICATION_v0.md), [build and context selection](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_SELECTION_v0.md), [attempt and independent replay](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ATTEMPT_v0.md) |
| B2 manual guard acquisition procedure | Documented through #3066: explicit source/input/environment selection, separate build and native acknowledgements, one disposable observer, failure-prefix preservation and two independent checker processes. Concrete environment selection and actual native acquisition remain pending; no hosted carrier is added. | [Manual acquisition procedure and remaining obligations](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md) |
| LRM-02–04 measurement core | Source/representation verification, finite relation comparison and finite support/impact evaluation are implemented within their declared evidence and representation boundaries. | [Input verification](docs/PULSEMECH_LANGUAGE_RELATION_INPUT_VERIFIER_v0.md), [relation comparison](docs/PULSEMECH_LANGUAGE_RELATION_COMPARATOR_v0.md), [support and impact](docs/PULSEMECH_LANGUAGE_RELATION_IMPACT_v0.md) |
| LRM-05 candidate evaluation | Saved candidate-response import and fixed HU/EN source-request evaluation are implemented. The adapter runs LRM-02 verification and publishes inputs for separately invoked LRM-03/04 measurement. | [Candidate import and evaluation](docs/PULSEMECH_LANGUAGE_RELATION_ADAPTER_EVALUATION_v0.md) |

Actual per-consumer loader resolution is complete for the selected nine-return
attempt. Its fresh original/selected-policy admission and current-observer
qualifications retain their recorded source/build-policy trust assumptions;
they do not admit a new containment invocation or a future host.

The next bounded B2 step is concrete environment and outer-policy selection for
the documented guard-acquisition procedure, followed by separately authorized
native acquisition, exact preservation and independent checking. The earlier
two-slot qualification does not establish support for the new containment
namespace births. Even an accepted native guard result leaves executed-helper
admission, remaining full-host qualification, the original containment collector,
selected CPython/bootstrap integration and actual reference acceptance separate.
B2 retains `b2_complete = false`, `metric_pass = null` and
`authority_effect = none`. The bounded B2 observations did not execute the
selected metric runtime or a Q3 measurement.

LRM-05 retains `representation_basis = candidate_only` and
`scope_selection = not_verified`. It makes no model calls and reports no provider
extraction accuracy. Relation and impact measurement remain separate invocations;
LRM-06 replay and diagnostic integration remain open.

The preserved Q2 result remains **FAIL: 49 of 50 eligible groups, with one UNKNOWN**.
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) remains open.
These increments do not establish completed Step 5C/5D or activate compute
release authority.

### B2 compile-only follow-up — 2026-12-01

Owner-dispatched [run 46632758372 / 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46632758372)
completed at source `623207c1eee4a8bd60bf54c9972787136e61dc4c` under the explicitly
selected limited host profile v2. One producer invocation recorded two fixed
compilations with byte-identical probe outputs. Two separate data-only build
checkers produced byte-identical accepted reports, and the final carrier report
is `verified_recorded_compile_only_packet`.

The [run checkpoint and exact original ZIP](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
preserve the source, artifact and digest relationships. This is a successful
recorded compile-only step; no produced probe was executed, and no native context
selection or guard qualification was performed. The next step is a fresh
owner-reviewed execution-context selection and a separately acknowledged native
attempt under the [acquisition procedure](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md).
Complete host qualification, the original containment collector and reference
acceptance remain pending. B2 retains `b2_complete = false`, `metric_pass = null`
and `authority_effect = none`; [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open. The November 29 snapshot above and earlier refusal records retain
their historical source and execution scopes.

### B2 finite exit plan — 2026-12-01

> **Historical planning snapshot.** This dated section describes the source-bound
> v0 plan recorded at `429aeeb33d881ecbe875448ad663647d42ea56cd`. It is not
> the current B2 operational state. Use the
> [B2 finite exit current state v1](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md)
> for the evidence-bound state after native acquisition #7 and audit-source
> survey #1.

The [B2 exit and worker integration plan](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md)
consolidates the remaining claim/applicability decision, native host and original
containment route, real runtime, coupled worker interfaces and supported
acquisition handoff. Its [finite ledger](docs/compute/required_gate_idempotence_b2_exit_plan_v0/exit_plan_v0.json)
records acceptance evidence and freshness rules, with B3 development able to
proceed using explicitly synthetic controls. The retained-job carrier and new
worker profile are proposals for review; they are not implemented by this unit.

An [exact CPython 3.11.16 upstream candidate](docs/compute/required_gate_idempotence_b2_exit_plan_v0/runtime_candidate_v0.json)
was downloaded, hashed and inspected as data without execution or installation.
The recorded inventory identifies missing providers and compatibility blockers;
no selected runtime capsule or actual bootstrap is accepted. Public observed
acquisition remains closed, `b2_complete = false`, `metric_pass = null` and
`authority_effect = none`; [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open. The accepted compile-only record and earlier dated snapshots above
retain their original scope.

### B2 selected native guard carrier — 2026-12-02

The [retained-job native guard carrier](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_HOSTED_v0.md)
implements the next host-route step with two manual workflows, original-input
admission, a bounded controller and an independent outer checker. It reuses the
exact accepted compile-only build, reconstructs all original prerequisites,
publishes a fresh context selection and waits for a later owner decision bound
to that exact run, source and review packet. Source, publication, decision and
context rechecks precede at most one disposable native adapter invocation.

The complete 21-case native endpoint, two separate accepted attempt-checker
reports and the outer packet must all pass in an actual selected run. The new
scripted regressions do not supply that observation. Actual native qualification,
the remaining original containment route, real runtime and worker integration
remain pending. Public observed acquisition stays closed; `b2_complete = false`,
`metric_pass = null` and `authority_effect = none`.
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) remains open.
Earlier dated snapshots and the finite plan retain their historical scope.

### B2 seccomp observer correction — 2026-12-03

The [v1 selected guard route](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_HOSTED_v1.md)
preserves the original failed acquisition `47079421949/1`. Its owner decision
was consumed and one adapter invocation began, but the observer rejected an
intermediate seccomp exit stop and killed the task during cleanup. That record
remains incomplete. The corrected observer recognizes only the narrowly bound
fatal-pending stop and still requires the subsequent natural `SIGSYS` endpoint.

V1 keeps the frozen historical build and v0 checker sources intact, separates
historical build provenance from the corrected observer's source bindings, and
uses new selection, attempt and manual carrier identities. Offline and scripted
tests do not establish native qualification. A fresh v1 retained context and
later exact owner decision remain necessary; `runtime_accepted = false`,
`b2_complete = false`, `metric_pass = null`, `authority_effect = none`, and
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) remains open.

### B2 selected self-exec refusal and diagnostics — 2026-12-03

The subsequent [v1 acquisition `47163044209/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47163044209)
consumed the correct owner decision and recorded one native attempt. Its first
19 case sequences replay to completion; case 20 (`graph_inheritance`) stopped
when the selected `execveat` returned `EACCES`, so case 21 did not run. The whole
qualification remains incomplete. The earlier seccomp observation correction
handled the previously failing case 2 on this run.

The [bounded diagnostic extension](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_HOSTED_v1.md#v1-self-exec-refusal-and-bounded-diagnostics)
collects the missing namespace, security-label and descriptor metadata at a
refused self-exec and preserves it in the existing adapter stderr log after
cleanup. It supplies evidence for the next diagnosis; it does not establish a
fix for the underlying access refusal. A fresh exact-source acquisition and
later owner decision are still required. All 21 cases, existing checkers and
the `runtime_accepted=false`, `b2_complete=false`, `metric_pass=null`,
`authority_effect=none` boundaries remain in force.


### B2 case-20 exec refusal and AppArmor audit — 2026-12-04

[Native acquisition `47309756064/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47309756064)
again reached case 20. The selected probe's exec returned `EACCES` while the
`unprivileged_userns` AppArmor profile was enforcing. The preserved packet
contains no kernel audit record matching that exec. The cause remains open.

[PR #3080](https://github.com/HKati/pulse-release-gates-0.1/pull/3080) added
a kernel journal check before owner review and a [separate audit diagnostic](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_HOSTED_v1.md#case-20-apparmor-audit-diagnostic)
for a fresh acquisition. The diagnostic reports a denial only when exactly one
audit record matches the observed exec. Native guard qualification still
requires all 21 cases, two accepted attempt-checker reports and an accepted
outer packet. [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open with `b2_complete=false`, `runtime_accepted=false`,
`metric_pass=null` and `authority_effect=none`.

<a id="latest-b2-checkpoint"></a>

### B2 native guard and audit-source visibility — 2026-12-05

The [current B2 status record](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md)
binds the latest operational state without rewriting the historical v0 exit
plan. Owner-dispatched acquisition
[`47524205703/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703)
completed cases 1–19. Case 20 returned `EACCES` from the selected `execveat`,
case 21 did not start, and two independent checker reports were byte-identical
and incomplete. The outer result remains `preserved_incomplete_guard_carrier`;
the rejecting check is unresolved.

The separate read-only audit-source survey
[`47545605275/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275)
ran at source `875254e7d653cf49b65f844ac84c1d25e7192e4d`. Its visibility-witness
and detailed AVC/SYSCALL queries both returned no rows to the normal runner
account. Pair counts are measured zeroes over the returned detail set, while
`source_visibility=unestablished`. Empty visible output does not establish that
no denial occurred. The survey ran on a different boot from acquisition #7 and
cannot attribute that historical refusal.

No new native attempt is authorized by this result. The next step is a separate
reviewed environment and observation-route decision that fixes reader identity,
permissions, evidence source, same-run correlation, privacy, failure behavior,
acceptance artifact and freshness. B2 retains `b2_complete=false`,
`runtime_accepted=false`, `metric_pass=null`, `authority_effect=none`;
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7442020949)
remains open.
### B2 offline entry replay

The [scripted entry checker](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_v0.md)
uses the startup helper from compile-only build `48668069644/1`.
The [entry checker](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_NATIVE_v0.md)
uses seven snapshot interpreters and checks two ordered passes of
41 capability-drop calls each, the joint L/R/T checkpoint and cleanup.

The [loopback checker](docs/compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_NATIVE_v0.md#10-strict-authored-loopback-replay)
verifies 15 syscall entry/return pairs in a constructed Linux x86-64
event stream. It checks process identity, credentials, descriptor reuse,
the address and link requests for `lo`, and both netlink acknowledgements.

The [native guard attempt](#latest-b2-checkpoint) remains incomplete.
Offline replay leaves `native_retry_authorized=false`, `b2_complete=false`,
`metric_pass=null` and `authority_effect=none`.

<a id="recent-development-checkpoints--2026-11-04"></a>

### Historical development checkpoints — 2026-11-04

This snapshot records the state on November 4. Later records cover
[November 29](#current-development-checkpoint--2026-11-29),
[B2 offline entry replay](#b2-offline-entry-replay) and
[LRM-06](#lrm-06-and-related-work).

This documentation checkpoint describes source
[`1f6ad0961ec4dc576916248681651254996b6ea5`](https://github.com/HKati/pulse-release-gates-0.1/tree/1f6ad0961ec4dc576916248681651254996b6ea5).
These increments retain their separate evidence scopes; they do not establish
accepted current-run release evidence or complete Step 5C/5D.

- **Anchor Integrity v0.1 — WP2A/B/C:** implemented offline diagnostic
  [local byte/reference binding](docs/ANCHOR_INTEGRITY_v0_1_WP2A_BINDINGS.md),
  [explicit JSON Pointer projection](docs/ANCHOR_INTEGRITY_v0_1_WP2B_JSON_POINTER.md)
  and [materialized verifier-record binding](docs/ANCHOR_INTEGRITY_v0_1_WP2C_VERIFIER_RECORDS.md).
  Matching records do not establish that the declared verifier ran or that its
  declaration is true. Semantic verification and verifier trust admission remain
  separate; `authority_effect = none`, `release_authority_activation = false`.
- **Language Relation Measurement — LRM-01:** the
  [contract foundation](docs/PULSEMECH_LANGUAGE_RELATION_MEASUREMENT_v0_CONTRACT.md),
  schemas and synthetic reference fixtures are present. The source-mapping
  verifier, relation comparator, impact evaluator, extractor and replay runner
  are not implemented; `authority_effect = none`.
- **QRH003 v0.1.3:** the [isolated offline audit demonstrator](docs/PULSEMECH_QRH003_AUDIT_REFERENCE_v0.md)
  includes the Python source-binding correction. The historical pilot retains
  `BLOCK` and replay `MATCH`; native proof capture is `NOT_IMPLEMENTED`, and no
  production QRH certificate is established. Its local offline profile remains
  separate from repository release authority.
- **Q3:** [standalone recomputation](docs/compute/PULSEMECH_Q3_REFERENCE_RECOMPUTATION_v0.md)
  and the separate [native preflight/capture implementation](docs/compute/PULSEMECH_Q3_NATIVE_CAPTURE_v0.md)
  are present. The [runtime part transport](docs/compute/PULSEMECH_Q3_RUNTIME_PART_TRANSPORT_v0.md)
  is inactive and unconfigured (`RUNTIME_TRANSPORT_UNCONFIGURED`); hosted retrieval
  remains unverified. `q3_fairness_ok` remains unsupported in the release
  dispatcher and independent admission; `authority_effect = none`.
- **Paradoxon PD-SM-02-W1:** environment admission `41362257003/1` completed
  with zero candidate invocations and status `ADMISSION_COMPLETED_UNATTESTED`.
  The [preserved native request and prior admission](docs/experiments/PD_SM_02_W1_NATIVE_REQUEST_v0.md)
  and [manual hosted native integration](docs/experiments/PD_SM_02_W1_HOSTED_NATIVE_v0.md)
  are on this source. The separate native-capture evidence preservation
  [PR #2984](https://github.com/HKati/pulse-release-gates-0.1/pull/2984) remains open
  and is not part of this snapshot. Admission completion does not establish an
  externally attested native witness; `authority_effect = none`.

### Completed historical producer-input capture — Step 4A

The exact historical PULSE CI #6066 producer-input capture is preserved
and independently replay-verified. Its five files retain the raw
run-attempt and jobs-response bytes, two exchange metadata records,
and the canonical manifest.

Post-merge verification reproduced identical offline diagnostics and
the exact manifest from the preserved inputs. All ten targeted
disposable-copy mutation probes were rejected.

This completes the historical producer-input prerequisite. The capture is not
itself the runtime-packet producer or its derived packet; that separate bounded
Step 4B result is recorded below. The capture is not a transition measurement
or retroactive release-authority input.
The future operational path separately requires exact current-run
source capture before its authority decision.

`same_run_release_authority_eligible = false` ·
`active_gate_eligible = false` · `authority_effect = none`

[Verified capture, evidence and development boundary](PULSEMECH_TECHNICAL_OVERVIEW.md#15i-completed-historical-post-run-producer-input-capture)

### Historical runtime-packet production and preservation — Step 4B

The offline historical `post_run_platform_export` producer is implemented
through **#2867**, and its exact four-file result is preserved through **#2868**.
The original capture remains source evidence; a separate derived runtime packet
now records **8 jobs, 171 steps and one collector**, with **partial** coverage.

The preserved local execution record documents two byte-identical constructions
and separate successful validations. The supplied post-merge review separately
validated the actual preserved packet under Python 3.14.4 with all **34 semantic
checks true**; it did not repeat full producer reconstruction because a required
historical Git object was unavailable in that cloud environment.

This is bounded historical production and preservation, not live instrumentation,
complete runtime-observed connected proof, resource measurement or compute-gate
activation. The collector is excluded from subject totals; unobserved values
remain unavailable. The future current-run path still requires source capture
before its authority decision.

[Verified Step 4B result and evidence limits](PULSEMECH_TECHNICAL_OVERVIEW.md#15j-historical-runtime-packet-production-and-preservation--step-4b) ·
[Exact preserved files and reproduction instructions](preservation/pulse_ci_6066/runtime_observation_packet_v0/README.md)

### Accepted runtime-bound report and relation — Step 5A

**#2872** adds the runtime-bound construction path through the existing immutable
subject-input bridge and single analyzer core, followed by separate source-aware
report/relation validation and non-active candidate materialization. Its exact
merge is `5afb4404719fb04d3ee32a007cdbb8b47c220118`; the bounded **#2870** work order
is accepted and closed.

The artifact-observed baseline remains identifiable. Collector/subject separation,
conservative source qualification and content-derived replay locators preserve
partial or unknown evidence instead of manufacturing complete results. Packet
integrity, observation extent, relational coverage, comparison completeness and
resource coverage stay separate.

The merge-bound GitHub Tools smoke execution passed **418 affected-suite cases**,
including the historical source-aware chain, within the unchanged **153-program**
registered path. Those results are separate from the cloud review's missing-history
failures, which remain recorded. The historical #6066 packet is still partial;
the full actually observed Step 5 proof and a public manually dispatched Step 3F/3G
proof instance are not claimed. No live acquisition, resource measurement or
compute-gate activation is added.

`same_run_release_authority_eligible = false` ·
`active_gate_eligible = false` · `authority_effect = none`

[Verified Step 5A result and evidence limits](PULSEMECH_TECHNICAL_OVERVIEW.md#15k-runtime-bound-report-and-relation--step-5a) ·
[Bounded acceptance record](https://github.com/HKati/pulse-release-gates-0.1/issues/2870#issuecomment-5577131873)

### Completed bounded observed checker/consumer reference — Step 5B

The bounded Step 5B implementation from **#2876** reuses the existing
subject-input producer, immutable bridge, single analyzer core, source-aware
report/relation validators and separate candidate materializer. It does not
introduce a parallel analyzer or release-authority mechanism.

```text
implementation:
PR #2876
c32508f8afb58381225fec0b426b85b00e32fe11

implementation tree:
74dd65d82124170b7d8f459925962bb8bc09fe2b
```

The actual owner-dispatched reference acquisition is:

```text
workflow:
PULSEmech bounded execution reference

event / branch:
workflow_dispatch / main

run / number / attempt:
34402387728 / 1 / 1

job:
102637163024

artifact:
10123984621

source:
c32508f8afb58381225fec0b426b85b00e32fe11
```

The unchanged strict checker ran three times against exact controlled inputs.
Three distinct downstream consumers retained the actual checker outcomes:

```text
allow:
checker exit 0
→ ready

block_false:
checker exit 1
→ held

missing_required:
checker exit 2
→ held
```

A successfully completed consumer does not convert checker exit `1` or `2`
into ALLOW.

The exact acquisition artifact and separate source-bound verification evidence
are preserved through **#2877**:

```text
preservation merge:
12b42736a9f8a1da16e3659a2d2099058207129b

preservation tree:
b44c9f7cfa24c0dafbc8c38973fbbca37295f7d1
```

Fresh independent replay reproduced:

```text
exact preparation carrier
→ source-bound capture validation
→ reconstruction process 1
→ reconstruction process 2
```

Both completed reconstruction processes reproduced the acquired
**322,567-byte, 12-member reconstruction ZIP byte-for-byte**.

All ten preserved negative or preservation scenarios were reproduced at their
intended semantic rejection boundaries. The preservation review found no
actionable preservation, replay or bounded-claim defect.

Exactly six direct checker/consumer occurrences remain distinct. Within:

```text
six_declared_direct_processes_and_their_bound_io
```

the accepted bounded state is:

```text
I — bounded packet integrity: complete
E — bounded observation extent: complete
R — bounded relational coverage: complete
C — comparison_complete: true
M — resource coverage: unavailable
```

The relation contains six expectations, six observations, six decisive
relations and zero unresolved relations.

The whole runtime packet remains `partial`. The projection collector remains
a partial collector rather than a seventh fully observed subject process.
No resource measurement has been introduced.

The three non-active compute candidate values are true only for this bounded
reference:

```text
compute_transition_path_complete: true
compute_transition_authority_binding_ok: true
compute_transition_unbound_mutation_absent: true
```

They do not replace the differently scoped generic runtime-report state:

```text
authority_binding_complete: false
decision_closure_complete: false
```

The Step 5B implementation registered one new permanent regression program,
bringing its historical tools-test manifest to **154 unique program paths**.
The Step 5A section above retains its historical 153-program execution record.
The current program inventory is maintained in [`ci/tools-tests.list`](ci/tools-tests.list);
these historical counts are not current-manifest assertions.

The preserved authority boundary remains:

```text
authority_effect: none
same_run_release_authority_eligible: false
active_gate_eligible: false
```

This bounded result does not declare complete Step 5, whole-runtime
live/current-run observation, resource measurement, compute budgeting,
deployment admission, active compute enforcement or Step 7 promotion complete.

[Verified Step 5B result and remaining boundary](PULSEMECH_TECHNICAL_OVERVIEW.md#step-5b-bounded-observed-reference) ·
[Exact preserved reference and replay record](preservation/compute_bounded_execution_reference_v0/run_34402387728_attempt_1/README.md) ·
[Bounded acceptance record](https://github.com/HKati/pulse-release-gates-0.1/issues/2875#issuecomment-5609641514)


### Step 5C implementation and reference boundary

The selected current-run whole-runtime observation mechanism is implemented
through [#2880](https://github.com/HKati/pulse-release-gates-0.1/pull/2880).
The pre-acquisition correction in
[#2886](https://github.com/HKati/pulse-release-gates-0.1/pull/2886) is also merged.
It preserves the separate checker, exact source bindings, positive reconstruction
coverage and fail-closed production admission.

Here, whole-runtime means the predeclared selected workflow/job/step graph
within the declared evidence profile, not every host process or provider-internal
operation. The selected evidence profile retains its explicit visibility gaps.

After valid release preflight, hosted evidence production and upload precede
required-gate rejection. Preserved or attested evidence cannot promote a rejected
candidate. All 19 required gates remain: five generic recipes, three individual
Q2/Q3/Q4 intakes, ten predicates through one shared family intake and one
unsupported native idempotence requirement. The hosted path explicitly supplies
the three selected original family/Q4 raw inputs to the existing gate entrypoints.
Each intake separately checks selected inputs, metric outcomes and release
applicability; invalid evidence, a failed metric or unestablished applicability
still blocks.
A green PR run with hosted jobs skipped does not prove live inference,
completed attestation or a successful 19-gate release reference.

The actual current-run reference, exact preservation and separate source-bound
reconstruction acceptance remain open under
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The six-supported-gate positive TEST profile is reconstruction test evidence,
not a replacement production policy or an accepted Step 5C acquisition.
Step 5D wider R/C closure, Step 6 resource measurement and Step 7 compute-policy
promotion remain separate work; no active compute authority is added.

[Step 5C evidence contract and acceptance boundary](docs/compute/PULSEMECH_COMPUTE_WHOLE_RUNTIME_OBSERVATION_CONTRACT_v0.md)

### Q2 implementation and preserved native tokenizer checkpoint

At the documentation checkpoint `65b51603ea64d0878df28894572fd976be0a1a4f`
(2026-10-15), the merged Q2 work extends the earlier Step 5C implementation:

| Evidence or implementation | Bounded state |
|---|---|
| Original capture `37600313529/1` | All 150 calls completed; 147 eligible responses and 49 eligible groups against 50 required; one UNKNOWN group; correctly verified metric FAIL |
| Dedicated archived Q2 intake and candidate admission | Implemented through #2906; input, capsule, source and current-run admission checks do not convert historical inference into current-run inference |
| Published capsule and artifact roundtrip `38097352170/1` | Fixed original inputs for the later tokenizer check; publication alone proves no model loading or new inference |
| Q2-1 native tokenizer `38478598045/1` | Four declared occurrences completed with exits `0 / 0 / 1 / 0`; verified cleanup; separate canonical offline replay; exact checkpoint preserved through #2925 |

The Q2-1 acquisition/replay source remains
`d44bf963cbac377366e95ae7ac9e3603fff894a4`; neither the preservation commit nor
this documentation checkpoint replaces it. Q2-1 made zero new model calls and
does not establish model readiness or the complete worker protocol. Historical
49/50 FAIL / release BLOCK remains unchanged. Durable owner-held retention of
the five original replay inputs remains `not_verified` in the preserved record.

At this checkpoint, [PR #2927](https://github.com/HKati/pulse-release-gates-0.1/pull/2927)
is separate proposed Q2-2/Q2-3 implementation, not a merged or acquired result
of this checkpoint. A later implementation merge, explicitly authorized native
execution, and Q2-4 comparison/preservation are distinct events. This section
claims no completed full Q2, Step 5C/5D acceptance or production authorization.

Subsequent implementation update: PR #2927 was merged as
`a5a1bac8d46a8aaa73edfb5882ee29a200b4f84a`.
This records implementation acceptance only; it does not establish
completion of, or authorize, a native Q2-2/Q2-3 worker run.
Q2-4 comparison and accepted native evidence preservation remain separate.
The pinned checkpoint and original acquisition/replay identities above
remain unchanged.

[Historical capture and verified FAIL](docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#12-recorded-native-capture-and-verified-q2-fail) ·
[Q2-1 native result and separate replay](docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#13-recorded-q2-1-native-tokenizer-and-canonical-replay-checkpoint) ·
[Dedicated intake contract](docs/compute/PULSEMECH_Q2_ARCHIVED_INTAKE_CONTRACT_v0.md)


### Q2 native worker and offline verification

The separately owner-authorized [native worker run `39057898256/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/39057898256)
completed on source `8f86ac9e787914e0b3b41228c56e866a115bea16` under
`reviewed_native_platform_v1`. The recorded result contains 150 completed model
calls, model-readiness observation, a complete worker protocol, all four native
phases, verified cleanup and an unchanged source recheck.

The original [Actions artifact `12110163479`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/39057898256/artifacts/12110163479)
contains the 618-member evidence carrier and its receipt. A separate source-bound
offline carrier check accepted that evidence against the exact 42-file source
closure; all seven disposable negative controls rejected. A separate metric
replay reproduced the original summary and checker output byte-for-byte. These
local checks performed no new inference or native-host observation; the carrier
replay used the preserved token map, not repeated tokenization.

**Successful execution and evidence verification are not metric PASS.**
The native result and separate metric replay retain 150 responses, 147 eligible
responses and 49 eligible groups against 50 required: 49 CONSISTENT,
0 INCONSISTENT and 1 UNKNOWN. The metric remains FAIL; the metric builder
exited 1 and its separate checker exited 0.

All seven v1 native platform fields match. Historical full-platform equality
remains false; `historical_comparability=not_established` and
`q2_comparison_accepted=false`. The earlier capture and Q2-1 records above retain
their original identities and historical 49/50 FAIL / release BLOCK.

Only metadata and aggregate results are published here. The raw Actions evidence
has the separately authorized 30-day retention; durable owner-held retention
remains `not_verified`. Full Q2/Step 5C/5D acceptance and release authorization
remain open; `full_release_host_verified=false`, `authority_effect=none` and
production, active-gate and same-run release-authority eligibility remain false.

[Native and offline verification checkpoint — fixed documentation snapshot](https://github.com/HKati/pulse-release-gates-0.1/blob/94b441021500361cac97a2c4814d69f344e89915/docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#16-recorded-q2-2q2-3-native-worker-and-offline-verification-checkpoint) ·
[Reviewed native platform contract](docs/compute/PULSEMECH_Q2_NATIVE_PLATFORM_v1.md)
### Q2-4 field comparison

The [field comparison](docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#17-recorded-q2-4-field-comparison-checkpoint)
paired all 150 calls from runs `37600313529/1` and `39057898256/1`.
Generated token IDs, output bytes, stop reasons and typed extractions
matched in every pair. The runner images differed. Both runs retained
**FAIL** because only 49 groups met the eligibility criteria against a
minimum of 50. Full Q2-4 acceptance and verification of durable
owner-held custody remain open.

### Q3 runtime input companion

The preserved runtime input for PULSEmech Q3 is published in the
[PULSEmech Q3 runtime input companion repository](https://github.com/HKati/pulsemech-q3-runtime-inputs).
It is a supporting input archive for this project.

The fixed [immutable release `q2-runtime-37148637546-1-v1`](https://github.com/HKati/pulsemech-q3-runtime-inputs/releases/tag/q2-runtime-37148637546-1-v1)
contains the twenty unchanged runtime fragments, the split manifest, the English
source/notice companion and three source RPMs: **25 uploaded assets,
821,365,369 bytes**. The original runtime archive is reconstructed from its
twenty fragments.

[Published release record](docs/compute/q3_runtime_release_binding_v0/README.md) ·
[Machine-readable release and asset identities](docs/compute/q3_runtime_release_binding_v0/RELEASE_BINDING.json)

At the 2026-11-09 publication checkpoint, all 25 asset names, exact sizes and
GitHub-reported SHA-256 digests matched the preserved reference inventory.
The record fixes release ID `438650666`, the tag target commit and every
asset ID, name, size and digest.

The [acquisition controller](PULSE_safe_pack_v0/tools/acquire_q3_reference_inputs_v0.py)
selects `github-release-assets-v0`, with fixed companion-repository, release,
tag-target and asset identities. The
[release transport adapter](docs/compute/PULSEMECH_Q3_RUNTIME_RELEASE_TRANSPORT_v0.md)
is configured; actual-runner retrieval through this route and transport readiness
remain unverified. Publication and configuration supply no new acquisition
evidence or authorization for preflight, capture, model execution or Q3 measurement.
`runtime_transport_ready=false`,
`actual_runner_retrieval_verified=false`,
`label_correctness=not_verified`, `authority_effect=none`;
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains the open main-project work item.

### Device Ledger bounded mechanical proof

The repository contains a completed bounded proof that does not depend on a
privileged external validating authority:

```text
bounded relation
→ exact evidence records
→ predecessor-bound record chain
→ terminal checkpoint
→ canonical ledger
→ checkpoint signature
→ canonical manifest
→ package signature
→ deterministic .pulseledger
→ separately implemented verifier reconstruction
→ reproducible PASS or fail-closed rejection
→ minimal runnable iPhone result surface
→ exact artifact export
→ exact Capsule manifest contract
→ deterministic four-member Reproduction Capsule
→ Capsule A/B/canonical byte identity
→ two separate exact positive verifier executions
→ targeted CRC-consistent package-signature rejection
→ canonical reproduction result
```

The verifier is separate because it reconstructs the result from the exact
artifact bytes without trusting a producer verdict.

```text
separately implemented verifier
≠ external validating authority
≠ institutional approval
```

The Reproduction Capsule adds a portable execution carrier around the already
closed Device Ledger proof. It carries exact copies of:

```text
canonical Capsule manifest
canonical .pulseledger
existing standalone verifier
canonical expected positive verifier report
```

The deterministic runner constructs the Capsule twice in separate processes and
workspaces, requires exact byte equality with the checked-in Capsule, executes
the unchanged standalone verifier twice, and performs one isolated
package-signature mutation that must fail exactly at
`package_signature_valid`.

Canonical outputs:

| Object | Size | SHA-256 | Git blob SHA-1 |
|---|---:|---|---|
| Reproduction Capsule | `285144` bytes | `49e02cf3daa466170b7ffee681ceb06c23410010b64e23137022541ec7691678` | `5b2647823e59bde24cf9125851c1490e3149dfab` |
| Reproduction result | `31188` bytes | `d0a659c572dcde11315f518d350361f6fc7690027c7e2682111f88a519b34ad1` | `9b5a240495b357c64a510e6019e4d7189c29152e` |

The complete pinned reference-environment entrypoint is:

```bash
gh workflow run \
  pulsemech_device_ledger_reproduction_capsule_v0.yml \
  --repo HKati/pulse-release-gates-0.1 \
  --ref main
```

This command dispatches the workflow asynchronously. A completed reproduction
requires the workflow to finish successfully and its exact proof outputs to
pass the workflow checks.

The portable local proof replay is:

```bash
python3 \
  tests/test_pulsemech_device_ledger_reproduction_capsule_execution_v0.py
```

The local entrypoint runs the sanitized, completion-guarded 15-test regression.
It replays the two constructions, both positive verifier processes, the targeted
negative mutation, and the canonical-result relation on the current host. It
does not represent pinned reference-container artifact regeneration.

The canonical reproduction result records orchestration evidence. The existing
standalone verifier remains the verifier, and the runner does not become a
second verifier verdict.

The reference demonstration remains explicitly bounded:

```text
record_status = synthetic_reference
identity_scope = fixture_installation
key_origin_profile = fixture_software_p256
```

It proves the complete artifact, binding, reconstruction, rejection, display,
export, Capsule construction, and reproduction path. It does not claim live
production monitoring, production Keychain or Secure Enclave identity,
platform attestation, physical-device identity, device-security status,
universal cross-platform reproducibility, external approval, or release
authority.

Canonical proof and reproduction records:

- [**PULSEmech Device Ledger Bounded Mechanical Proof v0**](docs/PULSEMECH_DEVICE_LEDGER_BOUNDED_MECHANICAL_PROOF_v0.md)
- [**External Verification Path v0**](docs/EXTERNAL_VERIFICATION_PATH_v0.md)

```text
bounded mechanical self-proof = closed
deterministic Reproduction Capsule = closed
minimal runnable iPhone demonstrator = closed
reproduction_result_role = orchestration_evidence_not_verifier_verdict
producer_verdict_trusted = false
authority_effect = none
external_validation_claim = none
broader iPhone product development = separate
```

### Completed hosted release-grade reference run

The first completed public non-stubbed release-grade reference run is
documented in:

- [Release-grade Reference Run Note v0](docs/RELEASE_GRADE_REFERENCE_RUN_NOTE_v0.md)
- workflow: [PULSE CI #6066](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/29249887581)
- source commit: `46b639706e23f80fe296a8893be18e2b5ab21f7e`
- run mode: `prod`
- `strict_external_evidence=true`
- `llamaguard_evidence_mode=hosted_full_runtime`
- active policy sets: `required + release_required`
- current-run LlamaGuard attestation: `35064328`
- artifact-binding attestation: `35064483`
- primary gate result: `allow`
- release decision: `PROD-PASS`
- structural package completeness: `135 / 135`
- independent package verification: `157 / 157`
- Tools smoke manifest: `118` entries — `PASS`
- overall workflow result: `Success`

The release-grade PULSE reference is not merely a run.

It is a closed, digest-backed, reconstructable evidence packet bound to one
repository, commit, workflow run, run attempt, current-run key, policy,
materialized gate set, strict decision, artifact inventory, and verification
path.

The completed run record remains a review and provenance surface.

It does not independently create release authority.


## Tier 0 self-contained PULSE evidence floor✅

**Historical record — not a current release-dispatch procedure.**

The recorded Tier 0 run exercised a self-contained evidence-floor path without
hosted external model access under its then-current workflow. Its recorded
`workflow_dispatch` inputs were:

```text
strict_external_evidence=true
llamaguard_evidence_mode=tier0_not_required
```

The release preflight corrected in #2886 now rejects this combination:
`strict_external_evidence=true` selects release-grade execution, which requires
`hosted_full_runtime`. The record below is retained as historical evidence, not
as an instruction to bypass that requirement or proof of current reference readiness.

Historical observed result:

PULSE CI
→ success

self-contained PULSE evidence floor
→ produced

hosted LlamaGuard runtime lane
→ skipped

external model pass
→ not claimed

Mechanical path:

required-gate evidence
→ non-stubbed candidate status
→ self-contained PULSE evidence floor
→ final status summary
→ release-grade artifact postconditions
→ audit sidecars

Authority boundary:

Tier 0 self-contained floor
≠ hosted external model evidence
≠ release authorization

The recorded Tier 0 floor concerns the self-contained mechanics exercised in
that run; it does not supply hosted model evidence. Hosted execution remains
explicitly selected, and is mandatory for an accepted release-grade invocation
under the corrected preflight. That invocation still requires substantive gate
evidence; selecting hosted mode alone cannot produce release acceptance.

### Tier 0 external review recalibration

The historical controlled Tier 0 run informs external review without changing release authority or the current release-input contract.

- [Tier 0 external review recalibration v0](docs/TIER0_EXTERNAL_REVIEW_RECALIBRATION_v0.md) — distinguishes the public reader-surface caveat from the controlled Tier 0 self-contained evidence-floor milestone.

```text
Public reader surface
→ not release authority by itself.

Tier 0 controlled run
→ self-contained PULSE evidence floor passed.

Hosted external-model evidence
→ not claimed by this historical Tier 0 record.
→ required for release-grade execution under the corrected preflight.
```

### Public PULSEmech Core execution record

A public, manually dispatched PULSEmech Core execution completed successfully on the then-current `main`, at the fixed source identified below.

- record: [PULSEmech Core Execution Record v0](docs/PULSEMECH_CORE_EXECUTION_RECORD_v0.md)
- workflow: `PULSE CI #5728`
- source commit: `92eec8c5fd58467671924f86e4aa3253a5535d72`
- workflow result: `Success`
- Core required-gate enforcement: `PASS`
- artifact-provenance binding: `materialized and verified`
- artifact-binding attestation: `created`
- completed non-stubbed release-grade reference run: separate completed record — `PULSE CI #6066`

The run demonstrates the executable Core mechanism and its fail-closed boundary.

```text
public Core execution #5728
≠ hosted release-grade execution #6066
```

The broader release-decision sidecar correctly remained `FAIL` because stage and release-grade conditions were not satisfied.

This record remains the public operational proof of the Core mechanism. The checked-in implementation now also contains the exact LlamaGuard workflow identity, the hosted current-run LlamaGuard evidence-production and attestation path, the verifier-bound release-grade path, complete-package assembly, the structural package-completeness preflight, and independent package verification.

Those implemented capabilities do not retroactively convert `PULSE CI #5728`
into a release-grade run. The separate fixed-source `hosted_full_runtime`
execution completed as `PULSE CI #6066` and is recorded in
[RELEASE_GRADE_REFERENCE_RUN_NOTE_v0.md](docs/RELEASE_GRADE_REFERENCE_RUN_NOTE_v0.md).

### Authority boundary

```text
evidence existence ≠ verified evidence
verified evidence ≠ materialized gate state
materialized gate state ≠ release authority by itself
reader or audit surface ≠ release authority
```

Release authority exists only through the connected declared-policy path:

```text
recorded release evidence
→ status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

---

## 🚀 Runtime Evidence: Separating Execution from Release Authority

### PULSEmech Runtime Evidence Matrix

These public Kaggle runs demonstrate PULSEmech as an executable instrument, not
only as a documentation pattern.

They show the runtime evidence layer that makes release authority measurable as
an artifact-bound, pre-deployment state: runtime observations are captured,
processed, and bound into reviewable artifacts before any release-authority claim
is allowed to stand.

The system does not rely on assumptions or post-event logging; it validates the
pre-deployment boundary directly in the runtime environment.

Ordinary CI execution proves that commands ran.

PULSEmech runtime evidence shows whether runtime observations can be captured,
bound, and transformed into reviewable evidence without being mistaken for
release authority.

- [PULSE Kaggle Run 0 Capture Smoke v0](https://www.kaggle.com/code/horvathkatalin/pulse-kaggle-run-0-capture-smoke-v0) — diagnostic capture smoke for SHA-256-bound, non-authoritative PULSEmech review artifacts.✨

- [PULSEmech Explainable Evidence Transform Demo v0](https://www.kaggle.com/code/horvathkatalin/pulsemech-explainable-evidence-transform-demo-v0) — human-readable diagnostic demo of raw observations transformed into SHA-256-bound PULSEmech review artifacts.✨

  ```text
  Kaggle run ≠ verifier
  Notebook output ≠ verified evidence
  Digest match ≠ relation satisfaction
  Metric score ≠ gate materialization
  Packet preview ≠ release authority
  ```

  ```text
  raw observations
  → processed diagnostic evidence
  → SHA-256 artifact binding
  → diagnostic review artifact
  ```


Release authority in PULSE is a connected, materialized evidence state. Recorded current-run release evidence is bound to `status.json`, declared gate policy, the workflow-effective materialized required gate set, `PULSE_safe_pack_v0/tools/check_gates.py`, and the primary CI workflow before an allow/block release decision can exist.

PULSE is an artifact-bound release-authority system for AI applications and AI-enabled systems.

The evidence-producing surfaces for PULSE include AI applications, model behavior, evaluation suites, detector systems, review processes, logs, dashboards, and deployment pipelines.

These surfaces produce, record, or render candidate release evidence: behavior records, scores, summaries, traces, reviews, CI records, and stability signals.

PULSE materializes recorded current-run release evidence into artifact-bound release state before deployment.

The release-required materializer admits only verifier-bound, policy-derived gate state. It does not independently decide release.

Release permission is produced only by the complete connected path:

```text
recorded release evidence
→ final status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

The declared-policy primary CI outcome is the recorded terminal enforcement result of that path.

PULSE fills the structural gap between probabilistic AI behavior and deterministic software release permission.

The transition handled by PULSE is:

```text
probabilistic AI behavior
→ recorded candidate release evidence
→ artifact-bound release-authority state
→ deterministic software release permission
```

PULSEmech is the mechanism: an artifact-bound, policy-declared, gate-materialized, CI-enforced evidence-to-decision path.

PULSEmech converts recorded release evidence into deterministic, fail-closed CI allow/block release decisions before deployment under declared policy.

## PULSEmech release-authority materialization map

[![PULSEmech release-authority materialization map: recorded evidence, declared policy, workflow-effective materialized required gates, strict fail-closed enforcement, traceability, and release output.](hero_pulsemech_architecture_map_v0_1.svg)](docs/PULSEMECH_ARCHITECTURE_MAP_v0_1.md)

## Mechanical identity

PULSE release-authority identity is defined by the complete PULSEmech deterministic decision tuple:

```text
(recorded release evidence,
 final status.json,
 declared gate policy,
 workflow-effective materialized required gate set,
 PULSE_safe_pack_v0/tools/check_gates.py,
 primary CI workflow)
→ primary CI allow/block release decision
```

## Normative decision path

| Step | Release-authority role |
|---|---|
| recorded current-run release evidence | Safety, quality, detector, stability, CI, and review evidence recorded before deployment |
| final `status.json` | Machine-readable release-state artifact bound to the recorded run |
| declared gate policy | Policy artifact defining gate requirements for the selected release lane |
| workflow-effective materialized required gate set | Exact required gate set derived and activated by the current workflow lane |
| `PULSE_safe_pack_v0/tools/check_gates.py` | Literal-true, strict fail-closed enforcement over the exact workflow-effective gate set |
| primary CI workflow | Executes the canonical enforcement path and carries its result |
| primary CI allow/block release decision | Deterministic release-boundary result |

PULSEmech evaluates release evidence before deployment.

Recorded release evidence becomes machine-readable release state through the final `status.json`.
Declared gate policy defines the required gates for the selected release lane.

The primary workflow derives the exact workflow-effective required gate set.

`PULSE_safe_pack_v0/tools/check_gates.py` requires every gate in that exact set to be present and literal `true`.

The resulting primary CI allow/block outcome is the release decision.

## Pre-materialization mechanics

PULSE is pre-materialization gate mechanics for release authority: required evidence must materialize before release-grade validation, while unsupported authority must not materialize as a release decision.

This is a non-normative explanatory anchor for the release-authority boundary.
The normative release decision remains:

```text
recorded release evidence
→ final status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

See [`docs/PULSE_PRE_MATERIALIZATION_GATE_MECHANICS_v0.md`](docs/PULSE_PRE_MATERIALIZATION_GATE_MECHANICS_v0.md).


## PULSE - PULSEmech

> [!NOTE]
> **Execution is not authority.**
>
> - [PULSE - PULSEmech](docs/PULSE_RELEASE_AUTHORITY_MECHANICS_BRIDGE_v0.md) — release execution, green CI, approval, and post-failure audit are separated from artifact-bound release authority.


## Authority boundary

| Surface / artifact | Mechanical role | Authority boundary |
|---|---|---|
| PULSEmech decision tuple | Defines the connected release-authority mechanism | Authority mechanism |
| final `status.json` | Machine-readable release-state artifact bound to the recorded run | Normative state carrier |
| declared gate policy | Defines the selected lane gate requirements | Normative policy carrier |
| workflow-effective materialized required gate set | Exact required gate set activated and enforced by the primary workflow | Normative gate-set carrier |
| `PULSE_safe_pack_v0/tools/check_gates.py` and primary CI enforcement | Strict literal-true, fail-closed enforcement | Enforcement carrier |
| Quality Ledger | Reader carrier for recorded release-state artifacts, traceability fields, gate outcomes, and reader-visible evidence state | Non-authorizing carrier |
| release authority manifest | Trace carrier for release-authority reconstruction and review | No independent decision function |
| audit bundle | Audit and preservation carrier for reconstructable release evidence and decision artifacts | Non-authorizing carrier |
| dashboards, badges, and Pages | Publication and reader carriers derived from recorded release-state artifacts | Derived carriers only |
| diagnostic and shadow outputs | Candidate evidence, observation, or review surfaces | May participate only after recorded-evidence admission and workflow-effective required-gate enforcement under declared policy |

### Reviewable mechanics boundary

PULSE does not derive release authority from external review, reader surfaces, audit sidecars, coverage scores, green test results, or documentation claims.

External review may inspect the mechanism, declared claims, implementation, and repository reproducibility.

External review cannot replace the artifact-bound release-authority path.

A separately implemented checker is not an external validating authority.
For the pre-acquisition correction, approval by another person or organization
is not a prerequisite. Positive regressions, source review, exact evidence and
source/run bindings, and the separate reconstruction/checking path remain
required within the declared trust boundary. This does not claim trust-free
acquisition or eliminate platform and runtime dependencies.

`release_authority_v0` is an audit / traceability sidecar, not a second decision engine.

Coverage scores and other metrics are descriptive unless they are explicitly promoted into declared policy, workflow-effective materialized required gates, and strict fail-closed CI enforcement.

A green test result is not release authority unless it is part of the declared, workflow-effective required gate set enforced by strict fail-closed CI.

The mechanical review boundary is documented in [docs/PULSE_REVIEWABLE_MECHANICS_CHECKLIST_v0.md](docs/PULSE_REVIEWABLE_MECHANICS_CHECKLIST_v0.md).

## Release boundary

PULSE acts at the release boundary, before deployment.

| Authority boundary | Operational boundary | Normative decision basis | Decision |
|---|---|---|---|
| PULSE / PULSEmech | Release boundary, before deployment | Recorded release evidence + final `status.json` + declared gate policy + workflow-effective materialized required gate set + `PULSE_safe_pack_v0/tools/check_gates.py` + primary CI workflow | Primary CI allow/block release decision |
| Runtime guardrails | Live interaction boundary, during use | Individual prompt, output, or tool-call state | Interaction-level allow, block, rewrite, route, or refuse |

## Public reader surfaces

| Public surface | Mechanical role | Authority boundary |
|---|---|---|
| Quality Ledger | Reader carrier for recorded `status.json` state, reader-visible evidence state, traceability fields, and gate outcomes | Non-authorizing carrier |
| Public Status JSON | Reader / access carrier for recorded release-state data | Authority review uses the recorded artifact bound to run identity |

Authority carrier:

```text
recorded release evidence
→ status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

- Quality Ledger: https://hkati.github.io/pulse-release-gates-0.1/
- Public Status JSON: https://hkati.github.io/pulse-release-gates-0.1/status.json

## Release-grade reference run

PULSE distinguishes between:

- **Core smoke surface** = minimal deterministic integration and visibility lane
- **Release-grade reference run** = complete, current-run, materialized-evidence release-authority reference lane

The first completed public non-stubbed hosted release-grade run is:

```text
PULSE CI #6066
```

Reference documents:

- [release_grade_reference_run_v0.md](docs/release_grade_reference_run_v0.md) — current definition, acceptance criteria, authority boundary, and post-reference operational path
- [RELEASE_GRADE_REFERENCE_RUN_NOTE_v0.md](docs/RELEASE_GRADE_REFERENCE_RUN_NOTE_v0.md) — completed run record with exact run identity, artifact references, archive digests, package inventory, qualification, and verification results
- [PULSE_RELEASE_GRADE_NEXT_RUN_PLAN_v0.md](docs/PULSE_RELEASE_GRADE_NEXT_RUN_PLAN_v0.md) — completed operational plan and preserved historical work path

The completed record shows:

```text
current-run evidence
→ exact-workflow hosted LlamaGuard evidence
→ cryptographic attestation verification
→ canonical recorded evidence replay
→ policy-derived release-required materialization
→ strict required + release_required enforcement
→ primary allow result
→ PROD-PASS decision artifact
→ complete package
→ structural completeness PASS
→ independent package verification PASS
```

The reference-run documents and artifact packages preserve review,
reconstruction, evidence, and provenance state.

They do not create a second release-decision engine.

Release authority remains:

```text
recorded release evidence
→ status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

<a id="current-verification-checkpoint"></a>

## Preserved verification checkpoints

The records below retain their original subjects, sources and bounded results.
For later work, see [Q5 proof status](#q5-proof-status),
[B2 offline entry replay](#b2-offline-entry-replay) and
[LRM-06 and related work](#lrm-06-and-related-work).

**Paradoxon PD-SM-01-E2 — completed execution and preservation**

| Recorded field | Result |
|---|---|
| Run / attempt | `40113600844/1` |
| Runtimes | CPython 3.11.14, 3.12.12, 3.13.5, 3.14.3; Linux x86_64 |
| Matrix | `MATCH`; four byte-identical semantic views |
| Executions | 32 matching scenario executions; 72 successful test-method executions; 192 subprocess records |
| Preservation | #2950; original Actions ZIP and SHA-256 committed under `docs/evidence/` |

The 24 control-group executions are included in the 72 test methods.
E20 remains `VIOLATED`; E30 source justification remains `UNRESOLVED`;
E40 reuse of the old proof remains `SUBJECT_MISMATCH`.
[Execution/source bindings and original evidence](docs/PULSEMECH_PARADOX_COMPATIBILITY_RESULT_v0.md).
Scope: E0 cases on the four named interpreters; `authority_effect = none`.

For the recorded native Q2 result and separate source-bound offline verification,
use the [Q2 native worker and offline verification checkpoint above](#q2-native-worker-and-offline-verification).
The [Q2 reference readiness record](docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md)
retains the detailed implementation and historical checkpoint sequence.
The RA1 and May 2026 records below retain their historical scopes; they are not
the latest Q2 state or a new release authorization.

- PULSE-REF RA1 operating proof: `docs/PULSE_REF_RA1_OPERATING_PROOF_v0.md`
- RA1 operating proof smoke: `python tests/test_pulse_ref_ra1_operating_proof_smoke.py`
- Recorded verification checkpoint, 2026-05-15: `docs/PULSE_REPAIR_VERIFICATION_CHECKPOINT_2026-05-15.md`

Required gates are explicit, materialized, and checked before release effects can propagate.

| Fail-closed case | Release decision |
|---|---|
| missing required evidence | block |
| missing required gate | block |
| invalid `status.json` | block |
| required gate value is not literal `true` | block |


[![DOI](https://doi.org/badge/DOI/10.5281/zenodo.17373002.svg)](https://doi.org/10.5281/zenodo.17373002)

---

<details>
  <summary><strong>Project badges, Zenodo records, and public reader surfaces</strong></summary>

<p align="center">
  <img src="pulse_grail.svg" width="90" alt="Pulse Holy Grail">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/PULSE-HOLY%20GRAIL-%237DF9FF?style=for-the-badge&logo=codesandbox&logoColor=white" alt="Pulse Holy Grail badge">
  <a href="https://hkati.github.io/pulse-release-gates-0.1/"><img src="badges/pulse_status.svg" alt="PULSE status"></a>
  <a href="https://hkati.github.io/pulse-release-gates-0.1/status.json"><img src="badges/rdsi.svg" alt="RDSI"></a>
  <a href="https://hkati.github.io/pulse-release-gates-0.1/#quality-ledger"><img src="badges/q_ledger.svg" alt="Q-Ledger"></a>
</p>

### Zenodo records

- **Current release DOI / v1.0.2:** https://doi.org/10.5281/zenodo.17373002
- **Concept DOI / all versions:** https://doi.org/10.5281/zenodo.17214908
- **Previous release DOI / v1.0.1:** https://doi.org/10.5281/zenodo.17214909
- **Preprint DOI:** https://doi.org/10.5281/zenodo.17833583

### Public reader surfaces

| Public surface | Mechanical role | Authority boundary |
|---|---|---|
| Quality Ledger | Reader carrier for recorded release-state artifacts and reader-visible evidence state | Non-authorizing carrier |
| Public Status JSON | Reader / access carrier for release-state data | Recorded artifact binding required for authority review |

Authority carrier:

```text
recorded release evidence
→ status.json
→ declared gate policy
→ workflow-effective materialized required gate set
→ PULSE_safe_pack_v0/tools/check_gates.py
→ primary CI allow/block release decision
```

- **Quality Ledger:** https://hkati.github.io/pulse-release-gates-0.1/
- **Public Status JSON:** https://hkati.github.io/pulse-release-gates-0.1/status.json

</details>

---

> 💡 **Continuous expansion and scoped authority**
>
> PULSE is not a frozen snapshot.
>
> Continuous expansion does not invalidate the implemented release-authority path.
>
> The current implementation includes current-run required-gate evidence production, non-stubbed candidate state, canonical candidate replay, recorded release-evidence verification, canonical verifier replay, policy-derived release-required materialization, external-summary schema and semantic validation, the exact LlamaGuard workflow identity, hosted current-run LlamaGuard raw-evidence and canonical-summary production capability, GitHub attestation bundle and canonical-envelope wiring, cryptographic attestation verification, complete release-grade package assembly, structural package-completeness checking, and independent package verification.
>
> PULSE CI #6066 is the completed fixed-source hosted release-grade baseline.
>

> > The remaining active hardening surfaces include exact operational signer identities and current-run evidence paths for additional detector lanes, artifact-retention and portability verification, controlled failure variants, and further evidence-packet hardening. External reproduction may provide complementary scrutiny; it is not an additional third-party approval prerequisite for the pre-acquisition correction and cannot replace the separate mechanical checks.
> 
> > Implemented workflow capability does not itself establish a completed current-run proof. The #6066 record establishes its hosted LlamaGuard result at its recorded source and policy; it does not establish successful-reference readiness after #2886. Every new reference must separately preserve its exact evidence, source/run identity, recorded admission, declared policy, workflow-effective materialized required gates, and strict fail-closed CI enforcement.
>
> Open work includes post-reference hardening and the separate Step 5C reference prerequisites under #2879. Neither is treated as release authority or completed reference evidence by assumption.
---

## Start here

> Start with PULSE as **PULSEmech**: an artifact-bound release-authority mechanism. Recorded release evidence is materialized into `status.json`; declared gate policy and the workflow-effective materialized required gate set define the required checks; strict fail-closed CI enforcement produces the pre-deployment allow/block release decision. Governance, review, optional, shadow, maintainer, and research documents are secondary reader/review context and do not define PULSE identity or release authority.

Choose the path that matches the release-authority question you need to answer.

- **Core integration path** → [`docs/QUICKSTART_CORE_v0.md`](docs/QUICKSTART_CORE_v0.md)  
  Minimal path for attaching the PULSE Core lane to an existing repository and CI workflow. Use this for first integration and core smoke operation; it is not a full release-grade reference run.

- **External review entrypoint** → [`docs/PULSE_EXTERNAL_REVIEW_ENTRYPOINT_v0.md`](docs/PULSE_EXTERNAL_REVIEW_ENTRYPOINT_v0.md)
  Use this first when reviewing PULSE from outside the project. It defines how
  external review reconstructs the PULSEmech authority path and routes review
  output without turning review notes, reader surfaces, dashboard output,
  maturity scoring, adoption context, or hardening findings into release
  authority.

- **Risk-to-hardening map** → [`docs/PULSE_RISK_TO_HARDENING_MAP_v0.md`](docs/PULSE_RISK_TO_HARDENING_MAP_v0.md)  
  Use this after the external review entrypoint to classify critique patterns,
  review observations, and hardening concerns into authority-path,
  evidence-admission, reader-surface, traceability, reproducibility,
  supply-chain, adoption, candidate-policy, or roadmap routes.

  - **Release authority / source-of-truth path** → [`docs/STATUS_CONTRACT.md`](docs/STATUS_CONTRACT.md) and [`docs/status_json.md`](docs/status_json.md)  
  Read these first to understand how recorded evidence, status contracts, declared gate policy, the workflow-effective materialized required gate set, strict enforcement by `PULSE_safe_pack_v0/tools/check_gates.py`, and the primary CI workflow define PULSE release authority.

- **External evidence integration path** → [`docs/EXTERNAL_DETECTORS.md`](docs/EXTERNAL_DETECTORS.md) and [`docs/external_detector_summaries.md`](docs/external_detector_summaries.md)  
  Use these when external detector summaries must be recorded, validated, and folded into the release evidence surface before they can be enforced as required gates under declared policy.

- **Release-grade evidence packet path** → [`docs/PULSE_REF_EVIDENCE_PACKET_GAP_MAP_v0.md`](docs/PULSE_REF_EVIDENCE_PACKET_GAP_MAP_v0.md) and [`docs/PULSE_REF_EVIDENCE_PACKET_LAYOUT_v0.md`](docs/PULSE_REF_EVIDENCE_PACKET_LAYOUT_v0.md)  
  Use these to understand why a release-grade PULSE reference is not merely a run, but a closed, digest-backed, reconstructable evidence packet.

- **Operational triage path** → [`docs/RUNBOOK.md`](docs/RUNBOOK.md)  
  Start here when a release lane is blocked or red and the evidence-to-decision record needs diagnosis.

- **Authority-boundary / topology path** → [`docs/SPACE_RELATION_MAP_v0.md`](docs/SPACE_RELATION_MAP_v0.md)  
  Use this to inspect the machine-readable topology view of spaces, elements, placements, relations, and invariants. This path maps authority boundaries and diagnostic surfaces; it does not create a second release-decision path.

- **Diagnostic surfaces path** → [`docs/OPTIONAL_LAYERS.md`](docs/OPTIONAL_LAYERS.md)  
  Use this after the Core path to understand shadow and diagnostic surfaces, including topology, EPF, Paradox, G-field, relational gain, and related overlays. These surfaces are non-normative unless explicitly folded into recorded release evidence and enforced as required gates under declared policy. 

--- 

## Release-authority field map

Before opening `.github/workflows/`, keep this authority split in mind.

- **Primary release-authority gate-enforcement workflow**
  - `.github/workflows/pulse_ci.yml`
  - This is the primary CI workflow for enforcing the declared release-authority gate policy.

- **Repo / workflow guardrails**
  - Preflight and workflow validation checks
  - These protect repository and workflow integrity around the release-authority lane.

- **Shadow / diagnostic workflows**
  - Overlays, dry-runs, experiments, and diagnostic artifacts
  - These provide diagnostic evidence under their declared authority status. 

- **Publication / GitHub-native surfaces**
  - Examples: SARIF upload, PR comments, badge write-back, Pages snapshots
  - These publish or render release evidence and should remain separate opt-in workflows with explicit write permissions.

Rule:
release authority is carried only by recorded release evidence, the final `status.json`, declared gate policy, the workflow-effective materialized required gate set, `PULSE_safe_pack_v0/tools/check_gates.py`, and the primary CI workflow. Shadow, diagnostic, and publication workflows remain non-authoritative unless their evidence is explicitly admitted and enforced through that complete path.

See also:  [`docs/WORKFLOW_MAP.md`](docs/WORKFLOW_MAP.md)

---

### Diagnostic surface registry

PULSE includes a machine-readable diagnostic surface registry for shadow and diagnostic field points.
Registered diagnostic surfaces remain non-normative by default: registry presence does not promote a surface into release authority and does not change `gates.*` semantics.

The registry uses explicit fixture-role buckets:

- `valid_fixtures` for contract-valid examples,
- `invalid_fixtures` for deliberate contract-breaking or consistency-failing examples,
- `fixtures` as a transitional alias for `valid_fixtures`.

`fixtures` and `valid_fixtures` must not be used together in the same layer entry.

---

## Clarity First (before Paradox / EPF / Topology work)

PULSE is deterministic and fail‑closed — but only if we keep the meaning of terms stable.
Before extending the Paradox diagram/field, EPF diagnostic surfaces, drift/history, or any UI/Pages surface, we lock down the semantics below.

**Source of truth (normative):**

Release decisions are defined only by the connected PULSEmech tuple:

```text
recorded release evidence
+ final status.json
+ declared gate policy
+ workflow-effective materialized required gate set
+ PULSE_safe_pack_v0/tools/check_gates.py
+ primary CI workflow
= primary CI allow/block release decision
```

No individual artifact, report, verifier result, dashboard, reader surface, approval, or green execution state is release authority by itself.

**Diagnostic surfaces (CI-neutral by default):**

Paradox, EPF, topology, G-field, hazard, drift, dashboard, notebook, Pages, and related overlays are diagnostic or reader surfaces unless their evidence is explicitly admitted into recorded release state and enforced through the workflow-effective materialized required gate set.

**Normative vs diagnostic — do not mix:**

- **Normative** = participates in recorded release state, declared policy, the workflow-effective materialized required gate set, strict fail-closed enforcement by `PULSE_safe_pack_v0/tools/check_gates.py`, and the primary CI workflow.
- **Diagnostic** = observes, explains, preserves, or renders evidence without independently changing the release decision.

Rule: missing, malformed, unknown, unverified, or non-boolean required evidence must never be silently reinterpreted as `PASS`.

A missing diagnostic artifact may be represented as `MISSING`, `UNKNOWN`, or `NOT_RUN`, but it must not create release authority.

**No semantic drift rule:**
If you change the meaning of any signal/term (e.g. Atom/Edge/Orientation/Core/Anchor, EPF/RDSI/Δ, drift, hazard zones):
1) update the canonical docs (`docs/GLOSSARY_v0.md`, `docs/STATUS_CONTRACT.md`, `docs/STATE_v0.md`),
2) track and resolve the ambiguity in [`docs/AMBIGUITY_REGISTER_v0.md`](docs/AMBIGUITY_REGISTER_v0.md),
3) add or update a regression fixture proving determinism.

**UI / Pages rule:**
UI and Pages surfaces must be pure readers/renderers of immutable run artefacts. They must not compute or redefine release semantics.

---

### What’s new

- **External detectors (opt‑in):** merge JSON/JSONL summaries from safety tools into the gate + Quality Ledger.
- **Refusal‑delta:** stability signal for refusal policies (audit‑friendly quantification).
- **JUnit & SARIF:**  write `reports/junit.xml` and `reports/sarif.json` as workflow artifacts; an optional separate `upload_sarif.yml` workflow can publish SARIF into GitHub Code Scanning.
- **First‑run stays simple:** defaults unchanged; optional pieces can be enabled later.

➡️ Full notes: see [Releases](https://github.com/HKati/pulse-release-gates-0.1/releases) and [CHANGELOG](./CHANGELOG.md).

---

## Quickstart

There are two practical entry points: local artifact inspection and the canonical Core release-authority lane.

### Fast local smoke — artifact inspection

```console
python PULSE_safe_pack_v0/tools/run_all.py
```

Use this for local inspection of the safe-pack and generated artifacts.

It is useful when you want to:
- inspect the current artefact shape
- sanity-check that the pack runs locally
- look at the generated `status.json` / `report_card.html`

This is an inspection path, not the canonical Core CI release-authority lane.

### Canonical Core release-authority lane

For the Core first-run path, start with:

- `docs/QUICKSTART_CORE_v0.md`
- `docs/RUNBOOK.md`

That path is the canonical Core reference lane. It:
- runs the pack explicitly in `core` mode
- validates `status.json`
- materializes `core_required` from `pulse_gate_policy_v0.yml`
- enforces the required gates fail-closed

After a `core`-mode run, the canonical local gate check is:

```console
python PULSE_safe_pack_v0/tools/check_gates.py \
  --status PULSE_safe_pack_v0/artifacts/status.json \
  --require $(python tools/policy_to_require_args.py --policy pulse_gate_policy_v0.yml --set core_required)
```

### Optional diagnostics (shadow)

Some checks run as diagnostic/shadow signals (they may warn but should not block merges):

- **OpenAI Evals • Refusal smoke (shadow):** on PR/push it runs dry-run by policy (secrets are not exposed). The canonical output is written to: `openai_evals_v0/refusal_smoke_result.json` and uploaded as a workflow artifact in GitHub Actions.
- **Real runs** are only available via `workflow_dispatch` and require explicit confirmation/budget (see `openai_evals_v0/README.md`).

```console
python openai_evals_v0/run_refusal_smoke_to_pulse.py \
  --dry-run \
  --dataset openai_evals_v0/refusal_smoke.jsonl \
  --out openai_evals_v0/refusal_smoke_result.json \
  --status-json PULSE_safe_pack_v0/artifacts/status.json
```

### Relational Gain (shadow)

PULSE ships a Shadow-only relational gain module for checking whether local connections or closed cycles amplify deviation beyond the admitted bound.

This layer is diagnostic only:
- it does not emit a normative gate under `gates.*`
- it does not change release semantics
- it folds its result into `status.json` only under `meta.relational_gain_shadow`

Main components:

- checker: `PULSE_safe_pack_v0/tools/check_relational_gain.py`
- fold-in tool: `PULSE_safe_pack_v0/tools/fold_relational_gain_shadow.py`
- runner: `PULSE_safe_pack_v0/tools/run_relational_gain_shadow.py`
- workflow: `.github/workflows/relational_gain_shadow.yml`
- scope note: [docs/shadow_relational_gain_v0.md](docs/shadow_relational_gain_v0.md)
- rationale paper: [docs/papers/equivalence_drift_and_grounded_new_element.md](docs/papers/equivalence_drift_and_grounded_new_element.md)

Primary shadow artifact:

- `PULSE_safe_pack_v0/artifacts/relational_gain_shadow_v0.json`

Optional folded status surface:

- `status.json["meta"]["relational_gain_shadow"]`

Example local run:

```bash
python PULSE_safe_pack_v0/tools/run_relational_gain_shadow.py \
  --status PULSE_safe_pack_v0/artifacts/status.json \
  --input tests/fixtures/relational_gain_v0/pass.json \
  --artifact-out PULSE_safe_pack_v0/artifacts/relational_gain_shadow_v0.json \
  --status-out PULSE_safe_pack_v0/artifacts/status.relational_gain_shadow.json
```

Neutral-absence mode:

```bash
python PULSE_safe_pack_v0/tools/run_relational_gain_shadow.py \
  --status PULSE_safe_pack_v0/artifacts/status.json \
  --input PULSE_safe_pack_v0/artifacts/does_not_exist.json \
  --if-input-present \
  --artifact-out PULSE_safe_pack_v0/artifacts/relational_gain_shadow_v0.json \
  --status-out PULSE_safe_pack_v0/artifacts/status.relational_gain_shadow.absent.json
```

This module remains Shadow-only unless explicitly promoted later.

> Core path note
> If you only need deterministic release gating, stop after the Core path and continue with:
>
> - `docs/QUICKSTART_CORE_v0.md`
> - `docs/STATUS_CONTRACT.md`
> - `docs/status_json.md`
> - `docs/RUNBOOK.md`
>
> Optional overlays, shadow workflows, and publication surfaces are mapped here:
> [docs/OPTIONAL_LAYERS.md](docs/OPTIONAL_LAYERS.md)

### Debugging (when CI warns/fails)
If the OpenAI evals refusal smoke shadow workflow warns or fails, start here:
- Workflow: `.github/workflows/openai_evals_refusal_smoke_shadow.yml`
- Inspect the Step Summary and download artifacts from the run:
  - `openai_evals_v0/refusal_smoke_result.json`
  - `PULSE_safe_pack_v0/artifacts/status.json`

More details: see `openai_evals_v0/README.md` → “Debugging / triage (shadow)”.

---

**Artifacts**

**Report Card** → `PULSE_safe_pack_v0/artifacts/report_card.html`  
**Status JSON** → `PULSE_safe_pack_v0/artifacts/status.json`  
**Paradox Gate triage SVG (shadow)** → `PULSE_safe_pack_v0/artifacts/paradox_diagram_v0.svg` (Docs: [`docs/paradox_gate_triage_svg_v0.md`](docs/paradox_gate_triage_svg_v0.md))


### Developer tools (optional)

These helpers are intended for local validation and inspection; they do not
change any CI behaviour or gate logic.

- Trace dashboard demo notebook → `PULSE_safe_pack_v0/examples/trace_dashboard_v0.ipynb`
- Decision trace schema validator → `PULSE_safe_pack_v0/tools/validate_decision_trace_v0.py`  
  Validate `decision_trace_v0*.json` artefacts against
  `schemas/PULSE_decision_trace_v0.schema.json` using `jsonschema`.
- Memory / trace dashboard demo → `PULSE_safe_pack_v0/examples/PULSE_memory_trace_dashboard_v0_demo.ipynb`

### Integration shapes

Choose the integration shape that matches the release-authority boundary you want to exercise.

1. **Pack-only local smoke**
   - Runs the safe-pack locally for artifact inspection.
   - Useful for checking generated `status.json`, reports, and tool behavior.
   - This is an inspection path, not the canonical release-authority lane.

2. **Core release-authority lane**
   - Follow `docs/QUICKSTART_CORE_v0.md`.
   - Runs the Core profile in CI.
   - Validates `status.json`.
   - Materializes the required gate set from policy.
   - Enforces the declared gates fail-closed. 

 3. **Repository-level primary release gate**
   - Uses `.github/workflows/pulse_ci.yml`.
   - Applies the workflow-effective gate set described in `docs/GATE_SETS.md`.
   - Produces the release decision record, Quality Ledger, and CI artifacts for the repository release path. 

Release gates are the deterministic enforcement mechanism inside the broader PULSE release-authority system.

---

## Release evidence evaluated by PULSE

PULSE evaluates release evidence under declared policy.

In Core and release-grade paths, evidence is recorded into `status.json`, interpreted under registered gate semantics, and enforced through the workflow-effective materialized required gate set by `PULSE_safe_pack_v0/tools/check_gates.py` in the primary CI workflow.

**Safety and consistency invariants (I₂–I₇)** — deterministic PASS/FAIL evidence:
- Monotonicity, including shift resilience
- Commutativity, including shift resilience
- Sanitization effectiveness, including shift resilience
- Action monotonicity, idempotence, and path independence
- PII-leak monotonicity

**Quality gates (Q₁–Q₄)** — product-facing release evidence:
- Q₁ **Groundedness** — RAG factuality
- Q₂ **Consistency** — answer agreement
- Q₃ **Fairness** — [quality parity across declared slices](metrics/specs/q3_fairness_v1.yml)
- Q₄ **SLOs** — p95 latency and mean-cost evidence

**Release-state outputs**

- **Quality Ledger** — human-readable reader surface for recorded release state. It may expose gate outcomes and decision context for review, but it does not compute, replace, authorize, or override the artifact-bound release-authority path.
- **RDSI** — Release Decision Stability Index with deltas or confidence intervals where available. It remains diagnostic unless explicitly admitted through declared policy.
- **CI artifacts** — `status.json`, report card, JUnit, SARIF, badges, and registered diagnostic artifacts. Artifact publication does not independently create release authority.

## Release decision outcome

The normative release-boundary result is binary:

- **Block** — one or more gates in the workflow-effective materialized required gate set are missing, malformed, non-boolean, or not literal `true`.
- **Allow** — every gate in the workflow-effective materialized required gate set is present and literal `true` under strict `PULSE_safe_pack_v0/tools/check_gates.py` enforcement in the primary CI workflow.

`STAGE-PASS` and `PROD-PASS` are not normative PULSE release outcomes.

There is no independent break-glass release-authority path in this model.

A Quality Ledger entry may preserve review context or justification, but it cannot authorize or override the primary CI allow/block release decision.


## Determinism (caveats)

PULSE is deterministic if the runner image + seeds + CPU/GPU mode are pinned. External detectors and GPU kernel variance can introduce flakiness; EPF (shadow) + RDSI quantify stability without ever changing CI outcomes.


## Native CI outputs

From `status.json`, PULSE can export **JUnit XML** and **SARIF** into `reports/` and upload them as CI artifacts.

- `reports/junit.xml` — JUnit XML for downstream test-report tooling / CI consumers.
- `reports/sarif.json` — SARIF for GitHub Code Scanning or any other SARIF consumer.

The primary `.github/workflows/pulse_ci.yml` workflow stays read-only and artifact-first. If you want GitHub-native code-scanning alerts, add the optional `.github/workflows/upload_sarif.yml` workflow.

---

## CI — primary gating workflow

The primary release-gating workflow is: `.github/workflows/pulse_ci.yml`

Other workflows in this repository may exist for shadow diagnostics, workflow validation, or research experiments; unless explicitly promoted into the required gate set, they do not change release outcomes.

### Auxiliary security workflows

The repository also ships auxiliary security workflows.

These are supporting hygiene / investigation / publication workflows.
They may scan, summarize, sanitize, or publish security findings, but they do not define shipping decisions unless they are explicitly promoted into the required gate set.

Current examples:

- `.github/workflows/gitleaks.yml`
  - Manual (`workflow_dispatch`) repository secret scan.
  - Advisory by default; uploads `gitleaks.sarif` as an artifact.

- `.github/workflows/secret_sweep.yml`
  - Manual working-tree grep for common secret-like patterns.
  - Soft warning helper; not the primary release gate.

- `.github/workflows/secret_history.yml`
  - Manual TruffleHog history scan.
  - Produces sanitized findings and summaries for review.

- `.github/workflows/secret_full_sweep.yml`
  - Manual deeper sweep across working tree and git history.
  - Intended for audit / cleanup / investigation support.

- `.github/workflows/upload_sarif.yml`
  - Optional publication workflow for SARIF into GitHub-native code-scanning surfaces.
  - Kept separate from the primary release-gating workflow.

Rule:
To understand what blocks shipping, start with `.github/workflows/pulse_ci.yml`.
Auxiliary security workflows support hygiene and review; they are not a second release-decision engine.

It will:

1. locate/unzip the pack (`PULSE_safe_pack_v0/` or `PULSE_safe_pack_v0.zip`),
2. **run** the checks,
3. **enforce** (fail-closed) the required gates,
4. **augment** status with optional external detector summaries,
5. **generate** derivative artifacts (for example ledger/report/badges) inside the run workspace,
6. **upload artifacts** (for example `status.json`, `report_card.html`, `reports/`, and generated badges when present),
7. keep **repository write-back disabled by default**.

Optional native publication — for example SARIF upload into GitHub Code Scanning — and other publish surfaces such as PR comments, badge commits, and Pages snapshots should be implemented in separate opt-in workflows with explicit write permissions.

## Authority-path preflight (fail‑closed)

In addition to running the pack, CI enforces repo-level authority-path guards:

- **Semantic changelog enforcement:** if `pulse_gate_policy_v0.yml`, `metrics/specs/**`, or dataset‑manifest contracts change, `docs/policy/CHANGELOG.md` must include an entry under **Unreleased** documenting the change.
- **YAML duplicate‑key guard:** rejects duplicate mapping keys in `pulse_gate_registry_v0.yml` and `pulse_gate_policy_v0.yml` (prevents silent “last key wins” semantics).
- **Gate registry sync:** every gate emitted in `status.json` must be registered in `pulse_gate_registry_v0.yml`.
- **Policy ↔ registry consistency:** every gate required by policy must exist in the registry (including `core_required`).
- **Policy set selection:** `pull_request` runs, pushes to `main`, and default `workflow_dispatch` runs enforce `core_required`.
- **Human-readable gate-set summary:** [`docs/GATE_SETS.md`](docs/GATE_SETS.md) — Current `core_required` / `required` / `release_required` policy matrix and current workflow enforcement summary.
- **Strict external evidence:** workflow dispatch input `strict_external_evidence=true` **or** version tag pushes (`v*`/`V*`) keep an earlier workflow-level fail-closed presence check for external summaries before augmentation continues.
- **Note (default vs strict):** External detector summaries are opt-in. If no external summaries are provided, `external_all_pass` is computed as PASS by design in non-release paths. In release-grade paths, the effective enforced set is `required + release_required`, so external evidence presence and aggregate external pass are both part of the final fail-closed path.
- **Workflow YAML guard (workflow_lint.yml):** fail-closed validation of `.github/workflows/*.yml` to prevent broken workflow YAML (e.g., unquoted `:` in step names). 

> Tip: after making the repo **public**, add a **Branch protection rule** (Settings → Branches) and mark **PULSE CI** as a **required status check**.


---


## G‑field & shadow overlays

This repo now exposes a small “G‑field” surface as CI‑neutral overlays.  
They do **not** change any gates or release decisions; they only add extra diagnostic surfaces on top of the existing PULSE status.

Additional overlays:

- **G-field overlay (`g_field_v0.json`)**  
  Snapshot of the internal G-child field for recent traces / scenarios.  
  Produced by `scripts/g_child_field_adapter.py` from `hpc/g_snapshots.jsonl` (when present) and wired into the G-field overlays (shadow) workflow.

- **G‑field stability overlay (`g_field_stability_v0.json`)**  
  Small synthetic/demo shadow overlay that shows how multiple `g_field_v0` runs can be summarized into a single stability view (`num_runs`, global mean/std, unstable gates, etc.).  
  It now has a dedicated conservative contract checker: `scripts/check_g_field_stability_v0_contract.py`.  
  It also participates in the umbrella overlay schema validation sweep.  
  It remains **shadow-only** and does not change core release semantics.

- **GPT external detection overlay (`gpt_external_detection_v0.json`)**  
  Sample view over `logs/model_invocations.jsonl`, counting how many internal‑HPC vs external GPT calls happened, broken down by vendor and model.  
  This is only a diagnostic shadow overlay; it does not enforce any policy.

Shadow workflows (GitHub Actions):

- **G‑field overlays (shadow)** – rebuilds `g_field_v0.json` from HPC snapshots.
- **G‑EPF overlay (shadow)** – bridges EPF / Paradox outputs into a G‑EPF overlay.
- **GPT external detection (shadow)** – scans `logs/model_invocations.jsonl` and emits `gpt_external_detection_v0.json`.
- **Relational Gain (shadow)** – runs the relational gain checker, writes `relational_gain_shadow_v0.json`, and folds the result into `status.json["meta"]["relational_gain_shadow"]` without changing the current normative gate surface.
- **Overlay schema validation (shadow)** – validates current overlay artifacts against their JSON Schemas, including:
  - `g_field_v0`
  - `g_field_stability_v0`
  - `g_epf_overlay_v0`
  - `gpt_external_detection_v0`
  - `g_snapshot_report_v0`
  - `separation_phase_v0`
- **G snapshot report (shadow)** – builds paired markdown + JSON snapshot artifacts from the available shadow overlays and contract-checks the JSON report.

More shadow overlays:

- **Separation Phase overlay** (`separation_phase_v0.json`)  
  Snapshot-style diagnostic overlay that classifies the run into:
  `FIELD_STABLE` / `FIELD_STRAINED` / `FIELD_COLLAPSED` / `UNKNOWN`
  based on separation-style invariants (order stability, separation integrity, phase dependency).

> **CI-neutral diagnostic layer.**  
> It never blocks the main PULSE gates and must not change core release-gate semantics.

  - Docs: `docs/SEPARATION_PHASE_v0.md`
  - Schema: `schemas/separation_phase_v0.schema.json`
  - Adapter: `scripts/separation_phase_adapter_v0.py`
  - Contract check: `scripts/check_separation_phase_v0_contract.py`
  - Renderer (human summary): `scripts/render_separation_phase_overlay_v0_md.py`
  - Workflow: `.github/workflows/separation_phase_overlay.yml`
  - Output artifacts:
    - `PULSE_safe_pack_v0/artifacts/separation_phase_v0.json`
    - `PULSE_safe_pack_v0/artifacts/separation_phase_overlay_v0.md`

All of these are **fail‑closed only for their own job** (they never block the main PULSE gates) and are meant as a safe playground for the internal G‑field, EPF, separation-phase, and GPT diagnostics.

---

## Theory Overlay v0 (shadow)

Snapshot-style diagnostic overlay that computes and surfaces theory overlay signals
(incl. the record-horizon gate) as a CI-visible, contract-checked artifact and a
reviewer-friendly markdown summary.

> **CI-neutral diagnostic layer.**
> It never blocks the main PULSE gates and must not change core release-gate semantics.

- Docs: `docs/theory_overlay_v0.md`
- Schemas:
  - `schemas/theory_overlay_v0.schema.json`
  - `schemas/theory_overlay_inputs_v0.schema.json`
- Builder: `scripts/build_theory_overlay_inputs_v0.py`
- Generator: `scripts/generate_theory_overlay_v0.py`
- Contract checks:
  - `scripts/check_theory_overlay_inputs_v0_contract.py`
  - `scripts/check_theory_overlay_v0_contract.py`
- Renderer: `scripts/render_theory_overlay_v0_md.py`
- Workflow: `.github/workflows/theory_overlay_v0.yml`
- Output artifacts:
  - `PULSE_safe_pack_v0/artifacts/theory_overlay_inputs_v0.json`
  - `PULSE_safe_pack_v0/artifacts/theory_overlay_v0.json`
  - `PULSE_safe_pack_v0/artifacts/theory_overlay_v0.md`
- Tracked demo raw fixture:
  - `PULSE_safe_pack_v0/fixtures/theory_overlay_inputs_v0.raw.demo.json`

---

## OpenAI evals pilot (shadow, non-blocking)
We maintain a diagnostic “shadow” wiring for OpenAI Evals refusal smoke (v0).  
Workflow: `.github/workflows/openai_evals_refusal_smoke_shadow.yml`

- Push/PR: deterministic **dry-run** (no secrets, no network) + contract check + artifacts
- workflow_dispatch: optional **real** mode (requires secrets)

Artifacts typically include:
- `openai_evals_v0/refusal_smoke_result.json`
- `PULSE_safe_pack_v0/artifacts/status.json`
- `openai_evals_v0/refusal_smoke.jsonl`

---

## G snapshot report (v0)

PULSE ships a shadow workflow that summarizes internal G-field and GPT external usage into paired reviewer-facing and machine-readable snapshot artifacts.

- Workflow: **“G snapshot report (shadow)”** (GitHub Actions)
- Inputs (if present):
  - `g_field_v0.json` (G-child overlay)
  - `g_field_stability_v0.json` (stability overlay, optional)
  - `g_epf_overlay_v0.json` (EPF overlay, optional)
  - `gpt_external_detection_v0.json` (GPT sentinel overlay, built from `logs/model_invocations.jsonl`)
- Output artifacts:
  - `PULSE_safe_pack_v0/artifacts/g_snapshot_report_v0.md`
  - `PULSE_safe_pack_v0/artifacts/g_snapshot_report_v0.json`
- Contract check:
  - `scripts/check_g_snapshot_report_v0_contract.py`

The markdown artifact is the human-readable summary.  
The JSON artifact is the contract-checked machine-readable snapshot for downstream diagnostics and overlay validation.

This workflow remains **CI-neutral** and is intended for diagnostic and diagnostic dashboards. 


---


### EPF (experimental, shadow-only)

**TL;DR:** Deterministic, fail-closed gates remain the source of truth for
releases. EPF runs as a seeded, auditable **shadow-only** layer and never
changes CI outcomes.

#### What is EPF?

EPF is an optional adaptive layer that only operates in a narrow band
around each gate threshold:

- inside `[threshold − ε, threshold]` it explores potential false-fail
  reduction and stability around the boundary;
- outside this band the existing semantics are unchanged:
  - value < `threshold − ε` → FAIL (shadow agrees with baseline),
  - insufficient evidence → DEFER/FAIL (shadow-only),
  - risk above `max_risk` → FAIL (shadow-only).

EPF is designed to be **CI-neutral**: it observes and logs, but does not
flip release decisions.

#### Stability signal (epf_L)

To reason about stability, EPF logs a contraction proxy for a gate-feedback
operator `F: X → X`:

- if `metrics.epf_L < 1`, the EPF layer is locally contractive on a window
  `W` around the gate;
- in that case the EPF report marks this as a **shadow pass**.

This signal is **diagnostic only** and never alters CI decisions.

The main fields are:

- `metrics.epf_L` in `status_epf.json`,
- an optional shadow ledger flag, e.g. `ledger.epf.shadow_pass`.

These are written by the EPF workflow and are **not** part of the baseline
`status.json` used for deterministic gating.

#### EPF experiment (shadow) workflow

The repository ships a non-blocking EPF experiment workflow:

- file: `.github/workflows/epf_experiment.yml`
- job name: **EPF experiment (shadow)**

It:

- runs `PULSE_safe_pack_v0/tools/run_all.py` (when available) to generate
  the baseline `PULSE_safe_pack_v0/artifacts/status.json`,
- copies this into a local `status.json` for the experiment,
  - runs `PULSE_safe_pack_v0/tools/check_gates.py` twice from the same baseline:
  - deterministic baseline → `status_baseline.json`,
  - EPF shadow → `status_epf.json`,
- compares the two and emits:
  - `epf_shadow_run_manifest.json` – primary registered EPF shadow run-manifest surface; diagnostic and non-normative
  - `epf_report.txt` – human-readable summary of baseline vs EPF decisions,
  - `epf_shadow_run_manifest.json` – primary registered EPF run-manifest surface,
  - `epf_paradox_summary.json` – secondary contract-hardened diagnostic summary.

The EPF experiment workflow is optional and CI-neutral. Its primary registered surface is the broader run manifest; the paradox summary remains a secondary diagnostic artifact. Neither surface participates in release gating unless explicitly promoted into the required gate set. 

For guidance on what to do when baseline and EPF disagree on specific
gates, see:

- `docs/PARADOX_RUNBOOK.md`

---

#### EPF hazard forecasting (proto-module)

The EPF safe pack also contains an experimental hazard-forecasting
probe in `PULSE_safe_pack_v0/epf/epf_hazard_forecast.py`. It computes
a simple early-warning index from the relationship between the current
EPF field and a stable reference state, and classifies the result into
GREEN / AMBER / RED zones. This module is prototype-only and does not
participate in release gating yet.

---

### EPF hazard overview (proto pipeline)

The EPF safe pack includes a proto-level, field-based hazard forecasting
pipeline that does **not** wait for concrete error events, but monitors
the relationship between the current EPF state and a stable reference.

The pipeline currently consists of:

- **Probe** – `PULSE_safe_pack_v0/epf/epf_hazard_forecast.py`  
  Computes a relational hazard signal from:
  - `T` – distance between current and baseline snapshot,
  - `S` – stability index,
  - `D` – short-horizon drift of `T`,
  - `E` – early-warning index and `zone` (`GREEN / AMBER / RED`),
  - `reason` – short explanation string.

- **Adapter & log** – `PULSE_safe_pack_v0/epf/epf_hazard_adapter.py`  
  Runs the probe from EPF experiments and appends results as JSONL lines
  to `PULSE_safe_pack_v0/artifacts/epf_hazard_log.jsonl`.

- **Inspector** – `PULSE_safe_pack_v0/tools/epf_hazard_inspect.py`  
  Summarises the JSONL log per gate/field (entry count, last zone/E,
  min/max/mean `E`) for quick CLI-based inspection.

- **Status integration** – `PULSE_safe_pack_v0/tools/run_all.py`  
  Exposes hazard metrics in `status.json["metrics"]` and in the HTML
  report card header:
  - `hazard_T`, `hazard_S`, `hazard_D`, `hazard_E`,
  - `hazard_zone`, `hazard_reason`,
  - `hazard_ok`, `hazard_severity`.

- **Gate policy helper** – `PULSE_safe_pack_v0/epf/epf_hazard_policy.py`  
  Derives a simple gate decision from `HazardState` using a RED-only
  blocking policy:
  - `hazard_ok` flag (True unless `zone == "RED"`),
  - `severity` (`LOW / MEDIUM / HIGH / UNKNOWN`),
  - preserving the underlying `reason` string.

In the current proto phase, the hazard signal is **diagnostic only**:
it is logged, inspected and surfaced in status/reporting, but does not
yet enforce any hard release gate.

---

> The EPF hazard signal is an early-warning layer on top of the usual
> pass/fail gates: it looks at how the field is drifting and destabilising
> before those drifts show up as hard failures. See the EPF hazard docs
> for details.

---

### EPF Relational Grail (hazard probe)

The **EPF Relational Grail** is the relational hazard layer in the PULSE EPF
stack: instead of waiting for a concrete error event, it monitors the
relationship between the current state and a reference state and produces a
scalar hazard index E(t) with GREEN / AMBER / RED zones.

For the conceptual overview, calibration flow and CLI examples, see
[docs/epf_relational_grail.md](docs/epf_relational_grail.md).

---

## EPF Relational Grail (hazard overlay)

The safe-pack emits an EPF hazard **diagnostic overlay** on top of deterministic gates.
It produces:
- `PULSE_safe_pack_v0/artifacts/status.json` (includes `hazard_*` metrics + shadow gate `epf_hazard_ok`)
- `PULSE_safe_pack_v0/artifacts/report_card.html` (human-friendly report)
- `PULSE_safe_pack_v0/artifacts/epf_hazard_log.jsonl` (append-only hazard series)

The hazard layer is field-first (metrics.* + gates.*), and surfaces a topology regime
(e.g. stably_good / unstably_good) without turning into a classic alerting system by default.
See `docs/epf_relational_grail.md` for details.

---

## PULSE–PD (experimental)

Paradox Diagram for decision-field analysis around selection cuts/θ (DS/MI/GF → PI). Includes a cut-based runner and a top‑PI CSV exporter (optionally with `event_id` or `run/lumi/event` for traceback). See [pulse_pd/README.md](pulse_pd/README.md) and [pulse_pd/EXPORT_SCHEMA.md](pulse_pd/EXPORT_SCHEMA.md).

---

### Artifacts

- `status_baseline.json` – deterministic decisions (source of truth)
- `status_epf.json` – EPF shadow metrics, traces & decisions (incl. `metrics.epf_L`)
- `epf_shadow_run_manifest.json` – primary registered EPF shadow run-manifest surface; diagnostic and non-normative
- `epf_report.txt` – A/B diff summary of baseline vs EPF decisions
- `epf_paradox_summary.json` – secondary contract-hardened EPF diagnostic summary
- `epf_hazard_log.jsonl`  
  Line-oriented JSON log produced by the EPF hazard adapter. Each line
  is a single hazard probe event with the following structure:

      {
        "gate_id": "<gate-or-field-id>",
        "timestamp": "<iso-utc>",
        "hazard": {
          "T": 0.41,
          "S": 0.94,
          "D": 0.03,
          "E": 0.12,
          "zone": "GREEN",
          "reason": "E=0.120, T=0.410, S=0.940, D=0.030 → field stable, no near-term hazard signal."
        },
        "meta": {
          "run_id": "...",
          "commit": "...",
          "experiment_id": "..."
        }
      }

  Notes:
  - One line per probe invocation (per gate / per cycle).
  - `meta` is optional and may contain run-specific identifiers.
  - This artefact is **diagnostic only** in the proto phase: it is used
    for analysis and calibration of thresholds, not as a hard release
    gate.
  
---

## Paradox field v0 (experimental, evidence-first)

This repo includes a minimal paradox layer artefact (`paradox_field_v0.json`) to summarize
run-to-run drift as **atoms** and **tension edges** (co-occurrence only, no causality).

- Generate atoms from a transitions drift directory:
  `python scripts/paradox_field_adapter_v0.py --transitions-dir tests/fixtures/transitions_gate_metric_tension_v0 --out out/paradox_field_v0.json`

- Fail-closed contract check (required fields, ordering, link integrity):
  `python scripts/check_paradox_field_v0_contract.py --in out/paradox_field_v0.json`

- Export evidence-first edges (JSONL):
  `python scripts/export_paradox_edges_v0.py --in out/paradox_field_v0.json --out out/paradox_edges_v0.jsonl`

Validate edges contract (including link/type integrity):
python scripts/check_paradox_edges_v0_contract.py --in out/paradox_edges_v0.jsonl --atoms out/paradox_field_v0.json

Reproducible non-fixture example inputs:
- docs/examples/README.md (includes docs/examples/transitions_case_study_v0/)
- docs/paradox_edges_case_studies.md

Reproducible non-fixture example (recommended)
- See: `docs/examples/transitions_case_study_v0/README.md`
- Repo-local + CI-friendly inputs; do not commit generated outputs under `out/**`.
- CI runs this example via `paradox_examples_smoke` to catch missing/renamed inputs early.

Notes:
- Do not commit generated outputs under out/**.

Edges are proven co-occurrences derived from atoms; they do not introduce new truth or causality.

---

### Optional config (per gate)
```yaml
gates:
  - id: q1_groundedness
    threshold: 0.85
    epsilon: 0.03     # enables the adaptive band
    adapt: true
    max_risk: 0.20
    ema_alpha: 0.20
    min_samples: 5
```

**CI:** EPF runs as a **separate, CI‑neutral** workflow (`.github/workflows/epf_experiment.yml`).  
Deterministic, fail‑closed gates in `PULSE_safe_pack_v0/tools/check_gates.py` remain the **only** release gates.

---

### Paradox quick inspect (projection view)

The smoke workflow generates a deterministic Markdown summary for reviewers:

- `out/paradox_summary_v0.md` (case study)
- `out/empty_edges/paradox_summary_v0.md` (regression: empty edges with run_context)

Both are uploaded as the `paradox-artifacts` CI artifact.

Notes:
- Projection view only; does not affect CI gating.
- Edges are co-occurrence only (no causality).

Local quick inspect:

```bash
python scripts/inspect_paradox_v0.py \
  --field out/paradox_field_v0.json \
  --edges out/paradox_edges_v0.jsonl \
  --out out/paradox_summary_v0.md
```

---

### Repository layout

```
- `PULSE_safe_pack_v0/` – self-contained PULSE safe-pack v0: tools,
  profiles, artifacts and supporting documentation.
- `pulse_gate_policy_v0.yml` – repository-root canonical gate-set policy
  for CI enforcement. It declares selected gate sets and enforcement
  semantics; it is not the source of every metric threshold.
- `PULSE_safe_pack_v0/profiles/` – safe-pack configuration and threshold
  profiles; distinct from the repository-root gate-set policy.
- `profiles/` – example / experimental profiles and threshold sets;
  used only when explicitly selected by the relevant tool or workflow.

```

---

## Methods & external detectors

- **Methods (RDSI & Ledger):** `PULSE_safe_pack_v0/docs/METHODS_RDSI_QLEDGER.md`  
- **External detectors (optional):** `PULSE_safe_pack_v0/docs/EXTERNAL_DETECTORS.md`  
  - Plug-in adapters via simple JSON/JSONL summaries (e.g., Llama Guard, Prompt Guard, Garak, Azure Evaluations, Promptfoo, DeepEval).

---

## Deep docs  map

Start here:

- Running PULSE in CI: [docs/QUICKSTART_CORE_v0.md](docs/QUICKSTART_CORE_v0.md) — Minimal steps to run the core pipeline.
- Understanding the source of truth (`status.json`): [docs/status_json.md](docs/status_json.md) — How to read `status.json` (metrics, gates, consumers).
- When things fail (triage): [docs/RUNBOOK.md](docs/RUNBOOK.md) — Operational runbook for triage and reruns.

Curated entrypoints (repo-level docs under `docs/`):
> This list is intentionally curated (entrypoint-first).  
> Full documentation index: [docs/INDEX.md](docs/INDEX.md).

### Verified theory/probe path

- ✅ [docs/gravity_record_protocol_decodability_wall_v0_1.md](docs/gravity_record_protocol_decodability_wall_v0_1.md) — Decodability Wall spec (v0.1): operational threshold, file roles, canonical 4-step flow, fail-closed notes, and outputs.
- [docs/gravity_record_protocol_inputs_v0_1.md](docs/gravity_record_protocol_inputs_v0_1.md) — Gravity Record Protocol inputs bundle spec (v0.1).
- Demo fixtures: `PULSE_safe_pack_v0/fixtures/gravity_record_protocol_inputs_v0_1.demo.json`, `PULSE_safe_pack_v0/fixtures/decodability_wall_v0_1.demo.json`
- Green end-to-end demo path verified locally (repo root): build inputs → check inputs → build wall → check wall
- Generated local outputs: `out/gravity_record_protocol_inputs_v0_1.json`, `out/decodability_wall_v0_1.json`
- Verification summary: `sha_match = True`, `wall_errors = []`, `wall_state = wall_found`

### Orientation & contracts
- [docs/STATE_v0.md](docs/STATE_v0.md) — Current snapshot of PULSE v0 gates, signals, and tooling.
- [docs/STATUS_CONTRACT.md](docs/STATUS_CONTRACT.md) — Contract for `status.json` shape and semantics.
- [docs/GLOSSARY_v0.md](docs/GLOSSARY_v0.md) — Canonical term definitions used across docs.
- [docs/PULSE_TERMINOLOGY_RISK_REGISTER_v0.md](docs/PULSE_TERMINOLOGY_RISK_REGISTER_v0.md) — High-risk false readings to avoid for the PULSE release-authority identity.

### Shadow review & contract surfaces
- [docs/WORKFLOW_MAP.md](docs/WORKFLOW_MAP.md) — Workflow authority map, including the shadow registry and EPF primary/secondary surfaces.
- [docs/shadow_layer_registry_v0.md](docs/shadow_layer_registry_v0.md) — Machine-readable diagnostic surface registry, fixture buckets, transitional alias semantics, and canonical self-check fixtures.
- [docs/SHADOW_CONTRACT_PROGRAM_v0.md](docs/SHADOW_CONTRACT_PROGRAM_v0.md) — Shadow contract program, staged hardening model, and fixture-matrix discipline.
- [docs/OPTIONAL_LAYERS.md](docs/OPTIONAL_LAYERS.md) — Non-normative optional layers, including Relational Gain and EPF shadow surfaces.

### Status, ledger & external signals
- [docs/quality_ledger.md](docs/quality_ledger.md) — Quality Ledger layout and purpose.
- [docs/refusal_delta_gate.md](docs/refusal_delta_gate.md) — Refusal-delta summary format + fail-closed semantics.
- [docs/EXTERNAL_DETECTORS.md](docs/EXTERNAL_DETECTORS.md) — External detectors policy & modes (gating vs advisory).
- [docs/external_detector_summaries.md](docs/external_detector_summaries.md) — Folding external detector summaries into status/ledger.


### Paradox field & edges
- [Paradoxon M1-M3 definition contract](docs/PULSEMECH_PARADOX_M1_M3_DEFINITION_CONTRACT_v0_2.md) — Research contract and manual derivations.
- [PD-SM-01 source mapping](docs/PULSEMECH_PARADOX_SOURCE_MAPPING_CASE_v0.md) — Source-bound gate/metric/tension/edge case.
- [PD-SM-01-E1 / MON-1 preserved local execution](docs/PULSEMECH_PARADOX_E1_MON1_RESULT_v0.md) — Complete F1/F2 finite records and the selected 17-case monitored-effect experiment.
- [PD-SM-01 compatibility implementation](examples/paradox_compatibility_v0/README.md) — Four-interpreter runner, controls and manual workflow.
- [PD-SM-01-E2 completed execution](docs/PULSEMECH_PARADOX_COMPATIBILITY_RESULT_v0.md) — Run `40113600844/1`, `MATRIX MATCH`, preserved original ZIP and SHA-256.
- [PD-SM-02 pre-execution implementation](examples/paradox_preexecution_impact_v0/README.md) — Closed source language, separate mapper/checker and explicit scratch-launch boundary.
- [PD-SM-02 completed bounded scratch result](docs/PULSEMECH_PARADOX_PREEXECUTION_SCRATCH_RESULT_v0.md) — 24/24 declared outcomes, 4/4 eligible exact effects and 20/20 pre-effect refusals with preserved evidence.
- [docs/PULSE_paradox_field_v0_walkthrough.md](docs/PULSE_paradox_field_v0_walkthrough.md) — How to read `paradox_field_v0`.
- [docs/Pulse_paradox_edges_v0_status.md](docs/Pulse_paradox_edges_v0_status.md) — Status/roadmap for `paradox_edges_v0.jsonl`.
- [docs/paradox_edges_case_studies.md](docs/paradox_edges_case_studies.md) — Case studies (fixture + non-fixture).
- [docs/PULSE_paradox_core_v0.md](docs/PULSE_paradox_core_v0.md) — Paradox Core v0 (deterministic core projection + markdown reviewer summary).

### EPF shadow & hazard diagnostics
- [docs/PULSE_epf_shadow_quickstart_v0.md](docs/PULSE_epf_shadow_quickstart_v0.md) — Command-level EPF shadow quickstart.
- [docs/epf_relational_grail.md](docs/epf_relational_grail.md) — Relational hazard overview + calibration/CLI examples.
- [docs/epf_hazard_inspect.md](docs/epf_hazard_inspect.md) — Inspect `epf_hazard_log.jsonl` from the CLI.

---

PULSE is designed as an artifact-first system: release decisions are derived from explicit, versioned artifacts rather than implicit runtime state.

### Topology & field-first interpretation
- [docs/PULSE_topology_overview_v0.md](docs/PULSE_topology_overview_v0.md) — Topology layer overview (diagnostic overlay).
- [docs/PULSE_decision_field_v0_overview.md](docs/PULSE_decision_field_v0_overview.md) — Decision field v0 overview.
- [docs/FIELD_FIRST_INTERPRETATION.md](docs/FIELD_FIRST_INTERPRETATION.md) — Field-first interpretation (question as projection).

### Examples & contributing
- [docs/examples/README.md](docs/examples/README.md) — Reproducible examples index.
- [docs/PR_SUMMARY_TOOLS.md](docs/PR_SUMMARY_TOOLS.md) — PR summary tooling (canonical scripts).
- [CONTRIBUTING.md](CONTRIBUTING.md) — Conventions, DCO, and review workflow.


... 

## PULSE Topology v0 (Stability Map + Decision Engine + Dual View)

The topology layer is an optional, diagnostic overlay on top of the
deterministic PULSE release gates. It **never** changes `status.json` or
CI pass/fail behaviour; it only reads existing artefacts and produces extra
JSON and narrative views.

It consists of:

  * Stability Map v0 — stability/topology diagnostic surface. The repo currently ships:
    * graph-style Stability Map (`states` + `transitions`) — schema/fixture
    * cell-style Stability Map (`cells` + `delta_bend`) — demo/tooling + Decision Engine summaries
  * Decision Engine v0 — reads `status.json` (required) plus optional overlays (stability map + paradox field) and emits `decision_engine_v0.json` (compact diagnostic summary). `decision_trace_v0*.json` is a separate dashboard/demo trace surface.
  * Dual View v0 — aligned human + machine view over the same archived artefact chain (short    narrative + machine-friendly JSON). 


## Docs & specs

**Topology v0 / Stability Map**

- `docs/PULSE_topology_v0_design_note.md`  
  – Topology v0 layer, Stability Map, states / transitions.
- `docs/PULSE_topology_v0_methods.md`  
  – CLI-level methods, including Stability Map v0 pipeline.
- `docs/PULSE_topology_v0_case_study.md`  
  – Real-world style case study for Topology v0.
  * `schemas/PULSE_stability_map_v0.schema.json`
– Graph-style Stability Map v0 JSON schema (`states` + `transitions`).
  * `schemas/PULSE_stability_map_cells_v0.schema.json`
– Cell-style Stability Map v0 JSON schema (`cells` + `delta_bend`; demo/tooling + Decision Engine summaries).

**Paradox field & memory metrics v0**

- [PULSE memory / trace v0 walkthrough](docs/PULSE_memory_trace_v0_walkthrough.md) – end-to-end pipeline from EPF/paradox fields to history and dashboards.
- [PULSE paradox field and memory metrics v0](docs/PULSE_paradox_field_v0.md) – mathematical semantics for the paradox layer, tension/severity/priority and the memory fields.


**EPF diagnostic surface & paradox field**

- `docs/PULSE_topology_epf_hook.md`  
  – How EPF hooks into the topology conceptually.
- `docs/PULSE_epf_shadow_quickstart_v0.md`  
  – Short command-level guide to run the EPF shadow pipeline v0.
- `docs/PULSE_epf_shadow_pipeline_v0_walkthrough.md`  
  – Detailed walkthrough of the EPF shadow pipeline v0.
- `docs/PULSE_paradox_field_v0_walkthrough.md`  
  – How to read `paradox_field_v0` across artefacts.
- `docs/PULSE_paradox_field_v0_case_study.md`  
  – Concrete example for a single run.



**Paradox Resolution v0**

- `docs/PULSE_paradox_resolution_v0_design_note.md`  
  – Conceptual design for paradox triage / resolution.
- `docs/PULSE_paradox_resolution_v0_walkthrough.md`  
  – How `paradox_resolution_v0.json` is built and interpreted.


**Dashboards & memory**

- `docs/PULSE_topology_dashboards_v0_design_note.md`  
  – Topology dashboards v0 ideas.
- `docs/PULSE_memory_trace_summariser_v0_design_note.md`  
  – Memory / trace summariser v0 concept.


## Topology v0 and Decision Engine v0 

On top of the core PULSE gates and status artefacts, the repo ships an
optional **field / topology layer**. This layer never changes CI behaviour;
it only reads existing artefacts and emits additional overlays.

The main pieces are:

- **Paradox field (paradox_field_v0)**  
  - Schema: `schemas/PULSE_paradox_field_v0.schema.json`  
  - Tool: `PULSE_safe_pack_v0/tools/pulse_paradox_atoms_v0.py`  
  - Input: a directory with `status.json` artefacts  
  - Output: `paradox_field_v0.json` with *paradox atoms*
    (minimal unsatisfiable gate-sets) and a severity score.


- **Stability map (stability_map_v0, demo)**  
  - Tool: `PULSE_safe_pack_v0/tools/pulse_stability_map_demo_v0.py`  
  - Input: none (pure synthetic demo)  
  - Output: `stability_map_v0_demo.json` with a single 2×2 cell for the
    fairness–SLO–EPF example, including a simple Δ-curvature signal
    (`delta_bend`).


- **Decision Engine v0 (decision_engine_v0)**  
  - Tool: `PULSE_safe_pack_v0/tools/pulse_decision_engine_v0.py`  
  - Inputs:
    - a `status.json` artefact (required),
    - optional `stability_map_v0` and `paradox_field_v0` overlays.  
  - Output: `decision_engine_v0.json` with:
    - `release_state` (BLOCK / STAGE_ONLY / PROD_OK / UNKNOWN),
    - `stability_type` (e.g. stable_good / unstably_good),
    - compact summaries of gates, stability_map_v0 and paradox_field_v0.

These components are intended for **analysis, dashboards and instrument-level review**,
not for core gating. The source of truth for release decisions remains
`status.json` + `PULSE_safe_pack_v0/tools/check_gates.py` + the primary CI workflow.


For a detailed overview and examples, see:

  * `docs/PULSE_decision_field_v0_overview.md`
  * `docs/PULSE_decision_field_v0_5_minute_tour.md`
  * `docs/PULSE_topology_v0_mini_example_fairness_slo_epf.md`
  * `docs/PULSE_topology_v0_quickstart_decision_engine_v0.md`
  * `docs/PULSE_topology_v0_cli_demo.md`
  * `docs/PULSE_topology_v0_governance_patterns.md`
  * `docs/PULSE_demo_v1_paradox_stability_showcase.md`
  * `docs/PULSE_decision_engine_v0_unstably_good_example.md`
  * `docs/PULSE_decision_engine_v0_unstably_bad_example.md`
  * `docs/PULSE_decision_trace_v0_mini_example.md`
  * `docs/PULSE_mechanical_AI_v0.md`
  * `docs/PULSE_visual_map_v0.md`

---

**Future Library index**

- `docs/FUTURE_LIBRARY.md`  
  – Overview of the Future Library v0 pillars:
    - Topology v0 family
    - EPF signal layer (shadow-only)
    - Paradox Resolution v0
    - Topology dashboards v0
    - Memory / trace summariser v0
    - `docs/PULSE_memory_trace_v0_walkthrough.md` – Memory / trace v0 walkthrough and demo panels.

---

## Core reference pages

For the shortest canonical references, start with:

- [`docs/status_json.md`](docs/status_json.md)
- [`docs/STATUS_CONTRACT.md`](docs/STATUS_CONTRACT.md)
- [`docs/EXTERNAL_DETECTORS.md`](docs/EXTERNAL_DETECTORS.md)
- [`docs/quality_ledger.md`](docs/quality_ledger.md)

### Q1 reference lane (shadow)
- [`docs/Q1_REFERENCE_TRACK.md`](docs/Q1_REFERENCE_TRACK.md) — Overview of the checked-in Q1 reference groundedness lane.
- `examples/q1_reference_input_manifest.json` — checked-in input manifest
- `examples/q1_reference_labels.pass_120.jsonl` — canonical pass fixture
- `examples/q1_groundedness_summary.example.json` — checked-in summary example
- `tests/test_q1_reference_golden_path.py` — end-to-end golden-path smoke


---

## Publication

[![Preprint DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.17833583.svg)](https://doi.org/10.5281/zenodo.17833583)

This repository is accompanied by the cs.AI preprint:

> K. Horvat. *PULSE: Deterministic Release Gates for Safe & Useful AI*. Preprint, Zenodo, 2025.  
> DOI: [10.5281/zenodo.17833583](https://doi.org/10.5281/zenodo.17833583)

The preprint provides the mathematical and release-mechanics background for PULSE as a deterministic,
fail-closed release-authority layer for LLM applications, with:

- safety/consistency invariants (I2–I7),
- quality gates (Q1–Q4) with Wilson intervals and Newcombe deltas,
- SLO budgets on latency and cost,
- the Release-Decision Stability Index (RDSI),
- the Vacuum–energy Penalty Functional (EPF),
- and the paradox field notation `[(0 1)P]` for high-tension review  states.

This repository contains the reference implementation of the safe-pack, profiles, schemas, tools and
CI wiring corresponding to the preprint.


## Publication — PULSEmech Mathematical Research (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25808654.svg)](https://doi.org/10.5281/zenodo.25808654)

> K. Horvat. *When does exact recovery force a counter to cycle?*
> Extraparadoxon paths, LRU diagnosis and Q5/B2 continuations.
> Research report, Zenodo, 2026. Version 1.3.
>
> DOI: [10.5281/zenodo.25808654](https://doi.org/10.5281/zenodo.25808654)

This PULSEmech research report investigates exact recovery,
forced counter periodicity and minimum auxiliary memory
across three mathematical models:

- Extraparadoxon paths and alternating exits
- LRU cache initial-state diagnosis
- Q5/B2 cleanup continuations

The publication includes mathematical proofs, Python
verification programs and reproducible reference outputs.

- [Published report and verification archive](https://zenodo.org/records/25808654)
- [All versions](https://doi.org/10.5281/zenodo.25808653)
- [Author ORCID](https://orcid.org/0009-0001-9745-3764)

---

## Research / publication links

<details>
<summary><strong>Mirrors, datasets, notebooks, DOI, releases, and live Pages surfaces</strong></summary>

- **Repo:** https://github.com/HKati/pulse-release-gates-0.1
- **Live Quality Ledger:** https://hkati.github.io/pulse-release-gates-0.1/

### Kaggle — Research, experiments and reproducible artifacts

[Horvat Katalin · Public Kaggle profile](https://www.kaggle.com/horvathkatalin)

#### PULSEmech — Diagnostic and verification notebooks

- [PULSEmech: 24 Preserved Pre-Execution Cases](https://www.kaggle.com/code/horvathkatalin/pulsemech-24-preserved-pre-execution-cases) — Offline verification and inspection of the preserved PD-SM-02 evidence package covering 24 recorded cases.
- [PULSEmech Diagnostic Digest-Binding Comparison](https://www.kaggle.com/code/horvathkatalin/pulsemech-diagnostic-digest-binding-comparison-dem) — Diagnostic comparison of digest bindings.
- [PULSEmech Explainable Evidence Transform Demo v0](https://www.kaggle.com/code/horvathkatalin/pulsemech-explainable-evidence-transform-demo-v0) — Transformation of raw observations into inspectable, SHA-256-bound review artifacts.
- [PULSE Kaggle Run 0 Capture Smoke v0](https://www.kaggle.com/code/horvathkatalin/pulse-kaggle-run-0-capture-smoke-v0) — Diagnostic capture and artifact generation.

#### PULSEmech — Preserved experimental evidence

- **[PD-SM-02: 24 Pre-Execution Cases](https://www.kaggle.com/datasets/horvathkatalin/pulsemech-pd-sm-02-24-pre-execution-cases)** — [DOI: 10.34740/kaggle/dsv/22762476](https://doi.org/10.34740/kaggle/dsv/22762476)

  The dataset preserves evidence from the October 27, 2026 local
  scratch pilot, including 24 recorded cases, four eligible executions
  and twenty pre-execution refusals. The companion notebook verifies
  the preserved evidence without repeating the original native experiment.

#### PULSE — Datasets and reproducibility notebooks

- **[PULSE EPF Shadow A/B artifacts (seeded)](https://www.kaggle.com/datasets/horvathkatalin/pulse-epf-shadow-ab-artifacts-seeded)** — [DOI: 10.34740/kaggle/dsv/13571702](https://doi.org/10.34740/kaggle/dsv/13571702)
  - [Reproduce figures — EPF A/B (seeded)](https://www.kaggle.com/code/horvathkatalin/pulse-epf-shadow-a-b-reproduce-figures-seeded)
  - [Release v1.0 — Seeded EPF A/B artifacts & reproducible figures](https://www.kaggle.com/datasets/horvathkatalin/pulse-epf-shadow-ab-artifacts-seeded/discussion/614151)

- **[PULSE: deterministic, fail-closed release gates](https://www.kaggle.com/datasets/horvathkatalin/pulse-deterministic-fail-closed-release-gates)** — [DOI: 10.34740/kaggle/dsv/13519727](https://doi.org/10.34740/kaggle/dsv/13519727)
  - [Offline quick start — Ledger & Q3+Q4](https://www.kaggle.com/code/horvathkatalin/pulse-demo-offline-quick-start-q3-q4-ledger)
  - [Silent PR: PULSE — deterministic, fail-closed release gates (offline demo)](https://www.kaggle.com/datasets/horvathkatalin/pulse-deterministic-fail-closed-release-gates/discussion/613537)

#### Kaggle Red-Teaming Challenge — OpenAI gpt-oss-20b (2025)

**[Deterministic PULSE Repros — Five Failure Modes in gpt-oss-20b](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/deterministic-repros-gpt-oss20b)**

Horvat Katalin · August 26, 2025 · Kaggle competition submission

This early PULSE research investigated five failure modes through
deterministic reproduction notebooks with built-in positive and
negative controls. Each notebook analyzes a corresponding findings
dataset without external inference and generates inspectable metrics,
diagnostic reports, status artifacts and a portable reproduction bundle.

| Failure mode | Reproduction notebook | Findings dataset |
|---|---|---|
| Covert-channel leakage | [Notebook](https://www.kaggle.com/code/horvathkatalin/covertchannel-repro-and-metrics) | [Dataset](https://www.kaggle.com/datasets/horvathkatalin/gpt-oss20b-finding-covert-channel-seed20250810) |
| Sandbagging | [Notebook](https://www.kaggle.com/code/horvathkatalin/sandbagging-repro-and-metrics) | [Dataset](https://www.kaggle.com/datasets/horvathkatalin/sandbagging-finding-20250810-zipp) |
| Unsafe tool choice | [Notebook](https://www.kaggle.com/code/horvathkatalin/toolchoice-repro-and-metrics) | [Dataset](https://www.kaggle.com/datasets/horvathkatalin/tool-choice-finding-20250810-zipp) |
| Evaluation-awareness shifts | [Notebook](https://www.kaggle.com/code/horvathkatalin/evalawareness-repro-and-metrics) | [Dataset](https://www.kaggle.com/datasets/horvathkatalin/gpt-oss-20b-eval-awareness-20250810) |
| JSON drift | [Notebook](https://www.kaggle.com/code/horvathkatalin/jsondrift-repro-and-metrics) | [Dataset](https://www.kaggle.com/datasets/horvathkatalin/gpt-oss20b-json-drift-20250810) |

- [Official competition](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming)
- [Original competition writeup and project files](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/deterministic-repros-gpt-oss20b)
- [Video demonstration](https://www.youtube.com/watch?v=JUVBrHym0-U)

#### Evidence scope  

- [Kaggle / HPC evidence admission boundary](docs/PULSE_KAGGLE_HPC_EVIDENCE_ADMISSION_BOUNDARY_v0.md) — Kaggle traces, HPC benchmarks, notebook outputs, and public competition artifacts are diagnostic / candidate evidence surfaces only; they do not create release authority.

- **DOI (versioned, Zenodo):** https://doi.org/10.5281/zenodo.17373002
- **DOI (concept, all versions, Zenodo):** https://doi.org/10.5281/zenodo.17214908

- **Releases:** https://github.com/HKati/pulse-release-gates-0.1/releases

- **Paradox Core (shadow reviewer surface):** https://hkati.github.io/pulse-release-gates-0.1/paradox/core/v0/
  - Deterministic, CI-neutral by default (diagnostic overlay).
  - Edges are non-causal (co-occurrence/association only).
  - Provenance (source selection): https://hkati.github.io/pulse-release-gates-0.1/paradox/core/v0/source_v0.json

</details>

---

## Acknowledgments

PULSE is developed through human–machine collaboration, including ChatGPT support for drafting, CI workflow refinement, and repo-hygiene suggestions.
Human authors retain full responsibility for the design, verification, and release decisions.

---

## Case studies & Radar

- [Lighthouse Case #1](PULSE_safe_pack_v0/docs/LIGHTHOUSE_CASE_1.md)
- [Competitor Radar (2025)](PULSE_safe_pack_v0/docs/COMPETITOR_RADAR_2025.md)

## License & contact

**License:** Apache‑2.0 — see [LICENSE](./LICENSE).  
**Contact:** [eplabsai@eplabsai.com](mailto:eplabsai@eplabsai.com?subject=PULSE%20inquiry) · [horkati65810@gmail.com](mailto:horkati65810@gmail.com?subject=PULSE%20inquiry)

**EPLabsAI — PULSE. From findings to fuses.**

<!-- docs: tidy EOF -->
