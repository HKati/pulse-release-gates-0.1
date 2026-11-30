# B2 containment task-guard host survey v0

## Status and purpose

This unit adds an owner-dispatched host survey before the staged
[task-guard acquisition procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md).
Its development/reference base is
`25cedb015b90ed2972662b000e3d82f044392f71`, following
[PR #3067](https://github.com/HKati/pulse-release-gates-0.1/pull/3067).
An actual survey must select the reviewed execution commit containing this unit;
the development base does not substitute for that selection.

The survey records the concrete host's available environment observations and
candidate tool bytes. It provides original inputs for the owner's next
environment/build review. It performs no compiler invocation, probe execution,
namespace creation, ptrace qualification or task-guard attempt. The copied ELF
files are evidence data and are never executed by this route.

A completed survey establishes only the bounded recorded observations and their
file relationships. Actual support for the required positive clone paths remains
unknown. Keep `b2_complete=false`, `metric_pass=null`,
`authority_effect=none` and
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.

The first original survey, [run 46313538130 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_RUN_46313538130_v0.md),
completed at source `5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9`. Its
byte-identical service artifact is preserved with its digest, recorded tool
identities, two original reports and the subsequent data-only reconstruction
results. The optional `apparmor_enabled=too_large` observation remains explicit.
The separate [compile-only carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
uses that survey as a review basis for a selected limited build profile; it
still records and checks its own new host before compilation.

## Files and responsibilities

| File | Responsibility |
| --- | --- |
| [Manual workflow](../../.github/workflows/required_gate_idempotence_containment_task_guard_host_survey_v0.yml) | Select a direct hosted VM, run the survey, reconstruct its retained bytes in two fresh checker processes, and preserve the available packet. |
| [Survey collector](../../tools/observe_required_gate_idempotence_containment_task_guard_host_v0.py) | Read the bounded host and tool inputs and publish a new survey bundle. |
| [Independent checker](../../tools/check_required_gate_idempotence_containment_task_guard_host_v0.py) | Reconstruct the original record and retained ELF relationships without importing the collector or running either candidate executable. |
| [Closed record schema](../../schemas/required_gate_idempotence_containment_task_guard_host_v0.schema.json) | Describe the bounded survey record; the checker separately enforces byte bindings, original observation relationships and the exact bundle roster. |

The existing build producer, selection preparer, native attempt adapter and
qualification checker retain their separate contracts. A successful survey does
not call or replace those stages.

## Selected GitHub carrier

The workflow name is `B2 containment task-guard host survey v0`. It is triggered
only by `workflow_dispatch` and has two required owner inputs:

| Input | Meaning |
| --- | --- |
| `expected_source_commit` | The exact reviewed 40-character source commit for this survey. |
| `acknowledgement` | The exact survey-only value `OBSERVE_CONTAINMENT_TASK_GUARD_HOST_ONLY`. |

The acknowledgement permits this observation route only. It is not the build
acknowledgement `BUILD_CONTAINMENT_TASK_PROBE_ONLY` or the native acknowledgement
`QUALIFY_CONTAINMENT_TASK_GUARD_ONLY`, and is not authenticated proof of owner
identity.

The carrier requires the declared repository and repository ID, the `main`
ref, actor and triggering actor `HKati`, and run attempt 1. The expected source
must equal both the workflow source SHA and the checked-out commit. The
workflow checks the clean exact checkout before observation and again after
reconstruction. These are recorded service/context relationships; the survey
checker does not authenticate GitHub identity independently.

The selected carrier is a direct GitHub-hosted `ubuntu-24.04` x86-64 VM, with
its existing user identity and outer restrictions. It introduces no Docker
container, privileged launch, capability addition, sysctl mutation, LSM change
or seccomp relaxation. It reads the available current system Python and compiler
candidates instead of installing replacement tooling.

The runner label selects a service image family. It does not pin the actual
image bytes, kernel, boot, namespace identities or security policy. The survey
retains the available image/run metadata and kernel-facing observations to make
the actual selected occurrence reviewable. Missing or unreadable observations
remain explicit limitations.

The job has a 15-minute outer time limit. This is a service supervision limit
for a read-only survey, not a native acquisition budget or a promise that all
evidence will survive forced cancellation or host loss. There is no automatic
retry or fallback to another environment.

## Recorded observations and candidate bytes

The collector reads a fixed set of host observations, including the current
process's raw proc records, namespace links, security/LSM information, relevant
sysctl values, operating-system information and cgroup context. The current
executable and selected system compiler candidate are read as bounded binary
data. GitHub image and run metadata is limited to the declared allowlist;
arbitrary process environment variables are not exported.

The system candidates are the resolved `/usr/bin/python3` and `/usr/bin/gcc`
aliases. The current Python executable is also read through the collector's
kernel-owned `/proc/<pid>/exe` link, and its path and byte binding are compared
with the Python candidate. This comparison does not execute the retained copy.

| Observation set | Recorded inputs |
| --- | --- |
| Required raw records | Process `status`, own-task `children`, current LSM label and boot ID. |
| Optional raw records | Cgroup membership, unprivileged-user-namespace control, user-namespace limit, ptrace scope, AppArmor controls, active LSMs and OS release. |
| Namespace identities | `cgroup`, `ipc`, `mnt`, `net`, `pid`, `pid_for_children`, `time`, `time_for_children`, `user` and `uts`; the two time observations are optional for this survey. |
| Context | Platform, kernel identity, byte order, pointer/page sizes, Python version, PID, real/effective UID/GID, thread inventory, standard descriptor validity and default SIGCHLD observation. |
| GitHub allowlist | Declared repository/workflow/run/actor fields, runner OS/architecture and image OS/version. |

Raw reads have individual fixed limits of 128, 4,096 or 65,536 bytes. The survey
record is bounded at 1,048,576 bytes, each retained executable at 67,108,864 bytes,
and each of the four selected source files at 1,048,576 bytes. These are byte
limits; they do not establish host-operation timing or qualify a native probe.

For exactly `/sys/module/apparmor/parameters/enabled`, the collector now bounds
the actual returned bytes at 128 rather than rejecting a virtual attribute
solely because its advertised `st_size` is larger. The advertised size remains
part of the before/after stability check. No-follow, regular-file, pinned-file
and final parent-identity checks remain required. Other readouts and preserved
artifact/binary readers retain their existing size-admission rules. This narrow
correction adds no observation to an earlier record; historical reconstruction
must use that record's exact source inventory.

The original raw observations remain available alongside the reconstructed
relationships. Namespace link identities describe the selected observation
context; reading them does not create a namespace. Security fields and sysctl
values describe what was read; they do not prove that a future syscall succeeds.

A complete candidate executable read identifies those retained bytes by size
and digest. The measured Python/compiler digests are observations awaiting
independent owner selection. They are not an accepted build policy, authenticated
source-to-binary equivalence, complete dependency closure or proof that the
compiler can produce the selected probe. Reading or retaining the compiler does
not invoke it.

Any evaluated observer conditions are only the read-only subset represented by
the survey's original observations. Full native observer preparation, subreaper
operation, ptrace behavior, positive task births, guard installation, inheritance
and owned-task removal remain untested.

The report's `recorded_read_only_preconditions_satisfied` is `true`, `false` or
`null` for that subset. `candidate_elf_x86_64` records a limited ELF-header and
file-attribute check for each candidate; it is not complete ELF, dependency or
source/build admission. Capturing the requested observations successfully can
produce `read_only_observation_complete=true` even when a candidate or a
read-only precondition is unsuitable. Optional read failures remain visible
without necessarily making the required observation set incomplete.

## Bundle and independent reconstruction

The collector CLI is:

```text
observe_required_gate_idempotence_containment_task_guard_host_v0.py
  --expected-source-commit <reviewed-40-character-SHA>
  --acknowledgement OBSERVE_CONTAINMENT_TASK_GUARD_HOST_ONLY
  --out-dir <new-absolute-bundle-path>
```

The bundle contains `host-survey.json` and the retained `python.elf` and
`compiler.elf` members when their capture succeeded. Missing or partial
acquisition must retain its original failure state. Do not fill absent members
from another host or rewrite the record to make an incomplete capture appear
complete. Logs, digest records, workflow metadata and checker reports belong
outside this bundle.

The checker CLI is:

```text
check_required_gate_idempotence_containment_task_guard_host_v0.py
  --bundle <original-absolute-bundle-path>
  --expected-record-sha256 <independently-selected-original-record-digest>
  --expected-source-commit <reviewed-40-character-SHA>
  --out <new-absolute-report-path>
```

The workflow measures the original retained record's digest for replay and
custody and preserves it as `record-sha256.txt` outside the bundle. That
measurement selects bytes; it does not independently authenticate
their physical origin. Both checker processes consume the same original bundle
and source selection, with separate create-only output paths. The checker
reconstructs the retained evidence rather than replacing it with observations
of the checker process's current host.

The source inventory binds exactly the workflow, schema, collector and checker
bytes. `source_bindings_verified=true` means equality with that local source
closure. The record's commit must match the expected commit. Consistent GitHub
fields are required for a complete survey and are reported separately; the
workflow's clean-checkout checks provide the recorded commit association.
The byte checker does not independently authenticate the service, physical
observation or a Git commit's provenance.

Inspect each process's exit status and the report classification, then compare
the report bytes:

| Checker result | Meaning |
| --- | --- |
| Exit 0, `accepted_recorded_host_survey` | The required recorded observation set and byte relationships are complete. Host suitability and native qualification remain separate. |
| Exit 1, `preserved_incomplete_host_survey` | The valid original record retains missing required observations. Keep it as an incomplete survey. |
| `accepted_scripted_host_survey` or `preserved_incomplete_scripted_host_survey` | Authored/substituted test evidence only; it cannot satisfy the hosted recorded-origin route. |
| Exit 2, missing report or differing reports | Rejected or unverifiable reconstruction; preserve the available original bytes and diagnostics. |

Both recorded classifications retain `survey_record_verified=true`; this
verifies the declared data relationships, not physical origin. The workflow
requires `evidence_origin=recorded_read_only_host` and the exact recorded status
for the observed exit code. Byte equality alone cannot promote an incomplete or
scripted record to a completed original survey. Inspect the collector exit and
final source-check result as well; a narrower checker report does not erase an
outer workflow failure.

Preserve the available packet, including original incomplete prefixes, logs and
both checker outcomes. A missing or invalid record remains missing or invalid;
a transport artifact does not repair it. Abrupt host loss or job termination
can prevent the preservation step from running. No completed survey may be
inferred from an absent artifact or a surviving completion-looking fragment.

## Relationship to the later owner checkpoints

The survey is one preparation unit before the separately acknowledged repeated
build and native task-guard attempt. The owner can use its concrete observations
to review a proposed environment, tool selection and outer policy. A later
build still needs its accepted policy and independently selected compiler
identity; a later native attempt still needs the original build/selection
reports and its separate acknowledgement.

The [selection contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_SELECTION_v0.md)
binds the exact boot, namespaces, security context and observer executable.
A later hosted job normally has a new context. This survey's snapshot cannot
stand in for that job's fresh selection, and its acknowledgement cannot be
reused as native execution permission.

The [manual procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md#owner-checkpoint-2-admit-this-one-native-attempt)
still requires owner review of the actual generated selection before the
native acknowledgement. A future hosted acquisition carrier must preserve that
ordering and the same selected context between selection and attempt. A new
boot, container or namespace requires a new reviewed selection.

The required positive graphs retain `L -> R` clone flags `0x7e020011` and
`R -> T` flags `0x01200011`. Their actual births remain mandatory under the
[qualification contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_QUALIFICATION_v0.md#fixed-native-case-matrix).
A future positive-path `EPERM` or `ENOSYS` is incomplete; it does not establish
a successful inner-guard denial and does not authorize policy relaxation or an
automatic retry.

## Validation boundary and remaining work

The standalone host-survey regressions run through
`test_host_survey_scripted_regressions_run_from_registered_inventory_suite` in
`tests/test_build_normative_shadow_inventory_v0.py`, which is already registered
in `ci/pytest-tests.list`. That test invokes the actual host-survey unittest
script in a separate isolated Python process and fails on a nonzero exit or
timeout. Both closed CI manifests retain their existing 190 Tools entries and
41 targeted entries; the host-survey script adds no new manifest entry.

Development checks for this unit inspect source, workflow structure and
authored/substituted observation records. They are separate from a subsequently
dispatched survey and from native task-guard qualification. A preserved survey
result must cite its own run, attempt and exact execution source before it can
be reported as a completed observation.

The survey leaves executed startup-helper/build admission, complete
compiler/Python dependency closure, full-host containment qualification,
original-entry acquisition and preservation, real selected CPython/bootstrap
integration and B2 property evidence pending. It provides no metric verdict or
release authority.
