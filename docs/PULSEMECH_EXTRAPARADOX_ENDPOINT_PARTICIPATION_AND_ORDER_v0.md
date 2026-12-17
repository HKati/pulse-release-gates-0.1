# PULSEmech — Endpoint participation and order-sensitive targets (v0)

**Status:** non-normative mathematical research continuation; reader / audit surface.  
**Date:** 2026-12-17.  
**Scope:** the unchanged original reversible ten-state component.  
**Authority effect:** none.

## Result and relation to the previous checkpoint

Full endpoint relations determine the exact set of possible selected-operation counts over all compatible finite histories. For a nonempty selected set S, that set is the union of the two arithmetic progressions r+2k and |S|-r+2k, k>=0, where r is the number of selected labels in either endpoint parity representative. In particular, the sharp minimum can be positive even though every individual operation label is avoidable in some compatible history. Every individual label separately has every nonnegative count compatible with the same full endpoints. The actual history is not assumed to minimize the count.

A separate extension removes the preceding additive theorem's assumption of an abelian target group. Endpoint determination of a fixed-label ordered group product itself forces the assigned increments to commute. This addresses order sensitivity within that precise target family; it does not classify arbitrary nonlinear or state-dependent history queries.

The main result strengthens the inference available from existing relations. It does not generate an acquired record, identify actual repeated occurrences, choose the next operation, or derive physical time. No clocks, memory components, physical weights or transition rules are added.

## Evidence, model and notation

Let L={A,B,C,D,E}. A full state X is a three-element subset of L: those named columns of the original 6-by-5 incidence matrix carry 123; the other two carry 456. The original admitted operation is

$$T_h(X)=\{h\}\cup(L\setminus X),\qquad h\in X.$$

Every operation is an admitted involution. The first-sheet Gram matrix remains invariant. Write n_i for the actual number of i-labelled operations in a candidate history. The existing normalized overlap q_ij is one when columns i and j have equal membership in X and zero otherwise.

Endpoint evidence consists of full states with persistent participant identities, bound to one actual finite execution of the original rule. It supplies no length, interior reports, complete trace or extra actual-selection rule. Equal endpoint values permit the empty history as well as closed histories; a certified positive-length scope or extra occurrence binding would change the compatible set and must be treated separately.

We use the established relation-preserving discrimination definition: retain every history compatible with the complete evidence contract. A lower bound is the minimum over that full set. Computing it is not evidence that the actual execution chose a minimizing history.

The endpoint-parity checkpoint establishes that the count parities are exactly p and 1-p. One may take $p$ to be the indicator of the symmetric difference $X_0\triangle X_1$. The proof below adds attainability by repetition-free histories and original-rule padding by exactly two selected operations, which together determine the complete selected-count spectrum.

## Sources and scope of the additions

- [Endpoint parity and actual occurrence identity](https://github.com/HKati/pulse-release-gates-0.1/blob/a267d78898753d84b5c84fec4377a3a4704b42f9/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARITY_AND_OCCURRENCE_IDENTITY_v0.md): merged research checkpoint introduced by [PR #3114](https://github.com/HKati/pulse-release-gates-0.1/pull/3114), pinned here to merge commit `a267d78898753d84b5c84fec4377a3a4704b42f9`.
- [Relational evidence and time synthesis](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_EXTRAPARADOX_RELATIONAL_EVIDENCE_AND_TIME_SYNTHESIS_v0.md), especially sections 2, 3 and 10–11: original model, evidence fibres, hidden returns and past/future possibility factorization. The latter limits are prior results, not claimed as new here.
- [Relation-preserving discrimination](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md): target-specific identification over all compatible realizations.
- [Time as consequence](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/time_as_consequence_v0_1.md): stable, cross-comparable transition records remain the research obligation. An analytical minimum is not elapsed time or a calibrated duration.

These are mathematical additions relative to the reviewed project sources, with no literature-wide priority claim. Dimension opening retains the project's meaning of a relation exceeding a specified descriptive framework; no spatial axis or physical dimension is inferred from the algebra below.


## Part I. Exact participation spectrum and necessary collective participation


### Scope

This continues the endpoint-parity checkpoint, retaining its original ten full
states, 30 directed edges, admission/update rule and persistent label identities.
Endpoint evidence is bound to an actual finite original-rule execution; no exact
length, interior observations or actual selection rule is supplied. Zero-length
histories remain allowed when endpoint values agree. Actual distinct-occurrence
evidence or other additional observations require their own compatible fibre.

An analytical minimum over compatible histories is a necessary lower bound on
the actual history. It does not assert that the actual history minimizes it.
Costs below specify mathematical queries, not added physical weights or clocks.

### Repetition-free representatives

Let the starting state be X={a,b,c}, with complement {d,e}. Up to a renaming of
the five labels, every endpoint pair has one of the following forms:

| Endpoint Y | First word | Second word |
| --- | --- | --- |
| {a,b,c} | empty | a d b e c |
| {a,d,e} | a | b d c e |
| {a,b,d} | c d | a e b |

Each displayed word is admitted under T_h(X)={h} union (L minus X), h in X.
For example, the four-operation route in the middle row is
abc -> bde -> acd -> bce -> ade.
The three-operation route in the final row is
abc -> ade -> bce -> abd.
The five-operation return in the first row is
abc -> ade -> bcd -> abe -> cde -> abc.

Each pair uses complementary subsets of labels, and no label repeats within a
word. Therefore the exact two complementary endpoint parity vectors p and 1-p
are both realized as complete count vectors, not only as parity residues.

### Exact minimum theorem

Let w_i >= 0 be arbitrary nonnegative real query coefficients. For all finite
histories compatible with a full endpoint pair, define the cost

$$
C_w(\gamma)=\sum_{i\in L}w_i n_i(\gamma),\qquad w_i\ge0.
$$

The established parity theorem says each count vector has the form p+2z or
(1-p)+2z with nonnegative integer z. Thus every cost is at least

$$
\min\left\{\sum_{i\in L}w_i p_i,\;\sum_{i\in L}w_i(1-p_i)\right\}.
$$

The repetition-free representatives attain both candidates. Hence

$$
\min_{\gamma:X_0\leadsto X_1} C_w(\gamma)
=\min\left\{\sum_{i\in L}w_i p_i,\;\sum_{i\in L}w_i(1-p_i)\right\}.
$$

This is an all-length proof. It makes no claim that every nonnegative count vector
with the right parity is realizable: that stronger claim is false. For example,
DD is not admitted from ABC although its parity is zero.

For unequal endpoints the two complementary binary count vectors form the exact
coordinatewise Pareto frontier. For equal endpoint values only the zero vector
is Pareto-minimal; it dominates the all-one return vector.

### Selected-label count corollary

For any selected set $S$ of labels, set $w_i=1$ on $S$ and $0$ elsewhere. Define

$$
n_S(\gamma)=\sum_{i\in S}n_i(\gamma),\qquad r=\sum_{i\in S}p_i.
$$

Then

$$
\min_{\gamma:X_0\leadsto X_1}n_S(\gamma)=\min\{r,\;|S|-r\}.
$$

The result is independent of which complementary parity representative is used.
In particular, no individual label is forced by endpoint-only evidence: for every
singleton S, the minimum is zero. Collective participation can be forced even
when each individual participant remains avoidable.

Example: ABC -> ABD has complementary binary count supports {C,D} and {A,B,E},
realized by CD and AEB. For S={A,B,C,D}, every compatible history contains at
least two S-labelled operations. Both witness histories attain two, even though
their full lengths are two and three. No single one of A,B,C,D is necessary.

### Exact selected-count spectrum

For every nonempty S, the entire set of compatible selected-operation counts is

$$
\{n_S(\gamma):\gamma:X_0\leadsto X_1\}
=\{r+2k:k\in\mathbb N_0\}\cup\{|S|-r+2k:k\in\mathbb N_0\},\qquad S\ne\varnothing.
$$

Here $\mathbb N_0=\{0,1,2,\ldots\}$.

Every history belongs to that set by the complementary parity constraint.
Conversely, the two repetition-free witnesses supply the two base counts.
From any full starting state, a closed padding word adds exactly two selected
operations: if some i in S is enabled, use ii. Otherwise choose any enabled h
(necessarily outside S) and any i in S. After h, every previously absent label
in S is enabled; h i i h is admitted and closes, contributing exactly two S
operations. Repeating this padding before either base witness realizes every
listed value. This proves the spectrum without a history-length cutoff.

For S empty the spectrum is {0}. For S=L and equal full endpoints it is the even
nonnegative integers together with all odd integers at least five; closed lengths
one and three are excluded. For unequal ABC-to-ABD boundaries and S=ABCD, the
spectrum is exactly {2,4,6,...}. For S=L at these same boundaries, it is every
integer at least two, using the base lengths two and three.

### Exact zero-participation and existence tests

Zero S participation is possible iff p is constant on S. This is equivalent to
q_ij having equal endpoint values for every distinct i,j in S. Therefore

$$
\exists\gamma:X_0\leadsto X_1\text{ with }n_S(\gamma)=0
\quad\Longleftrightarrow\quad q_{ij}(X_0)=q_{ij}(X_1)\text{ for all distinct }i,j\in S.
$$

The proof uses attained minima; parity compatibility alone would not prove an
admitted S-free witness in an arbitrary transition system.

For nonempty S, positive participation is always possible by inserting a closed
excursion that reaches an enabled selected label and executes its double return.
Thus the Boolean target 1[n_S>0] has exact compatible-value set {1} if some
internal S relation changes, and {0,1} otherwise. S empty always has value zero.

For a selected pair {i,j}, equal q_ij endpoint values permit a zero-i/j path.
Unequal q_ij values force at least one i/j operation. This does not identify a
particular actual occurrence, report multiplicity, chronological orientation or
the physical meaning of time.

### Original-matrix verification

The independent checker constructs the six-by-five incidence matrices, tests
admission by d_i-M_ih=2 for every first-sheet row, and complements the four
unretained columns. It verifies all 30 directed edges, all Gram invariants, both
repetition-free representatives at all 100 endpoint pairs, and all 120 label
renamings of the three constructive cases (360 cases).

Finite state/parity closure covers all finite histories and yields 200 product
nodes and 600 directed edges across all ten origins. A separate weighted
shortest-path closure checks all 32 selected-label subsets times all 100 endpoint
pairs: 3,200 cases. Minima are 0 in 1,490 cases, 1 in 1,470 cases and 2 in 240
cases. There are no mismatches. Deleting selected edges independently confirms
every zero-participation prediction. The longest shortest avoiding witness has
four operations.

The checker additionally verifies the closed +2 padding construction at all 310
nonempty-S/origin combinations. Count-product closure, capped only at the tested
nondecreasing selected count, agrees with the exact spectrum at every value zero
through sixteen for all 32 subsets and 100 endpoint pairs: 54,400 comparisons.
The proof supplies every larger count; finite verification does not extrapolate.

The arbitrary nonnegative real-cost result is proved analytically above. The
finite 0/1 subset checks supplement that proof; they do not prove all real-weight
cases by enumeration. No repository CI, physical observation or actual choice
law is claimed by this local checker.

### Research significance and boundary

The retained existing relations determine the exact set of possible selected
counts and its sharp minimum across all compatible histories. This is a necessary condition on actual functioning without selecting
one actual path or assigning physical time to the count.

The minimum is an inference from the declared evidence fibre, not a stored
chronological archive. Equal full endpoints still admit arbitrary closed returns;
actual occurrence identity and the mechanism generating retained records remain
open. This theorem advances the inference side of the research and does not
claim to solve the record-generation obligation.


## Part II. Ordered group products


This part retains the same unchanged ten-state component and endpoint evidence
contract. It classifies mathematical query targets; it does not supply a
physical record mechanism.

### Question and exact contract

Let `L={A,B,C,D,E}`. A full state is a three-element subset `X` of `L`, and the
original admitted operation is `T_h(X)={h} union (L minus X)` for `h in X`.
Let `G` be an arbitrary group with identity `e`; it need not be abelian. Choose
fixed elements `g_h` for the five operation labels. For an admitted finite word
`w=h_1...h_N`, define the query target

$$
R_g(w)=g_{h_1}\cdots g_{h_N}.
$$

The factors retain the actual order of the word.

The empty word has value `e`. The question is whether every two admitted
histories with the same full start and end have the same target. Equivalently,
one may fix any origin and require equality for all histories from that origin
to the same end. The component is connected, and group cancellation makes the
two forms equivalent for these fixed-label targets.

The coefficients are query parameters. This definition does not install a
physical accumulator or alter any transition. Actual-run binding remains the
same premise as in the endpoint-parity note.

### Theorem

The target is endpoint-determined if and only if all three conditions hold:

$$
\boxed{g_i^2=e\quad(i\in L),\qquad g_i g_j=g_j g_i\quad(i,j\in L),\qquad g_Ag_Bg_Cg_Dg_E=e.}
$$

Thus all endpoint-determined products in this family lie in a commuting subgroup
of exponent dividing two. Merely allowing the target group to be noncommutative does not
make order recoverable from the same endpoint evidence.

### Necessity

Every admitted closed word must have product `e`. For an arbitrary origin `O`,
choose an admitted prefix `u` from `O` to the base of the closed word `v`. The
histories `u` and `uv` have the same endpoints. Equality of their products and
group cancellation give `R_g(v)=e`.

Each operation is its own admitted inverse. The closed word `hh` therefore
forces `g_h^2=e`.

For every permutation `a b c d e` of the five distinct labels, the word is an
admitted closed five-step history from `{a,c,e}`:

`ace -> abd -> bce -> acd -> bde -> ace`.

The operation labels on these five arrows are respectively `a,b,c,d,e`.
Consequently every permutation of the five elements has product `e`.

Choose any distinct labels `i,j`, and order the remaining three as `k,l,m`.
The two closed words `ijklm` and `jiklm` (possibly with different bases) give

`g_i g_j g_k g_l g_m=e=g_j g_i g_k g_l g_m`.

Right cancellation yields `g_i g_j=g_j g_i`. Their bases need not coincide:
each closed word separately has identity product by the preceding argument.
The ABCDE permutation also gives the stated total-product condition.

### Sufficiency and existing-state carrier

Assume the three conditions. Define

$$
\Phi(X)=\prod_{i\in X}g_i.
$$

The product is unambiguous because the coefficients commute. For an admitted
operation `h`, `X` and `T_h(X)` have symmetric difference `L minus {h}`. Hence

$$
\Phi(X)^{-1}\Phi(T_h(X))=\prod_{i\ne h}g_i=g_h.
$$

The last equality uses the total-product condition and `g_h^(-1)=g_h`.
Multiplying the consecutive identities telescopes and gives

$$
R_g(w)=\Phi(X_0)^{-1}\Phi(X_N).
$$

The existing full state therefore carries precisely this endpoint target,
relative to the bound origin. No physical accumulator has been supplied.

### Relation to the preceding abelian theorem

The previous theorem assumed an abelian codomain. This theorem removes that
assumption and derives commutation from the admitted closed words. Every
endpoint-determined target in the new family factors through the same universal
group `(Z/2Z)^4`. It is an algebraic extension of the established scope, not a
new source of record retention or occurrence identity.

The same inversion property also removes an intrinsic orientation in this
family: reversing a history leaves its product unchanged. This says nothing
about more informative supplied traces, arbitrary state-dependent targets,
additional acquisition mechanisms, or physical time.

### Explicit order-sensitive target that is not endpoint-determined

Both `ADBEC` and `BDAEC` are closed histories from full state `ABC`. Each uses
every operation label exactly once, so they also have equal complete count
vectors. In the permutation group `S3`, choose `g_A=(01)`, `g_B=(12)` and all
other increments equal to identity. Their products are `(012)` and `(021)`
respectively, using composition `p*q = p after q`.

This target distinguishes the two supplied operation words, but the equal full
endpoints do not determine which product occurred. Calling the product a
record would still require evidence that its value was produced and retained.

### Independent finite verification

`nonabelian_endpoint_check.py` reconstructs all ten original 6-by-5 incidence
matrices. It computes admission using `d_i-M_ih=2` and applies the original
column-complement operation, producing thirty directed admitted edges.

For every one of `6^5=7,776` assignments of `S3` elements to the five labels and
every one of ten origins, it independently tries to propagate a consistent
group-valued potential over the full graph. The search does not use the
candidate algebraic criterion. Graph consistency covers arbitrary finite
history lengths, since every edge constraint is checked.

Result: 77,760 searches, exactly 46 accepted assignments at every origin, and
zero disagreements with the theorem. All 120 distinct-label five-word
permutations close at their predicted original-matrix states. The two-word
order-sensitive witness also passes.

The count 46 has an independent explanation: there are three order-two
subgroups of `S3`. Each permits sixteen even-parity assignments of identity or
its transposition; the all-identity assignment is common to all three.
Thus `1+3*(16-1)=46`.

The finite calculation checks `S3`. The proof above establishes the theorem for
arbitrary groups. This note does not use a check in one finite group as evidence
for all groups.

### Scope boundary

The theorem concerns a word product with a fixed increment for each label in a
group. It is not a classification of all possible nonlinear history functions,
state-dependent transition targets, or record-producing physical mechanisms.
Any claim about general noninvertible accumulation needs its own declared
target class and proof; group cancellation must not be used without its
hypothesis.


## Reproduction and verification artifacts

Both programs use only the Python standard library and reject disabled assertions. Each reconstructs original incidence matrices and applies the original admission/complement update. Extract each fenced appendix to the exact filename stated above it, including its final newline. Run:

```bash
python3 -I endpoint_participation_check.py
python3 -I nonabelian_endpoint_check.py
```

Compare standard output byte for byte with the corresponding JSON appendix. The current preparation reran both programs successfully and reproduced their recorded outputs exactly. A second, independently written compact-state 0/1 shortest-path calculation also checked the 3,200 subset/endpoint cases and agreed with the original-matrix checker.

The original-matrix participation checker verifies the exact minima by finite graph closure. It also checks all 310 nonempty selected-set/origin padding constructions and 54,400 count-membership cases for counts 0 through 16. The constructive proof, rather than a finite count cutoff, establishes the unbounded spectrum. The arbitrary nonnegative-real-cost and arbitrary-group claims also rely on their proofs, rather than extrapolation from finite examples.

These checks verify the stated finite mathematical model and its executable proof companions. They do not validate actual acquisition or physical correspondence.


## Appendix A. endpoint_participation_check.py

**Filename:** `endpoint_participation_check.py`  
**Bytes:** 9572  
**SHA-256:** `e2ad86a2268d9eb7bad420e3e10dad01e3b0852a65b432c28afdf20ecc205316`

```python
#!/usr/bin/env python3
"""Original-matrix audit of endpoint-compatible necessary participation.

No files, network access, third-party packages, or repository writes.
Closed finite-state reachability, rather than a history-length cutoff.
"""
from collections import Counter, deque
from heapq import heappop, heappush
from itertools import combinations, permutations
import json

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

LABELS = "ABCDE"
F = (1 << 6) - 1
LOW = (1 << 3) - 1
HIGH = F ^ LOW


def matrix(x):
    return tuple(LOW if h in x else HIGH for h in LABELS)


def membership(m):
    return frozenset(h for h, column in zip(LABELS, m) if column == LOW)


STATES = tuple(matrix(x) for x in combinations(LABELS, 3))
STATE_SET = frozenset(STATES)


def enabled(m, h):
    j = LABELS.index(h)
    return all(
        sum((column >> i) & 1 for column in m) - ((m[j] >> i) & 1) == 2
        for i in range(6)
    )


def transition(m, h):
    assert enabled(m, h)
    j = LABELS.index(h)
    result = tuple(column if k == j else F ^ column for k, column in enumerate(m))
    assert result in STATE_SET
    return result


def gram(m):
    return tuple(
        tuple(sum(((column >> i) & 1) * ((column >> j) & 1) for column in m)
              for j in range(6))
        for i in range(6)
    )


def q(m, a, b):
    overlap = (m[LABELS.index(a)] & m[LABELS.index(b)]).bit_count()
    assert overlap in (0, 3)
    return overlap // 3


EDGES = {m: tuple((h, transition(m, h)) for h in LABELS if enabled(m, h))
         for m in STATES}
assert sum(map(len, EDGES.values())) == 30
for m in STATES:
    assert {h for h, _ in EDGES[m]} == membership(m)
    for h, target in EDGES[m]:
        assert gram(m) == gram(target)
        assert transition(target, h) == m


def run(m, word):
    n = [0] * 5
    for h in word:
        n[LABELS.index(h)] += 1
        m = transition(m, h)
    return m, tuple(n)


def complementary_words(m, target):
    x, y = membership(m), membership(target)
    common = x & y
    if len(common) == 3:
        a, b, c = sorted(x)
        d, e = sorted(set(LABELS) - x)
        return "", a + d + b + e + c
    if len(common) == 1:
        a, = common
        b, c = sorted(x - common)
        d, e = sorted(set(LABELS) - x)
        return a, b + d + c + e
    assert len(common) == 2
    a, b = sorted(common)
    c, = x - y
    d, = y - x
    e, = set(LABELS) - (x | y)
    return c + d, a + e + b


word_pairs = {}
renaming_cases = 0
for a, b, c, d, e in permutations(LABELS):
    origin = matrix((a, b, c))
    cases = (
        (matrix((a, b, c)), ("", a + d + b + e + c)),
        (matrix((a, d, e)), (a, b + d + c + e)),
        (matrix((a, b, d)), (c + d, a + e + b)),
    )
    for target, words in cases:
        counts = []
        for word in words:
            endpoint, count = run(origin, word)
            assert endpoint == target
            assert max(count) <= 1
            counts.append(count)
        assert all(x + y == 1 for x, y in zip(*counts))
        renaming_cases += 1
assert renaming_cases == 360
parity_product_nodes = 0
parity_product_edges = 0
for origin in STATES:
    seen = {(origin, 0)}
    queue = deque(seen)
    while queue:
        m, parity = queue.popleft()
        for h, target in EDGES[m]:
            pair = target, parity ^ (1 << LABELS.index(h))
            parity_product_edges += 1
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    assert len(seen) == 20
    parity_product_nodes += len(seen)
    for target in STATES:
        words = complementary_words(origin, target)
        counts = []
        for word in words:
            result, count = run(origin, word)
            assert result == target
            assert max(count) <= 1
            counts.append(count)
        assert all(a + b == 1 for a, b in zip(*counts))
        expected = {
            sum(bit << i for i, bit in enumerate(count)) for count in counts
        }
        observed = {p for m, p in seen if m == target}
        assert observed == expected
        word_pairs[origin, target] = words, counts


def shortest_costs(origin, chosen):
    costs = {origin: 0}
    heap = [(0, origin)]
    while heap:
        distance, m = heappop(heap)
        if distance != costs[m]:
            continue
        for h, target in EDGES[m]:
            candidate = distance + (h in chosen)
            if candidate < costs.get(target, 10**9):
                costs[target] = candidate
                heappush(heap, (candidate, target))
    assert len(costs) == 10
    return costs


summary = []
queries = 0
zero_possible = 0
positive_forced = 0
for size in range(6):
    histogram = Counter()
    max_avoiding_length = 0
    components_for_representative = None
    for raw_chosen in combinations(LABELS, size):
        chosen = frozenset(raw_chosen)
        for origin in STATES:
            costs = shortest_costs(origin, chosen)
            avoiding = {origin: 0}
            queue = deque([origin])
            while queue:
                m = queue.popleft()
                for h, target in EDGES[m]:
                    if h not in chosen and target not in avoiding:
                        avoiding[target] = avoiding[m] + 1
                        queue.append(target)
            max_avoiding_length = max(max_avoiding_length, max(avoiding.values()))
            for target in STATES:
                words, counts = word_pairs[origin, target]
                proposed = min(sum(n for h, n in zip(LABELS, count) if h in chosen)
                               for count in counts)
                assert costs[target] == proposed
                stable = all(q(origin, a, b) == q(target, a, b)
                             for a, b in combinations(sorted(chosen), 2))
                assert (target in avoiding) == stable == (proposed == 0)
                queries += 1
                histogram[proposed] += 1
                zero_possible += proposed == 0
                positive_forced += proposed > 0
        if raw_chosen == tuple(LABELS[:size]):
            fibres = Counter(tuple(q(m, a, b) for a, b in combinations(raw_chosen, 2))
                             for m in STATES)
            components_for_representative = sorted(fibres.values())
    summary.append({
        "selected_label_count": size,
        "selected_subsets": len(tuple(combinations(LABELS, size))),
        "exact_minimum_histogram": dict(sorted(histogram.items())),
        "zero_cost_component_sizes": components_for_representative,
        "max_length_of_shortest_avoiding_witness": max_avoiding_length,
    })

assert queries == 3200
assert zero_possible == 1490
assert positive_forced == 1710
spectrum_queries = 0
padding_cases = 0
spectrum_cap = 16
for size in range(6):
    for raw_chosen in combinations(LABELS, size):
        chosen = frozenset(raw_chosen)
        for origin in STATES:
            if chosen:
                available = membership(origin) & chosen
                if available:
                    i = sorted(available)[0]
                    padding = i + i
                else:
                    h = sorted(membership(origin))[0]
                    i = sorted(chosen)[0]
                    padding = h + i + i + h
                endpoint, count = run(origin, padding)
                assert endpoint == origin
                assert sum(n for h, n in zip(LABELS, count) if h in chosen) == 2
                padding_cases += 1
            seen = {(origin, 0)}
            queue = deque(seen)
            while queue:
                m, count = queue.popleft()
                for h, target in EDGES[m]:
                    next_count = count + (h in chosen)
                    pair = target, next_count
                    if next_count <= spectrum_cap and pair not in seen:
                        seen.add(pair)
                        queue.append(pair)
            for target in STATES:
                _, counts = word_pairs[origin, target]
                bases = [sum(n for h, n in zip(LABELS, count) if h in chosen)
                         for count in counts]
                for count in range(spectrum_cap + 1):
                    proposed = (count == 0) if not chosen else any(
                        count >= base and (count - base) % 2 == 0 for base in bases)
                    assert ((target, count) in seen) == proposed
                    spectrum_queries += 1
assert padding_cases == 310
assert spectrum_queries == 54400
print(json.dumps({
    "status": "PASS",
    "model": "original six-by-five incidence matrix admission/complement update",
    "full_states": len(STATES),
    "directed_edges": sum(map(len, EDGES.values())),
    "ordered_endpoint_pairs": len(word_pairs),
    "complementary_repetition_free_word_pairs": len(word_pairs),
    "all_120_renamings_three_structural_cases": renaming_cases,
    "parity_product_nodes_all_origins": parity_product_nodes,
    "parity_product_edges_all_origins": parity_product_edges,
    "selected_subset_endpoint_queries": queries,
    "zero_selected_operations_possible": zero_possible,
    "positive_selected_participation_forced": positive_forced,
    "two_selected_operation_padding_cases": padding_cases,
    "exact_selected_count_spectrum_queries_0_through_16": spectrum_queries,
    "by_selected_subset_size": summary,
    "scope": "finite graph closure covers every finite admitted history; zero-length histories allowed",
    "not_established": ["actual selection", "actual occurrence identity", "physical time"],
}, indent=2, sort_keys=True))
```


## Appendix B. endpoint_participation_results.json

**Filename:** `endpoint_participation_results.json`  
**Bytes:** 2637  
**SHA-256:** `3bd1388110d4746327e57454fb01a266f1aa77ee7380882b5a9652b13a70ae71`

```json
{
  "all_120_renamings_three_structural_cases": 360,
  "by_selected_subset_size": [
    {
      "exact_minimum_histogram": {
        "0": 100
      },
      "max_length_of_shortest_avoiding_witness": 2,
      "selected_label_count": 0,
      "selected_subsets": 1,
      "zero_cost_component_sizes": [
        10
      ]
    },
    {
      "exact_minimum_histogram": {
        "0": 500
      },
      "max_length_of_shortest_avoiding_witness": 4,
      "selected_label_count": 1,
      "selected_subsets": 5,
      "zero_cost_component_sizes": [
        10
      ]
    },
    {
      "exact_minimum_histogram": {
        "0": 520,
        "1": 480
      },
      "max_length_of_shortest_avoiding_witness": 3,
      "selected_label_count": 2,
      "selected_subsets": 10,
      "zero_cost_component_sizes": [
        4,
        6
      ]
    },
    {
      "exact_minimum_histogram": {
        "0": 280,
        "1": 720
      },
      "max_length_of_shortest_avoiding_witness": 2,
      "selected_label_count": 3,
      "selected_subsets": 10,
      "zero_cost_component_sizes": [
        1,
        3,
        3,
        3
      ]
    },
    {
      "exact_minimum_histogram": {
        "0": 80,
        "1": 240,
        "2": 180
      },
      "max_length_of_shortest_avoiding_witness": 1,
      "selected_label_count": 4,
      "selected_subsets": 5,
      "zero_cost_component_sizes": [
        1,
        1,
        1,
        1,
        2,
        2,
        2
      ]
    },
    {
      "exact_minimum_histogram": {
        "0": 10,
        "1": 30,
        "2": 60
      },
      "max_length_of_shortest_avoiding_witness": 0,
      "selected_label_count": 5,
      "selected_subsets": 1,
      "zero_cost_component_sizes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    }
  ],
  "complementary_repetition_free_word_pairs": 100,
  "directed_edges": 30,
  "exact_selected_count_spectrum_queries_0_through_16": 54400,
  "full_states": 10,
  "model": "original six-by-five incidence matrix admission/complement update",
  "not_established": [
    "actual selection",
    "actual occurrence identity",
    "physical time"
  ],
  "ordered_endpoint_pairs": 100,
  "parity_product_edges_all_origins": 600,
  "parity_product_nodes_all_origins": 200,
  "positive_selected_participation_forced": 1710,
  "scope": "finite graph closure covers every finite admitted history; zero-length histories allowed",
  "selected_subset_endpoint_queries": 3200,
  "status": "PASS",
  "two_selected_operation_padding_cases": 310,
  "zero_selected_operations_possible": 1490
}
```


## Appendix C. nonabelian_endpoint_check.py

**Filename:** `nonabelian_endpoint_check.py`  
**Bytes:** 5285  
**SHA-256:** `bf54d923eef6bc6ec66f71df0101d18a68272e4b8ede6c1cea37fbac78e13871`

```python
#!/usr/bin/env python3
"""Independent original-matrix check of fixed-label group-valued records.

This program builds the original incidence matrices and applies the original
admission/complement rule. It then tests all S3^5 assignments by a potential
consistency search from every starting state. The candidate algebraic criterion
is evaluated separately, and is never used by the search.
"""

from collections import deque
from itertools import combinations, permutations, product
import json

if not __debug__:
    raise SystemExit("Run with assertions enabled")

LABELS = "ABCDE"
ALL = tuple(range(5))
MATRICES = []
for selected in combinations(ALL, 3):
    MATRICES.append(tuple(tuple(int((j in selected) == (i < 3))
                                for j in ALL) for i in range(6)))
MATRICES = tuple(MATRICES)
INDEX = {matrix: k for k, matrix in enumerate(MATRICES)}


def operation(matrix, label):
    if not all(sum(row) - row[label] == 2 for row in matrix):
        return None
    return tuple(tuple(value if j == label else 1 - value
                       for j, value in enumerate(row)) for row in matrix)


GRAPH = []
for matrix in MATRICES:
    edges = []
    for label in ALL:
        target = operation(matrix, label)
        if target is not None:
            assert target in INDEX
            assert operation(target, label) == matrix
            edges.append((label, INDEX[target]))
    assert len(edges) == 3
    GRAPH.append(tuple(edges))
assert len(MATRICES) == 10
assert sum(map(len, GRAPH)) == 30

PERMS = tuple(permutations(range(3)))
PID = {p: k for k, p in enumerate(PERMS)}
UNIT = PID[(0, 1, 2)]
MUL = tuple(tuple(PID[tuple(p[q[i]] for i in range(3))]
                  for q in PERMS) for p in PERMS)


def state_name(matrix):
    return "".join(LABELS[j] for j in ALL if matrix[0][j])


def walk(start, word):
    state = start
    for letter in word:
        label = LABELS.index(letter)
        options = dict(GRAPH[state])
        assert label in options
        state = options[label]
    return state


def word_value(increments, word):
    answer = UNIT
    for letter in word:
        answer = MUL[answer][increments[LABELS.index(letter)]]
    return answer


def consistent_potential(origin, increments):
    values = {origin: UNIT}
    pending = deque([origin])
    while pending:
        state = pending.popleft()
        for label, target in GRAPH[state]:
            proposed = MUL[values[state]][increments[label]]
            if target in values:
                if values[target] != proposed:
                    return False
            else:
                values[target] = proposed
                pending.append(target)
    assert len(values) == 10
    return True


def criterion(increments):
    involutions = all(MUL[g][g] == UNIT for g in increments)
    commute = all(MUL[g][h] == MUL[h][g]
                  for g, h in combinations(increments, 2))
    total = UNIT
    for g in increments:
        total = MUL[total][g]
    return involutions and commute and total == UNIT


five_words = []
for ordering in permutations(LABELS):
    word = "".join(ordering)
    selected = set(ordering[::2])
    origin = next(k for k, matrix in enumerate(MATRICES)
                  if set(state_name(matrix)) == selected)
    assert walk(origin, word) == origin
    five_words.append((origin, word))
assert len(five_words) == 120

passed = []
per_origin = [0] * 10
for increments in product(range(len(PERMS)), repeat=5):
    expected = criterion(increments)
    for origin in range(10):
        actual = consistent_potential(origin, increments)
        assert actual == expected, (origin, increments, actual, expected)
        per_origin[origin] += actual
    if expected:
        assert all(word_value(increments, word) == UNIT
                   for _, word in five_words)
        passed.append(increments)
assert len(passed) == 46
assert per_origin == [46] * 10

origin = next(k for k, matrix in enumerate(MATRICES)
              if state_name(matrix) == "ABC")
increments = (PID[(1, 0, 2)], PID[(0, 2, 1)], UNIT, UNIT, UNIT)
words = ("ADBEC", "BDAEC")
assert all(walk(origin, word) == origin for word in words)
values = [word_value(increments, word) for word in words]
assert values[0] != values[1]
assert all(sorted(word) == list(LABELS) for word in words)

result = {
    "status": "PASS",
    "model": "original 6-by-5 incidence admission/complement rule",
    "states": 10,
    "directed_admitted_edges": 30,
    "group": "S3, multiplication p*q = p after q",
    "all_increment_assignments": 6 ** 5,
    "origins_per_assignment": 10,
    "potential_searches": (6 ** 5) * 10,
    "endpoint_determined_assignments": len(passed),
    "per_origin_accepted": per_origin,
    "distinct_label_closed_five_words": len(five_words),
    "criterion_disagreements": 0,
    "same_endpoint_order_sensitive_witness": {
        "origin_and_endpoint": "ABC",
        "words": list(words),
        "count_vector_for_both": [1, 1, 1, 1, 1],
        "increments_as_images_of_0_1_2": dict(zip(LABELS, [PERMS[g] for g in increments])),
        "products_as_images_of_0_1_2": [PERMS[g] for g in values],
    },
    "scope": "finite S3 verification; arbitrary-group theorem requires the written proof",
}
print(json.dumps(result, indent=2, sort_keys=True))
```


## Appendix D. nonabelian_endpoint_results.json

**Filename:** `nonabelian_endpoint_results.json`  
**Bytes:** 1275  
**SHA-256:** `ad7a333e05aaaf1d96819b090a8162cc23c37aa63592f3a450bbf296781c04c4`

```json
{
  "all_increment_assignments": 7776,
  "criterion_disagreements": 0,
  "directed_admitted_edges": 30,
  "distinct_label_closed_five_words": 120,
  "endpoint_determined_assignments": 46,
  "group": "S3, multiplication p*q = p after q",
  "model": "original 6-by-5 incidence admission/complement rule",
  "origins_per_assignment": 10,
  "per_origin_accepted": [
    46,
    46,
    46,
    46,
    46,
    46,
    46,
    46,
    46,
    46
  ],
  "potential_searches": 77760,
  "same_endpoint_order_sensitive_witness": {
    "count_vector_for_both": [
      1,
      1,
      1,
      1,
      1
    ],
    "increments_as_images_of_0_1_2": {
      "A": [
        1,
        0,
        2
      ],
      "B": [
        0,
        2,
        1
      ],
      "C": [
        0,
        1,
        2
      ],
      "D": [
        0,
        1,
        2
      ],
      "E": [
        0,
        1,
        2
      ]
    },
    "origin_and_endpoint": "ABC",
    "products_as_images_of_0_1_2": [
      [
        1,
        2,
        0
      ],
      [
        2,
        0,
        1
      ]
    ],
    "words": [
      "ADBEC",
      "BDAEC"
    ]
  },
  "scope": "finite S3 verification; arbitrary-group theorem requires the written proof",
  "states": 10,
  "status": "PASS"
}
```
