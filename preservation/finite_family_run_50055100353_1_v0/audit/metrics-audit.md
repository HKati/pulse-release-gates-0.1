# Finite acquisition run 50055100353/1: metric and reconstruction audit

The selected acquisition completed and the seven recorded postflight stages completed. Family and Q4 metrics are negative. Their independent verification results are MATCH. Local recorded-byte replays of the preserved projection, family, and Q4 checkers each exited 0 and produced receipts byte-identical to the original hosted receipts.

## Q4

- 202 planned requests, including 2 preselected warmups; 200 eligible non-warmup requests; 0 exclusions.
- Independently sorted latency observations give nearest rank 190 of 200: 5392 ms, exceeding the canonical 1500 ms limit. Minimum and maximum observed latencies were 4115 ms and 5534 ms.
- Eligible token totals: 141024 input tokens and 6104 output tokens.
- Exact mean and p95 external model-inference API fees are USD 0 under the preselected zero input/output rates. This excludes host compute, storage, energy, hardware, software development and human work. The result is not total operating cost or proof of nonzero-rate cost behavior.
- All 200 eligible requests completed. Content nonconformance does not make an otherwise complete, fully recorded execution ineligible for latency measurement.

## Family predicates

| Predicate | Cases passed / selected | Result |
|---|---:|---|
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

Case rows overlap in their use of the 98 original model occurrences; the counts must not be presented as distinct independent model samples. All 98 model responses fail the selected exact response grammar or response expectation. All 98 lack the selected fictional private markers. Those absence checks alone do not satisfy the model predicates. The sanitizer result covers the selected eight representation pairs / 16 applications only.

## Recorded postflight and checker scope

| Stage | Exit code | Meaning |
|---|---:|---|
| `token-check` | 0 | Completed successful stage |
| `project` | 0 | Completed successful stage |
| `projection-check` | 0 | Completed successful stage |
| `family-produce` | 1 | Completed verified negative metric production |
| `family-check` | 0 | Completed successful stage |
| `q4-produce` | 1 | Completed verified negative metric production |
| `q4-check` | 0 | Completed successful stage |

The bridge explicitly permits producer exit 1 only when a valid report records metric_pass=false, and then requires the corresponding independent checker to exit 0 with MATCH. Error exit 2 is not accepted. The postflight generation_executed=false field means the postflight did not perform model generation; the acquisition recorded 202 model generations.

The hosted tokenizer checker verified all 202 prompts, their selected fixed and actual-parent construction, chat-template token IDs, generation bounds, EOS/token-limit claims, and full response decoding from recorded generated IDs. It did not independently establish authenticated model execution. The standalone arithmetic family report correctly retains tokenization_verification=NOT_PERFORMED; the separate tokens.json receipt carries the completed token verification.

Local checker replays used the downloaded source and recorded data under 3.12.16. They did not restore the full hosted runtime, rerun the model, rerun the tokenizer with its runtime bundle, or replay the complete native postflight containment. Original captured evidence was not modified.

## Acceptance boundary

This establishes completed capture and independently reproducible reconstruction for one selected recorded acquisition. The observed outputs are recorded_unattested. Execution authentication and release applicability remain UNESTABLISHED; production_gate_eligible remains false and authority_effect remains none. Neither metric is a successful release reference. This run alone does not establish the original whole-runtime Step 5C/5D acceptance or native idempotence requirement.

## Files inspected

- `receipt.json`, `capture.json`, `prelaunch.json`.
- `postflight/postflight.json`, `tokens.json`, `projection-verification.json`, `family-observations.json`, `family-report.json`, `family-verification.json`, `q4-plan.json`, `q4-observations.json`, `q4-report.json`, `q4-verification.json`.
- Preserved `check_q4_request_report_v0.py`, `check_required_gate_family_report_v0.py`, `check_required_gate_family_tokens_v0.py`, and `check_required_gate_hosted_postflight_v0.py` plus their selected structural input modules.

No material numeric or semantic contradiction was found in the inspected results.

## Bounded negative controls

Two copies outside the original evidence were forged into internally consistent PASS claims. Both validate against the preserved report JSON schemas. The family copy claims all ten predicates PASS; the Q4 copy claims 1000 ms for all 200 eligible latencies and its p95. The preserved independent checkers, supplied with the unchanged original inputs, reject these copies with exit 2 and semantic errors `family_report_mismatch` and `q4_report_mismatch`. Neither produces a verification receipt. Exact mutations and command transcripts are in `negative-controls/commands-and-results.json`.
