# C09 finite evaluator and independent checker v0

**PULSEmech / Paradoxon Diagram · Research implementation · 2026-12-23**

This implements the [C09 case specification](PULSEMECH_PARADOX_C09_PRESERVED_USEFUL_OPERATION_v0.md). The evaluator decides whether a declared repair excludes duplicate generation and retains the useful effect of the next admitted request. The independent checker verifies the complete modeled traces and the conclusions against the exact input bytes.

Preparation baseline `45972312e860992b05d6fc11ffc95702b626e543`.
Checking semantics `PD-C09-TWO-ROUTE-v0`.
`authority_effect: none` · `production_gate_eligible: false`.

## Model and claims

The profile has one named generator, processor, queue and request. Both routes are available. At T1 the queue is empty and the request's `served` value is false. The before rule emits two tasks on either route. Each after rule is an ordered pair in `{0,1,2}²`. Route order is explicit in the input.

One request is presented, one route is selected, and that route's generator emits the specified number of tasks. For a positive count, the processor completes the first task and changes `served` from false to true once. A second task is retained. The request then terminates. Zero emissions produce a terminal unserved request. These events exhaust the declared horizon.

The failure is the second emission for the same request. The useful witness identifies the first task, its completion and the request's exact false-to-true effect. The fixed before rule supplies the comparison's original failure. The report records both after continuations for every compatible rule.

| Output claim | Meaning within one complete rule |
|---|---|
| `failure_removed` | Both after continuations exclude the second emission at every prefix. |
| `useful_possible` | At least one after continuation contains the bound useful effect exactly once. |
| `useful_every_route` | Both continuations contain that effect exactly once. |
| `c09_joint` | Failure removal and useful possibility both hold for this rule. |
| `full_service` | Failure removal and useful effect on both routes hold for this rule. |

The fifth claim makes the full one-task service obligation explicit. The first four correspond to the C09 reference table.

For partial knowledge, the input supplies a nonempty, exhaustive set of compatible rules for the **same named repair**. Each claim is evaluated inside each rule. It is `ESTABLISHED_IN_MODEL` when true in all compatible rules, `REFUTED_IN_MODEL` when false in all of them, and `UNRESOLVED` when both outcomes occur.

For the domain `{(0,0),(2,2)}`, removal and useful possibility are each unresolved, while `c09_joint` is refuted. Different rules cannot supply the two halves of one joint conclusion.

For `{(1,0),(0,1)}`, useful possibility and C09 are established, while usefulness on every route and full service are refuted. Every compatible rule has a useful route. Which route works depends on the rule. Selecting an operational policy under unknown rules requires further information.

## Inputs and evidence boundary

The [input fixture](../examples/paradox_c09_v0/cases.json) demonstrates the complete format. A bundle declares its format, semantics, source baseline, authority fields and cases. Each case declares its identity, subject, request, repair, two route identities, before emissions, initial state and compatible after rules. Each rule has a distinct variant identity and emission pair.

The caller supplies the compatible-rule domain as a modeling premise. Establishing that domain from actual measurements requires evidence of the measurements' meaning, coverage and binding. This implementation computes from the declared domain. Its input format contains model descriptions.

| Supplied view from the specification | Modeling consequence |
|---|---|
| Only queue emptiness at T1 | All nine rules remain compatible. |
| Complete one-task left-route description | `(1,0)`, `(1,1)` and `(1,2)` remain compatible. |
| Complete one-task right-route description | `(0,1)`, `(1,1)` and `(2,1)` remain compatible. |
| Exhaustive evidence that selects either shutdown or the original rule | The compatible set is `{(0,0),(2,2)}`. |

A record for an earlier request or another repair needs its own binding assessment before it can affect the target domain. Within submitted C09 reports, the checker rejects events bound to another subject, request, repair, variant or route.

Exact format fields prevent an extra field from silently changing failure or effect meaning. Changed semantics require an explicitly supported profile. The source-baseline string is bound to the report as supplied provenance metadata. Establishing its repository origin remains the caller's responsibility.

An empty compatible set is an input error. A missing route or rule field is also an input error. Unknown rule values are represented by their complete compatible alternatives within this finite language.

## Evaluation and checking

The [evaluator](../tools/paradox_c09_v0/evaluator.py) produces the full event sequences and derives the claims from those events. The [checker](../tools/paradox_c09_v0/checker.py) validates every event against the admitted rule, checks exact coverage and independently derives the claims using the rule's emission counts.

The checker runs with the evaluator module absent. Both use the C09 admission layer and the existing [cyclic parser and file reader](../tools/paradox_cyclic_v0/contract.py). Shared admission, parsing, Python and the host form the trusted base of these local results.

The report binds the raw input SHA-256, semantics, source baseline and case identities. Its traces bind request, task, subject, repair, variant and route. The verifier requires every declared case, variant and route exactly once. Coverage inventories may be reordered. Event order is fixed by the model.

The checker rejects a missing failure prefix, altered effect, unserved terminal relabeled as served, inconsistent queue, incorrect judgment or promoted authority flag. Input whitespace changes the input digest. A verification record also identifies the exact submitted report bytes by SHA-256.

The [expected fixture](../examples/paradox_c09_v0/expected.json) is a hand-derived test reference. Before comparison, the regression checks its input digest, source baseline and exact unique case correspondence. Evaluation and verification each take their premises from the admitted input and profile.

## Local entry points

The tools use the Python standard library. From the repository root, an example invocation is

~~~sh
python tools/evaluate_paradox_c09_v0.py \
  --input examples/paradox_c09_v0/cases.json > /tmp/c09-report.json

python tools/check_paradox_c09_result_v0.py \
  --input examples/paradox_c09_v0/cases.json \
  --report /tmp/c09-report.json
~~~

Both commands emit deterministic JSON. Successful evaluation returns `COMPLETED`, and successful checking returns `VERIFIED`. Their byte APIs are `evaluate_bytes(input_raw)` and `verify_bytes(input_raw, report_raw)`.

| Processing result | Exit and meaning |
|---|---|
| Completed evaluation or verification | Exit 0, JSON result on standard output. |
| `INPUT_INVALID` | Exit 1, malformed input or inconsistent declared bindings. |
| `INPUT_UNSUPPORTED` | Exit 1, profile or resource boundary reached. |
| `REPORT_REJECTED` | Exit 1, unreadable report or failed report binding, coverage, event or claim check. |
| Command-line usage error | Exit 2. Help exits 0. |

Expected processing errors produce JSON on standard error and empty standard output. Processing errors carry their own status and preserve the authority fields.

The input limit is 1 MiB and 32 cases, with two routes and at most nine distinct compatible rules per case. Shared parsing limits are 4 MiB per JSON value/file, 32 nesting levels, 128 characters per numeric token and integer magnitude at most `10^18`. Emission counts are exact integers `0,1,2`. Exact integral decimal notation is admitted. Boolean count substitutes, duplicate JSON keys, nonintegral or nonfinite numbers and invalid Unicode are rejected. The file reader requires bounded regular files and checks descriptor metadata before and after reading.

## Reference coverage and local validation

| Fixture cases | Meaning |
|---|---|
| J00–J08 | The nine exact after pairs in order `(0,0)` through `(2,2)`. |
| J09 | All nine compatible pairs. |
| J10 | The left route is known to emit one task. |
| J11 | Exactly shutdown or the original two-task rule. |
| J12 | The right route is known to emit one task. |

The 13 fixture rows contain 65 claim judgments. The first nine reproduce the original 36 judgments and add nine full-service judgments.

Local validation on CPython 3.12.16 passed 21 C09 regression methods and the existing 45 cyclic regression methods. The C09 regression enumerates all 511 nonempty subsets of the nine pairs and checks 2,555 aggregate judgments against a literal independently specified truth table. It also checks identity renaming, complete coverage, event tampering, malformed input/report rejection, the command-line interfaces and checker execution with the evaluator and reference absent.

The [C09 regression](../tests/test_paradox_c09_evaluator_v0.py) is registered once in each existing [tools-test manifest](../ci/tools-tests.list) and [pytest manifest](../ci/pytest-tests.list). Direct reproduction is available through

~~~sh
python tests/test_paradox_c09_evaluator_v0.py
python tests/test_paradox_cyclic_evaluator_v0.py
~~~

These checks establish bounded model and implementation behavior. Applying the results to an operating service requires an evidenced model-to-service correspondence. Observed request completion requires a separately bound runtime record. Hosted CI validation occurs when the owner submits the package.

## Workstream placement

This adds the useful-operation obligations selected in C09 alongside the existing cyclic Q1–Q6 profile. The local case family addresses C09 within the original cyclic-impact plan. The dedicated C01, C08 and C10 K-suite extensions identified in the specification remain open.

The current Transition Meter observation-and-recovery work studies its own ten-state relation model. Here, all-route failure exclusion and per-rule useful-operation witnesses have the explicit task-service meanings above.

The source context is pinned to the preparation baseline.

- [Merged C09 specification](https://github.com/HKati/pulse-release-gates-0.1/blob/45972312e860992b05d6fc11ffc95702b626e543/docs/PULSEMECH_PARADOX_C09_PRESERVED_USEFUL_OPERATION_v0.md).
- [Existing cyclic evaluator](https://github.com/HKati/pulse-release-gates-0.1/blob/45972312e860992b05d6fc11ffc95702b626e543/docs/PULSEMECH_PARADOX_CYCLIC_EVALUATOR_v0.md).
- [Cyclic impact research plan](https://github.com/HKati/pulse-release-gates-0.1/blob/45972312e860992b05d6fc11ffc95702b626e543/docs/PULSEMECH_PARADOX_CYCLIC_IMPACT_RESEARCH_v0_1.md).
