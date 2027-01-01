# Q5/B2 · Recovering a lost wait receipt with one selected pidfd

**PULSEmech local research control v0 · 2 January 2027 · Linux x86-64**

With one post-failure handle sample, always inspecting A identified **4 of 6** possible missing receipts. Choosing the handle from the last visible receipt identified **6 of 6**. Both interpreter runs matched these predictions separately. The distinction is between a fixed and a context-dependent selection under the same observation budget.

## What failed and what was recovered

Three direct children A, B and C exit normally. Four global waits return empty. Wait five logs role r. Wait six consumes another child's exit status. The observer tries to deliver this second receipt over an anonymous pipe. Closing the reader after the forks causes a real EPIPE write error. The scoring log privately retains the true wait result. The application log lacks that result. The third child then exits and remains waitable.

The target t is the role whose status wait six consumed. Operationally the predictor sees only r, the prescribed selector and one pidfd poll result at this settled point. The fixture knows the release schedule, but neither selection nor prediction uses it. The recorded choice precedes release of the second child. The decision precedes the full three-handle survey, global peek and last reap in all 36 trials.

## Prospective test

The private plan archive was saved at 2027-01-01 23:41:17.043142 UTC, before the first capture command at 23:41:40.314141315 UTC, both on 2 January in Budapest. The recorded timestamps come from the storage service and local clock. The ZIP in the replay archive’s custody directory is the original premeasurement package. Its plan members match the unpacked copies byte for byte. The protocol is a private advance record, without public registration or independently certified timing.

| Per interpreter | Forecast | CPython 3.12.16 | CPython 3.13.5 |
| --- | ---: | ---: | ---: |
| Intact two-byte deliveries | 6 | 6 | 6 |
| Failed writes with EPIPE | 12 | 12 | 12 |
| Fixed A, exact decisions | 4/6 | 4/6 | 4/6 |
| Fixed A, abstentions | 2 | 2 | 2 |
| Informed choice, exact decisions | 6/6 | 6/6 | 6/6 |
| Incorrect answers in fault arms | 0 | 0 | 0 |
| Unresolved pairs with no probe / A / informed | 3 / 1 / 0 | 3 / 1 / 0 | 3 / 1 / 0 |

All six permutations were exercised in three arms per interpreter. The second schedule reversed the first. In total, 36 fresh trials used 108 child processes on Linux 6.18.64 with glibc 2.41. Both original captures completed once with exit 0. No cases were excluded or replaced. Intact controls do not enter the two fault-arm denominators.

## Why the choice matters

If the last visible role is A, checking A always gives 17. B and C can exchange places as the lost and remaining role without changing that answer. Checking B instead gives 17 when B was consumed, and 1 when C was consumed. For first role B or C, inspect A. The six cases in both runs were as follows.

| Logged r | Actual t | Still waitable | Ordered masks A,B,C | Fixed A | Chosen handle and mask | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| A | B | C | 17,17,1 | abstain | B 17 | B |
| A | C | B | 17,1,17 | abstain | B 1 | C |
| B | A | C | 17,17,1 | A | A 17 | A |
| B | C | A | 1,17,17 | C | A 1 | C |
| C | A | B | 17,1,17 | A | A 17 | A |
| C | B | A | 1,17,17 | B | A 1 | B |

In [Horvat, v1.3, §1](https://doi.org/10.5281/zenodo.25808653), conflicts join encoder inputs sharing the same summary but requiring different answers. Each logged role creates an edge between the other two possibilities for the remaining role. Across the three possible logged roles these edges form a triangle. Even an encoder seeing all three masks needs **three labels** if it lacks r. No binary encoding of that vector works globally. If r is available to select a handle, **one new answer bit** suffices. Distinguish the advice [r=A] from the response bit when the selector needs a separate communication channel.

The observed vectors in each fault arm reconstruct the predicted triangle. Offline enumeration finds 0 of 8 exact blind binary maps and 8 of 27 exact informed one-handle policies. Only fixed A and the B,A,A policy were actually exercised under fault. The other comparisons are mathematical or retrospective. The two interpreter runs share one host and controlled schedules. This is exhaustive case coverage within the model, not an estimate of field reliability.

## Preserved offline replay

Extract the [complete replay archive](PULSEmech_Q5_B2_Conflict_Criterion_v0_REPLAY.zip) into a fresh directory outside the checkout. Run these commands from that directory. The archive SHA-256 is `886b5c340a1116e996e22e3e79912855ca921f58ef645066dad5199add5f0c99`. Use CPython 3.12 or 3.13. The checks use the standard library. The pair checker starts only the mathematical enumerator as a separate interpreter. No live process operations use the PIDs in the data.

```sh
sha256sum -c SHA256SUMS
PIN=24528c1ba46be500f525846dca94c1995f36b59f8793e6de41e23bf8c95e7f9d
python3 -ISB plan/verify_pair.py "$PIN" evidence/run0.jsonl evidence/run1.jsonl
python3 -ISB audit_results.py | cmp - observations.csv
```

The pair checker requires both run identifiers, the plan digest, all manifest members and the predicted table. It calls a separate reader that imports no capture logic. Its match report should reproduce replay/pair-3.12.json exactly. Each input gave byte-identical replay reports across both Python versions. The checker rejected 366 malformed variants and kept 36 adverse but well-formed variants as counterevidence across the two input packets. Those 402 changes were synthetic checks and do not count as live trials.

The post-capture audit derives roles from PIDs and positive wait results without using the schedule or the recorded order field. It reproduces observations.csv, counts the residual conflicts and checks all blind binary maps and all one-handle policies. This is a separate calculation on the same records. The reader and the recorder were developed with AI assistance. No third-party replication or peer review is claimed.

## Boundaries

The error occurs after kernel success and private receipt capture. Timing between kernel return and the first store, in-flight EINTR, crashes and concurrent reapers remain outside this test. The decision functions and private audit share a process. Event order and code establish the intended data flow under trust in the fixture. They cannot authenticate the execution or enforce isolation. The selector uses one extra handle sample for classification. Startup barriers, the known wait count, validation and the later audit cost additional work.

This is a standalone local control inspired by [#3172](https://github.com/HKati/pulse-release-gates-0.1/pull/3172). It does not execute the production cleanup loop. Full B2, all twelve operator pairs and [Step 5C](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) remain open. No policy, workflow, gate, metric or release authority changes.

## Files and integrity

- plan/ contains the protocol, finite forecast, enumerator, recorder, reader and two-packet checker frozen before capture.
- custody/ contains the original plan ZIP, SHA-256 `58f792819be0ef9c7b380f9817b39d87475650f418003132d87e06aa31357f0d`.
- evidence/ contains both original JSONL streams, UTC bounds, exit codes and empty stderr files.
- replay/ contains the per-input reports and combined results under both interpreters.
- audit_results.py and observations.csv were added after measurement for tabulation.
- SHA256SUMS covers every other file in the bundle. Keep the externally supplied digest for verification.
