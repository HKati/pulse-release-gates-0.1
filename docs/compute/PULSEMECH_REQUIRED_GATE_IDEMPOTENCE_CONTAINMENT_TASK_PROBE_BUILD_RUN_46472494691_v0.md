# B2 compile-only preparation refusal: run 46472494691 / 1

## Observed result

The second owner-dispatched
[compile-only carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
stopped during host preparation. The selected profile v1 accepted the recorded
`max_user_namespaces` value `55554\n`. Its only reported mismatch was
`context:uname`: the selected complete Azure-suffixed kernel identity differed
from the new AWS-suffixed identity. The producer stage and the stage containing
both build-checker processes were skipped. No task-probe was compiled or
executed, and this run has no successful build receipt.

The refusal is correct under the selected v1 profile. This checkpoint preserves
the original result and separates it from the prospective profile v2 decision.

| Identity | Recorded value |
| --- | --- |
| Repository | `HKati/pulse-release-gates-0.1` |
| Workflow | `B2 containment task-probe compile-only build v0` |
| Workflow path | `.github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml` |
| Event / branch | `workflow_dispatch` / `main` |
| Run / attempt / workflow run number | `46472494691` / `1` / `2` |
| Job | `142037826211` |
| Actor and triggering actor | `HKati` |
| Execution source | `92a27fc696bd3193b40644a16a1a1b21edf82732` |
| GitHub conclusion | `failure` |
| Original preparation exit | `1` |
| Final source check exit | `0` |
| Artifact ID | `15403776693` |
| Artifact name | `required-gate-containment-task-probe-build-46472494691-1` |

Sources: [original run](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46472494691)
and [original job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46472494691/job/142037826211).

## Exact original preservation

The [original Actions ZIP](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46472494691_1.zip)
is preserved without unpacking and repacking it. Its
[checksum sidecar](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46472494691_1.zip.sha256)
records the digest also returned by the GitHub artifact API.

| Original object | Bytes | SHA-256 |
| --- | ---: | --- |
| Actions ZIP | 9,067,973 | `8cc280a0f18e62acc56a5ca74c089a69aba5090a5dc9d8e4cdcbc7e53839bfc5` |
| `host/host.json` | 12,880 | `71179082daf8840e7b0ec213dcf36566768787ce0eaac27b246ec3ad1c0e0088` |
| `host/profile.json` | 3,946 | `1ccdbc9062813a7064ee6534cac9b9a44afd90ecaad301768ed3b43961f3de21` |
| `reports/host-preparation.json` | 4,810 | `b059609564343d0f685d6db4cac6aeb008b521f0570f64b65a799b88b4c46f33` |

The ZIP has exactly twelve CRC-valid, unique regular-file members:

```text
host/compiler.elf
host/host.json
host/profile.json
host/python.elf
host-preparation-exit-code.txt
host-record-sha256.txt
logs/host-preparation.log
logs/source-final.log
python-bootstrap-comparison.txt
reports/host-preparation.json
source-final-exit-code.txt
workflow-start.json
```

The two retained ELF files are observed Python/compiler candidates, not generated
task-probe outputs. They are treated only as data during this reconstruction.
There is no `build/` output, checker report, endpoint packet or successful final
carrier report in this preserved preparation prefix.

## Exact mismatch and other observations

The original report says:

```text
status=preserved_nonmatching_compile_only_host
profile_matched=false
mismatches=["context:uname"]
```

| `uname` field | Selected v1 value | New preserved value |
| --- | --- | --- |
| `sysname` | `Linux` | `Linux` |
| `machine` | `x86_64` | `x86_64` |
| `release` | `7.0.0-1020-azure` | `7.0.0-1018-aws` |
| `version` | `#21~24.04.2-Ubuntu SMP PREEMPT Tue Nov 10 01:36:36 UTC 2026` | `#19~24.04.1-Ubuntu SMP PREEMPT Thu Nov 12 17:17:32 UTC 2026` |

Two subfields differ within the one exact `uname` selection. The suffixes are
recorded identity strings and do not independently establish the physical
hosting provider or equivalence between the two kernels.

All other selected preparation observations matched: image
`ubuntu24 / 20261122.23.1`, OS, process/security observations, required readouts,
owner/source/workflow identities and both selected tool byte sequences and
attributes. The Python candidate is `/usr/bin/python3.12`, SHA-256
`e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f`;
the compiler candidate is `/usr/bin/x86_64-linux-gnu-gcc-13`, SHA-256
`1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26`.

The quota `55554\n` satisfies v1's canonical positive decimal/LF format and
authored numeric domain. Its endpoint equality was not evaluated because
preparation stopped. Required `jsonschema` module-location discovery was
available; optional `referencing` was unavailable. AppArmor enabled was recorded
as `Y\n` and its user-namespace restriction remained `1\n`. None of these
observations is a successful namespace-creation or native qualification result.

## Independent data-only reconstruction

The original helper at execution source
`92a27fc696bd3193b40644a16a1a1b21edf82732` validated the original host record,
original v1 profile and preserved candidate files as data. All 21 recorded
source paths matched their recorded size and SHA-256. The entire reconstructed
4,810-byte report was byte-identical to the original report, including the
same mismatch and the SHA-256 shown above. The profile was also byte-identical
to the v1 profile at that source.

This is a new verification of one preserved acquisition. It is not another
host observation, compiler invocation, build or native qualification.
Historical reconstruction must retain this original source and profile;
profile v2 and its helper cannot replace the historical selection.

## Prospective compile-only profile v2

The separately pinned [profile v2](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v2.json)
permits exactly the two complete `uname` objects above. Their fields cannot be
mixed. The entire rule is fixed in reviewed source and selected by an external
canonical profile digest; it is not expanded from runtime measurements.

The full `uname` object must match between preparation and endpoint within a
future build, even if both individually belong to the selected set. Any third
identity, malformed rule, conflicting literal selection or changed endpoint
blocks acceptance. The v1 quota rule and all other selected conditions remain
unchanged. Profiles v0/v1, both historical failures, the fixed build policy
and native selection/qualification contracts remain byte-identical.

The preservation ZIP exceeds the unchanged 8 MiB synthetic R2 source-entry
limit. The source fixture excludes only this exact preservation carrier
alongside the three existing carriers. All four must remain absent from the
declared local/public R2 source roles of both builder and checker. Neighboring
sidecars, same-basename files at other paths and unrelated ZIPs remain source
entries; oversized unrelated entries remain rejected.

## Remaining boundary

A future owner run must select a reviewed merged source containing profile v2,
its exact digest, and `BUILD_CONTAINMENT_TASK_PROBE_ONLY`. No future run ID,
artifact ID, probe digest or successful result is predeclared here.

Keep `namespace_birth_support=unknown`, `host_qualified=false`,
`native_execution_ready=false`, `native_execution_authorized=false`,
`native_qualification_performed=false`, `b2_complete=false`, `metric_pass=null`
and `authority_effect=none`. [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open. A successful compile-only result would still need its own
preserved packet and owner review before a separate native step.
