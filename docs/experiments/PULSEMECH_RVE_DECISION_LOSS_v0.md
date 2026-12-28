# PULSEmech — How much does an ambiguous measurement cost?

*Relation Validity Error (RVE) · Extraparadoxon · 28 December 2026 · v0*

Two decision rules both attain **99.2575% accuracy** on the same 3,200,000
states. One never grants permission in error. The other grants permission
in 19,440 states where B is unavailable. The difference comes entirely from how they resolve ties.

This study extends [the transfer criterion](PULSEMECH_RVE_SCOPE_TRANSFER_v0.md)
from [#3151](https://github.com/HKati/pulse-release-gates-0.1/pull/3151)
and the [ten-state study](PULSEMECH_RVE_TEN_STATE_v0.md) from
[#3150](https://github.com/HKati/pulse-release-gates-0.1/pull/3150).
It supports [#2858](https://github.com/HKati/pulse-release-gates-0.1/issues/2858)
and [#3069](https://github.com/HKati/pulse-release-gates-0.1/issues/3069).

[Offline checker](../../tools/check_rve_decision_loss_v0.py) ·
[Tests](../../tests/test_check_rve_decision_loss_v0.py) ·
[Reference output](../../preservation/rve_decision_loss_v0/verification.json) ·
[SHA-256 inventory](../../preservation/rve_decision_loss_v0/SHA256SUMS)

## 1. Three questions about the same evidence

Fix a finite set of states, a retained observation and a binary target.
Give every state weight one. A decision rule sees only the retained
observation. It must give the same answer to every state in a group
with an identical reading. For each reading $r$, let $y_r$ and $n_r$
count the true YES and NO states. Write $D$ for the readings with both
counts positive.

| Decision requirement | Sharp bound | Rule attaining the bound |
| --- | --- | --- |
| Always decide, minimize total errors | $\sum_r \min(y_r,n_r)$ errors | Select the majority target in each group. Either answer works on ties. |
| Always decide, forbid false YES | $\sum_{r\in D} y_r$ missed YES states | Say YES exactly in groups containing only YES states. |
| Allow UNKNOWN, require every definite answer to be correct | $\sum_{r\in D}(y_r+n_r)$ abstentions | Answer on pure groups and return UNKNOWN on every mixed group. |

**Proof.** In any one group, choosing YES costs $n_r$ errors and choosing
NO costs $y_r$. The smaller count is attainable independently in each
group. A single true NO rules out YES under the second requirement.
In a mixed group both binary answers make a mistake, which forces
abstention under the third requirement. All three constructions agree
on pure groups. Summing the independent group bounds proves sharpness.

A group also contributes $y_r n_r$ unordered pairs with opposite targets.
Pair counts, minimum errors and mandatory abstentions answer different
questions. UNKNOWN records an unresolved target. Mapping it to a block
would be a separate policy choice.

## 2. What the observer can see

Use the [two-sheet model](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md).
Each of the five named columns A through E of a binary $6\times5$ matrix
$M$ contains three ones. Repetition is allowed. A label is available
when omitting its column leaves each row covered exactly twice. The
target $q$ asks whether B is available **in the current state**.

The base reading $R$ retains $H=MM^{\mathsf T}$, the complete A column and
the availability of A. The main comparison adds the exact A/B overlap
$G_{AB}$, where $G=M^{\mathsf T}M$. The observer gets no component identity,
state index, history or further information about B. Pooling is part of
the experiment. A rule with access to the component can use more information.

For example, the following two states exchange columns B and C. They
agree on $H$, column A, A's availability and the overlap. In the first,
omitting B leaves six twos. In the second it leaves $(2,3,3,1,2,1)$.

| A | B | C | D | E | A available | A/B overlap | B available |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| 124 | 123 | 146 | 356 | 235 | 0 | 2 | 1 |
| 124 | 146 | 123 | 356 | 235 | 0 | 2 | 0 |

## 3. Exact loss on the pooled domain

All $20^5$ labeled states give 375,400 readings for this observation.
Exactly 37,200 states permit B. The 3,960 mixed readings have just two
group sizes.

| True YES per group | True NO per group | Readings | States | Opposite pairs | Minimum errors |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 6 | 3,240 | 38,880 | 116,640 | 19,440 |
| 6 | 18 | 720 | 17,280 | 77,760 | 4,320 |
| **Total across mixed readings** | | **3,960** | **56,160** | **194,400** | **23,760** |

The best total binary error count is $6(3{,}240+720)=23{,}760$.
The two extreme majority rules differ only on the 3,240 tied readings.

| Majority rule | Correct YES | False YES | False NO | Correct NO | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ties go to NO | 13,440 | 0 | 23,760 | 3,162,800 | 99.2575% |
| Ties go to YES | 32,880 | 19,440 | 4,320 | 3,143,360 | 99.2575% |

With zero false YES allowed, at most **13,440 of 37,200** permitted
states can receive YES. The minimum missed share among true YES states
is $23{,}760/37{,}200=99/155$, approximately **63.87%**. That share uses
only true YES states as its denominator. Both accuracy figures above
use all 3,200,000 states. For comparison, always answering NO scores
98.8375% and misses every permitted state.

An exact partial rule can answer YES on 13,440 states and NO on
3,130,400. It must return UNKNOWN on at least **56,160**, including
23,760 true YES and 32,400 true NO states. Maximum exact coverage is
3,143,840 / 3,200,000 = 98.245%.

### Sensitivity to the population

Restricting the population to states that permit at least one operation
removes 3,032,400 isolated states. The mixed groups and all their counts
survive intact. The minimum counts of
errors and abstentions stay fixed while the population shrinks.

| Population | States | Mixed states | Best binary accuracy | Maximum exact coverage |
| --- | ---: | ---: | ---: | ---: |
| All labeled states | 3,200,000 | 56,160 | 99.2575% | 98.2450% |
| Active states only | 167,600 | 56,160 | 85.8234% | 66.4916% |

These are finite counts under equal state weights. Operational rates
would require a distribution for the deployment in question.

### Sensitivity to the observation

Each row adds the indicated information to the same $R$. The last row
uses a different observation of B. The columns count states.

| Observation | Minimum binary errors | Maximum true YES with zero false YES | Minimum UNKNOWN for exact answers |
| --- | ---: | ---: | ---: |
| R | 37,160 | 0 | 140,600 |
| R plus A/B equality | 35,280 | 1,920 | 129,240 |
| R plus exact A/B overlap | 23,760 | 13,440 | 56,160 |
| R plus the B row-sum bit | 0 | 37,200 | 0 |

The equality of minimum errors and missed YES in the overlap case
depends on its group counts. For $R$ alone, every YES shares a reading
with at least one NO. A few of these groups have a YES majority, so the
unconstrained optimum makes fewer errors than always saying NO.

### What the additional bit does

Write $d_i=H_{ii}$ and $s_B=\sum_j G_{Bj}=\sum_{i\in B}d_i$, including
the diagonal entry of $G$. For the stated target,

```math
q=1\quad\Longleftrightarrow\quad
\bigl(\forall i,\ d_i\in\{2,3\}\bigr)\ \land\ (s_B=9).
```

With degrees in $\{2,3\}$, the 15 incidences force exactly three rows
of degree three. A sum of nine selects exactly those rows for B.
Conversely, restoring B after a valid omission gives this degree pattern
and sum. The diagonal is already visible. The example in section 2
rules out zero additional bits, and the truth value of $s_B=9$ suffices.
Computing it requires access to the B overlaps or equivalent data.
This is a transmission bound for one target. Dropping the degree test
would yield 905,760 false YES states.

## 4. A separate witness in the recorded Q5 control

[Run 52278846971, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52278846971)
was preserved in [#3149](https://github.com/HKati/pulse-release-gates-0.1/pull/3149).
This post hoc check uses the [original archive](../../preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0/run_52278846971_attempt_1/b2-traced-cleanup-52278846971-1.zip)
at its existing path. The [control account](../compute/PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_NATIVE_v0.md#22-preserved-traced-cleanup-and-offline-replay)
describes the phases and the [original replay](../../tools/check_required_gate_idempotence_containment_entry_traced_cleanup_result_v0.py)
checks the full evidence.

The target for each wait is a specific post-event predicate. Are both
`after.pidfd.pid` and `after.pidfd.ns_pid` equal to `-1`? The checker reads
these fields directly and keeps them outside every observation. Sequence
numbers locate evidence and play no role in the grouping.

| Event | Waited PID | Role of observer | Status | Peek errno after wait | Poll after wait | PID fields after wait | Target |
| ---: | ---: | --- | ---: | ---: | ---: | --- | --- |
| 14 | 2164 | C tracer | 9 | 10 | 1 | 2164, 2164 | NO |
| 16 | 2164 | C adopting parent | 9 | 10 | 17 | -1, -1 | YES |
| 17 | 2163 | B tracer | 9 | 10 | 1 | 2163, 2163 | NO |
| 19 | 2162 | A direct parent | 9 | 10 | 17 | -1, -1 | YES |
| 20 | 2163 | B adopting parent | 9 | 10 | 17 | -1, -1 | YES |

- **Narrow reading.** The pair `(status, after.peek.errno)` is always
  `(9, 10)`. The five events form one mixed group with six opposite pairs.
- **Reading with identity.** Add `waited_pid`, the complete `offered` object
  and the device and inode of the retained pidfd. The groups are
  (14, 16), (17, 20) and (19). Both pairs disagree on the target while
  retaining the same process identity within each pair. The first
  observation of each pair still records state `Z`.
- **Narrow reading plus one observed bit.** Adding the truth value of
  `after.poll & 16` separates (14, 17) from (16, 19, 20) in this trace.
  The two groups each contain repeated observations of a single target
  value. Selection and evaluation used the same five events.

One conflicting pair disproves sufficiency for that particular reading.
The observed separation by the poll bit gives a candidate to test on a
held-out control. It supplies no general rule about process removal.
The [existing B2 checker](../../tools/check_required_gate_idempotence_containment_entry_traced_cleanup_v0.py)
already tracks pending obligations and distinguishes tracer and parent
waits. No control logic or earlier conclusion changes here. The incidence
model and this trace use different targets and populations. Their rates
cannot be combined.

## 5. Reproduction and scope

Use Python 3.11 or later in a checkout containing #3149 and #3151.
The upload contains only the changes for this study. Keep the existing
archive and the [scope-transfer reference](../../preservation/rve_scope_transfer_v0/verification.json)
in place. From the repository root run

```bash
python3 -I -S -B tools/check_rve_decision_loss_v0.py
python3 -I -S -B tests/test_check_rve_decision_loss_v0.py -v
```

The checker fixes A to 123 by row symmetry and enumerates 30,800 choices
of B and the multiset of C, D and E. Each tail has 1, 3 or 6 distinct
orderings, all sharing a reading and target. Permuting rows bijectively
maps the fixed A block to every other A block. Since A is visible, the
20 blocks have disjoint readings. Multiply **group frequencies** by 20
and keep the multiplicities within each group unchanged.

The independent test visits every ordered state, encodes the upper
triangle of $H$ with four bits per entry and compares entire histograms
for the exact overlap, its active restriction and the additional bit.
It also compares all four aggregate observation summaries with #3151.

The checker verifies the pinned archive before decoding, binds events
to the recorded run and receipts, and recomputes both sections. It emits
the verified JSON only after an exact byte comparison. The JSON SHA-256
is `850d29372465e6f972cb57c2a55bad50272d11e51aaf0bb1e7f100149ccea860`.
Input hashes and the selected event groups are in the same record.
The commands use only the standard library, read recorded data offline
and never operate on live PIDs.

This study changes no workflow, release gate, policy, control or original
archive. B2 completion and [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remain open. `metric_pass=null` and `authority_effect=none`.
