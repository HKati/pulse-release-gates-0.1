# When the last LRU request must alternate

**RVE research record v1** · 2026-12-29 · Supporting research · `authority_effect = none`

Which of two keys, A and B, was more recently used **before** the first
request? The order of the requests can erase the distinction, preserve it
in a hit bit, or leave it visible only to an observer who can use feedback.

| Initial order, oldest first | More recent | Hit bits for ACDX | Hit bits for CDXA |
|---|---|---|---|
| CDBA | A | 1110 | 1101 |
| CDAB | B | 1110 | 1100 |

Each column starts afresh. With A first, both starts produce a hit and
the same cache state. No continuation can recover the distinction. With
CDXA the final states also coincide, but the last hit bit identifies the
answer for all 24 starts. A hit is 1 and a miss is 0.

## Exact scope and shortest fixed sequences

Assume a full, fully associative cache with exact least recently used
(LRU) replacement, capacity `k ≥ 2`, a known set of distinct resident
keys and every initial ordering possible. X and Y are the only two
additional keys. Each experiment runs without a reset, expiry or
unobserved requests. Let `q = 1` when A was more recent than B.

A fixed sequence guarantees recovery from the full hit trace exactly
when it requests a first target (A or B) and the set of distinct keys
requested before that target consists of all other original keys and
exactly one new key. Those requests occupy `k − 1` slots. The more
recent target survives in the remaining slot.

A premature first target can merge two starts with the targets in the
two newest positions, interchanged. Two distinct new keys can evict
both targets when they occupy the two oldest positions. Without a target
request, swapping the targets is invisible. The newest-pair example also
gives the worst-case lower bound of `k` requests under feedback.

| Observation | Shortest length | Number of successful fixed sequences of that length |
|---|---:|---:|
| Full hit trace | k | 4 × (k − 1)! |
| Final hit count | k | 4 × (k − 2)! |

For the count alone, the new key must come immediately before the final
target. The fraction of shortest successful sequences retained is
`1/(k − 1)`. The distinction between fixed sequences and feedback
policies matters for this count.

## Why the choice alternates

Fix a shortest full-trace prefix with one new key and all original keys
except A and B, each requested once. The controller sees the prefix hit
trace. The decoder knows the policy and sees only the final hit total.
Code the last request as `d = 0` for A and `d = 1` for B. If the prefix
has `h` hits, the total is `t = h + (q XOR d)`.

If `r` original keys follow the new key in the prefix, the reachable
counts run from `k − 2 − r` to `k − 2`. Any subset of those r keys can
miss. Place the designated misses first in the initial order, oldest
first, in request order, then the two targets in either order, then the
remaining keys. Thus both values of q occur with every prefix trace.

For a fixed h, different choices would give opposite q values at the same
total h. Thus every successful policy depends only on h. For adjacent
counts h and h+1, the common total h+1 requires the policies to choose
opposite targets. More distant counts have disjoint possible totals.
These conditions are necessary and sufficient. There are exactly two
policies on reachable observations when each can have its own decoder.
For a single reachable count either fixed target works.

## Correspondence with the Extraparadoxon path class

Consider the [six-state component and excursion theorem](../PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md).
An excursion starts and ends at a boundary and visits no boundary in
between. Each interior C step switches the available exit letter. For
any two reachable counts h and h′, the pairs of choices across all
successful policies are exactly the possible opening and closing pairs
of an excursion with `|h′ − h|` C steps. Even distance gives AA or BB.
Odd distance gives AB or BA.

For adjacent counts L and R, connect each count to its two choices by
A and B edges. Connect choices across counts by a C edge when a common
decoder exists. The shared total permits just L_A with R_B and L_B
with R_A. In cycle order, the original vertices v0 through v5 map to
`L, L_A, R_B, R, R_A, L_B`. This bijection preserves all edge labels.

C denotes compatibility in this graph. The choices at different counts
refer to possible outcomes of distinct runs with the same prefix. The
graph describes decision constraints, not physical cache transitions.
If the decoder also sees h, fixed A gives `q = t − h`. All four cross
edges become possible and alternation is no longer required.

## Recorded checks and chronology

The [research bundle](../../preservation/rve_lru_v1/PULSEMECH_RVE_LRU_EXTRAPARADOX_v1_RESEARCH.zip)
contains three unchanged archives with Hungarian notes, programs and data.

1. **Initial study.** The internal prediction and acquisition program
   digests were saved before measurement. CPython and Node.js agreed on
   2,048,726 initial-order and sequence pairs per implementation across
   capacities 2–5. Of 18,244 length-k sequences, 132 worked with the
   trace and 40 with the count. At capacity 6 only 16 fixed sequences
   were sampled. A separate feedback run at capacities 2–6 made 178,876
   correct decisions in 178,876 trials. The four-slot final-state study
   followed the main measurement.
2. **Literature comparison and feedback classification.** The initial
   prediction specified one successful policy. The later analysis tested
   3,440 history-based policies over 66 prefixes at capacities 2–5, with
   exactly two successes per prefix. These 132 policies count different
   objects from the 132 fixed sequences above.
3. **Path correspondence.** The subsequent check rebuilt the original
   six states and matched all 86 adjacent pairs. It compared 290 pairs
   including 152 equal-count cases. With h visible to the decoder, all
   86 adjacent cases gained two compatibility edges.

Both later analyses reuse the original observations. The stored checks
reproduce finite computations. The general claims use the proofs in the
notes. The internal chronology and bounded literature review establish
neither independent replication nor priority. Q5, B2 and release authority
remain unchanged.

## Offline replay

From the repository root, use Python 3.11+ and a shell with `sha256sum`.
Verify the [archive digest](../../preservation/rve_lru_v1/SHA256SUMS)
before extracting the bundle into a fresh directory.

```sh
set -eu
cd preservation/rve_lru_v1
sha256sum -c SHA256SUMS
work=$(mktemp -d)
python3 -I -S -B -m zipfile -e PULSEMECH_RVE_LRU_EXTRAPARADOX_v1_RESEARCH.zip "$work"
python3 -I -S -B "$work/verify_all.py"
```

The runner checks all three archive digests and verifies that the later
analyses contain the same original measurement bytes. It runs each
checker in a separate temporary directory. Replay uses the Python
standard library and no network. The first archive also contains a
standalone four-slot demonstration, `LRU_proba.html`.
