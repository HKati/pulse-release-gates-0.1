# B2 accepted recorded compile-only build: run 46632758372 / 1

## Observed result

The owner-dispatched [compile-only carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
completed at execution source `623207c1eee4a8bd60bf54c9972787136e61dc4c`.
The fresh preparation and endpoint observations both matched the explicitly
selected limited host profile v2. One producer invocation recorded the two fixed
compiler invocations. Two separate data-only checker processes accepted the
original build record and produced byte-identical reports. The final carrier
report is `verified_recorded_compile_only_packet`.

This is a completed recorded compile-only checkpoint. Neither produced probe
was executed by this route. Context selection, the separately acknowledged
native guard attempt, complete host qualification and B2 remain pending.

| Identity | Recorded value |
| --- | --- |
| Repository | `HKati/pulse-release-gates-0.1` |
| Workflow | `B2 containment task-probe compile-only build v0` |
| Workflow path | `.github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml` |
| Event / branch | `workflow_dispatch` / `main` |
| Run / attempt / workflow run number | `46632758372` / `1` / `5` |
| Job | `142591309210` |
| Actor and triggering actor | `HKati` |
| Execution source | `623207c1eee4a8bd60bf54c9972787136e61dc4c` |
| Created | `2026-12-01T11:03:45Z` |
| GitHub conclusion | `success` |
| Artifact ID | `15480146114` |
| Artifact name | `required-gate-containment-task-probe-build-46632758372-1` |

Sources: [original run](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46632758372),
[original job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46632758372/job/142591309210)
and [original Actions artifact](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46632758372/artifacts/15480146114).
The execution source remains fixed even when a later commit preserves this
checkpoint or updates documentation.

## Exact original preservation

The [original Actions ZIP](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46632758372_1.zip)
is retained byte-for-byte, without unpacking and repacking the original archive.
Its [checksum sidecar](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46632758372_1.zip.sha256)
records the digest also returned by the GitHub artifact API.

| Original object | Bytes | SHA-256 |
| --- | ---: | --- |
| Actions ZIP | 18,432,062 | `abd4d799f13b7360379f2849bb716ab1c98cd043281dc8db00b2c12637fd61e9` |
| `build/build.json` | 225,514 | `93bb87695ce2ff61ce37966573db2ddf8467fa52af300e8069bd816447ed7d67` |
| Each build-checker report | 4,309 | `9f7dc7ccce8cba832454590d53db5d52dcb9e273bc36be508fcbbcead5db70a1` |
| Each retained `probe.c` | 17,330 | `98e9def65d5679a735f134799fb43f6d6c36b0eb53c240f02b7a1ca273db7f77` |
| Each retained `probe.elf` | 10,632 | `51d4e643782e0ac92b69a9089a0b5f0b089f2cbe8d4dfa0e765508cd5f278aad` |
| `host/host.json` | 12,858 | `f0975dea58adb7139d5cb575c6fbed36f0da42cd0319323af07673ce178f7113` |
| `host-endpoint/host.json` | 12,858 | `8cf62626772ad54d4092eb8001fbaab7ec38290a4ddc448375fcb9198cd28696` |
| Each retained profile v2 | 4,246 | `0df51e9214ae2d46cc31f11478bdf31873321ebea6d502f9d567794a51e67ae7` |
| `build/policy.json` | 2,478 | `68f439c03b4c4656ca19263db4eef0eccb35bf44fd9a154b6ec038efa5de474e` |

The ZIP contains exactly 35 unique, CRC-valid regular-file members:

```text
build/build-1/probe.c
build/build-1/probe.elf
build/build-2/probe.c
build/build-2/probe.elf
build/build.json
build/policy.json
build-exit-code.txt
build-packet-exit-code.txt
build-record-sha256.txt
host/compiler.elf
host/host.json
host/profile.json
host/python.elf
host-endpoint/compiler.elf
host-endpoint/host.json
host-endpoint/profile.json
host-endpoint/python.elf
host-preparation-exit-code.txt
host-record-sha256.txt
logs/build-check-1.log
logs/build-check-2.log
logs/build-packet.log
logs/build.log
logs/host-preparation.log
logs/source-final.log
python-bootstrap-comparison.txt
reports/build-packet.json
reports/build-report-1.json
reports/build-report-2.json
reports/check-1-exit-code.txt
reports/check-2-exit-code.txt
reports/host-endpoint.json
reports/host-preparation.json
workflow-start.json
source-final-exit-code.txt
```

There are exactly six retained build files under `build/`. The retained Python,
compiler and probe ELF files are evidence bytes; downloading or reviewing this
checkpoint does not authorize executing them.

## Recorded build and host relationships

The original build record has `status=completed`, `failure=null`, no cleanup
failures, `evidence_origin=recorded_compile_only` and exactly two builds. Each
recorded compiler process returned zero, was reaped and recorded no timeout or
output overflow. Both retained C files and both retained probe ELF files are
byte-identical to their corresponding original-record payloads and to each other.

Both build reports have `status=accepted_recorded_probe_build`,
`build_record_verified=true`, `recorded_compile_only=true` and `build_count=2`.
All six preserved stage/checker exit-code files contain `0\n`. The producer exit,
the two checker exits and the final source check remain separate conditions.

The preparation and endpoint reports both have
`status=matched_recorded_compile_only_host_profile`, `profile_matched=true` and
no mismatches. Their complete kernel identity is:

```text
sysname: Linux
machine: x86_64
release: 7.0.0-1020-azure
version: #21~24.04.2-Ubuntu SMP PREEMPT Tue Nov 10 01:36:36 UTC 2026
```

Both original `max_user_namespaces` readouts contain `58109\n`, satisfying the
selected positive bounded decimal rule and exact within-run equality. Boot,
namespace, complete kernel, GitHub occurrence and selected tool relationships
match at the two sampled endpoints. The whole host records are deliberately
not byte-identical: the preparation and endpoint observer PIDs are 2443 and 2508,
with different PID-specific process readouts. Observer PID equality is not a
condition of this join.

The retained compiler is `/usr/bin/x86_64-linux-gnu-gcc-13`, 1,023,032 bytes,
SHA-256 `1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26`.
The retained observer/build Python is `/usr/bin/python3.12`, 8,020,928 bytes,
SHA-256 `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f`.
The build compiler selection agrees with the independently selected profile and
prepared candidate. The endpoint retained the same selected tool bytes.

The final carrier report records `retained_build_files_verified=true`,
`selected_compiler_relationship_verified=true` and
`fresh_context_endpoints_match=true`. These are scoped recorded-byte and sampled
endpoint checks. They do not authenticate the complete compiler dependency
closure, physical execution, continuous host state or native namespace support.

## Preservation review

A separate data-only review checked the downloaded archive digest and size,
all 35 original members and their CRCs, record/report/policy/probe relationships,
the six exit-code files and the selected endpoint joins. The 21 recorded host
source bindings match the pinned execution source; the 16 build bindings are
their exact selected subset. The review treated every retained ELF as data.
The two accepted build reports remain the original reports from the two hosted
checker processes, with the identities recorded above.

Using the unchanged helper from the pinned execution source, the review also
reproduced both complete 4,797-byte host reports byte-for-byte. A separate data
reconstruction reproduced the complete 2,041-byte final packet report from the
preserved build reports, bytes and endpoint relationships. It did not create a
new host observation or a fresh build-checker acceptance.

A fresh local replay of the full build checker could not be completed because
seven large historical prerequisite carriers were unavailable through the review
retrieval interface. The local checker stopped at its prerequisite contract;
its checks were not weakened. This access limit is separate from the two
successful original hosted checker executions and the data checks above.

The original refusal checkpoints for
[profile v0, run 46412645718 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46412645718_v0.md)
and [profile v1, run 46472494691 / 1](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46472494691_v0.md)
retain their original results, source selections and bytes. This new successful
run does not turn either earlier refusal into an accepted build.

## Synthetic R2 source-fixture boundary

This original ZIP exceeds the unchanged 8 MiB per-entry bound of the synthetic
R2 source fixture. Its existing preservation-only exclusions now include this
one exact repository path. The path must remain absent from the declared local
and public R2 source roles in both builder and checker; a later declared
dependency must fail instead of silently disappearing.

The exclusion is an exact-path fixture rule, not a digest-based exemption or a
new verifier acceptance rule. The sidecar, same-basename files in other
directories and unrelated ZIPs remain source entries. The original archive's
identity is separately pinned by the sidecar and this checkpoint. The generic
oversized-source rejection and the closed CI manifests remain unchanged.

## Next owner checkpoint and remaining boundary

Review this preserved build packet before selecting a fresh native context under
the [manual acquisition procedure](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_GUARD_ACQUISITION_PROCEDURE_v0.md).
The completed compile-only job produced no native selection or native request.
A later job must not reuse this historical boot or namespace observation as its
current execution identity.

The next route must explicitly select its source, original build/probe/policy
inputs, observer Python and outer restrictions, prepare and independently check
a fresh context selection, and present that selection for owner review before
the separate native acknowledgement. Selection and native attempt must use the
same selected boot, namespaces, security context, user identity and Python.
Starting another hosted job does not preserve those instance identities. A
separate hosted carrier must implement this continuity and review boundary
before it can carry the native step; this preservation update adds no carrier.

Keep `namespace_birth_support=unknown`, `host_qualified=false`,
`native_execution_ready=false`, `native_execution_authorized=false`,
`native_qualification_performed=false`, `b2_complete=false`, `metric_pass=null`
and `authority_effect=none`. Executed startup-helper admission, the remaining
full-host qualification, original containment observation, selected CPython and
bootstrap integration, and actual reference acceptance remain separate work.
[#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) stays open.
