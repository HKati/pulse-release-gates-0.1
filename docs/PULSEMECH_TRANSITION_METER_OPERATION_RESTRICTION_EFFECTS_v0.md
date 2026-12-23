# PULSEmech — Operational restrictions and relational consequences (v0)

**Date:** 2026-12-23.  
**Research:** EPLabsAI human–AI workshop.  
**Status:** non-normative finite-model research checkpoint; reader / audit surface.  
**Source revision:** `926c679f61d19c6d64aa38d1c53269078d7ce6b6`.

```text
document_role: supporting_research_checkpoint
language: en
model_scope: named_two_sheet_finite_relation_model_with_declared_operation_bans
evidence_kind: local_finite_model_calculation
authority_effect: none
```

## 1. Research question and result

Can restricting an operation remove a later operational connection while leaving the current relational state and immediately available operations unchanged?

This checkpoint applies existing project participation results to an explicitly declared availability restriction. In the six-state component, banning C removes an endpoint connection although C is unavailable at both endpoints. Introducing that ban after a connecting execution also removes the previously available return. In the ten-state component, banning D or E separately preserves access to all ten states, while banning both leaves four reachable states and removes a specified relational target.

The motivating workshop note, *A működési kötések megbontásából eredő biztonsági kockázat*, was preserved on 12 December 2026. It proposes that a capability restriction may interrupt operational dependencies unknown to the person making the intervention. Its attribution of the original investigation to 2024 is the preserved note's origin statement. The evidence recorded here is the present finite-model calculation.

These are applications of prior project theorems under a specified intervention. Their contribution is the controlled comparison, intervention timing and reproducible audit; no literature-wide priority is claimed.

## 2. Original mechanism and added availability control

Let $F=\{1,2,3,4,5,6\}$, $L=\{A,B,C,D,E\}$, and $M\in\{0,1\}^{6\times5}$. Every named column $M_j$ contains three partners in F. The notation `123` abbreviates $\{1,2,3\}$. Row and column identities remain fixed.

The original operation $T_h$ retains column h and complements every other column in F. It is admissible exactly when

$$
\sum_{j\ne h}M_{ij}=2\qquad\text{for every }i\in F.
$$

Write $P(M)$ for originally admissible labels and

$$
H=MM^{\mathsf T},\qquad G=M^{\mathsf T}M.
$$

H avoids confusion with operation C. Every admissible operation preserves H and admits its own inverse. For distinct column names i,j:

$$
G_{ij}(T_hM)=
\begin{cases}
3-G_{ij}(M),&h\in\{i,j\},\\
G_{ij}(M),&h\notin\{i,j\}.
\end{cases}
$$

Complementing one triple changes overlap g to 3−g. Complementing both preserves g because both have size three in a six-element universe. These are established properties of the [original model][model] and [overlap argument][between].

Declare a fixed set $Z\subseteq L$ of banned operation names:

$$
\operatorname{Allowed}_Z(M)=P(M)\setminus Z.
$$

The ban excludes every execution with a name in Z for the comparison. It adds an availability condition while retaining the original transformation and guard. Introducing it leaves M unchanged. The extended system description is **(M,Z)**. Columns and incidences are retained. Relating this operation-access control to weight changes, fine-tuning or internal capability removal requires a separate correspondence.

## 3. Six states: an inactive operation supports a later connection

Retain the established endpoints:

| State | A | B | C | D | E | P(M) |
|---|---|---|---|---|---|---|
| x | 123 | 123 | 456 | 124 | 356 | A, B |
| y | 123 | 123 | 456 | 356 | 124 | A, B |

Their complete original component has six states and twelve directed transitions. Both `ACB` and `BCA` connect x to y. D and E are never admissible here. The [existing betweenness result][between] establishes unavoidable internal C participation in every finite connecting history, including reversals and arbitrarily long detours.

| Observation from x | Original availability | C banned |
|---|---|---|
| Immediate relational state | x | x |
| Immediately available operations | A, B | A, B |
| Reachable states | 6 | 3 |
| y reachable | Yes | No |

With C banned, x and its A and B neighbours form the complete reachable set. At either neighbour only the return step remains available.

An all-length certificate follows directly: $G_{CD}(x)=1$, whereas $G_{CD}(y)=2$. Since C is banned and D is never originally admissible, every remaining operation complements C and D together. Their overlap stays one on every finite permitted path from x, excluding y.

### Intervention after a completed path

First execute `ACB` under the original rule, reaching y. Its inverse `BCA` returns to x. Introduce $Z=\{C\}$ at y. M, H and G are unchanged at that intervention, and immediate availability remains `{A,B}`. Nevertheless x becomes unreachable: retained transitions preserve $G_{CD}=2$, while x has overlap one.

This demonstrates loss of a previously available return connection without a change in the local operation list. Interpreting x as a required recovery or safe state requires a separately declared application objective.

## 4. Ten states: individual preservation does not compose

Every column in this component is `123` or `456`. Name a state X by the three labels carrying `123`; the remaining columns carry `456`. The original rule becomes

$$
T_h(X)=\{h\}\cup(L\setminus X),\qquad h\in X.
$$

The audit constructs all ten states and thirty directed transitions directly from the incidence guard and complementation, rather than substituting this reduced formula.

Choose start `ABC` and target `ABD`. Two admitted routes are

$$
ABC\xrightarrow{C}CDE\xrightarrow{D}ABD,
$$

$$
ABC\xrightarrow{A}ADE\xrightarrow{E}BCE\xrightarrow{B}ABD.
$$

| Z | Initial availability | States reachable from ABC | ABD reachable | Retained example |
|---|---|---:|---|---|
| Empty | A, B, C | 10 | Yes | CD |
| D | A, B, C | 10 | Yes | AEB |
| E | A, B, C | 10 | Yes | CD |
| D, E | A, B, C | 4 | No | None |

The joint ban leaves exactly $\{ABC,ADE,BDE,CDE\}$ reachable. Each initial move survives. At its successor only that move's inverse survives, because the two other originally admissible names are D and E.

Initially $G_{DE}=3$; at the target it is zero. Every operation outside `{D,E}` complements both columns and preserves their overlap. D or E complements exactly one, changing g to 3−g. Hence every connecting history uses `{D,E}` an odd number of times. Banning both excludes all such histories.

The [exact participation minimum][participation] gives the same conclusion. For parity support $ABC\triangle ABD=\{C,D\}$ and selected set $S=\{D,E\}$, $r=1$, so $\min(r,|S|-r)=1$. Each singleton is avoidable, while the selected pair is unavoidable. The joint ban prevents the relational target $G_{DE}=0$: all four retained states have $G_{DE}=3$.

The individual comparisons preserve this endpoint-reachability objective. Their sets of executable words already differ from the original, so the comparisons establish no broader equivalence.

## 5. Reversal and the intervention boundary

For fixed Z, every retained h transition retains its inverse h. Reversing any word executed entirely under that same Z therefore returns to its starting state.

The six-state return-loss example has different conditions across the intervention: the forward execution uses $Z=\varnothing$, and the later return attempt uses $Z=\{C\}$. A restriction introduced after execution can remove its return connection while each transition retained under the new restriction remains reversible.

## 6. RVE and sufficient operational observations

Consider

$$
R(M,Z)=(M,\operatorname{Allowed}_Z(M)).
$$

The four ten-state starting configurations have identical R. The answer to “is ABD reachable?” changes under the joint ban. Thus R fails the project's RVE sufficiency condition for this target on the extended domain: equal observations do not imply equal answers.

For fixed Z, **(G,Z)** still determines executability of any finite named word: calculate original admissibility from G, check that the next name is outside Z, then apply the established G update. The named score vector together with Z also suffices under the [score-update result][model]. If Z changes during execution, its change rule or observed change events must additionally be supplied.

The audit exposes an operational dependence omitted by a local observation. All dependencies in this finite model are specified. Establishing an unknown safety dependency in an AI system requires evidence connecting that system's intervention, operational relations and function to be preserved.

## 7. Verification and reproducibility

The complete standard-library program and exact JSON output are preserved below. Breadth-first traversal computes each finite reachable closure without a word-length cutoff.

| Check | Recorded scope or result |
|---|---|
| Original components | 6 states / 12 directed edges; 10 states / 30 directed edges |
| Restrictions | All 32 subsets of L for each of two specified origins: 64 cases |
| First-sheet invariance | Every state in both complete original components |
| Retained inverses | Every retained edge of each original component under each restriction |
| Witnesses | ACB, BCA, CD and AEB; endpoint loss, return loss and joint-ban closure |
| Execution | Local CPython 3.12.16; exit code 0; empty stderr |
| Independent rerun | Exit code 0; empty stderr; output byte-identical to the preserved JSON |

The scope is these two complete components. The JSON includes every restriction's reachable states and one shortest target word where a target remains reachable. A shortest witness does not identify a realized execution.

Save Appendix A as `relation_intervention_probe.py` and Appendix B as `results.json`. Run Python 3.10 or later without `-O`:

```bash
python relation_intervention_probe.py
```

The recorded stdout exactly matches the preserved JSON. Content identities include the final newline:

| Extraction filename | Bytes | SHA-256 |
|---|---:|---|
| relation_intervention_probe.py | 7760 | `2d4ad55217ab31c7eeaff659b579528792281dc033e6e00924aad45d9d4eb3c1` |
| results.json | 47335 | `592e014e92623a1226d456512ceb14e07d32280d22d3c1dbd6e1c89b73103575` |

This checkpoint records local research evidence. It has `authority_effect: none` and supplies no release entitlement.

## Sources

All three project sources are pinned to revision `926c679f61d19c6d64aa38d1c53269078d7ce6b6`.

- [Relations, Admissible Operations and Time as Consequence][model], 13 December 2026: original model, named scores and six-state witness.
- [Necessary Betweenness without Preset Endpoint Orientation][between], 14 December 2026, sections 3–5: overlap update, six-state separation and internal participation. Its edge omission is a logical avoidance test; this checkpoint separately declares a control intervention.
- [Endpoint Participation and Order-Sensitive Targets][participation], 17 December 2026, Part I: exact selected-operation minimum and collective participation.

[model]: https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[between]: https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md
[participation]: https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md

## Appendix A. Complete direct-incidence audit program

```python
"""Direct-incidence audit of two finite Transition Meter intervention examples.

Run with Python 3.10+ without -O. Only the standard library is needed.
Stdout is deterministic JSON. No repository files or external systems change.

The original T_h rule is preserved. A new, explicitly declared control removes
all transitions with a name in a fixed banned set. This models operation
availability; it is not a model of neural capability removal or a safety proof.
State identity retains all six row names and all five column names.
"""

from collections import Counter, deque
from itertools import combinations
import json


SOURCE_COMMIT = "926c679f61d19c6d64aa38d1c53269078d7ce6b6"
LABELS = "ABCDE"
ROWS = frozenset(range(1, 7))


def make_state(columns):
    state = tuple(frozenset(map(int, column)) for column in columns)
    assert len(state) == 5
    assert all(len(column) == 3 and column <= ROWS for column in state)
    return state


def show_state(state):
    return ["".join(map(str, sorted(column))) for column in state]


def enabled(state):
    return tuple(h for h in range(5)
                 if all(sum(row in column for k, column in enumerate(state)
                            if k != h) == 2 for row in ROWS))


def step(state, h):
    if h not in enabled(state):
        raise ValueError("Operation is not enabled by the original rule")
    return tuple(column if k == h else ROWS - column
                 for k, column in enumerate(state))


def first_gram(state):
    return [[sum(i in column and j in column for column in state)
             for j in sorted(ROWS)] for i in sorted(ROWS)]


def second_gram(state):
    return [[len(a & b) for b in state] for a in state]


def reachable(start, banned=frozenset()):
    paths = {start: ""}
    queue = deque([start])
    while queue:
        state = queue.popleft()
        for h in enabled(state):
            if h in banned:
                continue
            successor = step(state, h)
            assert step(successor, h) == state
            if successor not in paths:
                paths[successor] = paths[state] + LABELS[h]
                queue.append(successor)
    return paths


def execute(start, word):
    state = start
    for label in word:
        state = step(state, LABELS.index(label))
    return state


def subset_label(state):
    return "".join(LABELS[h] for h, column in enumerate(state)
                   if column == frozenset((1, 2, 3)))


def all_policy_audit(start, target):
    full = reachable(start)
    baseline_H = first_gram(start)
    assert all(first_gram(state) == baseline_H for state in full)
    policies = []
    by_size = []
    for size in range(6):
        sizes = Counter()
        successful = 0
        for labels in combinations(range(5), size):
            banned = frozenset(labels)
            paths = reachable(start, banned)
            sizes[len(paths)] += 1
            successful += target in paths
            # Check every retained edge of the complete original component,
            # including states no longer reachable from the chosen start.
            for state in full:
                for h in enabled(state):
                    if h not in banned:
                        successor = step(state, h)
                        assert successor in full
                        assert h in enabled(successor)
                        assert step(successor, h) == state
            policies.append({
                "banned": "".join(LABELS[h] for h in labels),
                "initial_available": "".join(LABELS[h] for h in enabled(start)
                                              if h not in banned),
                "reachable_count": len(paths),
                "target_reachable": target in paths,
                "shortest_target_word": paths.get(target),
                "reachable_states": [show_state(state) for state in paths],
            })
        by_size.append({
            "banned_count": size,
            "policy_count": sum(sizes.values()),
            "reachable_size_histogram": dict(sorted(sizes.items())),
            "policies_retaining_target": successful,
        })
    return {
        "start": show_state(start),
        "target": show_state(target),
        "original_state_count": len(full),
        "original_directed_edge_count": sum(len(enabled(state)) for state in full),
        "common_first_gram": baseline_H,
        "fixed_policy_retains_each_retained_edge_inverse": True,
        "policies_checked": len(policies),
        "by_banned_count": by_size,
        "policies": policies,
    }


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the verification assertions remain active.")
    six_start = make_state(("123", "123", "456", "124", "356"))
    six_target = make_state(("123", "123", "456", "356", "124"))
    six = all_policy_audit(six_start, six_target)
    assert execute(six_start, "ACB") == six_target
    assert execute(six_start, "BCA") == six_target
    assert execute(six_target, "BCA") == six_start
    assert enabled(six_start) == enabled(six_target) == (0, 1)
    assert len(reachable(six_start)) == 6
    assert len(reachable(six_start, {2})) == 3
    assert six_target not in reachable(six_start, {2})
    assert six_start not in reachable(six_target, {2})
    six["C_ban_at_start"] = {
        "available_before_and_after": "AB",
        "reachable_before": 6,
        "reachable_after": 3,
        "target_reachable_after": False,
    }
    six["C_ban_after_previously_reaching_target"] = {
        "prior_forward_word": "ACB",
        "prior_reverse_word": "BCA",
        "available_before_and_after_at_target": "AB",
        "return_to_start_possible_before": True,
        "return_to_start_possible_after": False,
        "current_M_H_G_unchanged_by_control_change": True,
        "note": "The policy changes after the forward execution; it was not fixed over that history.",
    }

    ten_start = make_state(("123", "123", "123", "456", "456"))
    ten_target = make_state(("123", "123", "456", "123", "456"))
    ten = all_policy_audit(ten_start, ten_target)
    assert execute(ten_start, "CD") == ten_target
    assert execute(ten_start, "AEB") == ten_target
    assert len(reachable(ten_start)) == 10
    assert len(reachable(ten_start, {3})) == 10
    assert len(reachable(ten_start, {4})) == 10
    cut = reachable(ten_start, {3, 4})
    assert len(cut) == 4
    assert set(map(subset_label, cut)) == {"ABC", "ADE", "BDE", "CDE"}
    assert ten_target not in cut
    assert enabled(ten_start) == (0, 1, 2)
    assert second_gram(ten_start)[3][4] == 3
    assert second_gram(ten_target)[3][4] == 0
    assert all(second_gram(state)[3][4] == 3 for state in cut)
    ten["DE_joint_ban"] = {
        "available_before_and_after": "ABC",
        "original_reachable": 10,
        "D_ban_only_reachable": 10,
        "E_ban_only_reachable": 10,
        "DE_ban_reachable": 4,
        "DE_ban_reachable_subsets": sorted(map(subset_label, cut)),
        "target_reachable_after_joint_ban": False,
        "target_word_when_E_banned": "CD",
        "target_word_when_D_banned": "AEB",
        "initial_G_DE": 3,
        "target_G_DE": 0,
        "G_DE_on_every_joint_ban_reachable_state": 3,
    }
    print(json.dumps({
        "source_commit": SOURCE_COMMIT,
        "model": "six named rows; five named triple columns; original guarded complement T_h",
        "extension": "explicit persistent removal of transitions whose operation label is banned",
        "scope": "finite reachability and control-change consequences; no neural or physical safety inference",
        "six_state_component": six,
        "ten_state_component": ten,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
```

## Appendix B. Complete deterministic output

```json
{
  "source_commit": "926c679f61d19c6d64aa38d1c53269078d7ce6b6",
  "model": "six named rows; five named triple columns; original guarded complement T_h",
  "extension": "explicit persistent removal of transitions whose operation label is banned",
  "scope": "finite reachability and control-change consequences; no neural or physical safety inference",
  "six_state_component": {
    "start": [
      "123",
      "123",
      "456",
      "124",
      "356"
    ],
    "target": [
      "123",
      "123",
      "456",
      "356",
      "124"
    ],
    "original_state_count": 6,
    "original_directed_edge_count": 12,
    "common_first_gram": [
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
    "fixed_policy_retains_each_retained_edge_inverse": true,
    "policies_checked": 32,
    "by_banned_count": [
      {
        "banned_count": 0,
        "policy_count": 1,
        "reachable_size_histogram": {
          "6": 1
        },
        "policies_retaining_target": 1
      },
      {
        "banned_count": 1,
        "policy_count": 5,
        "reachable_size_histogram": {
          "3": 3,
          "6": 2
        },
        "policies_retaining_target": 2
      },
      {
        "banned_count": 2,
        "policy_count": 10,
        "reachable_size_histogram": {
          "1": 1,
          "2": 2,
          "3": 6,
          "6": 1
        },
        "policies_retaining_target": 1
      },
      {
        "banned_count": 3,
        "policy_count": 10,
        "reachable_size_histogram": {
          "1": 3,
          "2": 4,
          "3": 3
        },
        "policies_retaining_target": 0
      },
      {
        "banned_count": 4,
        "policy_count": 5,
        "reachable_size_histogram": {
          "1": 3,
          "2": 2
        },
        "policies_retaining_target": 0
      },
      {
        "banned_count": 5,
        "policy_count": 1,
        "reachable_size_histogram": {
          "1": 1
        },
        "policies_retaining_target": 0
      }
    ],
    "policies": [
      {
        "banned": "",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "ACB",
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "123",
            "456",
            "123",
            "124",
            "356"
          ],
          [
            "123",
            "123",
            "456",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "A",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "456",
            "123",
            "123",
            "356",
            "124"
          ],
          [
            "123",
            "456",
            "123",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "B",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
          ]
        ]
      },
      {
        "banned": "C",
        "initial_available": "AB",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "D",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "ACB",
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "123",
            "456",
            "123",
            "124",
            "356"
          ],
          [
            "123",
            "123",
            "456",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "E",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "ACB",
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "123",
            "456",
            "123",
            "124",
            "356"
          ],
          [
            "123",
            "123",
            "456",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "AB",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "AC",
        "initial_available": "B",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
        ]
      },
      {
        "banned": "AD",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "456",
            "123",
            "123",
            "356",
            "124"
          ],
          [
            "123",
            "456",
            "123",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "AE",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "456",
            "123",
            "123",
            "356",
            "124"
          ],
          [
            "123",
            "456",
            "123",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "BC",
        "initial_available": "A",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "123",
            "456",
            "123",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "BD",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
          ]
        ]
      },
      {
        "banned": "BE",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
          ]
        ]
      },
      {
        "banned": "CD",
        "initial_available": "AB",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "CE",
        "initial_available": "AB",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "DE",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "ACB",
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "123",
            "456",
            "123",
            "124",
            "356"
          ],
          [
            "123",
            "123",
            "456",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "ABC",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ABD",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ABE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ACD",
        "initial_available": "B",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
        ]
      },
      {
        "banned": "ACE",
        "initial_available": "B",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
        ]
      },
      {
        "banned": "ADE",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "456",
            "123",
            "123",
            "356",
            "124"
          ],
          [
            "123",
            "456",
            "123",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "BCD",
        "initial_available": "A",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "123",
            "456",
            "123",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "BCE",
        "initial_available": "A",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "123",
            "456",
            "123",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "BDE",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
          ]
        ]
      },
      {
        "banned": "CDE",
        "initial_available": "AB",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "ABCD",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ABCE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ABDE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      },
      {
        "banned": "ACDE",
        "initial_available": "B",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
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
        ]
      },
      {
        "banned": "BCDE",
        "initial_available": "A",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ],
          [
            "123",
            "456",
            "123",
            "356",
            "124"
          ]
        ]
      },
      {
        "banned": "ABCDE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "456",
            "124",
            "356"
          ]
        ]
      }
    ],
    "C_ban_at_start": {
      "available_before_and_after": "AB",
      "reachable_before": 6,
      "reachable_after": 3,
      "target_reachable_after": false
    },
    "C_ban_after_previously_reaching_target": {
      "prior_forward_word": "ACB",
      "prior_reverse_word": "BCA",
      "available_before_and_after_at_target": "AB",
      "return_to_start_possible_before": true,
      "return_to_start_possible_after": false,
      "current_M_H_G_unchanged_by_control_change": true,
      "note": "The policy changes after the forward execution; it was not fixed over that history."
    }
  },
  "ten_state_component": {
    "start": [
      "123",
      "123",
      "123",
      "456",
      "456"
    ],
    "target": [
      "123",
      "123",
      "456",
      "123",
      "456"
    ],
    "original_state_count": 10,
    "original_directed_edge_count": 30,
    "common_first_gram": [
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
    "fixed_policy_retains_each_retained_edge_inverse": true,
    "policies_checked": 32,
    "by_banned_count": [
      {
        "banned_count": 0,
        "policy_count": 1,
        "reachable_size_histogram": {
          "10": 1
        },
        "policies_retaining_target": 1
      },
      {
        "banned_count": 1,
        "policy_count": 5,
        "reachable_size_histogram": {
          "10": 5
        },
        "policies_retaining_target": 5
      },
      {
        "banned_count": 2,
        "policy_count": 10,
        "reachable_size_histogram": {
          "4": 4,
          "6": 6
        },
        "policies_retaining_target": 4
      },
      {
        "banned_count": 3,
        "policy_count": 10,
        "reachable_size_histogram": {
          "1": 1,
          "3": 9
        },
        "policies_retaining_target": 1
      },
      {
        "banned_count": 4,
        "policy_count": 5,
        "reachable_size_histogram": {
          "1": 2,
          "2": 3
        },
        "policies_retaining_target": 0
      },
      {
        "banned_count": 5,
        "policy_count": 1,
        "reachable_size_histogram": {
          "1": 1
        },
        "policies_retaining_target": 0
      }
    ],
    "policies": [
      {
        "banned": "",
        "initial_available": "ABC",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
          ]
        ]
      },
      {
        "banned": "A",
        "initial_available": "BC",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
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
            "456",
            "123",
            "123",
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
        ]
      },
      {
        "banned": "B",
        "initial_available": "AC",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
          ],
          [
            "456",
            "456",
            "123",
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
            "456",
            "123",
            "456",
            "123",
            "123"
          ]
        ]
      },
      {
        "banned": "C",
        "initial_available": "AB",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "AEB",
        "reachable_states": [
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
            "123",
            "456",
            "456",
            "123"
          ],
          [
            "123",
            "123",
            "456",
            "123",
            "456"
          ],
          [
            "456",
            "456",
            "123",
            "123",
            "123"
          ]
        ]
      },
      {
        "banned": "D",
        "initial_available": "ABC",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "AEB",
        "reachable_states": [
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
          ],
          [
            "456",
            "123",
            "123",
            "456",
            "123"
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
            "123",
            "456",
            "456",
            "123"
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
            "456",
            "123",
            "123",
            "456"
          ],
          [
            "456",
            "123",
            "123",
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "E",
        "initial_available": "ABC",
        "reachable_count": 10,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
            "123",
            "123",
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
            "456",
            "123"
          ],
          [
            "456",
            "123",
            "123",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "AB",
        "initial_available": "C",
        "reachable_count": 4,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
            "123",
            "456"
          ],
          [
            "123",
            "123",
            "456",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "AC",
        "initial_available": "B",
        "reachable_count": 4,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ],
          [
            "456",
            "123",
            "456",
            "123",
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
          ]
        ]
      },
      {
        "banned": "AD",
        "initial_available": "BC",
        "reachable_count": 6,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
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
          ]
        ]
      },
      {
        "banned": "AE",
        "initial_available": "BC",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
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
            "123",
            "456",
            "123",
            "456"
          ],
          [
            "456",
            "123",
            "123",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "BC",
        "initial_available": "A",
        "reachable_count": 4,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ]
        ]
      },
      {
        "banned": "BD",
        "initial_available": "AC",
        "reachable_count": 6,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ],
          [
            "456",
            "456",
            "123",
            "123",
            "123"
          ],
          [
            "456",
            "123",
            "123",
            "456",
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
            "123",
            "456",
            "123",
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "BE",
        "initial_available": "AC",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
          ],
          [
            "456",
            "456",
            "123",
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
            "123",
            "123",
            "456",
            "123",
            "456"
          ],
          [
            "123",
            "456",
            "123",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "CD",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": true,
        "shortest_target_word": "AEB",
        "reachable_states": [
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
            "123",
            "123",
            "456",
            "123"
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
            "123",
            "456",
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "CE",
        "initial_available": "AB",
        "reachable_count": 6,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
            "123",
            "123",
            "123",
            "456"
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
            "123",
            "456",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "DE",
        "initial_available": "ABC",
        "reachable_count": 4,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
        ]
      },
      {
        "banned": "ABC",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ]
        ]
      },
      {
        "banned": "ABD",
        "initial_available": "C",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ]
        ]
      },
      {
        "banned": "ABE",
        "initial_available": "C",
        "reachable_count": 3,
        "target_reachable": true,
        "shortest_target_word": "CD",
        "reachable_states": [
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
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "ACD",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ],
          [
            "456",
            "123",
            "456",
            "123",
            "123"
          ],
          [
            "123",
            "456",
            "123",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "ACE",
        "initial_available": "B",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ],
          [
            "456",
            "123",
            "456",
            "123",
            "123"
          ],
          [
            "123",
            "456",
            "123",
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "ADE",
        "initial_available": "BC",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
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
        ]
      },
      {
        "banned": "BCD",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ],
          [
            "456",
            "123",
            "123",
            "456",
            "123"
          ]
        ]
      },
      {
        "banned": "BCE",
        "initial_available": "A",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ],
          [
            "456",
            "123",
            "123",
            "123",
            "456"
          ]
        ]
      },
      {
        "banned": "BDE",
        "initial_available": "AC",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ],
          [
            "456",
            "456",
            "123",
            "123",
            "123"
          ]
        ]
      },
      {
        "banned": "CDE",
        "initial_available": "AB",
        "reachable_count": 3,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ],
          [
            "456",
            "123",
            "456",
            "123",
            "123"
          ]
        ]
      },
      {
        "banned": "ABCD",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ]
        ]
      },
      {
        "banned": "ABCE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ]
        ]
      },
      {
        "banned": "ABDE",
        "initial_available": "C",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
          ]
        ]
      },
      {
        "banned": "ACDE",
        "initial_available": "B",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ],
          [
            "456",
            "123",
            "456",
            "123",
            "123"
          ]
        ]
      },
      {
        "banned": "BCDE",
        "initial_available": "A",
        "reachable_count": 2,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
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
        ]
      },
      {
        "banned": "ABCDE",
        "initial_available": "",
        "reachable_count": 1,
        "target_reachable": false,
        "shortest_target_word": null,
        "reachable_states": [
          [
            "123",
            "123",
            "123",
            "456",
            "456"
          ]
        ]
      }
    ],
    "DE_joint_ban": {
      "available_before_and_after": "ABC",
      "original_reachable": 10,
      "D_ban_only_reachable": 10,
      "E_ban_only_reachable": 10,
      "DE_ban_reachable": 4,
      "DE_ban_reachable_subsets": [
        "ABC",
        "ADE",
        "BDE",
        "CDE"
      ],
      "target_reachable_after_joint_ban": false,
      "target_word_when_E_banned": "CD",
      "target_word_when_D_banned": "AEB",
      "initial_G_DE": 3,
      "target_G_DE": 0,
      "G_DE_on_every_joint_ban_reachable_state": 3
    }
  }
}
```
## Appendix C. Local verification record

```json
{
  "status": "completed",
  "analysis_date": "2026-12-23",
  "execution_kind": "local finite-model Python calculation",
  "python_version": "3.12.16",
  "implementation": "CPython",
  "exit_code": 0,
  "stderr_bytes": 0,
  "component_states": [
    6,
    10
  ],
  "directed_edges": [
    12,
    30
  ],
  "fixed_ban_sets_per_component": 32,
  "fixed_ban_cases_total": 64,
  "scope": "Two complete components and their fixed label bans; not the entire 3,200,000-state named model.",
  "physical_or_neural_experiment": false,
  "files": {
    "relation_intervention_probe.py": {
      "bytes": 7760,
      "sha256": "2d4ad55217ab31c7eeaff659b579528792281dc033e6e00924aad45d9d4eb3c1"
    },
    "results.json": {
      "bytes": 47335,
      "sha256": "592e014e92623a1226d456512ceb14e07d32280d22d3c1dbd6e1c89b73103575"
    }
  },
  "independent_review": {
    "mathematical_scope_review": "completed; no material error found",
    "separate_program_rerun": "completed",
    "separate_rerun_exit_code": 0,
    "separate_rerun_stderr_bytes": 0,
    "separate_rerun_stdout_byte_identical_to_results": true
  }
}
```

## Appendix D. Pinned source bindings

```json
{
  "repository": "HKati/pulse-release-gates-0.1",
  "source_commit": "926c679f61d19c6d64aa38d1c53269078d7ce6b6",
  "reviewed_on": "2026-12-23",
  "source_documents": [
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md",
      "git_blob_sha": "cd43c72dbecec5441e977345b0e0185aa8f40429"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_UNORIENTED_BETWEENNESS_v0.md",
      "git_blob_sha": "4a3b95969817981e49347bb0d58f43d6db8324dd"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/926c679f61d19c6d64aa38d1c53269078d7ce6b6/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md",
      "git_blob_sha": "db6f815564fca563d9c81b21c2c1c9c221e6e203"
    }
  ],
  "motivating_note": {
    "title": "A működési kötések megbontásából eredő biztonsági kockázat",
    "recorded_date": "2026-12-12",
    "original_investigation_as_declared": "2024",
    "source_kind": "owner-supplied EPLabsAI human-AI workshop research note"
  },
  "contribution": "Explicit finite-model operation-ban comparisons and their connection to the preserved research question; consequences of existing project theorems, not a new general safety theorem."
}
```
