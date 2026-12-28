# PULSEmech — Predicting when a decision rule stops transferring

*Relation Validity Error (RVE) · Extraparadoxon · 28 December 2026 · v0*

A local pilot compared predictions with operations on Linux pipes, SQLite
text constraints and civil time windows. On the challenge inputs the
earlier rules made **no errors in 11,117 operations under the original
conditions**. Expanding the conditions produced **184 errors in 9,247
operations**. The forecast identified every affected row. With the
specified extra observations the revised rules agreed with all 20,364
challenge outcomes.

[Transfer criterion](PULSEMECH_RVE_SCOPE_TRANSFER_v0.md) ·
[Decision loss and Q5 witnesses](PULSEMECH_RVE_DECISION_LOSS_v0.md) ·
[Original pilot](../../preservation/rve_three_system_transfer_v0/three_system_pilot_v0.zip) ·
[Verification record](../../preservation/rve_three_system_transfer_v0/verification.json) ·
[Offline checker](../../tools/check_rve_three_system_transfer_v0.py) ·
[Tests](../../tests/test_check_rve_three_system_transfer_v0.py)

Supporting research for [#2858](https://github.com/HKati/pulse-release-gates-0.1/issues/2858)
and [#3069](https://github.com/HKati/pulse-release-gates-0.1/issues/3069).

## 1. Experimental question

For a fixed operation and target, which changes to the environment cause
a previously correct rule to fail? Can the conflict be predicted from
the operation model, and which of the offered fields resolve it?

We specified the operation laws, admissible contexts, inputs, available
measurements and target before collecting the effects. An initial batch
of 8,184 operations and a challenge batch of 20,364 operations give
28,548 recorded operations. Both batches include the original and expanded
conditions. A separate agent selected the challenge inputs within declared
ranges. The predictor had those inputs when generating the forecast.
No parameters were fit to the measured outcomes.

The archive retains the local plan, predictions, raw observations,
recording code and later checks. Its hashes bind content. They cannot
establish an independently witnessed acquisition order. This was a
local experiment without external preregistration. Repetitions count
as operations, with no assumption of independent sampling.

## 2. Three operations and their decision rules

| Challenge domain | Original conditions | Added conditions | Predicted errors on added conditions | Observed errors on added conditions | Errors after repair across both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pipe read | 8,109 | 2,703 | 12 | 12 | 0 |
| SQLite insert | 1,568 | 784 | 4 | 4 | 0 |
| Elapsed time advance | 1,440 | 5,760 | 168 | 168 | 0 |
| **Total** | **11,117** | **9,247** | **184** | **184** | **0** |

### Pipe read

Each trial used an anonymous pipe, one writer and one duplicate. After
writing and partially or fully consuming a payload, the observer measured
unread bytes and polled the reader before attempting a nonblocking
one-byte read. The target was an empty byte string indicating EOF.
A would-block result and a data byte both gave a negative answer.

Initially the two handles were either both open, only the original was
open, or both were closed. Zero unread bytes and a closed original writer
then implied EOF. Keeping only the duplicate open invalidated this rule
on an empty buffer. Four additional sizes and three repeats account for
the 12 errors. Retaining the pre-read hangup bit with the byte count
resolved all cases. Keeping the two writer flags with the count also
worked. A hangup can coexist with unread data.

### SQLite insert

Every ordered pair drawn from 28 challenge strings was tested in each
of three modes. The target was success of the second insert into a UNIQUE
text column. Each trial started with an empty table. The constraint
outcome and the resulting row count were recorded.

The earlier rule used both input strings and a flag for NOCASE. That
suffices for BINARY and the built-in ASCII folding of NOCASE. With
RTRIM, distinct strings can also compare equal after removing trailing
ASCII spaces. Four ordered pairs then produced unexpected rejections.
A second flag for RTRIM restored agreement.

| Ordered inputs | BINARY | NOCASE | RTRIM |
| --- | --- | --- | --- |
| `Harmat`, `harmat` | Accept | Reject | Accept |
| `zseb␠`, `zseb␠␠␠` | Accept | Accept | Reject |

Here ␠ denotes U+0020. These two witnesses distinguish every pair of
modes. A code depending only on the mode and reusable across all input
pairs therefore needs three symbols, or two fixed-length bits.

### Elapsed time advance

For each named window, the base reading consists of the zone, starting
local date and minute, and elapsed duration. The observer advanced on
the UTC timeline, converted both endpoints using the host C library,
and compared the difference of the wall timestamps with the elapsed
duration. The decoder knew the window's scheduled change. The earlier
rule selected the starting offset from the daylight-saving flag. It
used the earlier offset if both sides had the same flag.

The original window was Budapest's autumn rollback. The additions were
a 30-minute rollback on Lord Howe Island, a standard-time change in
Moscow, a forward jump in Budapest and a UTC control. Each window used
360 integer UTC start minutes from 180 minutes before the pivot through
179 minutes after it. Challenge durations were 11, 37, 61 and 108 minutes.

| Window | Shared base readings | Opposite answers | Same answers | Earlier rule errors |
| --- | ---: | ---: | ---: | ---: |
| Budapest, 25 October 2026 | 240 | 168 | 72 | 0 |
| Lord Howe, 5 April 2026 | 120 | 101 | 19 | 0 |
| Moscow, 26 October 2014 | 240 | 168 | 72 | 168 |
| Budapest, 29 March 2026 | 0 | 0 | 0 | 0 |
| UTC control | 0 | 0 | 0 | 0 |

For a rollback of $w$ minutes, the first occurrences of the repeated
wall minutes occupy the $w$ minutes immediately before the change.
Exactly $\min(w,d)$ of these starts cross the change on advancing by
$d$ minutes. Their second occurrences do not cross it. This count assumes
one transition, a complete minute grid and coverage of both occurrences.
The three rollback windows yield 437 conflicts and 163 agreements on
shared readings. The other windows have no shared readings across the
pivot, so they supply no evidence of agreement on an overlap.

In Moscow the local time 01:40 occurred twice with the same daylight-saving
flag. After 37 elapsed minutes the respective clocks read 01:17 and
02:17. Keeping the actual starting offset, UTC+04:00 or UTC+03:00,
resolved the difference with the given schedule.

## 3. What the common calculation identifies

For each domain and batch separately, let $M_{(r,q),c}$ indicate whether
reading $r$ and binary answer $q$ occur together in context $c$. Let $J$
exchange rows $(r,0)$ and $(r,1)$. The support matrix for the pilot uses
different rows and columns from the original six-row incidence model.

```math
K=M^{\mathsf T}JM
```

A positive diagonal entry means that even a fixed context admits
opposite answers. Each such reading contributes twice on the diagonal.
This occurs when the byte count, the second string or the elapsed
duration is hidden in the corresponding transition cases.

With a zero diagonal, join two contexts whenever their off-diagonal entry
is positive. If an encoder sees only the context and a decoder knows
the base reading, adjacent contexts must receive different symbols.
Conversely, contexts of a single color agree on every shared reading.
A proper coloring therefore suffices. The minimum alphabet is the
chromatic number of this graph.

| Declared contexts | Graph | Minimum symbols | Fixed bits |
| --- | --- | ---: | ---: |
| Four writer states | Three-leaf star | 2 | 1 |
| Three comparison modes | Triangle | 3 | 2 |
| Sides of a rollback, per window | One edge | 2 | 1 |

The alphabet bound concerns a reusable context message. It does not
price the acquisition of a sensor or apply to encoders that also see the
specific input. The checker separately enumerates subsets of the offered
fields and retains each sufficient subset with no sufficient proper subset.

### From ambiguous readings to decision loss

The challenge has **7,884** distinct base readings, counted separately
by domain and window. Of these, 1,884 occur across contexts. There are
1,438 agreements and **446 mixed readings**, of which 445 were absent
from the initial input batch. The empty-pipe reading recurs.

The [groupwise loss bound](PULSEMECH_RVE_DECISION_LOSS_v0.md) counts the
minority outcome in each group. On the recorded challenge multiplicities
a compulsory binary rule seeing only the base reading must make at least
**457 errors** (12 + 8 + 437). The earlier rules already used an
additional flag and made **184 errors** (12 + 4 + 168). The counts belong
to different information sets.

### Retrospective comparison with the two-sheet model

For the active states of [#3151](https://github.com/HKati/pulse-release-gates-0.1/pull/3151),
retain the first-sheet matrix, A, its availability and the exact A/B
overlap. Use the context bit indicating whether B is the high-degree
triple or its complement. The two diagonal entries of $K$ are zero.
Both off-diagonal entries are 3,960. The context bit resolves all
3,960 mixed readings among 18,260 readings of 167,600 active states.
This retrospective calculation is excluded from all pilot operation counts.

## 4. Replay and provenance

From the repository root with Python 3.11 or later run

```bash
python3 -I -S -B tools/check_rve_three_system_transfer_v0.py
python3 -I -S -B tests/test_check_rve_three_system_transfer_v0.py -v
```

The [inventory](../../preservation/rve_three_system_transfer_v0/SHA256SUMS)
binds the reference and the original 74,391-byte ZIP. Leave that ZIP
intact. The repository checker validates the archive digest before
decoding, verifies all three internal inventories and reads the recorded
members in memory. It reconstructs the complete ordered input grids and
effects, compares the full forecast and result, and emits the reference
only after byte equality. It never imports archived Python files, uses
live PIDs, opens a database or changes the host time zone.

The original pilot runner saved the observations and then stopped on a
tuple/list comparison after JSON decoding. The archive retains that
version of `test_transfer.py` and the later `verify.py` comparison.
The repository replay compares JSON representations with every field
retained. It requires no archived executable or host configuration
record to run. The archive includes a Hungarian account in its own
README and no separately attested host record.

- Original pilot SHA-256 `196b8e0fe72f64c2a36596161ac5039007da26d6363f332340d45faac51f09d4`
- Forecast inventory SHA-256 `d90e06a3f0dea5f4803f41fdb0ca0accf7402310b795e3f828393558d7fc211a`
- Repository verification SHA-256 `7dba1eea023037a346d0ab1c22f678c4cf8b63fe4fe38c74c88b1470c4526a55`

## 5. Interpretation

The pilot uses specified laws of operation to forecast the conflict
structure. The matrix alone cannot discover those laws. Three mechanisms
were exercised on one Linux host. The results describe these inputs
and windows. Production error rates, independent replication and scientific
priority remain open. For related work on characteristic graphs see
Charpenay, Le Treust and Roumy, *Side Information Design in Zero-Error
Coding for Computing*, Entropy 26(4), 338 (2024), DOI `10.3390/e26040338`.

This research changes no workflow, control, release policy or gate.
`authority_effect=none` and `metric_pass=null`.
