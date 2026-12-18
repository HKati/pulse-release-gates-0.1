# Archived family and Q4 inputs in the hosted gate path v0

**Date:** 2026-12-18, Europe/Budapest

**Starting implementation:** PR #3116 head `63ddb2703758699964ed4bc8ba4fb004bf829229`.

**Completed software boundary:** exact archived inputs reach the two existing
required-gate entrypoints through an explicit source-selected wrapper.

## 1. Missing dependency and selected increment

The shared family intake and request-based Q4 intake require selected raw
carriers. The main workflow previously invoked the recorded-gate runner and
candidate builder without supplying those local carriers. The intake modules
were implemented, but that hosted input dependency was absent.

The two existing steps now invoke
[`run_archived_required_gate_inputs_v0.py`](../../PULSE_safe_pack_v0/tools/run_archived_required_gate_inputs_v0.py).
Its [fixed source-selected profile](../../PULSE_safe_pack_v0/profiles/required_gate_family_archived_inputs_v0.json)
names the already preserved owner-selected run `50055100353/1`. It reads the
original three projected members directly. It does not regenerate projections,
execute archived code, restore a model, perform inference or make a network
request.

This selection binds the new replay consumer to historical bytes. The original
acquisition identity remains source `ab4d29eeb8233de49118b71267b5ccfbbf0ea089`,
run `50055100353/1`. The selection does not retrospectively authenticate that
execution or establish applicability to the current release subject.

## 2. Exact original carrier

The source-selected outer archive is
[`preservation/finite_family_run_50055100353_1_v0/actions-artifact.zip`](../../preservation/finite_family_run_50055100353_1_v0/actions-artifact.zip).
It has exactly two original members, `evidence.zip` and `receipt.json`. The
inner archive retains its original 541-member inventory.

| Selected object | Bytes | SHA-256 |
| --- | ---: | --- |
| Outer Actions artifact | 3494007 | `ce76a1a39f3b139b0d3cbc8b3c229222c20dd0b12855471b2ab215c19f143c16` |
| Inner `evidence.zip` | 3480838 | `4784e38d059edf9cfc1e391a0c00750660367caf9b5e614faf27634e2d1095a4` |
| `postflight/family-observations.json` | 1460112 | `8e18ed4a678d9007e11af94eb353365e17371b57fcb45d5cf7757dd9f201418c` |
| `postflight/q4-plan.json` | 29196 | `6a0f7daa2e1f2d7bbd82b34ba2fb5b6f522c1f83c7ccd5bac4628a5a7e62ae93` |
| `postflight/q4-observations.json` | 106207 | `c1162bc5d34ce051d834b37a07d03fbbd15e670ad0382cc636e161401403e1be` |

The wrapper verifies the selected profile, bounded original archive bytes,
inner bytes and selected members before invoking a consumer. It writes only the
three selected JSON files into a fresh private temporary directory. It does not
extract the full archive or execute archive paths. Existing ambient Q4 or family
selectors are a conflict and cause refusal; they are never silently replaced.

## 3. Two existing consumers

| Wrapper mode | Existing child | Selected inputs |
| --- | --- | --- |
| `producer` | `run_recorded_required_gate_evaluations_v0.py` | Original family observations and Q4 plan/observations |
| `admission` | `build_release_grade_candidate_status_v0.py` | A fresh read and fresh materialization of the same original members |

Only the selected child receives the six existing selectors:

```text
PULSE_FAMILY_OBSERVATIONS_PATH
PULSE_FAMILY_OBSERVATIONS_SHA256
PULSE_Q4_PLAN_PATH
PULSE_Q4_PLAN_SHA256
PULSE_Q4_OBSERVATIONS_PATH
PULSE_Q4_OBSERVATIONS_SHA256
```

The wrapper accepts these two closed consumer modes. It does not accept an
arbitrary executable or shell command. The producer receives its existing
current-run arguments. Admission receives the existing repository/output
arguments and rejects producer-only context. Output destinations remain inside
the repository artifacts directory. The private input directory is removed
after the child finishes; failed materialization or cleanup cannot yield a
successful wrapper result. Otherwise the child's actual exit status is retained.

The existing intakes preserve their explicit-selector CLI behavior. Their source
closures also bind the wrapper and fixed profile. The family producer remains
separate from its report checker; candidate verification uses the checker and
selected raw inputs, without invoking the family or Q4 producer.

## 4. Workflow and source boundaries

The [main workflow](../../.github/workflows/pulse_ci.yml) retains its eight jobs,
147 source step templates and original step conditions. The selected original
reference still has 145 instantiated steps and six inference occurrences.
The exact four-field workflow-dispatch input contract, Q2 credentials and Q3
fixed-archive behavior remain unchanged. No workflow is dispatched by this
implementation or its tests.

The candidate step retains its existing success prerequisite. With the preserved
negative inputs, a failing required-gate producer skips the later hosted
candidate step. A local candidate refusal test is not a claim that the hosted
candidate step executed on that negative run.

The current source closure adds the wrapper and profile. Both whole-runtime
plan implementations, the capture/checking source pins and historical fixture
restoration move together. The original archive is bound as a separate raw
metric carrier; its prompt/response payload is not added to generic source
snapshots. The historical 60-role profile retains its original boundary.

## 5. Preserved results and finite acceptance

The selected family input retains nine model-predicate FAILs and the sanitizer
PASS on eight fixed pairs. Q4 retains 200 eligible measured requests, nearest-rank
p95 of 5392 ms against the unchanged 1500 ms ceiling, and metric FAIL. Their
separate report verifications remain MATCH. Original token verification remains
a separate receipt and does not change the family arithmetic report's
`tokenization_verification=NOT_PERFORMED` field.

The stopping condition for this increment is:

1. Both wrapper modes receive the three exact original members, with independent
   materialization and no ambient-selector replacement.
2. The recorded-gate path reaches the existing Q4/family intakes with valid
   selected inputs and retains the actual negative outcomes.
3. Independent admission rejects altered producer assertions and the retained
   metric/applicability failures after reopening selected raw inputs.
4. Changed source/profile/archive/member bytes, unsafe selection and incomplete
   materialization are refused; child exit and cleanup behavior are checked.
5. Current source bindings and unchanged workflow topology agree in both plan
   implementations. Regressions run through existing CI registration.

Input materialization is an engineering prerequisite. It does not establish
execution authentication or release applicability. The ten family predicates,
Q4 and the historical Q2/Q3 results retain their existing admission boundaries.
All nineteen required gates and the four additional release-required duties
remain required. The implementation partition remains five generic recipes,
three individual Q2/Q3/Q4 intakes, ten predicates through the shared family
intake and one unsupported native idempotence requirement.

## 6. Next decision and original endpoint

The later successful reference needs one coordinated prospective selection of
the release application, per-gate component mapping, exact source/input/protocol
and eligible execution host. Historical negatives cannot supply that positive
result through another wrapper. Existing native idempotence qualification and
its separate execution-authorization boundary remain open.

Original Step 5C I/E and Step 5D R/C acceptance remain open under
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879). Q5 remains
the final proof stage; resource Step 6 and promotion Step 7 remain separate.
