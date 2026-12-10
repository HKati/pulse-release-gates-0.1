# B2 bootstrap requests for the selected EPF runtime

At source `3bfd068d1bfd2fa8116004dd1b495940c45e41c3`, the existing v0 containment
verifier accepted separate preparation requests for the worker and collector
diagnostic phases of the selected CPython 3.11.16 capsule. The verifier rebuilt
both requests from the runtime retained in #3091 and the original launcher and
entry bytes. Preparation started zero selected processes and applied the
snapshot operator zero times. [Selected runtime](B2_SELECTED_RUNTIME_9aa85ca6.md)

## Original inputs and results

The runtime capsule SHA-256 is
`bb98319e5bfde183b617d14ac7a8d4ee0e71224fea22d912589df70508b84db2`.
The bootstrap plan SHA-256 is
`01826a98ec2e0b68117db9bf38253b94e8c8c2c4672dded59e0f50ee616863aa`.
The two projections each contain 713 files totaling 43,396,545 bytes. The 712 files in
the bootstrap plan contribute 43,386,977 bytes. The additional 9,568 bytes are
the static entry program. Its two original recorded builds match byte for byte.
The requests assign file mode `0400` to 711 entries and `0500` to the loader
and static entry. These are declared modes in the requests.
[Historical input bindings](../../preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d/native_inputs.json)

| Diagnostic phase | Request bytes | SHA-256 | Result |
| --- | ---: | --- | --- |
| Worker | 225,103 | `72a8120b27ea25a0f056e4f7b3035136197a8856e6883fd730f0778b9fc2e655` | Accepted |
| Collector | 225,112 | `0bcc7a1a241c38742476c0cfd8fcd4434fda89983dec4dc3bc6fe6d6366a5081` | Accepted |

For each phase the original `prepare` and separate `check` commands produced
byte-identical verification reports. In a negative control, the checker received
the collector selection and the worker request with the worker request's correct
digest. It rejected the pair with `containment_request_reconstruction_mismatch`.
This tests the phase binding even when the submitted request's hash is correct.
[Worker report](../../preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d/worker_check.json) · [Collector report](../../preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d/collector_check.json) · [Crossed-phase rejection](../../preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d/crossed_phase_check.json)

## Observation carrier capacity

The smaller v0 observation ZIP carries inputs, outputs and receipts for the
twelve paired cases. It is separate from the runtime capsule. The capacity tool
uses the original source preparation and expected member roster. It reads Git
source bytes and the selected input bytes without collecting new output.

| Decoded contents | Bytes |
| --- | ---: |
| Seven bound Git sources | 124,416 |
| Protocol, input catalog and observation mapping | 76,531 |
| Operator selection | 4,156 |
| Twelve original inputs | 519 |
| 72 future snapshot, metadata and diagnostic members, at 4,096 each | 294,912 |
| Three future control members, at 524,288 each | 1,572,864 |
| Conservative upper bound for this selection | 2,073,398 |
| Decoded format limit | 2,097,152 |
| Margin at these simultaneous per-member ceilings | 23,754 |

The roster uses 98 of 123 permitted members. An ordinary stored ZIP with this
roster adds 13,352 header bytes. The acquisition writer uses DEFLATE. Its actual
encoded size and the contents of an observed carrier remain unmeasured.
Different source or selection bytes require a fresh size calculation.
[Capacity result](../../preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d/observation_capacity.json) · [Observation format](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_OBSERVATION_v0.md)

## Offline replay

Use a trusted Linux Python environment with the repository's verifier dependencies
and Git. Keep a checkout at `3bfd068d1bfd2fa8116004dd1b495940c45e41c3` with the original
Git blobs available locally, including the two historical ZIPs named in the
input manifest and the two source revisions of the operator selection. Use the
existing `B2_SELECTED_RUNTIME_9aa85ca6_PRESERVE.zip` or its exact inner
`runtime_capsule.zip`. The replay script reads archived binaries as data.

From the new PR tree or the unpacked upload package, run the following with
paths appropriate to the local checkout, preserved capsule and fresh output.

```sh
records=preservation/required_gate_idempotence_bootstrap_requests_v0/source_3bfd068d
python3 -B "$records/replay.py" \
  --repository /path/to/trusted-baseline-checkout \
  --records "$records" --capsule /path/to/B2_SELECTED_RUNTIME_9aa85ca6_PRESERVE.zip \
  --output /path/to/new-output
```

For the capacity measurement, run from a project checkout containing this PR's
tool and its dependencies, with the two operator source revisions available.

```sh
python3 -B tools/check_required_gate_idempotence_carrier_capacity_v0.py \
  --selection "$PWD/preservation/required_gate_idempotence_runtime_selection_v0/source_9aa85ca6/operator_selection.json" \
  --selection-sha256 2dd82db5be97dc394ca644a69678d61bfa5d84366016773f97586007127525be \
  --repository-root "$PWD"
python3 -m pytest -q tests/test_required_gate_idempotence_carrier_capacity_v0.py
```

The existing [B3 synthetic idempotence workflow](../../.github/workflows/b3_synthetic_snapshot_idempotence_v0.yml)
runs the six carrier-capacity regressions in a separate step on pull requests
and pushes to `main`. The existing test manifests and historical test sources
retain their original bytes.

## Execution and freshness

Both accepted reports record `boundary_request_verified=true`,
`attempt_complete=false` and `finite_diagnostic_valid=false`. Host qualification,
actual loader and bootstrap observations, and the supported handoff for the 24
EPF applications remain open. An applicable host change needs a fresh review
and a separate owner decision before a native retry. Rebuild the requests if
their selected capsule, source, plan, launcher, entry, policy or phase changes.
The previous guard attempt retains its original case-20 refusal.

`native_retry_authorized=false`, `b2_complete=false`, `metric_pass=null`,
`authority_effect=none`. [B2 tracking issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
