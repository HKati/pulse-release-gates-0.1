# Extraparadoxon: Relational Participation with an Unknown Operation Count

**Date:** 14 December 2026  
**Version:** v0  
**Status:** non-normative mathematical continuation in the unchanged named two-sheet model.

```text
document_role: supporting_research_followup
language: en
model_scope: original_named_two_sheet_finite_relation_model
intervening_operation_count: not_supplied
physical_time_correspondence: open
authority_effect: none
```

## 1. Question and Result

The [forward-relations note][forward] classified endpoints and their joint pairing for a specified number of operations. This continuation asks what can be inferred when that number is not supplied.

**Main result.** For two distinct named columns, their number of shared partners changes from g to 3-g exactly when the combined number of executions of their two operations is odd. It stays g when that count is even. Two scalar overlap observations therefore determine a participation relation without a supplied operation count, count parity, or reconstruction of the complete endpoint states.

In the six-state example, the C-D overlap changes from 1 to 2 while D can never execute. This forces an odd number of C executions. C is unavailable at both endpoints, so its occurrence must be internal. The new result is the general overlap theorem and this more localized sufficient observation certificate; the internal-C conclusion itself was already established in the [research checkpoint][checkpoint].

In the ten-state component, complete endpoints leave each individual count parity undetermined but fix all relative parities. No individual label is forced, yet specified pairs cannot both be absent. Exact participation families for every endpoint pair are given below.

### Information conditions

The local relation update is derived forward from the mechanism. Applying it to supplied endpoint observations is then an inference about all compatible histories. This does not predict the realized endpoint from the initial state alone and does not contradict the earlier bound on a choice-independent unary state readout.

An inference about an actual run requires the observations to bound an execution of the original mechanism with the selected column identities preserved. Compatible static values alone do not prove occurrence or reachability. No clock, internal memory coordinate, probability distribution, selection policy, or restriction on reversals is introduced. Access to both endpoint observations, or to an initial reference, is an explicit observation condition.

## 2. Original Model and Notation

The first sheet is \(F=\{1,2,3,4,5,6\}\). The second sheet has fixed labels \(L=\{A,B,C,D,E\}\); each partner set \(M_j\) has size three. Operation \(T_h\) retains column h and complements every other column in F. It is admissible exactly when the four changing columns cover every first-sheet element twice. Its inverse is admissible.

The existing readouts are

$$
H=MM^{\mathsf T},\qquad G=M^{\mathsf T}M,
\qquad g_{ij}=G_{ij}=|M_i\cap M_j|.
$$

The established scores are \(S_h=\sum_{j<k,\ j,k\ne h}G_{jk}\). They and the availability sets satisfy

$$
P(M)=\{j:S_j=6\},\quad Q(M)=\{j:S_j=9\},
\quad S'_h=6,\quad S'_j=15-S_j\ (j\ne h),
$$

$$
P(T_hM)=Q(M)\cup\{h\}.
$$

In an active component, \(\mathcal L=P\cup Q\) is the invariant set of labels that can execute somewhere in that component. A state is active when P is nonempty.

Since P and Q are disjoint and the executed h belongs to P, the update also gives \(P(M)\cap P(T_hM)=\{h\}\) and \(P(M)\cup P(T_hM)=\mathcal L\).

For a finite history, \(N_j\) means the number of executions of **\(T_j\), the operation whose retained label is j**. It does not count how many times column j was complemented. Put \(p_j=N_j\bmod2\) and \(U=\{j:N_j>0\}\). These quantities describe a history in the proof; they are not added model variables.

## 3. The Unknown-Count Pair-Overlap Theorem

Fix distinct labels i and j. Their overlap belongs to \(\{0,1,2,3\}\).

If the executed label h is i or j, exactly one of the two partner sets is complemented:

$$
|M_i\cap(F\setminus M_j)|=3-g_{ij}.
$$

If h is neither i nor j, both sets are complemented:

$$
|(F\setminus M_i)\cap(F\setminus M_j)|
=6-|M_i\cup M_j|=6-(6-g_{ij})=g_{ij}.
$$

Thus every admissible step obeys

$$
\boxed{g_{ij}(T_hM)=
\begin{cases}
3-g_{ij}(M),&h\in\{i,j\},\\
g_{ij}(M),&h\notin\{i,j\}.
\end{cases}}
$$

Repeated application gives, for **every finite admissible connecting history**,

$$
\boxed{g_{ij}(M_1)=
\begin{cases}
g_{ij}(M_0),&N_i+N_j\text{ is even},\\
3-g_{ij}(M_0),&N_i+N_j\text{ is odd}.
\end{cases}}
$$

An integer g cannot equal 3-g, so the two outcomes are distinguishable. The exchanges are \(0\leftrightarrow3\) and \(1\leftrightarrow2\). The implications are therefore equivalences under the stated run conditions. A second overlap outside these two possibilities is incompatible with a connecting history under the rule and preserved pair identities.

The theorem applies to any pair, including inactive labels. The scalar counts do not require transporting individual first-sheet names between the observations: overlap size is invariant under row renaming. The actual run must still use the same six-element complement universe and persistent identities for i and j.

An odd combined count forces at least one of the two operations to occur. An even count may be zero or a positive even number; unchanged overlap does not establish nonparticipation.

## 4. A Local Certificate for the Necessary Internal C

Use the established six-state endpoints:

$$
M_0=(123,123,456,124,356),\qquad
M_1=(123,123,456,356,124).
$$

The notation 123 abbreviates \(\{1,2,3\}\). The observed relation is

$$
g_{CD}(M_0)=|456\cap124|=1,
\qquad g_{CD}(M_1)=|456\cap356|=2.
$$

The inference has three layers:

1. The overlap change implies \(N_C+N_D\) is odd.
2. D has initial score 7. While its score lies in \(\{7,8\}\), D is inadmissible; every other executable operation exchanges 7 and 8. Induction therefore gives \(N_D=0\), so \(N_C\) is odd and positive.
3. C is unavailable at both endpoints. It cannot be first, and it cannot be last because an executed label remains admissible immediately afterward. Every connecting history has an internal C occurrence and at least three operations.

One witness is A,C,B:

| Stage | Admissible labels | C-D overlap |
|---|---|---:|
| Initial | AB | 1 |
| After A | AC | 1 |
| After C | BC | 2 |
| After B | AB | 2 |

The conclusion is not limited to this witness. It covers every compatible finite history.

**Sufficient observations.** Besides a run bound to the mechanism, it suffices to retain the selected C,D identities, a valid certificate that D never executes (for example its initial score in \(\{7,8\}\)), C's unavailability at both endpoints, and the complementary C-D overlap change. The two overlap numbers alone establish only the combined C/D parity. No minimality claim is made.

**Counterexample to reading equality as absence.** A,C,C,A is admissible and restores the entire initial matrix. Its C-D overlap follows

$$
1\to1\to2\to1\to1,
$$

while C executes twice. The observable retains a parity distinction, not a complete record of past occurrences.

## 5. Endpoint Representations and Relative Parity

### 5.1. Complete named endpoints

Let \(\delta_j=0\) if the final column j equals its initial value, and \(\delta_j=1\) if it is its complement. For endpoints of an admissible history, these are the only possibilities. A column is complemented \(n-N_j\) times, where n is the total operation count. Hence

$$
\delta_j\equiv n-N_j\pmod2,
\qquad
\boxed{p_i\oplus p_j=\delta_i\oplus\delta_j.}
$$

Here \(\oplus\) is addition modulo two: zero means equal parity; one means different parity. Eliminating the unknown common count leaves the two algebraic candidates

$$
p=\delta\quad\text{or}\quad p=\delta\oplus11111.
$$

Admissibility must still determine which candidates are realizable. Commuting algebraic transformations do not justify freely reordering an admissible word.

### 5.2. Named scores are sufficient for the complement bits

Repeated score updates give

$$
S_j(M_1)=
\begin{cases}
S_j(M_0),&\delta_j=0,\\
15-S_j(M_0),&\delta_j=1.
\end{cases}
$$

The values differ for integer scores. Two full named score vectors therefore determine every \(\delta_j\), conditional on a compatible connecting history. This does not require \(M\mapsto S\) to be globally injective and does not prove reachability for arbitrary supplied score vectors.

### 5.3. Availability readouts suffice for relative parity of active labels

For j independently known to belong to \(\mathcal L\), put \(b_j(M)=1\) if j is admissible and 0 otherwise. Its value toggles under every other label's execution and stays unchanged under its own permitted execution. Let

$$
e_j=b_j(M_0)\oplus b_j(M_1).
$$

Then

$$
e_j=(n\bmod2)\oplus p_j,
\qquad
\boxed{p_i\oplus p_j=e_i\oplus e_j\quad(i,j\in\mathcal L).}
$$

The state readout \(b_i\oplus b_j\) changes exactly when i or j executes, giving a direct proof without introducing n.

The active set must come from the established component, or the statement must concern labels already known active. For an unknown separation, \(P(M_0)\cup P(M_1)\) need not equal \(\mathcal L\); that union identity was valid for consecutive states.

In both examined components, availability-only endpoints admit exactly the two complementary odd-count sets

$$
E=P(M_0)\triangle P(M_1),\qquad \mathcal L\setminus E.
$$

Complete endpoints remove one branch in the six-state component, but not in the ten-state component. The unresolved common bit describes parity-vector ambiguity, not the much larger ambiguity in complete counts, order, and length.

## 6. Exact All-Finite Participation Families

A possible participation set is realized by at least one connecting history; it is minimal when no proper subset is realized. An unavoidable group is a set of labels that every connecting history intersects; it is minimal when none of its proper subsets has that property. These are different quantifiers.

### 6.1. Six-state component with complete endpoints

D and E never execute, so their endpoint complement phase fixes the common bit:

$$
\boxed{p_j=\delta_j\oplus\delta_D.}
$$

Every complete endpoint pair determines a unique odd-count set O. From the specified start:

| Witness | Complete endpoint | Unique odd-count set |
|---|---|---|
| Empty | \((123,123,456,124,356)\) | Empty |
| A | \((123,456,123,356,124)\) | A |
| AC | \((456,123,123,124,356)\) | AC |
| ACB | \((123,123,456,356,124)\) | ABC |
| BC | \((123,456,123,124,356)\) | BC |
| B | \((456,123,123,356,124)\) | B |

For distinct complete endpoints, the exact possible participation sets are

$$
\boxed{O\subseteq U\subseteq\{A,B,C\}.}
$$

Precisely the labels in O are individually unavoidable. Across the 36 ordered endpoint pairs, shortest distances 0,1,2,3 occur 6,12,12,6 times. For distinct endpoints the unique minimal participation set has that distance as its size.

Availability-only observations can lose this distinction. A and BC both take availability AB to AC, but reach different complete matrices and have odd-count sets A and BC. The availability certificate still determines the relative parity of the active labels.

### 6.2. Ten-state component: complete endpoints still leave two branches

The starting state is \((123,123,123,456,456)\). Each state is uniquely represented by its admissible triple P: columns in P equal 123 and the others equal 456. For any two endpoints put \(E=P_0\triangle P_1\). The exact odd-count possibilities are

$$
\boxed{O=E\quad\text{or}\quad O=L\setminus E.}
$$

Both are realized. Representative cases are:

| Availability endpoints | Two odd-count sets | Admissible witnesses |
|---|---|---|
| ABC to ABC | Empty; ABCDE | Empty or AA; ADBEC |
| ABC to ADE | A; BCDE | A; CEBD |
| ABC to ABD | CD; ABE | CD; AEB |

Consistently permuting the labels in the entire initial configuration and word covers the other cases; no identifiers are changed within one compared execution. The five-cycle ADBEC returns to the complete initial state and executes every label once. An appropriate such cycle at an endpoint switches every count parity while preserving that endpoint. The equations exclude a third possibility.

For distinct endpoints, the exact possible participation sets satisfy

$$
\boxed{E\subseteq U\quad\text{or}\quad L\setminus E\subseteq U.}
$$

This occurrence alternative is inclusive: a history using every label satisfies both parts. The parity-vector alternatives are exclusive.

| Endpoint type | Ordered pairs | Sizes of the two minimal participation sets | Number of possible participation sets |
|---|---:|---|---:|
| \(|P_0\cap P_1|=1\) | 30 | 1 and 4 | 17 |
| \(|P_0\cap P_1|=2\) | 60 | 2 and 3 | 11 |

No individual label is forced for any distinct endpoint pair: each label is absent from one of the two minimal sets.

### 6.3. Unavoidable groups when no individual label is unavoidable

The participation condition is equivalent to

$$
\boxed{\forall i\in E,\ \forall j\in L\setminus E:
\quad i\in U\ \text{or}\ j\in U.}
$$

Each pair crossing this endpoint-determined division contains an executed label. Its combined count is in fact odd. Two labels can both be omitted exactly when they belong to the same group, for the distinct endpoints considered here.

For ABC to ADE,

$$
p_B=p_C=p_D=p_E,\qquad p_A=1\oplus p_B.
$$

The four minimal unavoidable groups are \(\{A,B\},\{A,C\},\{A,D\},\{A,E\}\). Equivalently, A occurred, or all of B,C,D,E occurred. If A is absent, each of the other counts is odd. The witnesses A and CEBD show why no one label alone is necessary.

For ABC to ABD the groups are CD and ABE: either both C,D occurred, or all A,B,E occurred. The six minimal unavoidable pairs take one label from each group. There are \(30\cdot4+60\cdot6=480\) endpoint-and-minimal-group incidences across all distinct ten-state pairs.

### 6.4. Proof that the support families are exact

Necessity follows because every odd-count label occurs. For sufficiency, each minimal nonempty odd-count set has an admissible witness using each member once. At the first edge x to y of that witness, the established identity gives

$$
P(x)\cup P(y)=\mathcal L.
$$

Every desired extra label j is admissible at x or y. Insert the reversal j,j there: it restores the state, preserves every count parity, and adds j to the participation set. Repeating this construction realizes every asserted superset under the original rule.

For example, A and BBA have the same complete endpoint and parity vector, but B occurs zero times in the first history and twice in the second. Even count and absence are different.

### 6.5. Identical endpoints and zero operations

The default unknown-count question includes the empty history. Equal endpoints then force no label occurrence.

If a positive return is independently known, its exact possible participation sets in either component are

$$
U\subseteq\mathcal L,\qquad U\cap P(M_0)\ne\varnothing.
$$

The first executed label must be initially admissible. Conversely, h,h returns for any initially admissible h, and the insertion construction supplies every additional desired label. The minimal positive-return sets are the initially admissible singletons. The unique minimal unavoidable group is the entire initial admissible set, of size two in the six-state component and three in the ten-state component.

All active counts are even in a full six-state return. In a ten-state return they are either all even or all odd; the latter case uses every label.

## 7. Observation Sufficiency and Research Scope

| Observations, together with the original-run conditions | Sufficient conclusion |
|---|---|
| One named overlap at both endpoints | Parity of \(N_i+N_j\), for any pair |
| That overlap change and a certificate that j never executes | Parity of \(N_i\) |
| Previous row, odd count, and i unavailable at both boundaries | A necessary internal i occurrence |
| Endpoint P sets with active labels independently known | All relative count parities among those labels |
| Full named score vectors | Every complement bit \(\delta_j\) and all relative count parities |
| Complete named matrices | The complement bits directly, plus further complete-state questions |

These are sufficient conditions, not claims of globally minimal observations. Sufficiency is tied to the question; it need not imply reconstruction of the whole matrix or phenomenon.

The update of \(g_{ij}\) depends on whether the selected label is i or j. It therefore is not the choice-independent unary update bounded in the forward note. The present conclusion is uniform over all compatible histories after endpoint observations are supplied.

The parity relation is unchanged when a complete history is reversed. It gives no duration, rate, or chronological orientation. It supplies a specific operational consequence for investigating time as consequence. Identification with physical time or operational dimension opening requires the separate justification and Workshop conditions preserved in the checkpoint. No spatial interpretation of the research direction has been introduced.

## 8. Complete Verification Basis

The checker builds both components using direct row-coverage admissibility. For every initial state, it exhausts the finite product

$$
(\text{current named state},\ \text{odd-count mask},\ \text{used-label mask}).
$$

An edge toggles the chosen label's parity bit and sets its occurrence bit. Histories reaching the same product node have identical future updates for these questions. Queue exhaustion therefore covers all finite admissible histories; it is not a search truncated at a chosen history length. The annotations are proof devices, not added physical state.

| Check | Coverage |
|---|---:|
| Original components | 6 states/12 directed edges; 10 states/30 directed edges |
| Ordered complete endpoint pairs | 36 + 100 = 136 |
| Local overlap updates | 420 edge-and-column-pair cases |
| Endpoint overlap questions | 1,360 endpoint-and-column-pair cases |
| Those questions against every reachable parity vector | 2,360 cases |
| Local availability-pair update | 336 edge-and-active-pair cases |
| Availability-based endpoint questions | 1,108 questions, 2,108 parity cases |
| Joint product nodes per six-state origin | 20 |
| Joint product nodes per ten-state origin | 156 |
| Joint product nodes across all origins | 120 + 1,560 = 1,680 |

Projecting these products gives six and twenty state/parity nodes per origin in the two components, and twenty and 146 state/participation nodes respectively. The checker verifies the exact parity/support families, minimal participation sets, minimal unavoidable groups, score complement bits, availability-only fibers, positive returns, and explicit witnesses and counterexamples.

The finite verification covers the two specified complete components. The overlap update and its all-finite consequence are also proved directly for the original six-row, three-partner-per-column rule. The earlier full-domain enumeration was not rerun here.

## Appendix A. Complete Checker and Reproduction

The checker uses Python's standard library. The recorded execution environment was CPython 3.12.16. Save the Python block as `unknown_gap_participation_check.py` and the JSON block in Appendix B as `unknown_gap_participation_results.json`. Both use UTF-8, LF line endings, and a final newline.

```bash
python3 unknown_gap_participation_check.py > actual_results.json
```

The result must match the preserved JSON byte for byte.

| File | Bytes | SHA-256 |
|---|---:|---|
| `unknown_gap_participation_check.py` | 15923 | `afb4aa0b63034e08805b359e17c80f300d45d79a629f7acad3f63493e013e8e8` |
| `unknown_gap_participation_results.json` | 15932 | `fb5299db888b5b0dc9dbb98ec97b94efded50143dc914c98d54b1fafc20a6fd7` |

[checkpoint]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[forward]: PULSEMECH_EXTRAPARADOX_FORWARD_RELATIONAL_CONSEQUENCES_v0.md

```python
#!/usr/bin/env python3
"""All-finite unknown-gap participation in the unchanged two-sheet model.

Every operation is admitted by direct row coverage. Finite product reachability
tracks proof annotations only, not additional physical model state. There is no
path-length cutoff and no probabilistic or fair-choice assumption.
"""

from collections import Counter, deque
from itertools import combinations
import json

LABELS = "ABCDE"
ALL_LABELS = 31
ALL_ROWS = 63


def column(digits):
    return sum(1 << (int(c) - 1) for c in digits)


def parse(text):
    return tuple(column(t) for t in text.split())


def show_state(m):
    return ["".join(str(i + 1) for i in range(6) if c & (1 << i)) for c in m]


def show_mask(mask):
    return "".join(LABELS[j] for j in range(5) if mask & (1 << j))


def admissible(m, h):
    return all(sum((m[j] >> i) & 1 for j in range(5) if j != h) == 2
               for i in range(6))


def step(m, h):
    return tuple(c if j == h else ALL_ROWS ^ c for j, c in enumerate(m))


def score(m):
    return tuple(sum((m[j] & m[k]).bit_count()
                     for j, k in combinations(range(5), 2) if h not in (j, k))
                 for h in range(5))


def overlap(m, i, j):
    return (m[i] & m[j]).bit_count()


def component(seed):
    queue, seen, graph = deque([seed]), {seed}, {}
    while queue:
        m = queue.popleft()
        graph[m] = {}
        for h in range(5):
            if admissible(m, h):
                target = step(m, h)
                graph[m][h] = target
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
    return graph


def availability(graph, m):
    return sum(1 << h for h in graph[m])


def subsets(mask):
    return [s for s in range(32) if s & ~mask == 0]


def minimal_masks(masks):
    masks = set(masks)
    return sorted(s for s in masks if not any(t != s and t & s == t for t in masks))


def required_groups(used_sets, active):
    return minimal_masks(h for h in subsets(active) if h and all(h & u for u in used_sets))


def product_from(graph, start):
    """Exhaust (state, odd-execution mask, used-label mask); retain shortest witnesses."""
    initial = (start, 0, 0)
    witness = {initial: ""}
    queue = deque([initial])
    while queue:
        m, odd, used = queue.popleft()
        for h, target in graph[m].items():
            bit = 1 << h
            nxt = (target, odd ^ bit, used | bit)
            if nxt not in witness:
                witness[nxt] = witness[(m, odd, used)] + LABELS[h]
                queue.append(nxt)
    return witness


def endpoint_flip(initial, final):
    result = 0
    for j in range(5):
        assert final[j] in (initial[j], ALL_ROWS ^ initial[j])
        if final[j] != initial[j]:
            result |= 1 << j
    return result


def score_flip(initial, final):
    before, after = score(initial), score(final)
    result = 0
    for j in range(5):
        assert before[j] != 15 - before[j]
        assert after[j] in (before[j], 15 - before[j])
        if after[j] != before[j]:
            result |= 1 << j
    return result


def walk(graph, initial, word):
    state, odd, used = initial, 0, 0
    trace = [show_mask(availability(graph, state))]
    for label in word:
        h = LABELS.index(label)
        assert h in graph[state]
        state = graph[state][h]
        odd ^= 1 << h
        used |= 1 << h
        trace.append(show_mask(availability(graph, state)))
    return {"word": word, "endpoint": show_state(state), "scores": score(state),
            "odd_count_labels": show_mask(odd), "used_labels": show_mask(used),
            "availability_trace": trace}


def analyze(name, seed, expected_vertices, expected_edges):
    graph = component(seed)
    states = sorted(graph)
    active = 0
    for m in states:
        active |= availability(graph, m)
    assert len(states) == expected_vertices
    assert sum(map(len, graph.values())) == expected_edges
    active_pairs = list(combinations([j for j in range(5) if active & (1 << j)], 2))
    local_checks = overlap_local_checks = 0
    for m in states:
        p = availability(graph, m)
        assert p == sum(1 << j for j, s in enumerate(score(m)) if s == 6)
        assert active == sum(1 << j for j, s in enumerate(score(m)) if s in (6, 9))
        for h, target in graph[m].items():
            p1 = availability(graph, target)
            assert graph[target][h] == m
            assert (p & p1) == 1 << h
            assert (p | p1) == active
            for i, j in combinations(range(5), 2):
                g0, g1 = overlap(m, i, j), overlap(target, i, j)
                assert g1 == (3 - g0 if h in (i, j) else g0)
                overlap_local_checks += 1
            for i, j in active_pairs:
                pair = (1 << i) | (1 << j)
                assert ((p ^ p1) & pair).bit_count() % 2 == int(h in (i, j))
                local_checks += 1
    group_counts = Counter()
    product_counts, parity_product_counts, support_product_counts = [], [], []
    endpoint_pair_questions = parity_cases = p_fibers = 0
    overlap_endpoint_questions = overlap_parity_cases = 0
    representative = {}
    for initial in states:
        p0 = availability(graph, initial)
        product = product_from(graph, initial)
        product_counts.append(len(product))
        parity_product_counts.append(len({(m, p) for m, p, u in product}))
        support_product_counts.append(len({(m, u) for m, p, u in product}))
        by_endpoint = {m: set() for m in states}
        for m, p, u in product:
            by_endpoint[m].add((p, u))
        for final in states:
            delta = endpoint_flip(initial, final)
            assert delta == score_flip(initial, final)
            assert delta.bit_count() % 2 == 0
            actual = by_endpoint[final]
            p1 = availability(graph, final)
            e = p0 ^ p1
            assert e == delta & active
            if initial == final:
                expected = {(0, u) for u in subsets(active) if u == 0 or u & p0}
                if name == "ten":
                    expected.add((active, active))
            elif name == "six":
                assert ((delta >> 3) & 1) == ((delta >> 4) & 1)
                odd = delta ^ (ALL_LABELS if delta & (1 << 3) else 0)
                assert odd and odd & ~active == 0
                expected = {(odd, u) for u in subsets(active) if u & odd == odd}
            else:
                branches = (delta, ALL_LABELS ^ delta)
                expected = {(p, u) for p in branches for u in subsets(active) if u & p == p}
            assert actual == expected
            odds = {p for p, u in actual}
            used_sets = {u for p, u in actual}
            for i, j in combinations(range(5), 2):
                pair = (1 << i) | (1 << j)
                g0, g1 = overlap(initial, i, j), overlap(final, i, j)
                assert g0 != 3 - g0
                overlap_endpoint_questions += 1
                for odd in odds:
                    combined_parity = (odd & pair).bit_count() % 2
                    assert g1 == (3 - g0 if combined_parity else g0)
                    overlap_parity_cases += 1
            minimum_used = minimal_masks(used_sets)
            mandatory = required_groups(used_sets, active)
            if initial != final and name == "ten":
                assert minimum_used == sorted([delta, active ^ delta])
                expected_groups = sorted((1 << i) | (1 << j)
                    for i in range(5) if delta & (1 << i)
                    for j in range(5) if (active ^ delta) & (1 << j))
                assert mandatory == expected_groups
            elif initial != final:
                only = next(iter(odds))
                assert minimum_used == [only]
                assert mandatory == [1 << j for j in range(5) if only & (1 << j)]
            else:
                assert minimum_used == [0] and mandatory == []
                positive_used = used_sets - {0}
                assert minimal_masks(positive_used) == [1 << j for j in range(5) if p0 & (1 << j)]
                assert required_groups(positive_used, active) == [p0]
            for i, j in active_pairs:
                pair = (1 << i) | (1 << j)
                endpoint_pair_questions += 1
                for odd in odds:
                    assert (odd & pair).bit_count() % 2 == (e & pair).bit_count() % 2
                    parity_cases += 1
            shortest = min(len(word) for (m, p, u), word in product.items() if m == final)
            key = (shortest, len(odds), len(used_sets), len(actual),
                   tuple(sorted(s.bit_count() for s in minimum_used)),
                   tuple(sorted(s.bit_count() for s in mandatory)))
            group_counts[key] += 1
            if initial == seed and shortest not in representative:
                representative[shortest] = {
                    "target": show_state(final), "target_scores": score(final),
                    "endpoint_available_set": show_mask(p1), "column_flip_labels": show_mask(delta),
                    "odd_count_sets": [show_mask(p) for p in sorted(odds)],
                    "minimal_used_sets": [show_mask(u) for u in minimum_used],
                    "minimal_unavoidable_groups": [show_mask(h) for h in mandatory],
                    "witnesses_by_odd_set": {show_mask(p): min(
                        (word for (m, q, u), word in product.items() if m == final and q == p),
                        key=lambda w: (len(w), w)) for p in sorted(odds)},
                }
        for p1 in sorted({availability(graph, m) for m in states}):
            actual_odds = {p for m, p, u in product if availability(graph, m) == p1}
            e = p0 ^ p1
            assert actual_odds == {e, active ^ e}
            p_fibers += 1
    expected_product = 20 if name == "six" else 156
    expected_parity = 6 if name == "six" else 20
    expected_support = 20 if name == "six" else 146
    assert set(product_counts) == {expected_product}
    assert set(parity_product_counts) == {expected_parity}
    assert set(support_product_counts) == {expected_support}
    groups = []
    for key, count in sorted(group_counts.items()):
        d, pn, un, jun, mins, req = key
        groups.append({"shortest_length": d, "ordered_endpoint_pair_count": count,
                       "possible_odd_count_sets": pn, "possible_used_sets": un,
                       "possible_joint_parity_and_used_pairs": jun,
                       "minimal_used_set_sizes": mins, "minimal_unavoidable_group_sizes": req})
    return {"initial_state": show_state(seed), "active_labels": show_mask(active),
            "vertex_count": len(states), "directed_edge_count": expected_edges,
            "source_count": len(states), "endpoint_pair_count": len(states) ** 2,
            "reachable_joint_product_nodes_per_source": product_counts,
            "reachable_parity_product_nodes_per_source": parity_product_counts,
            "reachable_support_product_nodes_per_source": support_product_counts,
            "total_joint_product_nodes": sum(product_counts),
            "local_pair_transition_checks": local_checks,
            "local_overlap_transition_checks": overlap_local_checks,
            "endpoint_active_pair_questions": endpoint_pair_questions,
            "endpoint_pair_parity_cases": parity_cases,
            "endpoint_overlap_pair_questions": overlap_endpoint_questions,
            "endpoint_overlap_parity_cases": overlap_parity_cases,
            "availability_only_endpoint_fibers_checked": p_fibers,
            "endpoint_classes": groups,
            "representatives_by_shortest_length": representative}, graph


def main():
    six_seed = parse("123 123 456 124 356")
    ten_seed = parse("123 123 123 456 456")
    six, six_graph = analyze("six", six_seed, 6, 12)
    ten, ten_graph = analyze("ten", ten_seed, 10, 30)
    ten_words = {w: walk(ten_graph, ten_seed, w) for w in ("", "A", "CEBD", "CD", "AEB", "AA", "ADBEC", "BBA")}
    six_words = {w: walk(six_graph, six_seed, w) for w in ("", "A", "BC", "ACB", "AA", "BBA", "ACCA")}
    assert ten_words["A"]["endpoint"] == ten_words["CEBD"]["endpoint"]
    assert ten_words["CD"]["endpoint"] == ten_words["AEB"]["endpoint"]
    assert ten_words["AA"]["endpoint"] == ten_words["ADBEC"]["endpoint"] == show_state(ten_seed)
    for examples in (six_words, ten_words):
        assert examples["A"]["endpoint"] == examples["BBA"]["endpoint"]
        assert examples["A"]["odd_count_labels"] == examples["BBA"]["odd_count_labels"]
        assert examples["A"]["used_labels"] != examples["BBA"]["used_labels"]
    assert six_words["A"]["availability_trace"][-1] == six_words["BC"]["availability_trace"][-1]
    assert six_words["A"]["endpoint"] != six_words["BC"]["endpoint"]
    opposite = parse("123 123 456 356 124")
    assert six_words["ACB"]["endpoint"] == show_state(opposite)
    assert overlap(six_seed, 2, 3) == 1 and overlap(opposite, 2, 3) == 2
    assert all(3 not in six_graph[m] for m in six_graph)
    assert 2 not in six_graph[six_seed] and 2 not in six_graph[opposite]
    assert six_words["ACCA"]["endpoint"] == show_state(six_seed)
    result = {"model": "original_named_two_sheet_complement_rule",
              "scope": {"operation_gap_supplied": False, "zero_length_included": True,
                        "positive_returns_checked_separately": True,
                        "immediate_reversal_allowed": True, "choice_policy_added": False,
                        "proof_annotations_added_to_physical_state": False,
                        "operation_count_identified_with_time": False},
              "six_state_component": six, "ten_state_component": ten,
              "explicit_ten_state_histories": ten_words,
              "explicit_six_state_histories": six_words,
              "single_overlap_certificate": {"observed_pair": "CD",
                  "initial_overlap": 1, "final_overlap": 2,
                  "D_never_admissible_in_component": True,
                  "C_inadmissible_at_both_named_endpoints": True,
                  "necessary_C_count_parity": "odd",
                  "unchanged_overlap_counterexample_with_two_C_occurrences": "ACCA"},
              "checks": {"all_finite_product_searches_exhausted": True,
                         "finite_path_length_cutoff_used": False,
                         "joint_formulas_exact_on_all_endpoint_pairs": True,
                         "full_score_flip_bits_equal_full_matrix_flip_bits": True,
                         "availability_only_relative_parity_fibers_exact": True,
                         "minimal_used_sets_and_unavoidable_groups_verified": True,
                         "total_ordered_endpoint_pairs": 136,
                         "total_reachable_joint_product_nodes_across_origins": 1680,
                         "total_local_pair_transition_cases": 336,
                         "total_local_overlap_transition_cases": 420,
                         "total_endpoint_active_pair_questions": 1108,
                         "total_endpoint_pair_parity_cases": 2108,
                         "total_endpoint_overlap_pair_questions": 1360,
                         "total_endpoint_overlap_parity_cases": 2360}}
    assert six["local_pair_transition_checks"] + ten["local_pair_transition_checks"] == 336
    assert six["endpoint_active_pair_questions"] + ten["endpoint_active_pair_questions"] == 1108
    assert six["endpoint_pair_parity_cases"] + ten["endpoint_pair_parity_cases"] == 2108
    assert six["local_overlap_transition_checks"] + ten["local_overlap_transition_checks"] == 420
    assert six["endpoint_overlap_pair_questions"] + ten["endpoint_overlap_pair_questions"] == 1360
    assert six["endpoint_overlap_parity_cases"] + ten["endpoint_overlap_parity_cases"] == 2360
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

## Appendix B. Exact Expected Results

```json
{
  "checks": {
    "all_finite_product_searches_exhausted": true,
    "availability_only_relative_parity_fibers_exact": true,
    "finite_path_length_cutoff_used": false,
    "full_score_flip_bits_equal_full_matrix_flip_bits": true,
    "joint_formulas_exact_on_all_endpoint_pairs": true,
    "minimal_used_sets_and_unavoidable_groups_verified": true,
    "total_endpoint_active_pair_questions": 1108,
    "total_endpoint_overlap_pair_questions": 1360,
    "total_endpoint_overlap_parity_cases": 2360,
    "total_endpoint_pair_parity_cases": 2108,
    "total_local_overlap_transition_cases": 420,
    "total_local_pair_transition_cases": 336,
    "total_ordered_endpoint_pairs": 136,
    "total_reachable_joint_product_nodes_across_origins": 1680
  },
  "explicit_six_state_histories": {
    "": {
      "availability_trace": [
        "AB"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "124",
        "356"
      ],
      "odd_count_labels": "",
      "scores": [
        6,
        6,
        9,
        7,
        8
      ],
      "used_labels": "",
      "word": ""
    },
    "A": {
      "availability_trace": [
        "AB",
        "AC"
      ],
      "endpoint": [
        "123",
        "456",
        "123",
        "356",
        "124"
      ],
      "odd_count_labels": "A",
      "scores": [
        6,
        9,
        6,
        8,
        7
      ],
      "used_labels": "A",
      "word": "A"
    },
    "AA": {
      "availability_trace": [
        "AB",
        "AC",
        "AB"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "124",
        "356"
      ],
      "odd_count_labels": "",
      "scores": [
        6,
        6,
        9,
        7,
        8
      ],
      "used_labels": "A",
      "word": "AA"
    },
    "ACB": {
      "availability_trace": [
        "AB",
        "AC",
        "BC",
        "AB"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "356",
        "124"
      ],
      "odd_count_labels": "ABC",
      "scores": [
        6,
        6,
        9,
        8,
        7
      ],
      "used_labels": "ABC",
      "word": "ACB"
    },
    "ACCA": {
      "availability_trace": [
        "AB",
        "AC",
        "BC",
        "AC",
        "AB"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "124",
        "356"
      ],
      "odd_count_labels": "",
      "scores": [
        6,
        6,
        9,
        7,
        8
      ],
      "used_labels": "AC",
      "word": "ACCA"
    },
    "BBA": {
      "availability_trace": [
        "AB",
        "BC",
        "AB",
        "AC"
      ],
      "endpoint": [
        "123",
        "456",
        "123",
        "356",
        "124"
      ],
      "odd_count_labels": "A",
      "scores": [
        6,
        9,
        6,
        8,
        7
      ],
      "used_labels": "AB",
      "word": "BBA"
    },
    "BC": {
      "availability_trace": [
        "AB",
        "BC",
        "AC"
      ],
      "endpoint": [
        "123",
        "456",
        "123",
        "124",
        "356"
      ],
      "odd_count_labels": "BC",
      "scores": [
        6,
        9,
        6,
        7,
        8
      ],
      "used_labels": "BC",
      "word": "BC"
    }
  },
  "explicit_ten_state_histories": {
    "": {
      "availability_trace": [
        "ABC"
      ],
      "endpoint": [
        "123",
        "123",
        "123",
        "456",
        "456"
      ],
      "odd_count_labels": "",
      "scores": [
        6,
        6,
        6,
        9,
        9
      ],
      "used_labels": "",
      "word": ""
    },
    "A": {
      "availability_trace": [
        "ABC",
        "ADE"
      ],
      "endpoint": [
        "123",
        "456",
        "456",
        "123",
        "123"
      ],
      "odd_count_labels": "A",
      "scores": [
        6,
        9,
        9,
        6,
        6
      ],
      "used_labels": "A",
      "word": "A"
    },
    "AA": {
      "availability_trace": [
        "ABC",
        "ADE",
        "ABC"
      ],
      "endpoint": [
        "123",
        "123",
        "123",
        "456",
        "456"
      ],
      "odd_count_labels": "",
      "scores": [
        6,
        6,
        6,
        9,
        9
      ],
      "used_labels": "A",
      "word": "AA"
    },
    "ADBEC": {
      "availability_trace": [
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC"
      ],
      "endpoint": [
        "123",
        "123",
        "123",
        "456",
        "456"
      ],
      "odd_count_labels": "ABCDE",
      "scores": [
        6,
        6,
        6,
        9,
        9
      ],
      "used_labels": "ABCDE",
      "word": "ADBEC"
    },
    "AEB": {
      "availability_trace": [
        "ABC",
        "ADE",
        "BCE",
        "ABD"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "123",
        "456"
      ],
      "odd_count_labels": "ABE",
      "scores": [
        6,
        6,
        9,
        6,
        9
      ],
      "used_labels": "ABE",
      "word": "AEB"
    },
    "BBA": {
      "availability_trace": [
        "ABC",
        "BDE",
        "ABC",
        "ADE"
      ],
      "endpoint": [
        "123",
        "456",
        "456",
        "123",
        "123"
      ],
      "odd_count_labels": "A",
      "scores": [
        6,
        9,
        9,
        6,
        6
      ],
      "used_labels": "AB",
      "word": "BBA"
    },
    "CD": {
      "availability_trace": [
        "ABC",
        "CDE",
        "ABD"
      ],
      "endpoint": [
        "123",
        "123",
        "456",
        "123",
        "456"
      ],
      "odd_count_labels": "CD",
      "scores": [
        6,
        6,
        9,
        6,
        9
      ],
      "used_labels": "CD",
      "word": "CD"
    },
    "CEBD": {
      "availability_trace": [
        "ABC",
        "CDE",
        "ABE",
        "BCD",
        "ADE"
      ],
      "endpoint": [
        "123",
        "456",
        "456",
        "123",
        "123"
      ],
      "odd_count_labels": "BCDE",
      "scores": [
        6,
        9,
        9,
        6,
        6
      ],
      "used_labels": "BCDE",
      "word": "CEBD"
    }
  },
  "model": "original_named_two_sheet_complement_rule",
  "scope": {
    "choice_policy_added": false,
    "immediate_reversal_allowed": true,
    "operation_count_identified_with_time": false,
    "operation_gap_supplied": false,
    "positive_returns_checked_separately": true,
    "proof_annotations_added_to_physical_state": false,
    "zero_length_included": true
  },
  "single_overlap_certificate": {
    "C_inadmissible_at_both_named_endpoints": true,
    "D_never_admissible_in_component": true,
    "final_overlap": 2,
    "initial_overlap": 1,
    "necessary_C_count_parity": "odd",
    "observed_pair": "CD",
    "unchanged_overlap_counterexample_with_two_C_occurrences": "ACCA"
  },
  "six_state_component": {
    "active_labels": "ABC",
    "availability_only_endpoint_fibers_checked": 18,
    "directed_edge_count": 12,
    "endpoint_active_pair_questions": 108,
    "endpoint_classes": [
      {
        "minimal_unavoidable_group_sizes": [],
        "minimal_used_set_sizes": [
          0
        ],
        "ordered_endpoint_pair_count": 6,
        "possible_joint_parity_and_used_pairs": 7,
        "possible_odd_count_sets": 1,
        "possible_used_sets": 7,
        "shortest_length": 0
      },
      {
        "minimal_unavoidable_group_sizes": [
          1
        ],
        "minimal_used_set_sizes": [
          1
        ],
        "ordered_endpoint_pair_count": 12,
        "possible_joint_parity_and_used_pairs": 4,
        "possible_odd_count_sets": 1,
        "possible_used_sets": 4,
        "shortest_length": 1
      },
      {
        "minimal_unavoidable_group_sizes": [
          1,
          1
        ],
        "minimal_used_set_sizes": [
          2
        ],
        "ordered_endpoint_pair_count": 12,
        "possible_joint_parity_and_used_pairs": 2,
        "possible_odd_count_sets": 1,
        "possible_used_sets": 2,
        "shortest_length": 2
      },
      {
        "minimal_unavoidable_group_sizes": [
          1,
          1,
          1
        ],
        "minimal_used_set_sizes": [
          3
        ],
        "ordered_endpoint_pair_count": 6,
        "possible_joint_parity_and_used_pairs": 1,
        "possible_odd_count_sets": 1,
        "possible_used_sets": 1,
        "shortest_length": 3
      }
    ],
    "endpoint_overlap_pair_questions": 360,
    "endpoint_overlap_parity_cases": 360,
    "endpoint_pair_count": 36,
    "endpoint_pair_parity_cases": 108,
    "initial_state": [
      "123",
      "123",
      "456",
      "124",
      "356"
    ],
    "local_overlap_transition_checks": 120,
    "local_pair_transition_checks": 36,
    "reachable_joint_product_nodes_per_source": [
      20,
      20,
      20,
      20,
      20,
      20
    ],
    "reachable_parity_product_nodes_per_source": [
      6,
      6,
      6,
      6,
      6,
      6
    ],
    "reachable_support_product_nodes_per_source": [
      20,
      20,
      20,
      20,
      20,
      20
    ],
    "representatives_by_shortest_length": {
      "0": {
        "column_flip_labels": "",
        "endpoint_available_set": "AB",
        "minimal_unavoidable_groups": [],
        "minimal_used_sets": [
          ""
        ],
        "odd_count_sets": [
          ""
        ],
        "target": [
          "123",
          "123",
          "456",
          "124",
          "356"
        ],
        "target_scores": [
          6,
          6,
          9,
          7,
          8
        ],
        "witnesses_by_odd_set": {
          "": ""
        }
      },
      "1": {
        "column_flip_labels": "BCDE",
        "endpoint_available_set": "AC",
        "minimal_unavoidable_groups": [
          "A"
        ],
        "minimal_used_sets": [
          "A"
        ],
        "odd_count_sets": [
          "A"
        ],
        "target": [
          "123",
          "456",
          "123",
          "356",
          "124"
        ],
        "target_scores": [
          6,
          9,
          6,
          8,
          7
        ],
        "witnesses_by_odd_set": {
          "A": "A"
        }
      },
      "2": {
        "column_flip_labels": "BC",
        "endpoint_available_set": "AC",
        "minimal_unavoidable_groups": [
          "B",
          "C"
        ],
        "minimal_used_sets": [
          "BC"
        ],
        "odd_count_sets": [
          "BC"
        ],
        "target": [
          "123",
          "456",
          "123",
          "124",
          "356"
        ],
        "target_scores": [
          6,
          9,
          6,
          7,
          8
        ],
        "witnesses_by_odd_set": {
          "BC": "BC"
        }
      },
      "3": {
        "column_flip_labels": "DE",
        "endpoint_available_set": "AB",
        "minimal_unavoidable_groups": [
          "A",
          "B",
          "C"
        ],
        "minimal_used_sets": [
          "ABC"
        ],
        "odd_count_sets": [
          "ABC"
        ],
        "target": [
          "123",
          "123",
          "456",
          "356",
          "124"
        ],
        "target_scores": [
          6,
          6,
          9,
          8,
          7
        ],
        "witnesses_by_odd_set": {
          "ABC": "ACB"
        }
      }
    },
    "source_count": 6,
    "total_joint_product_nodes": 120,
    "vertex_count": 6
  },
  "ten_state_component": {
    "active_labels": "ABCDE",
    "availability_only_endpoint_fibers_checked": 100,
    "directed_edge_count": 30,
    "endpoint_active_pair_questions": 1000,
    "endpoint_classes": [
      {
        "minimal_unavoidable_group_sizes": [],
        "minimal_used_set_sizes": [
          0
        ],
        "ordered_endpoint_pair_count": 10,
        "possible_joint_parity_and_used_pairs": 30,
        "possible_odd_count_sets": 2,
        "possible_used_sets": 29,
        "shortest_length": 0
      },
      {
        "minimal_unavoidable_group_sizes": [
          2,
          2,
          2,
          2
        ],
        "minimal_used_set_sizes": [
          1,
          4
        ],
        "ordered_endpoint_pair_count": 30,
        "possible_joint_parity_and_used_pairs": 18,
        "possible_odd_count_sets": 2,
        "possible_used_sets": 17,
        "shortest_length": 1
      },
      {
        "minimal_unavoidable_group_sizes": [
          2,
          2,
          2,
          2,
          2,
          2
        ],
        "minimal_used_set_sizes": [
          2,
          3
        ],
        "ordered_endpoint_pair_count": 60,
        "possible_joint_parity_and_used_pairs": 12,
        "possible_odd_count_sets": 2,
        "possible_used_sets": 11,
        "shortest_length": 2
      }
    ],
    "endpoint_overlap_pair_questions": 1000,
    "endpoint_overlap_parity_cases": 2000,
    "endpoint_pair_count": 100,
    "endpoint_pair_parity_cases": 2000,
    "initial_state": [
      "123",
      "123",
      "123",
      "456",
      "456"
    ],
    "local_overlap_transition_checks": 300,
    "local_pair_transition_checks": 300,
    "reachable_joint_product_nodes_per_source": [
      156,
      156,
      156,
      156,
      156,
      156,
      156,
      156,
      156,
      156
    ],
    "reachable_parity_product_nodes_per_source": [
      20,
      20,
      20,
      20,
      20,
      20,
      20,
      20,
      20,
      20
    ],
    "reachable_support_product_nodes_per_source": [
      146,
      146,
      146,
      146,
      146,
      146,
      146,
      146,
      146,
      146
    ],
    "representatives_by_shortest_length": {
      "0": {
        "column_flip_labels": "",
        "endpoint_available_set": "ABC",
        "minimal_unavoidable_groups": [],
        "minimal_used_sets": [
          ""
        ],
        "odd_count_sets": [
          "",
          "ABCDE"
        ],
        "target": [
          "123",
          "123",
          "123",
          "456",
          "456"
        ],
        "target_scores": [
          6,
          6,
          6,
          9,
          9
        ],
        "witnesses_by_odd_set": {
          "": "",
          "ABCDE": "ADBEC"
        }
      },
      "1": {
        "column_flip_labels": "BCDE",
        "endpoint_available_set": "ADE",
        "minimal_unavoidable_groups": [
          "AB",
          "AC",
          "AD",
          "AE"
        ],
        "minimal_used_sets": [
          "A",
          "BCDE"
        ],
        "odd_count_sets": [
          "A",
          "BCDE"
        ],
        "target": [
          "123",
          "456",
          "456",
          "123",
          "123"
        ],
        "target_scores": [
          6,
          9,
          9,
          6,
          6
        ],
        "witnesses_by_odd_set": {
          "A": "A",
          "BCDE": "BDCE"
        }
      },
      "2": {
        "column_flip_labels": "CD",
        "endpoint_available_set": "ABD",
        "minimal_unavoidable_groups": [
          "AC",
          "BC",
          "AD",
          "BD",
          "CE",
          "DE"
        ],
        "minimal_used_sets": [
          "CD",
          "ABE"
        ],
        "odd_count_sets": [
          "CD",
          "ABE"
        ],
        "target": [
          "123",
          "123",
          "456",
          "123",
          "456"
        ],
        "target_scores": [
          6,
          6,
          9,
          6,
          9
        ],
        "witnesses_by_odd_set": {
          "ABE": "AEB",
          "CD": "CD"
        }
      }
    },
    "source_count": 10,
    "total_joint_product_nodes": 1560,
    "vertex_count": 10
  }
}
```
