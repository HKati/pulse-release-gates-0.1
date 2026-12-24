# PULSEmech — Language Relation Replay v0

## 1. Scope and integration base

LRM-06 preserves one exact language-relation input and its deterministic
verification, comparison and impact results in an offline replay capsule. Replay
actually executes the existing LRM-02, LRM-03 and LRM-04 measurement path again.
It does not establish replay by comparing two previously saved reports.

This implementation builds on LRM-05 (PR #3036) and integrates with
`HKati/pulse-release-gates-0.1` at commit
`d4ffaf9f648a84baa49c1aee505a56257b7082ff` (PR #3132).

The historical source baseline in
[`language_relation_measurement_v0_baseline.json`](../contracts/language_relation_measurement_v0_baseline.json)
retains its recorded commit and tree. The frozen LRM-01 profile, input,
verification, measurement and manifest schemas keep their original bytes and
historical development status. This document records the later replay
implementation; it does not rewrite those historical claims.

The acceptance obligations are **A19** actual recomputation, **A20** release
non-interference and **A23** deterministic-core/execution-receipt separation in
the [development plan](PULSEMECH_LANGUAGE_RELATION_MEASUREMENT_v0_PLAN.md).
The [technical contract](PULSEMECH_LANGUAGE_RELATION_MEASUREMENT_v0_CONTRACT.md)
continues to define relation, evidence, scope and authority semantics.

### Meaning of a matched replay

`matched` means that the preserved inputs, selected independent premises and
bound evaluator produced byte-identical deterministic artifacts in the checked
runtime environment. A measured `CHANGED`, `BROKEN` or `UNDETERMINED` result can
therefore have a matched replay. A replay does not establish that a relation is
preserved, that an utterance is true, that an extraction is correct, or that a
release is authorized.

## 2. Entry points

The command-line entry point is
[`tools/replay_language_relations_v0.py`](../tools/replay_language_relations_v0.py).
It provides two explicit operations:

```bash
python tools/replay_language_relations_v0.py pack \
  --input examples/language_relation_adapter_v0/responses/en_identity.json \
  --package-root examples/language_relation_adapter_v0 \
  --output-dir /work/lrm06/en-identity-capsule
```

The input above is an authored synthetic LRM-05 control. Replaying it is not a
live language-model experiment or an extraction-accuracy measurement.

`pack` recomputes all three core artifacts and publishes the exact input,
referenced source/context files and required runtime material. Retain the
manifest SHA-256 printed by that operation independently of the capsule.

```bash
python tools/replay_language_relations_v0.py replay \
  --capsule /work/lrm06/en-identity-capsule \
  --expected-manifest-sha256 "REPLACE_WITH_RETAINED_64_HEX_SHA256" \
  --output-dir /work/lrm06/en-identity-replay-1
```

Replace the placeholder with the independently retained, 64 lowercase
hexadecimal SHA-256 digits. Replay requires that explicit selection; it never
reads an expected manifest pin from another file in the submitted capsule. A
digest selects content and does not authenticate its author or prove its
meaning.

Both output directories must be new. Publication retains repository-relative
paths, creates regular files through no-follow directory descriptors and writes
the terminal manifest or receipt last. It never replaces a preexisting output
directory. On failure it removes only files/directories owned by that publication
attempt.

The Python interface is
[`tools/language_relation_v0/replay.py`](../tools/language_relation_v0/replay.py):

```python
build_capsule(
    input_path,
    *,
    package_root=None,
    trust_config=None,
    comparison_trust_config=None,
    impact_trust_config=None,
    implementation_base=None,
)  # -> mapping of relative payload paths to exact bytes, including manifest.json

replay_capsule(
    capsule_root,
    *,
    expected_manifest_sha256,
    trust_config=None,
    comparison_trust_config=None,
    impact_trust_config=None,
)  # -> {"receipt": receipt_object, "payloads": output_path_to_bytes}
```

The optional `implementation_base` is a separate integration record under the
frozen manifest schema. It does not replace the historical source baseline and
does not substitute a remote commit URL for preserved evaluator bytes.

## 3. Preserved package and exact bindings

The capsule uses
[`language_relation_manifest_v0.schema.json`](../schemas/language_relation_manifest_v0.schema.json)
without extending it. Each payload has a unique relative path, role, byte length
and SHA-256. Payloads are sorted by path; declared dependencies are sorted by
name.

| Capsule path | Preserved content |
| --- | --- |
| `manifest.json` | Historical/integration bindings, profile/evaluator reference, payload inventory and offline replay requirements. |
| `inputs/input.json` | Exact input bytes, including inline source/context text where present. |
| `inputs/<source locator>` | Exact bytes for a declared `package_path` source or context; its original relative locator is retained. |
| `premises/source/` | Selected source-trust configuration bytes and its declared records. |
| `premises/comparison/` | Selected comparison-trust configuration bytes and its declared reviews. |
| `premises/impact/` | Selected impact-trust configuration bytes and its declared reviews/observations. |
| `evaluator/` | Required repository-relative evaluator, launcher, profile, schema and baseline files. |
| `dependencies/` | Preserved importable third-party files, package resources and distribution metadata. |
| `runtime/environment.json` | Runtime identity, dependency identities and replay-runner reference. |
| `runtime/options.json` | Fixed replay options: impact enabled and the selected trust kinds. |
| `core/verification.json` | Actual checks from the complete measurement path. |
| `core/measurement.json` | Relation results, scopes, witnesses, introduced relations and unresolved obligations. |
| `core/impact.json` | Complete finite-model support/condition and separately evidenced observation results. |

Configuration custody copies use the fixed basename `config.json`. Their bytes
and the original relative record locators remain unchanged. An input, source or
premise locator colliding with a control path is rejected.

The deterministic payload paths are exactly:

```text
core/impact.json
core/measurement.json
core/verification.json
```

The impact artifact uses the existing `measurement` manifest role. The replay
entrypoint is fixed to `evaluator/tools/replay_language_relations_v0.py`; a
capsule cannot choose another executable. Neither `manifest.json` nor a replay
receipt is listed as a payload. Diagnostic exports are produced separately and
do not require changing the frozen payload-role enumeration.

Paths cannot escape through `..`, absolute paths or symlinks. Duplicate paths,
missing or undeclared files, nonregular files, source/control collisions and
changed input snapshots fail admission. Hashes bind bytes; schema validity and
byte integrity remain separate from semantic verification.

## 4. Trusted launcher and offline environment

The caller supplies an already trusted installed LRM-06 launcher and its pinned
Python/dependency environment. Before execution, the preserved evaluator,
runner, schemas, profile and dependency files must match that installed snapshot
exactly. Matching a package's own manifest is not sufficient permission to
execute arbitrary code carried by that package.

The runtime record includes the Python implementation/version, cache tag, SOABI,
platform, machine, byte order, Unicode version, interpreter executable SHA-256
and standard-library inventory SHA-256. Dependency identities bind installed
importable content and required resources/metadata. Python bytecode caches,
installation entry scripts and `.pth` startup hooks are not replay inputs.

The isolated child uses the preserved evaluator/dependency snapshot under
`-I -S -B`, with `-X pycache_prefix` pointing to a fresh private empty cache
directory. The cache prefix prevents ambient standard-library bytecode caches
from supplying unbound code; `-B` prevents new cache writes. Symlinked
standard-library import directories and standalone sourceless `.pyc`/`.pyo`
files are rejected as unsupported runtime material. Only the declared
evaluator/dependency import roots and the selected standard library are
available to the measurement path. Saved core reports,
the manifest and fixture oracle files are excluded from that child's input
snapshot. The worker executes the fixed
`impact.measure_impact_bundle` path, which recomputes source verification,
comparison and impact. It does not launch a model, fetch dependencies or install
packages. A network audit denial, bounded worker output and timeout constrain
execution.

This is **bounded offline replay with explicit runtime prerequisites**. The
interpreter and standard-library identity are checked; operating-system and
shared-library behavior remain outside that attestation. The capsule is not a
hermetic operating-system image, a universal Python installer or a
cross-platform portability claim. A missing or different required runtime must
remain an explicit binding gap. Replay never silently substitutes current
`main`, a newer evaluator or a different dependency installation.

## 5. Independent trust selection

All three existing trust arguments are supported during both packing and
replay:

```text
--trust-config
--comparison-trust-config
--impact-trust-config
```

Each argument retains its current LRM-02/03/04 meaning. At pack time the existing
loaders validate the independently selected configurations and their declared
records. The capsule preserves those bytes for custody and later comparison.

At replay time the caller must independently supply every trust kind recorded
in the capsule. The selected configuration and record bytes must match the
custody copies exactly. Missing, extra or mismatched trust selections block
recomputation. Configurations and their payloads must be outside the **entire
capsule**, not merely outside its `inputs` subdirectory. Symlinked trust paths
remain prohibited.

The runner never treats a bundled acceptance inventory, source verification,
comparison review or observed-event record as independent acceptance merely
because it was preserved. After checking the caller's selection, it stages the
same bytes in a separate sibling trust tree for the unchanged loaders. Original
absolute storage locations are not bound, so an externally preserved trust store
may be relocated while retaining its configuration bytes and relative records.

Configuration byte identity matters: the existing verifier includes those
digests in evidence references. Silent locator rewriting or acceptance
promotion would change both the premise and the deterministic result.

Candidate-only input continues to mean `candidate_structures`. Independently
accepted references remain conditional `reference_interpretation` claims, and
controlled-profile results keep `controlled_source_profile`. Replay adds no new
acceptance basis and does not establish real-world truth.

## 6. Replay receipt and execution states

The mutable execution artifact follows
[`language_relation_replay_receipt_v0.schema.json`](../schemas/language_relation_replay_receipt_v0.schema.json).
It records a fresh receipt ID, UTC start/finish times, selected and observed
manifest hashes, evaluator/runner/runtime bindings, check results and artifact
comparison digests.

Exactly seven checks are recorded once each:

```text
manifest_binding
payload_integrity
evaluator_binding
dependency_binding
runtime_binding
external_trust
recomputation
```

A completed check has `pass` or `fail`; an unperformed or incomplete check has
no result and explains why. A completed failure also retains its reason.

| Replay outcome | Required execution state | Reproduction status |
| --- | --- | --- |
| `matched` | All prerequisite checks pass; recomputation completes; all three actual core byte digests equal the preserved digests. | `bounded_replay_only` |
| `different` | All prerequisite checks pass; recomputation completes; at least one actual core byte digest differs. | `not_reproduced` |
| `blocked` | A prerequisite fails; recomputation is not run; no recomputed artifact is claimed. | `not_tested` |
| `execution_error` | Prerequisites pass, but recomputation does not complete; no completed comparison is claimed. | `not_reproduced` |

Malformed/unsafe global input raises `InputError` before it can become a valid
receipt. Structurally valid but unsuccessful binding yields a blocked receipt.
Execution errors remain separate from relation uncertainty. A receipt cannot
turn a missing, unperformed or failed check into `matched`.

Completed replay publishes recomputed `verification.json`, `measurement.json`
and `impact.json`, plus `diagnostic.json`, `diagnostic.md` and
`replay_receipt.json` in the new output directory. A blocked or execution-error
result publishes its receipt without claiming recomputed artifacts. The
manifest's `receipt_path` names `replay_receipt.json` in this separate execution
output; the original capsule is not rewritten.

| CLI exit code | Meaning |
| --- | --- |
| `0` | Capsule packed successfully, or replay matched. |
| `1` | Recomputation completed but differed from the preserved deterministic bytes. |
| `2` | Invalid input/configuration or a blocked required binding. |
| `3` | Execution or publication failed. |

These process results are not semantic preservation or release decisions.

## 7. Diagnostic export and core independence

The machine-readable projection follows
[`language_relation_diagnostic_v0.schema.json`](../schemas/language_relation_diagnostic_v0.schema.json).
Its version is `language_relation_replay_diagnostic_v0`. It embeds the **complete
measurement and impact objects** and binds them, together with verification,
through exact artifact IDs and byte digests. Frozen measurement/impact schema
references resolve only through explicitly registered local resources; no
network schema lookup is permitted.

The full objects retain every status axis, target assessment/relation state,
representation basis, claim scope, unresolved obligation, witness, introduced
relation and impact record. Joint conditions and higher-arity structures are
preserved rather than projected into unrelated pairwise edges. The Markdown
report is a readable diagnostic view tied to those artifacts. Neither output
provides an aggregate semantic PASS or a new proof of its own source meaning.

The projection API consists of `diagnostic_projection(core)` and
`diagnostic_markdown(diagnostic)`. The replay path supplies the recomputed
verification, measurement and impact objects. The public projection/render
helpers also check the supplied records' subject and artifact-reference
bindings, including the embedded objects' IDs and digests, rather than relying
only on schema validity. These consistency checks do not independently prove
that a caller-supplied record came from an earlier execution; that claim remains
bound to the actual replay path and its execution receipt.

A second replay changes the receipt ID, timestamps and observed execution
context. It must not change the deterministic measurement core solely because a
new replay happened. In particular, the core's original `reproduction_status`
is retained. Replay reproduction belongs to the new receipt, and never rewrites
the measured observation, binding, consistency or causal statuses.

## 8. Bounds and publication

The capsule is limited to **4096 payload files**, **64 path components** per
locator and **64 MiB** of aggregate payload bytes. A dependency binary is
limited to **16 MiB**. Existing strict
JSON and source readers retain their **4 MiB JSON** and **1 MiB source** limits,
duplicate-key rejection and structural bounds. Worker execution is bounded by
the declared runtime timeout, with a default of **60 seconds**.

The complete diagnostic JSON has its own **8 MiB** output limit and is validated
as a complete object against locally registered schemas. The Markdown export
retains that full projection in an escaped JSON block with its provenance
header. It is not passed through the narrower single-core JSON reader or
silently shortened to fit it.

The capsule records a single exact input; it is not an implicit batch evaluator.
LRM-05 admitted inputs can be packed individually. Its selected case inventory
and failed/missing capture accounting remain LRM-05 outputs and are not silently
collapsed into replay success counts.

Resource exhaustion, missing evaluator/dependency material, unsafe paths and
publication failure do not produce successful replay artifacts. Original core
bytes are never truncated to make a comparison succeed, and output publication
never overwrites a previous receipt.

## 9. Release-authority separation and acceptance tests

The normative release chain remains:

recorded release evidence → `status.json` → declared gate policy → materialized
required gate set → `check_gates.py` → primary CI allow/block.

LRM replay and diagnostic artifacts are outside that chain. Both new schemas
fix `authority_effect="none"` and `release_authority_activation=false`; embedded
measurement and impact artifacts retain `authority_status="none"`. Candidate,
reference and profile scopes remain explicit. A passing replay cannot activate
a release gate or supply missing release evidence.

[`tests/test_language_relation_replay_v0.py`](../tests/test_language_relation_replay_v0.py)
exercises the implementation's acceptance boundary:

- **A19:** regenerate the verification/comparison/impact artifacts from exact
  preserved inputs; detect changed reports even after wrapper rehashing;
  reject missing or mismatched evaluator, dependency and external-trust
  premises; keep oracle files out of the worker.
- **A20:** hold normative inputs fixed and verify that absent, present or
  altered LRM diagnostic material does not change actual release evaluation.
- **A23:** retain stable deterministic bytes across repeated executions while
  creating distinct receipts; preserve complete scopes, axes, unresolved and
  joint/higher-arity records in exports.
- Exercise blocked, execution-error and mismatch receipts, unsafe paths,
  schema state constraints, publication collision/rollback behavior and
  explicit CLI outcomes.

These are implementation acceptance obligations, not a claim of general
natural-language accuracy, external-run independence or cross-platform replay.
Hosted CI and recorded local checks establish only the validations actually
executed for their exact source versions.
