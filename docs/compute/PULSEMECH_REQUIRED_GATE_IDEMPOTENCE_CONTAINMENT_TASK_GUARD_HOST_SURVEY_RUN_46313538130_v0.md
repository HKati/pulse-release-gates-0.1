# B2 candidate-host survey: original run 46313538130 / 1

## Status and scope

The first owner-dispatched [host survey](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_HOST_SURVEY_v0.md)
completed as `accepted_recorded_host_survey` on 2026-11-29. The original
recorded observation set is complete under that survey contract; its limited
read-only preconditions are satisfied. The original artifact and its exact
digest are preserved below.

This is one historical host observation. It does not establish positive
namespace births, native task-guard qualification, compiler/interpreter
dependency closure, B2 completion or release authority. Keep
`namespace_birth_support=unknown`, `host_qualified=false`,
`native_execution_ready=false`, `execution_authorized=false`,
`b2_complete=false`, `metric_pass=null`, `authority_effect=none` and
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.

## Original occurrence and custody

| Field | Recorded value |
| --- | --- |
| Repository | `HKati/pulse-release-gates-0.1` |
| Workflow | `B2 containment task-guard host survey v0` |
| Run / attempt / workflow number | `46313538130 / 1 / 1` |
| Event / ref / actor | `workflow_dispatch / refs/heads/main / HKati` |
| Execution source | `5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9` |
| Run created / updated | `2026-11-29T21:41:21Z / 2026-11-29T21:41:41Z` |
| Budapest local time | `2026-11-29 22:41 CET` |
| Service conclusion | `success` |
| Artifact ID | `15331040597` |
| Original ZIP size | `9058827` bytes |
| Original ZIP SHA-256 | `8693b455231808b4e55167b2e246d07e1d1814ef472a51446eb884050aaf205a` |

Sources: [run](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46313538130),
[job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46313538130/job/141505129062)
and [service artifact](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46313538130/artifacts/15331040597).

Repository copies:

- [Original artifact ZIP](required_gate_idempotence_containment_task_guard_host_v0/preservation/host_survey_46313538130_1.zip).
- [Original artifact SHA-256](required_gate_idempotence_containment_task_guard_host_v0/preservation/host_survey_46313538130_1.zip.sha256).

The repository ZIP is byte-identical to the downloaded service artifact, not a
rebuilt archive. Its measured digest matched the artifact API's reported
`sha256:` value. This comparison records a service-associated custody
relationship; it does not independently authenticate physical observations or
the service's identity assertions.

The ZIP contains 15 original files: three bundle members, the workflow-start
record, the separately retained original-record digest, four exit-code files,
four logs and two checker reports. The bundle contains only
`host-survey.json`, `python.elf` and `compiler.elf`. The copied executables
remain evidence data.

## Reconstruction results

| Check | Result |
| --- | --- |
| Collector exit | `0` |
| Original checker exits | `0 / 0` |
| Final exact-source check exit | `0` |
| Original checker status | `accepted_recorded_host_survey` |
| Required-observation gaps | Empty |
| Limited read-only preconditions | `true` |
| Original report comparison | Byte-identical |
| Two subsequent local checker processes | Both exit `0`; byte-identical to both original reports |

The original `host-survey.json` is 9,576 bytes, SHA-256
`63e2153199835d533ebb26e240cacb58a475b4ee1c2e462b9cf6208f6ed8a36a`.
The external `record-sha256.txt` selects those exact original bytes.

Each report is 1,131 bytes, SHA-256
`a502a51c7921b72c376c06a66461b13170d1d89597c73ba0039ab0674cbc6fef`.
The subsequent local review retrieved the exact four source files at the
execution commit, checked their Git blob identities and matched their size and
SHA-256 inventory against the original record before reconstruction.

These are four processes using the same reviewed checker over **one original
observation**, not four acquisitions or four independently designed verifiers.
The local replays perform data reconstruction only. They neither invoke the
copied compiler nor execute the copied Python or any probe.

## Recorded host and candidate tools

| Observation | Original value |
| --- | --- |
| OS | Ubuntu 24.04.5 LTS |
| Runner image / recorded version | `ubuntu-24.04 / 20261122.23.1` |
| Kernel | `Linux 7.0.0-1020-azure`, `x86_64` |
| Byte order / pointer bytes / page bytes | `little / 8 / 4096` |
| Real/effective UID and GID | `1001` |
| Thread count / children | `1 / none` |
| Standard descriptors / SIGCHLD | All three valid / default handling |
| Effective/permitted/inheritable capabilities | All zero |
| TracerPid / NoNewPrivs / Seccomp / Seccomp filters | `0 / 0 / 0 / 0` |
| Current LSM label | `unconfined` |
| Unprivileged user-namespace control | `1` |
| Maximum user namespaces | `58121` |
| Yama ptrace scope | `1` |
| AppArmor unprivileged-user-namespace restriction | `1` |
| AppArmor unprivileged-unconfined restriction | `0` |
| Active LSMs | `lockdown,capability,landlock,yama,apparmor,bpf,ima,evm` |

The capability bounding set is nonzero. The limited survey preconditions do
not require it to be zero. Neither that set nor the other recorded security
values is a containment result.

| Candidate | Canonical path | Bytes | SHA-256 |
| --- | --- | --- | --- |
| Observer Python, recorded version 3.12.3 | `/usr/bin/python3.12` | `8020928` | `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` |
| Compiler candidate | `/usr/bin/x86_64-linux-gnu-gcc-13` | `1023032` | `1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26` |

Both candidates satisfy the checker's bounded ELF64/little-endian/x86-64 and
recorded file-attribute checks. The current interpreter binding matches the
retained Python candidate. The compiler was not invoked, so its canonical
filename is not a measured compiler-version-command result. Python 3.12.3 is
the observer/build-tool candidate, distinct from the separately planned real B2
runtime.

These measured candidate hashes are review inputs. They do not automatically
become independently accepted tool selections or complete dependency closure.

## Optional AppArmor read and historical boundary

The sole non-read optional observation is `apparmor_enabled=too_large`;
its original value is not present. That field is optional in the reviewed
contract, so this outcome does not invalidate required-observation completeness.

Source review found that the original common reader checks advertised
`st_size` against the 128-byte limit before reading this virtual sysfs
attribute. Its stat metadata was not preserved in the artifact; the exact
triggering cause therefore cannot be established from this record alone.
The subsequent collector correction uses an actual-byte-bounded read for this
one fixed attribute while preserving regular-file, no-follow, identity and
stability checks. Ordinary artifact and binary admission remain unchanged.

The correction does not alter this historical record, its original source
inventory or its accepted classification. Reconstruct this run with its exact
historical source, not a later collector version.

The `unconfined` label and `unprivileged_userns_clone=1` do not prove that the
required positive `L -> R` namespace-bearing birth succeeds. The record also
contains `apparmor_restrict_unprivileged_userns=1`; Ubuntu documents restrictions
affecting unprivileged unconfined applications as well
([Ubuntu release notes](https://documentation.ubuntu.com/release-notes/24.04/#unprivileged-user-namespace-restrictions)).
No native operation was attempted by this survey, so neither its success nor
its failure can be inferred from these readings.

## Repeating data-only reconstruction

Use the exact execution checkout
`5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9`. Verify the original ZIP digest
and safely extract it to a fresh directory. Use its `bundle/` directory
without adding logs or reports to that directory. For each new checker process:

```bash
python3 -I -B tools/check_required_gate_idempotence_containment_task_guard_host_v0.py \
  --bundle /absolute/path/to/extracted-original/bundle \
  --expected-record-sha256 63e2153199835d533ebb26e240cacb58a475b4ee1c2e462b9cf6208f6ed8a36a \
  --expected-source-commit 5a447cde8cb23a2a24a6f050b1cf7dc765eb3ed9 \
  --out /absolute/path/to/new-report.json
```

Select a separate new output path for the second process; require both exit
codes and the exact original classification, then compare report bytes.
A new checker host does not replace any of the recorded host observations.

## Next bounded step

The separately acknowledged
[compile-only GitHub carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
uses these observations as its declared review basis. Its exact limited build
profile is an authored selection for explicit owner review. A new hosted job
must record its own host and compare the selected observables and tool bytes
before invoking the existing build producer.

The same-boot/namespace/security/user/Python requirement binds the later fresh
context selection to the later native attempt. It does not turn this completed
survey VM into the identity of a future build or native host. A compile-only
result still needs its own preserved build record and independent
reconstruction; native acquisition retains the later owner checkpoint.

