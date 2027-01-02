# Q5/B2 · Did the sixth wait collect a status?

**Local unknown-consumption control v0 · 2 January 2027 · Linux x86-64**

In the [earlier control](https://github.com/HKati/pulse-release-gates-0.1/pull/3173), the sixth wait was known to have collected a child's exit status. That assumption allowed one selected pidfd sample to identify the missing role. Here a successful collection is uncertain. **Two selected samples resolved the outcome in every case. Even the full three-mask vector could not always identify whether a call occurred.**

## Two measurements in the same trial

Let r be the role logged at wait five, following four empty global waits. Let s,w be the two other roles in alphabetical order. All three direct children have exited by the decision point. The visible summary contains no sixth receipt. A closed pipe produces the same EPIPE on an attempted checkpoint in every mode.

| Mode | Hidden action | Observed s,w | First answer | Second answer |
| --- | --- | --- | --- | --- |
| N | Skip wait six | 1,1 | abstain | none |
| S | Collect s | 17,1 | s | s |
| W | Collect w | 1,17 | abstain | w |
| E | Wait six returns empty | 1,1 | abstain | none |

Every r in A,B,C was tested in each mode. The full audit vector has 17 at r. A decision after the first sample precedes the second sample. The final decision precedes the full survey. Two samples refer to two handles. The fixture also performs setup, readiness and verification calls outside this decision budget.

## Forecast and measured results

| Quantity per interpreter | Forecast | CPython 3.12.16 | CPython 3.13.5 |
| --- | ---: | ---: | ---: |
| First probe, definite correct answers in N,S,W | 3/9 | 3/9 | 3/9 |
| Both probes, definite correct answers in N,S,W | 9/9 | 9/9 | 9/9 |
| Both probes including E | 12/12 | 12/12 | 12/12 |
| Indistinguishable N,E pairs for call occurrence | 3 | 3 | 3 |
| Open pipe control followed by EPIPE | 12/12 | 12/12 | 12/12 |
| Wrong answers | 0 | 0 | 0 |

All 24 trials used fresh groups of three children on one Linux 6.18.64 host environment with glibc 2.41. The two interpreter runs reversed the trial order. Both completed on the first attempt. There were no excluded trials. The 3/9 single-probe result measures exact decisions with six abstentions in each primary block. No statistical reliability estimate follows from this finite coverage.

For identity or none, the measured conflict graph has six vectors and nine edges. Exactly six of 729 blind three-label encodings work. No binary one does. For the Boolean consumption target two of 64 binary maps work. For invocation there are three loops because N and E share the same visible summary and vector but differ in the presence of a sixth wait return. The private audit can tell these histories apart. The decoder cannot. See [Horvat, §1, v1.3](https://doi.org/10.5281/zenodo.25808653) for the conflict criterion.

## Custody and scope

The private plan ZIP was saved at 00:05:55.581905 UTC. The first capture command began at 00:06:11.207479 UTC on 2 January 2027. These are storage-service and local times, without independent time certification. The exact plan archive has SHA-256 `719d51d072069de2bd1d9f41b1b5c0c22de8e28cf0215a42575c5fd805d433ae`.

The fixture explicitly chose whether to call waitpid. Its marker write failed on the closed pipe in all four cases. This tests a missing checkpoint at a controlled cut. It does not show that the write error caused the omission, nor that waitpid itself was interrupted. The earlier experiment instead lost a two-byte receipt after a successful wait. The two studies differ in fault placement. Within the present study, restricting the admissible set to S,W restores the one-probe decoding rule for the same measured masks.

All hidden results and gates are excluded from the decision functions by their arguments. The trusted fixture and audit share a process. Recorded PIDs are inert during replay. The project used AI assistance to design, implement and check the study. No public preregistration, third-party reproduction or independent human review is claimed.

This standalone research control leaves native B2 qualification, all twelve operator pairs and [Step 5C](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open. No change to release authority, deployment policy, workflow or gate evaluation follows.

## Offline verification

Extract the [offline archive](PULSEmech_Q5_B2_Unknown_Consumption_v0_REPLAY.zip) outside the checkout. Verify SHA-256 `0b2cf4d17012ba8ce6f31513301ab4dec73391b75ad122d6f457264171c4bd0e`. From the extracted archive root, use CPython 3.12 or 3.13 and the standard library. The checker launches only the finite mathematical enumerator. Running the live fixture is unnecessary.

```sh
sha256sum -c SHA256SUMS
PIN=d28dc40e0bb845a381d599f9f1e7b9582da91257cc4a495109998a50872692a5
python3 -ISB plan/verify_pair.py "$PIN" evidence/run0.jsonl evidence/run1.jsonl
python3 -ISB tabulate.py | cmp - observations.csv
```

The two replay reports for each input matched byte for byte. Across the two original streams 246 synthetic invalid variants were rejected and 24 valid adverse variants were explicitly classified as counterevidence. The additional tabulation uses actual wait and reap records without the mode and schedule labels. It was added after capture. The unmodified premeasurement archive is in custody, the original streams in evidence and the expected reports in replay. Plan files include the exact measurement, predeclared analysis and independent reader code.
