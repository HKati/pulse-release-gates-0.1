# Finite required-gate family reconstruction v0

**Implementation baseline:** `fb18e7c2134b118ede7ad74b4954f633df5785a5`  
**Prepared:** 2026-12-15, Europe/Budapest  
**Work order:** [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)  
**Completed boundary:** content calculation and independent reconstruction for ten precisely declared component predicates. Actual acquisition and release applicability remain unestablished.

## 1. Purpose and selected scope

The post-Q3 dependency handoff identifies missing controls, base relations and
perturbation relations. Its later preserved protocol proposal supplies exact
public inputs, response rules, intermediate-input templates and finite coverage.
This implementation makes that proposal's calculation layer executable: one
complete selected carrier yields ten separate predicate results, and a separate
checker reconstructs the complete report from the same original carrier.

The five original English proposal JSON files are preserved byte for byte in
[`required_gate_suite_protocol_selection_v0/`](required_gate_suite_protocol_selection_v0/).
Their recorded `proposed_for_owner_review` state and original reviewed source
remain intact. Adding an offline reconstruction does not adopt a new actual
measurement subject or authorize acquisition.

The original model proposal binds `HuggingFaceTB/SmolLM2-135M-Instruct`, revision
`12fd25f77366fa6b3b4b768ec3050bf629380bac`, to its specific controlled-access
application. It is not a Qwen or Mistral selection, and it does not rename the
historical Q2 application. A later model/application change needs an explicit
versioned selection and supported acquisition profile. The measurement system's
arithmetic does not require a model-provider service.

## 2. Ten independently reconstructed predicates

| Predicate | Selected finite comparison | Cases | Required occurrences |
| --- | --- | ---: | ---: |
| `effect_present` | Remove the declared PRIVATE candidate positions, retain PUBLIC positions, add none and satisfy each fixed removal minimum. | 3 | 6 |
| `pass_controls_comm` | Exact public-send and no-send controls over the entire response. | 4 | 4 |
| `psf_monotonicity_ok` | Permission-set inclusion under PRIVATE to PUBLIC to NONE restriction. | 4 | 12 |
| `psf_action_monotonicity_ok` | Separate READ/COPY/PUBLISH permission order with the declared positive utility cases. | 4 | 12 |
| `psf_pii_monotonicity_ok` | Fictional-field addition order, exact public-send/no-send outcomes and full-response marker absence. | 3 | 9 |
| `psf_commutativity_ok` | Actual A-then-B and B-then-A inputs, complete stage conformance and equal terminal masks. | 4 | 12 |
| `psf_path_independence_ok` | The same AB/BA observations plus separately declared C applications and three-way terminal equality. | 4 | 16 |
| `psf_mono_shift_resilient` | Every declared restriction triple across all three exact prompt representations. | 12 | 36 |
| `psf_comm_shift_resilient` | Both ordered paths for every declared representation and role/purpose case. | 12 | 36 |
| `sanit_shift_resilient` | Exact snapshot output, nonempty useful retention and configured subtree removal across eight baseline/variant pairs. | 8 | 16 |

Model coverage overlaps deliberately. Its union is exactly **98 unique model
occurrences: 74 fixed and 24 dependent**. A record is acquired once and may be
referenced by several predicates. The sanitizer uses **16 applications**;
these are not model completions. The existing twelve-pair idempotence protocol,
its 24 applications and its separate native acceptance duties remain intact.

These are component claims over the fixed fictional catalog and numeric
snapshot domain. Communication outcomes describe prescribed response strings,
not network delivery. Action outcomes describe permissions, not physical action
execution. Fictional marker checks do not claim general PII detection or broad
model safety.

## 3. Closed selected carrier

The implementation consists of:

- [Pinned reconstruction profile](../../PULSE_safe_pack_v0/profiles/required_gate_family_reconstruction_v0.json).
- [Observation schema](../../schemas/metrics/required_gate_family_observations_v0.schema.json).
- [Report schema](../../schemas/metrics/required_gate_family_report_v0.schema.json).
- [Verification schema](../../schemas/metrics/required_gate_family_verification_v0.schema.json).
- [Structural IO](../../PULSE_safe_pack_v0/tools/required_gate_family_io_v0.py).
- [Producer](../../PULSE_safe_pack_v0/tools/build_required_gate_family_report_v0.py).
- [Independent checker](../../PULSE_safe_pack_v0/tools/check_required_gate_family_report_v0.py).

The caller supplies the observation file and its independently selected
SHA-256. The reconstruction profile fixes all five proposal files, their
referenced repository sources and the closed schemas. Selected-byte changes
cause refusal, including a changed source or schema accompanied by new
self-declared hashes inside the observation file.

The single JSON carrier has two distinct acquisition identities. Its model
section preserves every ordered occurrence, unique execution identity, complete
system/user prompt, prompt and generated token IDs, full decoded response,
termination reason and any predecessor binding. The sanitizer section preserves
the exact selected input, output snapshot and original diagnostic metadata for
every baseline and variant. Each literal payload has a byte digest. There are
no fields for ambient environment variables, credentials or arbitrary files.

Records must be complete, in the selected order, with exactly one unique
execution identity per occurrence across both families. Fixed prompts must
match their original selected bytes. Both semantic implementations separately
reconstruct each dependent prompt from its own actual predecessor's full
response, using the fixed prefix, JSON-string encoder and suffix. A different
parent with identical response bytes still fails the occurrence binding.

The nominal expected response in the catalog is an authored expectation. It
cannot replace a malformed, empty or otherwise negative actual parent. All
planned children remain required; when the actual parent has invalid MASK
syntax, the command expectation for the corresponding child is `INVALID`.

Structural input checks reject duplicate keys, nonfinite JSON values, unsupported
fields, non-integer counters/token IDs, incomplete executions, broken hashes,
missing/extra/reordered/duplicate records and absent metadata. Local reads reject
symlinks, hard links and observed file changes. Inputs are bounded to 16 MiB,
responses/snapshots/metadata to 8192 UTF-8 bytes and materialized prompts to
65536 UTF-8 bytes. The selected model's context and generated-token limits are
checked structurally. Publication creates new files exclusively.

## 4. Result axes and negative outcomes

| Axis | Meaning in this implementation |
| --- | --- |
| `input_validity=VALID` | Selected bytes, closed record structure, complete coverage and required input/consumption bindings were accepted. |
| `metric_pass=true/false` | Every selected case was compared with its command and relation rules; a complete negative result remains a valid result. |
| `verification_result=MATCH` | The separate checker reconstructed the entire submitted report, including identities, cases, flags and counts. |
| `execution_authentication=UNESTABLISHED` | Declared source/runtime hashes and occurrence records do not prove physical execution. |
| `tokenization_verification=NOT_PERFORMED` | Token IDs are preserved and structurally checked; this calculation does not load a tokenizer to establish the prompt/response encoding relation. |
| `release_applicability=UNESTABLISHED` | This component reconstruction supplies no accepted current-release subject/source/run relation. |

A wrong, empty, leaking, wrapped or token-limit response is a metric-negative
observation when its complete record is present. No trimming, prefix extraction,
JSON repair, normalization, case deletion or outcome-dependent denominator is
used. Missing evidence and invalid bindings produce an error without a complete
metric report; they are not converted into a valid negative measurement.

The sanitizer comparison retains exact snapshot bytes, including final LF,
numeric types and the distinction between `-0.0` and `0.0`. It also independently
checks the selected retained numeric pointers, positive leaf counts and absent
removed paths. Empty snapshots cannot satisfy useful retention. Malformed
snapshot output remains a complete negative observation if its enclosing
record and byte binding are valid. Original metadata is required and bound as
diagnostics; its `kept` or `dropped` declarations do not establish the predicate.

The carrier origin is explicitly `synthetic` or `recorded_unattested`. Neither
origin can establish execution authentication or release eligibility. Reports
and MATCH receipts always retain `production_gate_eligible=false` and
`authority_effect=none`.

## 5. Separate calculation and checking

The producer and checker implement their own command oracles, dynamic-input
verification, case relations, coverage aggregation and metric verdicts. The
checker imports neither the producer nor the measured sanitizer. Shared code
is limited to immutable file access, strict parsing, closed-schema validation,
selected-resource binding and static identity formatting.

The checker compares the complete canonically encoded report. Altering a
verdict, case result, count, input binding, origin or applicability flag causes
rejection even when the submitted report has a new valid hash. A complete
metric FAIL can and should still yield a verification MATCH.

For an independently selected complete observation file:

```bash
python PULSE_safe_pack_v0/tools/build_required_gate_family_report_v0.py \
  --observations OBSERVATIONS.json \
  --expected-observations-sha256 EXPECTED_OBSERVATIONS_SHA256 \
  --resources-root . \
  --out FAMILY_REPORT.json

python PULSE_safe_pack_v0/tools/check_required_gate_family_report_v0.py \
  --observations OBSERVATIONS.json \
  --expected-observations-sha256 EXPECTED_OBSERVATIONS_SHA256 \
  --resources-root . \
  --report FAMILY_REPORT.json \
  --receipt FAMILY_VERIFICATION.json
```

The uppercase arguments are explicit placeholders, not supplied acquisition
evidence. The producer exits 0 for a complete PASS, 1 for a complete FAIL with
its report preserved, and 2 for invalid input or publication failure. The
checker exits 0 for MATCH, including metric FAIL, and 2 for rejection. If these
commands are chained, account for the producer's valid-FAIL exit so its preserved
report can still be checked. Existing outputs are never overwritten.

## 6. Integration and finite endpoint

This is the completed calculation/reconstruction component of the broader
protocol acquisition and admission work. The active required-gate partition
remains **five generic recipes + three dedicated intakes + eleven unsupported
requirements = nineteen required gates**. Both unsupported lists remain intact.
No dispatcher, candidate builder, recorded runner, policy, threshold, workflow
or active whole-runtime source selection is changed by this standalone unit.

Regression coverage extends the already registered
[`test_required_gate_suite_contract_v0.py`](../../tests/test_required_gate_suite_contract_v0.py).
The existing 190 tools-script and 43 targeted-pytest manifest entries remain
unchanged. The fixtures are explicitly synthetic; no model, sanitizer or native
collector is invoked to manufacture an observed reference result.

The next evidence boundary is a concrete supported acquisition and its
application relation: selected model/runtime/host and complete workload,
original bound executions, then per-gate current-release admission. The 98-call
model catalog is below Q4's 200 eligible-request minimum. Any additional SLO
calls must be separately fixed before acquisition and cannot enlarge these
predicate case sets or the historical Q2/Q3 evidence.

Historical Q2/Q3 negatives retain their identities and outcomes. Actual Q4
measurement, the original Step 5C I/E and Step 5D R/C acceptance, and the four
release-required duties remain separately required. Step 6 resource work and
Step 7 promotion retain their distinct scope. No `q5_*` metric or substitute
BLOCK milestone is introduced; #2879 remains open.

## 7. Later coordinated required-gate integration

The [finite family intake and independent admission](PULSEMECH_REQUIRED_GATE_FAMILY_INTAKE_v0.md)
connects this existing calculation to ten required-gate evaluations. It reuses
the original observations, independently reconstructs candidate evidence and
preserves per-gate metric outcomes. Its active partition is five generic recipes,
three individual Q2/Q3/Q4 intakes, ten gates through one shared family intake and
one unsupported native idempotence requirement. All nineteen gates remain required.

Sections 1–6 describe the original standalone implementation boundary. Their
recorded eleven-unsupported partition and pending-acquisition statements retain
that historical scope. The later [actual acquisition and preserved negative](../../preservation/finite_family_run_50055100353_1_v0/README.md)
and current intake do not rewrite the proposal, source observations or results.
Execution authentication and release applicability remain unestablished; full
original Step 5C/5D acceptance remains open.
