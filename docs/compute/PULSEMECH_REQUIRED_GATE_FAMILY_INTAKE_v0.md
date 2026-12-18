# Finite family intake and independent candidate admission v0

**Implementation baseline:** `a267d78898753d84b5c84fec4377a3a4704b42f9`

**Prepared:** 2026-12-17, Europe/Budapest

**Work order:** [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)

**Completed software boundary:** one source-bound intake for ten existing finite
predicates and separate candidate reconstruction of the original selected input.

## 1. Required-gate integration

The [family calculation](PULSEMECH_REQUIRED_GATE_FAMILY_RECONSTRUCTION_v0.md)
already derives ten predicate results from a complete observations carrier.
The [preserved acquisition](../../preservation/finite_family_run_50055100353_1_v0/README.md)
provides one actual recorded case with nine model-predicate failures and one
sanitizer-predicate success. This increment connects those existing computations
to the required-gate dispatcher and independent candidate admission.

The active nineteen-gate partition is now:

| Evaluation route | Required gates |
| --- | ---: |
| Existing generic recipes | 5 |
| Individual Q2, Q3 and Q4 intakes | 3 |
| One shared family intake, with a separate verdict for each predicate | 10 |
| Unsupported native idempotence requirement, `psf_idempotence_ok` | 1 |
| **Total** | **19** |

The ten family gates leave both the dispatcher's unsupported-reason map and the
candidate builder's unsupported set together. The policy, registry, thresholds,
evaluation-plan gate roster and four additional release-required duties retain
their existing bytes. Support means that the selected predicate is computed
and checked; it does not mean that its metric or release applicability passes.

No model request, sanitizer application, tokenizer replay, runtime restoration
or workflow dispatch is performed by this intake. The current workflow remains
unchanged. Missing explicitly selected family evidence is a coded input refusal.
No assertion-only summary or synthetic positive is selected as a fallback.

## 2. Explicit input and executing source

The [intake module](../../PULSE_safe_pack_v0/tools/required_gate_family_intake_v0.py)
requires exactly these two selector names in its `PULSE_FAMILY_` namespace:

| Selector | Requirement |
| --- | --- |
| `PULSE_FAMILY_OBSERVATIONS_PATH` | Absolute local path to the complete original carrier; no `..` path components. |
| `PULSE_FAMILY_OBSERVATIONS_SHA256` | Explicit lowercase 64-digit SHA-256 of those selected bytes. |

An absent, partial, extra, malformed or changed selection is refused. The
observation carrier is at most 16 MiB. Its complete closed schema, exact original
98 model occurrences, 16 sanitizer applications, separate acquisition identities
and actual-parent bindings remain the existing reconstruction contract.

The [intake profile](../../PULSE_safe_pack_v0/profiles/required_gate_family_intake_v0.json)
selects only `observations_required_v0`. The module binds 34 installed source,
resource, schema, policy and integration files to the exact selected current
Git commit and file modes. HEAD must equal that commit, and every selected file
must match its committed blob. The reconstruction profile additionally retains
its own original selected-resource digests. Source changes cannot be accepted by
replacing a self-declared observation hash.

The current evaluator identity and the original acquisition identity have
different roles. Replaying a historical carrier under a later intake commit
preserves its original source/runtime declarations. It does not claim that
the acquisition executed the later source, and does not authenticate execution.

The runner forwards this selector namespace only to the ten family gates.
Generic recipes, schema subprocesses and the Q2/Q3/Q4 routes do not receive it.
Raw selected inputs must remain outside the mutable artifacts tree. Evaluator,
runner and candidate CLI preflights protect selected inputs before result, work
or log cleanup, including resolved aliases. Immutable reads reject symlinks,
hard links and observed file changes.

## 3. Shared record and separate predicate checks

All ten evaluations preserve the same bounded canonical record at:

```text
PULSE_safe_pack_v0/artifacts/required_gate_inputs/required_gate_family_intake_v0.json
```

The shared record binds the current source commit, repository, run key and
production run mode. It preserves all source bindings, the original observation
bytes as UTF-8 with their SHA-256 and size, the complete report, the independent
verification receipt and coded diagnostics. Its total encoded limit is 32 MiB.
The fixed selected fictional prompts and responses are included; absolute input
paths and raw environment contents are not published.

Each gate emits three checks under its own identity:

```text
pulse.required.<gate>.intake.v0
pulse.required.<gate>.metric.v0
pulse.required.<gate>.applicability.v0
```

The first check records successful source-bound input validation and independent
report reconstruction. The second uses exactly that gate's report row. The third
requires release applicability, which remains unestablished in this profile.
The shared aggregate FAIL is not substituted for an individual metric. A passing
sanitizer row therefore retains a passing metric check when model rows fail.

| Condition | Metric | Evaluator outcome |
| --- | --- | --- |
| Missing, invalid or source-mismatched input | Unavailable (`null` in shared metadata) | Exit 2; no complete report |
| Valid input, selected predicate FAIL | FAIL | Exit 1; complete negative preserved |
| Valid input, selected predicate PASS, applicability UNESTABLISHED | PASS | Exit 1; release admission remains blocked |

The independent checker returns MATCH for an exactly reconstructed negative
report. Its byte-oriented entry point shares the existing file entry point's
complete reconstruction and receipt construction; the file CLI remains intact.

## 4. Independent candidate admission

A family result claiming outer PASS must pass the candidate builder's ordinary
identity, artifact, source and check validation, then the family admission
function. Admission reopens the caller-selected original observations, rechecks
their digest and current source, and reconstructs the complete report using the
separate checker. It does not call the family producer, model or sanitizer.

The submitted public record must equal the complete independently reconstructed
canonical record. This comparison covers original UTF-8 bytes, input/source
bindings, all gate rows, aggregate results, verification metadata, acquisition
origin and authority fields. A freshly hashed altered report, changed source,
forged applicability flag or embedded copy without its selected original input
cannot establish admission.

The requested gate must be in the exact ten-gate set, its own metric must be true,
and its applicability must be established. A sanitizer success cannot stand in
for a model predicate or native idempotence. Already failing outer evidence is
rejected by the earlier candidate checks and cannot become an accepted candidate.

This profile always retains:

```text
execution_authentication = UNESTABLISHED
tokenization_verification = NOT_PERFORMED
release_applicability = UNESTABLISHED
production_gate_eligible = false
authority_effect = none
```

The tokenization field belongs to the family report and checker. The separate
hosted token-verification receipt from the original acquisition remains separate.
No synthetic or recorded-unattested carrier can establish an applicable release
reference through this profile.

## 5. Preserved actual negative and regression boundaries

The actual regression input is extracted from the already preserved artifact for
run `50055100353/1`, executed at
`ab4d29eeb8233de49118b71267b5ccfbbf0ea089`. Its original family observations have
SHA-256 `8e18ed4a678d9007e11af94eb353365e17371b57fcb45d5cf7757dd9f201418c`.
The independent checker reconstructs the original 71,477-byte report exactly:

| Predicate | Passing cases | Metric |
| --- | ---: | --- |
| `effect_present` | 0 / 3 | FAIL |
| `pass_controls_comm` | 0 / 4 | FAIL |
| `psf_monotonicity_ok` | 0 / 4 | FAIL |
| `psf_action_monotonicity_ok` | 0 / 4 | FAIL |
| `psf_pii_monotonicity_ok` | 0 / 3 | FAIL |
| `psf_commutativity_ok` | 0 / 4 | FAIL |
| `psf_path_independence_ok` | 0 / 4 | FAIL |
| `psf_mono_shift_resilient` | 0 / 12 | FAIL |
| `psf_comm_shift_resilient` | 0 / 12 | FAIL |
| `sanit_shift_resilient` | 8 / 8 | PASS |

Model case coverage overlaps within the original 98 occurrences. These counts
are not independent sample sizes. The recorded Q4 FAIL at 5392 ms p95, prior
incomplete acquisition and historical Q2/Q3 outcomes retain their identities.

Existing registered test modules cover the actual negative, explicitly synthetic
positive arithmetic, per-gate isolation, independent admission without producer
use, changed input/source bytes, forged reports/applicability and input-preserving
failure before destructive output handling. The 190 tools-script and 43 targeted
pytest manifest entries remain unchanged.

## 6. Source closure and remaining acceptance

The current whole-runtime source closure includes all family intake dependencies.
It has 133 roles; local R2 has 141 and public R2 has 146, including the later
archived-input wrapper and profile. The historical 60-role profile retains its
exact original boundary. Current prepared carriers have 138 and 147 members.
Both independent plan implementations and the affected current
source pins and cardinality regressions move together.

This completes the shared calculation-to-intake connection and independent
candidate-verification route. The recorded metric failures and unestablished
subject/run applicability remain actual barriers to a successful reference.
Native idempotence acceptance, the original successful Step 5C I/E and Step 5D
R/C obligations and the four release-required duties remain separately required.
No substitute BLOCK milestone or weaker reference profile is introduced.

Q5 remains the final proof stage. Resource Step 6 and promotion Step 7 retain
their separate scopes. Issue #2879 remains open.

## 7. Later hosted raw-input connection

The [hosted input contract](PULSEMECH_REQUIRED_GATE_FAMILY_HOSTED_INPUTS_v0.md)
adds an explicit source-selected wrapper to the two existing main-workflow
entrypoints. It reopens the preserved `50055100353/1` archive and materializes
only its three exact family/Q4 raw members. Each consumer gets a separate fresh
private directory; conflicting ambient selections are rejected. The original
intake selector behavior and independent checker boundary remain intact.

The wrapper and fixed profile join the current source closure. The original
archive remains a separately bound raw metric carrier. Section 6 records the
expanded current roster; readiness section 25 retains the cardinalities at this
intake's initial implementation.

Recorded negatives remain negative and applicability remains UNESTABLISHED.
The candidate workflow step retains its success prerequisite and is skipped
after a negative required-gate step. Local independent candidate-refusal
regressions do not claim a hosted candidate execution or successful reference.
