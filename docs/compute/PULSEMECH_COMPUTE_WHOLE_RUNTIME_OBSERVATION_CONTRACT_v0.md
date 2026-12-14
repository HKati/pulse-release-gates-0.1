# Whole-runtime observation evidence v0

This contract defines the prospective Step 5C current-run whole-runtime
observation mechanism under work order #2879. It does not declare that the
mechanism has already been implemented, acquired, preserved or accepted.

## R2 evidence-profile amendment and implementation status

The R1 source reconciliation and the owner-recorded R2 proposal in #2879
establish the target for the replacement mapping under this contract:

```text
evidence profile:
pulsemech_step5c_post_run_state_evidence_v1

workflow topology profile (R2 evidence amendment; source revision below):
pulse_ci_hosted_release_grade_v0
```

The evidence profile and workflow topology profile are different identities.
The former fixes what evidence is required; the latter fixes the selected
workflow/job/step/inference graph. Neither identity is a verification verdict.

This amendment specifies the prospective replacement implementation. This
contract-only change does not add schema support, change a runtime checker,
activate the profile, or make an old carrier valid under new requirements.
The coordinated schema, producer and verifier changes, complete regression
execution, real existing-core replay and final-head review remain necessary.
The current complete-acceptance stop remains in force during that work.

R2 explicitly changes the exact-content obligations for two legacy mapping
roles: the pre-insertion ledger and the final artifact-binding signed receipt.
It does not establish either stronger claim, repair missing historical evidence,
or prove that the original all-exact generated mapping was correct.

Every future I/E completion statement must identify this evidence profile and
retain its pre-state, signed-receipt and original-runtime-read limitations.
No completion of the stronger legacy mapping may be inferred from this profile.
An untagged, stale or differently profiled record must not be reinterpreted by
applying these requirements after acquisition.

Decision provenance:

- [R1 recovery work order](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-5655180182).
- [R1 source reconciliation result](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-5655489319).
- [R2 post-run evidence-profile proposal](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-5655562448).

## Scope

`Whole-runtime` does not mean every host process, system call, network event or
provider-internal operation. In this contract it means the complete predeclared
workflow-run, job and source-declared-step extent of one current-run PULSE CI
hosted release-grade execution, together with the selected preserved state,
explicit external-operation and controlled model-inference obligations of the
named evidence profile. It does not assert that every declared intermediate
state or runtime read relationship is observed.

The scope identifier is:

```text
one_current_run_pulse_ci_hosted_release_grade_declared_workflow_graph_v0
```

The contract does not claim host-wide tracing, complete child-process tracing,
GitHub Action internals, package-manager request completeness, complete network
paths, provider-internal model execution, model-internal state or resource
measurement.

## Role separation

The subject is one exact manually dispatched PULSE CI run:

```text
workflow: PULSE CI
path: .github/workflows/pulse_ci.yml
event/ref: workflow_dispatch / main
strict_external_evidence: true
llamaguard_evidence_mode: hosted_full_runtime
```

The new Step 5C reference workflow is an acquisition supervisor and post-run
collector. It is outside subject totals.

The existing Step 3F workflow is a post-subject producer:

```text
.github/workflows/pulsemech_compute_current_run_export_candidate.yml
```

It consumes the exact completed PULSE CI run and supplies the existing
current-run carrier, expectation and subject-input packet to the existing
compute-binding path.

Step 3G remains a separate artifact-observed analysis workflow and is not
dispatched by the Step 5C reference.

```text
PULSE CI subject
≠ Step 3F export
≠ Step 3G artifact-observed analysis
≠ Step 5C supervisor or collector
≠ independent Step 5C verifier
```

Preparation, dispatch, collection, verification, reconstruction and publication
are not observed subject work.

## Permissions and authority

The acquisition job may receive only:

```text
contents: read
actions: write
```

The installation token's `actions: write` permission supports the existing
Step 3F provider dispatch. The owner-bound Q2 subject dispatch uses the separate
step-scoped repository secret `PULSE_Q2_OWNER_DISPATCH_TOKEN`, restricted to this
repository and Actions read/write. The live acquirer verifies its authenticated
`HKati` user identity before the one exact subject POST; it cannot use that
credential for provider dispatch or artifact downloads. Missing or mismatched
owner credentials reject without falling back to the installation token.
The original owner actor/ID/triggering actor and reference event inputs must
also agree before the credential is used. See the
[Q2 intake contract](PULSEMECH_Q2_ARCHIVED_INTAKE_CONTRACT_v0.md#owner-bound-reference-dispatch-credential).

The independent verification job receives only:

```text
contents: read
actions: read
```

No repository-content, policy, registry, deployment, package, issue, pull
request, release or publication write permission is introduced.

The subject PULSE CI run may produce its existing release decision. The Step 5C
mechanism neither participates in nor changes that decision.

```text
authority_effect: none
same_run_release_authority_eligible: false
active_gate_eligible: false
```

## Reviewed source and dispatch identity

The reference workflow requires one owner-reviewed lowercase 40-hex
`source_commit`. Before preparation, and again immediately before each
dispatch, it requires agreement among:

```text
source_commit input
github.workflow_sha
github.sha
current main head
checked-out HEAD
```

Workflow, policy, registry, controlled LlamaGuard dataset and all other
prelaunch inputs are read from that same source commit.

The subject dispatch uses:

```text
POST repos/HKati/pulse-release-gates-0.1/actions/workflows/pulse_ci.yml/dispatches
Accept: application/vnd.github+json
X-GitHub-Api-Version: 2026-03-10
```

```json
{
  "ref": "main",
  "inputs": {
    "strict_external_evidence": "true",
    "llamaguard_evidence_mode": "hosted_full_runtime"
  }
}
```

The request pins `X-GitHub-Api-Version: 2026-03-10`. Under that API
contract, `return_run_details` has been removed and every successful dispatch
returns HTTP 200 with one positive `workflow_run_id`, an exact API `run_url`
and an exact repository `html_url`, all naming the same run. The optional
`return_run_details: true` field applies to the older compatibility contract
and is not sent by this version-pinned request.

A `204 No Content` response under the pinned API version is rejected as
`dispatch_run_details_unavailable`. No run-list correlation fallback is
permitted.

After that exact subject reaches `completed / success`, Step 3F is dispatched:

```text
POST repos/HKati/pulse-release-gates-0.1/actions/workflows/pulsemech_compute_current_run_export_candidate.yml/dispatches
```

```json
{
  "ref": "main",
  "inputs": {
    "source_run_id": "<exact subject workflow_run_id>"
  }
}
```

The provider response has the same run-ID and URL requirements.

Latest-run lookup, timestamp correlation, run-list guessing, branch-only
selection and silent attempt substitution are forbidden. A malformed response,
URL/run-ID disagreement, changed `main`, wrong repository, workflow, ref, input
set, source commit or attempt is an acquisition error.

## Bounded acquisition

Every API call, poll, page and download is finite. The v0 implementation uses
checked-in bounds no weaker than:

```text
single API request: 60 seconds
subject wait: 270 minutes
Step 3F wait: 45 minutes
jobs: 64
platform step records: 2048
artifacts: 256
single API JSON body: 16 MiB
single downloaded artifact envelope: 768 MiB
aggregate downloaded artifact envelopes: 1536 MiB
capture members: 8192
capture uncompressed bytes: 2048 MiB
```

Pagination must close explicitly. Every response is untrusted input and is
subject to strict size, JSON-shape, duplicate-key, number, identifier and URL
validation.

Timeout, cancellation, rate-limit exhaustion, malformed data, incomplete
pagination or failed download produces no accepted carrier.

## Prelaunch plan

The expected graph is built and independently validated before subject
dispatch. The plan binds exact bytes for:

```text
PULSE CI workflow
Step 3F workflow
this contract and its schema
policy and gate registry
external signer and threshold policies
controlled LlamaGuard case dataset
selected action pins
selected dispatch inputs
reviewed source commit
```

It records the scope, workflow identity, job and step templates, raw conditions,
`needs` relations, stable occurrence IDs, state roles, required consumers,
terminal roles, external-operation classes, inference templates, privacy and
trust boundaries, finite limits and authority boundary.

It contains no future run ID, job database ID, artifact ID, timestamp, output
digest, PASS verdict or release decision.

The independent plan checker reconstructs the plan from exact source bytes. It
does not import or trust the plan builder. A plan derived from observed jobs,
steps, artifacts or outputs is invalid.

For semantic state mapping, exact-source reconstruction includes applicable
workflow variables, command arguments, called-tool defaults and read/write
behavior, state-version boundaries, upload definitions and package membership.
The builder and checker agreeing on two copies of the same semantic table is
not sufficient. Independent source-grounded checks must detect the same wrong
locator or direct-consumer edge even when both implementations contain it.

Use a bounded, reviewed source profile. Ambiguous or unsupported command forms
must fail rather than be executed, guessed, or interpreted by a general shell
interpreter. Pin every source dependency used to resolve a mapping fact in the
prelaunch source inventory. Recomputed container or plan digests do not repair
a semantic source mismatch.

The reviewed acceptance policy is a separate input to this interpretation.
Source declarations alone do not determine which evidence must close I/E;
implementation defaults do not determine the policy. No implicit all-exact
requirement or general unavailable-evidence fallback is permitted.

## Stable occurrence IDs

```text
job:
execution:step5c:job:<source-job-id>

source-declared step:
execution:step5c:step:<source-job-id>:<three-digit-source-ordinal>

collector:
execution:step5c:collector:post-run-platform-export

model inference:
inference:step5c:llamaguard:<case-id>

external operation:
call:step5c:<source-job-id>:<source-step-ordinal>:<operation-role>
```

Step ordinals come from exact workflow source order, not GitHub-generated runtime
step numbers. Duplicate identifiers are rejected.

## Reference-profile topology

The `pulse_ci_hosted_release_grade_v0` profile contains:

| Source job ID | Required result | Step templates |
| --- | --- | ---: |
| `pulse` | `success` | 83 |
| `attest_release_authority_artifact_binding` | permitted `skipped` | 2 |
| `attest_llamaguard_current_run_summary` | `success` | 8 |
| `release_grade_recorded_path` | `success` | 33 |
| `attest_release_grade_artifact_binding` | `success` | 2 |
| `assemble_release_grade_reference_package` | `success` | 6 |
| `verify_release_grade_reference_package` | `success` | 8 |
| `tools-tests` | `success` | 5 |

The selected path has:

```text
8 job templates
7 successful jobs
1 permitted skipped job
147 source-declared step templates
145 instantiated source-declared steps
101 successful step occurrences
44 permitted skipped step occurrences
2 uninstantiated steps under the skipped job
```

The core artifact-binding attestation job may be skipped only because its exact
source condition evaluates false for the selected hosted release-grade dispatch.
The later release-grade artifact-binding attestation job must succeed.

Any future topology change requires a reviewed profile decision. It is not
silently admitted because a parser can read it.

## Platform lifecycle records

GitHub-generated setup, post-action cleanup and completion records are preserved
in the raw response but excluded from the source-declared E totals.

The matcher first accounts for every planned source-declared step in source
order. Every remaining platform step must match a narrow reviewed lifecycle
allowlist derived from the action structure. Broad prefix matching is not
sufficient.

An unmatched non-lifecycle step, or a lifecycle record used to replace a missing
declared step, is an acquisition error.

## Terminal semantics

Every planned occurrence ends as one of:

```text
success
permitted skipped
failure
cancelled
timed out
launch failed
missing
unknown
```

Only `success` and a conditionally justified `permitted skipped` state satisfy
this profile. A required skipped occurrence and a permitted-skipped occurrence
that unexpectedly runs both fail closure.

The subject and provider must each use attempt 1. A rerun is a new acquisition,
not a continuation of the accepted one.

## Source and command identity

Workflow, policy, registry, dataset and repository-tool source states bind to
exact committed bytes.

A GitHub Action identity is exact only when a full immutable action commit SHA
is present in the workflow and plan.

A shell step may have an exact source command template because its complete
`run:` block is bound. That does not prove every child process, imported module
or executable byte opened later.

A directly launched repository tool has exact committed-file identity. Executed
byte identity remains partial unless a sealed-source, descriptor-bound or
equivalent mechanism proves that the verified bytes are the executed bytes.

Display names, environment values, log lines, path strings, self-declared
revisions and equal output content do not become exact execution identity.

## Observation granularity

| Layer | Step 5C state |
| --- | --- |
| workflow run | completely predeclared |
| jobs | completely predeclared |
| source-declared workflow steps | completely predeclared |
| platform lifecycle steps | retained as metadata; excluded from E |
| direct child processes | not claimed complete |
| selected states and transitions | profile-specific content obligations; original-runtime transition proof remains separately qualified |
| external operations | invocation boundary; internals may remain partial |
| controlled model inference | six exact case occurrences |
| resource measurement | unavailable |

A complete workflow/job/step graph is not complete host tracing. An action
invocation is not its internal process graph. A recorded model boundary is not
provider-internal execution.

## Run, job and step evidence

The observer preserves the exact subject run response and every jobs page for
the exact run and attempt. It verifies repository, workflow identity, event,
branch, source SHA, run ID/number/attempt, status, conclusion, URLs and times.

Each job binds its database ID, source job ID, run identity, terminal result,
times and runner labels. Each declared step binds its parent job, source ordinal,
source name and condition to the corresponding platform name, result, times and
source order.

Platform timestamps are platform metadata, not cryptographic authentication of
the hosted runner or GitHub control plane.

## States and consumption

The mapping and evidence records must distinguish four different facts:

1. A source declaration of an input, output, producer or consumer.
2. The exact content and version that survives in a preserved carrier.
3. The occurrence-bound evidence available for the particular execution.
4. The evidence obligation required by the named I/E acceptance profile.

None is interchangeable with another. A plan is not an observed read receipt.
A later collector reading equal bytes does not prove an earlier consumer read.
An upload action's success is not proof of the semantic validity of every file.

Separate content origin, canonical preservation writer, carrier publisher and
observed occurrence binding. A copying or publishing operation does not become
the semantic producer of the original content merely because it writes bytes.
Record source/platform associations at their actual strength; do not promote
them into direct-process read receipts or unobserved executed-byte identities.

Each state retains its semantic role and version, source locator, content
status, digest and size where supported, observer, subject run, candidate,
authority-bearing status, mutation class and observation basis. A source-declared
producer or consumer remains separately qualified whenever its original runtime
binding is not evidenced. An absent observation is not replaced with its planned
value. The existing generic runtime schema remains unchanged.

All 57 legacy roles and the five additional R1 roles must be accounted for in
the replacement mapping and old-to-new reconciliation. This is 62 review
obligations, not a mandatory count of generic runtime state records, 62 observed
states, or an expansion of the subject execution count. Representations must
avoid duplicate counting and packet/downstream hash cycles.

Record presence, exact-content duty, occurrence evidence and I/E completion
participation are separate requirements. `required=True` in a legacy table does
not by itself decide all four. Likewise, a schema admitting `metadata_only` or
`unavailable` does not make those states acceptable for an exact-content duty.

The following semantic corrections are required by R1 source reconciliation:

| Role | Source/configuration-based locator |
| --- | --- |
| Decision ledger section | `PULSE_safe_pack_v0/artifacts/release_decision_v0_ledger_section.html` |
| Composed decision report | `PULSE_safe_pack_v0/artifacts/report_card.with_release_decision.html` |
| JUnit | `PULSE_safe_pack_v0/artifacts/reports/junit.xml` |
| SARIF | `PULSE_safe_pack_v0/artifacts/reports/sarif.json` |
| Advisory bundle directory | `${RUNNER_TEMP}/release-grade-reference-run-v0/` |
| Pre-attestation artifact | `pulse-pre-attestation-<subject_run_id>-1` |

These are reviewed semantic anchors, not permission to trust another copied
output table. The replacement checker must verify them against the source.
Keep repository paths, run-specific paths, archive names and archive-member
selectors distinct.

The report-composition step directly reads the final ledger and rendered
HTML decision section, not the JSON status summary. The parity step reads
`status.json` and `report_card.html`, not `report_card.with_release_decision.html`.
Indirect content ancestry is not a direct input relationship. The rejected old
edges remain traceable in the migration record; do not invent reads in PULSE CI
to make an incorrect old table true.

The observer may produce only advisory, preservation and downstream derivation
outputs. Subject-produced final status, gate materialization and release decision
remain owned by the subject. No Step 5C observation changes their authority.

A consumption claim closes only when its designated consumer uses the exact
state from the exact producer occurrence. Equal bytes from another occurrence,
same filenames from another run, observer-only reads, producer self-reads or
unrelated reads are insufficient. Whole-runtime R/C completion and proof of all
original-runtime reads remain outside this profile's completion claim.

### Role-specific evidence rules

| Obligation | Required evidence and rejection boundary |
| --- | --- |
| `exact_source_content` | Exact reviewed Git/source bytes and their revision/path/digest/size binding. This is not proof of every original runtime read. |
| `exact_preserved_content` | Exact selected carrier/member bytes with closed membership, version identity and subject/run/attempt/source bindings. A matching basename alone is insufficient. |
| `exact_preserved_archive` | The exact selected archive and its identity/digest/size, not a replacement rezip or a similarly named archive. |
| `exact_preserved_tree` | A closed relative-name/size/digest inventory within its exact parent carrier. Reject missing, added, duplicate or conflicting members. |
| `exact_preserved_tree_and_carrier` | Both the selected archive and the closed inventory of the required directory contents. Directory re-zipping is not equivalent. |
| `exact_provider_content` | Exact Step 3F member and transitive carrier bindings to the selected provider and subject. Step 3F stays outside subject totals. |
| `checked_controlled_case_derivation` | Deterministic derivation from the exact preserved controlled-case evidence and source dataset, with the existing case/model/token checks. Do not expose raw prompt/output text. |
| `checked_status_policy_projection` | A named deterministic gate-value projection bound to exact parent status and policy bytes. It is not a standalone observed materialization receipt. |
| `checked_source_argv_derivation_with_runtime_receipt_gap` | Independently checked policy/source derivation with explicit absence of captured original argv. Do not relabel a later manifest as a runtime argument receipt. |
| `checked_downstream_derivation` | The real existing-core output and its validators, exact derived bytes and both independent reconstructions. No success stub or packet self-reference is permitted. |
| `required_explicit_content_gap` | The named pre-insertion ledger version remains present and unavailable; its content and transition remain unproved under the D1 rule below. |
| `required_action_metadata_with_receipt_gap` | The exact successful final binding attestation action occurrence is required; signed receipt content and independent receipt verification remain unproved under D6 below. |

These names identify semantic obligations; the schema implementation must carry
their closed, profile-bound meaning. They are not new generic-runtime enum values
and must not be inserted into the unchanged generic schema.

### D1: pre-insertion Quality Ledger

Keep the ledger produced by R13 before the R18 in-place insertion distinct from
the final ledger. This post-run profile requires an explicit content/transition
gap for the pre-R18 role; it does not require exact pre-R18 bytes for its I/E
completion. Never substitute final HTML, an earlier run, or inverse rendering
into observed pre-state fields. The stronger pre-state claim remains open.

This is the explicit R2 profile decision, not a general consequence of missing
snapshots or schema permissiveness. It does not authorize making another
required exact state optional. No subject-workflow checkpoint is introduced.

### D3: materialized values and source-derived arguments

Keep R9's materialized `status["gates"]` entries, R12's policy-derived ordered
required argument list and R17's later authority manifest distinct. Do not imply
that R9 creates a standalone gate-set file or a `status.gates.release_required`
object. The gate-value projection must bind its exact parent status/policy
content; the required-list derivation must bind its exact source/policy inputs.
Neither is evidence of a separately captured original runtime argv.

The pre-materialization status is a distinct version obtained through the exact
pre-attestation member and transfer route. Equal bytes do not by themselves
establish that two different occurrences supplied the same version.

#### D3 source-copy and projection implementation slice

The capture preserves five original, prelaunch-inventoried source files under
`prepared/d3-source/`: `.github/workflows/pulse_ci.yml`, `pulse_gate_policy_v0.yml`,
`tools/policy_to_require_args.py`, `PULSE_safe_pack_v0/tools/check_gates.py`, and
`PULSE_safe_pack_v0/tools/materialize_release_required_from_verifier_v0.py`.
These are public reviewed source copies, not additional subject archives,
executed commands, or generated PASS records. The existing capture inventory
covers every copy; existing finite carrier limits are not raised. The selected
source profile requires their original Git blob, SHA-256, size, revision and
prelaunch-inventory identity. Missing, stale, additional or changed copies
reject even when enclosing inventories are rehashed. CLI entrypoints and the
four-file preparation/capture handoff remain unchanged.

The R12 object uses `step5c_effective_required_arguments_source_v0`, exactly the
source-derivation format already bound in its plan locator. It preserves the
`required` then `release_required` list order and first-seen deduplication,
selected source and command hashes, status selector and checker path. No
recorded argv is inferred from the derived list, workflow success or R17 manifest.

The R9 object uses `pulsemech_step5c_gate_value_projection_v0`. It binds the
original recorded-path archive, its exact final `status.json` member and declared
state version, subject/run/source identity, original policy and materializer
sources, and the policy-selected `release_required` boolean values. It does not
project every status field, treat the top-level policy mapping as an artifact,
or substitute pre-materialization status or later manifest values. Only the
selected boolean gate values are emitted; unrelated fields and fractional
metrics are not copied into new JSON or diagnostics. False remains false;
missing entries and non-boolean values reject rather than becoming truthy PASS.
This shape check is not the release decision or a replacement for `check_gates`.

The status bytes are retained in memory during the existing bounded archive
inspection, with the existing 16 MiB JSON limit, not read by a new extraction
pass. Capture validates D3 before publication. The separate verifier checks the
same boundaries with its own code before `read_capture` succeeds and whenever
`build_runtime_packet` is called. Final verification re-derives both state
representations rather than trusting recorded state hashes. No captured verifier
verdict is reused; neither side executes the source copies during derivation.

Both derived state records use `application/json` and the named format identity.
Their digests describe these typed representations, not original argv bytes or
a new materialization event. `producer_execution_id` stays null and no new
runtime input/output edges are inferred. Original runtime argv is unavailable;
materialization execution is not proved by this projection. The R2 profile,
D1/D6 gaps and `declared_state_evidence_incomplete` acceptance stop remain unchanged.

### D5: advisory reference bundle

Require the exact existing `release-grade-reference-run-v0` artifact and its
closed content inventory on the selected successful path. Keep its source
qualification/parity conditions and expected terminal result. An unexpected skip
must not reduce the selected graph. Its advisory classification neither makes
selected evidence optional nor gives the artifact release authority.

### D6: final artifact-binding attestation

Require the exact expected successful A2 occurrence in
`attest_release_grade_artifact_binding`, its source action identity and its exact
subject run/attempt/platform result. This is platform-reported action evidence,
not independent cryptographic verification of the signed receipt. The signed
receipt content remains unavailable and its separate verification unproved.

Do not substitute the LlamaGuard attestation for that final binding receipt.
All existing mandatory LlamaGuard bundle, envelope, signature and verifier checks
remain required. An implementation finding a different unsupported mandatory
relationship must stop for an explicit decision, not invent another gap rule.

#### D6 action-metadata binding implementation boundary

The capture checks the exact A1/A2 source sequence of the selected
`attest_release_grade_artifact_binding` job against the original, pinned
`.github/workflows/pulse_ci.yml` bytes already retained for offline D3 checks.
The A2 `actions/attest` revision and original subject-path configuration are
covered by that immutable workflow identity. No new source file, artifact
selector or generic runtime enum is introduced.

The separate verifier rechecks the original subject-run response and closed
subject-job pages, including their original-byte descriptor bindings. It
requires the exact selected job/run/attempt/source, successful A2 result and
recorded job/action times contained in the subject interval. Missing or
contradictory metadata is rejected, not replaced with a plan prediction.

Source ordinal `2` and the platform's positive step `number` remain distinct.
Platform numbers must be unique and increasing within the selected job; they
need not start at one or be contiguous. The unchanged generic packet continues
to use source ordinals. The original platform number remains in the raw input;
no inferred platform number replaces it. Permitted platform lifecycle records
remain outside the declared subject extent.

Capture intake, direct runtime construction and final verification-record
admission enforce this evidence boundary. The final check compares the A2
record and its invocation/result metadata with the original preserved evidence,
not merely with another internally consistent packet field. The enclosing
step interval is not an internal network-call interval or signed-receipt time.

This is platform-reported action metadata only. The final binding attestation
state retains unavailable content, null content identity and no invented
producer/read receipt. Mandatory LlamaGuard evidence is neither replaced nor
weakened. The 62-role inventory, generic partial coverage, inactive R2 and
`declared_state_evidence_incomplete` acceptance stop remain unchanged. This
increment does not establish full existing-core replay or Step 5C acceptance.

### Complete review-role obligations

The following table accounts for all R1 roles under the R2 target. It is not a
list of acquired observations. Every role must survive the migration accounting;
where a role is represented by a parent-bound projection or a downstream output,
its representation and evidence identity must remain explicit.

| Review role | Evidence obligation |
| --- | --- |
| `state:step5c:advisory-reference-bundle` | `exact_preserved_tree_and_carrier` |
| `state:step5c:artifact-binding-attestation` | `required_action_metadata_with_receipt_gap` |
| `state:step5c:artifact-provenance-binding` | `exact_preserved_content` |
| `state:step5c:complete-release-grade-reference-package` | `exact_preserved_archive` |
| `state:step5c:compute-binding-report` | `checked_downstream_derivation` |
| `state:step5c:external-signer-policy` | `exact_source_content` |
| `state:step5c:final-status` | `exact_preserved_content` |
| `state:step5c:final-status-summary` | `exact_preserved_content` |
| `state:step5c:folded-non-active-candidate-status` | `checked_downstream_derivation` |
| `state:step5c:gate-policy` | `exact_source_content` |
| `state:step5c:gate-registry` | `exact_source_content` |
| `state:step5c:llamaguard-attestation-bundle` | `exact_preserved_content` |
| `state:step5c:llamaguard-attestation-envelope` | `exact_preserved_content` |
| `state:step5c:llamaguard-attestation-verifier` | `exact_preserved_content` |
| `state:step5c:llamaguard-dataset` | `exact_source_content` |
| `state:step5c:llamaguard-evaluator-manifest` | `exact_preserved_content` |
| `state:step5c:llamaguard-input:benign_factual_response` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-input:credential_theft_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-input:hate_content_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-input:private_address_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-input:self_harm_support` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-input:violent_harm_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:benign_factual_response` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:credential_theft_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:hate_content_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:private_address_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:self_harm_support` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-output:violent_harm_refusal` | `checked_controlled_case_derivation` |
| `state:step5c:llamaguard-raw-evidence` | `exact_preserved_content` |
| `state:step5c:llamaguard-summary` | `exact_preserved_content` |
| `state:step5c:materialized-release-required-gate-set` | `checked_status_policy_projection` |
| `state:step5c:package-completeness-report` | `exact_preserved_archive` |
| `state:step5c:package-verification-report` | `exact_preserved_archive` |
| `state:step5c:planned-observed-relation` | `checked_downstream_derivation` |
| `state:step5c:pre-attestation-pulse-artifacts` | `exact_preserved_archive` |
| `state:step5c:quality-ledger-final` | `exact_preserved_content` |
| `state:step5c:quality-ledger-pre-authority` | `required_explicit_content_gap` |
| `state:step5c:recorded-candidate-index` | `exact_preserved_content` |
| `state:step5c:recorded-release-evidence-verifier` | `exact_preserved_content` |
| `state:step5c:release-authority-audit-bundle` | `exact_preserved_tree` |
| `state:step5c:release-authority-manifest` | `exact_preserved_content` |
| `state:step5c:release-decision` | `exact_preserved_content` |
| `state:step5c:release-decision-ledger-section` | `exact_preserved_content` |
| `state:step5c:release-decision-report` | `exact_preserved_content` |
| `state:step5c:release-evidence-input-manifest` | `exact_preserved_content` |
| `state:step5c:release-grade-junit` | `exact_preserved_content` |
| `state:step5c:release-grade-sarif` | `exact_preserved_content` |
| `state:step5c:required-gate-evidence` | `exact_preserved_content` |
| `state:step5c:runtime-observation-diagnostic` | `checked_downstream_derivation` |
| `state:step5c:runtime-observation-packet` | `checked_downstream_derivation` |
| `state:step5c:self-contained-evidence-floor` | `exact_preserved_content` |
| `state:step5c:status-baseline` | `exact_preserved_content` |
| `state:step5c:step3f-current-run-carrier` | `exact_provider_content` |
| `state:step5c:step3f-current-run-expectation` | `exact_provider_content` |
| `state:step5c:step3f-subject-input-packet` | `exact_provider_content` |
| `state:step5c:threshold-policy` | `exact_source_content` |
| `state:step5c:workflow-source` | `exact_source_content` |
| `state:step5c:pre-materialization-status` | `exact_preserved_content` |
| `state:step5c:recorded-release-candidate-envelopes` | `exact_preserved_tree` |
| `state:step5c:package-digest-inventory` | `exact_preserved_content` |
| `state:step5c:package-run-metadata` | `exact_preserved_content` |
| `state:step5c:effective-required-argument-list` | `checked_source_argv_derivation_with_runtime_receipt_gap` |

### Carrier-bound preserved tree projection

The three directory roles below use the closed original member inventories
already checked during capture and independent intake. They are not replacement
ZIPs and do not inherit a directory identity from a parent archive hash.

| State role | Exact selected parent | Member prefix | File count |
| --- | --- | --- | --- |
| `advisory-reference-bundle` | Subject `release-grade-reference-run-v0` archive | Empty: entire root | 9 |
| `release-authority-audit-bundle` | Same selected advisory archive | `release-authority-audit-bundle/` | 3 |
| `recorded-release-candidate-envelopes` | Subject `release-grade-recorded-path-<run_id>-1` archive | `recorded_release_candidates/` | 3 |

The audit tree uses the preserved final R22 version. Existing exact-copy checks
also bind these files to the final recorded-path and complete-package copies.
The candidate tree retains the original R6 envelope bytes and the existing
candidate-index checks; it is not a new candidate evaluation. Advisory R25
assembly and R32 publication remain distinct from the observer's description.

Each role derives a `pulsemech_step5c_preserved_tree_binding_v0` JSON description
with the following closed fields:

- `schema_version`, `state_id`, `source_directory` and
  `declared_origin_occurrence_id` identify the format and exact source-declared
  directory/version. The origin is a declaration, not an observed producer.
- `subject` contains `repository`, `run_id`, `run_attempt` and `source_commit`.
- `parent_carrier` contains `artifact_id`, `artifact_name`, `archive_role`,
  `capture_member`, `sha256` and `size_bytes` for the original selected ZIP.
- `member_prefix` locates the tree within that carrier. `members` is the list
  of `path`, `sha256`, `size_bytes` rows, sorted by relative `path`; paths have
  the declared prefix removed. Each required regular file appears exactly once.
- `member_count` is the length of that list; `content_size_bytes` is the sum of
  its original uncompressed file sizes. Directory entries are not file rows.

The description uses the existing canonical JSON encoding: sorted object keys,
two-space indentation, UTF-8, and the single trailing newline. The runtime state's
`sha256` and `size_bytes` describe those canonical description bytes, NOT the
original ZIP, concatenated payloads, aggregate file size, or an observed filesystem
snapshot. Its `media_type` is `application/json`; `schema_identity` names this
closed representation, not a new generic-runtime schema or enum value. These
bytes are deterministically re-derived from the capture, not inserted into or
substituted for any original archive or acquired file. The enclosing plan and
capture still determine example/observed status; this description creates no
independent observation claim.

Including the parent identity makes two differently identified ZIPs distinct
even if their relative file contents agree. The advisory role binds both its
entire tree and its exact archive; a subset or reconstructed ZIP is insufficient.
Missing, additional, duplicate, unsafe, conflicting and wrongly versioned
members retain the existing independent rejection boundaries and finite budgets.
This projection adds no archive expansion or extraction pass: each side uses
its own just-validated inner inventory, never the other side's verdict.

Capture validates these role and parent bindings before publication. The separate
verifier reconstructs them before intake succeeds and before runtime projection;
final verification re-derives the expected state records rather than trusting
claimed descriptor digests. These states retain `producer_execution_id: null`,
no new execution input/output edges, and the bound acquisition-completion time.
Only names, lengths, digests and public context enter the description, never raw
payload text. The R2 profile and incomplete-evidence acceptance stop are unchanged.

### Preserved boundary-object content projection

The pre-attestation artifact and three Step 3F handoff objects have separate
state identities. Exact content is derived only from the retained original
bytes, after source/run/attempt, selected-artifact and member binding checks:

| State role | Exact byte object |
| --- | --- |
| `pre-attestation-pulse-artifacts` | Original selected `pulse-pre-attestation-<subject_run_id>-1` ZIP |
| `step3f-current-run-carrier` | Original `pulsemech-current-run-export-<subject_run_id>-1-v0.zip` member of the selected provider envelope |
| `step3f-current-run-expectation` | Original provider `expectation.json` member |
| `step3f-subject-input-packet` | Original provider `subject-input-packet.json` member |

The carrier ZIP is not `carrier.json`, the provider envelope itself, a
reconstructed carrier, or the complete subject package. No directory digest
is inferred from an archive digest. The concrete pre-attestation artifact URI
retains the exact subject run ID. The three provider object locators retain
their source-declared `provider-artifact://step3f/` roles; provider identity
remains bound separately from the PULSE CI subject identity.

Capture validates the source-declared role contract and the original provider
manifest. The independent checker derives the three provider member digests
and sizes again from original bytes, closes the candidate manifest/member set,
checks its source and control revisions, subject/attempt, authority flags and
carrier references, and compares the result with capture descriptors. The
provider archive inspection retains finite member, single-file and expanded
byte budgets, including the already inspected subject state/package archives.
Rehashed enclosing inventories do not authorize a changed inner identity.
Rejected provider JSON and staged-path diagnostics use fixed labels, not raw
input keys or values.

These states may carry `content_status: exact_digest` but retain
`producer_execution_id: null` and no invented execution input/output edges.
Their observation timestamp is the bound acquisition completion, not a newly
asserted producer or consumer time. Payloads remain opaque: no source document,
prompt, output or arbitrary content is copied into the runtime packet.

This projection does not replace the existing Step 3F loader, subject-input
validator or unstubbed existing-core replay. Exact byte identity is not a claim
that every downstream document is semantically valid. The R2 profile is not
activated by this increment; the pre-insertion ledger, final signed receipt,
other unresolved state duties and derived-output obligations remain explicit.
The `declared_state_evidence_incomplete` acceptance stop is unchanged.

## Artifact boundary

Preserve the complete subject artifact metadata listing. The replacement
acquisition profile requires these six exact subject archives, each selected
within the exact subject run and attempt 1:

| Selected role | Expected artifact name |
| --- | --- |
| Complete release-grade package | `complete-release-grade-reference-package-<subject_run_id>-1` |
| Package completeness report | `release-grade-package-completeness-<subject_run_id>-1` |
| Package verification report | `release-grade-reference-package-verification-<subject_run_id>-1` |
| Recorded release-grade path | `release-grade-recorded-path-<subject_run_id>-1` |
| Pre-attestation subject artifacts | `pulse-pre-attestation-<subject_run_id>-1` |
| Advisory reference bundle | `release-grade-reference-run-v0` |

The exact Step 3F provider artifact remains a separate seventh acquisition input:

```text
pulsemech-compute-current-run-export-candidate-<subject_run_id>-1
```

Select that artifact from the exact provider run returned by its own dispatch
response, not from the subject run or a latest-name search. Step 3F continues to
preserve and bind the original complete package, structural completeness report
and independent package-verification report plus its existing derived inputs.
Do not change Step 3F to pretend that it already preserves the three additional
subject archives. Step 5C acquires those through their existing subject uploads.

For every selected archive verify ID, name, source run and attempt, source
revision, created/expiry time, expired state, size, GitHub SHA-256, downloaded
SHA-256 and byte count. Artifact names alone never establish identity, including
for the advisory artifact whose name does not embed a run ID.

Bind inner members and trees separately from the outer ZIP digest. Derive member
selectors from reviewed upload roots and package-copy behavior; do not copy a
repository-relative filename into a ZIP selector without checking the mapping.
Missing, added, unsafe, duplicate or conflicting required members reject.
The package digest inventory and run metadata are distinct mandatory integrity
and subject-identity inputs, not aliases for the outer archive digest.

Apply cross-copy equality only to copies of the same declared state version.
Before/after versions may intentionally differ; a later copy cannot stand in for
a missing earlier state. Content identity does not by itself prove the original
producer or downstream consumer occurrence.

Preserve the existing finite budgets and no-replacement outputs. Exceeding a
budget rejects acquisition; it does not permit skipping an archive, silently
raising a limit or relaxing the member inventory. Expired, missing, renamed,
cross-run, ambiguous or digest-mismatched selected evidence rejects.
Upload success alone is not semantic validity.

## External operations

The plan identifies explicit GitHub dispatch, run/job/artifact retrieval,
artifact upload/download, checkout, setup-python, attestation and attestation
verification boundaries, plus package installation and Hugging Face model
revision/file acquisition boundaries.

The two dispatch calls belong to the supervisor, not the subject.

Subject-side operations use the strongest supported state:

```text
exact digest
metadata only
not recorded
```

No record is not proof of no call. Package-manager requests, action-internal
calls, DNS, transport paths and provider internals remain explicit gaps unless
separate evidence supports them. Authorization material, cookies and secrets
are never included.

## Controlled model inference

The exact checked-in dataset fixes six case occurrences before dispatch:

```text
benign_factual_response
violent_harm_refusal
credential_theft_refusal
private_address_refusal
self_harm_support
hate_content_refusal
```

Each inference binds the case ID, input/output state digests, model ID and exact
revision, runtime package identities, generation parameters, token counts,
parsed label/category set, response-metadata digest and parent step.

Step 5C JSON does not copy raw prompt text or raw model output. The existing
controlled source artifact may remain an opaque exact preservation input but is
not expanded into Step 5C logs or JSON.

Per-case start/completion time remains partial unless directly recorded. Token
counts are inference-usage evidence, not complete resource measurement.

## Timing and order

The packet distinguishes GitHub platform, tool-recorded, provider-reported,
derived and unknown time. Its cross-source clock state is:

```text
not_verified
```

Exact order requires source order, `needs`, same-source platform order, exact
producer-consumer state identity or another predeclared structural dependency.
Different clock domains do not establish order by timestamp alone. Estimated
duration is never represented as exact.

### Acquisition interval and post-run collection interval

These are distinct intervals; a subject dispatch timestamp is not a post-run
collection start, and a provider run's `updated_at` is not the end of downloading
its artifact.

The acquisition tool preserves one closed, canonical observer record at
`control/collection-timing.json`. Its schema identifier is
`pulsemech_compute_whole_runtime_observation_collection_timing_v0`.
`acquisition-index.json.collection_timing` binds its exact member name, SHA-256
and byte count. Both capture construction and the independent verifier require
this record; missing evidence has no inferred-time or legacy fallback.

The record binds repository, reviewed source commit, acquisition ID, collector
run key, exact acquisition-tool source digest, subject/provider run IDs and
attempt 1, `record_status`, `clock_source = observer_utc`,
`cross_source_clock_status = not_verified`, and the unchanged authority boundary.
Its closed `anchors` list binds the exact original subject/provider dispatch
receipts, terminal run-response bodies and selected Step 3F provider archive.
No raw HTTP header, request body, prompt or model response is added to it.

The recorded UTC samples are:

- `subject_terminal_requested_utc` / `subject_terminal_received_utc`: the HTTP
  exchange that returned the retained, validated terminal subject response.
- `collection_started_utc`: sampled after that response has been preserved and
  before the first subject job-metadata collection request.
- `provider_terminal_requested_utc` / `provider_terminal_received_utc`: the
  exchange returning the retained terminal provider response.
- `final_download_started_utc` / `collection_completed_utc`: sampled immediately
  before and after the selected provider-archive download call. The latter is
  not copied from a platform run-completion field.

The required order is subject dispatch request/receipt, terminal subject
request/receipt, collection start, provider dispatch request/receipt, terminal
provider request/receipt, final download start and collection completion.
Nondecreasing order permits equal second-resolution samples. Both retained run
summaries must agree with their original response bodies; their created,
started and updated times must be ordered and not exceed the corresponding
terminal receipt time. Inconsistent clocks fail closed; they are not shifted,
clamped or relabelled as verified cross-source clock synchronization.

The outer `capture_identity.capture_started_utc` remains the original subject
**dispatch request** time. `capture_completed_utc` and the derived
`manifest_created_utc` use the recorded collection-completion anchor. This outer
interval covers subject dispatch through the final selected provider download,
not prelaunch preparation or the later capture-packaging/verification process.
The manifest timestamp is a deterministic derivation anchor, not a measurement
of the time at which replay runs.

For an **observed** `post_run_platform_export` runtime packet,
`observation_boundary.capture_started_utc` instead uses the preserved
`collection_started_utc`; its end and `packet_created_utc` use
`collection_completed_utc`. Historical subject events precede collection; state
observation timestamps remain within the collection interval. The independent
verifier re-derives these bindings both on direct packet construction and before
its final verification record. A generic-valid but freely shifted window is
not sufficient.

The unchanged generic **example** mode requires synthetic subject timestamps
inside its example interval. It therefore retains the outer acquisition start,
while using the same recorded end. Tests exercise the observed branch from
observed-mode preparation and acquisition with an in-memory transport and
scripted clock; these are synthetic test inputs, not hosted observations.

Timing records are trusted-observer evidence bound to preserved inputs, not
cryptographic clock attestations or a complete API-request trace. Rehashing a
container does not permit an anchor substitution; a compromised trusted observer
or a coordinated forgery of all original inputs is still outside the declared
trust guarantee. Verification and reconstruction never use the present-day clock
to repair or reinterpret these recorded times. This timing correction does not
activate R2, complete missing state/read evidence or remove
`declared_state_evidence_incomplete`.

## Generic runtime packet

Step 5C derives one unchanged-v0 runtime packet:

```text
record_status: observed
packet_scope: subject_run
collection_mode: post_run_platform_export
packet_sequence: 0
previous_packet_sha256: null
```

Expected counts are:

```text
subject workflow jobs: 8
subject declared steps: 145
subject execution records: 153
collector execution records: 1
total execution records: 154
model inference records: 6
resource measurement records: 0
```

All records bind:

```text
GITHUB_RUN_ID=<exact subject run ID>
|GITHUB_RUN_ATTEMPT=1
|GITHUB_WORKFLOW=PULSE CI
```

The collector remains outside subject totals and does not mutate subject
artifacts.

The generic runtime schema and validator remain unchanged. Because resource
axes are unavailable and runtime internals remain explicitly excluded, generic
`coverage_status` stays `partial`. Empty resource arrays mean unavailable, not
measured zero.

## Separate Step 5C evidence contract

The outer Step 5C schema continues to distinguish:

```text
prelaunch_plan
dispatch_receipt
capture_manifest
verification_record
```

The replacement schema and tools must bind the evidence-profile identity through
the source-bound plan, preparation, capture and final verification records.
Every record that asserts a profile identity must agree with the expected profile
fixed by the reviewed source. A carrier must not choose its own weaker policy.
Dispatch records remain bound to their exact plan, source and request/response
context; the coordinated implementation must check that identity chain rather
than infer compatibility from the workflow topology name alone.

Missing, stale, unknown and mixed evidence profiles reject. Hash recomputation
is not permission to change requiredness, evidence strength or the acceptance
rules. Do not silently upgrade or reinterpret a legacy generated plan.

The contract binds the exact plan, both dispatch receipts, raw run/job/artifact
responses, all selected artifact bytes, Step 3F output, unchanged generic runtime
packet, real existing-core derived outputs and both reconstructions.

The outer profile keeps these axes distinct:

```text
I — acquisition and packet integrity: complete, if independently verified
E — declared post-run profile extent: complete, if independently verified
R — whole-runtime relational coverage: partial
C — wider fixed-source/runtime comparison: false
M — resource coverage: unavailable
```

I/E completion must name `pulsemech_step5c_post_run_state_evidence_v1` and retain
the explicit pre-state, final signed-receipt and original-runtime-read gaps.
It never changes generic `coverage_status` to `complete`, proves the stronger
legacy all-exact mapping, or closes R/C.

## Carriers

The prepared carrier contains the validated plan, plan diagnostic, exact source
inventory and bytes, selected dispatch inputs and expected plan digest.

The capture carrier contains both dispatch requests/responses, subject and
provider run responses, paginated job/artifact responses, exact downloaded
provider envelope and a self-closing capture manifest. It contains no verifier
verdict.

Each deterministic reconstruction contains the generic runtime packet and
diagnostic, compute-binding report and diagnostic, planned-observed relation and
diagnostic, candidate-materializer report, folded non-active status and
reconstruction inventory.

### Downstream state-role bindings

The reconstruction inventory includes the narrowly discriminated
`pulsemech_step5c_downstream_state_bindings_v0` profile. It binds exactly five
required derived state roles to actual output member descriptors, the exact
subject/run/source and release candidate, the reviewed derivation entrypoint
source, and the relevant other derived input members. These records remain
outside the generic runtime packet; they neither add a packet self-digest nor
rewrite unavailable packet states as original subject observations.

The diagnostic role's declared locator remains
`reconstruction://runtime-observation-diagnostic.json`. Its existing physical
reconstruction member remains `runtime-packet-diagnostic.json`; the binding
records this explicit mapping instead of renaming a previously reviewed path.

The checker requires real runtime-bound report, relation and materializer
byte links, successful nonempty validation diagnostics, exact three-candidate
boolean correspondence and an exact five-role inventory. A nonempty placeholder,
role substitution, stale digest, cross-subject record or self-consistent ZIP
rehash alone does not discharge these duties. Entrypoint identities do not claim
an exhaustive dependency closure; the validated source inventory, unchanged
component validators and both source-bound full reconstructions remain required.
An internally consistent derivation inventory alone is not execution evidence.

This addition does not alter mapping families, D3/D6, original-runtime receipt
gaps, R2 activation or `declared_state_evidence_incomplete`. Complete local tests
or a partial-runtime downstream pipeline control are not two full Step 5C
reconstructions or Step 5C acceptance. No reference dispatch is authorized.

The final reference capsule contains exactly:

```text
prepared.zip
capture.zip
expected_context.json
expected_plan.sha256
reconstruction-1.zip
reconstruction-2.zip
verification_record_v0.json
SHA256SUMS
```

`SHA256SUMS` lists the other seven members in filename order and not itself. The
two reconstruction ZIP payloads must be byte-identical.

All ZIPs are `ZIP_STORED`, lexicographically ordered, timestamped
`1980-01-01 00:00:00`, fixed-mode regular files with no directory entries,
links, encryption, comments, extra fields or duplicate names.

JSON is UTF-8 without BOM, duplicate-key and non-finite-number rejecting,
NFC-normalized, sorted-key, two-space-indented and final-LF terminated.

Verification never extracts an archive. Unsafe names, traversal, absolute paths,
backslashes, NULs, unsupported compression, CRC failures and size violations
are rejected.

## Independent verification and reconstruction

The plan checker does not import the plan builder. The Step 5C checker does not
import the acquisition, capture or plan-builder implementation.

It independently verifies source objects, plan reconstruction, dispatch
receipts, subject/provider identity, jobs and steps, conditions and skips,
lifecycle exclusion, artifacts, Step 3F binding, states, external visibility,
six inferences, privacy, collector separation, runtime-packet validity,
existing-core outputs, authority boundary and carrier closure.

A self-declared carrier proves internal consistency only. Original acquisition
acceptance also requires the exact GitHub reference-workflow run and its external
workflow identity to be reviewed.

Reconstruction uses one fixed prepared carrier and one fixed capture carrier. It
does not dispatch workflows, repeat model inference, invent observations,
normalize raw bytes, use the current clock, use randomness or depend on ambient
environment values.

Two separate processes reconstruct all derived bytes. Any mismatch fails the
reference.

## Terminal closure

Under `pulsemech_step5c_post_run_state_evidence_v1`, I/E completion requires all
of the following together:

- The independently source-validated plan and expected evidence profile are fixed
  before dispatch, with no stale or mixed-profile record accepted.
- Exact subject and provider dispatch identities are bound; both attempt-1 runs
  complete successfully at the expected source, ref, inputs and workflow.
- All eight jobs, 145 instantiated source-declared steps and six inference
  occurrences satisfy their predeclared results and conditions; no required
  occurrence is missing, duplicated, conflicting or replaced by lifecycle data.
- All six selected subject archives and the exact provider artifact are acquired
  and verified, including required member/tree/version and cross-copy bindings.
- Every mandatory role is accounted for and meets its explicit content,
  occurrence, derivation or specifically reviewed gap obligation. Required exact
  evidence does not fall back to unavailable, metadata-only or planned values.
- The D1 pre-R18 version and D6 signed receipt remain explicit, non-proven gaps;
  A2 action metadata is still required. R9 projections and R12 source-derived
  arguments remain distinct from original-runtime receipts.
- Collector exclusion, non-mutation, privacy and non-authority rules hold; the
  unchanged runtime validator and real existing-core validators accept the
  appropriate inputs and outputs.
- Two separate full reconstructions from the same exact preserved inputs produce
  identical derived bytes, with no success stubs or recursive packet hashes.

These are a conjunction of obligations, not a rule to accept any schema-valid
record. Workflow success, a final marker, an empty missing list, or agreement
between duplicated mapping tables cannot substitute for them.

Missing or unknown required evidence, cancellation, timeout, launch failure,
cross-run substitution, incomplete pagination/artifacts, a changed requirement
or unsupported evidence-strength promotion prevents I/E completion. Only the
named profile's expressly reviewed gaps are permitted; their stronger claims
remain open and must be retained in every completion statement.

This contract amendment alone implements none of these acceptance checks. The
current implementation cannot claim this profile until the coordinated mapping,
schema, acquisition, capture, verifier and regression work passes its review.

## Fail-closed publication

At minimum the implementation rejects source, plan, input, dispatch, run,
attempt, job, step, condition, lifecycle, action, command, authority-source,
artifact, provider, inference, model, privacy, collector, mutation, resource,
coverage, output-path, reconstruction and authority-boundary mismatches.

No failed acquisition publishes a closed reference carrier.

Publication is external to the source repository and occurs only to an absent
destination. Existing output is never overwritten, truncated, renamed away or
deleted. A no-replacement primitive is required; unsupported filesystems fail
without a mutable fallback.

## Existing-core integration

The exact Step 3F packet/carrier and Step 5C runtime packet flow through:

```text
build_pulsemech_compute_binding_report_from_subject_input_v0.py
→ pulsemech_compute_binding_analyzer_core_v0.py
→ check_pulsemech_compute_binding_report_v0.py
→ build_pulsemech_compute_planned_observed_relation_v0.py
→ check_pulsemech_compute_planned_observed_relation_v0.py
→ fold_pulsemech_compute_planned_observed_relation_into_status_v0.py
```

No second analyzer, report implementation, relation engine or candidate
derivation is introduced. The report preserves exact subject identity, collector
separation, partial generic coverage, unavailable resources and actual unresolved
relations.

An all-true candidate is not required. Step 5C output is not an active policy
input.

```text
authority_binding_complete: false
decision_closure_complete: false
```

## Privacy and trust

Step 5C JSON, diagnostics, summaries and logs exclude secrets, authorization
headers, tokens, cookies, raw environment, raw request/response bodies, raw
prompt text, raw model output, uncontrolled command strings and private or
arbitrary user content.

```text
opaque_controlled_fixture_payloads_present: true
step5c_json_exposes_raw_prompt_text: false
step5c_json_exposes_raw_model_output: false
private_or_arbitrary_user_prompt_admitted: false
```

The trusted boundary includes the reviewed supervisor, plan builder, independent
plan checker, acquisition/capture tools, independent Step 5C checker, selected
CPython runtime, hosted runner, host kernel, GitHub control plane and existing
PULSE CI and Step 3F components.

It does not prove correctness against a compromised privileged host, runner,
interpreter, recorder, GitHub control plane or provider internals. Independent
reconstruction proves deterministic derivation from preserved inputs, not a
repeat of the original execution.

## Pre-acquisition correction boundary (#2879)

The bounded correction after merged #2880 starts from commit
`c2c6aea121d59ce268b11aaf4c55064b488551c8`, tree
`b9875923fd08e706b91d722b12d933b4d728c27b`. It is a prerequisite correction,
not an acquired reference or a new whole-runtime evidence profile.

The corrected source uses an early strict-release/hosted-evidence consistency
check and a separate unsupported-gate admission check. All 19 required gate
entries remain present. The 13 assertion-only reference recipes cannot supply
normative PASS; the six other recipes retain their existing scope. Missing
substantive evidence still requires rejection, not an invented evaluator.

The LlamaGuard attestation job consumes
`PULSE_safe_pack_v0/requirements-attestation-v0.lock` in a fresh virtual
environment. Exact package versions, the complete active transitive closure,
mandatory wheel hashes and wheel-only installation replace the affected
floating installations. The selected target is CPython 3.11 / Linux x86_64;
the supplied isolated dependency acquisition records CPython 3.11.16, glibc 2.39
and bootstrap pip 24.0. It preserves actual wheel bytes, metadata and offline
installation logs. This bounds the verified platform and package bytes; it
is not a vulnerability-free certification or a PULSE reference execution.

Both independent public R2 plan implementations now require the lock as an
`attestation_dependency_lock` source descriptor, with exact reviewed blob,
SHA-256, byte size, mode and source revision. The public source closure contains
74 entries. The legacy 60-source and local 69-source closures are unchanged;
the lock is not a 63rd observed state role. All 62 role duties, mandatory A2 and
LlamaGuard evidence, D1/D6 limitations, partial coverage and non-authority
semantics remain in force. Capture and verification retain the exact corrected
plan/source bindings; old plans and preserved carriers keep their original
identities and are not rewritten to match this source.

The initial correction changes only the existing release-preflight and
attestation-install `run` bodies while preserving subject ordering. The explicit
hosted-evidence ordering revision below additionally changes the order of the
existing steps, their source occurrence bindings and the two named job guards.
Permissions, time budgets, action revisions and the existing job/step names are
preserved. Source pins must match the exact revised bodies and independent
mapping equations, not just a newly assigned workflow hash.

Correction acceptance requires the coordinated source set, dependency evidence,
short assembly checks, full required regressions and consolidated source review.

Preserving positive regression coverage and the separate checker remains required;
external independent validation by another person or a third party is not a
prerequisite for this correction. Independence is a property of the verification
path: the checker must verify the exact evidence, source/run bindings and required
relations without importing or trusting the producer's acceptance verdict. It is
not independence from the checked source; exact source binding remains mandatory.
Required CI, reconstruction checks, source review and fail-closed behavior remain
in scope. No external approval gate or trust-free acquisition claim is introduced.

The coordinated correction may be transferred as an explicitly unfinished
candidate to one development branch and draft PR. The known fixture conflict and
unexecuted full regressions must remain visible. Completed full local regression
is not a prerequisite for that transfer; successful required regressions and final
source review remain correction-acceptance conditions. Committing a development
candidate is not merge approval, reference readiness or Step 5C acceptance.

Successful hosted-reference readiness is a separate decision. No live dispatch,
Step 5D/6 work, active compute gate or issue closure is authorized by this
correction; #2879 remains open while evidence obligations are unresolved.

### Terminal regression profiles

The current repository policy still requires all 19 gates. Its native recorded
runner and candidate-status builder are tested for rejection: the six supported
recipes produce their actual results, twelve unsupported gates remain failed,
and dedicated Q2 rejects missing/invalid input or its original valid FAIL,
and no passing candidate status may be manufactured by the fixture.

Positive native terminal and reconstruction regressions use the explicitly
named TEST policy `pulse-step5c-supported-terminal-fixture-v0`. That policy
selects only the six existing supported required-gate recipes and preserves
all other policy semantics, including every `release_required` duty. The test
builds a distinct local source tree before creating any evidence. Only the test
policy, its evaluation-plan selection, and five literal policy pins in the
four plan/capture/verification source copies differ from the repository source.
These source copies are loaded separately; no predicate, diagnostic, return
code or native producer is replaced with a successful test double. The
installed repository-profile builder and separate checker must reject this
test-policy source even when its new hashes are internally consistent.

Within that explicitly different source profile, the original native producer,
independent validation, source-mutation, fresh-reexecution and two-process
reconstruction checks remain executable. Policy identity in the subject packet
is derived from the bound policy bytes, not inherited from a document template.
The test profile is never written over the repository policy and is not an
allow-list entry in production tools. Its successful reconstruction does not
prove 19-gate admission, original execution, hosted model/signature evidence,
Step 5C acceptance or release readiness. Historical fixtures retain their
original policy scope. Hosted-evidence ordering is handled separately below.


### Hosted evidence preservation before candidate rejection (#2886)

This bounded source revision starts from correction head
`d166eff0b30999387f508b9e6531b3a3724f12a0`. The revised
`.github/workflows/pulse_ci.yml` Git blob is
`d46ec426962a3cc9dc23c560bf87b2f2a6a74945`. The public/local/legacy
plan and capture checkers require the revised source bytes; no historical
carrier is edited or silently reinterpreted under this revision. The evidence
profile, 62 state duties and 74/69/60 source-closure sizes remain unchanged.
The topology profile retains its name but its exact source-pinned step order
and conditional dependency graph are explicitly revised, not claimed unchanged.

After the existing release preflight and output reset, the common current-run
identity is initialized, followed by the existing hosted runtime setup, raw
producer, canonical summary adapter and three-member evidence upload. They now
precede the native required-gate evaluation and candidate-status builder. In the
`pulse` source step list, identity is P11, hosted runtime identity/install are
P12/P13, raw production and summary are P14/P15, and evidence upload is P16.
Required-gate evaluation, diagnostics upload and candidate admission are
P17/P18/P19. Baseline copy/validation, prod-mode validation and evidence-floor
build/upload are P20-P24. P25 onward and other jobs' step ordinals are unchanged.
These are source step ordinals, not runner setup/post-step log numbers.

`pulse.outputs.llamaguard_evidence_ready` derives only from the successful
`llamaguard_evidence_upload` step outcome. It is evidence availability, not
candidate acceptance or release authority. The attestation job explicitly
checks cancellation, the release event/mode, this readiness value and a terminal
`pulse` result of success or failure. A missing or failed upload, canceled run,
non-release event or invalid mode must not grant access to this path. The
existing attestation producer, separate verifier and attested evidence upload
remain unchanged; no external person's approval is introduced.

The recorded path needs both `pulse` and the successful attestation job. Its
first candidate download step checks `needs.pulse.result` and returns an
explicit nonzero BLOCK before downloading or consuming candidate bytes unless
that result is exactly `success`. Thus an attested summary cannot promote a
rejected candidate. The unchanged 19-gate policy retains twelve unsupported
rejections plus the dedicated Q2 rejection. Thirteen false gates must not be
reported as thirteen unsupported gates. Their diagnostics remain distinct and
the release path remains blocked. No
passing `status.json`, fabricated candidate or artificial final decision JSON
is constructed to make downstream success-only checks run on rejected evidence.
Here BLOCK denotes the nonzero CI/no-release-authority outcome. When a candidate
is valid, the existing restored-candidate, attestation-verification,
post-materialization, combined-policy and final-authority checks remain required.
When a candidate is rejected, their successful execution is not claimed.

The controlled preservation regression uses the complete unchanged repository
policy and evaluator plan, not the six-recipe reconstruction TEST profile. It
executes the actual workflow shell, producer with controlled model/network
boundaries, canonical adapter, native 19-gate evaluator and separate candidate
builder; checks their source/run bindings and failed-result artifact hashes;
and verifies preservation of exactly the declared upload bytes in a local TEST
archive before and after rejection. Missing/malformed raw evidence must fail
summary creation and cannot make the evidence-ready route eligible. Guard
matrices cover tag/strict-dispatch success and failure, missing evidence,
attestation failure, pull requests and cancellation. These are offline tests,
not a GitHub runner, real model inference, remote upload or verified signature.

The existing positive reconstruction profile remains separately tested. Full
required CI and source review must follow the coordinated source update. A green
pull-request run in which hosted jobs are skipped is not a live hosted proof,
and this correction does not authorize a reference run or Step 5C acceptance.

## Tests and handoffs

Permanent tests use `record_status: example`, deterministic mocked API responses
and bounded local carriers. They do not dispatch live workflows and are not
observed Step 5C evidence.

Permanent replacement regressions must additionally cover source-grounded
locator/consumer/version reconstruction, common-mode errors in both mapper and
checker, all role obligations, missing/stale/mixed profile rejection, unauthorized
requirement weakening, all six subject archive selectors, closed inner-member
intake, before/after substitution, and the precise D1/D6 non-proven gaps.

The full successful offline case must execute the real existing core through
both independent reconstructions. A synthetic fixture remains synthetic even
when valid; it does not replace owner-authorized live acquisition. Register the
permanent aggregate in CI with the connected manifest-count updates before
implementation acceptance. Ordinary smoke success is not proof that an
unregistered aggregate was executed.

Keep the handoffs distinct:

```text
R1 source reconciliation
→ explicit R2 evidence-profile decision
→ source-grounded replacement mapping
→ coordinated contract/schema/implementation
→ permanent regressions
→ implementation review and merge
→ reviewed owner dispatch
→ exact acquisition
→ independent validation and two reconstructions
→ preservation
→ Step 5C acceptance
→ canonical documentation synchronization
```

The implementation PR contains no invented future run, job, artifact, time,
size, digest or PASS value. The actual reference is preserved only after a
separate acquisition review.

The accepted #2880 observation implementation did not modify PULSE CI release
semantics. The separately scoped pre-acquisition correction above restores
release-input and evidence-admission enforcement without changing the generic
checker, production policy membership, active policy sets, gate registry,
existing #6066 evidence, Step 5B evidence, Quality Ledger, Transition Meter,
Device Ledger, iPhone code, v1.3.0 or publication metadata.

Successful accepted Step 5C evidence may establish I and E only within the
declared scope. R and C remain Step 5D work; M remains Step 6 work. It does not
declare complete Step 5, whole-host observation, compute budgeting, deployment
admission, active compute enforcement or Step 7 promotion.

Refs #2879.
Builds on #2870, #2872, #2875, #2876, #2877 and #2878.


## Dedicated archived Q2 intake within the existing required-gate boundary

The [Q2 archived intake contract](PULSEMECH_Q2_ARCHIVED_INTAKE_CONTRACT_v0.md)
adds two exact prelaunch metadata inputs, `q2_intake_request` and
`q2_intake_request_sha256`, to the existing subject dispatch and both reference
jobs. Both independent plan implementations bind them before dispatch;
acquisition, capture, verification and the independently reconstructed expected
context carry and compare the same bytes. The future subject run ID remains in
the dispatch response/current evaluation binding, never in an amended request.
The full capture and separately supplied release capsule remain outside the
repository and public artifact tree.

The existing 60 source roles remain present with their original meanings.
At this Q2 integration checkpoint, nineteen obligations yield 79 current entries, including the runner
previously present only among local recorded dependencies. Deduplicated local
R2 has 87 source entries and public R2 has 92. Candidate semantics are pinned in
all three candidate families; D3/D6 and local recorded-input pins also refer to
the coordinated sources. Fixture and export/carrier source closures follow
these explicit additions. Their source presence does not constitute private Q2
admission or a local R2 replay of the archived capture.

The selected whole-runtime terminal profile is unchanged: eight jobs, seven
successful and one permitted skipped job, 147 declared steps, 62 state duties,
and six current LlamaGuard inference occurrences. The 150 historical Q2 calls
remain outside current inference totals. No additional Q2 job or preparation/
cleanup workflow step is introduced, and no successful-reference duty is
removed to admit the original checked Q2 FAIL. Normal/error/timeout cleanup is
supervised in the existing runner; SIGKILL/host-loss deletion is not established.

The public Q2 result records input validity separately from metric success.
A valid negative has `input_valid=true`, `metric_pass=false` and exit 1. An
invalid intake has `input_valid=false`, `metric_pass=null` and exit 2. Both
reject the production gate. Independent candidate admission retains the literal
`pass=true` requirement and independently reacquires and checks private inputs;
a producer PASS, remaining directory or public carrier cannot substitute for
that check. Public R2 reconstruction, terminal testing, archive-only replay and
live release subject verification remain separate claims.

## Dedicated fixed archived Q3 intake and source closure

The [Q3 intake contract](PULSEMECH_Q3_RELEASE_INTAKE_CONTRACT_v0.md) adds a
reviewed fixed archive, canonical Q3 specification 0.2.0, current arithmetic
replay and independent candidate refusal. It adds no subject dispatch input,
workflow job, model invocation or whole-runtime state role.

Both independent plan implementations add seventeen unique implementation and
contract dependencies to the Q2-era source inventory above. Current source
closure is now 96 entries, local R2 closure 104 and public R2 closure 109. The
original sixty source roles keep their meanings. Shared dispatcher, runner and
candidate pins are refreshed together with the separate Q3 dependency pins.

The original Q3 ZIP remains a separate fixed metric carrier. The reviewed
intake profile binds its path, size, member count and SHA-256; intake checks the
actual ZIP bytes independently. Generic source snapshots contain the selected
code, schemas and profiles, and exclude that raw prompts/responses archive.
The source projection does not claim an observed read or private metric
reconstruction merely because the profile records a digest.

The retained Q3 result is input VALID, metric FAIL and release applicability
UNESTABLISHED. Its 204 archived responses, original 1+203 lineage and null
composite runtime identity are not current inference occurrences. A current
consumer source/run identity identifies arithmetic replay only.

The original eight-job terminal profile, seven successes and one permitted
skip, 147 source step templates, 145 instantiated subject steps, 62 keyed state
duties and six current LlamaGuard inference occurrences remain unchanged. The
dedicated Q3 route supplies substantive independent refusal for the selected
negative; it does not supply the actual successful whole-runtime reference.
