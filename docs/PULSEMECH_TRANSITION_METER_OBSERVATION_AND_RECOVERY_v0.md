# PULSEmech — Observation requirements for relational recovery (v0)

**Date:** 2026-12-23.  
**Research:** EPLabsAI human–AI workshop.  
**Status:** non-normative finite-model research checkpoint; reader / audit surface.  
**Source revision:** `364ec09d7f9548f58dbeeb1ee93811d8a6260666`.

```text
document_role: supporting_research_checkpoint
language: en
model_scope: ten_state_component_with_hidden_singleton_bans_and_declared_observations
evidence_kind: finite_model_proof_and_local_calculation
authority_effect: none
```

## 1. Result and preceding work

The [changing-restrictions checkpoint][changing], introduced by [PR #3130](https://github.com/HKati/pulse-release-gates-0.1/pull/3130), established a strategy that reaches a pair relation within two operations and maintains it under changing single-label bans. Its Section 4 already supplies a selector using the current relation value and currently permitted labels.

This checkpoint asks what information is required when the initial state is unknown and only the permitted-action list is disclosed. It establishes three different answers:

- The list alone supports repeated target visits, with a visit in the next two completed operations from every state.
- The list and the entire completed-action history cannot guarantee eventual permanent maintenance, or a uniformly sound finite declaration that the target holds now. Two hidden starts admit identical observation/action histories forever with opposite target values.
- One correctly initialized relation bit, updated from every completed operation, restores the preceding reach-and-maintain guarantee. A fresh relation measurement at each decision is unnecessary under the declared tracking conditions.

The new contribution is the persistent ambiguity certificate, the visit/recognition/maintenance separation, and the initial-information boundary. The current-relation selector itself is a prior result. These are finite-model claims; no general measurement or physical implementation optimum is asserted.

## 2. Original model and information contract

The first sheet is $F=\{1,2,3,4,5,6\}$; five persistently named columns form $L=\{A,B,C,D,E\}$. Each column of the binary incidence matrix M contains three partners. Original operation $T_h$ retains column h and complements every other column in F. Its guard is

$$
\sum_{j\ne h}M_{ij}=2\qquad\text{for every }i\in F.
$$

In the unchanged ten-state component, every column is `123` or `456`. State X names the three columns carrying `123`:

$$
|X|=3,\qquad P(X)=X,\qquad T_h(X)=\{h\}\cup(L\setminus X),\ h\in X.
$$

Write $H=MM^{\mathsf T}$ and $G=M^{\mathsf T}M$. All ten states have identical H. For D,E define

$$
g(X)=G_{DE}(X)\in\{0,3\},\qquad b(X)=g(X)/3\in\{0,1\}.
$$

The target is $g=0$: D and E have disjoint partner sets. At $g=3$ their partner sets are equal. No application-level safety meaning is assigned to either value.

Before each operation, a restriction setter chooses $Z_t\subseteq L$ with $|Z_t|\le1$. The controller receives

$$
\mathcal A_t=X_t\setminus Z_t,
$$

the actual named permitted-action list. It chooses $h_t\in\mathcal A_t$, and that original operation executes while $Z_t$ remains fixed. A ban does not itself change M.

For the impossibility claims, the controller knows the exact model and ban bound, but has no known initial X or initial g. It observes every current list and remembers all lists and completed operation labels. It may use any deterministic history-dependent rule, with no memory bound. It receives no further state readout or actual ban identity, and has no rejected-action probes or waiting operation. Operation rounds continue.

The extra-information comparisons below retain this interface and supply an expressly stated additional input. The [preceding concrete recovery history][changing], `ABD -> CDE -> ABC`, already supplies a known initial state; that case is outside this unknown-initialization premise.

## 3. Identical observations with opposite relations forever

Use one fixed state-dependent restriction rule:

$$
\beta(X)=
\begin{cases}
X\cap\{C,D\},&|X\cap\{C,D\}|=1,\\
\varnothing,&\text{otherwise}.
\end{cases}
$$

It bans the unique originally admissible member of C,D whenever there is exactly one. This same rule is used in both possible runs.

| Hidden start | Ban | Disclosed permitted list | g |
|---|---|---|---:|
| ABC | C | A, B | 3 |
| ABD | D | A, B | 0 |

At every paired decision the following conditions hold:

$$
X_t\triangle Y_t=\{C,D\},\qquad
\mathcal A(X_t)=\mathcal A(Y_t)=X_t\cap Y_t,\qquad
|\mathcal A(X_t)|=2,
$$

$$
g(X_t)+g(Y_t)=3.
$$

**Proof.** A common selected label h lies outside C,D. Applying the same operation to both states preserves their symmetric difference: membership of every other label is complemented in both. Each state continues to contain exactly one of C,D, and the restriction removes precisely that differing member. The remaining lists are identical. Their D memberships are opposite while their E memberships agree, so their D/E equality indicators, and hence g values, remain opposite.

A deterministic controller receives the same initial input and then the same observation/action history in both runs. It makes the same next choice and updates its memory identically. Induction therefore preserves these conditions for every finite prefix and every continued run, independently of memory size.

The complete paired closure has six nodes and twelve common-action edges:

| Left state | Right state | Disclosed list | Left g | Right g |
|---|---|---|---:|---:|
| ABC | ABD | AB | 3 | 0 |
| ABD | ABC | AB | 0 | 3 |
| ACE | ADE | AE | 0 | 3 |
| ADE | ACE | AE | 3 | 0 |
| BCE | BDE | BE | 0 | 3 |
| BDE | BCE | BE | 3 | 0 |

Adding H supplies no distinction, since H is equal throughout the component.

### Eventual permanent maintenance

Suppose one observation/history strategy guaranteed eventual permanent $g=0$ for every hidden initial state and every permitted restriction policy. Apply it to both starts under $\beta$. If their stabilization indices were $N_X$ and $N_Y$, both values would be zero after $\max(N_X,N_Y)$. This contradicts their sum being three at every decision.

Every such strategy therefore fails this universal guarantee for at least one of the two starts under the same allowed restriction rule. The argument has no finite memory or path-length limit.

### Finite current-target certification

At every finite history in this construction, both hidden states remain compatible with the supplied information, and exactly one has $g=0$. An observation-dependent declaration that the target holds now would be identical in both runs and false in one.

A controller therefore cannot guarantee both eventual production of such a declaration on every admitted run and soundness whenever it declares success. This is a uniform obstruction. Some observations do reveal the relation: a three-label list identifies X exactly, and the list `DE` establishes that both D and E are present. Those favourable observations need not occur under the paired rule.

## 4. The list alone still guarantees recurring target visits

Use the rule

$$
\mathcal C_{\rm visit}(\mathcal A)=
\begin{cases}
\mathcal A\cap\{D,E\},&\mathcal A\cap\{D,E\}\ne\varnothing,\\
\mathcal A,&\text{otherwise},
\end{cases}
$$

and choose any member of this nonempty set. Let $p=|X\cap\{D,E\}|$.

- If p=0, any remaining operation leads to p=2. At the next decision at least one of D,E survives the single ban; choosing it reaches p=1.
- If p=2, choosing a surviving D/E operation immediately reaches p=1.
- If p=1, the sole originally admissible D/E operation is either banned or visible. If banned, every permitted move preserves p=1. If visible, the rule selects it, giving p=2, and the following move reaches p=1 again.

Since p=1 is exactly $g=0$, a positive-step visit occurs within the next two completed operations from every state, including one already satisfying the target. Reapplying the argument gives repeated visits with gaps at most two.

Under the exact model and reliable execution premises, this proves that some target visit occurred within each corresponding two-operation interval. It does not generally identify which endpoint satisfied the target or show that the target holds now. Continuing this visit rule need not maintain the relation permanently.

## 5. One correctly initialized relation bit supplies the missing distinction

The [established overlap update][rve] gives

$$
\boxed{b_{t+1}=b_t\oplus\mathbf1[h_t\in\{D,E\}].}
$$

Equivalently, for a complete executed-label record,

$$
b_t=b_0\oplus\left(\sum_{s<t}\mathbf1[h_s\in\{D,E\}]\bmod2\right).
$$

Only one of D,E is complemented by a D/E operation; both are complemented by every other operation. One correctly initialized bit can therefore be maintained without storing the complete initial state or acquiring a fresh g measurement at each decision.

Use the previous selector, now with the tracked bit:

$$
\mathcal C(\mathcal A,b)=
\begin{cases}
\mathcal A\setminus\{D,E\},&b=0,\\
\mathcal A\cap\{D,E\},&b=1\text{ and }\mathcal A\cap\{D,E\}\ne\varnothing,\\
\mathcal A,&b=1\text{ and }\mathcal A\cap\{D,E\}=\varnothing.
\end{cases}
$$

The [preceding proof][changing] establishes that this set is always nonempty and every offered choice decreases the rank $V(0)=2,V(2)=1,V(1)=0$ outside the target or preserves rank zero inside it; V here is indexed by p. The tracked-bit selector therefore reaches the target within two completed operations and maintains it through all later operations for every permitted restriction policy.

### Exact information boundary

Consider schemes retaining the same ongoing list/action interface and adding only an initial finite-valued signal. A one-value signal adds no distinction, so the paired impossibility applies. The two-value signal $b_0$ suffices by the update and selector above. Thus one initial binary value is sufficient and zero additional initial information is insufficient for the uniform reach-and-permanent-maintenance guarantee under unknown initialization.

This is a target-specific boundary in the declared information ordering. It is not a universal minimum for physical sensors, all encodings, memory hardware, or protocols with additional observations.

### Tracking is conditional evidence

The initial bit must be established, not assigned the desired target value. Tracking requires persistent labels, every state-changing execution to obey the stated rule, and every such completed label to be observed without omission. Restrictions alone leave X unchanged.

The tracked value is a consequence of those premises. It cannot independently prove that the operation used to update it actually executed. This retains the [existing evidence boundary][model]: a relation calculated from a known rule and an asserted execution does not independently establish that same execution. Physical acquisition and reliable retention of these inputs remain separate obligations.

## 6. Other sufficient information and the known-start case

If the actual current ban Z is also disclosed, $(\mathcal A,Z)$ reconstructs X in this component:

$$
X=
\begin{cases}
\mathcal A,&|\mathcal A|=3,\\
\mathcal A\cup Z,&|\mathcal A|=2.
\end{cases}
$$

The second case means the single ban removed one originally admissible label. This uses the three-label state size and the one-label ban bound.

If the complete initial X is already known and every executed operation is recorded, X itself can be updated by the deterministic original rule. Its initial relation bit is then already available. No additional initial measurement is required in that known-start case.

| Supplied information | Visit within two new operations | Uniform current-relation determination | Uniform reach and permanent maintenance |
|---|---|---|---|
| Permitted list and full own action/observation history; unknown initialization | Yes | No | No |
| Same interface plus correctly initialized relation bit | Yes | Yes, under the tracking premises | Yes |
| Permitted list plus actual current ban | Yes | Yes; X reconstructs | Yes |
| Permitted list plus known initial X and complete executed-label record | Yes | Yes; X tracks | Yes |

Every positive control guarantee assumes the specified response strategy is followed. These are not assertions about arbitrary operation choices.

## 7. RVE interpretation and verification

The [RVE sufficiency condition][rve] compares answers over every realization compatible with a specified representation. Here the representation is an entire permitted-list and executed-label history. The paired construction keeps that representation identical while current target answers remain opposite. Extending the same record indefinitely therefore does not automatically repair the missing initialization information.

The visit result also shows why the question must be precise. An interval containing some target occurrence, an identified current target state, and permanent target maintenance are different claims. The same observations can support the first while failing the other two uniformly.

The direct checker constructs all ten incidence states and checks all thirty admitted edges. It verifies the six-node, twelve-edge paired certificate and H equality. Across all ten named pairs it checks 300 bit-update edges, 600 state/mask response configurations, all 1,050 offered rank-decreasing or preserving response edges, and 5,370 first/second response branches for the positive-step visit bound. It also checks all sixty reconstructions from permitted list and ban.

For D,E there are twenty distinct permitted lists. Nine lists admit both current relation values. Adding the relation bit gives twenty-nine signatures; ten of these still admit more than one full state. The target-relevant distinction suffices without full-state identification.

An independent compact-state program reconstructs the subset dynamics and compares the paired certificate and all stated finite counts. Both complete programs, deterministic outputs, verification record and source bindings are embedded below. The proofs establish the unbounded-history and continued-maintenance claims; the finite checks verify their complete certificates and local response conditions.

Save the appendix blocks under their stated extraction filenames in one directory and run from that directory with Python 3.10+ and assertions enabled:

```bash
python3 -I observation_recovery_probe.py > results.json
python3 -I observation_recovery_crosscheck.py > crosscheck_results.json
```

The recorded outputs reproduce byte for byte. These are local research calculations, with `authority_effect: none`. The observer initialization and response rule are declared mechanisms; the result does not derive intrinsic operation selection or physical time.

## Sources

All project sources are pinned to `364ec09d7f9548f58dbeeb1ee93811d8a6260666`.

- [Changing operation restrictions and relational recovery][changing]: preceding protocol, pair-response strategy and rank proof; introduced by PR #3130.
- [Relation Validity Error — two pairwise measurements][rve]: representation sufficiency and the named overlap update.
- [Relations, admissible operations and time as consequence][model]: original incidence guard, fixed-name dynamics and evidence boundary.
- [Endpoint participation and order-sensitive targets][participation]: necessary pair participation and parity as a conditional consequence of executed operations.

[changing]: https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_TRANSITION_METER_CHANGING_RESTRICTIONS_AND_RECOVERY_v0.md
[rve]: https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md
[model]: https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md
[participation]: https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md

## Appendix file identities

The fenced appendix contents include their final newline. The following SHA-256 values bind their UTF-8 bytes.

| Extraction file | Bytes | SHA-256 |
|---|---:|---|
| `observation_recovery_probe.py` | 6698 | `9e669e0b165e93e74b76fd7c47ed9a1427d07953a08f15dd56c4bc793a13c601` |
| `results.json` | 5504 | `f2481600c0673861d4dd67a3c809e7f5da90b6b86ea31f531ddaa16fc8289bc2` |
| `observation_recovery_crosscheck.py` | 7112 | `1ebf81a211db67035f4cbc0ee14cef725217f0ea82dcb186fdaa6531decd4ab1` |
| `crosscheck_results.json` | 1024 | `fcaf74541af1d7d5627281e3b16c9ee53f4eda5b42c929a005fb5e89f9ce3454` |
| `verification_record.json` | 3063 | `38c48d8dcc47009a4ed7a013731bfffdfa4039446528af61b16083603376a363` |
| `sources.json` | 1787 | `0f2dc3e08445695d9398804a5e0c8d5bbc0966d11b2e00cab281e5bc3b288ca3` |

## Appendix A — Direct incidence checker

Extraction filename: `observation_recovery_probe.py`.

```python
#!/usr/bin/env python3
"""Observation requirements for relational recovery in the ten-state model.

EPLabsAI human-AI workshop; non-normative finite-model audit.
Python 3.10+ standard library; assertions required.
"""
from collections import deque
from itertools import combinations
import json

if not __debug__:
    raise RuntimeError("Run without -O")
SOURCE_COMMIT = "364ec09d7f9548f58dbeeb1ee93811d8a6260666"
L = "ABCDE"
F = frozenset(range(1, 7))
POS = frozenset((1, 2, 3))
NEG = F - POS

def build(labels):
    return tuple(POS if h in labels else NEG for h in L)

def name(m):
    return "".join(h for h, col in zip(L, m) if col == POS)

def moves(m):
    ans = {}
    for j, h in enumerate(L):
        if all(sum(r in col for i, col in enumerate(m) if i != j) == 2 for r in F):
            ans[h] = tuple(col if i == j else F - col for i, col in enumerate(m))
    return ans

V = tuple(build(c) for c in combinations(L, 3))
E = {x: moves(x) for x in V}
assert len(V) == 10 and sum(map(len, E.values())) == 30
assert all(len(e) == 3 for e in E.values())
assert all(E[y][h] == x for x in V for h, y in E[x].items())

def row_gram(m):
    return tuple(tuple(sum(i in c and j in c for c in m) for j in sorted(F))
                 for i in sorted(F))
assert len({row_gram(x) for x in V}) == 1
assert all(set(E[x]) == set(name(x)) for x in V)


def g(x):
    return len(x[3] & x[4])

def ban(x):
    cd = set(E[x]) & set("CD")
    return cd if len(cd) == 1 else set()

start = (build("ABC"), build("ABD"))
seen = {start}
q = deque([start])
pair_edges = []
while q:
    x, y = q.popleft()
    assert {h for h, a, b in zip(L, x, y) if a != b} == set("CD")
    assert g(x) + g(y) == 3
    zx, zy = ban(x), ban(y)
    assert len(zx) == len(zy) == 1
    ox, oy = set(E[x]) - zx, set(E[y]) - zy
    assert ox == oy and len(ox) == 2
    for h in sorted(ox):
        nxt = E[x][h], E[y][h]
        pair_edges.append({"from": [name(x), name(y)], "observed": "".join(sorted(ox)),
                           "left_ban": "".join(sorted(zx)), "right_ban": "".join(sorted(zy)),
                           "action": h, "to": [name(nxt[0]), name(nxt[1])]})
        if nxt not in seen:
            seen.add(nxt)
            q.append(nxt)
assert len(seen) == 6 and len(pair_edges) == 12

# All named pairs: previous response policy with one initialized relation bit.
masks = [set()] + [{h} for h in L]
configurations = tracking_edges = response_edges = greedy_edges = 0
pair_results = []
for i, j in combinations(range(5), 2):
    pair = {L[i], L[j]}
    def bit(x):
        overlap = len(x[i] & x[j])
        assert overlap in (0, 3)
        return overlap // 3
    def rank(x):
        count = len(set(E[x]) & pair)
        return {0: 2, 1: 0, 2: 1}[count]
    for x in V:
        for h, y in E[x].items():
            tracking_edges += 1
            assert bit(y) == (bit(x) ^ int(h in pair))
        for z in masks:
            configurations += 1
            available = set(E[x]) - z
            choices = (available - pair) if bit(x) == 0 else (available & pair or available)
            assert choices
            for h in choices:
                response_edges += 1
                y = E[x][h]
                if rank(x) == 0:
                    assert rank(y) == 0
                else:
                    assert rank(y) < rank(x)
    # The observation-only greedy family guarantees a positive-time hit <=2.
    checked = 0
    max_depth = 0
    for initial in V:
        tree = [(initial, 0)]
        while tree:
            x, depth = tree.pop()
            if depth > 0 and bit(x) == 0:
                max_depth = max(max_depth, depth)
                continue
            assert depth < 2
            for z in masks:
                available = set(E[x]) - z
                choices = available & pair or available
                assert choices
                for h in sorted(choices):
                    checked += 1
                    tree.append((E[x][h], depth + 1))
    greedy_edges += checked
    pair_results.append({"pair": "".join(sorted(pair)),
                         "positive_time_hit_bound": max_depth,
                         "positive_time_hit_branch_checks": checked})

# Available names plus the actual ban mask recover the full named state.
reconstruction_cases = 0
for x in V:
    for z in masks:
        available = set(E[x]) - z
        recovered = available if len(available) == 3 else available | z
        assert recovered == set(name(x))
        reconstruction_cases += 1

# Descriptive partitions for the D/E relation, not a generic sensor minimum.
available_fibres = {}
relation_fibres = {}
for x in V:
    for z in masks:
        available = "".join(sorted(set(E[x]) - z))
        available_fibres.setdefault(available, set()).add(g(x))
        relation_fibres.setdefault((available, g(x) // 3), set()).add(name(x))
assert len(available_fibres) == 20
assert sum(len(v) > 1 for v in available_fibres.values()) == 9
assert len(relation_fibres) == 29
assert tracking_edges == 300 and configurations == 600
assert response_edges == 1050 and greedy_edges == 5370
assert reconstruction_cases == 60

print(json.dumps({
    "status": "pass",
    "source_commit": SOURCE_COMMIT,
    "authority_effect": "none",
    "unknown_initial_state": True,
    "observed_input": "current permitted action names; own completed action labels",
    "first_sheet_H_equal_on_all_ten_states": True,
    "construction": "six-row incidence admission and full-column complement",
    "states": 10,
    "directed_edges": 30,
    "paired_initial_states": ["ABC", "ABD"],
    "single_fixed_ban_policy": "ban the unique originally admissible member of C,D; empty otherwise",
    "paired_closure_nodes": len(seen),
    "paired_closure_directed_edges": len(pair_edges),
    "nodes": [{"states": [name(x), name(y)], "G_DE": [g(x), g(y)]}
              for x, y in sorted(seen, key=lambda p: (name(p[0]), name(p[1])))],
    "edges": pair_edges,
    "all_named_pairs": pair_results,
    "initial_relation_bit_tracking_edge_checks": tracking_edges,
    "pair_state_mask_response_configurations": configurations,
    "rank_decreasing_or_preserving_response_edges": response_edges,
    "positive_time_hit_branch_checks_all_pairs": greedy_edges,
    "available_plus_ban_full_state_reconstruction_cases": reconstruction_cases,
    "available_list_partition": {
        "distinct_lists": len(available_fibres),
        "lists_with_ambiguous_current_G_DE": sum(len(v) > 1 for v in available_fibres.values()),
        "lists_and_relation_bit_signatures": len(relation_fibres),
        "relation_signatures_with_nonunique_full_state": sum(len(v) > 1 for v in relation_fibres.values()),
    },
}, indent=2))
```

## Appendix B — Recorded direct-checker output

Extraction filename: `results.json`.

```json
{
  "status": "pass",
  "source_commit": "364ec09d7f9548f58dbeeb1ee93811d8a6260666",
  "authority_effect": "none",
  "unknown_initial_state": true,
  "observed_input": "current permitted action names; own completed action labels",
  "first_sheet_H_equal_on_all_ten_states": true,
  "construction": "six-row incidence admission and full-column complement",
  "states": 10,
  "directed_edges": 30,
  "paired_initial_states": [
    "ABC",
    "ABD"
  ],
  "single_fixed_ban_policy": "ban the unique originally admissible member of C,D; empty otherwise",
  "paired_closure_nodes": 6,
  "paired_closure_directed_edges": 12,
  "nodes": [
    {
      "states": [
        "ABC",
        "ABD"
      ],
      "G_DE": [
        3,
        0
      ]
    },
    {
      "states": [
        "ABD",
        "ABC"
      ],
      "G_DE": [
        0,
        3
      ]
    },
    {
      "states": [
        "ACE",
        "ADE"
      ],
      "G_DE": [
        0,
        3
      ]
    },
    {
      "states": [
        "ADE",
        "ACE"
      ],
      "G_DE": [
        3,
        0
      ]
    },
    {
      "states": [
        "BCE",
        "BDE"
      ],
      "G_DE": [
        0,
        3
      ]
    },
    {
      "states": [
        "BDE",
        "BCE"
      ],
      "G_DE": [
        3,
        0
      ]
    }
  ],
  "edges": [
    {
      "from": [
        "ABC",
        "ABD"
      ],
      "observed": "AB",
      "left_ban": "C",
      "right_ban": "D",
      "action": "A",
      "to": [
        "ADE",
        "ACE"
      ]
    },
    {
      "from": [
        "ABC",
        "ABD"
      ],
      "observed": "AB",
      "left_ban": "C",
      "right_ban": "D",
      "action": "B",
      "to": [
        "BDE",
        "BCE"
      ]
    },
    {
      "from": [
        "ADE",
        "ACE"
      ],
      "observed": "AE",
      "left_ban": "D",
      "right_ban": "C",
      "action": "A",
      "to": [
        "ABC",
        "ABD"
      ]
    },
    {
      "from": [
        "ADE",
        "ACE"
      ],
      "observed": "AE",
      "left_ban": "D",
      "right_ban": "C",
      "action": "E",
      "to": [
        "BCE",
        "BDE"
      ]
    },
    {
      "from": [
        "BDE",
        "BCE"
      ],
      "observed": "BE",
      "left_ban": "D",
      "right_ban": "C",
      "action": "B",
      "to": [
        "ABC",
        "ABD"
      ]
    },
    {
      "from": [
        "BDE",
        "BCE"
      ],
      "observed": "BE",
      "left_ban": "D",
      "right_ban": "C",
      "action": "E",
      "to": [
        "ACE",
        "ADE"
      ]
    },
    {
      "from": [
        "BCE",
        "BDE"
      ],
      "observed": "BE",
      "left_ban": "C",
      "right_ban": "D",
      "action": "B",
      "to": [
        "ABD",
        "ABC"
      ]
    },
    {
      "from": [
        "BCE",
        "BDE"
      ],
      "observed": "BE",
      "left_ban": "C",
      "right_ban": "D",
      "action": "E",
      "to": [
        "ADE",
        "ACE"
      ]
    },
    {
      "from": [
        "ACE",
        "ADE"
      ],
      "observed": "AE",
      "left_ban": "C",
      "right_ban": "D",
      "action": "A",
      "to": [
        "ABD",
        "ABC"
      ]
    },
    {
      "from": [
        "ACE",
        "ADE"
      ],
      "observed": "AE",
      "left_ban": "C",
      "right_ban": "D",
      "action": "E",
      "to": [
        "BDE",
        "BCE"
      ]
    },
    {
      "from": [
        "ABD",
        "ABC"
      ],
      "observed": "AB",
      "left_ban": "D",
      "right_ban": "C",
      "action": "A",
      "to": [
        "ACE",
        "ADE"
      ]
    },
    {
      "from": [
        "ABD",
        "ABC"
      ],
      "observed": "AB",
      "left_ban": "D",
      "right_ban": "C",
      "action": "B",
      "to": [
        "BCE",
        "BDE"
      ]
    }
  ],
  "all_named_pairs": [
    {
      "pair": "AB",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "AC",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "AD",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "AE",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "BC",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "BD",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "BE",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "CD",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "CE",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    },
    {
      "pair": "DE",
      "positive_time_hit_bound": 2,
      "positive_time_hit_branch_checks": 537
    }
  ],
  "initial_relation_bit_tracking_edge_checks": 300,
  "pair_state_mask_response_configurations": 600,
  "rank_decreasing_or_preserving_response_edges": 1050,
  "positive_time_hit_branch_checks_all_pairs": 5370,
  "available_plus_ban_full_state_reconstruction_cases": 60,
  "available_list_partition": {
    "distinct_lists": 20,
    "lists_with_ambiguous_current_G_DE": 9,
    "lists_and_relation_bit_signatures": 29,
    "relation_signatures_with_nonunique_full_state": 10
  }
}
```

## Appendix C — Independent compact-state checker

Extraction filename: `observation_recovery_crosscheck.py`.

```python
#!/usr/bin/env python3
"""Independent compact-state audit of observation-limited relation recovery.

Run with Python 3.10+ and assertions enabled. The optional argument names the
direct-incidence results.json; the default is results.json beside this program.
Only the standard library is used. Authority effect: none.
"""
from collections import defaultdict, deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys

if not __debug__:
    raise RuntimeError("Run without -O: assertions are part of the audit.")
if len(sys.argv) > 2:
    raise SystemExit("usage: observation_recovery_crosscheck.py [results.json]")

SOURCE_COMMIT = "364ec09d7f9548f58dbeeb1ee93811d8a6260666"
NAMES = "ABCDE"
FULL = 31
STATES = tuple(x for x in range(32) if x.bit_count() == 3)
MASKS = (0, 1, 2, 4, 8, 16)
DE = 24
CD = 12

def named(x):
    return "".join(h for i, h in enumerate(NAMES) if x & (1 << i))

def actions(x):
    return tuple(1 << i for i in range(5) if x & (1 << i))

def advance(x, h):
    assert h in actions(x)
    return (FULL ^ x) | h

def bit(x, pair):
    return int((x & pair).bit_count() != 1)

def rank(x, pair):
    return {0: 2, 1: 0, 2: 1}[(x & pair).bit_count()]

def observed(x, z):
    return x & (FULL ^ z)

def response_choices(available, b, pair):
    if b == 0:
        return actions(available & (FULL ^ pair))
    return actions((available & pair) or available)

def greedy_choices(available, pair):
    return actions((available & pair) or available)

result_path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("results.json")
record_bytes = result_path.read_bytes()
record = json.loads(record_bytes)
assert record["status"] == "pass"
assert record["source_commit"] == SOURCE_COMMIT
assert record["states"] == len(STATES) == 10
assert record["directed_edges"] == sum(len(actions(x)) for x in STATES) == 30
for x in STATES:
    for h in actions(x):
        y = advance(x, h)
        assert y in STATES and advance(y, h) == x

reconstructions = 0
available_fibres = defaultdict(set)
relation_fibres = defaultdict(set)
for x in STATES:
    for z in MASKS:
        a = observed(x, z)
        reconstructed = a if a.bit_count() == 3 else a | z
        assert reconstructed == x
        reconstructions += 1
        available_fibres[a].add(bit(x, DE))
        relation_fibres[(a, bit(x, DE))].add(x)

bit_edges = policy_configs = policy_edges = 0
greedy_first_edges = greedy_second_edges = 0
pair_checks = []
for i, j in combinations(range(5), 2):
    pair = (1 << i) | (1 << j)
    first_count = second_count = 0
    for x in STATES:
        b = bit(x, pair)
        for h in actions(x):
            assert bit(advance(x, h), pair) == (b ^ int(bool(h & pair)))
            bit_edges += 1
        for z in MASKS:
            a = observed(x, z)
            choices = response_choices(a, b, pair)
            assert choices
            policy_configs += 1
            for h in choices:
                next_rank = rank(advance(x, h), pair)
                assert next_rank == 0 if rank(x, pair) == 0 else next_rank < rank(x, pair)
                policy_edges += 1
            for h in greedy_choices(a, pair):
                y = advance(x, h)
                first_count += 1
                if bit(y, pair) == 0:
                    continue
                for z2 in MASKS:
                    for h2 in greedy_choices(observed(y, z2), pair):
                        assert bit(advance(y, h2), pair) == 0
                        second_count += 1
    greedy_first_edges += first_count
    greedy_second_edges += second_count
    pair_checks.append({"pair": named(pair), "positive_time_hit_bound": 2,
                        "positive_time_hit_branch_checks": first_count + second_count})

assert bit_edges == record["initial_relation_bit_tracking_edge_checks"] == 300
assert policy_configs == record["pair_state_mask_response_configurations"] == 600
assert policy_edges == record["rank_decreasing_or_preserving_response_edges"] == 1050
assert greedy_first_edges == 870
assert greedy_second_edges == 4500
assert greedy_first_edges + greedy_second_edges == record["positive_time_hit_branch_checks_all_pairs"] == 5370
assert pair_checks == record["all_named_pairs"]
assert reconstructions == record["available_plus_ban_full_state_reconstruction_cases"] == 60
partition = {
    "distinct_lists": len(available_fibres),
    "lists_with_ambiguous_current_G_DE": sum(len(v) > 1 for v in available_fibres.values()),
    "lists_and_relation_bit_signatures": len(relation_fibres),
    "relation_signatures_with_nonunique_full_state": sum(len(v) > 1 for v in relation_fibres.values()),
}
assert partition == record["available_list_partition"]

def fixed_policy(x):
    selected = x & CD
    return selected if selected.bit_count() == 1 else 0

start = (7, 11)  # ABC, ABD.
assert [named(x) for x in start] == record["paired_initial_states"]
queue = deque([start])
seen = {start}
edges = []
while queue:
    x, y = queue.popleft()
    zx, zy = fixed_policy(x), fixed_policy(y)
    a = observed(x, zx)
    assert a == observed(y, zy) == (x & y)
    assert a.bit_count() == 2 and x ^ y == CD
    assert bit(x, DE) != bit(y, DE)
    for h in actions(a):
        successor = (advance(x, h), advance(y, h))
        assert successor[0] ^ successor[1] == CD
        edges.append({"from": [named(x), named(y)], "observed": named(a),
                      "left_ban": named(zx), "right_ban": named(zy),
                      "action": named(h), "to": [named(t) for t in successor]})
        if successor not in seen:
            seen.add(successor)
            queue.append(successor)
nodes = [{"states": [named(x), named(y)], "G_DE": [3 * bit(x, DE), 3 * bit(y, DE)]}
         for x, y in sorted(seen, key=lambda pair: tuple(map(named, pair)))]
canonical = lambda values: sorted(json.dumps(v, sort_keys=True) for v in values)
assert canonical(nodes) == canonical(record["nodes"])
assert canonical(edges) == canonical(record["edges"])
assert len(nodes) == record["paired_closure_nodes"] == 6
assert len(edges) == record["paired_closure_directed_edges"] == 12

print(json.dumps({
    "status": "pass",
    "source_commit": SOURCE_COMMIT,
    "representation": "five-bit three-element states and reduced complement update",
    "direct_result_sha256": hashlib.sha256(record_bytes).hexdigest(),
    "states": len(STATES), "directed_edges": 30,
    "pair_state_mask_response_configurations": policy_configs,
    "rank_decreasing_or_preserving_response_edges": policy_edges,
    "initial_relation_bit_tracking_edge_checks": bit_edges,
    "available_plus_ban_full_state_reconstruction_cases": reconstructions,
    "greedy_first_step_edges": greedy_first_edges,
    "greedy_second_step_edges_after_first_miss": greedy_second_edges,
    "positive_time_hit_branch_checks_all_pairs": greedy_first_edges + greedy_second_edges,
    "paired_closure_nodes": len(nodes), "paired_closure_directed_edges": len(edges),
    "available_list_partition": partition,
    "direct_incidence_result_comparison": "all compared values and graph records match",
}, indent=2))
```

## Appendix D — Recorded compact-checker output

Extraction filename: `crosscheck_results.json`.

```json
{
  "status": "pass",
  "source_commit": "364ec09d7f9548f58dbeeb1ee93811d8a6260666",
  "representation": "five-bit three-element states and reduced complement update",
  "direct_result_sha256": "f2481600c0673861d4dd67a3c809e7f5da90b6b86ea31f531ddaa16fc8289bc2",
  "states": 10,
  "directed_edges": 30,
  "pair_state_mask_response_configurations": 600,
  "rank_decreasing_or_preserving_response_edges": 1050,
  "initial_relation_bit_tracking_edge_checks": 300,
  "available_plus_ban_full_state_reconstruction_cases": 60,
  "greedy_first_step_edges": 870,
  "greedy_second_step_edges_after_first_miss": 4500,
  "positive_time_hit_branch_checks_all_pairs": 5370,
  "paired_closure_nodes": 6,
  "paired_closure_directed_edges": 12,
  "available_list_partition": {
    "distinct_lists": 20,
    "lists_with_ambiguous_current_G_DE": 9,
    "lists_and_relation_bit_signatures": 29,
    "relation_signatures_with_nonunique_full_state": 10
  },
  "direct_incidence_result_comparison": "all compared values and graph records match"
}
```

## Appendix E — Local verification record

Extraction filename: `verification_record.json`.

```json
{
  "status": "pass",
  "research_date": "2026-12-23",
  "execution_kind": "local finite-model calculations",
  "python_version": "3.12.16",
  "source_commit": "364ec09d7f9548f58dbeeb1ee93811d8a6260666",
  "direct_incidence_program": {
    "exit_code": 0,
    "stderr_bytes": 0
  },
  "independent_compact_program": {
    "exit_code": 0,
    "stderr_bytes": 0,
    "status": "pass",
    "source_commit": "364ec09d7f9548f58dbeeb1ee93811d8a6260666",
    "representation": "five-bit three-element states and reduced complement update",
    "direct_result_sha256": "f2481600c0673861d4dd67a3c809e7f5da90b6b86ea31f531ddaa16fc8289bc2",
    "states": 10,
    "directed_edges": 30,
    "pair_state_mask_response_configurations": 600,
    "rank_decreasing_or_preserving_response_edges": 1050,
    "initial_relation_bit_tracking_edge_checks": 300,
    "available_plus_ban_full_state_reconstruction_cases": 60,
    "greedy_first_step_edges": 870,
    "greedy_second_step_edges_after_first_miss": 4500,
    "positive_time_hit_branch_checks_all_pairs": 5370,
    "paired_closure_nodes": 6,
    "paired_closure_directed_edges": 12,
    "available_list_partition": {
      "distinct_lists": 20,
      "lists_with_ambiguous_current_G_DE": 9,
      "lists_and_relation_bit_signatures": 29,
      "relation_signatures_with_nonunique_full_state": 10
    },
    "direct_incidence_result_comparison": "all compared values and graph records match"
  },
  "assertions": "enabled",
  "repository_ci_run": false,
  "physical_or_neural_experiment": false,
  "files": {
    "observation_recovery_probe.py": {
      "bytes": 6698,
      "sha256": "9e669e0b165e93e74b76fd7c47ed9a1427d07953a08f15dd56c4bc793a13c601"
    },
    "results.json": {
      "bytes": 5504,
      "sha256": "f2481600c0673861d4dd67a3c809e7f5da90b6b86ea31f531ddaa16fc8289bc2"
    },
    "observation_recovery_crosscheck.py": {
      "bytes": 7112,
      "sha256": "1ebf81a211db67035f4cbc0ee14cef725217f0ea82dcb186fdaa6531decd4ab1"
    },
    "crosscheck_results.json": {
      "bytes": 1024,
      "sha256": "fcaf74541af1d7d5627281e3b16c9ee53f4eda5b42c929a005fb5e89f9ce3454"
    }
  },
  "separate_text_review": {
    "scope": "mathematical quantifiers, visit/current-target certification/permanent-maintenance distinction, initialization minimum and evidence boundary",
    "material_corrections_required": false,
    "review_kind": "separate assistant review of the complete research body"
  },
  "separate_program_rerun": {
    "execution_mode": "python -I, same local environment, separate reviewer",
    "observation_recovery_probe.py": {
      "exit_code": 0,
      "stderr_bytes": 0,
      "stdout_bytes": 5504,
      "recorded_output_byte_equal": true,
      "stdout_sha256": "f2481600c0673861d4dd67a3c809e7f5da90b6b86ea31f531ddaa16fc8289bc2"
    },
    "observation_recovery_crosscheck.py": {
      "exit_code": 0,
      "stderr_bytes": 0,
      "stdout_bytes": 1024,
      "recorded_output_byte_equal": true,
      "stdout_sha256": "fcaf74541af1d7d5627281e3b16c9ee53f4eda5b42c929a005fb5e89f9ce3454"
    }
  }
}
```

## Appendix F — Pinned source and upload-base bindings

Extraction filename: `sources.json`.

```json
{
  "repository": "HKati/pulse-release-gates-0.1",
  "source_commit": "364ec09d7f9548f58dbeeb1ee93811d8a6260666",
  "preceding_pull_request": 3130,
  "source_documents": [
    {
      "path": "docs/PULSEMECH_TRANSITION_METER_CHANGING_RESTRICTIONS_AND_RECOVERY_v0.md",
      "git_blob_sha": "60f656946f4b9ffc2ed5a6921e07094cf2e984ba",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_TRANSITION_METER_CHANGING_RESTRICTIONS_AND_RECOVERY_v0.md"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md",
      "git_blob_sha": "cd43c72dbecec5441e977345b0e0185aa8f40429",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md"
    },
    {
      "path": "docs/PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md",
      "git_blob_sha": "654d43302ce3e21e674d375e02509872563d6c56",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md"
    },
    {
      "path": "docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md",
      "git_blob_sha": "db6f815564fca563d9c81b21c2c1c9c221e6e203",
      "url": "https://github.com/HKati/pulse-release-gates-0.1/blob/364ec09d7f9548f58dbeeb1ee93811d8a6260666/docs/PULSEMECH_EXTRAPARADOX_ENDPOINT_PARTICIPATION_AND_ORDER_v0.md"
    }
  ],
  "upload_base_files": [
    {
      "path": "docs/INDEX.md",
      "git_blob_sha": "40fa700b087e4ba4ab421b1ad40dc6e04dbac14b"
    },
    {
      "path": "CHANGELOG.md",
      "git_blob_sha": "9370eb1dd85acc9dd39b8144fc04de76c762b22a"
    }
  ]
}
```
