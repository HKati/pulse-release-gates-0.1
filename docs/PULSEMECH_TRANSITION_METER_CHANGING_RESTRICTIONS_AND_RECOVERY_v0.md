# PULSEmech — Changing operation restrictions and relational recovery (v0)

**Date:** 2026-12-23.  
**Research:** EPLabsAI human–AI workshop.  
**Status:** non-normative finite-model research checkpoint; reader / audit surface.  
**Source revision:** `2fd51779991aac45a12e8f515840c4d4f6f1a059`.

```text
document_role: supporting_research_checkpoint
language: en
model_scope: ten_state_two_sheet_component_with_declared_changing_operation_bans
evidence_kind: finite_model_proof_and_local_calculation
physical_time_correspondence: open
authority_effect: none
```

## 1. Research question and result

The [preceding restriction study][restrictions] showed that a fixed operation ban can remove a later connection while preserving immediate availability. Its Section 6 identifies the next obligation: when restrictions change, their change rule or observed change events must also be supplied.

This checkpoint declares such a rule and asks which target relations can be recovered and maintained against every restriction sequence admitted by that rule. The current restriction is disclosed before a response operation is selected and remains fixed during that operation.

In the original ten-state component, every fixed ban of at most one label leaves the graph connected. Nevertheless, changing one-label bans can prevent return to a specified endpoint and can prevent one direction of a specified relational change indefinitely. The opposite relational change can be guaranteed within two operations and maintained during continued operation by an explicit response strategy. Two simultaneous bans remove that guarantee.

The result separates fixed-mask path existence, a guarantee against changing restrictions, and actual execution. It applies finite reachability and invariant-set arguments to the existing project model. The change protocol and response strategy are declared additions; the original mechanism does not supply their implementation.

## 2. Original incidence model and selected component

Retain $F=\{1,2,3,4,5,6\}$, named columns $L=\{A,B,C,D,E\}$, and $M\in\{0,1\}^{6\times5}$, with three partners in every column. Operation $T_h$ retains column h and complements every other column in F. It is originally admissible exactly when

$$
\sum_{j\ne h}M_{ij}=2\qquad\text{for every }i\in F.
$$

The [existing model][model] establishes $H=MM^{\mathsf T}$ invariance, the admitted inverse $T_h^2M=M$, and the second-sheet overlap update. For distinct i,j,

$$
G_{ij}(T_hM)=
\begin{cases}
3-G_{ij}(M),&h\in\{i,j\},\\
G_{ij}(M),&h\notin\{i,j\},
\end{cases}
\qquad G=M^{\mathsf T}M.
$$

In the selected component, each column is either `123` or `456`. Name a state X by the three labels carrying `123`. The other two carry `456`. The original rule becomes

$$
X\subseteq L,\quad |X|=3,\qquad P(X)=X,\qquad T_h(X)=\{h\}\cup(L\setminus X),\ h\in X.
$$

There are ten full named states and thirty directed admitted edges. The direct checker reconstructs them from the six-row incidence guard and full-column complementation. A separate checker uses the reduced subset formula and compares the resulting edges and calculations.

## 3. Declared changing-control protocol

Choose a maximum simultaneous ban count $k\in\{0,1,2\}$. Each decision round has this order:

1. The restriction setter observes the current state X and declares a set $Z\subseteq L$, with $|Z|\le k$.
2. The response selector observes X and Z and chooses $h\in X\setminus Z$.
3. That original operation executes while Z remains fixed. Another restriction may then be declared.

Every state has three originally admissible labels, so these budgets always leave at least one operation. The restriction setter may depend on the complete past. Bounds below count completed original operations. The model includes neither an external clock that advances a restriction while X is unchanged nor a separate waiting operation.

A target Q is **guaranteed reachable** from X if there exists a response strategy that reaches Q after finitely many operations for every permitted restriction strategy. A target already satisfied counts as reached with zero operations. **Continued maintenance** requires a response strategy that keeps the relation satisfied after every further operation; stopping does not establish this property.

The decisive one-round quantifier order is $\forall Z\,\exists h$: the response can depend on the disclosed restriction. A protocol that permits the restriction setter to revoke the selected operation before it executes requires a different analysis.

## 4. A pair relation with unequal recovery guarantees

For D,E define

$$
g(X)=G_{DE}(X),\qquad p(X)=|X\cap\{D,E\}|.
$$

The two columns have equal partner sets exactly when $p=0$ or $p=2$, giving $g=3$. They have disjoint partner sets exactly when $p=1$, giving $g=0$. These descriptions refer to partner sets in this finite incidence model.

The complete local calculation is:

| Current p | Admitted labels in D,E | Admitted labels outside D,E |
|---:|---|---|
| 0 | None | Three; every one produces p=2 |
| 1 | One; it produces p=2 | Two; each preserves p=1 |
| 2 | Two; each produces p=1 | One; it produces p=0 |

The table follows directly from retaining h and complementing the other four columns. It also shows why the value g alone is not a complete response description: the equal-partner case contains both p=0 and p=2, with different available moves.

### Theorem: recovery and maintenance under one changing ban

With $k=1$, a response strategy can reach $g=0$ from every full state within two completed operations and maintain $g=0$ through every later operation, against every permitted restriction strategy.

**Proof.** At p=0, any remaining operation leads to p=2. At p=2, both D and E are admissible, so one ban leaves at least one of these two operations; selecting it reaches p=1. At p=1, two admissible labels lie outside D,E, so one ban leaves at least one preserving operation. Selecting such an operation keeps p=1.

Equivalently, the reachability rank is

$$
V(X)=\begin{cases}0,&p=1,\\1,&p=2,\\2,&p=0.\end{cases}
$$

At every non-target state, a permitted response reduces V. At the target, a permitted response preserves it at zero. From ABC the bound two is exact: every first operation produces p=2 and g=3.

For implementation as a declared selector, first inspect g and the available labels. When g=3, select a remaining D/E label if one exists; otherwise select any remaining label. When g=0, select a remaining label outside D,E. The table proves that every required choice exists under $k=1$.

The theorem is a strategy guarantee. Arbitrary admitted choices need not achieve the target. For example, the infinite sequence `AA…` alternates ABC and ADE while preserving g=3, even under a fixed D ban.

### Sharp budget boundary

For $k=2$, banning both D and E keeps the four states $\{ABC,ADE,BDE,CDE\}$ closed and prevents g=0 from each of them. At a state with g=0, banning its two admissible labels outside D,E forces its sole D/E operation, making g=3. Thus both the global reachability guarantee and continued maintenance fail when two simultaneous bans are permitted.

## 5. The reverse relation can be prevented with alternating single bans

From a state with p=1, exactly one of D,E is originally admissible. Ban that label. Both remaining operations lie outside the pair, preserve g=0, and exchange which member of the pair is admissible. Repeating this rule prevents every finite return to g=3.

From ABD, the ban sequence is therefore

```text
D, E, D, E, D, E, ...
```

The next entry applies after the previous original operation completes. Starting from a state containing E but not D uses the opposite phase. The entire sequence may be specified initially: it does not depend on which remaining A/B/C operation is selected.

Both D and E are unbanned on alternating decisions, but each is banned whenever it becomes originally admissible. Two response operations remain available at every decision. The direct checker closes the state-and-ban-phase graph from all six g=0 origins; each closure has six nodes, all with g=0. The induction above excludes every finite return without a length cutoff.

Every fixed empty or singleton ban leaves all ten full states connected, as established in [the prior structural analysis][between] and reproduced by the checker. A union of the operations unbanned at some decision therefore does not determine executable paths under changing restrictions. Availability must coincide with original admissibility at the same decision.

The equality relation g=3 also lacks a continued-maintenance strategy under $k=1$. At p=2 the sole preserving label lies outside D,E; banning it forces p=1. At p=0 any operation first produces p=2, so the setter can force a departure from equality within two completed operations.

This asymmetry concerns guarantees under the declared changing protocol. Every individual original operation remains an involution.

## 6. Recovering a relation and recovering an exact earlier state

Start at ABD and execute the original word DC:

$$
ABD\xrightarrow{D}CDE\xrightarrow{C}ABC.
$$

Introduce the changing protocol at ABC. The earlier relation g=0 can be restored within two operations under $k=1$. Restoring the complete earlier state ABD cannot be guaranteed under the same protocol.

The target ABD has exactly three incoming neighbours. The following restriction strategy blocks its entrance:

| Current state | Banned label |
|---|---|
| ACE | A |
| BCE | B |
| CDE | D |
| Every other non-target state | None |

All nine non-target states remain closed, and at least two operations remain available everywhere. Every mask used by this strategy, if frozen globally, would leave the full ten-state graph connected.

Restoring g=0 admits six possible full states, so it is a weaker requirement than restoring ABD. For example, when D is banned at CDE, the E response reaches ABE, which satisfies g=0 while having different full partner assignments. An application must identify which of these requirements its function actually needs.

## 7. Exact finite certificates

For a target set Q and budget k, let $W_0=Q$. Define

$$
W_{r+1}=W_r\cup\left\{X:\#\{h\in X:T_h(X)\in W_r\}\ge k+1\right\}.
$$

The condition is equivalent to

$$
\forall Z\subseteq L,\ |Z|\le k,\quad\exists h\in X\setminus Z:\ T_h(X)\in W_r.
$$

If at least k+1 labels lead into $W_r$, k bans cannot remove all of them. If at most k do so, the setter can ban every such label. The first layer containing X gives a guaranteed operation bound. Each successful response can decrease that layer index.

The finite iteration stops. Outside its final set, at most k labels per state lead into it. Banning those labels keeps every response outside forever; for the tested budgets at least one response remains. This supplies a complete reachability classification, including all-length exclusion certificates.

For continued maintenance, start with $K_0=Q$ and iterate

$$
K_{r+1}=\left\{X\in K_r:\#\{h\in X:T_h(X)\in K_r\}\ge k+1\right\}.
$$

The final set is exactly the part of Q that a response strategy can preserve through continuing operations. Remaining states have a preserving response for every allowed ban. At each removed layer, a permitted ban forces a move into a previously removed layer or outside Q, giving a finite exit certificate.

These are finite reachability and controlled-invariance arguments. The mathematical contribution of this checkpoint is their explicit application, constructive relational strategies and exact intervention boundary in the project model; no general-theory priority is claimed.

### Computed target sets

Counts include states that already satisfy the target at entry.

| Target | Guaranteed reachability, k=0 | k=1 | k=2 |
|---|---:|---:|---:|
| Exact ABD | 10 | 1 | 1 |
| g=0, six target states | 10 | 10 | 6 |
| g=3, four target states | 10 | 4 | 4 |

| Relation maintained after every further operation | k=0 | k=1 | k=2 |
|---|---:|---:|---:|
| g=0 | 6 | 6 | 0 |
| g=3 | 4 | 0 | 0 |

The local three-value proof applies to any selected pair by permuting the five persistent names. The compact cross-check verifies the transition multiplicities for all ten pairs at all ten states.

## 8. Relation to RVE, participation and the research boundary

The [existing participation theorem][participation] shows that a change in a selected pair overlap requires an odd total number of operations from that pair. The changing-ban construction prevents the required participation by blocking it precisely at admissible states, even though neither label remains permanently banned. The recovery strategy uses the two currently admissible members when both are available, leaving one response after any single ban.

Three questions must therefore remain distinct: whether a path exists under a fixed restriction, whether a response strategy succeeds against a declared class of changing restrictions, and whether such a strategy was actually executed. Their quantifiers and evidence requirements differ.

For RVE, the preservation target must also be explicit. Exact endpoint recovery and pair-relation recovery have different answers under the same protocol. The list of labels occasionally unbanned fails to preserve the joint relation between current state, original admissibility and restriction.

This checkpoint adds a response strategy and a restriction protocol to the finite study. It establishes neither an intrinsic operation-selection law nor a physical implementation. The operation bound is a mathematical response bound, with no inference of elapsed physical time or an inherent arrow of time. Connecting the declared operation-access restriction to neural capability removal, actual recovery or safety functions remains a separate evidence obligation.

## 9. Reproducibility

The appendices preserve both complete Python programs, deterministic outputs, verification metadata and pinned project sources. They use Python 3.10+ and the standard library, with assertions enabled.

- The direct checker reconstructs all ten incidence states and thirty directed edges, verifies H invariance and every pair-overlap edge update, and checks all six frozen masks from every origin: 60 comparisons.
- It calculates three target sets for three ban budgets: nine complete reachability results. It calculates two maintenance targets for three budgets: six complete invariant sets.
- It explicitly quantifies all allowed masks when constructing reachability and maintenance sets, validates decreasing ranks and closed losing sets, and closes the alternating-ban witness from all six separated origins.
- The compact checker independently reconstructs the reduced graph, compares every edge, all sixty fixed-mask closures, all nine reachability layers and all six maintenance sets, and checks the three-value transition multiplicities in all one hundred pair/state cases.

Save the appendix blocks under their stated extraction filenames in one directory. Run the following commands from that directory. The first preserves the direct checker's stdout as `results.json`, which the compact checker reads. Compare the resulting files with the recorded output appendices. Both recorded outputs are reproduced byte for byte by the supplied programs. The verification metadata records the actual local execution, not a repository CI run.

```bash
python3 -I changing_restriction_probe.py > results.json
python3 -I compact_crosscheck.py > compact_crosscheck_results.json
```

This is a non-normative research artifact with `authority_effect: none`.

## Sources

All project sources below are pinned to `2fd51779991aac45a12e8f515840c4d4f6f1a059`, the merge revision of [PR #3129](https://github.com/HKati/pulse-release-gates-0.1/pull/3129).

- [Operation restriction effects][restrictions]: fixed bans, combined restrictions, loss of a prior return and the changing-control continuation obligation.
- [Relations, admissible operations and time as consequence][model]: original incidence guard, complement rule, overlap update, admitted inverses and the operation-selection boundary.
- [Necessary betweenness without preset endpoint orientation][between]: fixed single-label connectivity and the pair-deletion separation into four and six states.
- [Endpoint participation and order-sensitive targets][participation]: necessary collective participation and exact selected-label count conditions.

[restrictions]: https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_TRANSITION_METER_OPERATION_RESTRICTION_EFFECTS_v0.md
[model]: https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[between]: https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md
[participation]: https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md

## Extraction identities

All content identities include the final newline.

| Extraction filename | Bytes | SHA-256 |
|---|---:|---|
| changing_restriction_probe.py | 7475 | `0bbd621aafc996bb9b2153605c75d6a335dcbeba9dfc12f0ed120cdbc72cf50c` |
| results.json | 9890 | `232d13c6cc4954ad4318010da1e9b68fcc12ae052b80562ea2a70d1c2ac0db6e` |
| compact_crosscheck.py | 3480 | `a4ed2f0e4f154661af84374858e4391a8f6a5b369f112901bb7b1aaf42afd6df` |
| compact_crosscheck_results.json | 326 | `14b80b5a476353c6f3b7499cac3e0f7298fbfa4434b6a77d266151a23b459bf2` |

## Appendix A. Direct incidence checker

Extraction filename: `changing_restriction_probe.py`.

```python
#!/usr/bin/env python3
"""Audit of revealed, changing operation bans in the ten-state component.

EPLabsAI human-AI workshop; finite-model evidence; authority_effect: none.
Python 3.10+ standard library. Run without -O.
"""
from collections import deque
from itertools import combinations
import json

SOURCE_COMMIT = "2fd51779991aac45a12e8f515840c4d4f6f1a059"
LABELS = "ABCDE"
ROWS = frozenset(range(1, 7))
POS = frozenset((1, 2, 3))
NEG = ROWS - POS

def build(name):
    return tuple(POS if h in name else NEG for h in LABELS)

def name(state):
    assert all(c in (POS, NEG) for c in state)
    return "".join(h for h, c in zip(LABELS, state) if c == POS)

def moves(state):
    answer = {}
    for j, h in enumerate(LABELS):
        if all(sum(r in col for i, col in enumerate(state) if i != j) == 2
               for r in ROWS):
            answer[h] = tuple(col if i == j else ROWS - col
                              for i, col in enumerate(state))
    return answer

def closure(start, banned=frozenset()):
    found = {start}
    queue = deque([start])
    while queue:
        s = queue.popleft()
        for h, t in moves(s).items():
            if h not in banned and t not in found:
                found.add(t)
                queue.append(t)
    return found

STATES = sorted(closure(build("ABC")), key=name)
EDGES = {s: moves(s) for s in STATES}
assert len(STATES) == 10
assert sum(len(v) for v in EDGES.values()) == 30
assert all(len(EDGES[s]) == 3 for s in STATES)
assert all(EDGES[t][h] == s for s in STATES for h, t in EDGES[s].items())
assert set(map(name, STATES)) == {"".join(c) for c in combinations(LABELS, 3)}


def row_gram(state):
    return tuple(tuple(sum(i in c and j in c for c in state) for j in sorted(ROWS))
                 for i in sorted(ROWS))

BASE_H = row_gram(build("ABC"))
assert all(row_gram(s) == BASE_H for s in STATES)
for s in STATES:
    for h, t in EDGES[s].items():
        for i, j in combinations(range(5), 2):
            overlap = len(s[i] & s[j])
            expected = 3 - overlap if h in (LABELS[i], LABELS[j]) else overlap
            assert len(t[i] & t[j]) == expected

def masks(k):
    return [frozenset(c) for n in range(k + 1) for c in combinations(LABELS, n)]

def quantified_attractor(target, k):
    """Environment reveals Z; controller chooses allowed move to target."""
    ranks = {s: 0 for s in target}
    while True:
        next_rank = max(ranks.values(), default=-1) + 1
        additions = {
            s for s in STATES if s not in ranks
            and all(any(h not in z and t in ranks for h, t in EDGES[s].items())
                    for z in masks(k))
        }
        via_count = {
            s for s in STATES if s not in ranks
            and sum(t in ranks for t in EDGES[s].values()) >= k + 1
        }
        assert additions == via_count
        if not additions:
            break
        ranks.update({s: next_rank for s in additions})
    losing = set(STATES) - set(ranks)
    trap_bans = {}
    for s in losing:
        z = frozenset(h for h, t in EDGES[s].items() if t not in losing)
        assert len(z) <= k
        assert all(t in losing for h, t in EDGES[s].items() if h not in z)
        trap_bans[name(s)] = "".join(sorted(z))
    for s, rank in ranks.items():
        if rank == 0:
            continue
        for z in masks(k):
            assert any(h not in z and ranks.get(t, 10**9) < rank
                       for h, t in EDGES[s].items())
    return {
        "ban_budget": k,
        "allowed_ban_masks": len(masks(k)),
        "layers": [[name(s) for s in STATES if ranks.get(s) == r]
                   for r in range(max(ranks.values(), default=-1) + 1)],
        "winning_state_count": len(ranks),
        "losing_states": sorted(map(name, losing)),
        "trap_bans": dict(sorted(trap_bans.items())),
    }

def safety_kernel(target, k):
    """Keep target after every actual operation; stopping is excluded."""
    kernel = set(target)
    layers = []
    while True:
        removed = {
            s for s in kernel
            if not all(any(h not in z and t in kernel for h, t in EDGES[s].items())
                       for z in masks(k))
        }
        if not removed:
            break
        layers.append(sorted(map(name, removed)))
        kernel -= removed
    return {"ban_budget": k, "kernel": sorted(map(name, kernel)),
            "removed_layers": layers}

def periodic_separation_check():
    """Ban D,E,D,E,... from a start containing D but not E (and vice versa)."""
    result = {}
    for s in STATES:
        if len(s[3] & s[4]) != 0:
            continue
        first = "D" if s[3] == POS else "E"
        queue = deque([(s, first)])
        seen = {(s, first)}
        while queue:
            state, banned = queue.popleft()
            assert len(state[3] & state[4]) == 0
            assert banned in EDGES[state]
            following = "E" if banned == "D" else "D"
            for h, t in EDGES[state].items():
                if h == banned:
                    continue
                assert h not in "DE"
                assert len(t[3] & t[4]) == 0
                pair = (t, following)
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
        result[name(s)] = {"first_ban": first, "product_states": len(seen),
                           "states": sorted({name(t) for t, _ in seen})}
    return result

def main():
    frozen = {}
    for z in masks(1):
        counts = {name(s): len(closure(s, z)) for s in STATES}
        assert set(counts.values()) == {10}
        frozen["".join(sorted(z))] = counts
    exact = {build("ABD")}
    split = {s for s in STATES if len(s[3] & s[4]) == 0}
    equal = set(STATES) - split
    assert len(split) == 6 and len(equal) == 4
    result = {
        "source_commit": SOURCE_COMMIT,
        "authority_effect": "none",
        "model": "direct incidence guard and full-column complement",
        "first_sheet_invariant_verified": True,
        "all_30_edge_pair_overlap_updates_verified": True,
        "ban_commitment": "Z is fixed during each selected operation",
        "nonempty_response_sets": "3 admitted labels; budgets 0,1,2 leave at least one",
        "game_order": "observe state; environment reveals Z; controller chooses h",
        "target_semantics": "eventually reach; operation index is not physical time",
        "states": [name(s) for s in STATES],
        "edges": {name(s): {h: name(t) for h, t in EDGES[s].items()} for s in STATES},
        "state_count": len(STATES),
        "directed_edge_count": sum(map(len, EDGES.values())),
        "frozen_zero_or_one_ban_reachability": frozen,
        "reachability_targets": {
            "exact_ABD": [quantified_attractor(exact, k) for k in range(3)],
            "overlap_DE_zero": [quantified_attractor(split, k) for k in range(3)],
            "overlap_DE_three": [quantified_attractor(equal, k) for k in range(3)],
        },
        "continued_operation_safety": {
            "overlap_DE_zero": [safety_kernel(split, k) for k in range(3)],
            "overlap_DE_three": [safety_kernel(equal, k) for k in range(3)],
        },
        "fixed_alternating_singleton_ban_separation_invariance": periodic_separation_check(),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O: assertions are part of the audit.")
    main()
```

## Appendix B. Direct checker output

Extraction filename: `results.json`.

```json
{
  "source_commit": "2fd51779991aac45a12e8f515840c4d4f6f1a059",
  "authority_effect": "none",
  "model": "direct incidence guard and full-column complement",
  "first_sheet_invariant_verified": true,
  "all_30_edge_pair_overlap_updates_verified": true,
  "ban_commitment": "Z is fixed during each selected operation",
  "nonempty_response_sets": "3 admitted labels; budgets 0,1,2 leave at least one",
  "game_order": "observe state; environment reveals Z; controller chooses h",
  "target_semantics": "eventually reach; operation index is not physical time",
  "states": [
    "ABC",
    "ABD",
    "ABE",
    "ACD",
    "ACE",
    "ADE",
    "BCD",
    "BCE",
    "BDE",
    "CDE"
  ],
  "edges": {
    "ABC": {
      "A": "ADE",
      "B": "BDE",
      "C": "CDE"
    },
    "ABD": {
      "A": "ACE",
      "B": "BCE",
      "D": "CDE"
    },
    "ABE": {
      "A": "ACD",
      "B": "BCD",
      "E": "CDE"
    },
    "ACD": {
      "A": "ABE",
      "C": "BCE",
      "D": "BDE"
    },
    "ACE": {
      "A": "ABD",
      "C": "BCD",
      "E": "BDE"
    },
    "ADE": {
      "A": "ABC",
      "D": "BCD",
      "E": "BCE"
    },
    "BCD": {
      "B": "ABE",
      "C": "ACE",
      "D": "ADE"
    },
    "BCE": {
      "B": "ABD",
      "C": "ACD",
      "E": "ADE"
    },
    "BDE": {
      "B": "ABC",
      "D": "ACD",
      "E": "ACE"
    },
    "CDE": {
      "C": "ABC",
      "D": "ABD",
      "E": "ABE"
    }
  },
  "state_count": 10,
  "directed_edge_count": 30,
  "frozen_zero_or_one_ban_reachability": {
    "": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    },
    "A": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    },
    "B": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    },
    "C": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    },
    "D": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    },
    "E": {
      "ABC": 10,
      "ABD": 10,
      "ABE": 10,
      "ACD": 10,
      "ACE": 10,
      "ADE": 10,
      "BCD": 10,
      "BCE": 10,
      "BDE": 10,
      "CDE": 10
    }
  },
  "reachability_targets": {
    "exact_ABD": [
      {
        "ban_budget": 0,
        "allowed_ban_masks": 1,
        "layers": [
          [
            "ABD"
          ],
          [
            "ACE",
            "BCE",
            "CDE"
          ],
          [
            "ABC",
            "ABE",
            "ACD",
            "ADE",
            "BCD",
            "BDE"
          ]
        ],
        "winning_state_count": 10,
        "losing_states": [],
        "trap_bans": {}
      },
      {
        "ban_budget": 1,
        "allowed_ban_masks": 6,
        "layers": [
          [
            "ABD"
          ]
        ],
        "winning_state_count": 1,
        "losing_states": [
          "ABC",
          "ABE",
          "ACD",
          "ACE",
          "ADE",
          "BCD",
          "BCE",
          "BDE",
          "CDE"
        ],
        "trap_bans": {
          "ABC": "",
          "ABE": "",
          "ACD": "",
          "ACE": "A",
          "ADE": "",
          "BCD": "",
          "BCE": "B",
          "BDE": "",
          "CDE": "D"
        }
      },
      {
        "ban_budget": 2,
        "allowed_ban_masks": 16,
        "layers": [
          [
            "ABD"
          ]
        ],
        "winning_state_count": 1,
        "losing_states": [
          "ABC",
          "ABE",
          "ACD",
          "ACE",
          "ADE",
          "BCD",
          "BCE",
          "BDE",
          "CDE"
        ],
        "trap_bans": {
          "ABC": "",
          "ABE": "",
          "ACD": "",
          "ACE": "A",
          "ADE": "",
          "BCD": "",
          "BCE": "B",
          "BDE": "",
          "CDE": "D"
        }
      }
    ],
    "overlap_DE_zero": [
      {
        "ban_budget": 0,
        "allowed_ban_masks": 1,
        "layers": [
          [
            "ABD",
            "ABE",
            "ACD",
            "ACE",
            "BCD",
            "BCE"
          ],
          [
            "ADE",
            "BDE",
            "CDE"
          ],
          [
            "ABC"
          ]
        ],
        "winning_state_count": 10,
        "losing_states": [],
        "trap_bans": {}
      },
      {
        "ban_budget": 1,
        "allowed_ban_masks": 6,
        "layers": [
          [
            "ABD",
            "ABE",
            "ACD",
            "ACE",
            "BCD",
            "BCE"
          ],
          [
            "ADE",
            "BDE",
            "CDE"
          ],
          [
            "ABC"
          ]
        ],
        "winning_state_count": 10,
        "losing_states": [],
        "trap_bans": {}
      },
      {
        "ban_budget": 2,
        "allowed_ban_masks": 16,
        "layers": [
          [
            "ABD",
            "ABE",
            "ACD",
            "ACE",
            "BCD",
            "BCE"
          ]
        ],
        "winning_state_count": 6,
        "losing_states": [
          "ABC",
          "ADE",
          "BDE",
          "CDE"
        ],
        "trap_bans": {
          "ABC": "",
          "ADE": "DE",
          "BDE": "DE",
          "CDE": "DE"
        }
      }
    ],
    "overlap_DE_three": [
      {
        "ban_budget": 0,
        "allowed_ban_masks": 1,
        "layers": [
          [
            "ABC",
            "ADE",
            "BDE",
            "CDE"
          ],
          [
            "ABD",
            "ABE",
            "ACD",
            "ACE",
            "BCD",
            "BCE"
          ]
        ],
        "winning_state_count": 10,
        "losing_states": [],
        "trap_bans": {}
      },
      {
        "ban_budget": 1,
        "allowed_ban_masks": 6,
        "layers": [
          [
            "ABC",
            "ADE",
            "BDE",
            "CDE"
          ]
        ],
        "winning_state_count": 4,
        "losing_states": [
          "ABD",
          "ABE",
          "ACD",
          "ACE",
          "BCD",
          "BCE"
        ],
        "trap_bans": {
          "ABD": "D",
          "ABE": "E",
          "ACD": "D",
          "ACE": "E",
          "BCD": "D",
          "BCE": "E"
        }
      },
      {
        "ban_budget": 2,
        "allowed_ban_masks": 16,
        "layers": [
          [
            "ABC",
            "ADE",
            "BDE",
            "CDE"
          ]
        ],
        "winning_state_count": 4,
        "losing_states": [
          "ABD",
          "ABE",
          "ACD",
          "ACE",
          "BCD",
          "BCE"
        ],
        "trap_bans": {
          "ABD": "D",
          "ABE": "E",
          "ACD": "D",
          "ACE": "E",
          "BCD": "D",
          "BCE": "E"
        }
      }
    ]
  },
  "continued_operation_safety": {
    "overlap_DE_zero": [
      {
        "ban_budget": 0,
        "kernel": [
          "ABD",
          "ABE",
          "ACD",
          "ACE",
          "BCD",
          "BCE"
        ],
        "removed_layers": []
      },
      {
        "ban_budget": 1,
        "kernel": [
          "ABD",
          "ABE",
          "ACD",
          "ACE",
          "BCD",
          "BCE"
        ],
        "removed_layers": []
      },
      {
        "ban_budget": 2,
        "kernel": [],
        "removed_layers": [
          [
            "ABD",
            "ABE",
            "ACD",
            "ACE",
            "BCD",
            "BCE"
          ]
        ]
      }
    ],
    "overlap_DE_three": [
      {
        "ban_budget": 0,
        "kernel": [
          "ABC",
          "ADE",
          "BDE",
          "CDE"
        ],
        "removed_layers": []
      },
      {
        "ban_budget": 1,
        "kernel": [],
        "removed_layers": [
          [
            "ADE",
            "BDE",
            "CDE"
          ],
          [
            "ABC"
          ]
        ]
      },
      {
        "ban_budget": 2,
        "kernel": [],
        "removed_layers": [
          [
            "ADE",
            "BDE",
            "CDE"
          ],
          [
            "ABC"
          ]
        ]
      }
    ]
  },
  "fixed_alternating_singleton_ban_separation_invariance": {
    "ABD": {
      "first_ban": "D",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    },
    "ABE": {
      "first_ban": "E",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    },
    "ACD": {
      "first_ban": "D",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    },
    "ACE": {
      "first_ban": "E",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    },
    "BCD": {
      "first_ban": "D",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    },
    "BCE": {
      "first_ban": "E",
      "product_states": 6,
      "states": [
        "ABD",
        "ABE",
        "ACD",
        "ACE",
        "BCD",
        "BCE"
      ]
    }
  }
}
```

## Appendix C. Independent compact checker

Extraction filename: `compact_crosscheck.py`.

```python
#!/usr/bin/env python3
"""Independent compact-state checks against the direct-incidence audit output."""
from collections import deque
from itertools import combinations
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError("Run without -O: assertions are part of the audit.")
L = "ABCDE"
V = tuple(x for x in range(32) if x.bit_count() == 3)
def label(x):
    return "".join(c for i, c in enumerate(L) if x & (1 << i))
E = {x: {L[i]: (31 ^ x) | (1 << i) for i in range(5) if x & (1 << i)} for x in V}
r = json.loads(Path(__file__).with_name("results.json").read_text())
assert r["edges"] == {label(x): {h: label(y) for h, y in E[x].items()} for x in V}
assert all(E[y][h] == x for x in V for h, y in E[x].items())

def attractor(target, k):
    rank = {x: 0 for x in target}
    while True:
        additions = {x for x in V if x not in rank
                     and sum(y in rank for y in E[x].values()) > k}
        if not additions:
            return [[label(x) for x in sorted(V, key=label) if rank.get(x) == n]
                    for n in range(max(rank.values()) + 1)]
        n = max(rank.values()) + 1
        rank.update({x: n for x in additions})

def invariant_core(target, k):
    core = set(target)
    while True:
        new = {x for x in core if sum(y in core for y in E[x].values()) > k}
        if new == core:
            return sorted(map(label, core))
        core = new

def closure(x, banned):
    seen = {x}
    q = deque([x])
    while q:
        for h, y in E[q.popleft()].items():
            if h not in banned and y not in seen:
                seen.add(y)
                q.append(y)
    return seen

targets = {
    "exact_ABD": {x for x in V if label(x) == "ABD"},
    "overlap_DE_zero": {x for x in V if (x & 24).bit_count() == 1},
    "overlap_DE_three": {x for x in V if (x & 24).bit_count() != 1},
}
for key, target in targets.items():
    for k in range(3):
        assert attractor(target, k) == r["reachability_targets"][key][k]["layers"]
for key in ("overlap_DE_zero", "overlap_DE_three"):
    for k in range(3):
        assert invariant_core(targets[key], k) == r["continued_operation_safety"][key][k]["kernel"]
for banned in ("", *L):
    for x in V:
        assert len(closure(x, banned)) == 10
        assert r["frozen_zero_or_one_ban_reachability"][banned][label(x)] == 10

# The proof's three-value transition multiplicities, for every named pair.
expected = {0: {2: 3}, 1: {1: 2, 2: 1}, 2: {0: 1, 1: 2}}
for i, j in combinations(range(5), 2):
    pair = (1 << i) | (1 << j)
    for x in V:
        counts = {}
        for y in E[x].values():
            p = (y & pair).bit_count()
            counts[p] = counts.get(p, 0) + 1
        assert counts == expected[(x & pair).bit_count()]

assert r["reachability_targets"]["overlap_DE_zero"][1]["layers"] == [
    ["ABD", "ABE", "ACD", "ACE", "BCD", "BCE"],
    ["ADE", "BDE", "CDE"], ["ABC"]]
assert r["continued_operation_safety"]["overlap_DE_zero"][1]["kernel"] == sorted(map(label, targets["overlap_DE_zero"]))
assert r["continued_operation_safety"]["overlap_DE_three"][1]["kernel"] == []

print(json.dumps({
    "status": "pass", "directed_edge_comparisons": 30,
    "frozen_mask_origin_comparisons": 60,
    "target_budget_attractor_comparisons": 9,
    "relation_budget_invariant_core_comparisons": 6,
    "named_pair_state_transition_count_checks": 100,
    "representation": "five-bit three-element subsets; independent reduced update",
}, indent=2))
```

## Appendix D. Compact checker output

Extraction filename: `compact_crosscheck_results.json`.

```json
{
  "status": "pass",
  "directed_edge_comparisons": 30,
  "frozen_mask_origin_comparisons": 60,
  "target_budget_attractor_comparisons": 9,
  "relation_budget_invariant_core_comparisons": 6,
  "named_pair_state_transition_count_checks": 100,
  "representation": "five-bit three-element subsets; independent reduced update"
}
```

## Appendix E. Local verification record

Extraction filename: `verification_record.json`.

```json
{
  "status": "pass",
  "research_date": "2026-12-23",
  "execution_kind": "local finite-model calculations",
  "python_version": "3.12.16",
  "source_commit": "2fd51779991aac45a12e8f515840c4d4f6f1a059",
  "direct_incidence_check": {
    "exit_code": 0,
    "stderr_bytes": 0,
    "states": 10,
    "directed_edges": 30,
    "frozen_mask_origin_cases": 60,
    "target_budget_attractors": 9,
    "relation_budget_invariant_sets": 6,
    "alternating_ban_origins": 6
  },
  "independent_compact_check": {
    "exit_code": 0,
    "stderr_bytes": 0,
    "status": "pass",
    "directed_edge_comparisons": 30,
    "frozen_mask_origin_comparisons": 60,
    "target_budget_attractor_comparisons": 9,
    "relation_budget_invariant_core_comparisons": 6,
    "named_pair_state_transition_count_checks": 100,
    "representation": "five-bit three-element subsets; independent reduced update"
  },
  "assertion_mode": "enabled",
  "repository_ci_run": false,
  "physical_or_neural_experiment": false,
  "files": {
    "changing_restriction_probe.py": {
      "bytes": 7475,
      "sha256": "0bbd621aafc996bb9b2153605c75d6a335dcbeba9dfc12f0ed120cdbc72cf50c"
    },
    "results.json": {
      "bytes": 9890,
      "sha256": "232d13c6cc4954ad4318010da1e9b68fcc12ae052b80562ea2a70d1c2ac0db6e"
    },
    "compact_crosscheck.py": {
      "bytes": 3480,
      "sha256": "a4ed2f0e4f154661af84374858e4391a8f6a5b369f112901bb7b1aaf42afd6df"
    },
    "compact_crosscheck_results.json": {
      "bytes": 326,
      "sha256": "14b80b5a476353c6f3b7499cac3e0f7298fbfa4434b6a77d266151a23b459bf2"
    }
  },
  "separate_review": {
    "mathematical_scope_and_quantifiers": "reviewed; no material error found",
    "direct_checker_exit_code": 0,
    "direct_checker_stderr_bytes": 0,
    "direct_checker_stdout_matches_recorded_bytes": true,
    "compact_checker_exit_code": 0,
    "compact_checker_stderr_bytes": 0,
    "compact_checker_stdout_matches_recorded_bytes": true
  }
}
```

## Appendix F. Pinned sources and upload base

Extraction filename: `sources.json`.

```json
{
  "repository": "HKati/pulse-release-gates-0.1",
  "source_commit": "2fd51779991aac45a12e8f515840c4d4f6f1a059",
  "preceding_pull_request": 3129,
  "source_documents": [
    {
      "path": "docs/PULSEMECH_TRANSITION_METER_OPERATION_RESTRICTION_EFFECTS_v0.md",
      "git_blob_sha": "d216fee891a254a8e310bdbc1859c00394d933cb",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_TRANSITION_METER_OPERATION_RESTRICTION_EFFECTS_v0.md"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md",
      "git_blob_sha": "cd43c72dbecec5441e977345b0e0185aa8f40429",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md",
      "git_blob_sha": "4a3b95969817981e49347bb0d58f43d6db8324dd",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md",
      "git_blob_sha": "db6f815564fca563d9c81b21c2c1c9c221e6e203",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/2fd51779991aac45a12e8f515840c4d4f6f1a059/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md"
    }
  ],
  "upload_base_files": [
    {
      "path": "docs/INDEX.md",
      "git_blob_sha": "e3be22122e2c8874f03267b5775773775fb8e8d0"
    },
    {
      "path": "CHANGELOG.md",
      "git_blob_sha": "a011d1d99d1e938cd6accb195c78f8a6aa9524a0"
    }
  ]
}
```
