# From Mathematical Prediction to Native Linux Validation

*Exact recovery and observation limits in PULSEmech Q5/B2*

Katalin Horvat · 2 January 2027 · Research note v0

**Can a parent process recover a missing wait result? Can it tell whether the wait ran at all?**
When the parent could skip the wait or receive an empty return, inspecting two process handles
identified which child, if any, supplied an exit status in **12 of 12 cases**. Even the final
readings of all three handles settled whether the call ran in only **6 of 12**. Both interpreter
runs gave the same counts.

[Recorded example](#two-histories-one-observation) · [Predictions and results](#predictions-and-results) · [Proof for n roles](#exact-costs-for-n-roles) · [Offline replay](#offline-replay) · [Limits](#what-remains-open)

## Two histories, one observation

A single parent reaps three children, A, B and C. It keeps a process file descriptor (pidfd) for
each child. Four nonblocking waits return empty. Wait five collects A's exit status and the parent
logs A. The next log entry is missing.

The following two trials from the
[unknown-consumption study](q5_b2_unknown_consumption_v0/README.md) agree on the logged role and
every final poll mask. The private event trace shows how they differ.

| What happened at slot six | Final masks in A, B, C order | Status collected at slot six | Call ran |
| --- | --- | --- | --- |
| The parent skipped the wait | `17, 1, 1` | None | No |
| The parent called `waitpid(-1, WNOHANG)` and received `(0, 0)` | `17, 1, 1` | None | Yes |

Read lines 2 and 5 of `observations.csv` in the
[U archive](q5_b2_unknown_consumption_v0/PULSEmech_Q5_B2_Unknown_Consumption_v0_REPLAY.zip). The
corresponding raw trials are on lines 2 and 5 of `evidence/run0.jsonl`. Both children B and C
remained available to reap.

At this observation point all three children had exited. In these records, a mask of `1` meant the
child's status was still available. A mask of `17` meant the parent had already collected it. The
two rows therefore agree on the collection outcome.
**Any rule using only the logged role and these masks must give the same answer in both rows.** A
definite answer about invocation would be wrong in one of the two trials.

## From the conflict criterion to a prediction

The starting point is the free-label criterion in Katalin Horvat,
[*When does exact recovery force a counter to cycle?*](https://doi.org/10.5281/zenodo.25808653),
v1.3, §1, p. 2. The link identifies the work across versions. The two protocols also record the
digest of the cited PDF.

Here the summary identifies the child logged at wait five. The observation is the ordered vector
of final masks. A decoder receives the summary and a message computed from the vector alone.

Fix the possible histories and the question. Join two observations whenever the same summary
permits both and the correct answers differ. A message derived from the observation allows exact
recovery precisely when it assigns different labels to each such pair. Necessity follows because
identical decoder inputs give identical outputs. For sufficiency, each attainable summary and
label then has a unique answer.

When a conflict joins an observation to itself, the graph has a **loop**. Even passing the entire
observation to the decoder leaves that conflict unresolved. The example above creates a loop for
invocation. It creates none for collection. The same pair occurs with B or C logged, giving three
loops in total. This uses the paper’s conflict criterion. The experiments make no claim about
counter periods.

### What changed between the studies?

| Evidence | Question and intervention | What was known in advance |
| --- | --- | --- |
| [Cleanup Interrupt, §34](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_NATIVE_v0.md#34-interrupting-the-sixth-cleanup-operation) | Stop at two Python wrapper boundaries around the sixth operation. Did the wrapper see an outcome? | This earlier control supplied the mask distinction used in the next designs. |
| [K · Lost wait receipt](q5_b2_conflict_criterion_v0/README.md) | A successful sixth wait is recorded privately. Delivery of its two-byte receipt fails with `EPIPE`. Which child supplied the status? | A collection is guaranteed. The plan compares a fixed handle with a handle selected from the log. |
| [U · Unknown consumption](q5_b2_unknown_consumption_v0/README.md) | The same checkpoint write fails with `EPIPE` after each scheduled action, including omission. What can the observer still infer? | The plan uses K's result, allows omission and includes three empty-return controls. |

The earlier control had five possible operations and two cuts. Ten answers shared a reduced
observation, so identifying both operation and cut took four fixed-width bits. One bit sufficed
when the operation was known. The two later studies fix the operation type and ask about its
effect and invocation. Their trial counts below exclude the earlier control.

## Predictions and results

Let `r` be the role logged at wait five. Call the other two roles `s` and `w` in alphabetical
order. If `r = A`, inspect B first. Otherwise inspect A first. A **probe** reads one selected
handle after the children have exited.

- **K** allows either remaining role to have supplied the status.
- **U0** adds the possibility of skipping the wait. There are three choices of `r` and three possible actions.
- **U+** adds one empty return per logged role. U0 is the nine-case subset of U+.

The plans specified the following counts separately for each interpreter. A definite answer of
**none** is a valid result. An abstention leaves the question open.

| Question | Cases and observation | Predicted | CPython 3.12.16 | CPython 3.13.5 |
| --- | --- | ---: | ---: | ---: |
| Which child, if any? | K · fixed A | 4/6 | 4/6 | 4/6 |
| Which child, if any? | K · selected `s` | 6/6 | 6/6 | 6/6 |
| Which child, if any? | U0 · `s` alone | 3/9 | 3/9 | 3/9 |
| Which child, if any? | U0 · `s` and `w` | 9/9 | 9/9 | 9/9 |
| Which child, if any? | U+ · `s` alone | 3/12 | 3/12 | 3/12 |
| Which child, if any? | U+ · `s` and `w` | 12/12 | 12/12 | 12/12 |
| Did the call run? | U+ · all three masks, assessed offline | 6/12 | 6/12 | 6/12 |

The first six rows count correct decisions recorded live. Every unresolved live decision was an
abstention. There were zero wrong decisions. The last row counts histories with a unique
invocation answer given `r` and the full survey. The U plan predicted that limit before capture.
The analysis used the recorded trials afterward.

**Why the first probe changes value**

In K, inspecting A tells us nothing new when A is already logged. Inspecting `s` instead gives
either `17`, identifying `s`, or `1`, which forces `w` because collection is guaranteed. In U, a
`1` at `s` leaves both `w` and **none** possible. Reading `w` settles this. Restricting the U
records to the six known-collection cases restores the one-probe rule in an offline calculation.

### How to count the evidence

The two studies ran on one Linux 6.18.64 x86-64 host with glibc 2.41. Within each study the second
interpreter used the reverse trial order. Each trial used three fresh children.

| Study | Per interpreter | Trials across both interpreters | Children |
| --- | --- | ---: | ---: |
| K | 6 intact deliveries, 6 fixed, 6 selected | 36 | 108 |
| U | 9 primary cases and 3 empty returns | 24 | 72 |
| **Total** | **30 trials** | **60** | **180** |

Each U trial recorded the first decision before the second probe, and the second decision before
the full survey. Adding the rows of the prediction table would count the same trials repeatedly.
The counts measure coverage of a finite case family. They do not estimate reliability in
deployment.

**Observation boundary**

The fixture used exit checks to establish readiness. Given the role mapping and `r`, the
post-write readiness records would themselves identify the remaining children, reducing the
additional probe cost for collection to zero. The decision functions received only the permitted
roles and masks. The audit reconstructed the answers from the private wait returns and checked the
collection outcome against the final reaps. The budget excludes barriers, readiness checks and the
later audit. It counts handles inspected, even if a single system call could poll several handles.

## Exact costs for n roles

We derived this extension after capture. The Linux studies used three roles. For the proof, take
any integer $n \ge 2$, allow every logged role $r$, and let $D$ be the set of collected roles at
the observation point. In K, $D=\{r,t\}$ for any $t\ne r$. U also permits $D=\{r\}$. The target is
$t$ or **none**. Every admissible case must receive a correct answer without abstention.

| Resource for exact collection recovery | K, even $n$ | K, odd $n$ | U, either parity |
| --- | ---: | ---: | ---: |
| Worst-case single-role probes with $r$ known | $n-2$ | $n-2$ | $n-1$ |
| Labels in one message from an encoder that sees only $D$ | $n-1$ | $n$ | $n$ |

### Proof for probes

The observer knows $r$ and may adaptively ask whether individual roles belong to the same fixed
set $D$. There are $n-1$ candidates besides $r$. In K, after fewer than $n-2$ negative answers to
distinct candidate queries, at least two candidates remain. Stop at the first positive answer or
infer the sole remaining candidate after all other answers are negative. For $n=2$ the only
candidate is already forced.

In U, even the last untested candidate competes with **none**. If every answer is negative, all
$n-1$ candidates must be checked. Testing until a positive answer or exhaustion attains the bound.
The same worst case applies if we ask only whether any collection occurred in U.

### Proof for messages

In the three-role records, $D$ consists exactly of the roles with mask `17`. In the general model,
the encoder sees $D$ alone and sends one label. The decoder also knows $r$. In K, each possible
pair is an edge of the complete graph on the roles. Two edges sharing a role must have different
labels because that role can be $r$. Conversely, a proper edge coloring makes the incident edge
uniquely recoverable.

- **Even $n$.** Each vertex needs $n-1$ colors. For $n=2$ one edge suffices. Otherwise name one role $\infty$ and number the rest modulo $n-1$. In round $a$, pair $\infty$ with $a$ and pair $a+i$ with $a-i$ for $1\le i\le(n-2)/2$. Each round pairs all roles. Every finite pair has a unique midpoint because $n-1$ is odd. The $n-1$ rounds give the colors.
- **Odd $n$.** Each color covers at most $(n-1)/2$ disjoint edges. Covering $n(n-1)/2$ edges takes at least $n$ colors. Number the roles modulo $n$ and send the sum of the two roles modulo $n$. Subtracting $r$ recovers $t$.
- **Uncertain collection.** At any fixed $r$, the singleton and the $n-1$ pairs require $n$ different labels. Use the same sum for pairs and send $2r$ modulo $n$ for the singleton $\{r\}$. Subtracting the logged role gives $r$ exactly in the singleton case. This works for either parity.

With three roles both families need three labels, or two fixed-width bits. For U the archived
enumeration gives an explicit check. Of the 64 binary maps on six mask vectors, none works.
Exactly six of the 729 three-label maps work for collection identity. In K, an observer who
already knows $r$ can instead select one handle and use its binary answer. If the selector must
receive extra information over another channel, that communication has its own cost.

## Offline replay

The two archives contain the original plans, forecasts, raw events, readers and expected reports.
The recorded storage and local command times place each plan before its first measurement. There
was no public preregistration or independently certified timing.

| Replay ZIP | Plan saved, UTC | First command, UTC | ZIP SHA-256 |
| --- | --- | --- | --- |
| [K](q5_b2_conflict_criterion_v0/PULSEmech_Q5_B2_Conflict_Criterion_v0_REPLAY.zip) | 2027-01-01 23:41:17 | 2027-01-01 23:41:40 | `886b5c340a1116e996e22e3e79912855ca921f58ef645066dad5199add5f0c99` |
| [U](q5_b2_unknown_consumption_v0/PULSEmech_Q5_B2_Unknown_Consumption_v0_REPLAY.zip) | 2027-01-02 00:05:55 | 2027-01-02 00:06:11 | `0b2cf4d17012ba8ce6f31513301ab4dec73391b75ad122d6f457264171c4bd0e` |

Compare each ZIP with its digest, then extract it into a separate empty directory outside the
checkout. From each extracted root, run its block in Bash on Linux with CPython 3.12 or 3.13. The
checks use the Python standard library. They treat recorded PIDs as data and do not start a live
measurement.

### K · Lost wait receipt

```bash
(
  set -euo pipefail
  sha256sum -c SHA256SUMS
  pin=24528c1ba46be500f525846dca94c1995f36b59f8793e6de41e23bf8c95e7f9d
  python3 -ISB plan/verify_pair.py "$pin" evidence/run0.jsonl evidence/run1.jsonl |
    cmp - replay/pair-3.12.json
  python3 -ISB audit_results.py | cmp - observations.csv
  echo "K replay matched"
)
```

### U · Unknown consumption

```bash
(
  set -euo pipefail
  sha256sum -c SHA256SUMS
  pin=d28dc40e0bb845a381d599f9f1e7b9582da91257cc4a495109998a50872692a5
  python3 -ISB plan/verify_pair.py "$pin" evidence/run0.jsonl evidence/run1.jsonl |
    cmp - replay/pair-3.12.json
  python3 -ISB tabulate.py | cmp - observations.csv
  echo "U replay matched"
)
```

The two archived interpreter reports for each study are byte-identical, so both commands use the
same reference version. Each plan is in `plan/PREREGISTRATION.md` and its numerical forecasts are
in `plan/forecast.json`.

To inspect the invocation limit in U, group `observations.csv` within each run by
`logged_r, mask_A, mask_B, mask_C`. Three groups contain two rows each with opposite `invoked_H`
values. The six other groups each have one row. Every group has a unique `consumed_F`.

A later audit found that the original standalone readers accepted synthetic copies with a zero
user ID or a floating-point trial count. The four original streams have positive integer user IDs
and integer counts. Verify the archive digests and manifests as well as the reader output.
Replaying a record cannot authenticate the original execution.

## What remains open

A complete, trusted record of a sixth return would distinguish an omitted call from an empty
return **in this model**, where every invoked wait returns. A missing return could have other
explanations if calls can remain pending or be interrupted.

In the fault trials the write failed after the scheduled action. The fixture chose whether to
invoke the wait before it attempted the write. Neither study interrupted a system call in flight,
covered the interval from kernel return to the first private record, or tested crashes or
concurrent reapers. The decision functions and audit shared one trusted process. Full native B2
qualification, the twelve operator pairs and
[Step 5C](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) remain separate work.

**Release boundary**

These studies provide research evidence only. They leave `b2_complete`, required gates, deployment
policy and release authority unchanged. A recovered answer grants no permission to act.

Katalin Horvat directed the investigation. ChatGPT assisted with research design, code,
mathematical derivations, analysis, writing and internal checks. The checks reuse the same
observations. Independent replication and external peer review remain open.
