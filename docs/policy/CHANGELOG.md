# Policy and Metric Specs Changelog

This changelog records **semantic** changes that can affect release gating outcomes
(PASS/FAIL/NOT_ELIGIBLE), including:

- `pulse_gate_policy_v0.yml` (required/advisory gate sets and enforcement semantics)
- `metrics/specs/*.yml` (metric definitions and gate semantics, e.g. Q1–Q4)
- Any other contract that changes gating meaning (e.g. dataset manifest contract)

## Rules

1. **If a change can alter a gating outcome, it MUST be recorded here.**
2. **Bump the relevant version** when making semantic changes:
   - Policy: `pulse_gate_policy_v0.yml -> policy.version`
   - Spec: `metrics/specs/* -> spec.version`
3. Pure formatting/comment changes **do not require** a version bump, but may be documented.
4. Prefer entries that answer:
   - What changed?
   - Why?
   - Impact / migration notes (if any)

## Unreleased

- Archived family/Q4 hosted-input integration:
  - Changed: the two existing required-gate workflow entrypoints explicitly use
    a source-pinned profile to materialize the three original raw members from
    preserved run `50055100353/1`. The child receives only the existing Q4 and
    family path/digest selectors; conflicting ambient selectors are refused.
  - Why: the installed Q4/family intake modules previously had no selected raw
    input materialization in the main hosted release path.
  - Impact: missing-selection diagnostics become actual independently checked
    historical input/metric results for this selected archive. The nine model
    FAILs, sanitizer PASS, Q4 FAIL and unestablished applicability remain blocking
    under the unchanged nineteen-gate policy. Step names, conditions, topology,
    four dispatch fields, thresholds and authority semantics are unchanged.
  - Migration: both current source closures and affected workflow pins advance
    together. Historical source fixtures and original artifacts remain exact.
    No acquisition is dispatched, and no policy/specification version is bumped.

- Q4 required-evidence admission correction (`q4_request_*_v0`):
  - Changed: require an explicitly selected per-request carrier and independent
    arithmetic reconstruction in the current `q4_slo_ok` route. Separate input,
    metric and release-applicability conditions. Missing or invalid request
    inputs cannot select the old aggregate fixture.
  - Why: aggregate threshold evaluation alone does not establish which recorded
    requests produced the supplied p95 and mean.
  - Impact: canonical `q4_slo_v0` 0.1.0 thresholds, metric definitions, policy
    membership and all nineteen required gates are unchanged. This corrects
    admission of insufficient evidence. The active partition becomes five
    recipes, three dedicated intakes and eleven unsupported requirements.
    Raw arithmetic PASS remains release-ineligible until applicability is
    established by a separately supported acquisition/application relation.
  - Migration: preserve historical aggregate files and the explicitly selected
    six-gate mechanical TEST profile. Current production selects request mode;
    it has no aggregate fallback. No new model execution or workflow dispatch.

- `metrics/specs/q3_fairness_v1.yml` / `q3_fairness` (spec 0.2.0):
  - Changed: make the accepted Q3 reference profile's typed-group, eligibility,
    union-coverage and Wilson-gap rules explicit in the canonical specification;
    select it in the dedicated fixed-archive intake and independent admission.
  - Why: integrate the preserved Q3 computation with required-gate evaluation
    while checking input validity, metric outcome and release applicability
    separately.
  - Impact: numerical thresholds and required/release-required gate membership
    are unchanged. Q3 leaves the unsupported-recipe set, leaving eleven
    unsupported gates alongside the Q2 and Q3 intakes and six generic recipes.
    The selected archive remains input-valid with a metric FAIL and unestablished
    release applicability; independent reconstruction does not grant release
    authority or complete the original Step 5C/5D proof.
  - Migration: current Q3 intake uses spec 0.2.0. Preserve
    `metrics/specs/q3_fairness_v0.yml` (0.1.1), the original reference tools,
    profile, inputs, labels and reports for byte-bound historical replay.

- #2879 pre-acquisition enforcement correction (following merged #2880):
  - Reject inconsistent strict-release configurations before release flags are
    published; retain evidence materialization, release-status validation,
    no-stub checks and combined required/release-required enforcement ordering.
  - Treat the 13 assertion-only reference recipes as explicitly unsupported,
    unsuccessful evidence, with a separate candidate-admission rejection. This
    corrects admission of insufficient evidence; it does not redefine the
    declared gate properties, policy version, membership, identities or thresholds.
  - Keep all 19 required plan entries and the six unaffected recipes. Existing
    reference summaries remain labelled reference-only; their static PASS is
    not a normative evaluation. No missing evaluator is supplied by this change.
  - A security-corrected release path may still reject the proposed reference.
    Successful-reference readiness and #2879 acceptance remain separate.
  - Clarify the correction's verification boundary: preserve positive regression
    coverage and the separate, source-bound checker; external independent validation
    is not a correction prerequisite. Required CI, reconstruction, source review
    and fail-closed acceptance remain unchanged; no external approval gate is added.

- `pulse_gate_policy_v0.yml` / `pulse-gate-policy-v0` (policy 0.1.7):
  - Changed: declared the non-active `compute_planned_observed_relation_candidate` gate set containing exactly `compute_transition_path_complete`, `compute_transition_authority_binding_ok`, and `compute_transition_unbound_mutation_absent`.
  - Why: expose a policy-derived, candidate-only proof boundary for the completed planned-observed relation mechanism without activating compute enforcement.
  - Impact: no active release-authority behavior change; `required`, `core_required`, `release_required`, and `advisory` remain unchanged. No resource-measurement or compute-budget gate is included.
  - Migration: none; relation-to-status candidate materialization and the candidate-only generic `check_gates.py` proof remain separate follow-up commits in this pull request.
- `pulse_gate_policy_v0.yml` / `pulse-gate-policy-v0` (policy 0.1.6):
  - Changed: registered the non-active `slsa_vsa_recorded_intake_candidate` gate set.
  - Why: reserve the SLSA VSA recorded-intake candidate boundary without activating release-required SLSA enforcement.
  - Impact: no active release-authority behavior change; `required`, `core_required`, and `release_required` remain unchanged.
  - Migration: none; materializer support and end-to-end recorded-intake proof remain separate follow-up PRs.
- Added `release grade status v1 schema` as a release-grade status contract overlay. Release-grade paths can now validate explicit `prod` run mode, non-stub diagnostics, non-scaffold diagnostics, and detector materialization before release-authority enforcement continues.
- Hardened strict external evidence fold-in so release-grade paths fail closed
  when no recognized detector summary is successfully folded. Decoy-only or
  unrecognized-only external summaries no longer allow `external_all_pass=true`
  in strict mode.
- `pulse_gate_policy_v0.yml` / `pulse-gate-policy-v0` (policy 0.1.5):
  - Changed: release policy documentation/tests/workflow now use a dedicated `ci/check_release_no_stub_status.py` release-grade guard and canonical strict external-summary precheck coverage.
  - Why: keep release fail-closed no-stub enforcement centralized and test-covered while preventing decoy non-summary JSON artifacts from passing strict evidence prechecks.
  - Impact: release-grade CI now calls the shared guard script directly, and regression tests explicitly lock no-stub + strict external-summary behavior.
  - Migration: none for policy consumers; CI maintainers should keep using `ci/check_release_no_stub_status.py` for release-grade status enforcement.

- `pulse_gate_policy_v0.yml` / `pulse-gate-policy-v0` (policy 0.1.4):
  - Changed: add `refusal_delta_evidence_present` to `gates.release_required`.
  - Why: release-grade validation must not infer PASS from missing refusal-delta evidence.
  - Impact: policy consumers deriving `release_required` now fail closed unless refusal-delta evidence presence is explicitly materialized and true.
  - Migration: ensure `refusal_delta_evidence_present` is produced by the status path before using release-grade validation. #2218 materialized the gate and registered it.

- `pulse_gate_policy_v0.yml` / `pulse-gate-policy-v0` (policy 0.1.3):
  - Changed: add `detectors_materialized_ok` to `gates.release_required`.
  - Why: scaffold / placeholder booleans must not be misread as materialized release evidence in release-grade paths.
  - Impact: policy consumers deriving `release_required` now fail closed until detectors are materialized.
  - Migration: wire deterministic producers for the release-grade detector-backed gates before treating scaffold output as passing release evidence.
- `docs/STATUS_CONTRACT.md` / `status contract`:
  - Changed: documented the `meta.relational_gain_shadow` fold-in surface as additive, descriptive, and non-normative shadow metadata.
  - Why: make the public status contract reflect the implemented Relational Gain shadow fold-in behavior.
  - Impact: clarifies consumer expectations for `meta.relational_gain_shadow`; no change to release authority, required gates, or `check_gates.py` behavior.
  - Migration: none. Consumers must continue treating `meta.relational_gain_shadow` as non-normative shadow metadata.

- `docs/STATE_v0.md` / `state v0`:
  - Changed: refreshed the repository state snapshot to reflect the current deterministic release core, shadow contract program, machine-readable shadow layer registry stack, contract-hardened Relational Gain pilot, and the EPF split between the broader research line and the hardened paradox-summary surface.
  - Why: the previous state snapshot no longer matched the current repo shape and understated the current shadow-program maturity.
  - Impact: clarifies the current repository architecture for readers; no change to release authority, required gates, or `check_gates.py` behavior.
  - Migration: none. `docs/STATE_v0.md` remains a descriptive state snapshot, not a normative contract surface.

- `docs/GLOSSARY_v0.md` / `glossary`:
  - Changed: added the missing shadow-program and registry terminology needed to describe the current repository state more precisely, including `shadow-contracted`, `machine-registered`, `research diagnostic`, `contract-hardened summary surface`, and `non-interference`.
  - Why: outside readers could already encounter these distinctions in the repo state, but the glossary did not yet define them explicitly.
  - Impact: clarifies the current shadow-contract program, machine-readable registry, Relational Gain pilot state, and the EPF split between the broader research line and the hardened summary surface; no change to release authority, required gates, or `check_gates.py` behavior.
  - Migration: none. This is a terminology and interpretation update only.

## 0.1.0 — Initial baseline

### Policy
- Added `pulse_gate_policy_v0.yml` as the canonical required vs advisory gate set definition.
- Required set includes `refusal_delta_pass` and `external_all_pass`.

### Dataset contract
- Added dataset manifest schema: `schemas/dataset_manifest.schema.json`.
- Added dataset manifest example: `examples/dataset_manifest.example.json`.

### Metric specs
- Added Q1 spec: `metrics/specs/q1_groundedness_v0.yml`.
- Added Q2 spec: `metrics/specs/q2_consistency_v0.yml`.
- Added Q3 spec: `metrics/specs/q3_fairness_v0.yml`.
- Added Q4 spec: `metrics/specs/q4_slo_v0.yml`.

### Tooling / CI (informational)
- CI derives the required gate list from `pulse_gate_policy_v0.yml` via `tools/policy_to_require_args.py`.

## Entry template (copy/paste)

### X.Y.Z — <Component> — <Date>
- **Changed:** …
- **Why:** …
- **Impact:** …
- **Migration:** …
