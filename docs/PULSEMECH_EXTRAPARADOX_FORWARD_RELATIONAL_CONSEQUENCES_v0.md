# Extraparadoxon: Forward Relational Consequences Under Undetermined Choice

**Date:** 14 December 2026  
**Version:** v0  
**Status:** non-normative mathematical research follow-up within the unchanged named two-sheet model.

```text
document_role: supporting_research_followup
language: en
model_scope: original_named_two_sheet_finite_relation_model
choice_policy_added: false
physical_time_correspondence: open
authority_effect: none
```

## 1. Purpose and Result

The preceding [research checkpoint][checkpoint] preserves the operation rule, score recurrence, necessary internal-C result, counterexample, and the distinction between operational consequences and physical time. The present note develops its forward question: what can be determined from the initial relations when the admissible operation choices remain undetermined?

The main result is an exact distinction between individual endpoint possibilities and their joint pairing. In the ten-state component, every state is reachable after exactly four operations, and remains reachable after every larger exact count. Nevertheless, for any two **consecutive** later states, only 30 of the 100 ordered endpoint pairs are possible. Both individual possibility sets are the whole component; their joint support remains restricted.

For every permitted single operation in either examined component, the sets of admissible labels before and after the operation have exactly one common member: the executed label. Their union is the invariant set of labels that can operate somewhere in that component. These are consequences shared by all choices. They do not select the actual choice or establish that a step occurred.

The numerical support classification and its all-finite proofs are given below. The local availability formulas are corollaries of the existing rule, not new axioms. The complete independent row-coverage checker and its exact output are embedded in Appendices A and B.

### Scope of the interpretation

The sheets remain labelled sets without an assigned spatial geometry. No spatial axis, geometric opening, memory variable, clock, selection rule, probability distribution, or exclusion of reversals is introduced. The terms operational dimension opening and extraparadoxon retain the meanings and unresolved correspondence recorded in Sections 1 and 7.1 of the preceding checkpoint. This note does not discharge those separate applicability obligations.

The integers used below count completed operations or specify an exact separation between observations. They are conditions in the mathematical question, not an identification of operation count with physical time.

## 2. Original Model and the Forward Question

Let the first sheet be \(F=\{1,2,3,4,5,6\}\), and let the five fixed second-sheet identifiers be \(L=\{A,B,C,D,E\}\). Each column of \(M\in\{0,1\}^{6\times5}\) has three partners. All comparisons retain these identifiers.

The operation \(T_h\) retains column \(h\) and complements the other four columns in \(F\). It is admissible exactly when those four columns cover every first-sheet element twice. Its reverse is admissible, and \(T_h^2M=M\).

As established in the checkpoint, write

$$
H=MM^{\mathsf T},\qquad G=M^{\mathsf T}M,
\qquad S_h=\sum_{\substack{j<k\\j,k\ne h}}G_{jk}.
$$

Admissibility is equivalent to \(S_h=6\). For every admissible step,

$$
H'=H,\qquad S'_h=6,\qquad S'_j=15-S_j\quad(j\ne h).
$$

Let

$$
P(M)=\{j:S_j=6\},\qquad Q(M)=\{j:S_j=9\}.
$$

The previously proved availability update is

$$
P(T_hM)=Q(M)\cup\{h\},\qquad
Q(T_hM)=P(M)\setminus\{h\}.
$$

Fix an initial state \(M_0\). The exact forward support is

$$
K_0=\{M_0\},\qquad
K_{n+1}=\bigcup_{M\in K_n}\{T_hM:h\in P(M)\}.
$$

Thus \(K_n\) contains all endpoints of admissible histories of **exactly** \(n\) operations. It contains possible endpoints; it does not assert that a realized history visits all of them. A predicate \(q\) is guaranteed at that index precisely when it holds on every member of \(K_n\).

The recurrence is not a transition rule for an added physical set-valued state. It is an analysis of possibilities under the existing rule. No weighting of paths is assumed.

## 3. Exact Endpoint Supports

### 3.1. The six-state component

Start from

$$
M_0^{(6)}=(123,123,456,124,356),\qquad
S_0^{(6)}=(6,6,9,7,8).
$$

Here \(123\) abbreviates \(\{1,2,3\}\). The complete component is the following cycle; each named edge works in both directions:

$$
v_0\xleftrightarrow{A}v_1\xleftrightarrow{C}v_2
\xleftrightarrow{B}v_3\xleftrightarrow{A}v_4
\xleftrightarrow{C}v_5\xleftrightarrow{B}v_0.
$$

| State | Score vector in fixed A,B,C,D,E order | Admissible labels |
|---|---|---|
| \(v_0=M_0^{(6)}\) | \((6,6,9,7,8)\) | \(AB\) |
| \(v_1\) | \((6,9,6,8,7)\) | \(AC\) |
| \(v_2\) | \((9,6,6,7,8)\) | \(BC\) |
| \(v_3\) | \((6,6,9,8,7)\) | \(AB\) |
| \(v_4\) | \((6,9,6,7,8)\) | \(AC\) |
| \(v_5\) | \((9,6,6,8,7)\) | \(BC\) |

These are complete named states, not just six selected score vectors. Among A,B,C, the unique score-9 column equals 456 and the other two equal 123. The D,E partners are (124,356) when \(S_D=7\), and (356,124) when \(S_D=8\).

| Exact count | Exact support | Size | Labels admissible in every possible endpoint |
|---|---|---:|---|
| 0 | \(\{v_0\}\) | 1 | \(AB\) |
| 1 | \(\{v_1,v_5\}\) | 2 | \(C\) |
| Even \(n\ge2\) | \(\{v_0,v_2,v_4\}\) | 3 | None |
| Odd \(n\ge3\) | \(\{v_1,v_3,v_5\}\) | 3 | None |

An empty intersection of admissible-label sets does not mean that an actual endpoint has no admissible operation. Each endpoint still has two; the identity of a label admissible at every possible endpoint is what ceases to be fixed.

Let the existing score readout be \(\phi(M)=S_D(M)-7\). Then the exact all-finite statement is

$$
\boxed{n\ge2\ \Longrightarrow\quad
K_n=\{M\in\Omega_6:\phi(M)=n\bmod2\}.}
$$

**Proof.** Each step changes the bipartition class. The even-class states have distances 0,2,2 from \(v_0\); the odd-class states have distances 1,3,1. A shortest path can be extended by any even number of operations through immediate reversals. Thus parity and the stated initial thresholds are both necessary and sufficient. This strengthens the known alternation by establishing the complete endpoint support compatible with it.

### 3.2. The ten-state component

Start from

$$
M_0^{(10)}=(123,123,123,456,456),\qquad
S_0^{(10)}=(6,6,6,9,9).
$$

Every state in this component is uniquely identified by a three-element set \(P\subset L\): its columns in P equal 123 and the other two equal 456. The same P is exactly the admissible-label set. Thus \(\Omega_{10}\) can be identified with the ten three-subsets of L, and

$$
T_h(P)=\{h\}\cup(L\setminus P),\qquad h\in P.
$$

| Exact count | Exact support from \(P_0=ABC\) | Size | Labels admissible in every possible endpoint |
|---|---|---:|---|
| 0 | \(\{ABC\}\) | 1 | \(ABC\) |
| 1 | \(\{ADE,BDE,CDE\}\) | 3 | \(DE\) |
| 2 | \(\{ABC,ABD,ABE,ACD,ACE,BCD,BCE\}\) | 7 | None |
| 3 | All ten except \(ABC\) | 9 | None |
| Every \(n\ge4\) | All ten | 10 | None |

The first exact count permitting every endpoint is four. Every vertex can be reached in at most two operations; that bounded-length statement answers a different question. The exact supports are not nested: for example, the one-step and two-step supports are disjoint.

The all-finite proof is supplied by the pair-relation classification in Section 4. In particular, once \(K_4=\Omega_{10}\), taking all successors preserves that full support.

## 4. Joint Possibilities Retain a Relation

### 4.1. Exact pair relation

Let \(\mathcal R_k\) be the ordered endpoint pairs connected by at least one admissible history of exactly \(k\) operations, with the origin allowed to range over \(\Omega_{10}\):

$$
\mathcal R_k=\{(P,P'):P'\text{ is reachable from }P\text{ in exactly }k\text{ operations}\}.
$$

The exact conditions are:

| Exact separation \(k\) | Necessary and sufficient condition | Targets per origin | Ordered pairs |
|---:|---|---:|---:|
| 0 | \(|P\cap P'|=3\), equivalently \(P=P'\) | 1 | 10 |
| 1 | \(|P\cap P'|=1\) | 3 | 30 |
| 2 | \(|P\cap P'|\in\{2,3\}\) | 7 | 70 |
| 3 | \(|P\cap P'|\in\{1,2\}\), equivalently \(P\ne P'\) | 9 | 90 |
| Every \(k\ge4\) | Any two component states | 10 | 100 |

**One step.** The operation formula gives \(P\cap T_h(P)=\{h\}\). Conversely, if two three-subsets of a five-set meet in the singleton \(\{h\}\), then \(P'=\{h\}\cup(L\setminus P)\). There are three choices per origin.

**Two steps.** If the second label equals the first h, the original state returns. Otherwise the second label \(k\) belongs to \(L\setminus P\), and

$$
T_kT_h(P)=(P\setminus\{h\})\cup\{k\}.
$$

Every one-member replacement is realized in this way. There are \(1+3\cdot2=7\) targets.

**Three steps.** Each one-step neighbor is reachable after three operations by a forward, backward, forward traversal of the same edge. An endpoint sharing two members with P is also reachable. Up to renaming the fixed labels for this algebraic proof, write \(P=\{a,b,c\}\), \(L\setminus P=\{d,e\}\), and \(P'=\{b,c,d\}\). Then

$$
\{a,b,c\}\xrightarrow{b}\{b,d,e\}
\xrightarrow{e}\{a,c,e\}\xrightarrow{c}\{b,c,d\}.
$$

A three-step return is impossible: its state after two steps would have to be a one-step neighbor of the origin, whereas the two-step relation excludes all those neighbors. Therefore precisely the nine distinct targets occur.

**Four and all later steps.** Fix an origin P and any target P'. The target has three neighbors, so it has a neighbor W different from P. Reach W in three steps and append its edge to P'. This proves \(\mathcal R_4=\Omega_{10}^2\). Since every target has a predecessor, composing the full relation with one more permitted step preserves the full relation. The conclusion follows for every \(k\ge4\).

These are exact set statements, not path probabilities or asymptotic mixing claims.

### 4.2. Fixed origin, two later observations

For continuations from the original fixed state, retain the two-index joint support:

$$
J_{n,k}=\{(M_n,M_{n+k}):\text{one admissible continuation from }M_0\text{ realizes both}\}.
$$

Because the original rule depends on the current state, an admissible prefix can be followed by any admissible continuation from its endpoint. Therefore

$$
J_{n,k}=\mathcal R_k\cap(K_n\times\Omega_{10}).
$$

For every \(n\ge4\), this yields \(J_{n,k}=\mathcal R_k\). In particular,

$$
\pi_1(J_{n,1})=\pi_2(J_{n,1})=\Omega_{10},
\qquad |J_{n,1}|=30,
\qquad |\Omega_{10}\times\Omega_{10}|=100.
$$

**Each endpoint separately admits every state, while seventy ordered combinations remain excluded for consecutive endpoints.** The relation determining the allowed pairings is exact. The particular realized pair remains unknown until sufficient observations are supplied.

For example,

$$
ABC\xrightarrow{A}ADE
$$

is possible in one operation and impossible in exactly two. In contrast,

$$
ABC\xrightarrow{C}CDE\xrightarrow{D}ABD
$$

is possible in two operations and impossible in one. Each individual endpoint is included in the fully saturated later supports; their pairing carries the distinction.

For separations of four or more operations, the two-endpoint support is the Cartesian product. This does not erase the adjacent-pair constraints on the intervening history. If intermediate observations are retained, every adjacent pair must still satisfy the one-step relation.

## 5. A Shared Consequence of Every Single Operation

Call a state active when \(P(M)\ne\varnothing\). Define its set of potentially executable labels by

$$
\mathcal L(M)=P(M)\cup Q(M).
$$

The score update preserves this set along every admissible transition. A current score-6 label can operate immediately; a current score-9 label becomes admissible after any permitted operation. Scores 7 and 8 only exchange with each other. In an active connected component, \(\mathcal L\) is therefore exactly the set of labels that can operate somewhere in that component.

Since P and Q are disjoint, the existing availability update gives the following identities for every executed admissible h:

$$
\boxed{P(M)\cap P(T_hM)=\{h\}},
\qquad
\boxed{P(M)\cup P(T_hM)=\mathcal L}.
$$

For the six-state example, \(\mathcal L=\{A,B,C\}\). For the ten-state example, \(\mathcal L=L\).

Thus every label that is executable somewhere in the component is available in at least one of any two consecutive states. No such label can remain unavailable at two successive indices. This is a guarantee about availability, not eventual execution. Repeating any currently permitted label forever gives a two-state reversal history and can avoid other operations indefinitely.

### 5.1. Independent derivation from row coverage

Let h be admissible, and let its partner set be U. The total row count is then \(d_i=2+\mathbf1_{i\in U}\). Another label j is admissible exactly when subtracting its column leaves row counts two everywhere, equivalently when its partner set is also U. Under \(T_h\), row totals are preserved, h retains U, and every other old U-column becomes its complement. Therefore h alone belongs to both old and new admissible sets. The new admissible labels besides h are exactly the old complement-U columns. This recovers the formulas without using the score recurrence to decide admissibility.

### 5.2. Identification requires verified consecutiveness

If the observations are known to bound exactly one executed admissible operation under the original rule, the unique member of their P-intersection identifies that operation. This can work even when P does not determine the complete state, as in the six-state component.

An arbitrary endpoint intersection does not establish that one step happened, or that its shared label occurred. The existing ten-state counterexample remains decisive:

$$
ABC\xrightarrow{A}ADE,
$$

$$
ABC\xrightarrow{C}CDE\xrightarrow{E}ABE
\xrightarrow{B}BCD\xrightarrow{D}ADE.
$$

These histories start and end at identical complete matrices, but the second history contains no A. Their endpoint P-intersection is nevertheless \(\{A\}\). The single-step condition must be established independently of the intersection used for decoding.

## 6. Exact Boundary for a Fixed State Readout

The endpoint supports provide a precise limitation on **current-state** prediction. They do not bound all joint or historical questions.

Let f be a fixed function of the current state whose value is required to be the same across every admissible history of each sufficiently large exact length from the chosen start. In the six-state component, the full even and odd supports force f to be constant on each of the two three-state classes. It can therefore depend on the existing phase \(\phi\), but cannot distinguish states within a phase class while remaining certain under every choice. In the ten-state component, \(K_n=\Omega_{10}\) for \(n\ge4\) forces f to be constant throughout that component.

This is a statement about what the given information predicts, not about information physically erased from the actual M. Component invariants, such as H, remain known; a realized history need not visit every possible state. If the operation count is unrestricted, the union of its possible endpoint supports is the entire six-state component. Knowing the count's parity would still restrict the endpoint to one bipartition class.

### Optional stronger formulation: deterministic state factors

Suppose a fixed current-state readout f has a single deterministic update g independent of which admissible label is chosen:

$$
f(T_hM)=g(f(M))\quad\text{for every admissible }h.
$$

Reversibility forces \(g^2(f(M))=f(M)\). Connectedness then places the entire image of a component in one g-orbit, containing at most two values. An odd closed path forces that orbit to contain only one value. The six-state component admits the two-valued phase; the ten-state component contains an admissible five-cycle and admits only the constant factor of this specified form.

This sharper state-factor limitation coexists with the nontrivial joint constraints of Sections 4 and 5. Extending it to all relational consequences would change the question beyond the proved domain.

## 7. Relation Validity and Time as Consequence

### 7.1. An explicit marginal-representation boundary

Consider a representation that retains only the two separate possibility sets of a joint relation J:

$$
R(J)=(\pi_1J,\pi_2J).
$$

At a starting index \(n\ge4\), both \(J_{n,1}\) and \(J_{n,2}\) have representation \((\Omega_{10},\Omega_{10})\). Yet the question

$$
q(J):\quad\text{does every allowed pair satisfy }|P\cap P'|=1?
$$

has answer true for \(J_{n,1}\) and false for \(J_{n,2}\). Thus this marginal representation does not preserve the answer to that relational question. It supplies a concrete instance of the RVE sufficiency test from the checkpoint: equal representations need not imply equal answers.

The omitted information matters. A representation retaining the original rule and the exact operation separation can determine J here; this note does not declare that richer representation invalid. The failure occurs when the separate possibility sets are treated as complete for a question about their pairing.

### 7.2. What the consequence constrains

An observed partner relation can exclude certain operational histories even when it does not identify their complete order or length. In the ten-state component:

| Observed P-overlap | Compatible exact separations under the original rule |
|---:|---|
| 3: identical P | 0, 2, and every integer at least 4 |
| 1 | 1, 3, and every integer at least 4 |
| 2 | Every integer at least 2 |

These constraints follow from the forward pair classification. They do not provide a unique duration, identify the operation count with time, or establish that a connecting history actually occurred. Inference about an actual execution requires observations bound to the original mechanism and any asserted consecutiveness or separation condition.

The positive result relevant to the continuing question is precise: relational constraints can remain determined while the individual states and choices remain undetermined. A changing, choice-independent unary state readout is not the only place to look for such a consequence. The interpretation of the resulting operational relation as time, and its correspondence to the extraparadoxon, remain separate research tasks.

## 8. Verification and Continuation

The checker constructs both complete connected components directly from the original row-coverage condition. It does not use the score formula to choose permitted edges. It then verifies the score characterization, score update, H-invariance, inverse transitions, and the intersection and union identities on every directed edge.

| Check | Coverage |
|---|---:|
| Complete six-state component | 6 states, 12 directed transitions |
| Complete ten-state component | 10 states, 30 directed transitions |
| Consecutive P-intersection and P-union identities | All 42 directed transitions |
| Ten-state pair predicates for gaps 0 through 4 | All 500 ordered pair-and-gap cases |
| Exact forward support closure | Six-state period 2 after index 2; ten-state fixed support from index 4 |
| Exact pair-relation closure | Six-state period 2 after gap 2; ten-state full relation from gap 4 |
| Arbitrary-gap misuse counterexample | Direct A and alternative CEBD reach the same complete endpoint |

The finite computations stop at equality of a complete subset or complete ordered-pair relation with a previous one. Applying the same deterministic recurrence thereafter proves all subsequent supports; no chosen maximum path length is used to stand in for all finite histories. Sections 3 and 4 also provide elementary all-finite proofs.

This is a focused continuation using the two complete components. The earlier full-domain enumeration in the checkpoint was not repeated for this note.

The next substantive question can now be stated in the relational form:

> For which specified question \(q(M,M')\), and under which justified observation conditions, is the answer the same on every member of the joint support, while neither endpoint is determined? Which operational distinctions remain inferable when the separation itself is not supplied?

Any extension must preserve the difference between knowing a possible-pair relation and identifying the realized pair, and between an admissible connection and evidence that it occurred. The existing Workshop comparison and ablation obligations remain applicable to any later claim of operational dimension opening.

## Appendix A. Complete Checker and Reproduction

The checker uses Python's standard library. The recorded execution environment was CPython 3.12.16. Save the Python block below as `forward_consequences_check.py` and the JSON block in Appendix B as `forward_consequences_results.json`. Both files use UTF-8, LF line endings, and a final newline.

Run:

```bash
python3 forward_consequences_check.py > actual_results.json
```

Compare the resulting bytes with the preserved JSON. The expected content bindings are:

| File | Bytes | SHA-256 |
|---|---:|---|
| `forward_consequences_check.py` | 10184 | `e1d7863dd4c066d2cf55df5761bb1ca9af03ffda62749e391f2ff12c12a06e70` |
| `forward_consequences_results.json` | 24118 | `602eabd3b28e1c21e856afe002d4a00ba3518a817ee242ad20f5042e20820b23` |

The result contains no timestamps, execution durations, network data, or unordered output fields. Full state identifiers in the JSON follow sorted binary column encodings; the cycle labels \(v_0,\ldots,v_5\) in Section 3 are separate explanatory labels.

[checkpoint]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md

```python
#!/usr/bin/env python3
"""Exact forward supports in the original two-sheet model (stdlib only).

No choice policy, probabilities, clock, memory, or forbidden reversals are added.
Admissibility is computed from row coverage, independently of the score formula.
Print canonical JSON to stdout. All identifiers A--E are fixed.
"""

from collections import deque
from itertools import combinations
import json

LABELS = "ABCDE"
FULL = (1 << 6) - 1


def column(digits):
    return sum(1 << (int(c) - 1) for c in digits)


def parse(text):
    return tuple(column(s) for s in text.split())


def display(m):
    return ["".join(str(i + 1) for i in range(6) if c & (1 << i)) for c in m]


def admissible(m, h):
    return all(
        sum((m[j] >> i) & 1 for j in range(5) if j != h) == 2
        for i in range(6)
    )


def step(m, h):
    return tuple(c if j == h else FULL ^ c for j, c in enumerate(m))


def scores(m):
    return tuple(
        sum((m[j] & m[k]).bit_count()
            for j, k in combinations(range(5), 2) if h not in (j, k))
        for h in range(5)
    )


def first_sheet(m):
    return tuple(tuple(
        sum(((c >> i) & 1) * ((c >> j) & 1) for c in m)
        for j in range(6)) for i in range(6))


def component(seed):
    pending = deque([seed])
    seen = {seed}
    graph = {}
    while pending:
        m = pending.popleft()
        graph[m] = {}
        for h in range(5):
            if admissible(m, h):
                target = step(m, h)
                graph[m][h] = target
                if target not in seen:
                    seen.add(target)
                    pending.append(target)
    return graph


def forward_orbit(start, neighbors):
    """All exact-length supports; stop at first repeated subset, not a cutoff."""
    current = frozenset([start])
    seen = {}
    layers = []
    while current not in seen:
        seen[current] = len(layers)
        layers.append(current)
        current = frozenset(y for x in current for y in neighbors[x])
    return layers, seen[current]


def relation_orbit(neighbors):
    """Boolean powers including identity, stopping at exact relation repetition."""
    size = len(neighbors)
    current = tuple(frozenset([i]) for i in range(size))
    seen = {}
    layers = []
    while current not in seen:
        seen[current] = len(layers)
        layers.append(current)
        current = tuple(
            frozenset(z for y in row for z in neighbors[y]) for row in current
        )
    return layers, seen[current]


def deterministic_state_factor(neighbors):
    """Finest state partition with one successor class per class, here reversible."""
    parent = list(range(len(neighbors)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)

    for row in neighbors:
        row = sorted(row)
        for y in row[1:]:
            union(row[0], y)
    classes = sorted(
        [i for i in range(len(neighbors)) if find(i) == root]
        for root in sorted({find(i) for i in range(len(neighbors))})
    )
    class_of = {i: k for k, members in enumerate(classes) for i in members}
    successor = []
    for members in classes:
        destinations = {class_of[y] for x in members for y in neighbors[x]}
        assert len(destinations) == 1
        successor.append(destinations.pop())
    return {"classes": classes, "successor_class": successor}


def inspect(seed, expected_vertices, expected_edges):
    graph = component(seed)
    states = sorted(graph)
    index = {m: i for i, m in enumerate(states)}
    neighbors = tuple(frozenset(index[v] for v in graph[m].values()) for m in states)
    allowed = tuple(frozenset(graph[m]) for m in states)
    assert len(states) == expected_vertices
    assert sum(map(len, graph.values())) == expected_edges
    assert all(c.bit_count() == 3 for m in states for c in m)
    active_labels = {h for m in states for h in graph[m]}
    for m in states:
        s = scores(m)
        assert {h for h in range(5) if s[h] == 6} == set(graph[m])
        assert {h for h in range(5) if s[h] in (6, 9)} == active_labels
        for h, target in graph[m].items():
            assert graph[target][h] == m
            assert first_sheet(target) == first_sheet(m)
            assert scores(target) == tuple(6 if j == h else 15 - s[j] for j in range(5))
            assert set(graph[m]) & set(graph[target]) == {h}
            assert set(graph[m]) | set(graph[target]) == active_labels
    support_layers, support_repeat = forward_orbit(index[seed], neighbors)
    powers, powers_repeat = relation_orbit(neighbors)
    layers = []
    for n, support in enumerate(support_layers):
        avail = [set(allowed[i]) for i in sorted(support)]
        layers.append({
            "operation_count": n,
            "state_ids": sorted(support),
            "state_count": len(support),
            "next_labels_common_to_all_states": "".join(LABELS[h] for h in sorted(set.intersection(*avail))),
            "next_labels_possible_in_some_state": "".join(LABELS[h] for h in sorted(set.union(*avail))),
            "score_values_by_label": {LABELS[j]: sorted({scores(states[i])[j] for i in support}) for j in range(5)},
        })
    result = {
        "initial_state": display(seed),
        "initial_state_id": index[seed],
        "vertex_count": len(states),
        "directed_transition_count": sum(map(len, graph.values())),
        "labels_executable_somewhere_in_component": "".join(LABELS[h] for h in sorted(active_labels)),
        "first_sheet_projection": first_sheet(seed),
        "states": [{"id": i, "partners": display(m), "scores": scores(m),
                    "admissible_labels": "".join(LABELS[h] for h in sorted(graph[m])),
                    "transitions": {LABELS[h]: index[v] for h, v in graph[m].items()}}
                   for i, m in enumerate(states)],
        "forward_supports": layers,
        "forward_support_repeat": {"next_index": len(layers), "equals_index": support_repeat,
                                   "eventual_period": len(layers) - support_repeat},
        "whole_component_pair_relations": [
            {"operation_gap": k, "ordered_pair_count": sum(map(len, rel)),
             "successor_ids_by_source": [sorted(row) for row in rel],
             "both_marginals_are_the_whole_component":
                 all(rel) and set().union(*rel) == set(range(len(states)))}
            for k, rel in enumerate(powers)],
        "pair_relation_repeat": {"next_index": len(powers), "equals_index": powers_repeat,
                                 "eventual_period": len(powers) - powers_repeat},
        "finest_choice_independent_deterministic_state_factor": deterministic_state_factor(neighbors),
    }
    return result, graph, states, powers


def trace(graph, initial, word):
    out = [initial]
    for label in word:
        h = LABELS.index(label)
        assert h in graph[out[-1]]
        out.append(graph[out[-1]][h])
    return out


def main():
    seed_six = parse("123 123 456 124 356")
    seed_ten = parse("123 123 123 456 456")
    six, graph_six, states_six, powers_six = inspect(seed_six, 6, 12)
    ten, graph_ten, states_ten, powers_ten = inspect(seed_ten, 10, 30)
    assert [r["state_count"] for r in six["forward_supports"]] == [1, 2, 3, 3]
    assert six["forward_support_repeat"] == {"next_index": 4, "equals_index": 2, "eventual_period": 2}
    assert [r["state_count"] for r in ten["forward_supports"]] == [1, 3, 7, 9, 10]
    assert ten["forward_support_repeat"] == {"next_index": 5, "equals_index": 4, "eventual_period": 1}
    assert [sum(map(len, p)) for p in powers_six] == [6, 12, 18, 18]
    assert [sum(map(len, p)) for p in powers_ten] == [10, 30, 70, 90, 100]
    assert len(six["finest_choice_independent_deterministic_state_factor"]["classes"]) == 2
    assert len(ten["finest_choice_independent_deterministic_state_factor"]["classes"]) == 1
    for k, relation in enumerate(powers_ten):
        expected_overlaps = [{3}, {1}, {2, 3}, {1, 2}, {1, 2, 3}][k]
        for i, m in enumerate(states_ten):
            for j, target in enumerate(states_ten):
                overlap = len(set(graph_ten[m]) & set(graph_ten[target]))
                assert (j in relation[i]) == (overlap in expected_overlaps)
    for n, layer in enumerate(six["forward_supports"]):
        assert {scores(states_six[i])[3] for i in layer["state_ids"]} == {7 + n % 2}
        assert {scores(states_six[i])[4] for i in layer["state_ids"]} == {8 - n % 2}
    direct = trace(graph_ten, seed_ten, "A")
    detour = trace(graph_ten, seed_ten, "CEBD")
    assert direct[-1] == detour[-1]
    assert set(graph_ten[direct[0]]) & set(graph_ten[direct[-1]]) == {0}
    result = {
        "model": "original_named_two_sheet_complement_rule",
        "conditions": {"immediate_reversal_allowed": True, "choice_policy_added": False,
                       "probabilities_assumed": False, "operation_count_identified_with_time": False,
                       "physical_state_variables_added": False},
        "six_state_component": six,
        "ten_state_component": ten,
        "multi_step_counterexample": {"direct_word": "A", "alternative_word": "CEBD",
            "same_complete_endpoint": True, "endpoint_available_set_intersection": "A",
            "direct_trace": [display(m) for m in direct],
            "alternative_trace": [display(m) for m in detour],
            "alternative_available_sets": ["".join(LABELS[h] for h in sorted(graph_ten[m])) for m in detour]},
        "checks": {"all_component_states_and_edges_checked": True,
                   "exact_subset_and_relation_recurrences_closed": True,
                   "finite_search_cutoff_used": False,
                   "one_step_available_intersection_identity_checked_on_directed_edges": 42,
                   "one_step_available_union_identity_checked_on_directed_edges": 42,
                   "all_ten_state_pair_predicates_checked": 500},
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

## Appendix B. Exact Expected Results

```json
{
  "checks": {
    "all_component_states_and_edges_checked": true,
    "all_ten_state_pair_predicates_checked": 500,
    "exact_subset_and_relation_recurrences_closed": true,
    "finite_search_cutoff_used": false,
    "one_step_available_intersection_identity_checked_on_directed_edges": 42,
    "one_step_available_union_identity_checked_on_directed_edges": 42
  },
  "conditions": {
    "choice_policy_added": false,
    "immediate_reversal_allowed": true,
    "operation_count_identified_with_time": false,
    "physical_state_variables_added": false,
    "probabilities_assumed": false
  },
  "model": "original_named_two_sheet_complement_rule",
  "multi_step_counterexample": {
    "alternative_available_sets": [
      "ABC",
      "CDE",
      "ABE",
      "BCD",
      "ADE"
    ],
    "alternative_trace": [
      [
        "123",
        "123",
        "123",
        "456",
        "456"
      ],
      [
        "456",
        "456",
        "123",
        "123",
        "123"
      ],
      [
        "123",
        "123",
        "456",
        "456",
        "123"
      ],
      [
        "456",
        "123",
        "123",
        "123",
        "456"
      ],
      [
        "123",
        "456",
        "456",
        "123",
        "123"
      ]
    ],
    "alternative_word": "CEBD",
    "direct_trace": [
      [
        "123",
        "123",
        "123",
        "456",
        "456"
      ],
      [
        "123",
        "456",
        "456",
        "123",
        "123"
      ]
    ],
    "direct_word": "A",
    "endpoint_available_set_intersection": "A",
    "same_complete_endpoint": true
  },
  "six_state_component": {
    "directed_transition_count": 12,
    "finest_choice_independent_deterministic_state_factor": {
      "classes": [
        [
          0,
          2,
          4
        ],
        [
          1,
          3,
          5
        ]
      ],
      "successor_class": [
        1,
        0
      ]
    },
    "first_sheet_projection": [
      [
        3,
        3,
        2,
        1,
        0,
        0
      ],
      [
        3,
        3,
        2,
        1,
        0,
        0
      ],
      [
        2,
        2,
        3,
        0,
        1,
        1
      ],
      [
        1,
        1,
        0,
        2,
        1,
        1
      ],
      [
        0,
        0,
        1,
        1,
        2,
        2
      ],
      [
        0,
        0,
        1,
        1,
        2,
        2
      ]
    ],
    "forward_support_repeat": {
      "equals_index": 2,
      "eventual_period": 2,
      "next_index": 4
    },
    "forward_supports": [
      {
        "next_labels_common_to_all_states": "AB",
        "next_labels_possible_in_some_state": "AB",
        "operation_count": 0,
        "score_values_by_label": {
          "A": [
            6
          ],
          "B": [
            6
          ],
          "C": [
            9
          ],
          "D": [
            7
          ],
          "E": [
            8
          ]
        },
        "state_count": 1,
        "state_ids": [
          0
        ]
      },
      {
        "next_labels_common_to_all_states": "C",
        "next_labels_possible_in_some_state": "ABC",
        "operation_count": 1,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6
          ],
          "D": [
            8
          ],
          "E": [
            7
          ]
        },
        "state_count": 2,
        "state_ids": [
          3,
          5
        ]
      },
      {
        "next_labels_common_to_all_states": "",
        "next_labels_possible_in_some_state": "ABC",
        "operation_count": 2,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            7
          ],
          "E": [
            8
          ]
        },
        "state_count": 3,
        "state_ids": [
          0,
          2,
          4
        ]
      },
      {
        "next_labels_common_to_all_states": "",
        "next_labels_possible_in_some_state": "ABC",
        "operation_count": 3,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            8
          ],
          "E": [
            7
          ]
        },
        "state_count": 3,
        "state_ids": [
          1,
          3,
          5
        ]
      }
    ],
    "initial_state": [
      "123",
      "123",
      "456",
      "124",
      "356"
    ],
    "initial_state_id": 0,
    "labels_executable_somewhere_in_component": "ABC",
    "pair_relation_repeat": {
      "equals_index": 2,
      "eventual_period": 2,
      "next_index": 4
    },
    "states": [
      {
        "admissible_labels": "AB",
        "id": 0,
        "partners": [
          "123",
          "123",
          "456",
          "124",
          "356"
        ],
        "scores": [
          6,
          6,
          9,
          7,
          8
        ],
        "transitions": {
          "A": 3,
          "B": 5
        }
      },
      {
        "admissible_labels": "AB",
        "id": 1,
        "partners": [
          "123",
          "123",
          "456",
          "356",
          "124"
        ],
        "scores": [
          6,
          6,
          9,
          8,
          7
        ],
        "transitions": {
          "A": 2,
          "B": 4
        }
      },
      {
        "admissible_labels": "AC",
        "id": 2,
        "partners": [
          "123",
          "456",
          "123",
          "124",
          "356"
        ],
        "scores": [
          6,
          9,
          6,
          7,
          8
        ],
        "transitions": {
          "A": 1,
          "C": 5
        }
      },
      {
        "admissible_labels": "AC",
        "id": 3,
        "partners": [
          "123",
          "456",
          "123",
          "356",
          "124"
        ],
        "scores": [
          6,
          9,
          6,
          8,
          7
        ],
        "transitions": {
          "A": 0,
          "C": 4
        }
      },
      {
        "admissible_labels": "BC",
        "id": 4,
        "partners": [
          "456",
          "123",
          "123",
          "124",
          "356"
        ],
        "scores": [
          9,
          6,
          6,
          7,
          8
        ],
        "transitions": {
          "B": 1,
          "C": 3
        }
      },
      {
        "admissible_labels": "BC",
        "id": 5,
        "partners": [
          "456",
          "123",
          "123",
          "356",
          "124"
        ],
        "scores": [
          9,
          6,
          6,
          8,
          7
        ],
        "transitions": {
          "B": 0,
          "C": 2
        }
      }
    ],
    "vertex_count": 6,
    "whole_component_pair_relations": [
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 0,
        "ordered_pair_count": 6,
        "successor_ids_by_source": [
          [
            0
          ],
          [
            1
          ],
          [
            2
          ],
          [
            3
          ],
          [
            4
          ],
          [
            5
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 1,
        "ordered_pair_count": 12,
        "successor_ids_by_source": [
          [
            3,
            5
          ],
          [
            2,
            4
          ],
          [
            1,
            5
          ],
          [
            0,
            4
          ],
          [
            1,
            3
          ],
          [
            0,
            2
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 2,
        "ordered_pair_count": 18,
        "successor_ids_by_source": [
          [
            0,
            2,
            4
          ],
          [
            1,
            3,
            5
          ],
          [
            0,
            2,
            4
          ],
          [
            1,
            3,
            5
          ],
          [
            0,
            2,
            4
          ],
          [
            1,
            3,
            5
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 3,
        "ordered_pair_count": 18,
        "successor_ids_by_source": [
          [
            1,
            3,
            5
          ],
          [
            0,
            2,
            4
          ],
          [
            1,
            3,
            5
          ],
          [
            0,
            2,
            4
          ],
          [
            1,
            3,
            5
          ],
          [
            0,
            2,
            4
          ]
        ]
      }
    ]
  },
  "ten_state_component": {
    "directed_transition_count": 30,
    "finest_choice_independent_deterministic_state_factor": {
      "classes": [
        [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9
        ]
      ],
      "successor_class": [
        0
      ]
    },
    "first_sheet_projection": [
      [
        3,
        3,
        3,
        0,
        0,
        0
      ],
      [
        3,
        3,
        3,
        0,
        0,
        0
      ],
      [
        3,
        3,
        3,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        2,
        2,
        2
      ],
      [
        0,
        0,
        0,
        2,
        2,
        2
      ],
      [
        0,
        0,
        0,
        2,
        2,
        2
      ]
    ],
    "forward_support_repeat": {
      "equals_index": 4,
      "eventual_period": 1,
      "next_index": 5
    },
    "forward_supports": [
      {
        "next_labels_common_to_all_states": "ABC",
        "next_labels_possible_in_some_state": "ABC",
        "operation_count": 0,
        "score_values_by_label": {
          "A": [
            6
          ],
          "B": [
            6
          ],
          "C": [
            6
          ],
          "D": [
            9
          ],
          "E": [
            9
          ]
        },
        "state_count": 1,
        "state_ids": [
          0
        ]
      },
      {
        "next_labels_common_to_all_states": "DE",
        "next_labels_possible_in_some_state": "ABCDE",
        "operation_count": 1,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            6
          ],
          "E": [
            6
          ]
        },
        "state_count": 3,
        "state_ids": [
          5,
          8,
          9
        ]
      },
      {
        "next_labels_common_to_all_states": "",
        "next_labels_possible_in_some_state": "ABCDE",
        "operation_count": 2,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            6,
            9
          ],
          "E": [
            6,
            9
          ]
        },
        "state_count": 7,
        "state_ids": [
          0,
          1,
          2,
          3,
          4,
          6,
          7
        ]
      },
      {
        "next_labels_common_to_all_states": "",
        "next_labels_possible_in_some_state": "ABCDE",
        "operation_count": 3,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            6,
            9
          ],
          "E": [
            6,
            9
          ]
        },
        "state_count": 9,
        "state_ids": [
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9
        ]
      },
      {
        "next_labels_common_to_all_states": "",
        "next_labels_possible_in_some_state": "ABCDE",
        "operation_count": 4,
        "score_values_by_label": {
          "A": [
            6,
            9
          ],
          "B": [
            6,
            9
          ],
          "C": [
            6,
            9
          ],
          "D": [
            6,
            9
          ],
          "E": [
            6,
            9
          ]
        },
        "state_count": 10,
        "state_ids": [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9
        ]
      }
    ],
    "initial_state": [
      "123",
      "123",
      "123",
      "456",
      "456"
    ],
    "initial_state_id": 0,
    "labels_executable_somewhere_in_component": "ABCDE",
    "pair_relation_repeat": {
      "equals_index": 4,
      "eventual_period": 1,
      "next_index": 5
    },
    "states": [
      {
        "admissible_labels": "ABC",
        "id": 0,
        "partners": [
          "123",
          "123",
          "123",
          "456",
          "456"
        ],
        "scores": [
          6,
          6,
          6,
          9,
          9
        ],
        "transitions": {
          "A": 5,
          "B": 8,
          "C": 9
        }
      },
      {
        "admissible_labels": "ABD",
        "id": 1,
        "partners": [
          "123",
          "123",
          "456",
          "123",
          "456"
        ],
        "scores": [
          6,
          6,
          9,
          6,
          9
        ],
        "transitions": {
          "A": 4,
          "B": 7,
          "D": 9
        }
      },
      {
        "admissible_labels": "ABE",
        "id": 2,
        "partners": [
          "123",
          "123",
          "456",
          "456",
          "123"
        ],
        "scores": [
          6,
          6,
          9,
          9,
          6
        ],
        "transitions": {
          "A": 3,
          "B": 6,
          "E": 9
        }
      },
      {
        "admissible_labels": "ACD",
        "id": 3,
        "partners": [
          "123",
          "456",
          "123",
          "123",
          "456"
        ],
        "scores": [
          6,
          9,
          6,
          6,
          9
        ],
        "transitions": {
          "A": 2,
          "C": 7,
          "D": 8
        }
      },
      {
        "admissible_labels": "ACE",
        "id": 4,
        "partners": [
          "123",
          "456",
          "123",
          "456",
          "123"
        ],
        "scores": [
          6,
          9,
          6,
          9,
          6
        ],
        "transitions": {
          "A": 1,
          "C": 6,
          "E": 8
        }
      },
      {
        "admissible_labels": "ADE",
        "id": 5,
        "partners": [
          "123",
          "456",
          "456",
          "123",
          "123"
        ],
        "scores": [
          6,
          9,
          9,
          6,
          6
        ],
        "transitions": {
          "A": 0,
          "D": 6,
          "E": 7
        }
      },
      {
        "admissible_labels": "BCD",
        "id": 6,
        "partners": [
          "456",
          "123",
          "123",
          "123",
          "456"
        ],
        "scores": [
          9,
          6,
          6,
          6,
          9
        ],
        "transitions": {
          "B": 2,
          "C": 4,
          "D": 5
        }
      },
      {
        "admissible_labels": "BCE",
        "id": 7,
        "partners": [
          "456",
          "123",
          "123",
          "456",
          "123"
        ],
        "scores": [
          9,
          6,
          6,
          9,
          6
        ],
        "transitions": {
          "B": 1,
          "C": 3,
          "E": 5
        }
      },
      {
        "admissible_labels": "BDE",
        "id": 8,
        "partners": [
          "456",
          "123",
          "456",
          "123",
          "123"
        ],
        "scores": [
          9,
          6,
          9,
          6,
          6
        ],
        "transitions": {
          "B": 0,
          "D": 3,
          "E": 4
        }
      },
      {
        "admissible_labels": "CDE",
        "id": 9,
        "partners": [
          "456",
          "456",
          "123",
          "123",
          "123"
        ],
        "scores": [
          9,
          9,
          6,
          6,
          6
        ],
        "transitions": {
          "C": 0,
          "D": 1,
          "E": 2
        }
      }
    ],
    "vertex_count": 10,
    "whole_component_pair_relations": [
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 0,
        "ordered_pair_count": 10,
        "successor_ids_by_source": [
          [
            0
          ],
          [
            1
          ],
          [
            2
          ],
          [
            3
          ],
          [
            4
          ],
          [
            5
          ],
          [
            6
          ],
          [
            7
          ],
          [
            8
          ],
          [
            9
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 1,
        "ordered_pair_count": 30,
        "successor_ids_by_source": [
          [
            5,
            8,
            9
          ],
          [
            4,
            7,
            9
          ],
          [
            3,
            6,
            9
          ],
          [
            2,
            7,
            8
          ],
          [
            1,
            6,
            8
          ],
          [
            0,
            6,
            7
          ],
          [
            2,
            4,
            5
          ],
          [
            1,
            3,
            5
          ],
          [
            0,
            3,
            4
          ],
          [
            0,
            1,
            2
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 2,
        "ordered_pair_count": 70,
        "successor_ids_by_source": [
          [
            0,
            1,
            2,
            3,
            4,
            6,
            7
          ],
          [
            0,
            1,
            2,
            3,
            5,
            6,
            8
          ],
          [
            0,
            1,
            2,
            4,
            5,
            7,
            8
          ],
          [
            0,
            1,
            3,
            4,
            5,
            6,
            9
          ],
          [
            0,
            2,
            3,
            4,
            5,
            7,
            9
          ],
          [
            1,
            2,
            3,
            4,
            5,
            8,
            9
          ],
          [
            0,
            1,
            3,
            6,
            7,
            8,
            9
          ],
          [
            0,
            2,
            4,
            6,
            7,
            8,
            9
          ],
          [
            1,
            2,
            5,
            6,
            7,
            8,
            9
          ],
          [
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 3,
        "ordered_pair_count": 90,
        "successor_ids_by_source": [
          [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
          ]
        ]
      },
      {
        "both_marginals_are_the_whole_component": true,
        "operation_gap": 4,
        "ordered_pair_count": 100,
        "successor_ids_by_source": [
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ],
          [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9
          ]
        ]
      }
    ]
  }
}
```
