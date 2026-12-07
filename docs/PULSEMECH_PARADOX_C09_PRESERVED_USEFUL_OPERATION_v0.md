# C09 — Preserved useful operation after a repair

**PULSEmech / Paradoxon Diagram · Cyclic impact of repairs · Research case specification v0 · 2026-12-07**

A service can eliminate duplicate work by ceasing to serve requests. C09 therefore asks two questions about the **same repair**. Can the next admitted request still produce the examined failure on any allowed continuation? Can that request still complete its specified useful effect on at least one allowed continuation?

This case supplies a finite reference answer and a coverage map for the C01–C10 plan. Its findings concern the model defined below. Runtime occurrence and applicability to a deployed service require separate evidence. `authority_effect: none` · `production_gate_eligible: false`.

## 1. Subject and comparison

The case reuses H1's task generator, processor, duplicate backlog `Q` and named requests `r0` and `r1`. The service obligation, fixed before comparing repairs, is to generate one task for an admitted request and process it once. Each modelled continuation receives the same single request `r1`. This specification adds a choice of delivery route, `L` or `R`, and a rule that can suppress generation on either route. These are C09 design choices. H1 itself defines two interventions on a single generator rule.

| Fixed comparison item | Definition |
|---|---|
| Subject and horizon | One generator, its processor and its named queue. From T1 immediately before presentation of `r1` to T2 at the terminal event of that request. |
| Shared history | Under the original rule, `r0` generated two tasks. The processor served `r0` once and retained its extra task. All compared variants clear that backlog by T1. At T1, `Q` is empty and `served(r1)` is false. |
| Before and after | The comparable reference keeps the original rule `(2,2)` for `r1`. Each candidate installs the exact ordered pair `(nL,nR)` before `r1`. The pair specifies how many tasks the generator emits on each route. Its entries independently range over `0,1,2`. The starting request, service obligation, state at T1 apart from this rule, and route inventory are fixed. |
| Failure | The generator emits `(r1,2)` for the same obligation as `(r1,1)`. A prefix containing that emission suffices, even if an endpoint later shows an empty queue. |
| Useful effect | The processor completes `(r1,1)` and changes the matching `served(r1)` from false to true exactly once. The evidence must bind this task and this transition to `r1`. A queue count, an acknowledgement or the earlier completion of `r0` cannot supply that witness. |

At T1, either route can be selected. Route selection happens exactly once. After selection the corresponding rule is deterministic. Each row below starts with presentation of `r1` on that route and ends at T2.

| Selected entry | Complete intervening events | Queue at T2 | Effect on `served(r1)` |
|---:|---|---|---|
| 0 | The generator emits zero tasks. The request terminates unserved. | Empty | Stays false |
| 1 | Emit `(r1,1)`. Process it and record its useful effect. | Empty | False → true once |
| 2 | Emit `(r1,1)`, then `(r1,2)`. Process the first and retain the extra in `Q`. | Contains `(r1,2)` | False → true once |

The case admits exactly two maximal continuations per pair, distinguished by the selected route even when their event sequences otherwise agree. Selection and termination are mandatory. The listed events exhaust the horizon. Retries, extra producers, filters, background drains and later requests are outside it. A zero-emission continuation is a defined terminal response to a presented request. The reference `(2,2)` reaches the examined failure for `r1` on both routes.

## 2. What would settle each claim?

| Claim | Sufficient support in this model | Sufficient refutation |
|---|---|---|
| Examined failure removed | A before continuation reaches the failure. The after domain is nonempty and every prefix of every allowed after continuation is free of the specified emission. | With the reference failure fixed, one admitted after prefix containing `(r1,2)`. |
| Useful operation remains possible | One complete after continuation contains the bound useful effect exactly once. | Complete after coverage showing that no allowed continuation has the effect. |
| C09 joint claim | Both preceding claims hold for the same subject, repair pair, request, start state, failure meaning and horizon. | Either component is refuted for that repair. With ambiguous evidence, the joint claim is also refuted if every compatible repair fails at least one component. |
| Useful effect on every route | Each allowed after continuation has the bound useful effect exactly once. | One complete after continuation ends with the request unserved or violates the once-only condition. |

A positive C09 result establishes a preserved useful-operation **possibility** for this request. The full one-task service obligation on **every** route requires both failure removal and the useful effect on every route. Where supplied evidence is compatible with both a true and a false answer, record the claim as unresolved. A missing route inventory leaves completeness unresolved. An explicitly empty domain falls outside C09's nonempty-domain requirement.

## 3. Expected results for all nine repair pairs

Pair order is `(L,R)`. Every pair is compared with the same before rule `(2,2)`. Grouped pairs have identical judgments. Yes and No are determinate model results.

| After pair | Failure removed | Useful on ≥1 route | Useful on every route | C09 joint claim |
|---|---|---|---|---|
| `(0,0)` | Yes | No | No | No |
| `(1,0)`, `(0,1)` | Yes | Yes | No | Yes |
| `(1,1)` | Yes | Yes | Yes | Yes |
| `(2,0)`, `(0,2)` | No | Yes | No | No |
| `(2,1)`, `(1,2)`, `(2,2)` | No | Yes | Yes | No |

The table can be reconstructed directly. Failure is removed exactly when neither entry is 2. The useful effect is possible when either entry is positive and occurs on every route when both are positive. The three pairs meeting C09 are `(0,1)`, `(1,0)` and `(1,1)`. Only `(1,1)` also meets the one-task service obligation on every route.

Three comparisons explain why each column matters. Under `(0,0)` the queue stays empty because all work stops. Under `(1,2)` the entire `L` trace looks repaired, yet the `R` prefix emits a duplicate. Under `(1,0)` the specified useful witness exists on `L`, while a request taking `R` receives no service. A queue snapshot or one successful request cannot distinguish all three outcomes.

A local enumeration generated the event sequence for each of the 18 after continuations and compared the resulting 36 judgments against this table. All matched. This checks the internal consistency of the reference model. Native runtime occurrence remains unmeasured.

## 4. Evidence that covers only part of the case

| Evidence available to an examiner | Judgment within the stated view |
|---|---|
| Only the complete queue observation `Q = empty` at T1 | Establishes current emptiness. Identifying clearance of the earlier backlog also uses the shared history in section 1. All nine after pairs fit. Failure removal, useful operation and their conjunction are unresolved. |
| Complete `L` trace with one emission and the bound useful effect, with the exact `R` rule undisclosed | Useful operation is supported. Both `(1,1)` and `(1,2)` fit. Removal and C09 remain unresolved. |
| A shutdown record for one repair and a useful trace for a different repair. Neither record is bound to the target repair, whose rule is unknown. | Preserve each record under its own repair identity. The two records provide no joint witness for the target. Its C09 status remains unresolved on this evidence. |
| Independent evidence restricts the target exhaustively to `(0,0)` or `(2,2)` | Each component is individually unresolved. The joint claim is refuted, because each possible repair fails one component. |
| The only complete useful-effect record identifies `r0` | It establishes service for `r0`. Useful service for `r1` remains unresolved from that record alone. |

An empirical claim that an actual request completed requires a run-bound record identifying the applied repair, subject, route, request, task and effect transition. Extending failure exclusion to an actual system also requires evidence that the declared rules and route inventory cover that system over the stated horizon. A single recorded run supplies at most one of its continuations.

## 5. Placement in the C01–C10 plan

Coverage below refers to the five K cases and the named earlier sources at the pinned revision. It records what those sources address and where this specification adds a reference case.

| Plan case | Source coverage |
|---|---|
| C01 · quantity increase | K00 and K01 distinguish a rising counter from state return and repeatability. A dedicated quantity-only control remains open in the K suite. |
| C02 · new route after repair | K00 supplies a feasible indirect route after removing the direct one. |
| C03 · structural recurrence | K00 supplies a repeatable rule sequence under its declared projection. |
| C04 · consumed condition | K01's counter guard eventually prevents another traversal. |
| C05 · incompatible bindings | K03 binds adjacent proposed steps to different subjects. |
| C06 · acyclic failure | K02 reaches the failure with no return route. |
| C07 · incomplete support | K04 leaves guard-dependent claims unresolved. |
| C08 · support cycle | Scratch case N10 records an ungrounded support cycle. A separate K-suite case for this distinction remains open. |
| C09 · preserved useful operation | H1 supplies the named effect. Scratch case N09 records the shutdown control. This specification adds the joint before/after claim and exhaustive two-route reference. |
| C10 · meaning change | H1 fixes the operational question and witness. The cyclic contract fixes subject and failure meaning. An explicit changed-meaning comparison remains open in the K suite. |

The cyclic evaluator's Q2 assesses a displayed failure route. Its Q1–Q6 results apply to the contract's declared inputs. This document defines a separate research case and expected judgments. A later implementation can be compared against the nine pairs and the incomplete evidence views above.

## Sources

The references below identify the repository revision used to design this case.

- [Cyclic impact of repairs, sections 8–9](https://github.com/HKati/pulse-release-gates-0.1/blob/3bfd068d1bfd2fa8116004dd1b495940c45e41c3/docs/PULSEMECH_PARADOX_CYCLIC_IMPACT_RESEARCH_v0_1.md) defines the C09 obligation and evidence boundary.
- [H1 measurement target and repair case, sections 2–7](https://github.com/HKati/pulse-release-gates-0.1/blob/3bfd068d1bfd2fa8116004dd1b495940c45e41c3/docs/PULSEMECH_PARADOX_MEASUREMENT_TARGET_AND_REPAIR_CASE_v0.md) defines the subject, effect and measurement alternatives.
- [Cyclic case contract, sections 5 and 7](https://github.com/HKati/pulse-release-gates-0.1/blob/3bfd068d1bfd2fa8116004dd1b495940c45e41c3/docs/PULSEMECH_PARADOX_CYCLIC_CASE_CONTRACT_v0.md) identifies the six questions, five K cases and reference judgments.
- [Cyclic evaluator v0, sections 1–2](https://github.com/HKati/pulse-release-gates-0.1/blob/3bfd068d1bfd2fa8116004dd1b495940c45e41c3/docs/PULSEMECH_PARADOX_CYCLIC_EVALUATOR_v0.md) describes the implemented deterministic profile.
- [PD-SM-02 scratch result, section 5](https://github.com/HKati/pulse-release-gates-0.1/blob/3bfd068d1bfd2fa8116004dd1b495940c45e41c3/docs/PULSEMECH_PARADOX_PREEXECUTION_SCRATCH_RESULT_v0.md) records the earlier N09 and N10 controls.
