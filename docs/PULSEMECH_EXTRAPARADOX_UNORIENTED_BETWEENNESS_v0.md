# Extraparadoxon: Necessary Betweenness without Preset Endpoint Orientation

**Date:** 14 December 2026  
**Version:** v0  
**Status:** non-normative mathematical continuation in the unchanged named two-sheet model.

```text
document_role: supporting_research_followup
language: en
model_scope: original_named_two_sheet_finite_relation_model
intervening_operation_count: not_supplied
earlier_endpoint: not_supplied
physical_time_correspondence: open
authority_effect: none
```

## 1. Question and Main Result

The [unknown-gap participation note][unknown] inferred necessary participation from relational observations without supplying the number of intervening operations. This continuation also removes the preset roles of initial and final observation. The two complete, persistently named endpoint states are retained as an **unordered pair**.

**A necessary internal relation survives this removal.** For the established six-state example, every finite admissible history connecting the two observations contains a contiguous block

$$
\boxed{A\,C^{2k+1}\,B\quad\text{or}\quad B\,C^{2k+1}\,A,\qquad k\ge0.}
$$

Here letters denote executions of the original operations, and a power denotes repeated consecutive executions. The block is unchanged in meaning when a history is reversed. Its occurrence does not require choosing which observation happened earlier. Immediate reversals and arbitrarily long detours remain allowed.

This strengthens the already established internal-C result: at least one **odd consecutive run of C operations** must lie directly between an A operation and a B operation. It does not force the adjacent three-letter word ACB or BCA, identify the actual intermediate states, or determine the full history.

Every C occurrence also lies between some A occurrence and some B occurrence, allowing intervening operations and allowing different flanking occurrences for different Cs.

The same original rule admits each history's reversal. The unordered endpoint observations therefore do not determine their actual chronological orientation. This is a question-specific insufficiency result for the observations, not a proof that time as consequence is impossible or must be irreversible.

## 2. Scope and Observation Conditions

The observations must refer to an execution of the original mechanism with the same six-element partner universe and persistent second-sheet labels. Two compatible static snapshots alone do not prove that an actual connecting execution occurred. The theorem quantifies over all finite connecting executions if the observations bound one.

Only the earlier/later roles are withheld. The endpoint identities and their readouts remain distinguishable. In particular, changing from an ordered to an unordered pair does not identify two different matrices or permit independent renaming of their columns.

The rule already provides elementary operations and their admissible composition. A history consequently has occurrence positions. This investigation removes the supplied orientation of the observed boundaries; it does not claim to derive all notions of succession from an order-free foundation.

No additional physical state, memory, weight, operation-selection rule, probability distribution, clock, duration, or ban on immediate reversals is introduced. Finite automata used for verification annotate candidate histories only.

## 3. Original Mechanism

Use the [merged research checkpoint][checkpoint] with first-sheet universe \(F=\{1,2,3,4,5,6\}\), second-sheet labels \(L=\{A,B,C,D,E\}\), and three-element partner sets \(M_j\subset F\).

Operation \(T_h\) retains column h and complements every other column in F. It is admissible exactly when the four changing columns cover every first-sheet element twice:

$$
\sum_{j\ne h}M_{ij}=2\quad\text{for every }i\in F.
$$

The inverse is admissible and \(T_h^2\) is the identity. Write \(P(M)\) for the currently admissible labels and

$$
g_{ij}(M)=|M_i\cap M_j|.
$$

The first-sheet measurement \(MM^{\mathsf T}\) remains unchanged by every admissible operation. Indeed, each row in the four changing columns has sum two, so complementing both rows preserves their inner product: the correction is \(4-2-2=0\). Thus a second-sheet overlap difference may be invisible to this complete first-sheet pairwise measurement.

For distinct labels i,j, direct set arithmetic gives

$$
g_{ij}(T_hM)=
\begin{cases}
3-g_{ij}(M),& h\in\{i,j\},\\
g_{ij}(M),& h\notin\{i,j\}.
\end{cases}
$$

If exactly one of two size-three subsets is complemented, its overlap with the other becomes 3-g. If both are complemented, their overlap stays g because the universe has size six. Repetition therefore makes a complementary endpoint overlap equivalent to an odd combined execution count for those two labels. This statement is symmetric in the endpoint observations.

The symbol \(N_h\) denotes the number of executions of \(T_h\), whose retained column is h. It does not count how many times column h changes. Word length and occurrence counts are proof quantities; no physical duration is assigned to them.

## 4. The Complete Six-State Example

Retain the two observations

$$
x=(123,123,456,124,356),\qquad
y=(123,123,456,356,124),
$$

where 123 abbreviates \(\{1,2,3\}\). The graph generated by the original rule is the following cycle. Every displayed edge is traversable in both directions.

```mermaid
flowchart TD
  X["x: AB, g_CD = 1"] ---|A| U["v1: AC, g_CD = 1"]
  U ---|C| V["v2: BC, g_CD = 2"]
  V ---|B| Y["y: AB, g_CD = 2"]
  X ---|B| W["v5: BC, g_CD = 1"]
  W ---|C| Z["v4: AC, g_CD = 2"]
  Z ---|A| Y
```

The layout is an adjacency diagram, not a spatial or temporal coordinate system. Its exact states are:

| Vertex | Columns A, B, C, D, E | Admissible labels | C-D overlap |
|---|---|---|---:|
| v0 = x | 123, 123, 456, 124, 356 | AB | 1 |
| v1 | 123, 456, 123, 356, 124 | AC | 1 |
| v2 | 456, 123, 123, 124, 356 | BC | 2 |
| v3 = y | 123, 123, 456, 356, 124 | AB | 2 |
| v4 | 123, 456, 123, 124, 356 | AC | 2 |
| v5 | 456, 123, 123, 356, 124 | BC | 1 |

D and E never execute in this component. The C-D overlap is 1 at x and 2 at y. The overlap theorem thus forces \(N_C\) to be odd. Since C is unavailable at both observations, no C execution can be the first or the last operation of a connecting history. All C executions are strictly internal.

The same argument with A-D and B-D overlaps, which both change between 2 and 1, gives

$$
\boxed{N_A\equiv N_B\equiv N_C\equiv1\pmod2.}
$$

These are parity and participation conclusions, not a supplied operation count.

### A direction-independent separation certificate

For a proof alternative, omit the C-labelled edges when asking which histories could avoid C. The remaining graph has two components:

$$
\{v_5,v_0,v_1\}\quad\text{and}\quad\{v_2,v_3,v_4\}.
$$

They have constant C-D overlaps 1 and 2, respectively. All and only C-labelled edges cross between them. The observations belong to different components, so every connecting walk crosses this separation an odd number of times.

Omitting edges here is a logical test of avoidance under the original rule. It is not a new operating rule, an intervention performed on the system, or the Workshop's operational-dimension ablation experiment.

## 5. Exact Excursion Grammar and Necessary Middle Block

Consider any candidate history connecting the unordered boundary set \(\{x,y\}\). For the proof only, read it from either endpoint and split it at consecutive visits to this set. A segment between consecutive boundary visits is an excursion. It contains no boundary vertex internally.

Removing x and y leaves two disjoint C-labelled edges. An excursion therefore opens with A or B, performs zero or more consecutive Cs, and closes with A or B. Direct inspection of the original graph gives **all and only** these possibilities:

| Excursion type | Exact words, for \(k\ge0\) | Boundary outcome |
|---|---|---|
| Even C-run, opening A | \(A C^{2k} A\) | Same boundary |
| Even C-run, opening B | \(B C^{2k} B\) | Same boundary |
| Odd C-run, opening A | \(A C^{2k+1} B\) | Other boundary |
| Odd C-run, opening B | \(B C^{2k+1} A\) | Other boundary |

For k=0 the even-run cases are AA and BB. Consecutive excursions share their boundary state, but their operation words do not overlap. Any finite concatenation of these excursions is admissible from either boundary. It reaches the other boundary exactly when the number of odd-run excursions is odd.

**Theorem.** Every connecting history has an odd, hence positive, number of transfer excursions. It therefore contains \(A C^{2k+1} B\) or \(B C^{2k+1} A\) as a contiguous block for some \(k\ge0\).

**Proof.** Each even-run excursion returns to its starting boundary; each odd-run excursion switches boundaries. Ending at the other boundary requires an odd number of switches. This is unaffected by reversing the complete history or any return excursion. No detour has been discarded. ∎

The segmentation is a proof about each complete candidate history. Two snapshots do not reveal its actual excursion list, number of returns, transfer count, or C-run lengths.

### Equivalent local proof

Every maximal consecutive C-run has immediately adjacent A/B operations on both sides because C is unavailable at the boundaries. A run entered through A starts at availability AC. Every C exchanges AC and BC. An odd run must therefore exit through B, whereas an even run exits through A. Entry through B is symmetric. Since the total C count is odd, at least one C-run is odd.

### Every C occurrence has A and B on opposite sides

Fix any C occurrence in a connecting history. The first and last operations lie in AB, so there is an A/B occurrence on each side of the selected C. Both A and B occur somewhere because their counts are odd. The nonempty sets of A/B labels occurring on the two sides therefore have union AB. One can choose different labels from opposite sides, proving that this C lies between some A occurrence and some B occurrence.

This does not require a fixed pair of flanking occurrences to enclose all Cs, and the flanks need not be adjacent to the selected C.

### Counterexamples that delimit the claim

All words below start at x and obey the original rule, with immediate reversals allowed.

| Word | Endpoint | What it establishes |
|---|---|---|
| ACB | y | Shortest witness through v1 and v2 |
| BCA | y | Another shortest witness, through v5 and v4 |
| ACCCB | y | No adjacent literal ACB or BCA is required; the odd C-run can have length three |
| ACCABCA | y | An even C-run can have A on both sides before a later odd run; not every C-run has different flanks |
| ACBAA | y | The first and last operations of the whole history may both be A |
| ACCA | x | C can occur twice while the complete state returns |

The shortest witnesses are internally vertex-disjoint and edge-disjoint. Consequently, the necessary relational participation does not select one particular intermediate matrix or one particular C edge.

## 6. General Criteria for Unavoidable Participation and Strictly Internal Participation

Let \(\Gamma\) be a finite undirected graph generated by the reversible mechanism, with operation labels on its edges. For a label group H, write \(\Gamma-H\) for the graph omitting every edge whose label belongs to H. Vertices are retained, including isolated ones. Let \(N(x)\) denote the neighbors of x in the original graph.

For distinct endpoint states x and y:

$$
\boxed{\text{Every connecting walk uses H}
\iff x,y\text{ lie in different components of }\Gamma-H.}
$$

Here "uses H" means that at least one label in H occurs. It does not require every member of H to occur.

Define a **strictly internal operation occurrence** to be an edge occurrence other than the first or the last edge of the walk. Walks of length one or two have no such occurrence. Then:

$$
\boxed{
\begin{aligned}
&\text{Every connecting walk uses H strictly internally}\\
&\iff y\notin N(x)\ \text{and no component of }\Gamma-H\\
&\hspace{35mm}\text{meets both }N(x)\text{ and }N(y).
\end{aligned}}
$$

**Proof.** A one-edge walk is an immediate counterexample to forced internal participation. Every longer walk without an internal H occurrence has a first edge x-a, a middle walk in \(\Gamma-H\), and a last edge b-y. Such a walk exists exactly when some component of \(\Gamma-H\) contains a neighbor a of x and a neighbor b of y. The middle walk may have length zero, so a=b correctly includes two-edge counterexamples. The converse follows by concatenating these three pieces. ∎

Both criteria are symmetric in the endpoint observations and quantify over all finite walks, including repeated vertices and immediate reversals. The second criterion is more general than merely requiring H to be unavailable at both endpoints.

## 7. Complete Classification in the Two Representative Components

The checker regenerates the established six- and ten-state components directly from row coverage. This continuation concerns these two complete named components: 16 states, 21 undirected edges, and **60 distinct unordered endpoint pairs**. It does not rerun or expand the previously reported enumeration of the entire 3,200,000-state named model.

An unavoidable group is **minimal** when none of its proper subgroups is unavoidable. Minimality is by set inclusion, not cardinality alone.

| Component | Shortest distance | Unordered pairs | Minimal unavoidable participation groups per pair | Minimal strictly internal groups per pair |
|---|---:|---:|---|---|
| Six-state | 1 | 6 | 1 singleton | None |
| Six-state | 2 | 6 | 2 singletons | None |
| Six-state | 3 | 3 | 3 singletons | 1 singleton |
| Ten-state | 1 | 15 | 4 two-label groups | None |
| Ten-state | 2 | 30 | 6 two-label groups | None |

In the six-state component, the three opposite pairs have identical availability at their two boundaries. The required internal label is the other active label:

| Common boundary availability | Required strictly internal label |
|---|---|
| AB | C |
| AC | B |
| BC | A |

The odd-run theorem applies to each of these pairs with the corresponding relabeling. All other six-state endpoint pairs have a one- or two-operation witness and hence no universally required strictly internal operation or group.

There are 27 minimal participation-group incidences across the six-state pairs and 240 across the ten-state pairs. Exactly three endpoint/group incidences are minimal strictly internal requirements. Including nonminimal groups containing the forced singleton gives 12 internal-group incidences, all in the six-state component.

### Ten-state participation without an individually forced operation

In the ten-state component, a state is identified by its three-element availability set \(P\subset L\). Two states are adjacent exactly when their availability sets intersect in one label; that label is the executed operation. Every distinct pair has distance at most two.

For a pair of labels i,j, define the already observable membership relation

$$
q_{ij}(P)=\mathbf1_{i\in P}\mathbin\oplus\mathbf1_{j\in P}.
$$

Deleting the i- and j-labelled edges gives exactly two components: four vertices with \(q_{ij}=0\), and six vertices with \(q_{ij}=1\). Their existing column overlaps are respectively \(g_{ij}=3\) and \(g_{ij}=0\). All and only i/j-labelled edges cross this separation. The four-vertex component is a three-leaf star; the six-vertex component is a cycle. These are graph descriptions, not added mechanisms.

Each pair-label separation places 24 unordered endpoint pairs on opposite sides. Ten possible label pairs give 240 incidences. Removing just one label leaves the graph connected, so no individual operation is compulsory for any distinct endpoint pair.

More explicitly, for endpoint availability sets P and Q, put \(E=P\triangle Q\). The minimal unavoidable groups are precisely the pairs \(\{i,j\}\) with \(i\in E\) and \(j\notin E\). When \(|P\cap Q|=1\), E has size four and there are four such groups. When \(|P\cap Q|=2\), E has size two and there are six.

These are unavoidable participation relations, but no group is forced **strictly internally**: every pair has a history with at most two operations, leaving no internal occurrence at all. For example, ABC and ABD can be connected by CD as well as by AEB. The latter has internal E, but the former shows that internal E is not necessary.

### No individually unavoidable edge or intermediate state

Both component graphs stay connected after deletion of any one edge, and after deletion of any one vertex. Therefore no distinct endpoint pair requires a particular edge or a particular non-endpoint vertex. An unavoidable operation label, label group, or between-occurrences relation must not be identified with one particular microscopic route.

## 8. What Unoriented Observations Cannot Decide

For a finite admissible history

$$
\gamma=(x_0,h_1,x_1,\ldots,h_n,x_n),
$$

its reversal

$$
R\gamma=(x_n,h_n,x_{n-1},\ldots,h_1,x_0)
$$

is also admissible. It preserves the unordered endpoints, all endpoint readouts and identities, operation counts, participation sets, and occurrence betweenness after reversal. For distinct endpoints it has the opposite earlier/later assignment.

Let the supplied representation be

$$
\mathcal D(\gamma)=(\Gamma,\{x_0,x_n\}).
$$

Then \(\mathcal D(\gamma)=\mathcal D(R\gamma)\), while the question "which observed endpoint occurred first?" has different answers in the two histories. That answer is consequently not identifiable from \(\mathcal D\) alone.

This requires no graph automorphism exchanging the two states. Reversing a history does not rename its matrices, exchange their column identities, or erase their different overlap values. Choosing "overlap 1 comes first" is a possible mathematical convention, but it does not establish which observation actually came first.

In the project's RVE terminology, the observation representation supports necessary participation and betweenness while remaining insufficient for this chronological-orientation question. Its adequacy depends on the question being asked. Insufficiency for orientation does not erase the supported internal constraint.

This does not determine the complete history, the number of its operations, a duration, an irreversible arrow, or a physical extraparadoxon correspondence. It also does not exclude other relational accounts of time.

## 9. Connection to Time as Consequence

The repository's [Time as Consequence specification][time] is explicitly a non-normative operational proposal. It relates time to ordering reconstructed from identifiable, comparable records and to the conditions of creating and comparing those records. It does not require a supplied global time coordinate. The [research checkpoint][checkpoint] keeps the mapping from the two-sheet mechanism to that time concept open.

The result here provides a specific, limited bridge for investigation: **an observed relational difference forces a middle-occurrence constraint under the original mechanism, even after the earlier/later roles of the observations have been removed.** This is an ordering-related consequence of the mechanism and boundary data. Its truth does not depend on a supplied clock, history length, selected operation policy, or preferred direction of traversal.

Three levels must remain separate:

| Question | Result in this investigation |
|---|---|
| Must an operation occur strictly internally, with operations on both sides? | Yes, for the three opposite six-state pairs; the internal-label and odd-run constraints are proved |
| Which observation is earlier? | Not determined by the unordered observations and reversible rule |
| Is this the project's physical time-as-consequence mechanism? | Not established; the record interpretation and physical correspondence remain open |

The first level is meaningful even without the second. Irreversibility is not imposed as the admission criterion for time as consequence. Conversely, an orientation-free betweenness theorem alone is not a derivation of physical time.

The existing mechanism already assumes composable operations. What has been derived is the specific necessary participation and betweenness within compatible compositions, not succession itself without premises. Observation access, identity preservation, and binding both observations to the same execution are also premises, not consequences of the finite graph proof.

The result uses "dimension" in no new spatial or coordinate sense. It does not by itself constitute a complete Workshop operational-dimension opening test. The next investigation can ask whether independently obtainable relational consequences constrain a common comparison order across more observations, while distinguishing whatever ordering the observation protocol supplies from whatever ordering the mechanism forces.

## 10. Verification and Reproduction

The self-contained standard-library Python program in Appendix A generates both original components from row coverage. Appendix B contains its full deterministic JSON output, including every distinct unordered endpoint pair and its minimal necessary groups.

The checks cover:

- 16 generated states and 42 directed admissible edges, including each edge's admissible inverse and every pair-overlap update;
- all 60 distinct unordered endpoint pairs;
- all 1,500 endpoint/active-label-group questions;
- 3,000 independent oriented finite-product checks of the strictly internal avoidance criterion, using both directions for every question;
- all ten pair-label separations in the ten-state component;
- all 21 individual-edge and 16 individual-vertex deletions for connectivity;
- the odd-C-block theorem through exhaustive pattern-avoidance product reachability in both directions, with seven reachable avoiding-product states in each case and no target;
- the exact excursion grammar through a ten-state reachable graph/parser product, checking agreement of enabled labels and successors;
- explicit counterexamples and their valid reversals.

For absence claims, the finite products are exhausted to closure. Avoidable cases may terminate as soon as a complete avoiding witness is found. Neither procedure samples histories up to a chosen operation count. The cut proofs and exact excursion grammar explain why the statements hold for arbitrarily long finite histories.

The full previous 42,504/3,200,000 enumeration is not repeated by this checker. The scope of the present classification is exactly the two generated components. The all-walk proofs for the displayed six-state endpoints and general cut criteria do not rely on treating a finite list of short histories as exhaustive.

To reproduce, save Appendix A as `unoriented_betweenness_check.py` and run:

```sh
python3 unoriented_betweenness_check.py > unoriented_betweenness_results.json
```

The result should match Appendix B byte for byte, using UTF-8 and LF newlines. Artifact byte counts and SHA-256 values are recorded immediately before the appendices.

## References

- [Merged research checkpoint][checkpoint], repository commit `ba4d2e1878968fc9ff37fcc5872f671e25645a21`, blob `cd43c72dbecec5441e977345b0e0185aa8f40429`.
- [Time as Consequence v0.1][time], same commit, blob `8e04db396329b3a6dcfd093b2ecbcd5a07e43c42`.
- [Unknown-gap participation continuation][unknown], companion research note dated 14 December 2026; its complete checker and output are embedded in that note.

[checkpoint]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[time]: https://github.com/HKati/pulse-release-gates-0.1/blob/ba4d2e1878968fc9ff37fcc5872f671e25645a21/docs/time_as_consequence_v0_1.md
[unknown]: PULSEMECH_EXTRAPARADOX_UNKNOWN_GAP_PARTICIPATION_v0.md

## Artifact Integrity

| Artifact | UTF-8 bytes | SHA-256 |
|---|---:|---|
| `unoriented_betweenness_check.py` | 14574 | `3ca21693bd1593dd244dec156d5e870f0fee9d63f51e91defff546c9351a3973` |
| `unoriented_betweenness_results.json` | 25658 | `2d3a181b1751ef5cc520a2847868474d88fe44b27c6cbe65fe04fb97b2c8994e` |

## Appendix A. Complete Verification Program

```python
#!/usr/bin/env python3
"""Unoriented boundary constraints in the unchanged two-sheet model.

Graphs are generated from the original row-coverage rule. All-walk claims
use cuts or exhaustive finite products, not a path-length cutoff. Automaton
variables are proof annotations, never additional physical model state.
"""

from collections import Counter, deque
from itertools import combinations
import json

LABELS = "ABCDE"
FULL = 63


def parse(text):
    return tuple(sum(1 << (int(c) - 1) for c in t) for t in text.split())


def show(m):
    return ["".join(str(i + 1) for i in range(6) if c & (1 << i)) for c in m]


def labels(mask):
    return "".join(h for j, h in enumerate(LABELS) if mask & (1 << j))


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
    return graph


def available(graph, m):
    return sum(1 << h for h in graph[m])


def overlap(m, i, j):
    return (m[i] & m[j]).bit_count()


def parts(graph, forbidden=0, omit_vertex=None, omit_edge=None):
    remaining = set(graph) - {omit_vertex}
    result = []
    while remaining:
        start = min(remaining)
        found, queue = {start}, deque([start])
        remaining.remove(start)
        while queue:
            m = queue.popleft()
            for h, target in graph[m].items():
                if forbidden & (1 << h) or target == omit_vertex:
                    continue
                if omit_edge == frozenset((m, target)):
                    continue
                if target not in found:
                    found.add(target)
                    remaining.remove(target)
                    queue.append(target)
        result.append(found)
    return result


def distance(graph, x, y):
    queue, seen = deque([(x, 0)]), {x}
    while queue:
        m, n = queue.popleft()
        if m == y:
            return n
        for target in graph[m].values():
            if target not in seen:
                seen.add(target)
                queue.append((target, n + 1))
    raise AssertionError("Disconnected component")


def minimal_masks(masks):
    return sorted(h for h in masks if not any(k != h and k & h == k for k in masks))


def interior_avoiding_witness(graph, x, y, forbidden):
    """Finite product for walks whose edges other than first/last avoid H."""
    initial = (x, -1, 0)
    queue, words = deque([initial]), {initial: ""}
    while queue:
        m, last, stage = queue.popleft()
        word = words[(m, last, stage)]
        if m == y and stage:
            return word
        if stage == 2 and forbidden & (1 << last):
            continue  # Appending would make the forbidden last edge internal.
        for h, target in graph[m].items():
            nxt = (target, h, min(stage + 1, 2))
            if nxt not in words:
                words[nxt] = word + LABELS[h]
                queue.append(nxt)
    return None


def analyze(name, graph, expected_vertices, expected_edges):
    states = sorted(graph)
    assert len(states) == expected_vertices
    assert sum(map(len, graph.values())) == 2 * expected_edges
    active = 0
    for m in states:
        active |= available(graph, m)
        for h, target in graph[m].items():
            assert graph[target][h] == m
            for i, j in combinations(range(5), 2):
                old = overlap(m, i, j)
                assert overlap(target, i, j) == (3 - old if h in (i, j) else old)
    groups = [h for h in range(1, 32) if h & ~active == 0]
    cut_parts = {h: parts(graph, h) for h in groups}
    buckets = {}
    pair_rows = []
    questions = unavoidable_total = internal_total = 0
    for x, y in combinations(states, 2):
        d = distance(graph, x, y)
        necessary, internal = [], []
        nx, ny = set(graph[x].values()), set(graph[y].values())
        for h in groups:
            components = cut_parts[h]
            must_use = not any(x in part and y in part for part in components)
            must_internal = y not in nx and not any(part & nx and part & ny for part in components)
            assert must_internal == (interior_avoiding_witness(graph, x, y, h) is None)
            assert must_internal == (interior_avoiding_witness(graph, y, x, h) is None)
            if must_use:
                necessary.append(h)
            if must_internal:
                internal.append(h)
            questions += 1
        minimal = minimal_masks(necessary)
        min_internal = minimal_masks(internal)
        unavoidable_total += len(necessary)
        internal_total += len(internal)
        if name == "six":
            assert len(minimal) == d and all(h.bit_count() == 1 for h in minimal)
            assert len(min_internal) == int(d == 3)
            if d == 3:
                assert available(graph, x) == available(graph, y)
                assert min_internal == [active & ~available(graph, x)]
        else:
            assert d in (1, 2) and not internal
            assert len(minimal) == (4 if d == 1 else 6)
            e = available(graph, x) ^ available(graph, y)
            expected = [(1 << i) | (1 << j) for i in range(5) for j in range(5)
                        if e & (1 << i) and not e & (1 << j)]
            assert minimal == sorted(expected)
        key = (d, len(minimal), len(min_internal))
        buckets[key] = buckets.get(key, 0) + 1
        pair_rows.append({"x": states.index(x), "y": states.index(y), "distance": d,
                          "minimal_required_groups": list(map(labels, minimal)),
                          "minimal_internal_groups": list(map(labels, min_internal))})
    edges = {frozenset((m, t)) for m in graph for t in graph[m].values()}
    assert len(edges) == expected_edges
    assert all(len(parts(graph, omit_edge=e)) == 1 for e in edges)
    assert all(len(parts(graph, omit_vertex=m)) == 1 for m in states)
    return {
        "vertices": len(states), "undirected_edges": len(edges), "active_labels": labels(active),
        "distinct_unordered_endpoint_pairs": len(pair_rows), "pair_group_questions": questions,
        "oriented_interior_product_checks": 2 * questions,
        "required_group_incidences": unavoidable_total,
        "minimal_required_group_incidences": sum(len(p["minimal_required_groups"]) for p in pair_rows),
        "internal_group_incidences": internal_total,
        "minimal_internal_group_incidences": sum(len(p["minimal_internal_groups"]) for p in pair_rows),
        "classification": [{"distance": d, "pairs": count, "minimal_required_groups_per_pair": a,
                            "minimal_internal_groups_per_pair": b}
                           for (d, a, b), count in sorted(buckets.items())],
        "states": [show(m) for m in states], "endpoint_pairs": pair_rows,
        "single_edge_deletions_connected": len(edges), "single_vertex_deletions_connected": len(states),
    }


def walk(graph, start, word):
    m, trace = start, [start]
    for label in word:
        h = LABELS.index(label)
        assert h in graph[m], (show(m), word, label)
        m = graph[m][h]
        trace.append(m)
    return m, trace


def avoiding_odd_block(graph, x, y):
    """Exhaust walks avoiding A C^(odd) B and B C^(odd) A as substrings."""
    initial = (x, -1, 0)
    queue, seen = deque([initial]), {initial}
    while queue:
        m, anchor, parity = queue.popleft()
        assert m != y
        for h, target in graph[m].items():
            if h == 2:
                nxt = (target, anchor, parity ^ 1)
            else:
                assert h in (0, 1)
                if anchor != -1 and anchor != h and parity:
                    continue
                nxt = (target, h, 0)
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return len(seen)


def verify_excursion_grammar(graph, x, y):
    """Bisimulation with the exact boundary-excursion parser.

    Parser (side, opener, parity): opener=-1 is a boundary; otherwise it
    records the last boundary side, the opening A/B, and C-run parity.
    """
    initial = (x, 0, -1, 0)
    queue, seen = deque([initial]), {initial}
    while queue:
        m, side, opener, parity = queue.popleft()
        boundary = opener == -1
        if boundary:
            assert m == (x if side == 0 else y)
            predicted = {0, 1}
        else:
            assert m not in (x, y)
            predicted = {2, opener ^ parity}
        assert set(graph[m]) == predicted
        for h, target in graph[m].items():
            if boundary:
                nxt = (target, side, h, 0)
            elif h == 2:
                nxt = (target, side, opener, parity ^ 1)
            else:
                assert h == opener ^ parity
                nxt = (target, side ^ parity, -1, 0)
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    assert len(seen) == 10
    return len(seen)


def main():
    x = parse("123 123 456 124 356")
    y = parse("123 123 456 356 124")
    six = component(x)
    ten = component(parse("123 123 123 456 456"))
    analyses = {"six": analyze("six", six, 6, 6), "ten": analyze("ten", ten, 10, 15)}
    cycle, m = [x], x
    for h in "ACBAC":
        m = six[m][LABELS.index(h)]
        cycle.append(m)
    assert len(set(cycle)) == 6 and cycle[3] == y and six[cycle[-1]][1] == x
    c_parts = parts(six, 4)
    assert sorted(map(len, c_parts)) == [3, 3]
    assert sorted({overlap(m, 2, 3) for m in part}.pop() for part in c_parts) == [1, 2]
    assert all(len({overlap(m, 2, 3) for m in part}) == 1 for part in c_parts)
    assert not any(x in part and y in part for part in c_parts)
    odd_certificates = []
    for h in range(3):
        pieces = parts(six, 1 << h)
        assert sorted(map(len, pieces)) == [3, 3]
        assert not any(x in part and y in part for part in pieces)
        for m in six:
            for label, target in six[m].items():
                crosses = not any(m in part and target in part for part in pieces)
                assert crosses == (label == h)
        assert overlap(y, h, 3) == 3 - overlap(x, h, 3)
        odd_certificates.append({"label": LABELS[h], "overlap_with_inactive_D":
                                 [overlap(x, h, 3), overlap(y, h, 3)]})
    cuts = []
    for i, j in combinations(range(5), 2):
        group = (1 << i) | (1 << j)
        pieces = sorted(parts(ten, group), key=len)
        assert list(map(len, pieces)) == [4, 6]
        for part, expected_q, expected_g in zip(pieces, (0, 1), (3, 0)):
            assert {((available(ten, m) >> i) ^ (available(ten, m) >> j)) & 1 for m in part} == {expected_q}
            assert {overlap(m, i, j) for m in part} == {expected_g}
        crossing_edges = sum(1 for m in pieces[0] for h, t in ten[m].items() if t in pieces[1])
        assert crossing_edges == 6
        assert len(parts(ten, 1 << i)) == len(parts(ten, 1 << j)) == 1
        cuts.append({"group": labels(group), "component_sizes": [4, 6], "crossing_edges": 6,
                     "separated_unordered_endpoint_pairs": 24, "overlap_values": [3, 0]})
    witnesses = []
    for word in ("ACB", "BCA", "ACCCB", "ACCABCA", "ACBAA", "ACCA"):
        end, trace = walk(six, x, word)
        assert end == (x if word == "ACCA" else y)
        assert walk(six, end, word[::-1])[0] == x
        if end == y:
            assert all(word.count(h) % 2 == 1 for h in "ABC")
            for k, h in enumerate(word):
                if h == "C":
                    assert (("A" in word[:k] and "B" in word[k + 1:]) or
                            ("B" in word[:k] and "A" in word[k + 1:]))
        witnesses.append({"word": word, "endpoint": "x" if end == x else "y",
                          "vertices": [cycle.index(m) for m in trace],
                          "availability": [labels(available(six, m)) for m in trace],
                          "g_CD": [overlap(m, 2, 3) for m in trace]})
    assert "ACB" not in "ACCCB" and "BCA" not in "ACCCB"
    assert "ACBAA"[0] == "ACBAA"[-1]
    result = {
        "scope": "two original representative named components; distinct unordered endpoints; all finite admissible walks",
        "no_path_length_cutoff": True,
        "components": analyses,
        "six_cycle": [{"vertex": k, "state": show(m), "availability": labels(available(six, m)),
                       "g_CD": overlap(m, 2, 3)} for k, m in enumerate(cycle)],
        "six_C_cut": [[cycle.index(m) for m in cycle if m in part] for part in c_parts],
        "six_odd_participation_certificates": odd_certificates,
        "ten_pair_label_cuts": cuts,
        "odd_block_avoidance_reachable_product_states": {
            "x_to_y": avoiding_odd_block(six, x, y), "y_to_x": avoiding_odd_block(six, y, x)},
        "exact_excursion_parser_product_states": verify_excursion_grammar(six, x, y),
        "witnesses": witnesses,
        "orientation_counterexample": {"history_1": {"start": "x", "word": "ACB", "end": "y"},
                                       "history_2": {"start": "y", "word": "BCA", "end": "x"},
                                       "same_unordered_endpoints": True},
        "totals": {
            "vertices": 16, "directed_edges": 42, "distinct_unordered_endpoint_pairs": 60,
            "pair_group_questions": sum(r["pair_group_questions"] for r in analyses.values()),
            "oriented_interior_product_checks": sum(r["oriented_interior_product_checks"] for r in analyses.values()),
            "minimal_required_group_incidences": sum(r["minimal_required_group_incidences"] for r in analyses.values()),
            "minimal_internal_group_incidences": sum(r["minimal_internal_group_incidences"] for r in analyses.values()),
            "single_edge_deletions_connected": 21, "single_vertex_deletions_connected": 16,
        },
    }
    assert result["totals"]["pair_group_questions"] == 1500
    assert result["totals"]["minimal_required_group_incidences"] == 267
    assert result["totals"]["minimal_internal_group_incidences"] == 3
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

## Appendix B. Complete Deterministic Results

```json
{
  "components": {
    "six": {
      "active_labels": "ABC",
      "classification": [
        {
          "distance": 1,
          "minimal_internal_groups_per_pair": 0,
          "minimal_required_groups_per_pair": 1,
          "pairs": 6
        },
        {
          "distance": 2,
          "minimal_internal_groups_per_pair": 0,
          "minimal_required_groups_per_pair": 2,
          "pairs": 6
        },
        {
          "distance": 3,
          "minimal_internal_groups_per_pair": 1,
          "minimal_required_groups_per_pair": 3,
          "pairs": 3
        }
      ],
      "distinct_unordered_endpoint_pairs": 15,
      "endpoint_pairs": [
        {
          "distance": 3,
          "minimal_internal_groups": [
            "C"
          ],
          "minimal_required_groups": [
            "A",
            "B",
            "C"
          ],
          "x": 0,
          "y": 1
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "B",
            "C"
          ],
          "x": 0,
          "y": 2
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A"
          ],
          "x": 0,
          "y": 3
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A",
            "C"
          ],
          "x": 0,
          "y": 4
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "B"
          ],
          "x": 0,
          "y": 5
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A"
          ],
          "x": 1,
          "y": 2
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "B",
            "C"
          ],
          "x": 1,
          "y": 3
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "B"
          ],
          "x": 1,
          "y": 4
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A",
            "C"
          ],
          "x": 1,
          "y": 5
        },
        {
          "distance": 3,
          "minimal_internal_groups": [
            "B"
          ],
          "minimal_required_groups": [
            "A",
            "B",
            "C"
          ],
          "x": 2,
          "y": 3
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A",
            "B"
          ],
          "x": 2,
          "y": 4
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "C"
          ],
          "x": 2,
          "y": 5
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "C"
          ],
          "x": 3,
          "y": 4
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "A",
            "B"
          ],
          "x": 3,
          "y": 5
        },
        {
          "distance": 3,
          "minimal_internal_groups": [
            "A"
          ],
          "minimal_required_groups": [
            "A",
            "B",
            "C"
          ],
          "x": 4,
          "y": 5
        }
      ],
      "internal_group_incidences": 12,
      "minimal_internal_group_incidences": 3,
      "minimal_required_group_incidences": 27,
      "oriented_interior_product_checks": 210,
      "pair_group_questions": 105,
      "required_group_incidences": 81,
      "single_edge_deletions_connected": 6,
      "single_vertex_deletions_connected": 6,
      "states": [
        [
          "123",
          "123",
          "456",
          "124",
          "356"
        ],
        [
          "123",
          "123",
          "456",
          "356",
          "124"
        ],
        [
          "123",
          "456",
          "123",
          "124",
          "356"
        ],
        [
          "123",
          "456",
          "123",
          "356",
          "124"
        ],
        [
          "456",
          "123",
          "123",
          "124",
          "356"
        ],
        [
          "456",
          "123",
          "123",
          "356",
          "124"
        ]
      ],
      "undirected_edges": 6,
      "vertices": 6
    },
    "ten": {
      "active_labels": "ABCDE",
      "classification": [
        {
          "distance": 1,
          "minimal_internal_groups_per_pair": 0,
          "minimal_required_groups_per_pair": 4,
          "pairs": 15
        },
        {
          "distance": 2,
          "minimal_internal_groups_per_pair": 0,
          "minimal_required_groups_per_pair": 6,
          "pairs": 30
        }
      ],
      "distinct_unordered_endpoint_pairs": 45,
      "endpoint_pairs": [
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "CE",
            "DE"
          ],
          "x": 0,
          "y": 1
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "AE",
            "BE",
            "DE"
          ],
          "x": 0,
          "y": 2
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "BE",
            "DE"
          ],
          "x": 0,
          "y": 3
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "AE",
            "CE",
            "DE"
          ],
          "x": 0,
          "y": 4
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "AE"
          ],
          "x": 0,
          "y": 5
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "AE",
            "DE"
          ],
          "x": 0,
          "y": 6
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "BE",
            "CE",
            "DE"
          ],
          "x": 0,
          "y": 7
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "BE"
          ],
          "x": 0,
          "y": 8
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "CE"
          ],
          "x": 0,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "AE",
            "BE",
            "CE"
          ],
          "x": 1,
          "y": 2
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "BE",
            "CE"
          ],
          "x": 1,
          "y": 3
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "AE"
          ],
          "x": 1,
          "y": 4
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "AE",
            "CE",
            "DE"
          ],
          "x": 1,
          "y": 5
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "AE",
            "CE"
          ],
          "x": 1,
          "y": 6
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "BE"
          ],
          "x": 1,
          "y": 7
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "BE",
            "CE",
            "DE"
          ],
          "x": 1,
          "y": 8
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          "x": 1,
          "y": 9
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "AE"
          ],
          "x": 2,
          "y": 3
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "BE",
            "CE"
          ],
          "x": 2,
          "y": 4
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "BE",
            "DE"
          ],
          "x": 2,
          "y": 5
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "BE"
          ],
          "x": 2,
          "y": 6
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "AE",
            "CE"
          ],
          "x": 2,
          "y": 7
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "AE",
            "DE"
          ],
          "x": 2,
          "y": 8
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          "x": 2,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "AE",
            "BE",
            "CE"
          ],
          "x": 3,
          "y": 4
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "AE",
            "BE",
            "DE"
          ],
          "x": 3,
          "y": 5
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "AE",
            "BE"
          ],
          "x": 3,
          "y": 6
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "CE"
          ],
          "x": 3,
          "y": 7
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          "x": 3,
          "y": 8
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "AD",
            "BE",
            "CE",
            "DE"
          ],
          "x": 3,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "CE",
            "DE"
          ],
          "x": 4,
          "y": 5
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "CE"
          ],
          "x": 4,
          "y": 6
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "AE",
            "BE"
          ],
          "x": 4,
          "y": 7
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          "x": 4,
          "y": 8
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "AE",
            "DE"
          ],
          "x": 4,
          "y": 9
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          "x": 5,
          "y": 6
        },
        {
          "distance": 1,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          "x": 5,
          "y": 7
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "AE",
            "BE"
          ],
          "x": 5,
          "y": 8
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "AE",
            "CE"
          ],
          "x": 5,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AD",
            "BD",
            "CD",
            "AE",
            "BE",
            "CE"
          ],
          "x": 6,
          "y": 7
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "CD",
            "AE",
            "BE",
            "DE"
          ],
          "x": 6,
          "y": 8
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "BD",
            "AE",
            "CE",
            "DE"
          ],
          "x": 6,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AC",
            "BC",
            "AD",
            "BD",
            "CE",
            "DE"
          ],
          "x": 7,
          "y": 8
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "BC",
            "AD",
            "CD",
            "BE",
            "DE"
          ],
          "x": 7,
          "y": 9
        },
        {
          "distance": 2,
          "minimal_internal_groups": [],
          "minimal_required_groups": [
            "AB",
            "AC",
            "BD",
            "CD",
            "BE",
            "CE"
          ],
          "x": 8,
          "y": 9
        }
      ],
      "internal_group_incidences": 0,
      "minimal_internal_group_incidences": 0,
      "minimal_required_group_incidences": 240,
      "oriented_interior_product_checks": 2790,
      "pair_group_questions": 1395,
      "required_group_incidences": 855,
      "single_edge_deletions_connected": 15,
      "single_vertex_deletions_connected": 10,
      "states": [
        [
          "123",
          "123",
          "123",
          "456",
          "456"
        ],
        [
          "123",
          "123",
          "456",
          "123",
          "456"
        ],
        [
          "123",
          "123",
          "456",
          "456",
          "123"
        ],
        [
          "123",
          "456",
          "123",
          "123",
          "456"
        ],
        [
          "123",
          "456",
          "123",
          "456",
          "123"
        ],
        [
          "123",
          "456",
          "456",
          "123",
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
          "456",
          "123",
          "123",
          "456",
          "123"
        ],
        [
          "456",
          "123",
          "456",
          "123",
          "123"
        ],
        [
          "456",
          "456",
          "123",
          "123",
          "123"
        ]
      ],
      "undirected_edges": 15,
      "vertices": 10
    }
  },
  "exact_excursion_parser_product_states": 10,
  "no_path_length_cutoff": true,
  "odd_block_avoidance_reachable_product_states": {
    "x_to_y": 7,
    "y_to_x": 7
  },
  "orientation_counterexample": {
    "history_1": {
      "end": "y",
      "start": "x",
      "word": "ACB"
    },
    "history_2": {
      "end": "x",
      "start": "y",
      "word": "BCA"
    },
    "same_unordered_endpoints": true
  },
  "scope": "two original representative named components; distinct unordered endpoints; all finite admissible walks",
  "six_C_cut": [
    [
      0,
      1,
      5
    ],
    [
      2,
      3,
      4
    ]
  ],
  "six_cycle": [
    {
      "availability": "AB",
      "g_CD": 1,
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
      "availability": "AC",
      "g_CD": 1,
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
      "availability": "BC",
      "g_CD": 2,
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
      "availability": "AB",
      "g_CD": 2,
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
      "availability": "AC",
      "g_CD": 2,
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
      "availability": "BC",
      "g_CD": 1,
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
  "six_odd_participation_certificates": [
    {
      "label": "A",
      "overlap_with_inactive_D": [
        2,
        1
      ]
    },
    {
      "label": "B",
      "overlap_with_inactive_D": [
        2,
        1
      ]
    },
    {
      "label": "C",
      "overlap_with_inactive_D": [
        1,
        2
      ]
    }
  ],
  "ten_pair_label_cuts": [
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "AB",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "AC",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "AD",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "AE",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "BC",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "BD",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "BE",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "CD",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "CE",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    },
    {
      "component_sizes": [
        4,
        6
      ],
      "crossing_edges": 6,
      "group": "DE",
      "overlap_values": [
        3,
        0
      ],
      "separated_unordered_endpoint_pairs": 24
    }
  ],
  "totals": {
    "directed_edges": 42,
    "distinct_unordered_endpoint_pairs": 60,
    "minimal_internal_group_incidences": 3,
    "minimal_required_group_incidences": 267,
    "oriented_interior_product_checks": 3000,
    "pair_group_questions": 1500,
    "single_edge_deletions_connected": 21,
    "single_vertex_deletions_connected": 16,
    "vertices": 16
  },
  "witnesses": [
    {
      "availability": [
        "AB",
        "AC",
        "BC",
        "AB"
      ],
      "endpoint": "y",
      "g_CD": [
        1,
        1,
        2,
        2
      ],
      "vertices": [
        0,
        1,
        2,
        3
      ],
      "word": "ACB"
    },
    {
      "availability": [
        "AB",
        "BC",
        "AC",
        "AB"
      ],
      "endpoint": "y",
      "g_CD": [
        1,
        1,
        2,
        2
      ],
      "vertices": [
        0,
        5,
        4,
        3
      ],
      "word": "BCA"
    },
    {
      "availability": [
        "AB",
        "AC",
        "BC",
        "AC",
        "BC",
        "AB"
      ],
      "endpoint": "y",
      "g_CD": [
        1,
        1,
        2,
        1,
        2,
        2
      ],
      "vertices": [
        0,
        1,
        2,
        1,
        2,
        3
      ],
      "word": "ACCCB"
    },
    {
      "availability": [
        "AB",
        "AC",
        "BC",
        "AC",
        "AB",
        "BC",
        "AC",
        "AB"
      ],
      "endpoint": "y",
      "g_CD": [
        1,
        1,
        2,
        1,
        1,
        1,
        2,
        2
      ],
      "vertices": [
        0,
        1,
        2,
        1,
        0,
        5,
        4,
        3
      ],
      "word": "ACCABCA"
    },
    {
      "availability": [
        "AB",
        "AC",
        "BC",
        "AB",
        "AC",
        "AB"
      ],
      "endpoint": "y",
      "g_CD": [
        1,
        1,
        2,
        2,
        2,
        2
      ],
      "vertices": [
        0,
        1,
        2,
        3,
        4,
        3
      ],
      "word": "ACBAA"
    },
    {
      "availability": [
        "AB",
        "AC",
        "BC",
        "AC",
        "AB"
      ],
      "endpoint": "x",
      "g_CD": [
        1,
        1,
        2,
        1,
        1
      ],
      "vertices": [
        0,
        1,
        2,
        1,
        0
      ],
      "word": "ACCA"
    }
  ]
}
```
