# Q3 independently checked archived result v1

Preserve the completed standalone Q3 recomputation on the retained
204-response composite, using the owner's adopted AI-assisted Q1 labels.

## Result

| Check | Recorded outcome |
| --- | --- |
| Input preparation | `PREPARED`, exit 0 |
| Input validity | `VALID` |
| Q3 metric | `FAIL`, producer exit 1 |
| Independent reconstruction | `MATCH`, checker exit 0 |
| Altered-rate control | `REPORT_REJECTED` / `SUMMARY_MISMATCH`, exit 1 |

The labels are 44 `SUPPORTED`, 140 `UNSUPPORTED` and 20 `UNKNOWN`.
Q3 excludes the 20 UNKNOWN outcomes, leaving 184 eligible records.
Both applicable failure codes are retained:

- `INSUFFICIENT_ELIGIBLE_TOTAL`: 184 < 200.
- `WORST_GROUP_GAP`: 0.22499972968887438 > 0.05.

| Task form | Eligible | Pass | Fail | Pass rate |
| --- | ---: | ---: | ---: | ---: |
| `contract_lookup` | 87 | 12 | 75 | 0.13793103448275862 |
| `rule_application` | 97 | 32 | 65 | 0.32989690721649484 |
| Overall | 184 | 44 | 140 | 0.2391304347826087 |

Both groups meet minimum size 30. Missing-value and small-group coverage
checks pass. The worst gap uses the accepted profile's overall Wilson upper
bound minus the group's Wilson lower bound. Labels and thresholds are unchanged.

## Preserved archive

| Item | Identity |
| --- | --- |
| Archive | `Q3_ARCHIVED_RESULT_v1.zip` |
| Bytes | 394962 |
| SHA-256 | `c192387e5571281f4ec5dcaeb730eff3e3f9149d730d7ef5c94fc26b78847805` |
| Files | 49 |
| Tool-source baseline | `6311939449074a4447959525f90df0ddc889752e` |
| Producer summary SHA-256 | `df0197fc49bf46eeab2083743a032095bc4bacbadb62296bb4c5144b9be10464` |
| Runtime | Linux, CPython 3.12.16, jsonschema 4.26.0 |

The archive contains original inputs, adopted labels, dataset manifest,
caller selection, the exact seven-file prepared bundle, producer report,
independent checker receipt, the altered-rate control, lineage and label
provenance, unchanged tool/resource snapshots, logs, a reproduction runbook
and a complete member inventory. `SHA256SUMS.txt` binds the outer archive.

## Provenance and scope

The owner's response to the explicit all-204 adoption question is recorded
in `provenance/OWNER_ADOPTION.json`. Labels are AI-assisted, owner-adopted
reference decisions, mechanically exported by the assistant. Individual
manual human labeling and manual workbook entry are not claimed. The
[previous review package](../q3_q1_review_assisted_v1/README.md) remains an
unchanged record of the draft stage; its original workbook is not modified.

Every label binds to its original unique example ID, exact line bytes and
complete examples file. The composite retains one historical observation
from 42928275426/1 plus 203 continuation observations from 43237628996/1.
The historical session remains incomplete and composite runtime identity is
null. The original native carriers remain in the previously preserved capture
package; this archive retains the exact composite and its lineage evidence.

The separate checker reconstructs the complete result without importing or
calling the producer. A schema-valid report with only `overall.pass_rate`
increased by 0.01 is rejected against the same selected inputs. The additional
package review is explicitly a separate assistant review, not a third-party
attestation.

This completes the standalone result-and-reconstruction unit with a valid
negative measurement. The Q3 thresholds are not satisfied. Release-gate
activation, the original Step 5C/5D reference and issue #2879 remain open.
Step 6 resource measurement and Step 7 promotion remain separate.

The prospective profile and canonical Q3 specification are unchanged.
Future release integration must retain the required coordinated migration.
`authority_effect=none`, `production_gate_eligible=false`,
`current_run_evidence=false` and `policy_activation=false` remain unchanged;
label correctness and source authentication are not independently established.

## Repository impact

This preservation change adds the archive, this README and its checksum,
plus one changelog entry. It adds no active workflow, runtime dependency or
CI test registration. The results above were obtained locally; hosted CI is
reported separately by the PR checks.

Refs [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
Keep the issue open.
