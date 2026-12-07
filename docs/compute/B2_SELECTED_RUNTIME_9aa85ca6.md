# B2 selected runtime and bootstrap preparation

This record binds the first data-only verification of this selected CPython
3.11.16 capsule to repository revision `9aa85ca6d6ac59b6f9dd8ba7a888d875a6942a06`.
The measurement subject is the EPF snapshot component on the twelve selected
inputs under the fixed configuration. The owner's scope decision records the
comparison rule and the evidence required from a future acquisition. [Scope decision in #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7490061011)

## Results on the original bytes

| Measurement | Result |
| --- | --- |
| Source containers | One CPython archive, seven wheels and three Debian packages, each checked by size and SHA-256 |
| Restored inventory | 709 regular files, 43,128,526 bytes, each restored with mode `0400` |
| Native dependencies | 12 ELF objects, with a selected provider for all 25 declared interpreter and library bindings |
| Repository sources and data | 23 files checked against the implementation and operator Git revisions |
| Repeatability | Two independent stagings produced byte-identical capsules. Two checker invocations returned byte-identical reports |
| Negative control | The same capsule supplied with an incorrect outer digest was rejected with `capsule_digest_mismatch` |
| Bootstrap preparation | 41 module targets, 42 bindings including the parent package, and 8 schema resources |
| Bootstrap view | 712 files materialized and verified, 43,386,977 bytes, zero launches |

The capsule is 14,939,523 bytes. Its SHA-256 is
`bb98319e5bfde183b617d14ac7a8d4ee0e71224fea22d912589df70508b84db2`.

The selection includes 511 standard-library files and all 163 regular members
of the seven wheels. The archive member for the Python executable was copied
directly from the pinned upstream archive. The selected `rpds` extension
requires `libgcc_s.so.1`. Its selected provider comes from the original
`libgcc-s1_14.2.0-19_amd64.deb`, with the associated copyright file from
`gcc-14-base`. The original wheel notices remain at their distribution paths.
The Python selection omits optional components such as Tk, packaging tools and
the `_crypt` extension. The source manifest maps each selected path to its
original archive member or its Git path and revision.
[Source manifest](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/source_manifest.json) · [Runtime selection](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/runtime_selection.json)

The operator selection uses the v0 schema's `observed` designation for
preparation with Git source checks. The preparation report records zero operator
applications. The bootstrap declarations identify seven built-in modules and a
frozen `os` from registration tables in the selected executable. Actual import
origins and loader resolution still require execution evidence.
[Operator preparation](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/preparation_report.json) · [Static module tables](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/interpreter_module_static_tables.json)

## Reproduction and records

Use the unmodified runtime and bootstrap verifiers from the source revision.
The preserved input files for their commands and the exact reports are indexed
by SHA-256. The preservation package includes the capsule, the eleven original
archives and an offline reconstruction script. Replay requires the Git objects
for both revisions, including the operator sources from `97ab500bb9936c27632e1f40ab891d2442476786`.
[File digests](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/SHA256SUMS) · [Runtime contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_RUNTIME_v0.md) · [Bootstrap contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_BOOTSTRAP_v0.md)

[Runtime check](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/verification.json) · [Restoration](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/restoration.json) · [Digest control](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/wrong_digest_control.json) · [Bootstrap plan](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/bootstrap_plan.json) · [Plan check](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/bootstrap_plan_verification.json) · [View materialization](../../preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/bootstrap_view_materialization.json)

## Open acceptance conditions

The next B2 acceptance step requires a supported, qualified execution path for
this exact capsule and plan. The December 5 native guard record still ends in
case 20 with an unresolved refusal. Any native retry requires its own scoped
owner decision. The selected interpreter, bootstrap probe and worker were never
launched in this preparation. The 24 EPF applications and their paired snapshots
remain outstanding. Release-gate applicability is a separate open obligation.

`native_retry_authorized=false`, `b2_complete=false`, `metric_pass=null`,
`authority_effect=none`. Rebuild the static record when the selected bytes,
source revisions, provider bindings or verifier inputs change.
[Native evidence cutoff](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md) · [Tracking issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
