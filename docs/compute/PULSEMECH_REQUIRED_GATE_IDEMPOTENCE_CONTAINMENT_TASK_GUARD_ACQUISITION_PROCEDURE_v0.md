# B2 containment task-guard manual acquisition procedure v0

## Status and scope

This document prepares the owner-reviewable execution procedure following the
[selected-attempt adapter](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ATTEMPT_v0.md)
merged in [PR #3065](https://github.com/HKati/pulse-release-gates-0.1/pull/3065).
Its development/reference base is
`13e38a15829a50226b0b3a5c3aa5eafdde9bdc30`. A future execution must select the
actual reviewed commit containing this procedure; the reference base is not a
substitute for that execution-source selection.

This is a documentation unit. It adds no controller, schema, workflow, container
definition or native result, and changes none of the existing executable
contracts. The operator must first select and review a concrete environment and
its outer restrictions. These command blocks are staged instructions for that
later, separately authorized attempt, not a request to execute them while
reviewing this document. They contain no automatic acknowledgement defaults.

The route uses the unchanged build, selection, attempt and checker CLIs. Its
possible successful result is the narrow selected guard-probe acquisition
described by the [qualification contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_QUALIFICATION_v0.md).
The [full-host obligations](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#proposed-finite-budgets-and-host-gates)
remain separate. Keep `b2_complete=false`, `metric_pass=null`,
`authority_effect=none` and [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
open, including after a future accepted native guard attempt.

## Owner checkpoint 1: select the environment and original inputs

Record the reviewed source revision, Python executable, compiler, build policy,
environment identity and outer restrictions before the build or native step.
The outer-environment record is an operator-reviewed description, not a new
machine-verified host-qualification certificate. It must identify the selected
host or container, its launch configuration, relevant namespace and ptrace
restrictions, seccomp/LSM policy, user identity and any external supervision.
Unknown restrictions remain unknown; a runner label alone does not settle them.

The selected environment must support the existing Linux x86-64, little-endian,
64-bit-pointer, 4096-byte-page contract. The observer requires equal nonzero real
and effective UID/GID, zero effective/permitted/inheritable capabilities, one
thread, valid descriptors 0/1/2, default SIGCHLD handling and no preexisting
children. The unchanged qualifier checks its required ptrace, libc and subreaper
operations. Reading a configuration does not establish that those operations
will succeed.

The positive graphs require `L -> R` with clone flags `0x7e020011`, then `R -> T`
with `0x01200011`. The first birth creates the selected namespace environment;
the second creates T in R's namespaces. Both `graph_inheritance` and
`graph_cancel` require the actual positive births. Outer-policy `EPERM` or
`ENOSYS` is an incomplete result, not a successful inner-guard denial. Do not
disable host protections, add privileges, substitute a container or retry in a
different environment to turn an incomplete attempt into a success.

Selection and attempt must run inside the same selected boot, namespaces,
security context and user identity, using the same Python executable/version.
They may be separate processes: observer PID is not a selected environment field.
Moving from a host selection into a container, or into a new container instance,
requires a new reviewed selection. Prepare the final environment before step 4.

Supply these values independently; no example value is an accepted default:

| Shell variable | Required selection |
| --- | --- |
| `PULSE_SOURCE_ROOT` | Absolute canonical root of the clean reviewed checkout. |
| `PULSE_SOURCE_COMMIT` | Full 40-character execution commit SHA containing this procedure. |
| `PULSE_PYTHON` | Absolute canonical selected Python executable path. |
| `PULSE_EXPECTED_PYTHON_SHA256` | Independently selected digest of that executable. |
| `PULSE_COMPILER` | Absolute canonical actual compiler ELF path, with no symlink ancestors. |
| `PULSE_EXPECTED_COMPILER_SHA256` | Independently selected digest of that compiler. |
| `PULSE_ACCEPTED_POLICY_SHA256` | Independently accepted fixed build-policy digest below. |
| `PULSE_ENVIRONMENT_RECORD` | Absolute path to the original reviewed outer-environment record. |
| `PULSE_EXPECTED_ENVIRONMENT_RECORD_SHA256` | Independently selected digest of that record. |
| `PULSE_ACQUISITION_ROOT` | New absolute normalized directory outside the checkout; parent exists. |

The compiler must be an executable regular ELF file with one hard link and no
setuid/setgid bits. A symlink such as an unreviewed `/usr/bin/gcc` alias is not a
compiler selection. The producer checks the selected path and its ancestors
without following symlinks and invokes the pinned opened compiler. Compiler
dependencies remain outside the limited build acceptance.

The unchanged [build policy](required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json)
has the only accepted digest for this procedure:

```text
68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e
```

## 2. Establish a fresh preservation directory

Use a dedicated Bash session. The blocks below use create-only redirection and
stop ordinary setup stages on error. Do not paste the entire document as one
unattended script: the three owner checkpoints are part of the procedure.
Paths must be absolute, normalized, free of symlink components and outside
untrusted writable ancestors. These operator commands do not introduce a new
hardened filesystem controller; the existing tools retain their own checks.

```bash
set -euo pipefail
set -o noclobber
umask 077
: "${PULSE_SOURCE_ROOT:?select the reviewed checkout}"
: "${PULSE_SOURCE_COMMIT:?select its full execution commit}"
: "${PULSE_PYTHON:?select the Python executable}"
: "${PULSE_EXPECTED_PYTHON_SHA256:?select its digest}"
: "${PULSE_COMPILER:?select the compiler ELF}"
: "${PULSE_EXPECTED_COMPILER_SHA256:?select its digest}"
: "${PULSE_ACCEPTED_POLICY_SHA256:?accept the fixed build policy}"
: "${PULSE_ENVIRONMENT_RECORD:?select the reviewed environment record}"
: "${PULSE_EXPECTED_ENVIRONMENT_RECORD_SHA256:?select its digest}"
: "${PULSE_ACQUISITION_ROOT:?select a new preservation directory}"
[[ "$PULSE_SOURCE_COMMIT" =~ ^[0-9a-f]{40}$ ]]
test "$PULSE_SOURCE_ROOT" = "$(realpath -e -- "$PULSE_SOURCE_ROOT")"
test "$PULSE_PYTHON" = "$(realpath -e -- "$PULSE_PYTHON")"
test "$PULSE_COMPILER" = "$(realpath -e -- "$PULSE_COMPILER")"
test "$(git -C "$PULSE_SOURCE_ROOT" rev-parse HEAD)" = "$PULSE_SOURCE_COMMIT"
test -z "$(git -C "$PULSE_SOURCE_ROOT" status --porcelain --untracked-files=all)"
test "$(sha256sum -- "$PULSE_PYTHON" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_PYTHON_SHA256"
test "$(sha256sum -- "$PULSE_COMPILER" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_COMPILER_SHA256"
test "$(sha256sum -- "$PULSE_ENVIRONMENT_RECORD" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_ENVIRONMENT_RECORD_SHA256"
PULSE_POLICY="$PULSE_SOURCE_ROOT/docs/compute/required_gate_idempotence_containment_task_guard_selection_v0/build_policy_v0.json"
test "$PULSE_ACCEPTED_POLICY_SHA256" = "68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e"
test "$(sha256sum -- "$PULSE_POLICY" | cut -d ' ' -f 1)" = "$PULSE_ACCEPTED_POLICY_SHA256"
[[ "$PULSE_ACQUISITION_ROOT" = /* ]]
test "$PULSE_ACQUISITION_ROOT" = "$(realpath -m -- "$PULSE_ACQUISITION_ROOT")"
[[ "$PULSE_ACQUISITION_ROOT" != "$PULSE_SOURCE_ROOT" ]]
[[ "$PULSE_ACQUISITION_ROOT" != "$PULSE_SOURCE_ROOT/"* ]]
test ! -e "$PULSE_ACQUISITION_ROOT"
test ! -L "$PULSE_ACQUISITION_ROOT"
mkdir -m 700 -- "$PULSE_ACQUISITION_ROOT"
mkdir -m 700 -- "$PULSE_ACQUISITION_ROOT/inputs" "$PULSE_ACQUISITION_ROOT/logs" \
  "$PULSE_ACQUISITION_ROOT/verification" "$PULSE_ACQUISITION_ROOT/metadata"
cat -- "$PULSE_ENVIRONMENT_RECORD" > "$PULSE_ACQUISITION_ROOT/metadata/outer-environment.txt"
test "$(sha256sum -- "$PULSE_ACQUISITION_ROOT/metadata/outer-environment.txt" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_ENVIRONMENT_RECORD_SHA256"
printf 'source_commit=%s\npython=%s\npython_sha256=%s\ncompiler=%s\ncompiler_sha256=%s\npolicy_sha256=%s\nouter_environment_sha256=%s\n' \
  "$PULSE_SOURCE_COMMIT" "$PULSE_PYTHON" "$PULSE_EXPECTED_PYTHON_SHA256" \
  "$PULSE_COMPILER" "$PULSE_EXPECTED_COMPILER_SHA256" "$PULSE_ACCEPTED_POLICY_SHA256" \
  "$PULSE_EXPECTED_ENVIRONMENT_RECORD_SHA256" > "$PULSE_ACQUISITION_ROOT/metadata/selected-inputs.txt"
cd -- "$PULSE_SOURCE_ROOT"
```

Do not precreate `build/` or `attempt/`: their producers reserve new directories.
All stages use this same selected source tree and Python. `-I -B` suppresses
Python environment/user-site path additions and bytecode writes; it does not
authenticate the interpreter's complete runtime or dependency closure.

An error under `set -e` can terminate this dedicated shell during setup, build
or checking. Skip all later acquisition stages after such a failure. Reopen a
shell only to preserve the existing prefix, restore the already reviewed path
variables and `set -euo pipefail`, `set -o noclobber`, `umask 077`, then use
checkpoint 3. Do not rerun completed stages, recreate missing records or reuse
the output root for another attempt. If failure occurred before the output root
was created, record that absence separately; it is not an empty completed run.

## 3. Separately acknowledged compile-only build

After reviewing checkpoint 1, the operator separately supplies
`PULSE_BUILD_ACK` with the exact value `BUILD_CONTAINMENT_TASK_PROBE_ONLY`.
This permits the two fixed compiler invocations only. It is not the later native
acknowledgement. The script has no alternative compiler, extra flags or retry.

```bash
: "${PULSE_BUILD_ACK:?separate build acknowledgement is required}"
test "$PULSE_BUILD_ACK" = "BUILD_CONTAINMENT_TASK_PROBE_ONLY"
PULSE_BUILD_RC=0
"$PULSE_PYTHON" -I -B tools/build_required_gate_idempotence_containment_task_probe_v0.py \
  --compiler "$PULSE_COMPILER" \
  --expected-compiler-sha256 "$PULSE_EXPECTED_COMPILER_SHA256" \
  --policy "$PULSE_POLICY" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --acknowledgement "$PULSE_BUILD_ACK" \
  --out-dir "$PULSE_ACQUISITION_ROOT/build" \
  > "$PULSE_ACQUISITION_ROOT/logs/build.log" 2>&1 || PULSE_BUILD_RC=$?
printf '%s\n' "$PULSE_BUILD_RC" > "$PULSE_ACQUISITION_ROOT/metadata/build-exit-code.txt"
test "$PULSE_BUILD_RC" -eq 0
PULSE_BUILD_RECORD_SHA256=$(sha256sum -- "$PULSE_ACQUISITION_ROOT/build/build.json" | cut -d ' ' -f 1)
PULSE_PROBE_SHA256=$(sha256sum -- "$PULSE_ACQUISITION_ROOT/build/build-1/probe.elf" | cut -d ' ' -f 1)
"$PULSE_PYTHON" -I -B tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py build \
  --build-record "$PULSE_ACQUISITION_ROOT/build/build.json" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --policy "$PULSE_POLICY" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --out "$PULSE_ACQUISITION_ROOT/verification/build-report.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/build-check.log" 2>&1
```

A successful build directory contains exactly `policy.json`, `build.json`,
`build-1/probe.c`, `build-1/probe.elf`, `build-2/probe.c` and `build-2/probe.elf`.
The checker reconstructs the actual output bytes retained in `build.json`.
Continue only if its report says `status=accepted_recorded_probe_build`,
`build_record_verified=true`, `recorded_compile_only=true`,
`evidence_origin=recorded_compile_only` and `build_count=2`. Exit zero alone also
permits accepted scripted records in the general checker and is insufficient.

The recorded process observations and two equal outputs do not authenticate
physical compilation or source-to-binary semantics. The digests just measured
select these original files for later comparison; they are not external proof
that the recorded operations happened. Preserve an unsuccessful build and stop
before preparing a selection. Do not execute either ELF directly.

## 4. Prepare and independently check the fresh context selection

Run these commands in the final selected execution context. No compiler, probe,
namespace creation or observer preparation occurs in this step.

```bash
"$PULSE_PYTHON" -I -B tools/prepare_required_gate_idempotence_containment_task_guard_selection_v0.py \
  --build-record "$PULSE_ACQUISITION_ROOT/build/build.json" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --probe "$PULSE_ACQUISITION_ROOT/build/build-1/probe.elf" \
  --expected-probe-sha256 "$PULSE_PROBE_SHA256" \
  --policy "$PULSE_POLICY" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --out "$PULSE_ACQUISITION_ROOT/inputs/selection.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/selection.log" 2>&1
PULSE_SELECTION_SHA256=$(sha256sum -- "$PULSE_ACQUISITION_ROOT/inputs/selection.json" | cut -d ' ' -f 1)
"$PULSE_PYTHON" -I -B tools/check_required_gate_idempotence_containment_task_guard_selection_v0.py selection \
  --selection "$PULSE_ACQUISITION_ROOT/inputs/selection.json" \
  --expected-selection-sha256 "$PULSE_SELECTION_SHA256" \
  --build-record "$PULSE_ACQUISITION_ROOT/build/build.json" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --probe "$PULSE_ACQUISITION_ROOT/build/build-1/probe.elf" \
  --expected-probe-sha256 "$PULSE_PROBE_SHA256" \
  --policy "$PULSE_POLICY" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --out "$PULSE_ACQUISITION_ROOT/verification/selection-report.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/selection-check.log" 2>&1
printf 'build_record_sha256=%s\nprobe_sha256=%s\nselection_sha256=%s\n' \
  "$PULSE_BUILD_RECORD_SHA256" "$PULSE_PROBE_SHA256" "$PULSE_SELECTION_SHA256" \
  > "$PULSE_ACQUISITION_ROOT/metadata/selected-original-digests.txt"
```

## Owner checkpoint 2: admit this one native attempt

Inspect the original selection, its independently produced report, the build
report and the reviewed outer-environment record. Require
`status=accepted_recorded_guard_selection`, `selection_verified=true` and
`evidence_origin=recorded_build_and_local_context`. The original source, compiler,
policy and probe selections must match the reviewed values. A scripted selection
cannot enter this native route.

The selection's `native_execution_ready=false` and
`execution_authorized=false` remain accurate: selection alone grants no runtime
permission. Its stored acknowledgement is data. Only after reviewing this
specific attempt does the owner separately provide `PULSE_NATIVE_ACK` with the
exact value `QUALIFY_CONTAINMENT_TASK_GUARD_ONLY`. The string is not authenticated
owner identity and grants no reusable permission or global single-use guarantee.

If source, inputs, Python, boot, namespaces or security context changed, stop.
The adapter reconstructs source/input admission and samples the actual context
again; do not remove or normalize identity fields to make an old selection fit.
Any replacement context needs its own reviewed selection and authorization.

## 5. Invoke the unchanged adapter once as a disposable observer

This is the only native qualification invocation in the procedure. It is a
separate process, not an imported call inside a persistent shell's Python host.
Do not wrap it in an automatic retry or a timeout chosen from the 120-second
observation budget alone: admission, replay, publication and separate cleanup
also take time. No external timeout wrapper is introduced here. Any future
supervisor and its failure-preservation behavior require review with the host.

```bash
: "${PULSE_NATIVE_ACK:?separate owner-reviewed native acknowledgement is required}"
test "$PULSE_NATIVE_ACK" = "QUALIFY_CONTAINMENT_TASK_GUARD_ONLY"
test "$(git rev-parse HEAD)" = "$PULSE_SOURCE_COMMIT"
test -z "$(git status --porcelain --untracked-files=all)"
test "$(sha256sum -- "$PULSE_PYTHON" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_PYTHON_SHA256"
PULSE_ATTEMPT_RC=0
"$PULSE_PYTHON" -I -B tools/run_required_gate_idempotence_containment_task_guard_attempt_v0.py \
  --selection "$PULSE_ACQUISITION_ROOT/inputs/selection.json" \
  --expected-selection-sha256 "$PULSE_SELECTION_SHA256" \
  --build-record "$PULSE_ACQUISITION_ROOT/build/build.json" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --probe "$PULSE_ACQUISITION_ROOT/build/build-1/probe.elf" \
  --expected-probe-sha256 "$PULSE_PROBE_SHA256" \
  --policy "$PULSE_POLICY" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --acknowledgement "$PULSE_NATIVE_ACK" \
  --out "$PULSE_ACQUISITION_ROOT/attempt" \
  > "$PULSE_ACQUISITION_ROOT/logs/attempt.log" 2>&1 || PULSE_ATTEMPT_RC=$?
printf '%s\n' "$PULSE_ATTEMPT_RC" > "$PULSE_ACQUISITION_ROOT/metadata/attempt-exit-code.txt"
```

The adapter admits zero or one qualifier invocation; a failed prefix never
causes a retry. An unresolved owned task requires actual observer termination,
including when record publication fails. The unchanged CLI handles its fatal
path with `os._exit(1)`. The operator must not substitute a library wrapper that
catches the fatal exception and keeps the observer alive. Process exit is not
itself evidence that cleanup succeeded.

Preserve `attempt/` exactly. Its mandatory members are `request.json`,
`attempt.json`, `selection.json`, `build_record.json`, `probe.elf` and
`policy.json`; `qualification.json` is present only when available. No log,
report, digest manifest or workflow metadata belongs inside this flat bundle.
The preserved `probe.elf` is data and is not an instruction to execute it.

## 6. Reconstruct the original result in two fresh processes

First inspect the retained prefix without editing it. If `request.json` or
`attempt.json` is missing, unreadable, invalidated or empty, preserve that fact
and proceed to checkpoint 3 as an unverifiable/incomplete acquisition. Do not
create replacement JSON. If both files are present, the following captures
their actual original-byte digests and runs both checkers even if the first
reports an incomplete or rejected bundle. Inputs and source remain unchanged.
The source and selected Python checks below must also pass before replay. If
they fail, preserve the prefix and record that replay was not performed. A
later offline replay may use a separately restored clean exact source and
reviewed verifier; it does not require or authorize another native acquisition.

```bash
test "$(git rev-parse HEAD)" = "$PULSE_SOURCE_COMMIT"
test -z "$(git status --porcelain --untracked-files=all)"
test "$(sha256sum -- "$PULSE_PYTHON" | cut -d ' ' -f 1)" = "$PULSE_EXPECTED_PYTHON_SHA256"
PULSE_REQUEST_SHA256=$(sha256sum -- "$PULSE_ACQUISITION_ROOT/attempt/request.json" | cut -d ' ' -f 1)
PULSE_ATTEMPT_SHA256=$(sha256sum -- "$PULSE_ACQUISITION_ROOT/attempt/attempt.json" | cut -d ' ' -f 1)
printf 'request_sha256=%s\nattempt_sha256=%s\n' "$PULSE_REQUEST_SHA256" "$PULSE_ATTEMPT_SHA256" \
  > "$PULSE_ACQUISITION_ROOT/metadata/attempt-original-digests.txt"
PULSE_CHECK_1_RC=0
"$PULSE_PYTHON" -I -B tools/check_required_gate_idempotence_containment_task_guard_attempt_v0.py \
  --bundle "$PULSE_ACQUISITION_ROOT/attempt" \
  --expected-attempt-sha256 "$PULSE_ATTEMPT_SHA256" \
  --expected-request-sha256 "$PULSE_REQUEST_SHA256" \
  --expected-selection-sha256 "$PULSE_SELECTION_SHA256" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --expected-probe-sha256 "$PULSE_PROBE_SHA256" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --out "$PULSE_ACQUISITION_ROOT/verification/attempt-report-1.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/attempt-check-1.log" 2>&1 || PULSE_CHECK_1_RC=$?
PULSE_CHECK_2_RC=0
"$PULSE_PYTHON" -I -B tools/check_required_gate_idempotence_containment_task_guard_attempt_v0.py \
  --bundle "$PULSE_ACQUISITION_ROOT/attempt" \
  --expected-attempt-sha256 "$PULSE_ATTEMPT_SHA256" \
  --expected-request-sha256 "$PULSE_REQUEST_SHA256" \
  --expected-selection-sha256 "$PULSE_SELECTION_SHA256" \
  --expected-build-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --expected-probe-sha256 "$PULSE_PROBE_SHA256" \
  --accepted-policy-sha256 "$PULSE_ACCEPTED_POLICY_SHA256" \
  --out "$PULSE_ACQUISITION_ROOT/verification/attempt-report-2.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/attempt-check-2.log" 2>&1 || PULSE_CHECK_2_RC=$?
printf 'check_1=%s\ncheck_2=%s\n' "$PULSE_CHECK_1_RC" "$PULSE_CHECK_2_RC" \
  > "$PULSE_ACQUISITION_ROOT/metadata/verification-exit-codes.txt"
PULSE_REPORT_COMPARE_RC=0
cmp -- "$PULSE_ACQUISITION_ROOT/verification/attempt-report-1.json" \
  "$PULSE_ACQUISITION_ROOT/verification/attempt-report-2.json" \
  > "$PULSE_ACQUISITION_ROOT/logs/report-comparison.log" 2>&1 || PULSE_REPORT_COMPARE_RC=$?
printf '%s\n' "$PULSE_REPORT_COMPARE_RC" > "$PULSE_ACQUISITION_ROOT/metadata/report-comparison-exit-code.txt"
```

The fresh processes reconstruct the source, original input relationships and raw
qualification independently; they do not sample their own environment to replace
the recorded one. The expected request/attempt digests were measured after
acquisition from retained original files, not read from claims inside those
files. They select bytes for replay and custody. They do not authenticate the
owner, physical invocation count, kernel or acquisition process.

## Owner checkpoint 3: classify and preserve the result

| Observation | Required treatment |
| --- | --- |
| Both checker exits are 0 and reports are byte-identical | Inspect the actual native acceptance fields below; equality alone is insufficient. |
| Checker exit 1 with `preserved_incomplete_selected_guard_attempt` | Preserve the incomplete original attempt and its reports; no native completion. |
| Checker exit 2, missing report, invalid receipt or mismatching reports | Preserve original bytes, exit codes and logs as rejected/unverifiable evidence; no accepted result. |
| Adapter nonzero exit or interrupted acquisition | Retain the failure independently of any parseable files; do not infer successful acquisition from a surviving completion-looking prefix. |
| `accepted_scripted_selected_guard_attempt` | Scripted evidence only; it cannot satisfy this native procedure. |

A successful native result requires adapter exit 0, two checker exits 0,
byte-identical reports, `status=accepted_native_selected_guard_attempt`,
`execution_mode=native`, `invocation_count=1`, `selected_attempt_verified=true`,
`native_selected_guard_attempt_verified=true`,
`complete_guard_probe_sequence_verified=true` and `observer_exit_required=false`.
Inspect the original attempt and raw qualification together with the reports.
The original source/input/context relationships must still be those reviewed;
an unexplained outer-procedure failure is not erased by a narrower accepted
checker report. Record the result without promoting its scope.

Preserve the entire new acquisition directory, including incomplete prefixes,
logs, selected-input records and any reports. Keep the exact reviewed source
revision available for independent replay. A transport archive is a custody
object, not a native rerun or an additional acceptance result. If creating one,
select a new absolute `PULSE_ARCHIVE` path outside both the acquisition directory
and checkout, retain its parent directory, and create it without overwriting:

```bash
: "${PULSE_ARCHIVE:?select a new external archive path}"
[[ "$PULSE_ARCHIVE" = /* ]]
test "$PULSE_ARCHIVE" = "$(realpath -m -- "$PULSE_ARCHIVE")"
[[ "$PULSE_ARCHIVE" != "$PULSE_ACQUISITION_ROOT/"* ]]
[[ "$PULSE_ARCHIVE" != "$PULSE_SOURCE_ROOT/"* ]]
tar -C "$PULSE_ACQUISITION_ROOT" -cf - . > "$PULSE_ARCHIVE"
sha256sum -- "$PULSE_ARCHIVE" > "$PULSE_ARCHIVE.sha256"
```

Copying or publishing the preserved evidence and adding a hosted route remain
separate owner-directed steps. This procedure performs no automatic upload,
repository write, workflow dispatch or policy relaxation.

## Future GitHub acquisition route

The separate [host survey](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_v0.md)
now provides a manual GitHub carrier for bounded read-only observations of a
concrete hosted VM and candidate tool bytes. It precedes the build and native
checkpoints in this procedure. Its survey acknowledgement is not either later
execution acknowledgement; a new hosted context still requires its own fresh
selection and owner review. The survey does not qualify the positive task births
or implement the native acquisition route below.

The separate [compile-only GitHub carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
now carries the limited build stage under an explicitly selected host/tool
profile and the separate build acknowledgement. It records the new host,
rejects profile drift, invokes the unchanged build producer once, reconstructs
the resulting build in two fresh checker processes and preserves the available
packet. It stops before context selection or native qualification. The original
[survey checkpoint](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_RUN_46313538130_v0.md)
does not supply the identity or authorization of a later host.

The first [compile-only preparation, run 46412645718 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46412645718_v0.md),
stopped before the producer because its namespace quota differed from the
historical literal in profile v0. The original refusal remains preserved.
The carrier's explicit profile v1 instead records this one bounded positive
quota and requires exact equality between the new build's preparation and
endpoint observations. This changes the compile-only host-profile selection;
it changes no native restriction, fixed build policy or command in this
manual procedure. A future dispatch must separately accept the new profile
digest and reviewed source as described in the carrier document.

The second [compile-only preparation, run 46472494691 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46472494691_v0.md),
accepted the quota `55554\n` under v1 but stopped because the complete `uname`
identity differed. Its original refusal and profile v1 remain unchanged.
The carrier's profile v2 explicitly permits exactly the two
recorded complete `uname` alternatives and requires the same full identity at
preparation and endpoint. It retains the v1 quota rule and every other selected
condition. This separately pinned compile-only selection does not establish
kernel equivalence, namespace support or native qualification. A future owner
dispatch must accept the v2 digest and a reviewed source containing it; the
native steps and their separate acknowledgement remain unchanged.

The later [compile-only run 46632758372 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
completed under the explicitly accepted v2 profile at source
`623207c1eee4a8bd60bf54c9972787136e61dc4c`. The preserved original packet contains
the two recorded builds, two byte-identical accepted build reports and a final
`verified_recorded_compile_only_packet` report. This completes the recorded
compile-only checkpoint for that occurrence. It produced no native context
selection or native acknowledgement. A later host must prepare a fresh selection;
its boot, namespaces, security context, user identity and Python must then remain
the selected ones through owner review and the native attempt. The original
compile-only host packet cannot stand in for that later selection.

The full native procedure can later be carried by a separately reviewed manual
GitHub workflow after its concrete outer environment is selected. That route
must preserve the same source/input selections, separate acknowledgements,
single disposable observer, incomplete-prefix preservation and independent
replay. Its actual native result will need its own original evidence.

Before adding a workflow, register its explicit carrier role in
`scripts/build_normative_shadow_inventory_v0.py`, binding the exact workflow
path, name and raw-byte digest, and update
`tests/test_build_normative_shadow_inventory_v0.py`. Update acquisition-hygiene
exceptions and their fixture only if the selected workflow introduces a new
requirement, such as a patch-pinned `setup-python` declaration. Acquisition and
offline checking remain distinct roles. The original documentation-only unit
added no workflow. The later survey and compile-only carriers have their own
exact inventory registrations; the remaining native carrier is not yet added.
The existing closed CI manifests remain unchanged.

## Fixed limits and remaining obligations

The unchanged build contract allows two compiler invocations with no retry,
30 seconds per invocation and 5 seconds of cleanup, 65,536 bytes per captured
stdout/stderr stream, a 262,144-byte probe and a 2,097,152-byte build record.
The selection is bounded at 65,536 bytes. Request and attempt records are each
bounded at 131,072 bytes. Raw qualification is bounded at 33,554,432 bytes.
The qualifier retains its 21 cases, 120-second observation budget, 5-second
per-case and cleanup budgets, finite event/byte limits and owned-task obligations.
These component limits are not a total wall-clock promise for the whole route.

No successful guard record admits the executed startup-helper build, complete
compiler/Python dependencies, original namespace/mount/openat2 setup, separate
R/T containment filters, original-entry collector or selected CPython runtime.
No implementation test, documentation check or syntax check of these blocks is
native acquisition evidence. A concrete reviewed execution environment and its
actual preserved result are still required; full B2 and #2879 remain open.
