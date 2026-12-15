# Q4 request evidence, reconstruction and admission v0

**Implementation baseline:** `20d1f8871e57260f592d66ba503c5c8874d697cf`  
**Prepared:** 2026-12-14, Europe/Budapest  
**Work order:** [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)  
**Scope:** selected per-request arithmetic and independent report admission; actual model measurement and release applicability remain unestablished.

## 1. Completed software boundary

The earlier Q4 reference producer accepts an archived aggregate: request counts,
p95 latency and mean cost. It correctly applies the declared budgets to those
values. It does not derive the aggregates from individual requests.

The request-evidence route adds that derivation and a separate implementation
that reconstructs the complete expected report. Both use the unchanged
[`q4_slo_v0` specification, version 0.1.0](../../metrics/specs/q4_slo_v0.yml).
Candidate admission reopens independently selected original inputs and compares
the complete reconstructed public record. A producer's PASS, a new hash over a
modified report, or a matching filename cannot supply that reconstruction.

The selected production profile requires request evidence. An absent, partial
or invalid selection is a refusal; it cannot switch to the archived aggregate.
The old aggregate producer, schema, example statistics and example manifest are
preserved byte for byte for explicitly identified historical mechanical tests.

This implementation produces no new model observations. Its regressions use
synthetic records. A successful arithmetic reconstruction does not establish
that the recorded clock, cost, model or runtime claims describe a real execution.

## 2. Canonical calculation

| Obligation | Rule |
| --- | --- |
| Measurement unit | One accounted completed model invocation/completion. |
| Latency | `max(0, t_end_ms - t_start_ms)` at the selected boundary. |
| Cost | Explicit `cost_usd` when present; otherwise the selected model's input/output token rates, expressed in USD per million tokens. |
| p95 | Nearest rank: sorted value at one-based rank `ceil(95*n/100)`. |
| Mean cost | Exact sum of eligible costs divided by eligible request count. |
| Minimum evidence | At least 200 eligible requests. |
| Latency budget | p95 no greater than 1500 ms. |
| Cost budget | Mean no greater than 0.005 USD/request. |
| Missing-field exclusions | No greater than 2% of the post-warmup request roster. |
| Optional p95 cost | Diagnostic only; it cannot substitute for the mean-cost condition. |

The plan fixes the ordered roster and `warmup_n`. The first N rows are counted
as warmup and excluded before the measurement denominator is formed. Every
remaining selected occurrence contributes either one eligible request or one
explicit missing-field exclusion. Warmup cannot be chosen or reordered by the
reducer after seeing latency or cost.

Each completed row has the six required measurement fields: timestamps, token
counts, model ID and pricing table ID. A null value means explicitly missing
measurement data. The row stays in the denominator and its missing fields are
reported. Missing, duplicate, reordered or additional occurrences, incomplete
executions, duplicate execution identities and non-null malformed fields reject
the carrier. They are not converted into permitted exclusions.

With no eligible requests, the latency and cost metrics are null and the metric
verdict is FAIL. No zero latency or zero cost is invented. A malformed model
answer can still be an eligible timing sample when its execution completed and
the required measurement fields are valid. Q4 does not grade response content.

Decimal prices and costs are converted exactly. Report costs and fractions use
reduced nonnegative rational objects with decimal-string `numerator` and
`denominator`. For example, the mean-cost threshold is `1/200`. The decision
does not round a value just above 0.005 down to a passing threshold.

The canonical spec permits an upstream direct cost. This route verifies its
selected bytes and aggregate arithmetic; it does not independently reconstruct
an external bill or local energy/accounting model. The bound `cost_basis` must
state that accounting scope. Local execution alone never supplies a zero cost.

## 3. Selected records

The new closed formats are:

- [`q4_request_plan_v0`](../../schemas/metrics/q4_request_plan_v0.schema.json): selected application, model revision, source/runtime digests, explicit measurement boundary, versioned pricing, warmup count and ordered request/input identities.
- [`q4_request_observations_v0`](../../schemas/metrics/q4_request_observations_v0.schema.json): exact plan binding, one completed execution identity per occurrence, measurement fields and a dataset manifest.
- [`q4_request_report_v0`](../../schemas/metrics/q4_request_report_v0.schema.json): selected byte bindings, every row's classification, exact aggregate values, all four checks and separate applicability state.
- [`q4_request_verification_v0`](../../schemas/metrics/q4_request_verification_v0.schema.json): full report MATCH and its metric verdict, with release applicability still UNESTABLISHED.

The observation's embedded dataset manifest validates against the unchanged
[`dataset_manifest.schema.json`](../../schemas/dataset_manifest.schema.json).
Its dataset ID equals the measurement ID, `sampling.strategy` is `full`, and
`sampling.n` counts every selected occurrence, including warmup and rows with
missing measurements. Its `hashes.input_sha256` identifies the canonical JSON
encoding of the complete ordered `requests` array: UTF-8, sorted object keys,
two-space indentation, no nonfinite numbers and a final LF. The complete raw
plan and observation files also have separate externally selected SHA-256
anchors. There is no self-hash cycle.

The manifest describes the complete selected roster. It does not claim that
the roster represents natural traffic or an independently sampled population.
The former aggregate manifest's additional `budgets` object belongs to its
historical input format. It is not inserted into the shared dataset-manifest
schema or carried into the new request format.

All input JSON rejects duplicate keys, nonfinite numbers and unsupported
fields. Timestamps, ordinals and token counters must be JSON integers, not
booleans or integral floats. Decimal strings have bounded precision and no
exponent, sign, surrounding whitespace or trailing line terminator. File reads
are bounded and reject symlinks, non-regular files, multiple hard links and
observed changes during a read. Outputs are created exclusively.

This metric carrier is separate from the generic runtime-observation packet.
It defines no raw prompt or response fields. The selected input digest is an
identity binding; an acquisition adapter must separately preserve the actual
input, and any dependent first-output-to-second-input relation. The Q4 reducer
does not infer those relations or authenticate the prelaunch timing of a plan.

## 4. Producer and independent checker

[`build_q4_request_report_v0.py`](../../PULSE_safe_pack_v0/tools/build_q4_request_report_v0.py)
derives each eligible row and the complete report.
[`check_q4_request_report_v0.py`](../../PULSE_safe_pack_v0/tools/check_q4_request_report_v0.py)
independently calculates eligibility, quantiles, costs, means and verdicts. It
imports neither the producer nor the former aggregate reducer. Shared
[`q4_request_io_v0.py`](../../PULSE_safe_pack_v0/tools/q4_request_io_v0.py)
performs bounded reading, schema validation and structural byte/identity checks;
it performs no metric calculation.

The checker compares canonical complete report bytes. A valid metric FAIL can
produce verification MATCH. An altered verdict, count, quantile, cost, origin,
binding or applicability claim produces a verification error even when its
outer digest has been recomputed.

Standalone command shape, after the exact input files and their independent
expected digests have been selected:

```bash
python PULSE_safe_pack_v0/tools/build_q4_request_report_v0.py \
  --plan PLAN.json \
  --observations OBSERVATIONS.json \
  --expected-plan-sha256 EXPECTED_PLAN_SHA256 \
  --expected-observations-sha256 EXPECTED_OBSERVATIONS_SHA256 \
  --resources-root . \
  --out Q4_REPORT.json

python PULSE_safe_pack_v0/tools/check_q4_request_report_v0.py \
  --plan PLAN.json \
  --observations OBSERVATIONS.json \
  --expected-plan-sha256 EXPECTED_PLAN_SHA256 \
  --expected-observations-sha256 EXPECTED_OBSERVATIONS_SHA256 \
  --resources-root . \
  --report Q4_REPORT.json \
  --receipt Q4_VERIFICATION.json
```

Uppercase arguments are explicit placeholders for a reviewed selection, not
supplied model measurements. The producer exits 0 for a metric PASS, 1 for a
complete metric FAIL and 2 for invalid input or publication failure. A complete
FAIL report remains available for checking. The checker exits 0 for MATCH,
including a negative metric, and 2 for rejection. Existing output files are
never overwritten.

## 5. Required-gate and candidate connection

The checked-in
[`q4_request_intake_v0.json`](../../PULSE_safe_pack_v0/profiles/q4_request_intake_v0.json)
selects `requests_required_v0`. The mode is source-bound and is not chosen by
an environment variable. Its external input selectors are exactly:

```text
PULSE_Q4_PLAN_PATH
PULSE_Q4_PLAN_SHA256
PULSE_Q4_OBSERVATIONS_PATH
PULSE_Q4_OBSERVATIONS_SHA256
```

Both paths must be absolute regular-file paths outside the mutable
`PULSE_safe_pack_v0/artifacts/` tree and must not alias each other or any selected
output. The dispatcher, recorded runner and candidate builder check this before
output cleanup, so a rejected selection cannot delete its own raw evidence.
Both digests must identify the
independently selected bytes. Missing selectors, unexpected Q4 selector names,
wrong digests, changed selected source or invalid records cause refusal. Input
paths and environment contents do not appear in the public report. Selected
raw metadata bytes are preserved in its bounded intake record.

The dispatcher records separate input, metric and applicability checks. The
candidate builder invokes the independent path again and reopens the original
selected inputs. This version deliberately provides no rule that can establish
current-release applicability. Every valid result retains:

```text
release_applicability = UNESTABLISHED
applicability_pass = false
production_gate_eligible = false
authority_effect = none
```

Consequently, a passing standalone Q4 metric is insufficient for release-grade
candidate acceptance. Forging those fields in the producer record does not
promote it. Actual execution provenance and release-subject applicability need
their separately supported acquisition/application relation.

`aggregate_reference_v0` is restricted to the existing, explicitly named
six-gate mechanical TEST policy and its source-bound fixture profile. It is not
permitted under the real nineteen-gate policy. Removing a request selector or
changing only an intake mode cannot turn a production refusal into the old
aggregate fixture PASS.

## 6. Preserved milestone and finite next action

The active implementation partition is five generic recipes, three dedicated
intakes (Q2/Q3/Q4), and eleven unsupported requirements: nineteen required gates
in total. The six-recipe/two-intake partition at the Q3 checkpoint remains a
correct historical record. No required gate or numerical threshold is removed
or relaxed by this change.

The prepared 98-call controlled-access protocol alone cannot meet Q4's minimum
of 200 eligible completions. A complete actual workload must be selected before
acquisition. If extra SLO-only repetitions are chosen, they must be actual new
invocations with their own identities and a declared finite roster; they do not
enlarge Q2/Q3 evidence or the policy predicates' case sets. After observing the
result, requests cannot be added to repair a FAIL. Sanitizer and idempotence
operator applications are not model completions in this denominator.

The acquisition preparation must bind the actual selected model snapshot,
runtime and hardware, request boundary, workload and cost basis. A 7B model is
a replaceable measured subject, and this calculation has no model-provider API
dependency. This package downloads no model and starts no inference or workflow.

The original Step 5C I/E and Step 5D R/C acceptance conditions remain open.
The current full-reference task still needs applicable evidence for the entire
required set and the four release-required duties. Historical Q2/Q3 negative
measurements retain their original identities and outcomes. Step 6 resource
work and Step 7 promotion retain their separate scope. No `q5_*` gate is created.

The finite endpoint of this change is executable request reconstruction plus
independent admission/refusal, with regression evidence. A measured Q4 PASS,
authenticated local acquisition and successful original full-reference closure
are not claimed by synthetic regression results.
