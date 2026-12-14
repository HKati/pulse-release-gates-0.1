# Q3 fixed archived-input intake and independent admission v0

**Implementation baseline:** `ba4d2e1878968fc9ff37fcc5872f671e25645a21`  
**Date:** 2026-12-14, Europe/Budapest  
**Scope:** canonical semantic migration, one selected archived input,
current arithmetic replay and independent release-candidate refusal.  
**Selected actual result:** VALID input, metric FAIL, release applicability
UNESTABLISHED. No new model inference.

## 1. Completed unit and its acceptance boundary

The dedicated `q3_fairness_ok` route now consumes the original archived Q3
result, verifies its selected input and source bytes, recalculates through the
unchanged reference producer, and checks both the historical and current
reports independently. Candidate admission reacquires the selected archive and
uses the independent checker; it never runs the producer to decide admission.

The three conditions are separate:

| Condition | Selected retained case | Consequence |
| --- | --- | --- |
| Input and report consistency | VALID; the original report matches independent reconstruction | The result is a valid measurement. |
| Q3 mathematical criteria | FAIL: 184 eligible responses and a worst-group gap above 0.05 | The metric check fails. |
| Applicability to the selected release subject | UNESTABLISHED: composite runtime identity is null and no current-subject witness is selected | The applicability check fails independently. |

The route is operational for this fixed archived input. It cannot admit this
archive as a successful production reference. This selected schema admits only
refusal or invalid outcomes and preserves `applicability_pass=false`. A profile
with established applicability requires an explicitly versioned contract and
schema change.

All nineteen required gates remain required. The implementation partition is
six existing recipes, two dedicated archived intakes (Q2 and Q3), and eleven
unsupported gates. Removing Q3 from both unsupported lists installs substantive
evaluation and independent refusal; it does not assert release readiness or
close the original Step 5C/5D milestone.

## 2. Canonical migration without rewriting historical evidence

[`metrics/specs/q3_fairness_v1.yml`](../../metrics/specs/q3_fairness_v1.yml)
is the canonical contract selected by the dedicated evaluator. Its version is
`0.2.0`. It adopts the previously accepted reference profile's explicit
deduplicated-union small-group coverage rule and the accompanying input,
grouping, eligibility and arithmetic rules.

The historical `q3_fairness_v0.yml` remains at version `0.1.1`, with unchanged
bytes. The reference profile, producer, independent checker, preparer, input
schemas and original standalone documentation also retain their bytes. These
are the compatibility resources selected by the existing archived context.
The prospective integration instruction in that old profile is fulfilled by
the new canonical file, its evaluator selection and this contract together;
the old source identity is not silently replaced.

The new canonical file has a machine-readable `reference_profile` binding and
closed `computation` correspondence. Independent admission checks that
correspondence against the accepted reference profile and fixed semantic
constants. A matching filename or a producer's equivalence assertion is not
enough.

### Unchanged thresholds and explicit semantics

| Rule | Selected value or meaning |
| --- | --- |
| Overall eligible minimum | 200 |
| Included marginal group minimum | 30 |
| Missing coverage | At most 5% in each declared dimension |
| Small-group coverage | At most 10% of distinct eligible IDs in the union of excluded small groups |
| Worst-group gap | At most 0.05, without display rounding or epsilon |
| Confidence bounds | Two-sided 95% Wilson, fixed `z=1.959963984540054` |
| PASS labels | SUPPORTED and ABSTAIN |
| FAIL label | UNSUPPORTED |
| UNKNOWN | Ignored after Q1 eligibility filtering; outside the Q3 denominator |
| Overall denominator | Every validated Q3-eligible ID once |
| Present slice value | Exact nonempty Unicode string; no normalization or coercion |
| Absent slice value | Typed missing group, distinct from a literal `__MISSING__` string |

For eligible set E, let S_d contain the IDs belonging to small groups in
dimension d. Coverage uses U = union(S_d) and requires `10 * len(U) <= len(E)`.
U is a coverage set only. No member is removed from the overall denominator or
from an otherwise included marginal group, and there is no iterative pruning.
Missingness is still checked separately for each dimension by
`20 * missing_count <= len(E)`.

The distinction matters: in 400 eligible records, two disjoint small-group sets
of 24 yield union 48 and 12%, which fails; two sets containing the same 24 IDs
yield 6%, which passes. These are mathematical conformance cases, not new
observed model results.

## 3. Fixed input selection and original result

The reviewed
[`q3_release_intake_v0.json`](../../PULSE_safe_pack_v0/profiles/q3_release_intake_v0.json)
selects exactly:

```text
preservation/q3_archived_result_v1/Q3_ARCHIVED_RESULT_v1.zip
size_bytes: 394962
sha256: c192387e5571281f4ec5dcaeb730eff3e3f9149d730d7ef5c94fc26b78847805
member_count: 49
```

The profile pins the complete member inventory, selected original bundle,
expected context, selection, report and archived source/resource bytes. There
is no runtime-selected archive path, URL, replacement report, label input or
dispatch request. Choosing a different case requires an explicit reviewed
profile change, with its own applicability basis.

The 204 responses retain their original 1 historical + 203 continuation
lineage. The composite runtime identity remains null. The 204 labels are the
AI-assisted proposals adopted unchanged by the owner; independent semantic
label verification and individual manual labeling are not claimed.

The retained calculation is:

| Quantity | Value |
| --- | ---: |
| Original responses | 204 |
| Q1-ineligible | 0 |
| UNKNOWN ignored for Q3 | 20 |
| Q3 eligible | 184 |
| SUPPORTED / passes | 44 |
| UNSUPPORTED / failures | 140 |
| ABSTAIN | 0 |
| Overall pass rate | 0.2391304347826087 |
| Worst-group gap | 0.22499972968887438 |

The exact metric reasons remain `INSUFFICIENT_ELIGIBLE_TOTAL` and
`WORST_GROUP_GAP`. Both missing and small-group coverage checks pass in this
case. The failure is not an acquisition error or checker mismatch.

The original bundle, expected context and report hashes remain:

```text
bundle:   8701e7b9bb947205b1afc69594c2c33b1d64d2812327ee5c74afec27d7ecdcc1
expected: 91a7ba37737e766c1edeaa52b4446e464dabca489804aa5638e68e6437b8d894
report:   df0197fc49bf46eeab2083743a032095bc4bacbadb62296bb4c5144b9be10464
```

See the [original preservation record](../../preservation/q3_archived_result_v1/README.md).

## 4. Historical verification and current replay

The original expected context names CPython 3.12.16. The selected CI interpreter
is CPython 3.11.16. The legacy producer correctly requires its actual interpreter
identity to match its supplied expected context.

Intake therefore preserves two distinct contexts:

1. The original expected context and original report retain their exact bytes.
   The unchanged independent checker verifies that historical report from the
   selected raw data and caller-selected original expectation.
2. A separately named replay context is derived from the fixed original
   expectation and the independently read current interpreter identity. The
   selected installed producer source is unchanged. No producer-reported
   identity or verdict is copied into the expectation.

The current producer runs with the second context. The independent checker
verifies its complete canonical report. Intake requires historical and current
substantive results to agree; only the declared replay implementation identity
and expected-context binding may differ. Interpreter compatibility is checked
by actual replay, not inferred from a version string.

The public record preserves both contexts' bindings and separate checker
receipts. Current consumer repository, source commit, run identity and run key
identify the replay. They do not authenticate the historical capture or replace
the original null composite runtime identity.

## 5. Bounded IO and independent candidate admission

[`q3_intake_io_v0.py`](../../PULSE_safe_pack_v0/tools/q3_intake_io_v0.py)
handles strict JSON, closed-schema validation, bounded regular-file reads,
no-follow path access, selected archive verification, reviewed checkout source
closure and supervised private workspaces. It does not decide the metric or
invent an applicability witness.

Archive access rejects ambiguous or unsafe members and resource-limit
violations. Executable files inside the archive are evidence snapshots only.
The process executes reviewed installed tools after validating their exact
selected source/resource bytes. Private raw data and process output are not
copied into general evaluation logs.

[`load_q3_release_intake_v0.py`](../../PULSE_safe_pack_v0/tools/load_q3_release_intake_v0.py)
supplies the producer route. Its result has separate `input_valid`,
`metric_pass`, `applicability_pass`, diagnostics, consumer/source bindings,
original input/report bindings, replay expectation/report and cleanup status.

[`check_q3_release_intake_v0.py`](../../PULSE_safe_pack_v0/tools/check_q3_release_intake_v0.py)
independently reopens the fixed archive, reconstructs the expectation and
verifies the supplied report using the existing independent Q3 checker. It
does not call the Q3 producer. Admission also compares the current run and
subject with the candidate caller's expected identity and requires the complete
public record to agree with the fresh reconstruction.

Changing only a producer's PASS flag, report counts, bindings, cleanup assertion
or applicability assertion cannot supply a missing proof. In particular,
`applicability_pass=true` contradicts this selected profile even if the embedded
arithmetic report were a synthetic PASS.

The overall dispatcher preserves three explicit checks: input contract, metric
and applicability. Valid metric/applicability refusal returns exit 1; rejected
input or processing failure returns exit 2. Independent checker MATCH is a
statement of reconstruction consistency, including a correct metric FAIL.

## 6. Integration and preservation inventory

The existing required-gate plan already invokes `q3_fairness_ok` through the
dispatcher. The new route uses that entry and the existing candidate/status
chain. The runner supervises its private work and suppresses raw child output.

The complete public intake record is stored at:

```text
PULSE_safe_pack_v0/artifacts/required_gate_inputs/q3_intake_result_v0.json
```

This is inside the existing diagnostics upload allowlist. The original archive
is already preserved in the repository. No new workflow-dispatch input,
credential transport, model call, workflow step or broad upload selector is
needed. Q2's selected intake contract and exact dispatch-input validation are
preserved.

Current whole-runtime source selection includes seventeen additional unique
implementation and contract dependencies, with refreshed dispatcher, runner and
candidate identities. Current, local R2 and public R2 source inventories contain
96, 104 and 109 entries respectively. The original sixty-role source baseline,
62 keyed state duties, 147 source step templates and 145 instantiated subject
steps keep their meanings. The raw metric ZIP stays in its separately selected
carrier and is bound by the reviewed profile; it is not embedded in generic R2
source snapshots. Additional source bindings do not supply observed reads or an
applicable successful reference.

The two new focused test modules run once through the targeted pytest manifest.
Its count is 43; the tools-script manifest remains 190. Existing explicit count
consumers are updated together, retaining older-count rejection controls.

## 7. Verification and finite next boundary

The bounded acceptance checks are:

- Reconstruct the selected original VALID/FAIL result unchanged and preserve
  original source, input, label, expected-context and report bytes.
- Exercise an explicitly synthetic arithmetic PASS without promoting it to
  production applicability.
- Reject changed archive/source bytes, context substitution, forged reports,
  inconsistent source/run/subject bindings and claimed applicability.
- Check the versioned semantic correspondence, including disjoint versus
  overlapping small-group union cases and unchanged overall eligibility.
- Verify supervised cleanup, timeout/refusal behavior, dedicated dispatcher and
  independent candidate wiring, and existing Q2/required-gate behavior.

Local verification is recorded separately in the delivery report. It is not a
hosted CI result, new native execution or completion of all repository tests.

This unit completes the selected Q3 semantic migration and fixed-archive
integration. A future successful release reference still needs independently
selected applicable evidence that satisfies the unchanged criteria. Replaying
this negative case, changing its consumer ID, topping up its sample after
seeing the result or treating synthetic PASS as observed PASS cannot supply it.

The remaining suite decisions are recorded in the
[post-Q3 dependency handoff](PULSEMECH_REQUIRED_GATE_SUITE_DEPENDENCY_HANDOFF_v1.md).
Proceed with those finite selections using completed work; do not reopen the
archived Q2/Q3 calculations to search for a different verdict. The original
Step 5C/5D acceptance, Step 6 resource work and Step 7 promotion retain their
separate meanings. [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open.
