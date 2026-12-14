# Extraparadoxon: Shared Relations and Observation Order

**Date:** 14 December 2026  
**Version:** v0  
**Status:** non-normative mathematical continuation in the unchanged named two-sheet model.

```text
document_role: supporting_research_followup
language: en
model_scope: original_named_two_sheet_finite_relation_model
intervening_operation_count: not_supplied
observation_order: not_supplied_unless_explicitly_part_of_a_test
physical_time_correspondence: open
authority_effect: none
```

## 1. Question and Results

The [unoriented-betweenness continuation][previous] proved a necessary internal operation pattern for two opposite states in the six-state component. The present question is whether several such relational consequences can be assembled into one common comparison order.

The answer has three distinct positive parts and one observation boundary:

1. **Shared reference:** comparison flips have one consistent assignment to identified observations exactly when their XOR vanishes around every comparison cycle. The assignment must also belong to the joint state family admitted by the original mechanism.
2. **Necessary joint occurrence pattern:** if one history visits all six states, it contains five distinct operation occurrences, in their actual succession, with types \(U,V,W,U,V\) for some permutation of A,B,C. Gaps and immediate reversals remain allowed.
3. **Order from identified overlapping relations:** three appropriate betweenness relations on five distinct, shared occurrence identities determine their relative order up to reversal. The candidate orders reduce from 120 to 40, then 10, then 2.
4. **Snapshot-order boundary:** a bag of full state values, assigned to distinct observation records but without ordering or gap information, does not identify those records' order. In either connected component, every permutation can occur in an admissible history when additional visits may remain unobserved.

Necessary occurrence, shared occurrence identity, and order of designated observations are different targets. These results establish their separation within the same original mechanism.

## 2. Existing Mathematical Framework and Scope

This continuation applies the repository's existing [M1–M3 contract][contract] and [relation-preserving discrimination framework][discrimination]. The relevant requirements are:

- one identity correspondence for the entire comparison;
- a separately justified pairing or shared-record binding;
- joint compatibility rather than separate witnesses for each local claim;
- assessment of a stated target over the complete set of compatible realizations.

M1–M3 §5.5 explicitly distinguishes individually possible steps from a composition with one common witness. Its §4.5 leaves higher joint-compatibility questions with their own representation obligation. [Compatible Change §8.3][compatible] distinguishes pairwise summaries from pair records that preserve enough common identities to reconstruct a joint relation.

No additional model memory, operating rule, clock, selection probability, or prohibition on returns is introduced here. Observation IDs, marked visit positions, comparison phases, and verification automata are evidence or proof annotations. Whether a physical mechanism produces an identifiable, retained record of a particular occurrence remains a separate question.

Every inference about an actual run requires the compared observations to be bound to that run under the original identities and rule. Compatibility of static values alone does not establish that the corresponding execution occurred.

### Three identity levels

| Object | Identity means |
|---|---|
| Operation type C | The reusable operation \(T_C\) |
| Complete state value M | One arrangement of the named partner relations |
| Observation or execution occurrence | One particular instance; another instance may have the same value or type |

The mechanism can return to an identical M and can execute C repeatedly. Equality of values or operation types does not identify occurrences. Conversely, an established shared occurrence identity must remain shared throughout the comparison.

## 3. Original Model and the Six-State Component

The [research checkpoint][checkpoint] defines first-sheet universe \(F=\{1,2,3,4,5,6\}\), fixed second-sheet labels \(L=\{A,B,C,D,E\}\), and size-three partner sets \(M_j\subset F\).

Operation \(T_h\) retains column h and complements every other column in F. Its original admissibility condition is

$$
\sum_{j\ne h}M_{ij}=2\quad\text{for every }i\in F.
$$

Every admissible operation has an admissible inverse with the same label. The first-sheet measurement \(MM^{\mathsf T}\) is invariant under the rule. For a second-sheet overlap \(g_{ij}=|M_i\cap M_j|\),

$$
g_{ij}(T_hM)=
\begin{cases}
3-g_{ij}(M),&h\in\{i,j\},\\
g_{ij}(M),&h\notin\{i,j\}.
\end{cases}
$$

The six-state component begins at

$$
x=v_0=(123,123,456,124,356),
$$

and follows the reversible cycle with edge labels A,C,B,A,C,B. Let \(y=v_3=(123,123,456,356,124)\). Define the existing relational readout

$$
\rho(M)=(g_{AD}(M),g_{BD}(M),g_{CD}(M)).
$$

| Vertex | Word from x | Admissible types | Overlap triple |
|---|---|---|---|
| v0 = x | Empty | AB | (2,2,1) |
| v1 | A | AC | (1,2,1) |
| v2 | AC | BC | (1,2,2) |
| v3 = y | ACB | AB | (1,1,2) |
| v4 | ACBA | AC | (2,1,2) |
| v5 | ACBAC | BC | (2,1,1) |

The last vertex is connected to v0 by B. D and E never execute in this component. \(\rho\) is injective on its six states. Each of A,B,C changes only the corresponding entry of \(\rho\), exchanging 1 and 2. These entries are existing overlap measurements; no physical coordinates or new state variables are being added.

## 4. A Common Relational Reference from Several Comparisons

### 4.1. Preserve the overlap orbit

For a fixed pair of column identities, the overlap involution is \(g\mapsto3-g\). Its orbits are \(\{0,3\}\) and \(\{1,2\}\). A comparison within a connected run must preserve the relevant orbit. Values 0 and 1, for example, are neither equal nor complementary. Treating every inequality as a flip would hide an incompatibility.

Within one orbit, represent its two values by bits. For shared observation IDs r,s, let \(d_{rs}=0\) mean equal overlap values and \(d_{rs}=1\) mean complementary values. The relative relation to be assembled is

$$
d_{rs}=b_r\oplus b_s.
$$

### 4.2. Cycle consistency theorem

Let K be the graph of supplied comparison records. A shared bit assignment exists if and only if

$$
\boxed{\bigoplus_{e\in C}d_e=0\quad\text{for every comparison cycle }C.}
$$

**Proof.** Necessity follows because each vertex bit occurs twice in the XOR around a cycle. For sufficiency, choose a spanning forest, fix a bit at each root, and assign every other bit by XOR along its forest path. Cycle consistency guarantees that every comparison edge agrees with the assignment. ∎

On a connected comparison graph the assignment is unique up to exchanging the two bit names. With c connected components, there are \(2^c\) assignments before fixing references. A reference anchors only its own connected comparison component. For r jointly observed bit channels, the corresponding count is \(2^{rc}\), before imposing the joint state constraint.

This is a common reference relation. It does not choose an earlier record: the equation is symmetric in r and s. A chosen reference vertex is an algebraic reference, not a declaration of temporal origin.

If the scalar readout is already attached to every shared record, cycle consistency follows by cancellation and checks the assembly of the records. If the inputs are independently supplied pair-comparison claims, it is a substantive compatibility test. For instance, three claims that each of three records is complementary to the other two cannot all hold in a two-value orbit.

The XOR theorem applies to binary flip relations or two-sided cuts. It does not apply to every statement that an operation group is unavoidable: deleting a group can produce more than two components, whose pairwise inequality is not a binary phase relation.

## 5. Consistent Comparisons Still Need a Joint State

### 5.1. Exact joint readout family

Direct generation of the original six-state component gives

$$
\boxed{\rho(\Gamma_6)=\{1,2\}^3\setminus\{(1,1,1),(2,2,2)\}.}
$$

Every projection onto two entries contains all four pairs in \(\{1,2\}^2\). Nevertheless, the triple (1,1,1) belongs to no state in this component.

The distinction is about **sets of admissible answer pairs**, not an assertion that two different record ensembles have identical frequency histograms.

A concrete candidate asks for an endpoint z with all three overlaps equal to 1. Starting from x, each two-entry request has its own valid witness:

| Entries checked at the candidate endpoint | Admissible word | Actual complete overlap triple at its endpoint |
|---|---|---|
| AD = 1 and BD = 1 | ACB | (1,1,2) |
| AD = 1 and CD = 1 | A | (1,2,1) |
| BD = 1 and CD = 1 | B | (2,1,1) |

Each pairwise request succeeds, but these witnesses use different endpoint states. There is no common z satisfying all three requests in the selected component. This is a concrete application of the comparison-wide identity and common-witness requirements.

The joint condition also yields a positive conditional relation:

$$
g_{AD}=g_{BD}=r\quad\Longrightarrow\quad g_{CD}=3-r,
\qquad r\in\{1,2\}.
$$

If the first two overlaps differ, both values of the third remain possible. The same relation holds after permuting the three entries.

### Scope of the excluded triples

The triples (1,1,1) and (2,2,2) are excluded from this **active component**, not from the entire matrix domain. They occur at

$$
(456,456,456,124,356),\qquad
(123,123,123,124,356),
$$

respectively. Both matrices admit no operation under the original row-coverage rule. Formally composing complement maps without enforcing admissibility can reach such algebraic possibilities; a valid execution from the selected component cannot.

### 5.2. Exact additional test after XOR consistency

Use the bit carrier

$$
S=\{0,1\}^3\setminus\{000,111\},
$$

obtained by mapping raw overlap 1 to 0 and 2 to 1. Suppose cycle consistency gives relative vectors \(r_v\) on a connected comparison graph. All abstract assignments have the form

$$
b_v=a\oplus r_v.
$$

A common assignment in the selected component exists exactly when

$$
\boxed{a\in\bigcap_v(S\oplus r_v).}
$$

An actual reference fixes a and can cause the candidate assignment to fail this test. For example, raw signatures (2,2,1), (1,2,1), and a proposed (1,1,1) give consistent comparison deltas around their triangle, yet the last signature is outside the active component.

Different common reference assignments concern possible readout values. This freedom is distinct from reversing a history or exchanging which observation is earlier.

### 5.3. Even all triples can be compatible without one four-record realization

Take four opaque record IDs with relative vectors

$$
r_0=000,\quad r_1=100,\quad r_2=010,\quad r_3=001.
$$

Define every comparison by \(d_{ij}=r_i\oplus r_j\). All cycle-XOR conditions hold. There is no chronological interpretation of these indices.

For each retained record, its phase must avoid 000 and 111. Thus its vector excludes two possible common reference vectors a: \(a=r_i\) and \(a=r_i\oplus111\). The four displayed vectors belong to different complementary pairs, so their eight exclusions exhaust all possible a.

| Retained subfamily | Number of such subfamilies | Common assignments in S for each subfamily |
|---|---:|---:|
| One record | 4 | 6 |
| Two records | 6 | 4 |
| Three records | 4 | 2 |
| All four records | 1 | 0 |

Every proper subfamily is jointly realizable in the component, and each realization can be embedded in a history because the component is connected. The complete four-record family has no common state assignment. Joining its proper-subfamily witnesses would require changing the shared reference or identities between checks.

This obstruction is stronger than a failed pairwise test. It demonstrates why even accurate local relations need a common compatibility check before an order is inferred from them.

## 6. What Unordered State Observations Alone Can Determine

Treat an observation record as a distinct opaque occurrence ID carrying a full state value. A compatible history is an admissible walk together with distinct marked visit positions that have the specified values. Other visits may be unobserved, including earlier or later visits to the same values. No first-visit, last-visit, or complete-capture claim is implicit.

### Permutation theorem

In either connected active component, every permutation of any finite collection of such record occurrences can be realized by a finite admissible marked history.

**Proof.** For a proposed record order, concatenate admissible connecting paths between successive prescribed values. When two successive records have the same value, insert a nonempty return hh so that their marked positions are distinct. Mark the intended joining visits as the record occurrences. All other visits are unobserved. ∎

If two outer observation occurrences are supplied and all other records are known to be interior, concatenate a path from the first outer value through any desired interior permutation to the other outer value. Every interior permutation remains possible. Reversal gives the opposite orientation of the outer pair.

This is an absence-of-identification result for designated records' order. It does not erase the necessary internal operation relations, and it does not assert that every mechanism or observation protocol permits arbitrary order.

### Same observed values, different marked order

Use outer records x = v0 and y = v3, and two interior record IDs u,v carrying v1,v2 respectively.

| History | Complete vertex visits | Marked record order |
|---|---|---|
| ACB | 0,1,2,3 | x,u,v,y |
| ACCCB | 0,1,2,1,2,3 | x,v,u,y |

In the second row, v is marked at visit position 2 and u at position 3. The visits to v1 at position 1 and v2 at position 4 remain unobserved. Both rows satisfy the necessary internal-C theorem. Neither the full state values nor the shared outer boundaries identify the relative order of these two marked records.

The checker constructs all six orders for each of the 140 distinct unordered state triples in the two components: 840 witnesses in total. The theorem covers arbitrary finite record collections; the finite examples are reproducible checks, not the proof's range limit.

## 7. A Necessary Five-Occurrence Chain from Joint State Coverage

Although unordered state records do not identify their own occurrence order, their collective content can force a stronger **existential operation-order pattern**.

**Theorem.** Every finite admissible six-cycle history that visits all six states contains five distinct operation occurrences, in that history's succession, whose types are

$$
\boxed{U,\ V,\ W,\ U,\ V,\qquad \{U,V,W\}=\{A,B,C\}.}
$$

The selected occurrences need not be consecutive. The theorem neither specifies which permutation U,V,W applies nor identifies the occurrences from the snapshot records.

**Proof.** Give the cycle an arbitrary cyclic indexing for the proof, and unwrap the actual walk by adding +1 or -1 for each traversed edge. This is a proof annotation, not an added physical coordinate or preferred direction. Visiting six different vertex residues requires the unwrapped integer values to have range at least five. Between visits to the two extremes, select successive first crossings of five consecutive level boundaries, reading in whichever direction the history traverses those extremes. Their labels follow the cycle's three-periodic sequence and therefore have the displayed pattern. Reversing the chosen indexing changes the labeling description but leaves the permutation-invariant conclusion intact. ∎

The checker independently exhausts all walks avoiding all six UVWUV patterns as subsequences. For each of the six possible starting states, the finite avoidance product has 114 reachable states; none has visited all six original states. Thus no arbitrarily long finite counterexample is hidden beyond a word-length cutoff.

The particular word ACBAC is not universally required. For example, BCABCCB visits all six states but has only one A, so it cannot contain ACBAC as a subsequence. It contains BCABC, a different permitted UVWUV pattern.

This is a joint consequence of state coverage under the original mechanism. It is an existence statement about ordered occurrences within every compatible history, not an identification of a particular observed event chain.

## 8. When Shared Betweenness Relations Do Determine a Common Order

### 8.1. A concrete common realization

The admissible word ACBAC visits v0,v1,v2,v3,v4,v5. Name its five operation occurrences

$$
a,\ c,\ b,\ a^{\ast},\ c^{\ast}.
$$

These are opaque occurrence identities, not numerical timestamps. Their types are A,C,B,A,C; in particular \(a\ne a^{\ast}\) and \(c\ne c^{\ast}\).

The three opposite-state pair segments in this witness give:

$$
\operatorname{Betw}(a,c,b),\qquad
\operatorname{Betw}(c,b,a^{\ast}),\qquad
\operatorname{Betw}(b,a^{\ast},c^{\ast}).
$$

Betw(left,middle,right) is symmetric in its outer arguments. It says that the identified middle occurrence lies between the other two; it does not orient them.

The displayed common realization establishes possibility. The original unordered snapshots do not by themselves establish that their existential witnesses are these particular shared occurrences.

### 8.2. Conditional order reconstruction theorem

For five distinct identified occurrences, the three displayed betweenness relations force exactly the order

$$
\boxed{a<c<b<a^{\ast}<c^{\ast}}
$$

and its reverse.

**Proof.** Choose the first relation's orientation \(a<c<b\) without loss of generality; choosing the other orientation reverses the complete argument. Since \(c<b\), the second relation forces \(b<a^{\ast}\). Since \(b<a^{\ast}\), the third forces \(a^{\ast}<c^{\ast}\). The resulting chain and its reverse satisfy all three relations. ∎

| Retained conditions | Compatible orders of the five identified occurrences |
|---|---:|
| None | 120 |
| First betweenness relation | 40 |
| First and second | 10 |
| All three | 2, related by reversal |

The relative order is therefore unique **modulo reversal**. The first orientation was a proof choice; the shared relations do not choose which end actually occurred first.

### 8.3. Why occurrence binding matters

If repeated operation types are incorrectly identified as one occurrence, \(a^{\ast}=a\) and \(c^{\ast}=c\), the same-looking statements would require each of A,B,C to lie between the other two. None of the six orders of three distinct objects satisfies that. The apparent contradiction is introduced by the type-to-occurrence collapse.

Conversely, if a genuinely shared c is split into two unrelated same-type occurrence IDs, the evidence is weakened. The analogous three constraints on six distinct IDs admit 18 orders. Every one can be embedded in an original admissible history when the gaps may include unobserved operations. Thus preserving an actual shared occurrence can materially change the answer to an ordering question.

That embedding checks the six marked operation occurrences and their betweenness constraints. It does not additionally claim that all 18 orders realize one fixed collection of the original snapshot-bounded certificates.

The logical boundary is

$$
(\exists e\ P(e))\land(\exists f\ Q(f))
\ \not\Rightarrow\ \exists e\,[P(e)\land Q(e)].
$$

An operation letter or a matching state value cannot supply the missing shared-occurrence evidence. This applies the M1–M3 identity contract directly; it does not require adding a memory coordinate to M.

## 9. Combined Observations Also Bound Required Operation Count

Consider outer records v0 and v3, and interior records carrying all four other state values. The outer pair alone permits a three-operation connection. The joint record family requires at least seven operations.

**Proof.** Visiting six different vertices requires at least five edges. A five-edge walk visiting all six would be a Hamiltonian path on the cycle, whose endpoints are adjacent. The specified outer values are opposite. Opposite endpoints require odd walk length, so the first remaining possibility is seven. The word ACBACCA realizes it, visiting 0,1,2,3,4,5,4,3. The final v3 visit is the outer y record; the earlier v3 visit is unobserved. ∎

For a proposed interior-record permutation, the exact minimum is the sum of graph distances between successive prescribed values. Distinct equal-valued records require a nonempty return of length two in these components. For the four distinct interior values, the 24 permutations give:

| Exact minimum operations for that permutation | Number of interior permutations |
|---|---:|
| 7 | 8 |
| 9 | 8 |
| 11 | 8 |

For each permutation, the possible lengths are exactly its minimum plus any nonnegative even increment, obtained by inserting hh returns. No permutation is eliminated when the count is unspecified. With the interior order unspecified, the possible lengths are precisely the odd integers at least seven.

These are constraints on necessary operation counts, not a conversion to elapsed time. The different minima provide no reason to select the shortest ordering as the realized one.

## 10. Target-Relative Conclusions for Time as Consequence

The [discrimination framework, §8.2][discrimination], supplies the appropriate assessment rule. Let \(\mathcal K(e)\) be the complete set of common realizations compatible with the original mechanism, supplied evidence, and established identities. For a fixed target q, consider

$$
V_q(e)=\{q(H):H\in\mathcal K(e)\}.
$$

An empty realization set means incompatibility. A nonempty set with one target answer identifies that answer. Multiple target answers leave the target unresolved. Neither an implementation iteration order nor an arbitrary reference choice may supply the missing answer.

The present cases separate these outcomes:

| Evidence and target | Result |
|---|---|
| Four-record phase comparisons of §5.3; common active-state assignment | No common realization, despite every proper subfamily being compatible |
| One run visits all six states; existence of some UVWUV occurrence chain | Identified as true for every compatible history |
| Three bound betweenness relations of §8; relative order of five identified occurrences modulo reversal | One identified order class |
| Unordered full-state records with unknown gaps; order of those designated records | Every permutation remains possible |
| Opposite outer records plus all four other state values; at least seven operations | Identified as true |

The [Time as Consequence proposal][time] concerns order reconstructed from identifiable, comparable records and the constraints of their production and comparison. This continuation gives concrete mathematical examples of constraints that survive without a clock or preset endpoint orientation. It also identifies which shared-record interpretation an order-reconstruction claim would need.

The operational model already permits composition of operations; the proofs derive constraints within those compositions. They do not derive succession from no premises. The fixed boundary and observation semantics are part of the mathematical statement.

Reversibility remains allowed throughout. No irreversible arrow is made a prerequisite for the inquiry. A necessary existential chain and an order class modulo reversal are meaningful results, while the origin of identifiable shared records and the physical time correspondence remain open.

No spatial dimension opening is claimed. These results are not by themselves a complete Workshop old/new/ablated-machine comparison. They preserve the intended relational use of the research question.

The concrete continuation question is now narrower: can a further relation obtainable from the original mechanism identify a required shared occurrence or its binding, rather than only its operation type or state value? Any proposed observation must be checked against the repeated-value and split-identity counterexamples above before it is used to infer record order.

## 11. Verification and Reproduction

Appendix A is a self-contained Python standard-library checker; Appendix B is its complete deterministic JSON output. Both components are generated directly from the original row-coverage condition.

Verification includes:

- the six-state joint signature, all its two-entry admissibility projections, corresponding transitions, conditional completion sets, and the two frozen matrices outside the active component;
- all binary comparison-edge assignments on complete graphs with three, four, and five record vertices: 8, 64, and 1,024 cases, with 4, 8, and 16 consistent assignments of edge values;
- disconnected reference anchoring and the four-record joint-carrier obstruction;
- all 120 candidate orders of the five occurrence IDs, the invalid type collapse, and all 18 orders after the specified shared-identity split;
- all 840 ordered marked-history witnesses for the 140 distinct state triples across both components;
- all 24 fixed-boundary interior permutations, their exact minimum lengths, and an independent shortest covering-walk search;
- exhaustive finite-product avoidance of every UVWUV subsequence from all six starting states: 684 reachable avoiding-product states in total, none visiting all six original states;
- explicit same-value/different-order marked histories and equal-valued records at distinct visits.

The parity and ordering enumerations exhaust their declared finite assignment spaces. The UVWUV product reaches closure and therefore covers arbitrary finite history lengths. The general marked-history permutation theorem and count bounds also have explicit proofs above. No finite list of short histories is treated as an exhaustive list of all histories.

This checker does not rerun the previous 42,504 or 3,200,000 global-state enumeration. Its computational model scope is the original six- and ten-state representative components, plus the explicitly constructed static comparison-assignment tests.

To reproduce, save Appendix A as `shared_relations_order_check.py` and run:

```sh
python3 shared_relations_order_check.py > shared_relations_order_results.json
```

The result should match Appendix B byte for byte with UTF-8 and LF newlines. Artifact byte counts and SHA-256 values appear before the appendices.

## References

Repository sources are pinned to commit `ba4d2e1878968fc9ff37fcc5872f671e25645a21`.

| Source | Relevant sections | Blob |
|---|---|---|
| [M1–M3 definition contract][contract] | 3.1, 4.4–4.6, 5.5 | `ad6543d8b2db91b2f8d1fa928e6a2d914fc6ca18` |
| [Relations and Compatible Change][compatible] | 5, 8.3 | `0b7a41bf5b4aa597bcc8f20b148f808c0e8a7283` |
| [Relation-preserving discrimination][discrimination] | 3, 6.1, 8.2–8.3 | `0e8057ac455f210b8ca9f88650d9e005e42acf46` |
| [Research checkpoint][checkpoint] | Original two-sheet model and scope | `cd43c72dbecec5441e977345b0e0185aa8f40429` |
| [Time as Consequence][time] | Operational primitives and record comparison | `8e04db396329b3a6dcfd093b2ecbcd5a07e43c42` |

The [previous unoriented-betweenness note][previous] is a companion continuation dated 14 December 2026. The new shared-reference, carrier, occurrence-order, and coverage results are established in this note; they are not attributed retroactively to the older sources.

[previous]: PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md
[contract]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_PARADOX_M1_M3_DEFINITION_CONTRACT_v0_2.md
[compatible]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_PARADOX_RELATIONS_AND_COMPATIBLE_CHANGE_v0_2.md
[discrimination]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md
[checkpoint]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[time]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/time_as_consequence_v0_1.md

## Artifact Integrity

| Artifact | UTF-8 bytes | SHA-256 |
|---|---:|---|
| `shared_relations_order_check.py` | 16653 | `0e1cc9194f481696e7b2d1dfdd18a71b3aeb45e7a9f7db83a30615d0db925dc3` |
| `shared_relations_order_results.json` | 15849 | `5bb3ae1cd51d8700701c5d0f7f2a8eef134a286d7ec9d021c4fe38d1d7d2b005` |

## Appendix A. Complete Verification Program

```python
#!/usr/bin/env python3
"""Shared relational reference and observation order in the original model.

No operation policy, clock, memory state, or ban on returns is introduced.
Record marks and product automata are proof annotations, not model state.
"""

from collections import Counter, deque
from itertools import combinations, permutations, product
import json

LABELS = "ABCDE"
FULL = 63


def parse(text):
    return tuple(sum(1 << (int(c) - 1) for c in t) for t in text.split())


def show(m):
    return ["".join(str(i + 1) for i in range(6) if c & (1 << i)) for c in m]


def admissible(m, h):
    return all(sum((c >> i) & 1 for j, c in enumerate(m) if j != h) == 2
               for i in range(6))


def step(m, h):
    return tuple(c if j == h else FULL ^ c for j, c in enumerate(m))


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
    for m in graph:
        for h, target in graph[m].items():
            assert graph[target][h] == m
    return graph


def walk(graph, start, word):
    trace = [start]
    for label in word:
        h = LABELS.index(label)
        assert h in graph[trace[-1]]
        trace.append(graph[trace[-1]][h])
    return trace


def shortest(graph, start, end, distinct_occurrences=False):
    if start == end and distinct_occurrences:
        h = min(graph[start])
        return LABELS[h] * 2
    queue, words = deque([start]), {start: ""}
    while queue:
        m = queue.popleft()
        if m == end:
            return words[m]
        for h, target in graph[m].items():
            if target not in words:
                words[target] = words[m] + LABELS[h]
                queue.append(target)
    raise AssertionError("Disconnected states")


def marked_state_visits(graph, values):
    word, positions = "", [0]
    for a, b in zip(values, values[1:]):
        word += shortest(graph, a, b, distinct_occurrences=True)
        positions.append(len(word))
    trace = walk(graph, values[0], word)
    assert all(trace[p] == m for p, m in zip(positions, values))
    assert all(a < b for a, b in zip(positions, positions[1:]))
    return word, positions


def signature(m):
    return tuple((m[j] & m[3]).bit_count() for j in range(3))


def phase_assignments(n, edges, differences):
    return [bits for bits in product((0, 1), repeat=n)
            if all(bits[a] ^ bits[b] == d for (a, b), d in zip(edges, differences))]


def parity_gluing_checks():
    results = []
    for n in (3, 4, 5):
        edges = list(combinations(range(n), 2))
        edge_index = {e: k for k, e in enumerate(edges)}
        triangles = list(combinations(range(n), 3))
        good = 0
        for ds in product((0, 1), repeat=len(edges)):
            solutions = phase_assignments(n, edges, ds)
            even_triangles = all((ds[edge_index[a, b]] ^ ds[edge_index[b, c]] ^
                                  ds[edge_index[a, c]]) == 0 for a, b, c in triangles)
            assert bool(solutions) == even_triangles
            if solutions:
                good += 1
                assert len(solutions) == 2
                assert sum(bits[0] == 0 for bits in solutions) == 1
        assert good == 2 ** (n - 1)
        results.append({"records": n, "comparison_edges": len(edges),
                        "all_edge_assignments": 2 ** len(edges), "consistent": good,
                        "inconsistent": 2 ** len(edges) - good})
    edges = [(0, 1), (2, 3)]
    for ds in product((0, 1), repeat=2):
        solutions = phase_assignments(4, edges, ds)
        assert len(solutions) == 4
        assert sum(bits[0] == 0 for bits in solutions) == 2
        assert sum(bits[0] == 0 and bits[2] == 0 for bits in solutions) == 1
    assert not phase_assignments(3, [(0, 1), (0, 2), (1, 2)], (1, 1, 1))
    return {"complete_graph_checks": results, "two_disconnected_edges":
            {"edge_assignments": 4, "solutions_per_assignment": 4,
             "solutions_after_one_anchor": 2, "solutions_after_two_anchors": 1},
            "all_complementary_triangle": "inconsistent"}


def between(order, left, middle, right):
    p = {event: i for i, event in enumerate(order)}
    return min(p[left], p[right]) < p[middle] < max(p[left], p[right])


def occurrence_gluing_checks(six, cycle):
    events = ("a", "c", "b", "a_star", "c_star")
    constraints = [("a", "c", "b"), ("c", "b", "a_star"), ("b", "a_star", "c_star")]
    orders = list(permutations(events))
    counts = [len(orders)]
    for constraint in constraints:
        orders = [order for order in orders if between(order, *constraint)]
        counts.append(len(orders))
    assert counts == [120, 40, 10, 2]
    assert set(orders) == {events, events[::-1]}
    assert walk(six, cycle[0], "ACBAC") == cycle
    assert walk(six, cycle[-1], "CABCA") == cycle[::-1]
    collapsed = [("A", "C", "B"), ("C", "B", "A"), ("B", "A", "C")]
    assert not any(all(between(order, *r) for r in collapsed) for order in permutations("ABC"))
    # One former shared C occurrence is now two independently tagged instances.
    split_events = ("a", "c_left", "c_right", "b", "a_star", "c_star")
    split = [("a", "c_left", "b"), ("c_right", "b", "a_star"),
             ("b", "a_star", "c_star")]
    split_orders = [order for order in permutations(split_events)
                    if all(between(order, *r) for r in split)]
    assert len(split_orders) == 18
    # Check that every retained operation-order candidate is compatible with
    # some original history when gaps may contain unobserved operations.
    event_type = {"a": 0, "c_left": 2, "c_right": 2, "b": 1, "a_star": 0, "c_star": 2}
    for order in split_orders:
        current, word, marked = cycle[0], "", []
        for event in order:
            h = event_type[event]
            source = min(m for m in six if h in six[m])
            connector = shortest(six, current, source)
            word += connector + LABELS[h]
            marked.append(len(word) - 1)
            current = six[source][h]
        trace = walk(six, cycle[0], word)
        assert all(word[p] == LABELS[event_type[e]] for p, e in zip(marked, order))
        assert len(trace) == len(word) + 1
    return {"opaque_occurrence_ids": events, "betweenness_constraints": constraints,
            "order_counts_after_each_constraint": counts, "compatible_orders": orders,
            "type_collapsed_orders": 0,
            "shared_C_identity_split": {"distinct_occurrences": 6, "compatible_orders": 18,
                                         "all_embedded_in_original_histories": True},
            "concrete_complete_witness": "ACBAC"}


def all_triple_orders(graph):
    triples = ordered = 0
    for values in combinations(sorted(graph), 3):
        triples += 1
        middles = Counter()
        for order in permutations(values):
            marked_state_visits(graph, order)
            middles[order[1]] += 1
            ordered += 1
        assert set(middles.values()) == {2}
    # Equal state values can be distinct observations of different occurrences.
    first = min(graph)
    word, marks = marked_state_visits(graph, (first, first, first))
    assert marks == [0, 2, 4]
    return {"distinct_unordered_state_triples": triples, "realized_record_orders": ordered,
            "each_candidate_middle_occurs_in_orders": 2,
            "equal_value_three_record_witness": {"word": word, "marked_positions": marks}}


def shortest_covering_walk(graph, start, end):
    states = sorted(graph)
    bit = {m: 1 << i for i, m in enumerate(states)}
    initial = (start, bit[start])
    queue, words = deque([initial]), {initial: ""}
    full_mask = (1 << len(states)) - 1
    while queue:
        m, mask = queue.popleft()
        if m == end and mask == full_mask:
            return words[m, mask]
        for h, target in graph[m].items():
            nxt = (target, mask | bit[target])
            if nxt not in words:
                words[nxt] = words[m, mask] + LABELS[h]
                queue.append(nxt)
    raise AssertionError("No covering walk")


def all_state_visit_pattern_checks(graph):
    """Exhaust walks avoiding all UVWUV subsequences, U,V,W distinct."""
    patterns = [p + p[:2] for p in permutations(range(3))]
    states = sorted(graph)
    bit = {m: 1 << i for i, m in enumerate(states)}
    counts = []
    for start in states:
        initial = (start, bit[start], (0,) * len(patterns))
        queue, seen = deque([initial]), {initial}
        while queue:
            m, mask, progress = queue.popleft()
            assert mask != 63
            for h, target in graph[m].items():
                next_progress = tuple(k + 1 if pattern[k] == h else k
                                      for k, pattern in zip(progress, patterns))
                if 5 in next_progress:
                    continue
                nxt = (target, mask | bit[target], next_progress)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        assert len(seen) == 114
        assert max(mask.bit_count() for _, mask, _ in seen) == 5
        counts.append(len(seen))
    return {"patterns_as_subsequences": ["".join(LABELS[h] for h in p) for p in patterns],
            "avoiding_product_states_by_start": counts, "total_avoiding_product_states": sum(counts),
            "maximum_distinct_states_visited_while_avoiding": 5,
            "any_all_six_visit_counterexample": False}


def four_record_carrier_obstruction(signatures):
    carrier = {tuple(v - 1 for v in q) for q in signatures}
    potentials = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    counts = {}
    for size in range(1, 5):
        gauge_counts = []
        for chosen in combinations(potentials, size):
            gauges = [a for a in product((0, 1), repeat=3)
                      if all(tuple(x ^ y for x, y in zip(a, r)) in carrier for r in chosen)]
            gauge_counts.append(len(gauges))
        assert set(gauge_counts) == {8 - 2 * size}
        counts[size] = {"subfamilies": len(gauge_counts), "joint_assignments_per_subfamily": 8 - 2 * size}
    for i, j, k in combinations(range(4), 3):
        assert all((potentials[i][h] ^ potentials[j][h]) ^
                   (potentials[j][h] ^ potentials[k][h]) ^
                   (potentials[i][h] ^ potentials[k][h]) == 0 for h in range(3))
    return {"relative_potentials": potentials, "cycle_XOR_consistent": True,
            "carrier_assignment_counts": counts, "full_four_record_assignment_exists": False}


def main():
    x = parse("123 123 456 124 356")
    six = component(x)
    ten = component(parse("123 123 123 456 456"))
    assert len(six) == 6 and len(ten) == 10
    cycle = walk(six, x, "ACBAC")
    assert len(set(cycle)) == 6
    y = cycle[3]
    signatures = {signature(m) for m in six}
    forbidden = sorted(set(product((1, 2), repeat=3)) - signatures)
    assert forbidden == [(1, 1, 1), (2, 2, 2)]
    frozen = [parse("456 456 456 124 356"), parse("123 123 123 124 356")]
    assert [signature(m) for m in frozen] == forbidden
    assert all(not admissible(m, h) for m in frozen for h in range(5))
    assert len(signatures) == len(six)
    projections = {}
    for i, j in combinations(range(3), 2):
        values = {(s[i], s[j]) for s in signatures}
        assert values == set(product((1, 2), repeat=2))
        projections[LABELS[i] + LABELS[j]] = sorted(values)
    for m in six:
        old = signature(m)
        for h, target in six[m].items():
            assert signature(target) == tuple(3 - v if j == h else v for j, v in enumerate(old))
    fibers = []
    for a, b in product((1, 2), repeat=2):
        possible_c = sorted(s[2] for s in signatures if s[:2] == (a, b))
        assert possible_c == ([3 - a] if a == b else [1, 2])
        fibers.append({"g_AD": a, "g_BD": b, "possible_g_CD": possible_c})
    # Each two-coordinate view of hypothetical z=111 has a real endpoint
    # witness from the same x; no single endpoint satisfies all three.
    partial_witnesses = []
    for (i, j), word in zip(((0, 1), (0, 2), (1, 2)), ("ACB", "A", "B")):
        end = walk(six, x, word)[-1]
        assert signature(end)[i] == signature(end)[j] == 1
        partial_witnesses.append({"observed_coordinates": LABELS[i] + LABELS[j],
                                  "word": word, "actual_full_signature": signature(end)})
    # Algebraically consistent comparison triangle containing a forbidden state signature.
    raw_records = ((2, 2, 1), (1, 2, 1), (1, 1, 1))
    edges = [(0, 1), (1, 2), (0, 2)]
    deltas = [tuple(int(a != b) for a, b in zip(raw_records[i], raw_records[j])) for i, j in edges]
    assert all(deltas[0][j] ^ deltas[1][j] ^ deltas[2][j] == 0 for j in range(3))
    assert raw_records[-1] not in signatures
    interiors = (1, 2, 4, 5)
    distribution, fixed_orders = Counter(), []
    for order in permutations(interiors):
        values = [x] + [cycle[k] for k in order] + [y]
        word, marks = marked_state_visits(six, values)
        distribution[len(word)] += 1
        assert len(word) % 2 == 1
        fixed_orders.append({"interior_vertices": order, "minimum_operations": len(word),
                             "witness": word, "marked_positions": marks})
    assert distribution == Counter({7: 8, 9: 8, 11: 8})
    minimum_cover = shortest_covering_walk(six, x, y)
    assert len(minimum_cover) == 7
    explicit_cover = walk(six, x, "ACBACCA")
    assert explicit_cover[-1] == y and set(explicit_cover) == set(six)
    other_cover = walk(six, x, "BCABCCB")
    assert other_cover[-1] == y and set(other_cover) == set(six)
    assert "BCABCCB".count("A") == 1
    ambiguity = []
    for word, marks in (("ACB", {"x": 0, "u": 1, "v": 2, "y": 3}),
                        ("ACCCB", {"x": 0, "u": 3, "v": 2, "y": 5})):
        trace = walk(six, x, word)
        for record, m in {"x": x, "u": cycle[1], "v": cycle[2], "y": y}.items():
            assert trace[marks[record]] == m
        ambiguity.append({"word": word, "record_positions": marks,
                          "record_order": sorted(marks, key=marks.get),
                          "state_vertices": [cycle.index(m) for m in trace]})
    triples = {"six": all_triple_orders(six), "ten": all_triple_orders(ten)}
    assert sum(r["distinct_unordered_state_triples"] for r in triples.values()) == 140
    assert sum(r["realized_record_orders"] for r in triples.values()) == 840
    result = {
        "scope": "original six- and ten-state components; unknown gaps; unobserved returns allowed",
        "six_cycle": [{"vertex": k, "state": show(m), "signature_AD_BD_CD": signature(m)}
                      for k, m in enumerate(cycle)],
        "joint_signature": {"image": sorted(signatures), "excluded": forbidden,
                            "excluded_signatures_exist_as_frozen_matrices": [show(m) for m in frozen],
                            "pairwise_admissibility_projections": projections,
                            "conditional_fibers": fibers,
                            "hypothetical_111_partial_endpoint_witnesses": partial_witnesses,
                            "zero_XOR_but_forbidden_signature": {"records": raw_records,
                                                                 "edge_deltas": deltas}},
        "parity_gluing": parity_gluing_checks(),
        "four_record_joint_carrier_obstruction": four_record_carrier_obstruction(signatures),
        "occurrence_betweenness_gluing": occurrence_gluing_checks(six, cycle),
        "all_six_visits_force_five_event_pattern": all_state_visit_pattern_checks(six),
        "unordered_triple_observations": triples,
        "fixed_boundary_interior_orders": {"boundaries": [0, 3], "interiors": interiors,
                                           "all_orders": fixed_orders,
                                           "minimum_operation_count_distribution": dict(sorted(distribution.items())),
                                           "minimum_covering_operations": len(minimum_cover),
                                           "covering_witness": "ACBACCA",
                                           "other_covering_witness_without_two_As": "BCABCCB"},
        "same_readouts_different_record_order": ambiguity,
        "no_physical_time_identification": True,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

## Appendix B. Complete Deterministic Results

```json
{
  "all_six_visits_force_five_event_pattern": {
    "any_all_six_visit_counterexample": false,
    "avoiding_product_states_by_start": [
      114,
      114,
      114,
      114,
      114,
      114
    ],
    "maximum_distinct_states_visited_while_avoiding": 5,
    "patterns_as_subsequences": [
      "ABCAB",
      "ACBAC",
      "BACBA",
      "BCABC",
      "CABCA",
      "CBACB"
    ],
    "total_avoiding_product_states": 684
  },
  "fixed_boundary_interior_orders": {
    "all_orders": [
      {
        "interior_vertices": [
          1,
          2,
          4,
          5
        ],
        "marked_positions": [
          0,
          1,
          2,
          4,
          5,
          7
        ],
        "minimum_operations": 7,
        "witness": "ACBACCA"
      },
      {
        "interior_vertices": [
          1,
          2,
          5,
          4
        ],
        "marked_positions": [
          0,
          1,
          2,
          5,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "ACBACCA"
      },
      {
        "interior_vertices": [
          1,
          4,
          2,
          5
        ],
        "marked_positions": [
          0,
          1,
          4,
          6,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "AABCABBACCA"
      },
      {
        "interior_vertices": [
          1,
          4,
          5,
          2
        ],
        "marked_positions": [
          0,
          1,
          4,
          5,
          8,
          9
        ],
        "minimum_operations": 9,
        "witness": "AABCCBACB"
      },
      {
        "interior_vertices": [
          1,
          5,
          2,
          4
        ],
        "marked_positions": [
          0,
          1,
          3,
          6,
          8,
          9
        ],
        "minimum_operations": 9,
        "witness": "AABBACBAA"
      },
      {
        "interior_vertices": [
          1,
          5,
          4,
          2
        ],
        "marked_positions": [
          0,
          1,
          3,
          4,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "AABCABB"
      },
      {
        "interior_vertices": [
          2,
          1,
          4,
          5
        ],
        "marked_positions": [
          0,
          2,
          3,
          6,
          7,
          9
        ],
        "minimum_operations": 9,
        "witness": "ACCABCCCA"
      },
      {
        "interior_vertices": [
          2,
          1,
          5,
          4
        ],
        "marked_positions": [
          0,
          2,
          3,
          5,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "ACCABCA"
      },
      {
        "interior_vertices": [
          2,
          4,
          1,
          5
        ],
        "marked_positions": [
          0,
          2,
          4,
          7,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "ACBAABCABCA"
      },
      {
        "interior_vertices": [
          2,
          4,
          5,
          1
        ],
        "marked_positions": [
          0,
          2,
          4,
          5,
          7,
          9
        ],
        "minimum_operations": 9,
        "witness": "ACBACBACB"
      },
      {
        "interior_vertices": [
          2,
          5,
          1,
          4
        ],
        "marked_positions": [
          0,
          2,
          5,
          7,
          10,
          11
        ],
        "minimum_operations": 11,
        "witness": "ACBACBAABCA"
      },
      {
        "interior_vertices": [
          2,
          5,
          4,
          1
        ],
        "marked_positions": [
          0,
          2,
          5,
          6,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "ACBACCABCCB"
      },
      {
        "interior_vertices": [
          4,
          1,
          2,
          5
        ],
        "marked_positions": [
          0,
          2,
          5,
          6,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "BCABCCBACCA"
      },
      {
        "interior_vertices": [
          4,
          1,
          5,
          2
        ],
        "marked_positions": [
          0,
          2,
          5,
          7,
          10,
          11
        ],
        "minimum_operations": 11,
        "witness": "BCABCABBACB"
      },
      {
        "interior_vertices": [
          4,
          2,
          1,
          5
        ],
        "marked_positions": [
          0,
          2,
          4,
          5,
          7,
          9
        ],
        "minimum_operations": 9,
        "witness": "BCABCABCA"
      },
      {
        "interior_vertices": [
          4,
          2,
          5,
          1
        ],
        "marked_positions": [
          0,
          2,
          4,
          7,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "BCABBACBACB"
      },
      {
        "interior_vertices": [
          4,
          5,
          1,
          2
        ],
        "marked_positions": [
          0,
          2,
          3,
          5,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "BCCBACB"
      },
      {
        "interior_vertices": [
          4,
          5,
          2,
          1
        ],
        "marked_positions": [
          0,
          2,
          3,
          6,
          7,
          9
        ],
        "minimum_operations": 9,
        "witness": "BCCBACCCB"
      },
      {
        "interior_vertices": [
          5,
          1,
          2,
          4
        ],
        "marked_positions": [
          0,
          1,
          3,
          4,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "BBACBAA"
      },
      {
        "interior_vertices": [
          5,
          1,
          4,
          2
        ],
        "marked_positions": [
          0,
          1,
          3,
          6,
          8,
          9
        ],
        "minimum_operations": 9,
        "witness": "BBAABCABB"
      },
      {
        "interior_vertices": [
          5,
          2,
          1,
          4
        ],
        "marked_positions": [
          0,
          1,
          4,
          5,
          8,
          9
        ],
        "minimum_operations": 9,
        "witness": "BBACCABCA"
      },
      {
        "interior_vertices": [
          5,
          2,
          4,
          1
        ],
        "marked_positions": [
          0,
          1,
          4,
          6,
          9,
          11
        ],
        "minimum_operations": 11,
        "witness": "BBACBAABCCB"
      },
      {
        "interior_vertices": [
          5,
          4,
          1,
          2
        ],
        "marked_positions": [
          0,
          1,
          2,
          5,
          6,
          7
        ],
        "minimum_operations": 7,
        "witness": "BCABCCB"
      },
      {
        "interior_vertices": [
          5,
          4,
          2,
          1
        ],
        "marked_positions": [
          0,
          1,
          2,
          4,
          5,
          7
        ],
        "minimum_operations": 7,
        "witness": "BCABCCB"
      }
    ],
    "boundaries": [
      0,
      3
    ],
    "covering_witness": "ACBACCA",
    "interiors": [
      1,
      2,
      4,
      5
    ],
    "minimum_covering_operations": 7,
    "minimum_operation_count_distribution": {
      "7": 8,
      "9": 8,
      "11": 8
    },
    "other_covering_witness_without_two_As": "BCABCCB"
  },
  "four_record_joint_carrier_obstruction": {
    "carrier_assignment_counts": {
      "1": {
        "joint_assignments_per_subfamily": 6,
        "subfamilies": 4
      },
      "2": {
        "joint_assignments_per_subfamily": 4,
        "subfamilies": 6
      },
      "3": {
        "joint_assignments_per_subfamily": 2,
        "subfamilies": 4
      },
      "4": {
        "joint_assignments_per_subfamily": 0,
        "subfamilies": 1
      }
    },
    "cycle_XOR_consistent": true,
    "full_four_record_assignment_exists": false,
    "relative_potentials": [
      [
        0,
        0,
        0
      ],
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ]
  },
  "joint_signature": {
    "conditional_fibers": [
      {
        "g_AD": 1,
        "g_BD": 1,
        "possible_g_CD": [
          2
        ]
      },
      {
        "g_AD": 1,
        "g_BD": 2,
        "possible_g_CD": [
          1,
          2
        ]
      },
      {
        "g_AD": 2,
        "g_BD": 1,
        "possible_g_CD": [
          1,
          2
        ]
      },
      {
        "g_AD": 2,
        "g_BD": 2,
        "possible_g_CD": [
          1
        ]
      }
    ],
    "excluded": [
      [
        1,
        1,
        1
      ],
      [
        2,
        2,
        2
      ]
    ],
    "excluded_signatures_exist_as_frozen_matrices": [
      [
        "456",
        "456",
        "456",
        "124",
        "356"
      ],
      [
        "123",
        "123",
        "123",
        "124",
        "356"
      ]
    ],
    "hypothetical_111_partial_endpoint_witnesses": [
      {
        "actual_full_signature": [
          1,
          1,
          2
        ],
        "observed_coordinates": "AB",
        "word": "ACB"
      },
      {
        "actual_full_signature": [
          1,
          2,
          1
        ],
        "observed_coordinates": "AC",
        "word": "A"
      },
      {
        "actual_full_signature": [
          2,
          1,
          1
        ],
        "observed_coordinates": "BC",
        "word": "B"
      }
    ],
    "image": [
      [
        1,
        1,
        2
      ],
      [
        1,
        2,
        1
      ],
      [
        1,
        2,
        2
      ],
      [
        2,
        1,
        1
      ],
      [
        2,
        1,
        2
      ],
      [
        2,
        2,
        1
      ]
    ],
    "pairwise_admissibility_projections": {
      "AB": [
        [
          1,
          1
        ],
        [
          1,
          2
        ],
        [
          2,
          1
        ],
        [
          2,
          2
        ]
      ],
      "AC": [
        [
          1,
          1
        ],
        [
          1,
          2
        ],
        [
          2,
          1
        ],
        [
          2,
          2
        ]
      ],
      "BC": [
        [
          1,
          1
        ],
        [
          1,
          2
        ],
        [
          2,
          1
        ],
        [
          2,
          2
        ]
      ]
    },
    "zero_XOR_but_forbidden_signature": {
      "edge_deltas": [
        [
          1,
          0,
          0
        ],
        [
          0,
          1,
          0
        ],
        [
          1,
          1,
          0
        ]
      ],
      "records": [
        [
          2,
          2,
          1
        ],
        [
          1,
          2,
          1
        ],
        [
          1,
          1,
          1
        ]
      ]
    }
  },
  "no_physical_time_identification": true,
  "occurrence_betweenness_gluing": {
    "betweenness_constraints": [
      [
        "a",
        "c",
        "b"
      ],
      [
        "c",
        "b",
        "a_star"
      ],
      [
        "b",
        "a_star",
        "c_star"
      ]
    ],
    "compatible_orders": [
      [
        "a",
        "c",
        "b",
        "a_star",
        "c_star"
      ],
      [
        "c_star",
        "a_star",
        "b",
        "c",
        "a"
      ]
    ],
    "concrete_complete_witness": "ACBAC",
    "opaque_occurrence_ids": [
      "a",
      "c",
      "b",
      "a_star",
      "c_star"
    ],
    "order_counts_after_each_constraint": [
      120,
      40,
      10,
      2
    ],
    "shared_C_identity_split": {
      "all_embedded_in_original_histories": true,
      "compatible_orders": 18,
      "distinct_occurrences": 6
    },
    "type_collapsed_orders": 0
  },
  "parity_gluing": {
    "all_complementary_triangle": "inconsistent",
    "complete_graph_checks": [
      {
        "all_edge_assignments": 8,
        "comparison_edges": 3,
        "consistent": 4,
        "inconsistent": 4,
        "records": 3
      },
      {
        "all_edge_assignments": 64,
        "comparison_edges": 6,
        "consistent": 8,
        "inconsistent": 56,
        "records": 4
      },
      {
        "all_edge_assignments": 1024,
        "comparison_edges": 10,
        "consistent": 16,
        "inconsistent": 1008,
        "records": 5
      }
    ],
    "two_disconnected_edges": {
      "edge_assignments": 4,
      "solutions_after_one_anchor": 2,
      "solutions_after_two_anchors": 1,
      "solutions_per_assignment": 4
    }
  },
  "same_readouts_different_record_order": [
    {
      "record_order": [
        "x",
        "u",
        "v",
        "y"
      ],
      "record_positions": {
        "u": 1,
        "v": 2,
        "x": 0,
        "y": 3
      },
      "state_vertices": [
        0,
        1,
        2,
        3
      ],
      "word": "ACB"
    },
    {
      "record_order": [
        "x",
        "v",
        "u",
        "y"
      ],
      "record_positions": {
        "u": 3,
        "v": 2,
        "x": 0,
        "y": 5
      },
      "state_vertices": [
        0,
        1,
        2,
        1,
        2,
        3
      ],
      "word": "ACCCB"
    }
  ],
  "scope": "original six- and ten-state components; unknown gaps; unobserved returns allowed",
  "six_cycle": [
    {
      "signature_AD_BD_CD": [
        2,
        2,
        1
      ],
      "state": [
        "123",
        "123",
        "456",
        "124",
        "356"
      ],
      "vertex": 0
    },
    {
      "signature_AD_BD_CD": [
        1,
        2,
        1
      ],
      "state": [
        "123",
        "456",
        "123",
        "356",
        "124"
      ],
      "vertex": 1
    },
    {
      "signature_AD_BD_CD": [
        1,
        2,
        2
      ],
      "state": [
        "456",
        "123",
        "123",
        "124",
        "356"
      ],
      "vertex": 2
    },
    {
      "signature_AD_BD_CD": [
        1,
        1,
        2
      ],
      "state": [
        "123",
        "123",
        "456",
        "356",
        "124"
      ],
      "vertex": 3
    },
    {
      "signature_AD_BD_CD": [
        2,
        1,
        2
      ],
      "state": [
        "123",
        "456",
        "123",
        "124",
        "356"
      ],
      "vertex": 4
    },
    {
      "signature_AD_BD_CD": [
        2,
        1,
        1
      ],
      "state": [
        "456",
        "123",
        "123",
        "356",
        "124"
      ],
      "vertex": 5
    }
  ],
  "unordered_triple_observations": {
    "six": {
      "distinct_unordered_state_triples": 20,
      "each_candidate_middle_occurs_in_orders": 2,
      "equal_value_three_record_witness": {
        "marked_positions": [
          0,
          2,
          4
        ],
        "word": "AAAA"
      },
      "realized_record_orders": 120
    },
    "ten": {
      "distinct_unordered_state_triples": 120,
      "each_candidate_middle_occurs_in_orders": 2,
      "equal_value_three_record_witness": {
        "marked_positions": [
          0,
          2,
          4
        ],
        "word": "AAAA"
      },
      "realized_record_orders": 720
    }
  }
}
```
