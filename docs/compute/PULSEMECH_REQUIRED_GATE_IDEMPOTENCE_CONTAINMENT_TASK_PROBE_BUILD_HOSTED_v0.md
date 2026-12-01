# B2 containment task-probe compile-only GitHub carrier v0

## Purpose and present boundary

This unit adds an owner-dispatched GitHub carrier for the existing fixed
[probe build](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_SELECTION_v0.md)
stage. It follows the completed
[candidate-host survey 46313538130 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_RUN_46313538130_v0.md)
and the separate
[manual acquisition procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md).

The development base is `5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9`,
following merged [PR #3068](https://github.com/HKati/pulse-release-gates-0.1/pull/3068).
An actual dispatch must select a reviewed execution commit containing this new
workflow. The development base is not that later execution selection.

The first actual run at merged source
`a15d3f27d880a0961dbd382d7dd9fc72c6c09117` is preserved in the
[run 46412645718 / 1 checkpoint](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46412645718_v0.md).
It stopped before compilation under profile v0. The subsequent run at merged
source `92a27fc696bd3193b40644a16a1a1b21edf82732` is preserved in the
[run 46472494691 / 1 checkpoint](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46472494691_v0.md).
Its quota satisfied profile v1, but its complete `uname` identity differed and
preparation again stopped before compilation. Profile v2 was selected in the
later successful [run 46632758372 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
at execution source `623207c1eee4a8bd60bf54c9972787136e61dc4c`. Its original ZIP
preserves two matching recorded build outputs, two byte-identical accepted build
reports, matched preparation/endpoint observations and the final
`verified_recorded_compile_only_packet` report. Neither historical refusal
changes. The successful compile-only job produced no native context selection
or native attempt; a later execution context requires its own selection and
owner review under the manual procedure.

The selected scope is one invocation of the unchanged build producer. It
internally performs the two fixed compiler invocations, with no retry.
The resulting probe executables are preserved and checked as data; this route
does not execute either output, prepare a native context selection or invoke a
native guard attempt. No hosted build result is created by development or
scripted regression tests.

Keep `namespace_birth_support=unknown`, `host_qualified=false`,
`native_execution_ready=false`, `native_qualification_performed=false`,
`b2_complete=false`, `metric_pass=null`, `authority_effect=none` and
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.

## Reviewed selection and a new host

The canonical [limited build-host profile v2](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v2.json)
is an authored selection requiring explicit owner acceptance at dispatch.
Its historical review basis is the original survey record at source
`5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9`, digest
`63e2153199835d533ebb26e240cacb58a475b4ee1c2e462b9cf6208f6ed8a36a`.

| Selection | Fixed candidate |
| --- | --- |
| Hosted image family / recorded version | `ubuntu-24.04 / 20261122.23.1` |
| OS / kernel | Ubuntu 24.04.5 LTS / one of the two complete, explicitly selected `uname` identities below |
| Observer/build Python | `/usr/bin/python3.12`, version `3.12.3`, `8020928` bytes |
| Python SHA-256 | `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` |
| Compiler | `/usr/bin/x86_64-linux-gnu-gcc-13`, `1023032` bytes |
| Compiler SHA-256 | `1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26` |
| Fixed build-policy SHA-256 | `68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e` |

The profile also fixes the selected machine layout, real/effective UID/GID,
bounded process/security observations, tool file attributes, OS release,
cgroup and the declared exact sysctl/LSM values. These are explicit selected observables,
not a claim of complete host state or complete executable dependency closure.

Profile v2 declares exactly two whole `uname` alternatives. Both have
`sysname=Linux` and `machine=x86_64`; release and version must be paired exactly
as shown, rather than selected independently:

| `uname.release` | Exact `uname.version` |
| --- | --- |
| `7.0.0-1020-azure` | `#21~24.04.2-Ubuntu SMP PREEMPT Tue Nov 10 01:36:36 UTC 2026` |
| `7.0.0-1018-aws` | `#19~24.04.1-Ubuntu SMP PREEMPT Thu Nov 12 17:17:32 UTC 2026` |

This authored selection is fixed before dispatch. The helper validates the
entire declared rule against its fixed source constant and requires the
external canonical profile digest. A third identity, a release/version
cross-product, a wildcard or a conflicting literal `context.uname` cannot
expand the route. The final join requires the complete preparation and endpoint
`uname` objects to be identical, even when both separately belong to this set.
These are compile-only observation alternatives, not evidence of kernel
equivalence, physical hosting provider, namespace support or native readiness.

Profile v2 retains the v1 `max_user_namespaces` rule without changes: a separate,
explicitly declared
current-run rule. The readout must be successful canonical positive decimal
ASCII with exactly one LF and a value in the authored domain `1..2147483647`.
The actual value is preserved and the full readout object must match exactly
between this build's preparation and endpoint observations. The domain is a
profile choice, not a claim about the kernel's complete numeric ABI or
available namespace capacity. Missing, malformed, zero, out-of-domain and
changed endpoint values block acceptance.

The [original profile v0](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v0.json)
and [profile v1](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v1.json)
remain byte-identical. Profile v0 required the historical quota `58121\n`; the first
build preparation observed `58109\n` and correctly refused the host under that
selection. Profile v1 changed that one compile-only acceptance condition
prospectively. The second preparation's `55554\n` quota satisfied v1, but the
AWS-suffixed `uname` tuple differed from its selected Azure-suffixed tuple.
Profile v2 changes only this kernel-identity selection prospectively and adds
explicit within-run equality. It does not relabel either refusal or change the
v1 quota rule. The fixed build policy and native contracts remain unchanged;
the host-profile acceptance semantics are explicitly different.

A new job records its **own** boot, namespaces and PID. They are not compared
with the old survey's instance identities as though the old VM were still
running. The new host must match the selected profile observables before any
compiler invocation. An image or selected tool mismatch, a kernel identity
outside the explicit set, drift between endpoints or a required-observation
mismatch stops acceptance and preserves the available prefix.
The carrier does not broaden its profile or adopt newly measured hashes as
accepted expectations.

The recorded AppArmor user-namespace restriction remains `1`. The selected
profile supplies no syscall success claim. The corrected bounded reader may
preserve the optional AppArmor enabled value in a new observation; this does
not fill in the original survey's `too_large` result retrospectively.

The selected Python is the observer/build tool. It is separate from the
planned real B2 payload runtime. The existing prerequisite checker requires
`jsonschema`; preparation records module-location discovery under the selected
Python and stops before the producer when a required location is unavailable.
Discovery does not prove successful import or dependency closure. Later import
or checker failures remain ordinary preserved failures. The carrier installs
no replacement dependencies.

## Files and responsibilities

| File | Role |
| --- | --- |
| [Manual workflow](../../.github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml) | Exact dispatch/source guards, preserved prefix, selected Python check, one producer invocation, two checker processes and artifact preservation. |
| [Host-preparation and carrier-join helper](../../tools/prepare_required_gate_idempotence_containment_task_probe_build_host_v0.py) | Preserve bounded fresh host/profile/tool observations, compare selected observables and verify retained build-file relationships. |
| [Host profile v2](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v2.json) | Canonical authored selection of two complete kernel identities, within-run identity equality and the retained current-run quota rule, for explicit dispatch acceptance. |
| [Existing build producer](../../tools/build_required_gate_idempotence_containment_task_probe_v0.py) | Two fixed compiler invocations through the selected opened compiler descriptor; preserve original build data and partial failures. |
| [Existing build checker](../../tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py) | Data-only reconstruction of the recorded build, original probe bytes and unchanged source/policy contract. |

The helper never invokes the compiler or probe itself. The workflow invokes
the existing producer once. The two build checker processes use its `build`
mode; they neither import the producer nor replace recorded evidence with
current-host observations.

## Owner-operated dispatch

Workflow name: `B2 containment task-probe compile-only build v0`.

| Required input | Owner selection |
| --- | --- |
| `expected_source_commit` | Full reviewed 40-character main commit containing the complete carrier. |
| `accepted_host_profile_sha256` | Exact digest of the reviewed canonical limited host/tool profile. |
| `acknowledgement` | `BUILD_CONTAINMENT_TASK_PROBE_ONLY` |

The profile digest is an input independent of current-host measurements.
The canonical v2 profile is 4,246 bytes with SHA-256:

```text
0df51e9214ae2d46cc31f11478bdf31873321ebea6d502f9d567794a51e67ae7
```

The workflow and helper require the reviewed fixed value. A digest measured
from a different current tool or a modified profile cannot silently replace it.
The old v0 and v1 digests are not accepted by this v2 route.
Historical reconstruction uses each run's pinned original execution source
and the original v0 or v1 profile preserved with that run.
The acknowledgement string expresses the selected compile-only step; it is not
independent authentication of owner identity and does not grant native execution
permission.

The workflow requires the exact repository and repository ID, actor and
triggering actor `HKati`, `workflow_dispatch`, `refs/heads/main`, run attempt
`1`, the exact workflow path and equality of expected, workflow and checked-out
source commits. It uses `contents: read`, a direct `ubuntu-24.04` job and a
15-minute outer timeout. There is no automatic trigger, retry, dependency
installation, container launch, elevated execution or host-policy change.

The initial bootstrap creates the private preservation prefix before checkout.
That narrow bootstrap uses existing shell and hash tools; it does not claim that
the selected build-tool profile has already been admitted. The canonical
selected Python's digest is checked before substantive host preparation.

## Recorded build and reconstruction

A successful preparation has
`status=matched_recorded_compile_only_host_profile`.
A nonmatching host has
`status=preserved_nonmatching_compile_only_host` and does not reach the
producer. A substituted reader yields scripted origin and cannot satisfy the
workflow's recorded-origin admission.

The producer retains exactly these six completed build files:

```text
policy.json
build.json
build-1/probe.c
build-1/probe.elf
build-2/probe.c
build-2/probe.elf
```

The carrier records the original host/build record digests outside those
original directories, then runs the existing build checker in two fresh
processes against the same original build record and selected policy. Require
both exits to be zero and reports to be byte-identical with
`status=accepted_recorded_probe_build`, `build_record_verified=true`,
`recorded_compile_only=true`, `evidence_origin=recorded_compile_only` and
`build_count=2`.

The final carrier join additionally compares the record's compiler selection
with the externally selected profile and prepared candidate, checks the exact
retained six-file roster, and matches both retained source/probe files with
their original record bytes. A different self-consistent compiler record,
scripted record, extra file or changed retained output cannot inherit acceptance
from report equality.

The existing producer exit remains an independent condition. A completed-looking
record or report does not erase a nonzero producer/checker/source-check outcome.
The workflow checks its final source before publishing the final carrier report.
The helper also rechecks its selected source bindings before returning.

The final carrier join preserves a second bounded host packet and report,
including fresh process/security, LSM, sysctl, GitHub, namespace and tool
observations. It matches the selected profile again and joins boot, namespaces,
the complete `uname` identity and GitHub occurrence to this build's preparation.
Its process PID may differ. Two individually selected but different `uname`
identities cannot pass this join.
It also requires the full `max_user_namespaces` readout to equal this
preparation's original readout; two individually valid but different quotas
cannot produce a successful final carrier report.
An endpoint mismatch remains preserved and prevents the successful carrier
report. The success status is `verified_recorded_compile_only_packet`.
This read-only endpoint observation is distinct from the two data-only build
checker processes; its scope is the declared sampled endpoints, not continuous
host-state authentication or an offline native qualification.

## Failure preservation and limits

The artifact name is
`required-gate-containment-task-probe-build-<run_id>-<run_attempt>`.
Available prefix metadata, original host observations, build directories, logs,
exit codes, measured digests and reports remain outside each other's exact
input bundles. The artifact upload retains the available packet after a failure
once a private prefix exists. No missing input or failed stage is rewritten
as success.

Preserve the original failure and stop on a profile mismatch, unavailable
dependency, failed producer, incomplete build, rejected reconstruction,
nonidentical reports, retained-file replacement or final source mismatch.
Abrupt cancellation or host loss may prevent artifact upload; a surviving
fragment does not establish a completed build.

The unchanged producer permits two compiler invocations, no retry, 30 seconds
per invocation and 5 seconds of cleanup. Its stdout/stderr bounds are 65,536
bytes per stream, output probe bound 262,144 bytes and build-record bound
2,097,152 bytes. These limits and the outer 15-minute job timeout do not
authenticate physical invocation counts or guarantee survival after host loss.

## Validation and remaining native route

The new carrier's scripted regressions are invoked through the already
registered workflow-inventory test module. The host-survey reader correction
retains its existing wrapper in that same module. Both CI manifests remain
byte-identical to the development base: 190 unique Tools entries and 41 unique
targeted entries.

Development tests use authored records, temporary files and substituted
readers/process outcomes. They perform no real compiler invocation, native
probe execution or workflow dispatch. Existing build/selection/qualification
source contracts and the fixed build policy remain unchanged.

The successful hosted [run 46632758372 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
now has its own original run/source/digest checkpoint. Its recorded compile-only
acceptance establishes neither compiler/runtime dependency closure nor native
readiness. A later native carrier must prepare a fresh selected context and
preserve the owner's review of its actual build and selection
before the separate `QUALIFY_CONTAINMENT_TASK_GUARD_ONLY` acknowledgement.
That selection and attempt must share the same selected boot, namespaces,
security context, user identity and Python. This short-lived build job creates
no selection for reuse by a later native job.

