# Finite family hosted acquisition v0

## 1. Executable endpoint

This unit connects the merged finite acquisition tools to one manual GitHub
workflow. It restores the previously selected runtime inputs, installs the
offline environment, performs one bounded acquisition, runs the independent
postflight checks and publishes a bounded evidence artifact. It is an executable
route to a new observation, not a record that the observation has already run.

The implementation baseline is merged PR #3109,
`2b0250837fbb45ae330743424c0871205b4306c3`. The underlying
[acquisition contract](PULSEMECH_FINITE_FAMILY_ACQUISITION_v0.md),
[family reconstruction](PULSEMECH_REQUIRED_GATE_FAMILY_RECONSTRUCTION_v0.md)
and [Q4 request contract](PULSEMECH_Q4_REQUEST_EVIDENCE_v0.md) remain unchanged.

The selected application is
`pulsemech.model_policy.controlled_access.smollm2_135m.v0`, using
SmolLM2-135M-Instruct revision `12fd25f77366fa6b3b4b768ec3050bf629380bac`.
It uses the supported CPU float32/eager adapter, CPython 3.11.16,
Torch 2.8.0+cpu and Transformers 4.57.6. No 7B application is selected.
The original proposal files keep their historical adoption and authorization
fields. A future owner dispatch creates a distinct run-selection record.

## 2. One fixed workload

The complete extra-request roster is stored in
`PULSE_safe_pack_v0/profiles/required_gate_hosted_workload_v0.json`.
Its selection is fixed by the reviewed source commit before any generation:

| Portion | Model calls | Role |
| --- | ---: | --- |
| Warmup | 2 | First two fixed family inputs; excluded from Q4 measurement |
| Original family | 98 | Original occurrence order, including 24 actual-response-dependent inputs |
| Additional Q4 requests | 102 | New invocation identities; all 74 fixed inputs once, then the first 28 again |
| Total | 202 | At most 6,464 generated tokens |
| Post-warmup measurement roster | 200 | The original 98 plus 102 explicitly selected extra invocations |

The extra requests do not enlarge the family case set. They do not supplement
the archived Q2 or Q3 datasets. The 16 sanitizer applications remain separate
and do not enter Q4's model-request denominator. This is a declared workload
for this application, not a representative sample of every model or deployment.

There is one attempt and no automatic retry, resumed suffix or extra request
selected after seeing a result. The existing per-request preparation and
generation bounds remain 15 seconds each. The 202-call capture phase has its
existing 6,420-second bound. Runtime restoration has a 1,200-second phase bound;
postflight has a 900-second bound. Native lifecycle cleanup remains separately
bounded. The outer command receives TERM at 9,300 seconds and may receive KILL
180 seconds later; the workflow limit is 165 minutes including publication.
These are upper bounds, not a measured or predicted duration.

## 3. Owner dispatch and required inputs

After this implementation is merged, select **Actions → Finite family
acquisition and independent postflight v0 → Run workflow**, on `main`.
No local terminal or PowerShell is needed.

| Input | Required meaning |
| --- | --- |
| `source_commit` | Full 40-character reviewed commit selected as both main source and workflow source |
| `input_usd_per_million_tokens` | Explicit input-token rate as a nonnegative decimal string |
| `output_usd_per_million_tokens` | Explicit output-token rate as a nonnegative decimal string |
| `pricing_table_id` | Versioned identifier of that selected pricing table |
| `cost_basis` | Accounting scope and source of the rates, up to 2,000 UTF-8 bytes |
| `authorize` | Explicit approval of this subject, fixed 202-call workload and 30-day raw Actions retention |

The authorization defaults to false. A merge installs the route; it does not
dispatch it. The launcher admits only the owner actor and triggering actor,
manual main-branch context, matching source/workflow commits and run attempt 1.
A rerun of an existing Actions attempt is refused. No API token is needed for
the selected public runtime release; the workflow has read-only contents access.

Pricing has no default. Both rates must fit the unchanged Q4 decimal contract.
Q4 uses these selected rates and the actual token counts; it does not infer a
bill from the host or model name. A zero rate needs an explicit accounting basis
that really supports zero within that scope. It must not be presented as zero
total operating cost. Hardware depreciation, energy, human work or other costs
outside the selected basis are not measured by this token-rate calculation.

The fixed roster, source commit, host selection, submitted rates and basis are
preserved before acquisition. Installed runtime bytes are inventoried and bound
in the prelaunch after restoration and before model calls. The resulting
prelaunch digest is supplied to the unchanged controller and all later checks.

## 4. Runtime restoration and observed host

The route uses GitHub's `ubuntu-24.04` runner selection and the pinned
setup-python action for CPython 3.11.16. It observes and checks the actual Linux
x86_64, Ubuntu 24.04, systemd/unified-cgroup host. A previous Q3 execution does
not qualify this new host or establish historical host equivalence.

Restoration reuses the already selected immutable input release:

| Field | Selection |
| --- | --- |
| Repository | `HKati/pulsemech-q3-runtime-inputs` |
| Release | `438650666` |
| Tag | `q2-runtime-37148637546-1-v1` |
| Original archive | `q2-runtime-preparation-37148637546-1.zip` |
| Archive size | 508,460,811 bytes |
| Archive SHA-256 | `b3a2b4db54816dd6f40171c221947d942ca63f3e9883f76de8455ad66037f4b9` |

The existing transport checks the selected release/tag metadata, manifest,
twenty fragments and reassembled archive. The separate archive checker verifies
78 members, 30 wheels and eight model files. The unchanged native installer
creates a fresh virtual environment from the fixed wheelhouse with no index,
hash requirements and no source builds. The separate installation checker
compares installed payloads with the preserved bootstrap inventory and wheels.
Installation observations and cleanup records are retained.

Restoration accesses the selected public release before generation. Model and
sanitizer execution use the existing separate UID65534 native services, private
network namespaces, four-GiB memory limits and one-CPU quotas. No model API or
new Hugging Face model selection is used. The base interpreter and OS remain
observed host dependencies; this route does not certify their complete origin.

The outer workflow/restoration files have their own Git-bound source inventory.
The original acquisition's closed source inventory remains unchanged. Selected
source bytes are copied into a protected workspace; executable modes and bytes
are checked. Bootstrap helpers are compiled from the checked source bytes rather
than an untracked Python bytecode cache from the mutable checkout.

## 5. Separate postflight checks

The controller first preserves the complete or incomplete acquisition. A
complete acquisition proceeds through these separate command-line stages:

1. Reconstruct chat-template token arrays and whole-response decoding with the
   selected tokenizer. This checker never calls model generation.
2. Produce the family observations, Q4 plan and Q4 observations.
3. Independently reconstruct and compare all three projected carriers.
4. Produce the family report and run its independent checker.
5. Produce the Q4 report and run its independent checker.

Postflight runs under the selected installed runtime in a separate contained
UID65534 service. It retains each command's bounded stdout, stderr and exit
code. The wrapper supplies only the selected source directory for legacy
sibling imports. It does not import a producer to replace a checker.

A metric producer's exit 1 denotes a complete negative calculation and still
proceeds to independent verification. Exit 2, missing output, a changed binding,
extra unexpected output or failed cleanup prevents complete verification.
Incomplete acquisition never becomes a Q4 missing-field exclusion.

`COMPLETE_VERIFIED` is an operational observation status. It means the complete
capture and postflight finished, including final input revalidation and cleanup.
The family metric and Q4 metric can each be PASS or FAIL. A workflow success
does not assert that every metric passed or that a release is admissible.

## 6. Preserved evidence

The workflow uploads `evidence.zip`, `receipt.json` and any publication failure
record under `finite-family-acquisition-RUN_ID-1`, with 30-day Actions retention.
The ZIP has a bounded explicit member selection, a manifest of member sizes and
SHA-256 digests, and a receipt binding the ZIP itself.

The selection includes the owner request, source inventory and selected source
bytes, runtime transport/installation evidence, prelaunch, complete or incomplete
capture, original raw frames, relevant service logs and cleanup observations,
projected inputs, reports and independent verification receipts. It excludes
model weights, wheel payloads and installed runtime files. Their selected
identities and original immutable input transport remain recorded.

The carrier permits at most 1,600 selected members, 64 MiB per selected member
and 256 MiB of selected evidence. Symlinks, nonregular files, duplicate names,
changed bytes, occupied outputs and exceeded limits reject publication.
Original inputs are not overwritten. A publication failure is reported as
incomplete; no successful evidence receipt is invented. Actions retention is
temporary, so a recorded result needs durable owner preservation after the run.

## 7. Validation and original acceptance boundary

Offline regressions exercise dispatch and source selection, preserved runtime
restoration failures, exact finite coverage, negative report completion,
separate postflight processes and bounded publication. Native services, runtime
downloads and model/tokenizer execution are not performed by those regressions.
The existing registered Tools entry runs the added tests; both test manifests
retain their existing 190/43 entries.

All outputs retain `execution_authentication=UNESTABLISHED`,
`release_applicability=UNESTABLISHED`, `production_gate_eligible=false` and
`authority_effect=none` where those fields are defined. The family arithmetic
report still has its original `tokenization_verification=NOT_PERFORMED`; actual
token replay is a separate receipt. No field is promoted by the outer summary.

The active partition remains five generic recipes, three dedicated intakes
(Q2/Q3/Q4) and eleven unsupported requirements. The original idempotence duties
and historical Q2/Q3 FAIL observations are preserved. No new active family
intake or applicable successful reference is claimed by this workflow.

Original Step 5C I/E and Step 5D R/C acceptance still require the selected full
successful reference, original current-run duties and two fresh complete
reconstructions. This acquisition does not substitute a narrower BLOCK result
or close issue #2879. Resource Step 6 and promotion Step 7 remain separate.
