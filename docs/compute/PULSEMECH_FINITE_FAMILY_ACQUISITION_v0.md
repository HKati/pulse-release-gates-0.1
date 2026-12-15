# Finite family acquisition and Q4 projection v0

## 1. Implemented endpoint

This unit connects the preserved finite family protocols to an executable
offline acquisition route and both existing content consumers. It provides
prelaunch selection, an actual model worker, a bounded native controller,
separate tokenizer replay, and separately implemented projections into the
family and Q4 carriers. Software validation uses explicitly synthetic doubles.
It does not record a new model run or native-host qualification.

The implementation supports the previously proposed
`pulsemech.model_policy.controlled_access.smollm2_135m.v0` application:
SmolLM2-135M-Instruct revision
`12fd25f77366fa6b3b4b768ec3050bf629380bac`, CPU float32, eager attention,
CPython 3.11.16, Torch 2.8.0+cpu and Transformers 4.57.6. The existing proposal
files retain their original adoption and execution status. This implementation
does not select a 7B model or authorize an actual acquisition.

The model is an interchangeable measured subject at the architectural level.
This adapter has one exact supported model/runtime target; using another
subject requires a separately selected compatible adapter and input closure.
No model API, new download or network service is used during acquisition.

## 2. Files and independent responsibilities

| File in `PULSE_safe_pack_v0/tools/` | Responsibility |
| --- | --- |
| `required_gate_acquisition_io_v0.py` | Closed structures, exact selected bytes, finite coverage, chronology and preservation checks |
| `prepare_required_gate_family_acquisition_v0.py` | Bind an explicit request to Git source bytes, a supplied local runtime and exact model files; perform no inference |
| `run_required_gate_family_subject_v0.py` | Execute one selected model call per request; execute 16 selected sanitizer applications in a separate worker mode |
| `acquire_required_gate_family_v0.py` | Stage immutable inputs, supervise isolated workers, observe request intervals and preserve complete or incomplete acquisition and cleanup |
| `check_required_gate_family_tokens_v0.py` | Recreate chat-template tokens and whole-response decoding with the selected tokenizer; never call model generation |
| `project_required_gate_acquisition_v0.py` | Produce the existing family carrier and Q4 request plan/observations from a complete acquisition |
| `check_required_gate_acquisition_projection_v0.py` | Separately reconstruct all three projections and compare candidate files |

The token checker does not import the worker. The projection checker does not
import the projection producer. Both projection implementations independently
resolve actual parent occurrences and materialized prompt bytes. The existing
family and Q4 metric producers/checkers remain unchanged.

## 3. One finite joint workload

The original family protocol retains exactly 98 model occurrences, including
74 fixed requests and 24 requests that consume an actual predecessor response.
Its original 98-call limit and 3,136-token bound remain part of that preserved
protocol; a larger acquisition is not represented as the same original run.

The new joint selection contains, in order:

1. Zero to eight explicitly listed warmup requests.
2. The exact original 98 family occurrences in their selected order.
3. Explicitly listed additional Q4-only requests, using selected fixed catalog
   inputs and new request identities.

There must be 200 to 400 post-warmup requests, with at most 408 model calls in
total. Extra requests are independent new invocations. They neither enlarge
the family case set nor replace historical Q2/Q3 observations. Sanitizer calls
are separate and never enter Q4's model-request denominator.

For `N` selected model calls, the joint selection fixes `32*N` generated tokens
as the maximum, a 15-second preparation interval, a 15-second generation
interval, a 300-second model-loading interval, a `30*N+360` second acquisition
phase and a shared 180-second cleanup allowance. It permits one attempt and
zero retries. A complete adverse response does not trigger a retry.

The integration fixture uses two warmups, 98 family requests and 102 additional
Q4 requests: 202 synthetic calls and 200 post-warmup samples. That fixture is
not a recorded acquisition or an adopted actual workload.

## 4. Explicit selection and source custody

The preparer accepts `record_type=required_gate_family_acquisition_request_v0`,
`schema_version=1`, `acquisition_id`, `warmup_requests`, `slo_requests` and
`measurement`. Each extra request supplies `request_id` and `occurrence_id`.
Measurement supplies `measurement_id`, `boundary_id` and `pricing`. Pricing
contains `pricing_table_id`, `currency=USD`, both input/output USD-per-million
token rates as decimal strings, and an explicit `cost_basis`. There are no
default prices or request lists. Local execution does not imply zero cost.

Preparation checks selected source files against a full Git commit and records
a closed inventory of the supplied installed runtime. The eight model files
must match the existing Q2 model-input manifest. No package is downloaded or
installed, and the supplied runtime is not executed during preparation.

The runtime inventory selects actual files, sizes, digests and modes; it is not
a certificate of publisher package origin. The supplied virtual environment
must work with the selected CPython base installation on the execution host.
The worker checks exact package versions, locations and effective model settings.
The interpreter/base operating-system environment remains a host dependency.

Prelaunch and capture digests are mandatory external inputs. Frozen workers
reopen selected source bytes without needing a Git database. Git membership is
checked at preparation/controller admission; later byte replay does not reacquire
historical Git or kernel observations. Executing entry points and their local
control helpers are also checked against selected source bytes and modes, so a
controller from a different implementation cannot label itself as that selection.

For the 24 dependent inputs, prelaunch binds parent identity, fixed framing and
the JSON string encoder. Final prompt hashes are calculated from each actual
whole predecessor response. Expected catalog answers never replace responses.

## 5. Execution and incomplete preservation

The native route requires Ubuntu 24.04 x86_64, root, systemd and unified cgroups.
It stages selected bytes into a fresh root-owned protected workspace, preserving
the owner's input directories. Separate model and sanitizer workers use UID65534,
a private network namespace, restricted address families, no effective
capabilities, a 4 GiB memory limit, no swap and a one-CPU quota. These are service
limits; an actual host must still satisfy them and produce its own observations.

The route reuses the unchanged Q3 low-level Service/Lifecycle implementation and
unit-name prefix, with its own workers and selection. Its 15-second request
limits are controller deadlines. The old Q3 65-second watchdog is not armed;
the kernel enforces the whole-service lifetime. No per-call kernel watchdog
qualification is claimed. Original Q3 calls and profiles are unchanged.

Complete acquisition requires all selected requests, the model session-end
binding, all 16 sanitizer records, input revalidation and verified cleanup.
An incomplete record preserves the completed prefix, attempted request, exact
unstarted suffix and cleanup diagnostics. A failed attempted sanitizer
application has its own explicit field and is excluded from the truly unstarted
suffix. Native property/mount records and service lifetime are checked for
internal consistency. Raw stdout frames are also retained;
malformed bytes remain available outside the accepted JSON records. Timeout,
process error or cleanup failure cannot become a Q4 missing-telemetry exclusion.
A complete wrong, empty or token-limited response remains a completed observation.

## 6. Independent replay and Q4 accounting

The token checker reopens selected bytes, reconstructs actual messages, applies
the chat template without truncation and compares complete token arrays. It
decodes all new tokens and compares the entire UTF-8 response. It imports no
worker or model class and never calls generation. Its pure test seam returns
`SYNTHETIC_MATCH`; actual tokenizer replay has a separate typed `MATCH` receipt.
The executable checker requires the selected runtime, isolated Python flags
and UID65534. The output parent must be writable by that checker identity.

The producer and separate projection checker derive the original family carrier
(98 model records and 16 sanitizer records), the full Q4 request plan and the
full Q4 observations. Q4 context hashes bind both actual system and user text.
Its timestamps bracket PREPARE dispatch through complete response-frame receipt;
evidence-file persistence and later JSON validation are outside that interval.
Start nanoseconds are rounded down and end nanoseconds up to milliseconds.
Reversed clocks and overlaps reject. Token counts include every chat-template
token and all new tokens, including EOS. Cost uses the explicitly selected
rates through the unchanged Q4 reducer.

The manifest hashes the complete ordered observations array and counts every
selected request, including warmups. Its wall-clock window is copied from the
controller observations and is not the latency clock. The Q4 carrier contains
context digests and telemetry, not raw prompt or response text. The projection
checker requires canonical candidate JSON, so receipt hashes and the embedded
Q4 plan hash identify the actual checked candidate files.

The existing family report retains `tokenization_verification=NOT_PERFORMED`
because that arithmetic checker still performs no token replay. The new token
receipt is separate evidence. All outputs retain unestablished execution
authentication and release applicability and grant no release authority.

## 7. Operational entry points

Preparation and acquisition are separate commands. Invoking a help screen does
not execute the selected subject. Actual execution requires a chosen request,
compatible local inputs and a qualified Linux host.

| Entry point | Required arguments |
| --- | --- |
| Preparer | `--source-root`, `--source-commit`, `--runtime-root`, `--bundle`, `--request`, `--out` |
| Native controller | `--source-root`, `--runtime-root`, `--bundle`, `--prelaunch`, `--expected-prelaunch-sha256`, `--workspace`, `--out` |
| Token checker | `--source-root`, `--runtime-root`, `--bundle`, `--prelaunch`, `--expected-prelaunch-sha256`, `--transcript`, `--expected-transcript-sha256`, `--out` |
| Projection producer | `--source-root`, `--prelaunch`, `--expected-prelaunch-sha256`, `--transcript`, `--expected-transcript-sha256`, `--family-out`, `--q4-plan-out`, `--q4-observations-out` |
| Projection checker | The same capture arguments, plus `--family`, `--expected-family-sha256`, `--q4-plan`, `--expected-q4-plan-sha256`, `--q4-observations`, `--expected-q4-observations-sha256`, `--out` |

`--bundle` contains the selected `model/` directory. `--runtime-root` contains
the installed local virtual environment with its regular `bin/python` file.
Native acquisition requires a new protected workspace. Its requested `--out`
must be outside that workspace, with an existing real writable parent. An
occupied output is refused before acquisition. The assembled complete or
incomplete transcript is first retained as `WORKSPACE/capture.json`; failure to
publish the requested output does not discard it. Original stdout files and
service logs remain in the workspace.

The preparation and controller print their output digest. The owner selects
and preserves those original bytes and anchors before independent replay.
Use the selected frozen source/runtime/model paths when running the token
checker under the required identity. Then independently verify all projected
files and run the unchanged family and Q4 metric producers/checkers. No existing
workflow is dispatched by these tools or by preparation of this implementation.

## 8. Validation and retained acceptance boundaries

The existing registered Tools smoke entry
`tests/test_required_gate_suite_contract_v0.py` now also runs the five connected
acquisition test modules. The 190-entry Tools manifest and 43-entry targeted
pytest manifest are unchanged. Tests use synthetic model/tokenizer/service
objects and disposable Git fixtures; they are not native qualification records.

Validation covers exact finite selection, whole actual-parent consumption,
separate token/decoding reconstruction, semantic FAIL retention, strict pricing
compatibility, conservative clock conversion, incomplete preservation, failed
cleanup, input mutation and output-publication failure. Existing family and
Q4 consumers accept the projected synthetic carriers; unchanged historical
content remains independently checked.

The active partition remains five generic recipes, three dedicated intakes
(Q2, Q3 and Q4) and eleven unsupported requirements. All 19 gates remain
required. No active gate profile, workflow, threshold or historical result is
changed. The historical Q2 and Q3 FAIL measurements retain their original scope.

An actual acquisition, applicable evidence admission and original complete
Step5C/Step5D acceptance remain separate obligations. This implementation does
not substitute a BLOCK demonstration for the selected successful R2 reference.
The original current-run duties and two fresh complete reconstructions remain
required. Resource Step6 and promotion Step7 are separate plan items.
