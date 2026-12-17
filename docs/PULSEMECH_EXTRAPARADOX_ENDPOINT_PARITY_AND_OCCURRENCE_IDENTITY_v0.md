# PULSEMECH — Endpoint parity and actual occurrence identity (v0)

**Status:** reader / audit surface; non-normative mathematical research checkpoint.  
**Date:** 2026-12-17.  
**Model:** the original reversible ten-state component of the two-sheet model.  
**Repository source revision:** `95a3bfbab45dcba3e115953ccc5179a390a1cab5`.  
**Authority effect:** none.  

## Result

The existing relations already carry a precisely classifiable consequence of the actual operations, without assuming acquisition of a complete intermediate trace. For any two distinct labels i and j,

$$
q_{ij}(X_N)\oplus q_{ij}(X_0)=(n_i+n_j)\bmod2.
$$

For every pair of full endpoint states, exactly two operation-count parity vectors are possible. They are complementary in all five entries. Thus each individual operation-count parity remains ambiguous, while every pair-count parity is fixed by the endpoint relations.

This is the positive part. The complete fixed-increment additive classification gives its exact scope: for a target $R_a=\sum_i n_i a_i$ valued in an arbitrary abelian group, endpoint determination holds exactly when every $2a_i=0$ and $\sum_i a_i=0$. An explicit function of the existing state carries every such target.

A separate occurrence-identity lemma distinguishes this relational residue from an event record. Even arbitrarily rich, perfectly observed transition data in any fixed finite local window cannot assign universally unique identities to actual occurrences. Admitted two-step returns produce identical local windows at different occurrences. This is a limitation of that descriptor domain, not an impossibility theorem about all acquisition mechanisms.

Neither result identifies physical time, calibrated duration or physical dimension opening. Both keep the original admission and update rules.

## Evidence and relation-validity contract

The endpoint evidence consists of two full states with persistent participant identities, bound to the endpoints of one actual finite execution under the declared original model. It supplies no exact operation count, no interior reports and no complete acquisition claim. Reversal of the history preserves its label counts, so the parity conclusions do not select an orientation of the endpoint pair.

Equal endpoint state values permit closed histories of unspecified length. No additional premise identifies both endpoint roles as the same actual occurrence. A justified binding of both boundaries to one actual occurrence would impose a zero-length scope and is stronger evidence outside the two-parity claim.

The actual-execution binding remains a premise. Merely finding two compatible state values does not prove that an execution between them occurred. All conclusions quantify over every finite admitted history compatible with the specified endpoint evidence.

Apply the project's relation-preserving discrimination criterion:

$$
\mathcal K(E)=\{\gamma:\gamma\text{ is compatible with every stated evidence condition}\},
\qquad
V_\tau(E)=\{\tau(\gamma):\gamma\in\mathcal K(E)\}.
$$

A target is identified when its value set is a singleton. For the individual count parities, the value set is $\{0,1\}$ at every endpoint pair. For a selected even number of labels, the summed parity has a singleton value set. Treating the five separate ambiguous marginals as independent choices would produce 32 combinations; the exact relational constraint permits only two. This is a concrete application of the project's validity criterion, with all compatible histories retained.

The coefficients $a_i$ classify questions about operation counts. They are not new physical weights, participation privileges, memory variables or modifications of the original transition mechanism.

## Connection to the previous continuation

The preceding complete-trace result used $R=(q_{AB},q_{AC},q_{DE})$ and full CDE-to-ABE boundaries. Its trace family had exactly the compatible words $CA(DD\mid EE)^mDB$, giving $2^m$ histories and exact $N=4+2m$, $c=2$ and $K=1$. That result required faithful complete atomic joint acquisition and supplied observation order.

Every word of that family has the same parity vector 11110. The endpoint-only evidence in the present note also admits the complementary parity vector 00001, for example through the single operation E. This is a weaker evidence contract and a narrower identified target. It does not replace the complete-trace premises for exact N, phase coverage or full history.

The companion checkpoint, [Complete relational trace and residual history ambiguity (v0)](PULSEMECH_EXTRAPARADOX_COMPLETE_TRACE_HISTORY_FIBRE_v0.md), preserves the full proof, executable verification and exact observation contract. Its result is summarized here to make the change of evidence conditions explicit.

## Source boundary and novelty

The local overlap-flip law, inverse-operation obstruction to increasing current-state counts, selected count reconstructions and omitted-return counterexamples are established prior results. The forward-consequences note also proves that a single choice-independent update of a current-state factor is constant in this ten-state component. The label-dependent increments below have a different hypothesis.

The substantive additions are:

1. The exact complementary-parity pair for all 100 ordered full endpoint pairs.
2. The necessary-and-sufficient classification of every fixed-label-increment additive target in any abelian group, with an explicit existing-state carrier.
3. The extension from current-state ambiguity to failure of universal occurrence uniqueness for arbitrary fixed-radius local transition descriptors.

These are additions relative to the audited project sources. No literature-wide priority claim is made. The additive classification is specific to the ten-state component; other components have different admitted cycles.

## Part I. Exact endpoint parity and additive-record classification

### Scope and prior material

The original ten-state component has labels L={A,B,C,D,E}, full states X consisting of three labels, and admitted operations

\[
T_h(X)=\{h\}\cup(L\setminus X),\qquad h\in X.
\]

A state X specifies the complete matrix: its named columns are 123, and the other columns are 456. For distinct labels i and j, existing overlaps satisfy q_ij=1 when i,j have equal membership in X. The original update law flips q_ij exactly on i or j operations.

The local flip law is prior material. The merged synthesis also establishes the failure of a positive accumulating current-state potential around admitted inverse returns. The forward relational-consequences note additionally proves that a choice-independent recurrence f(T_h M)=g(f(M)) is constant on the ten-state component. The classification below allows label-dependent increments and does not contradict that result.

The additional result here is the complete operation-count parity ambiguity for every endpoint pair and the necessary-and-sufficient classification of endpoint-determined additive targets with fixed per-label increments in an arbitrary abelian group. It is not a classification of all nonlinear history targets, all evidence-acquisition mechanisms or physical time.

### 1. An existing relation records an actual parity consequence

Let a finite admitted history have operation counts n_i. Iterating the original update law gives

\[
\boxed{q_{ij}(X_N)\oplus q_{ij}(X_0)=(n_i+n_j)\bmod2.}
\]

No complete event trace is assumed. The actual operation itself updates the existing relational value, and two appropriately bound boundary observations recover the parity. The initial reference is still required: a current q value alone is not a claim about a history with no specified origin.

This residue changes again when another i or j event occurs; it is a cumulative parity consequence, not an immutable identifier of a particular past occurrence. A double return ii cancels it. It therefore neither counts all events nor authenticates complete acquisition.

### 2. Exact parity ambiguity of full endpoints

Write x for the five membership bits of X, and p_i=n_i mod2. Each h operation complements every membership bit except h. Hence

\[
x_N\oplus x_0=p\oplus t\mathbf1,
\qquad t=\sum_i p_i\pmod2,
\qquad \mathbf1=11111.
\]

Define the linear map over the two-element field

\[
F(p)=p+(\sum_i p_i)\mathbf1.
\]

Because there are five labels, F(p+1)=F(p); its kernel is exactly {0,1}. Thus full endpoints admit at most the two complementary parity vectors p and p+1.

Both are always realizable. For any state X={a,b,c}, write its complement as {d,e}. The admitted five-cycle

\[
a\,d\,b\,e\,c
\]

returns to X and uses every label once:

\[
abc\to ade\to bcd\to abe\to cde\to abc.
\]

The notation in this display follows the chosen arbitrary a,b,c,d,e assignment. Prefixing this cycle to any history preserves its full endpoints and complements every operation-count parity. The original component is connected, so an admitted history exists for every ordered endpoint pair.

Therefore

\[
\boxed{\{p(\gamma):\gamma:X_0\leadsto X_1\}=\{p_0,p_0\oplus11111\}.}
\]

This statement permits arbitrary finite histories and imposes no extra interior, length, phase or event-count condition. Additional evidence may remove one alternative; it must not be silently imported into this endpoint-only theorem.

#### Linear parity targets

For a selected label mask alpha, define tau_alpha=alpha dot p mod2. It is determined by full endpoints if and only if alpha has even cardinality:

\[
\tau_\alpha(p\oplus\mathbf1)=\tau_\alpha(p)\oplus |\alpha|\pmod2.
\]

There are sixteen identifiable masks, including the empty mask, and sixteen ambiguous masks. For the latter, both target values occur at every full endpoint pair. Pair-count parity is identifiable; individual label-count parity and total operation-count parity are not.

Example: from CDE to ABE, E has parity vector 00001 and length1; CADB has parity vector11110 and length4. Prefixing the actual closed word CADBE to CADB gives CADBECADB, length9 and parity00001. These are endpoint-only examples, not claims that their full change traces coincide.

### 3. Complete additive-record classification

Let G be any abelian group, written additively. Assign a fixed increment a_i in G to each operation label. Define the history target

\[
R_a(\gamma)=\sum_i n_i(\gamma)a_i.
\]

We ask whether R_a is determined by the complete starting and ending states for every admitted finite history. Equivalently, for a fixed origin it is a current-state potential difference.

**Theorem.** This endpoint determination holds exactly when

\[
\boxed{2a_i=0\quad(i\in L),\qquad\sum_{i\in L}a_i=0.}
\]

#### Necessity

For every label i, some state enables i. Compare a history reaching that state with the same history followed by ii. The final state is identical, and the target difference is2a_i. Connectedness permits this comparison from any fixed origin. Thus every2a_i must vanish.

The five-cycle above has the same full start and end as the empty history and uses each label once. Its target is the sum of all a_i, which must also vanish.

#### Sufficiency and explicit state carrier

Assume the two conditions. Define an existing-state function

\[
\Phi_a(X)=\sum_{i\in X}a_i.
\]

For an admitted h, the symmetric difference between X and T_h X contains exactly the four labels other than h. Because every increment has order dividing2,

\[
\Phi_a(T_hX)-\Phi_a(X)
=\sum_{i\ne h}a_i=-a_h=a_h.
\]

Telescoping along the actual history gives

\[
\boxed{R_a(\gamma)=\Phi_a(X_N)-\Phi_a(X_0).}
\]

The target is therefore carried by an explicit function of the existing state, relative to the initial reference. No new memory component or alteration of the transition law was introduced.

### 4. Universal quotient and its exact interpretation

The additive operation-count information that can survive endpoint identification is represented by

\[
\boxed{\mathbb Z^5/(2\mathbb Z^5+\mathbb Z\mathbf1)
\cong(\mathbb Z/2\mathbb Z)^4.}
\]

The notation describes an algebraic quotient with sixteen classes, not an additional physical spatial dimension. Every endpoint-determined fixed-increment record factors through this quotient.

There are only ten full states reachable from one fixed starting state, hence exactly ten of the sixteen classes occur for that fixed origin. All sixteen classes occur across the entire set of ordered endpoint pairs. Do not equate the order16 of the universal group with sixteen physical states in this component.

Consequences for common value groups:

| Record value group | Allowed fixed per-label increments |
|---|---|
| Integers or reals | Only the all-zero vector |
| Integers modulo an odd positive k | Only the all-zero vector |
| Integers modulo an even k | Each a_i is0 or k/2, with an even number of k/2 entries: sixteen vectors |
| Arbitrary abelian G | Five elements of its2-torsion subgroup whose sum is0 |

The integer and real cases sharpen the old positive-count obstruction to every fixed-increment additive count target. The positive case identifies what the original mechanics really carries: specified finite residues.

This result does not say all functions of the current state are additive records, or that all possible history records must be additive. It states the exact boundary for the declared fixed-increment family.

### 5. Relation to previous complete-trace research

For the family CA(DD|EE)^mDB, every operation-count parity vector is11110, regardless of m and of the DD/EE choices. Its full endpoint residue therefore agrees across all those histories. The complete three-channel trace used previously contains more information: it distinguishes different m and thereby determines N. The endpoints alone retain neither m nor the choice sequence.

The new inference requires only the bound endpoint values and the original-rule scope. It removes the complete-trace premise for the narrow parity target. It does not remove that premise for exact count, full history, actual adjacency, occurrence identity or complete coverage.

The residue also supplies no intrinsic direction. Reversing a history preserves its operation counts and reverses the endpoints; in these order-two records the difference has the same value. Thus it can constrain a relation between boundary observations without identifying which occurred earlier.

### 6. Exhaustive finite closure verification

The checker uses nodes (X,p), where X is a full state and p is the five-bit operation-count parity. From each of ten origins, it expands admitted edges to closure. Each closure contains20 nodes and60 directed edges. Each of the hundred ordered endpoint pairs has exactly two complementary p values. Closure covers all finite admissible words; it is not a search truncated at a maximum history length.

The independent potential solver propagates candidate state values directly over the original graph for every coefficient vector in moduli2,3 and4. It agrees exactly with the theorem:16 of32,1 of243 and16 of1024 vectors respectively.

The written proof covers all abelian value groups. The finite modulus checks do not substitute for that general proof.

Files: parity_record_check.py and parity_record_results.json. Run with Python3.10+ and assertions enabled, using `python3 -I parity_record_check.py`.

## Part II. Bounded local context and occurrence identity

**Status:** conditional mathematical lemma in the unchanged two-sheet model.  
**Date:** 2026-12-17.  
**Repository writes:** none.

### 1. Target and descriptor domain

The target is the identity of a particular actual operation occurrence, not its reusable operation type or its source/target state value. A unique occurrence identifier must distinguish distinct occurrences in one admitted history.

Fix a finite integer radius $r\ge0$. At an interior occurrence k, let $W_r(k)$ contain the ordered events from $k-r$ to $k+r$. Each event may include its full source and target matrices, its operation type, every original overlap, all relation additions/removals, and the admitted/opened/closed operation sets. Relative offsets within the window may be included.

Let a proposed identifier be $I_r(k)=F(W_r(k))$, where the same deterministic function F is used at every occurrence. Absolute positions, distance to a marked parent boundary, externally assigned occurrence IDs and additional carried state are not inputs. This is a fixed-radius, position-independent descriptor of existing local transition data. It already permits a richer context than an online past-only rule.

### 2. Lemma

**No such descriptor is injective on the actual occurrences of every admitted history.** This remains true when every full matrix and every original relation consequence in the local window is supplied without error.

#### Constructive proof for every radius

Choose any full component state $X_0$ and any admitted h. The original rule makes h its own admitted inverse. Hence

$$
H_r=h^{2r+6}
$$

is an admitted closed history, alternating between $X_0$ and $T_hX_0$. Its complete event data have period two. Use one-based event positions

$$
k=r+2,\qquad j=r+4.
$$

The two centers are distinct and have the same parity. Their windows are the event intervals $[2,2r+2]$ and $[4,2r+4]$. Both exclude the first and last parent events, and neither contains the initial or final parent state occurrence.

For every relative offset $t\in[-r,r]$, the full source matrix, h, full target matrix and every original relation effect at event $k+t$ equal those at $j+t$. Therefore

$$
W_r(k)=W_r(j),\qquad F(W_r(k))=F(W_r(j)),\qquad k\ne j.
$$

The proposed identifier collides on two actual occurrences in the same history. This proves the lemma for arbitrary finite r and every deterministic F on this domain. A hash, nonlinear transformation or alternative encoding of the same window cannot change the equality. ∎

The indices in this proof identify the counterexample occurrences for verification. They are not provided to the local descriptor or assumed to have been acquired physically. A descriptor that reads a certified global index or boundary distance has a different input contract and is not covered by the lemma.

### 3. Meaning and limits

This extends the known current-state limitation to arbitrarily large but finitely bounded local transition neighborhoods. It establishes a precise limit on obtaining persistent occurrence identity merely by adding more local relational detail.

The result does not say that an observer cannot record two events separately. It says that a globally unique identity for those events is not a deterministic function of the stipulated repeated local content alone. A mechanism preserving an accumulated index, a boundary-relative position or a justified event-to-event record binding would provide additional information whose production and validity need their own explanation.

The model's existing parity residues can remain informative about a history target while these occurrence identifiers remain unresolved. Reconstructed target information and unique actual-occurrence identity are different obligations.

No irreversibility, physical time, calibrated duration or physical dimension-opening claim follows. No clock, memory variable, selection rule or forbidden return has been added. The lemma makes no impossibility claim about all physical record mechanisms or about relational structures outside the declared model.

### 4. Verification

The accompanying standard-library checker uses the original full 6-by-5 incidence admission and complement rule. It checks all ten full states, all thirty admitted source/operation choices, and radii 0 through 32: 990 equal-context pairs and 32,670 entrywise comparisons of rich local event data. It verifies that the parent boundary roles are outside both windows and that supplying global positions would distinguish the centers, making the input restriction explicit.

The general lemma is proved above. The finite radius checks do not substitute for the all-radius argument.

### 5. Prior source boundary

All repository references below use commit `95a3bfbab45dcba3e115953ccc5179a390a1cab5`.

- [Transition Meter](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/PULSEMECH_TRANSITION_METER.md), §§9, 14 and 19: requires element identity, sequence/time bindings and explicit coverage; it does not derive their generation from the matrix rule.
- [Operational validity witness](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_TRANSITION_METER_OPERATIONAL_VALIDITY_WITNESS_v0.md), §§12–13: separates complete current state from evidenced path records and identifies predecessor binding as a record obligation.
- [Shared relations and observation order](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_EXTRAPARADOX_SHARED_RELATIONS_AND_OBSERVATION_ORDER_v0.md), §§2, 8 and 10: operation types, state values and actual occurrences are distinct; order inference requires correctly shared occurrence bindings; origin of retained identifiable records remains open.
- [Forward relational consequences](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_EXTRAPARADOX_FORWARD_RELATIONAL_CONSEQUENCES_v0.md), §§5.2 and 6: single-step decoding requires verified consecutiveness; choice-independent deterministic current-state factors are constant on the ten-state component. Neither is a previously stated classification of all finite local occurrence descriptors.

The fixed-radius lemma is a focused consequence of admitted returns. It is not presented as a literature-wide novelty claim.

## Research interpretation and next mechanism obligation

There are now three distinct objects with proved differences:

| Object | What the original model and present evidence establish |
|---|---|
| Relative parity consequence | An existing relation updates under the original operation and determines a specified parity from bound endpoints. |
| Complete transition record | Requires justified actual coverage, multiplicity, acquisition and cross-event bindings; the parity residue does not certify these. |
| Unique actual occurrence identity | Cannot be derived universally from repeated bounded local transition content alone. Additional discriminating information must have a justified source. |

The pairwise relation result requires no complete intermediate trace and no supplied operation count. The five individual count parities are all ambiguous, but their uncertainty is globally coupled: only a parity vector and its complement are possible. Collapsing this relation into five independent ambiguous bits loses the identified pair information.

The residue is updated by operations and can be canceled by later operations. Its relative value is a consequence of the actual dynamics, rather than a separately postulated history register. It is not a permanent archive of each past event. Comparing it with an initial reference is an observation obligation, not a proof that the system retains that reference internally.

The time-as-consequence proposal investigates stable, cross-comparable transition records. The present results distinguish an internally realized relational consequence from the still-unproved generation and retention of individually identifiable records. The parity quantities are invariant under reversal of the connecting history and supply neither chronological orientation nor calibrated duration. No operation count, proof index or algebraic quotient has been identified with physical time.

The project's use of dimension opening concerns a relation exceeding the framework of a specified description. The four-factor algebraic notation in Part I is not a statement about four physical spatial directions. The classification describes the existing M-based component. Its completeness for the intended physical phenomenon remains open.

The canonical Transition Meter requests element identity, sequence and time bindings, and explicit coverage. Those requirements cannot be used as evidence that the underlying toy model already generates them. The Operational Validity witness likewise distinguishes present-state relations from an evidenced path record. A supplied sequence index can distinguish repeated occurrences, but its mere presence does not derive its generation from the matrix rule.

The next mechanism obligation can therefore be stated concretely: identify an existing relation or consequence that distinguishes repeated actual occurrences after the bounded transition contents agree, and show how it binds successive records while preserving actual multiplicity. A proposed carrier must be tested on admitted returns, including histories that restore the full M. Its event identities, parent scope and completeness cannot be introduced solely by definition.

If an operational extension is proposed later, the Workshop theorem requires fixed observation meanings, the same evaluator and ambient system, and an activation/ablation/replay witness for the claimed capability. No such extension is asserted by this note. The present positive theorem and descriptor limit define what that future witness would have to explain.

## Verification and reproduction

The group theorem and all-radius occurrence lemma are proved in Parts I and II. Their scope is not extrapolated from a finite test cutoff.

Three standard-library Python programs are embedded below, together with their complete recorded JSON outputs:

| Program | Independent method and coverage |
|---|---|
| `parity_record_check.py` | Compact-state parity-product closure from every origin: 200 reachable product nodes and 600 directed edges across ten origins; all 100 endpoint pairs; direct potential constraints for all coefficient vectors modulo 2, 3 and 4. |
| `additive_endpoint_audit.py` | Constructs the graph from original partner sets and complement operations; independently closes full-state/parity and full-state/value products; checks count-difference generators. |
| `bounded_context_occurrence_check.py` | Uses the original full 6-by-5 matrices, every allowed source/operation pair, and radii 0 through 32: 990 equal-context pairs and 32,670 entrywise comparisons. |

The parity-product closure is finite because the component and five-bit parity space are finite. Expanding it to closure covers every finite admitted operation word, with no supplied maximum history length. The two additive checkers agree on 16 of 32 coefficient vectors modulo 2, 1 of 243 modulo 3, and 16 of 1,024 modulo 4. The proof covers arbitrary abelian groups; those modulus checks are independent validation of specific instances.

All three programs were freshly run under CPython 3.12.16 using isolated mode. Each completed with `PASS`; the resulting standard output was byte-identical to the embedded recorded output. Each program rejects disabled assertions.

To reproduce, extract each Python appendix and its corresponding JSON appendix verbatim into the named files, preserving the final newline. Run the scripts individually with Python 3.10 or later:

```bash
python3 -I parity_record_check.py
python3 -I additive_endpoint_audit.py
python3 -I bounded_context_occurrence_check.py
```

Compare each standard output with its recorded JSON. The appendix byte counts and SHA-256 values bind the exact programs and results. These are local mathematical checks of the stated model, not verification of a physical acquisition system.

## Source references

Repository references use the pinned revision `95a3bfbab45dcba3e115953ccc5179a390a1cab5`.

- [Relational evidence and time synthesis, v0](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_EXTRAPARADOX_RELATIONAL_EVIDENCE_AND_TIME_SYNTHESIS_v0.md), especially §§2–3 and 7–11: original component, overlap update, evidence fibres, complete trace conditions and current-state limits.
- [Relation-preserving discrimination, v0](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md), especially §8: all compatible realizations, target-specific identification and acquisition/occurrence conditions.
- [Forward relational consequences, v0](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_EXTRAPARADOX_FORWARD_RELATIONAL_CONSEQUENCES_v0.md), §§5.2–7: original choice-independent factor result and boundaries of single-step decoding.
- [Transition Meter](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/PULSEMECH_TRANSITION_METER.md), §§9, 14 and 19: required element/time/sequence bindings and explicit coverage.
- [Operational validity witness, v0](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_TRANSITION_METER_OPERATIONAL_VALIDITY_WITNESS_v0.md), §§12–13: distinction between current M, transition and path records; predecessor-binding obligation.
- [Workshop accumulation and dimension-opening theorem](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/PULSEMECH_WORKSHOP_DECIMAL_ACCUMULATION_AND_DIMENSION_OPENING_THEOREM_EN_v0.md), §§0 and 4–5: operational definition and same-ambient ablation/replay obligations.
- [Time as consequence, v0.1](https://github.com/HKati/pulse-release-gates-0.1/blob/95a3bfbab45dcba3e115953ccc5179a390a1cab5/docs/time_as_consequence_v0_1.md): non-normative proposal concerning stable, cross-comparable transition records.

## Appendix A. Primary parity checker

**Filename:** `parity_record_check.py`  
**UTF-8 bytes:** 8285  
**SHA-256:** `3e37742134602c4992ee4d463d67c02bf5a0be1c6ec8089b22e1f86c8844377b`

```python
#!/usr/bin/env python3
"""Exact endpoint parity and additive-record checks for the original component.

Standard library only. Product-graph closure covers every finite admitted word;
no bounded-history enumeration is used to establish the parity classification.
"""

from collections import defaultdict, deque
from itertools import combinations, product
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled; do not use -O or -OO.")

LABELS = "ABCDE"
ALL = (1 << len(LABELS)) - 1
STATES = tuple(sum(1 << i for i in triple) for triple in combinations(range(5), 3))


def name(state):
    return "".join(h for i, h in enumerate(LABELS) if state & (1 << i))


def bits(vector):
    return "".join(str((vector >> i) & 1) for i in range(5))


def step(state, i):
    assert state & (1 << i)
    target = (ALL ^ state) | (1 << i)
    assert target in STATES
    return target


def q(state, i, j):
    return int(bool(state & (1 << i)) == bool(state & (1 << j)))


def run(start, word):
    states, parity = [start], 0
    for label in word:
        i = LABELS.index(label)
        states.append(step(states[-1], i))
        parity ^= 1 << i
    return tuple(states), parity


def five_cycle(state):
    a, b, c = name(state)
    d, e = (h for h in LABELS if h not in name(state))
    return a + d + b + e + c


def folded(parity):
    return parity ^ (ALL if parity.bit_count() % 2 else 0)


def parity_closure(start):
    initial = (start, 0)
    words = {initial: ""}
    todo = deque([initial])
    edges = 0
    while todo:
        state, parity = todo.popleft()
        for i in range(5):
            if not (state & (1 << i)):
                continue
            nxt = (step(state, i), parity ^ (1 << i))
            edges += 1
            if nxt not in words:
                words[nxt] = words[state, parity] + LABELS[i]
                todo.append(nxt)
    return words, edges


def verify_start(start):
    words, edges = parity_closure(start)
    expected_nodes = {(end, p) for end in STATES for p in range(32)
                      if (start ^ end) == folded(p)}
    assert set(words) == expected_nodes
    assert len(words) == 20 and edges == 60
    endpoint_parities = defaultdict(set)
    for (end, p), word in words.items():
        states, actual_parity = run(start, word)
        assert states[-1] == end and actual_parity == p
        assert start ^ end == folded(p)
        endpoint_parities[end].add(p)
        for i, j in combinations(range(5), 2):
            assert q(start, i, j) ^ q(end, i, j) == ((p >> i) ^ (p >> j)) & 1
    assert set(endpoint_parities) == set(STATES)
    assert all(len(ps) == 2 and max(ps) == (min(ps) ^ ALL)
               for ps in endpoint_parities.values())
    assert endpoint_parities[start] == {0, ALL}
    loop = five_cycle(start)
    states, p = run(start, loop)
    assert len(loop) == 5 and sorted(loop) == sorted(LABELS)
    assert states[0] == states[-1] == start and len(set(states[:-1])) == 5
    assert p == ALL
    assert len(words[start, ALL]) == 5
    identified, ambiguous = [], []
    for alpha in range(32):
        possible = {end: {(alpha & p).bit_count() % 2 for p in ps}
                    for end, ps in endpoint_parities.items()}
        exact = all(len(values) == 1 for values in possible.values())
        assert exact == (alpha.bit_count() % 2 == 0)
        if exact:
            assert all(values == {(alpha & (start ^ end)).bit_count() % 2}
                       for end, values in possible.items())
            identified.append(bits(alpha))
        else:
            assert all(values == {0, 1} for values in possible.values())
            ambiguous.append(bits(alpha))
    assert len(identified) == len(ambiguous) == 16
    return {
        "start": name(start), "closed_product_nodes": len(words),
        "closed_product_directed_edges": edges,
        "endpoint_parities": {name(end): sorted(map(bits, ps))
                              for end, ps in sorted(endpoint_parities.items(), key=lambda e: name(e[0]))},
        "five_cycle": loop, "shortest_global_parity_flip_return": len(words[start, ALL]),
        "identified_linear_parities": identified,
        "ambiguous_linear_parities": ambiguous,
    }


def modulus_check(k):
    # Directly solve for a potential on the original ten-state graph for each
    # fixed per-label increment vector, independently of the algebraic formula.
    exact_vectors = []
    start = STATES[0]
    for weights in product(range(k), repeat=5):
        values = {start: 0}
        todo = deque([start])
        consistent = True
        while todo:
            state = todo.popleft()
            for i in range(5):
                if not state & (1 << i):
                    continue
                target = step(state, i)
                proposed = (values[state] + weights[i]) % k
                if target not in values:
                    values[target] = proposed
                    todo.append(target)
                elif values[target] != proposed:
                    consistent = False
        condition = all((2 * a) % k == 0 for a in weights) and sum(weights) % k == 0
        assert consistent == condition
        if consistent:
            exact_vectors.append(weights)
            origin = sum(weights[i] for i in range(5) if start & (1 << i)) % k
            assert all(v == (sum(weights[i] for i in range(5) if state & (1 << i)) - origin) % k
                       for state, v in values.items())
    assert len(exact_vectors) == (16 if k % 2 == 0 else 1)
    return {"modulus": k, "coefficient_vectors_checked": k ** 5,
            "endpoint_determined_vectors": len(exact_vectors),
            "criterion_matches_exact_potential_solver": True}


def main():
    original_edges = 0
    for state in STATES:
        for i in range(5):
            if not state & (1 << i):
                continue
            target = step(state, i)
            assert step(target, i) == state
            original_edges += 1
            for a, b in combinations(range(5), 2):
                assert q(state, a, b) ^ q(target, a, b) == int(i in (a, b))
    assert original_edges == 30
    by_start = [verify_start(s) for s in sorted(STATES, key=name)]
    quotient = {min(p, p ^ ALL) for p in range(32)}
    assert len(quotient) == 16
    endpoint_differences = {a ^ b for a in STATES for b in STATES}
    assert endpoint_differences == {folded(p) for p in range(32)}
    assert len(endpoint_differences) == 16

    start = sum(1 << LABELS.index(h) for h in "CDE")
    examples = []
    for word in ("E", "CADB", "CADBECADB"):
        states, p = run(start, word)
        assert name(states[-1]) == "ABE"
        examples.append({"word": word, "states": list(map(name, states)),
                         "N": len(word), "N_mod_2": len(word) % 2,
                         "count_parities_ABCDE": bits(p),
                         "critical_count": word.count("B") + word.count("C")})
    assert examples[0]["count_parities_ABCDE"] == examples[2]["count_parities_ABCDE"] == "00001"
    assert examples[1]["count_parities_ABCDE"] == "11110"
    return {
        "status": "PASS", "model_states": len(STATES), "model_directed_edges": original_edges,
        "parity_product_totals": {"starting_states": 10,
                                  "reachable_nodes_across_starts": sum(r["closed_product_nodes"] for r in by_start),
                                  "directed_edges_across_starts": sum(r["closed_product_directed_edges"] for r in by_start),
                                  "fixed_endpoint_pairs": 100,
                                  "parity_vectors_per_endpoint_pair": 2},
        "universal_parity_quotient_order": len(quotient),
        "classes_realized_from_each_fixed_start": 10,
        "classes_realized_across_all_endpoint_pairs": len(endpoint_differences),
        "identified_linear_parities": 16, "ambiguous_linear_parities": 16,
        "additive_modulus_checks": [modulus_check(k) for k in (2, 3, 4)],
        "same_endpoint_examples": examples,
        "by_start": by_start,
        "proof_scope": "finite product closure is exhaustive over all finite histories; arbitrary abelian groups covered by written proof",
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
```

## Appendix B. Primary parity result

**Filename:** `parity_record_results.json`  
**UTF-8 bytes:** 17068  
**SHA-256:** `c3f39e41eb4fcfc13cd4f38e8da3bdc7492a38f644faf68133165b7bc0ea26b1`

```json
{
  "additive_modulus_checks": [
    {
      "coefficient_vectors_checked": 32,
      "criterion_matches_exact_potential_solver": true,
      "endpoint_determined_vectors": 16,
      "modulus": 2
    },
    {
      "coefficient_vectors_checked": 243,
      "criterion_matches_exact_potential_solver": true,
      "endpoint_determined_vectors": 1,
      "modulus": 3
    },
    {
      "coefficient_vectors_checked": 1024,
      "criterion_matches_exact_potential_solver": true,
      "endpoint_determined_vectors": 16,
      "modulus": 4
    }
  ],
  "ambiguous_linear_parities": 16,
  "by_start": [
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "00000",
          "11111"
        ],
        "ABD": [
          "00110",
          "11001"
        ],
        "ABE": [
          "00101",
          "11010"
        ],
        "ACD": [
          "01010",
          "10101"
        ],
        "ACE": [
          "01001",
          "10110"
        ],
        "ADE": [
          "01111",
          "10000"
        ],
        "BCD": [
          "01101",
          "10010"
        ],
        "BCE": [
          "01110",
          "10001"
        ],
        "BDE": [
          "01000",
          "10111"
        ],
        "CDE": [
          "00100",
          "11011"
        ]
      },
      "five_cycle": "ADBEC",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ABC"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "00110",
          "11001"
        ],
        "ABD": [
          "00000",
          "11111"
        ],
        "ABE": [
          "00011",
          "11100"
        ],
        "ACD": [
          "01100",
          "10011"
        ],
        "ACE": [
          "01111",
          "10000"
        ],
        "ADE": [
          "01001",
          "10110"
        ],
        "BCD": [
          "01011",
          "10100"
        ],
        "BCE": [
          "01000",
          "10111"
        ],
        "BDE": [
          "01110",
          "10001"
        ],
        "CDE": [
          "00010",
          "11101"
        ]
      },
      "five_cycle": "ACBED",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ABD"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "00101",
          "11010"
        ],
        "ABD": [
          "00011",
          "11100"
        ],
        "ABE": [
          "00000",
          "11111"
        ],
        "ACD": [
          "01111",
          "10000"
        ],
        "ACE": [
          "01100",
          "10011"
        ],
        "ADE": [
          "01010",
          "10101"
        ],
        "BCD": [
          "01000",
          "10111"
        ],
        "BCE": [
          "01011",
          "10100"
        ],
        "BDE": [
          "01101",
          "10010"
        ],
        "CDE": [
          "00001",
          "11110"
        ]
      },
      "five_cycle": "ACBDE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ABE"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01010",
          "10101"
        ],
        "ABD": [
          "01100",
          "10011"
        ],
        "ABE": [
          "01111",
          "10000"
        ],
        "ACD": [
          "00000",
          "11111"
        ],
        "ACE": [
          "00011",
          "11100"
        ],
        "ADE": [
          "00101",
          "11010"
        ],
        "BCD": [
          "00111",
          "11000"
        ],
        "BCE": [
          "00100",
          "11011"
        ],
        "BDE": [
          "00010",
          "11101"
        ],
        "CDE": [
          "01110",
          "10001"
        ]
      },
      "five_cycle": "ABCED",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ACD"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01001",
          "10110"
        ],
        "ABD": [
          "01111",
          "10000"
        ],
        "ABE": [
          "01100",
          "10011"
        ],
        "ACD": [
          "00011",
          "11100"
        ],
        "ACE": [
          "00000",
          "11111"
        ],
        "ADE": [
          "00110",
          "11001"
        ],
        "BCD": [
          "00100",
          "11011"
        ],
        "BCE": [
          "00111",
          "11000"
        ],
        "BDE": [
          "00001",
          "11110"
        ],
        "CDE": [
          "01101",
          "10010"
        ]
      },
      "five_cycle": "ABCDE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ACE"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01111",
          "10000"
        ],
        "ABD": [
          "01001",
          "10110"
        ],
        "ABE": [
          "01010",
          "10101"
        ],
        "ACD": [
          "00101",
          "11010"
        ],
        "ACE": [
          "00110",
          "11001"
        ],
        "ADE": [
          "00000",
          "11111"
        ],
        "BCD": [
          "00010",
          "11101"
        ],
        "BCE": [
          "00001",
          "11110"
        ],
        "BDE": [
          "00111",
          "11000"
        ],
        "CDE": [
          "01011",
          "10100"
        ]
      },
      "five_cycle": "ABDCE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "ADE"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01101",
          "10010"
        ],
        "ABD": [
          "01011",
          "10100"
        ],
        "ABE": [
          "01000",
          "10111"
        ],
        "ACD": [
          "00111",
          "11000"
        ],
        "ACE": [
          "00100",
          "11011"
        ],
        "ADE": [
          "00010",
          "11101"
        ],
        "BCD": [
          "00000",
          "11111"
        ],
        "BCE": [
          "00011",
          "11100"
        ],
        "BDE": [
          "00101",
          "11010"
        ],
        "CDE": [
          "01001",
          "10110"
        ]
      },
      "five_cycle": "BACED",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "BCD"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01110",
          "10001"
        ],
        "ABD": [
          "01000",
          "10111"
        ],
        "ABE": [
          "01011",
          "10100"
        ],
        "ACD": [
          "00100",
          "11011"
        ],
        "ACE": [
          "00111",
          "11000"
        ],
        "ADE": [
          "00001",
          "11110"
        ],
        "BCD": [
          "00011",
          "11100"
        ],
        "BCE": [
          "00000",
          "11111"
        ],
        "BDE": [
          "00110",
          "11001"
        ],
        "CDE": [
          "01010",
          "10101"
        ]
      },
      "five_cycle": "BACDE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "BCE"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "01000",
          "10111"
        ],
        "ABD": [
          "01110",
          "10001"
        ],
        "ABE": [
          "01101",
          "10010"
        ],
        "ACD": [
          "00010",
          "11101"
        ],
        "ACE": [
          "00001",
          "11110"
        ],
        "ADE": [
          "00111",
          "11000"
        ],
        "BCD": [
          "00101",
          "11010"
        ],
        "BCE": [
          "00110",
          "11001"
        ],
        "BDE": [
          "00000",
          "11111"
        ],
        "CDE": [
          "01100",
          "10011"
        ]
      },
      "five_cycle": "BADCE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "BDE"
    },
    {
      "ambiguous_linear_parities": [
        "10000",
        "01000",
        "00100",
        "11100",
        "00010",
        "11010",
        "10110",
        "01110",
        "00001",
        "11001",
        "10101",
        "01101",
        "10011",
        "01011",
        "00111",
        "11111"
      ],
      "closed_product_directed_edges": 60,
      "closed_product_nodes": 20,
      "endpoint_parities": {
        "ABC": [
          "00100",
          "11011"
        ],
        "ABD": [
          "00010",
          "11101"
        ],
        "ABE": [
          "00001",
          "11110"
        ],
        "ACD": [
          "01110",
          "10001"
        ],
        "ACE": [
          "01101",
          "10010"
        ],
        "ADE": [
          "01011",
          "10100"
        ],
        "BCD": [
          "01001",
          "10110"
        ],
        "BCE": [
          "01010",
          "10101"
        ],
        "BDE": [
          "01100",
          "10011"
        ],
        "CDE": [
          "00000",
          "11111"
        ]
      },
      "five_cycle": "CADBE",
      "identified_linear_parities": [
        "00000",
        "11000",
        "10100",
        "01100",
        "10010",
        "01010",
        "00110",
        "11110",
        "10001",
        "01001",
        "00101",
        "11101",
        "00011",
        "11011",
        "10111",
        "01111"
      ],
      "shortest_global_parity_flip_return": 5,
      "start": "CDE"
    }
  ],
  "classes_realized_across_all_endpoint_pairs": 16,
  "classes_realized_from_each_fixed_start": 10,
  "identified_linear_parities": 16,
  "model_directed_edges": 30,
  "model_states": 10,
  "parity_product_totals": {
    "directed_edges_across_starts": 600,
    "fixed_endpoint_pairs": 100,
    "parity_vectors_per_endpoint_pair": 2,
    "reachable_nodes_across_starts": 200,
    "starting_states": 10
  },
  "proof_scope": "finite product closure is exhaustive over all finite histories; arbitrary abelian groups covered by written proof",
  "same_endpoint_examples": [
    {
      "N": 1,
      "N_mod_2": 1,
      "count_parities_ABCDE": "00001",
      "critical_count": 0,
      "states": [
        "CDE",
        "ABE"
      ],
      "word": "E"
    },
    {
      "N": 4,
      "N_mod_2": 0,
      "count_parities_ABCDE": "11110",
      "critical_count": 2,
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CADB"
    },
    {
      "N": 9,
      "N_mod_2": 1,
      "count_parities_ABCDE": "00001",
      "critical_count": 4,
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CADBECADB"
    }
  ],
  "status": "PASS",
  "universal_parity_quotient_order": 16
}
```

## Appendix C. Independent original-matrix checker

**Filename:** `additive_endpoint_audit.py`  
**UTF-8 bytes:** 6286  
**SHA-256:** `ad5ff1adcfd3f8c80e602483788dfb1352a9bb395541301e2507a33a0de88fc9`

```python
#!/usr/bin/env python3
"""Independent original-matrix audit of additive endpoint records.

The general abelian-group theorem is proved separately. The finite cyclic-group
checks below compare a state/value reachability test with its exact criterion.
"""

from collections import Counter, deque
from itertools import combinations, product
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled.")

LABELS = "ABCDE"
F = frozenset(range(1, 7))
H = frozenset((1, 2, 3))
STATES = tuple("".join(c) for c in combinations(LABELS, 3))


def matrix(state):
    return tuple(H if label in state else F - H for label in LABELS)


def original_step(state, h):
    old = matrix(state)
    hi = LABELS.index(h)
    assert all(sum(i in c for j, c in enumerate(old) if j != hi) == 2 for i in F)
    new = tuple(c if j == hi else F - c for j, c in enumerate(old))
    name = "".join(label for label, col in zip(LABELS, new) if col == H)
    assert new == matrix(name) and name in STATES
    return name


EDGES = {s: {h: original_step(s, h) for h in s} for s in STATES}
assert sum(map(len, EDGES.values())) == 30
for s in STATES:
    for h, t in EDGES[s].items():
        assert EDGES[t][h] == s


def run(start, word):
    states = [start]
    for h in word:
        states.append(EDGES[states[-1]][h])
    return tuple(states)


def parities(word):
    return tuple(word.count(h) % 2 for h in LABELS)


def bits(state):
    return tuple(int(h in state) for h in LABELS)


def q(state, i, j):
    cols = matrix(state)
    return len(cols[LABELS.index(i)] & cols[LABELS.index(j)]) // 3


def parity_product(start):
    initial = (start, (0,) * 5)
    witnesses = {initial: ""}
    pending = deque([initial])
    while pending:
        s, p = pending.popleft()
        for h, t in EDGES[s].items():
            new_p = tuple(value ^ int(label == h) for label, value in zip(LABELS, p))
            key = t, new_p
            if key not in witnesses:
                witnesses[key] = witnesses[s, p] + h
                pending.append(key)
    return witnesses


parity_results = []
for start in STATES:
    reached = parity_product(start)
    assert len(reached) == 20
    grouped = {s: [] for s in STATES}
    for (end, p), word in reached.items():
        assert run(start, word)[-1] == end and parities(word) == p
        calculated = tuple(x ^ (sum(p) % 2) ^ r for x, r in zip(bits(start), p))
        assert calculated == bits(end)
        for i, j in combinations(range(5), 2):
            assert q(start, LABELS[i], LABELS[j]) ^ q(end, LABELS[i], LABELS[j]) == p[i] ^ p[j]
        grouped[end].append(p)
    assert all(len(values) == 2 and all(a ^ b == 1 for a, b in zip(*values))
               for values in grouped.values())
    quotient_image = {tuple(p[0] ^ pi for pi in p[1:]) for _, p in reached}
    assert len(quotient_image) == 10
    parity_results.append({"start": start, "reachable_state_parity_pairs": len(reached),
                           "reachable_quotient_classes": len(quotient_image),
                           "every_endpoint_has_complementary_parity_pair": True})

# Explicit fixed-start lattice generators. Both compared words are closed.
generator_witnesses = []
for label, word, comparison in (("A", "AA", ""), ("B", "BB", ""),
                                ("C", "CC", ""), ("D", "ADDA", "AA"),
                                ("E", "AEEA", "AA")):
    assert run("ABC", word)[-1] == run("ABC", comparison)[-1] == "ABC"
    difference = tuple(word.count(h) - comparison.count(h) for h in LABELS)
    assert difference == tuple(2 * int(h == label) for h in LABELS)
    generator_witnesses.append({"generator": "2e_" + label, "word": word,
                                "comparison": comparison, "difference": difference})
assert run("ABC", "ADBEC")[-1] == "ABC"
assert tuple("ADBEC".count(h) for h in LABELS) == (1,) * 5


def endpoint_values(weights, modulus):
    # Exact finite state/value reachability, with no cutoff on word length.
    seen = {("ABC", 0)}
    todo = deque(seen)
    while todo:
        state, value = todo.popleft()
        for h, target in EDGES[state].items():
            key = target, (value + weights[LABELS.index(h)]) % modulus
            if key not in seen:
                seen.add(key)
                todo.append(key)
    return {s: {value for state, value in seen if state == s} for s in STATES}


cyclic_classification = []
for modulus in (2, 3, 4):
    successful = []
    for weights in product(range(modulus), repeat=5):
        actual = all(len(values) == 1 for values in endpoint_values(weights, modulus).values())
        predicted = all(2 * w % modulus == 0 for w in weights) and sum(weights) % modulus == 0
        assert actual == predicted, (modulus, weights)
        if actual:
            successful.append(weights)
    expected = 1 if modulus % 2 else 16
    assert len(successful) == expected
    cyclic_classification.append({"modulus": modulus, "weight_vectors_checked": modulus ** 5,
                                   "endpoint_determined_weight_vectors": len(successful)})

small_witness = []
for word in ("E", "CADB"):
    states = run("CDE", word)
    assert states[-1] == "ABE"
    small_witness.append({"word": word, "states": states, "N": len(word),
                          "operation_parities": parities(word),
                          "relative_parities_to_A": tuple(parities(word)[0] ^ b
                                                            for b in parities(word)[1:])})
assert small_witness[0]["relative_parities_to_A"] == small_witness[1]["relative_parities_to_A"]
assert all(a ^ b == 1 for a, b in zip(small_witness[0]["operation_parities"],
                                     small_witness[1]["operation_parities"]))

print(json.dumps({
    "status": "PASS",
    "model": {"states": 10, "directed_edges": 30, "original_matrix_rule_checked": True},
    "all_start_parity_product_checks": parity_results,
    "lattice_generators_at_ABC": generator_witnesses,
    "all_ones_generator": {"word": "ADBEC", "initial_and_final": "ABC"},
    "cyclic_group_classification": cyclic_classification,
    "same_endpoint_complementary_parities_witness": small_witness,
    "general_group_proof_is_not_inferred_from_finite_modulus_checks": True,
}, indent=2, sort_keys=True))
```

## Appendix D. Independent original-matrix result

**Filename:** `additive_endpoint_audit.json`  
**UTF-8 bytes:** 4024  
**SHA-256:** `840bb7b45304c0e5bbb9b452c49ce1414507fb6cf8c870597f3cf7745adf81a1`

```json
{
  "all_ones_generator": {
    "initial_and_final": "ABC",
    "word": "ADBEC"
  },
  "all_start_parity_product_checks": [
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ABC"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ABD"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ABE"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ACD"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ACE"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "ADE"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "BCD"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "BCE"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "BDE"
    },
    {
      "every_endpoint_has_complementary_parity_pair": true,
      "reachable_quotient_classes": 10,
      "reachable_state_parity_pairs": 20,
      "start": "CDE"
    }
  ],
  "cyclic_group_classification": [
    {
      "endpoint_determined_weight_vectors": 16,
      "modulus": 2,
      "weight_vectors_checked": 32
    },
    {
      "endpoint_determined_weight_vectors": 1,
      "modulus": 3,
      "weight_vectors_checked": 243
    },
    {
      "endpoint_determined_weight_vectors": 16,
      "modulus": 4,
      "weight_vectors_checked": 1024
    }
  ],
  "general_group_proof_is_not_inferred_from_finite_modulus_checks": true,
  "lattice_generators_at_ABC": [
    {
      "comparison": "",
      "difference": [
        2,
        0,
        0,
        0,
        0
      ],
      "generator": "2e_A",
      "word": "AA"
    },
    {
      "comparison": "",
      "difference": [
        0,
        2,
        0,
        0,
        0
      ],
      "generator": "2e_B",
      "word": "BB"
    },
    {
      "comparison": "",
      "difference": [
        0,
        0,
        2,
        0,
        0
      ],
      "generator": "2e_C",
      "word": "CC"
    },
    {
      "comparison": "AA",
      "difference": [
        0,
        0,
        0,
        2,
        0
      ],
      "generator": "2e_D",
      "word": "ADDA"
    },
    {
      "comparison": "AA",
      "difference": [
        0,
        0,
        0,
        0,
        2
      ],
      "generator": "2e_E",
      "word": "AEEA"
    }
  ],
  "model": {
    "directed_edges": 30,
    "original_matrix_rule_checked": true,
    "states": 10
  },
  "same_endpoint_complementary_parities_witness": [
    {
      "N": 1,
      "operation_parities": [
        0,
        0,
        0,
        0,
        1
      ],
      "relative_parities_to_A": [
        0,
        0,
        0,
        1
      ],
      "states": [
        "CDE",
        "ABE"
      ],
      "word": "E"
    },
    {
      "N": 4,
      "operation_parities": [
        1,
        1,
        1,
        1,
        0
      ],
      "relative_parities_to_A": [
        0,
        0,
        0,
        1
      ],
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CADB"
    }
  ],
  "status": "PASS"
}
```

## Appendix E. Bounded-context occurrence checker

**Filename:** `bounded_context_occurrence_check.py`  
**UTF-8 bytes:** 6460  
**SHA-256:** `48f9fd5435dbe0e3f86bd583df4235b116e5a00216c5d637727bacc6646359ac`

```python
#!/usr/bin/env python3
"""Bounded local transition context cannot assign unique occurrence identities.

Original 6-by-5 incidence operation, restricted to the declared ten-state
component. All global indices below are checker annotations. A descriptor
receives only a centered ordered window of original transition data, with
relative offsets. No observation mechanism or additional model state is added.
"""

from itertools import combinations
import hashlib
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled; do not use -O or -OO.")

LABELS = "ABCDE"
STATES = tuple("".join(c) for c in combinations(LABELS, 3))
PAIRS = tuple(combinations(range(5), 2))


def matrix(state):
    return tuple(tuple(int((row < 3) == (label in state))
                       for label in LABELS) for row in range(6))


def admitted(source, label):
    retained = LABELS.index(label)
    return all(sum(value for j, value in enumerate(row) if j != retained) == 2
               for row in source)


def step(source, label):
    assert admitted(source, label)
    retained = LABELS.index(label)
    return tuple(tuple(value if j == retained else 1 - value
                       for j, value in enumerate(row)) for row in source)


def active(source):
    return tuple(h for h in LABELS if admitted(source, h))


def overlaps(source):
    return tuple(sum(row[i] * row[j] for row in source) for i, j in PAIRS)


def effects(source, target):
    added = tuple((i + 1, LABELS[j]) for i in range(6) for j in range(5)
                  if source[i][j] == 0 and target[i][j] == 1)
    removed = tuple((i + 1, LABELS[j]) for i in range(6) for j in range(5)
                    if source[i][j] == 1 and target[i][j] == 0)
    return added, removed


def event(source, label, target):
    # This contains more local information than the three-channel readout.
    added, removed = effects(source, target)
    before, after = active(source), active(target)
    return {
        "source_full_matrix": source,
        "operation_type": label,
        "target_full_matrix": target,
        "source_overlaps": overlaps(source),
        "target_overlaps": overlaps(target),
        "source_admitted_types": before,
        "target_admitted_types": after,
        "opened_types": tuple(h for h in after if h not in before),
        "closed_types": tuple(h for h in before if h not in after),
        "added_relations": added,
        "removed_relations": removed,
    }


def history(initial, label, length):
    states = [initial]
    events = []
    for _ in range(length):
        target = step(states[-1], label)
        events.append(event(states[-1], label, target))
        states.append(target)
    return states, events


def centered(events, center, radius):
    # center is one-based; no absolute event index is included in the output.
    return tuple({"relative_offset": offset, "transition": events[center + offset - 1]}
                 for offset in range(-radius, radius + 1))


def checksum(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


cases = 0
local_event_pairs = 0
examples = []
for state in STATES:
    initial = matrix(state)
    for label in LABELS:
        assert admitted(initial, label) == (label in state)
        if label not in state:
            continue
        assert step(step(initial, label), label) == initial
        for radius in range(33):
            length = 2 * radius + 6
            first_center, second_center = radius + 2, radius + 4
            states, events = history(initial, label, length)
            assert states[-1] == initial
            assert first_center != second_center
            # Neither observed window contains a parent boundary event or state.
            for center in (first_center, second_center):
                assert 1 < center - radius
                assert center + radius < length
                assert 0 < center - radius - 1
                assert center + radius < len(states) - 1
            first = centered(events, first_center, radius)
            second = centered(events, second_center, radius)
            assert len(first) == len(second) == 2 * radius + 1
            assert first == second
            assert checksum(first) == checksum(second)
            # Giving only the past part cannot repair the full-context collision.
            assert first[:radius + 1] == second[:radius + 1]
            # Global position or distance to a scope boundary WOULD distinguish
            # these occurrences, but is deliberately not local descriptor input.
            assert first_center != second_center
            assert length - first_center != length - second_center
            assert (first_center - 1, length - first_center) != (
                    second_center - 1, length - second_center)
            cases += 1
            local_event_pairs += 2 * radius + 1
            if state == "ABC" and label == "A" and radius in (0, 1, 2, 8, 32):
                examples.append({
                    "initial_full_state": state,
                    "repeated_operation_type": label,
                    "radius": radius,
                    "parent_operation_count": length,
                    "distinct_centers_checker_only": [first_center, second_center],
                    "window_length_in_events": len(first),
                    "equal_context_sha256": checksum(first),
                    "windows_equal_entrywise": True,
                    "parent_boundary_roles_outside_both_windows": True,
                })

assert cases == 10 * 3 * 33 == 990
assert local_event_pairs == 30 * sum(2 * r + 1 for r in range(33)) == 32670
print(json.dumps({
    "status": "PASS",
    "original_full_states": len(STATES),
    "directed_primitive_edges": 30,
    "radii_checked": [0, 32],
    "equal_context_pairs": cases,
    "entrywise_local_event_pairs_checked": local_event_pairs,
    "general_proof_basis": "admitted two-step return and two-periodic event data",
    "descriptor_scope": {
        "ordered_full_transition_windows": True,
        "relative_positions_included": True,
        "global_event_positions_included": False,
        "boundary_distance_included": False,
        "external_occurrence_identifiers_included": False,
        "additional_state_or_acquisition_mechanism_introduced": False,
    },
    "examples": examples,
}, indent=2, sort_keys=True))
```

## Appendix F. Bounded-context occurrence result

**Filename:** `bounded_context_occurrence_results.json`  
**UTF-8 bytes:** 2844  
**SHA-256:** `4e37016aaf615cedbe1cb2952e64ae1b72c8f9d0de56b8296ebbaf67d5eb905b`

```json
{
  "descriptor_scope": {
    "additional_state_or_acquisition_mechanism_introduced": false,
    "boundary_distance_included": false,
    "external_occurrence_identifiers_included": false,
    "global_event_positions_included": false,
    "ordered_full_transition_windows": true,
    "relative_positions_included": true
  },
  "directed_primitive_edges": 30,
  "entrywise_local_event_pairs_checked": 32670,
  "equal_context_pairs": 990,
  "examples": [
    {
      "distinct_centers_checker_only": [
        2,
        4
      ],
      "equal_context_sha256": "22cfbe572bd5e00bc43d06ef5321707e2f7f6e864b7cdda113f88ba2d0b681f4",
      "initial_full_state": "ABC",
      "parent_boundary_roles_outside_both_windows": true,
      "parent_operation_count": 6,
      "radius": 0,
      "repeated_operation_type": "A",
      "window_length_in_events": 1,
      "windows_equal_entrywise": true
    },
    {
      "distinct_centers_checker_only": [
        3,
        5
      ],
      "equal_context_sha256": "9ca68ea768731b5c658d8847c0ace96c41e8b7d4c3a95410b441504832374ddf",
      "initial_full_state": "ABC",
      "parent_boundary_roles_outside_both_windows": true,
      "parent_operation_count": 8,
      "radius": 1,
      "repeated_operation_type": "A",
      "window_length_in_events": 3,
      "windows_equal_entrywise": true
    },
    {
      "distinct_centers_checker_only": [
        4,
        6
      ],
      "equal_context_sha256": "53ec044bf7903aadf24b275a4ec47659e323ba51dd0a820570e1e45f1f099a77",
      "initial_full_state": "ABC",
      "parent_boundary_roles_outside_both_windows": true,
      "parent_operation_count": 10,
      "radius": 2,
      "repeated_operation_type": "A",
      "window_length_in_events": 5,
      "windows_equal_entrywise": true
    },
    {
      "distinct_centers_checker_only": [
        10,
        12
      ],
      "equal_context_sha256": "9b27a6a87772cd5725957ee499c7598b12278ab3333a1dba49b3d9fc10620c2a",
      "initial_full_state": "ABC",
      "parent_boundary_roles_outside_both_windows": true,
      "parent_operation_count": 22,
      "radius": 8,
      "repeated_operation_type": "A",
      "window_length_in_events": 17,
      "windows_equal_entrywise": true
    },
    {
      "distinct_centers_checker_only": [
        34,
        36
      ],
      "equal_context_sha256": "2ab309e6a85a6c897243ea69cc453155bae7930405b8ed2d9afed22c8de0c11b",
      "initial_full_state": "ABC",
      "parent_boundary_roles_outside_both_windows": true,
      "parent_operation_count": 70,
      "radius": 32,
      "repeated_operation_type": "A",
      "window_length_in_events": 65,
      "windows_equal_entrywise": true
    }
  ],
  "general_proof_basis": "admitted two-step return and two-periodic event data",
  "original_full_states": 10,
  "radii_checked": [
    0,
    32
  ],
  "status": "PASS"
}
```
