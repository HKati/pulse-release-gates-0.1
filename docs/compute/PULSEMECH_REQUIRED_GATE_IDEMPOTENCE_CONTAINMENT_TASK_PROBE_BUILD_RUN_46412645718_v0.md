# B2 compile-only preparation refusal: run 46412645718 / 1

## Observed result

The first owner-dispatched
[compile-only carrier](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_HOSTED_v0.md)
stopped during host preparation. The accepted v0 host profile required the exact
historical `max_user_namespaces` bytes `58121\n`; the new host recorded `58109\n`.
This was the sole reported profile mismatch. The producer stage and the stage
containing both build-checker processes were skipped. There is no compiled
probe or successful build receipt from this run.

The refusal is correct under the selected v0 profile. This checkpoint preserves
that original result and separates it from the prospective profile v1 decision.

| Identity | Recorded value |
| --- | --- |
| Repository | `HKati/pulse-release-gates-0.1` |
| Workflow | `B2 containment task-probe compile-only build v0` |
| Workflow path | `.github/workflows/required_gate_idempotence_containment_task_probe_build_v0.yml` |
| Event / branch | `workflow_dispatch` / `main` |
| Run / attempt / workflow run number | `46412645718` / `1` / `1` |
| Job | `141827225548` |
| Actor and triggering actor | `HKati` |
| Execution source | `a15d3f27d880a0961dbd382d7dd9fc72c6c09117` |
| GitHub conclusion | `failure` |
| Original preparation exit | `1` |
| Final source check exit | `0` |
| Artifact ID | `15374951758` |
| Artifact name | `required-gate-containment-task-probe-build-46412645718-1` |

Sources: [original run](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46412645718)
and [original job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/46412645718/job/141827225548).

## Exact original preservation

The [original Actions ZIP](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46412645718_1.zip)
is preserved without unpacking and repacking it. Its
[checksum sidecar](required_gate_idempotence_containment_task_probe_build_hosted_v0/preservation/compile_only_46412645718_1.zip.sha256)
records the digest also returned by the GitHub artifact API.

| Original object | Bytes | SHA-256 |
| --- | ---: | --- |
| Actions ZIP | 9,067,740 | `2f239f46e7744a82b8668aa3aab2669258cd949715c109eb908b04b6b92bf874` |
| `host/host.json` | 12,858 | `051b7635f6338ba7c1bc19a819133dcb7da7ce4de4816c012117c5cea96c3fa2` |
| `host/profile.json` | 3,721 | `6c9b6eab57c0a7f184e54e80644aec551ecc6a7ecc631e30cc603a8db87e65b7` |
| `reports/host-preparation.json` | 4,824 | `634b181b7d48bdc02cc9653773032e392f16bdfddb9efb57e39097732c3e4242` |

The ZIP has exactly twelve members:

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

The two retained ELF files are the observed Python and compiler candidates.
They are not generated task-probe outputs. Their original bytes are data for
verification and are not executed during replay.

## Exact mismatch and other observations

The original report says:

```text
status=preserved_nonmatching_compile_only_host
profile_matched=false
mismatches=["readout:max_user_namespaces"]
```

| Observation | Accepted v0 value | New preserved value |
| --- | --- | --- |
| `/proc/sys/user/max_user_namespaces` | `58121\n` | `58109\n` |
| Image | `ubuntu24 / 20261122.23.1` | matched |
| Kernel release | `7.0.0-1020-azure` | matched |
| Selected Python | `/usr/bin/python3.12`, SHA-256 `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` | matched |
| Selected compiler | `/usr/bin/x86_64-linux-gnu-gcc-13`, SHA-256 `1b99826121ae6682a634e5efe09bd3e3df58ce58e0b28f849114ab5b89139c26` | matched |
| Required `jsonschema` module location | available | available |
| Optional `referencing` module location | recorded, not required | unavailable |
| AppArmor enabled readout | optional observation | `Y\n` |
| AppArmor user-namespace restriction | `1\n` | matched |

The quota is a configured per-user namespace limit, as described by the
[Linux kernel sysctl documentation](https://docs.kernel.org/admin-guide/sysctl/user.html).
It is not a remaining-slot count or a namespace-creation success result.
This acquisition does not record the cause of the difference: it preserves
neither a RAM/threads-max derivation nor the history of sysctl writes.
The difference must not be described as twelve consumed namespaces.

The corrected AppArmor reader produced a fresh `Y\n` observation. It does not
retroactively fill the earlier survey's optional `too_large` observation.

## Independent data-only reconstruction

The original helper at execution source
`a15d3f27d880a0961dbd382d7dd9fc72c6c09117` was used to validate the original
host record, original v0 profile and both preserved candidate files as data.
All 21 recorded source paths matched their recorded size and SHA-256 before
reconstruction. The entire reconstructed 4,824-byte report was byte-identical
to the original report, with the same SHA-256 shown above and the same refusal.

This is a new verification of one preserved acquisition. It is not another
host observation, compiler invocation, build, or native qualification. Replay
of this historical packet must use its pinned original source; the active v1
profile and later helper source cannot substitute for its original selection.

## Prospective compile-only profile v1

The new [profile v1](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v1.json)
changes the treatment of this one observation for a future separately accepted
compile-only run. The [v0 profile](required_gate_idempotence_containment_task_probe_build_hosted_v0/build_host_profile_v0.json)
remains byte-identical and this historical result remains rejected.

| Condition | Prospective v1 rule |
| --- | --- |
| Quota readout | Required successful read with canonical positive decimal ASCII and exactly one LF. |
| Authored numeric domain | `1..2147483647`; this is this profile's chosen domain, not a statement of the complete kernel ABI range or available capacity. |
| Across different host instances | No equality to the historical literal `58121` or to this run's `58109`. |
| Within the new build | Preserve the actual preparation readout and require the full endpoint readout object to match exactly. |
| Missing, malformed, zero, out-of-domain or changed endpoint value | Stop and preserve the available prefix. |
| Other selected observations | Retain the existing exact image, kernel, tool, security, source and owner/run conditions. |
| Native meaning | Namespace birth support remains unknown; no native execution is authorized. |

The quota rule is fixed before dispatch and selected by an external profile
digest. It is not generated by accepting the new host's measurements. No
sysctl is written and no environment restriction is disabled. The fixed build
policy and native selection/qualification contracts remain unchanged. The
host-profile acceptance semantics have changed explicitly and prospectively.

The preservation ZIP exceeds the unchanged 8 MiB synthetic R2 source-entry
limit. The test fixture therefore excludes this exact preservation-only path
alongside the two existing exact carriers, and verifies that no excluded path
is a declared local/public R2 source role. Neighboring metadata, unrelated ZIPs
and oversized source-entry rejection remain covered.

## Remaining boundary

A future owner run must select a reviewed merged source containing profile v1,
its exact new digest, and `BUILD_CONTAINMENT_TASK_PROBE_ONLY`. No future run ID,
artifact ID, probe digest or successful result is predeclared here.

Keep `namespace_birth_support=unknown`, `host_qualified=false`,
`native_execution_ready=false`, `native_execution_authorized=false`,
`native_qualification_performed=false`, `b2_complete=false`, `metric_pass=null`
and `authority_effect=none`. [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open. Successful compilation, if later acquired, still requires its
own preserved result and review before the separate native step.
