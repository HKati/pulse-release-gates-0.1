# PULSEmech — Can observing A decide whether B is available?

*Mathematical supplement to [Link check #5291](PULSEMECH_RVE_LINK_CHECK_5291_v0.md) · 28 December 2026 · v0*

Starting from `ABC`, perform `B` or `C`. Either choice leaves the entire
A column equal to `456`. After `B`, operation B is available. After `C`,
it is unavailable. Even the complete first-sheet Gram matrix is identical
in the two outcomes.

This example separates two questions in the [RVE test](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md#a-test-for-one-form-of-rve).

1. Does a zero measurement imply a zero target? One state with $m=0$ and $q=1$ refutes that implication.
2. Can **any** deterministic rule recover the target from retained information $R$? Two states with equal $R$ and different $q$ rule out every such rule on a domain containing both.

## From the incidence rule to ten states

Use the [ten-state component](../PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md#6-the-ten-state-counterexample)
with the [original operation rule](../PULSEMECH_TRANSITION_METER_CHANGING_RESTRICTIONS_AND_RECOVERY_v0.md).
There are no additional restrictions on operation sequences in this calculation.

Let $L=\{A,B,C,D,E\}$. Each column of the binary $6\times5$ incidence
matrix $M_X$ contains three ones. Write `123` for the column supported
on rows 1, 2 and 3, and `456` for its complement. A state $X$ names the
three labels carrying `123`. The other two carry `456`. Thus `ABC` starts
with columns `(123,123,123,456,456)` in label order.

To test operation $h$, omit its column. Each row must then occur twice.
Omitting `123` leaves two copies of each column type. Omitting `456`
leaves three copies of `123` and one of `456`. An allowed operation
keeps the selected column and complements each of the other four. Hence

```math
h\text{ is available at }X\iff h\in X,\qquad
T_h(X)=\{h\}\cup(L\setminus X)\quad(h\in X).
```

The result is again a triple and applying the same operation twice restores
the start. Two triples are adjacent exactly when they share one label,
which identifies the operation. For two distinct triples sharing two labels,
the complement in $L$ of their intersection is adjacent to both. Every
triple is therefore reachable from `ABC` in at most two steps. The component
has $\binom{5}{3}=10$ states and $10\cdot3=30$ directed transitions.

## What the observer keeps

Let $J_3$ be the three-by-three matrix of ones. Rows in the first block
share three columns, rows in the second share two, and rows in different
blocks share none. The first-sheet Gram matrix has one value throughout.

```math
H(X)=M_XM_X^{\mathsf T}=
\begin{pmatrix}3J_3&0\\0&2J_3\end{pmatrix},
\qquad m(X)=\mathbf{1}_{A\in X},\qquad q(X)=\mathbf{1}_{B\in X}.
```

Retain $R(X)=(H(X),M_X[:,A],m(X))$. Here $m$ records whether A is
available. A zero says nothing about an attempted execution. The target
$q$ asks whether B is available in that same state. The observer retains
the full A column and omits the other four columns and the executed label.
On this component, equality of $m$ already implies equality of $R$.

| State | A column | m | q | After A | After B | After C | After D | After E |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| ABC | 123 | 1 | 1 | ADE | BDE | CDE | — | — |
| ABD | 123 | 1 | 1 | ACE | BCE | — | CDE | — |
| ABE | 123 | 1 | 1 | ACD | BCD | — | — | CDE |
| ACD | 123 | 1 | 0 | ABE | — | BCE | BDE | — |
| ACE | 123 | 1 | 0 | ABD | — | BCD | — | BDE |
| ADE | 123 | 1 | 0 | ABC | — | — | BCD | BCE |
| BCD | 456 | 0 | 1 | — | ABE | ACE | ADE | — |
| BCE | 456 | 0 | 1 | — | ABD | ACD | — | ADE |
| BDE | 456 | 0 | 1 | — | ABC | — | ACD | ACE |
| CDE | 456 | 0 | 0 | — | — | ABC | ABD | ABE |

A dash marks an unavailable operation. The three states `BCD`, `BCE`
and `BDE` each refute $m=0\Rightarrow q=0$. Pair each with `CDE` to
obtain three **unordered pairs** with the same $R$ and different $q$.

For fixed bits $m=i$ and $q=j$, choose the remaining $3-i-j$ members
from C, D and E. This gives $n_{ij}=\binom{3}{3-i-j}$. For each measured
value choose one state from each target group. This counts each unordered
pair once.

```math
n_{00}n_{01}+n_{10}n_{11}=1\cdot3+3\cdot3=12.
```

The split is 3 pairs at zero and 9 at one. Permuting labels preserves
the transition rule and carries this count to every ordered choice of
distinct measurement and target labels. The checker enumerates all
$5\cdot4=20$ choices separately. Each yields 12 pairs.

## Equal observation histories

The shortest example from a common start takes one step. At zero steps
both endpoints would be the same state.

```math
ABC\xrightarrow{B}BDE,\qquad ABC\xrightarrow{C}CDE.
```

The two original three-step sequences also agree at every observation.

```math
\begin{aligned}
ABC&\xrightarrow{C}CDE\xrightarrow{E}ABE\xrightarrow{B}BCD,\\
ABC&\xrightarrow{C}CDE\xrightarrow{E}ABE\xrightarrow{E}CDE.
\end{aligned}
```

Including the initial state, both measured histories are $(1,0,1,0)$ and
both A-column histories are `(123,456,123,456)`. The final target values
are 1 and 0 respectively. The second sequence legally undoes its E step.
The executed labels distinguish the routes. A record including those labels
and the known start would determine the endpoints.

## How the six observations enter the argument

For each case, code the recorded link failure as $m_i=0$. Give $q_i$
the precise meaning in the last column. Each row of the [study](PULSEMECH_RVE_LINK_CHECK_5291_v0.md)
provides at least one observation with $m_i=0$ and $q_i=1$ under that
definition. The times and objects are part of the definitions.

| Case | Recorded failure | Separate positive observation defining the target |
| --- | --- | --- |
| E01 | HTTP 307 → 404 | Later run listings contained 24 of the 40 queried artifact IDs. |
| E02 | ORCID HTTP 403 | A browser later displayed the profile for the stated ID. |
| E03 | Badge HTTP 301 → 404 | The DOI resolved to the specified Zenodo record. |
| E04 | Raw source HTTP 404 | The `devscripts 2.26.15` archive contained `scripts/debrebuild.pl` under `devscripts/`. |
| E05 | PDF endpoint certificate expired | The publisher identified Turing's paper by DOI. The PDF bytes remain unchecked. |
| E06 | Two local directories absent | The publication archive for the same commit contained both target indexes. |

**Two cases also supply empirical pairs for the second question.** Their
retained information and target tests must be stated separately.

- **E01.** Retain the ordered HTTP status sequence. Test membership of the
  artifact ID in its later run listing. The same sequence accompanies 24
  positive and 16 negative answers. A negative answer leaves deletion open.
- **E06.** Retain the complete HTML bytes and one fixed relative link. Apply
  the same regular-file test for the target `index.html` in each tree.
  Each link gives 0 in the source tree and 1 in the publication tree.
  The paired observation here is the identical page and link. The job
  inspected only the source tree. Public HTTP status at that time is unknown.

E02–E05 lack a matched observation with the opposite answer. The finite
model proves a statement about its own states. The six cases use its
logical tests without assuming that any service follows its transitions.
No inference about Lychee's reasoning or unrecorded past service state
follows from the calculation. This supplement has `authority_effect=none`.

## Offline verification

Run from the repository root or the unpacked study directory with Python 3.11+.

```bash
python3 -I -S -B tools/check_rve_ten_state_v0.py
python3 -I -S -B tests/test_check_rve_ten_state_v0.py
```

The [checker](../../tools/check_rve_ten_state_v0.py) visits full incidence
matrices, applies the row-count test and checks every successor against the
subset rule. It compares its output byte for byte with the [reference result](../../preservation/rve_ten_state_v0/verification.json)
and checks the [inventory](../../preservation/rve_ten_state_v0/SHA256SUMS).
The [tests](../../tests/test_check_rve_ten_state_v0.py) reconstruct the
graph independently by intersecting triples and check the counts, paths
and rejection of changed records.
