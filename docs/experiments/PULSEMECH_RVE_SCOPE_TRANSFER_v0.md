# PULSEmech — When does a decision rule transfer across contexts?

*Relation Validity Error (RVE) · Extraparadoxon · 28 December 2026 · v0*  
Supporting research for [#3069](https://github.com/HKati/pulse-release-gates-0.1/issues/3069)
and [#2858](https://github.com/HKati/pulse-release-gates-0.1/issues/2858).
Follow-up to the [ten-state study](PULSEMECH_RVE_TEN_STATE_v0.md) in
[PR #3150](https://github.com/HKati/pulse-release-gates-0.1/pull/3150).

**A rule can work in every component separately and still fail when the
component is unknown.** In the six-row model, the first-sheet matrix,
column A, its availability and the A/B overlap determine whether B is
available within each of 76,520 active components. Pool the components
and 3,960 distinct readings admit both answers. A different observation,
one bit in addition to the first-sheet matrix, suffices on all 3,200,000
labeled states.

[Reference counts](../../preservation/rve_scope_transfer_v0/verification.json)
· [Offline checker](../../tools/check_rve_scope_transfer_v0.py)
· [Tests](../../tests/test_check_rve_scope_transfer_v0.py)

## 1. When can one rule serve several contexts?

Keep the meaning of the observation and the target question fixed.
In context $c$, let $D_c$ contain every admissible pair of a retained
observation $r$ and a target value $q$. An observation can include a
complete measurement history. Write the set of possible answers as

```math
V_c(r)=\{q\mid(r,q)\in D_c\}.
```

**Criterion.** A single exact function of $r$ exists on the observations
that occur across the declared contexts if and only if

```math
\forall r,\qquad \left|\bigcup_c V_c(r)\right|\leq 1.
```

**Proof.** Two different answers for the same input would require two
outputs from a function at one argument. Conversely, for each input that
occurs, assign its unique possible answer. This function agrees with every
admissible pair. An empty union supplies no answer. The argument allows
infinite domains and nondeterministic dynamics. Existence alone gives no
guarantee that an algorithm can compute the function in finite time.

If each context already admits its own exact rule, the rules combine
precisely when they agree on every observation shared by two contexts.
Separate validation can miss disagreement on this intersection.

For a previously justified answer $r\mapsto q_0$, the following table
uses the **complete** set of possible answers under the new conditions.

| New answer set | Consequence for reuse |
| --- | --- |
| Exactly $q_0$ | The earlier answer still holds for this reading and question. |
| Exactly one other value | The earlier answer would be wrong. |
| Several values | The observation leaves the target unresolved. |
| Empty | The new model admits no such reading. It supplies no decision. |

In a sample, absence may mean missing coverage. One observed answer
cannot establish uniqueness without a coverage argument. Two admissible
states sharing a reading and disagreeing on the answer already disprove
a common exact rule. If the question changes, establish how the old and
new answers correspond before testing reuse.

This is a target-specific criterion. In a deterministic state space,
a representation sufficient for *every* possible target must distinguish
every pair of distinct states. Otherwise the question “is this the first
state of the pair?” separates two states with identical observations.

## 2. A concrete collision

Use the [two-sheet incidence model](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md).
Each of the five named columns A through E of a binary $6\times5$ matrix
$M$ contains three ones. Column contents may repeat. Write `124` for
the set of rows 1, 2 and 4. A label is available if omitting its column
leaves every row covered exactly twice. A step keeps the selected column
and complements the other four in the six-row universe. No additional
operation restrictions apply.

Let $H=MM^{\mathsf T}$ and $G=M^{\mathsf T}M$. The base reading $R$
retains $H$, the full A column and the availability of A. The target $q$
asks **is B available now?** Augment $R$ with the exact overlap
$G_{AB}=|A\cap B|$.

| State | A | B | C | D | E | A available | A/B overlap | B available |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| X | 124 | 123 | 146 | 356 | 235 | 0 | 2 | 1 |
| Y | 124 | 146 | 123 | 356 | 235 | 0 | 2 | 0 |

Swapping B and C preserves every entry of $H$. Both degree vectors are
$(3,3,3,2,2,2)$. Omitting B in X leaves six twos. In Y it leaves
$(2,3,3,1,2,1)$. Both states are active because X permits B and Y permits C.
The two readings agree in every retained field.

## 3. Why the collision crosses components

A component consists of states connected by allowed steps. Every step
can be reversed by selecting the same label again. An active state permits
at least one step.

1. Write $d_i=H_{ii}$. In an active state, the selected column must
   contain exactly the rows of degree 3. Call that triple $U$. Every other
   row has degree 2.
2. In the four remaining columns every row has two ones. Complementing
   the four columns preserves this count. Thus the degrees and $U$ stay
   fixed. Each named column can only keep its contents or take their
   complement.
3. The bit $e_B=\mathbf{1}_{B\in\{U,U^c\}}$ is therefore constant in
   each component. When it is zero, B is unavailable everywhere in that
   component.
4. When $e_B=1$, set $p=|A\cap U|$, computable from $H$ and A. The
   overlap is $p$ for $B=U$ and $3-p$ for $B=U^c$. These integers differ
   because their sum is odd. Hence B is available exactly when $G_{AB}=p$.

Given the component, its fixed bit selects the appropriate rule. In X
that bit is 1 and in Y it is 0. No admissible history connects X and Y.
Discarding the context merges two incompatible answers. Knowledge of
the component bit suffices here even without the full component identity.

## 4. A different bit works across the entire domain

Let $s_B$ be the sum of row B of $G$, **including** its diagonal entry.
Counting incidences through B gives

```math
s_B=\sum_{j\in\{A,B,C,D,E\}}G_{Bj}=\sum_{i\in B}d_i.
```

The following rule includes isolated states.

```math
q=1\iff
\left(\forall i,\ d_i\in\{2,3\}\right)\ \land\ (s_B=9).
```

**Proof.** If B is available, its three rows have degree 3 and the others
degree 2. Conversely, if every degree is 2 or 3, the 15 incidences force
exactly three degree-3 rows. A sum of 9 over three rows picks precisely
those three. Omitting B then leaves every degree equal to 2.

The diagonal of $H$ already supplies the degrees. The observer only needs
one additional bit, the truth value of $s_B=9$. X and Y prove that zero
additional bits cannot suffice for $R$ alone. The bound concerns the
extra information transmitted for this binary target. Computing the bit
requires access to overlaps involving B or equivalent data. It does not
measure acquisition cost or solve every other target.

**Removing the degree condition.** In `(145,145,123,123,123)` the degrees
are $(5,3,3,2,2,0)$. The B row still sums to 9, but removing B fails
the coverage test. Across the whole domain, 942,960 states satisfy
the sum test and 37,200 permit B. The difference is **905,760 false
positives**. The rule using both conditions agrees with direct omission
in all 3,200,000 states.

### Equal-weight columns in other dimensions

Take $n$ rows and $k$ binary columns of weight $w$. Require exactly $t$
incidences per row after omitting a specified column B. The count
$(k-1)w=nt$ is necessary. Under this count,

```math
q=1\iff
\left(\forall i,\ d_i\in\{t,t+1\}\right)\ \land\ (s_B=w(t+1)).
```

Exactly $w$ rows then have degree $t+1$ whenever the degree condition
holds. The maximum sum selects all of them. The converse follows by
restoring B after a valid omission. This argument uses uniform weights
and a uniform omission target. The component argument in Section 3
also uses the particular dynamics and odd column weight.

## 5. Exhaustive results

Each named column has $\binom{6}{3}=20$ choices. The checker visits all
$20^5$ ordered states and obtains the target by omitting B directly.
One group contains all states giving the same retained reading. A group
with $z$ negative and $o$ positive answers contributes $zo$ unordered
pairs with opposite answers. These counts do not estimate a failure rate.

| Retained data | Distinct readings | Ambiguous readings | States in ambiguous groups | Opposite-answer pairs |
| --- | ---: | ---: | ---: | ---: |
| R | 176,800 | 6,400 | 140,600 | 610,440 |
| R and whether A equals B | 207,580 | 6,060 | 129,240 | 557,280 |
| R and exact A/B overlap | 375,400 | 3,960 | 56,160 | 194,400 |
| R and whether the B row sums to 9 | 289,280 | 0 | 0 | 0 |

In the original ten-state example the only column types are `123` and
`456`. There, A availability and A/B equality together decide B availability.
The larger domain permits other triples. Exact overlap gives four possible
values and still leaves ambiguity. The two-valued sum test resolves it
when the observer retains the degrees.

The graph contains 167,600 active states, 186,000 directed steps and
3,032,400 isolated states. For the exact overlap with $R$, zero readings
are ambiguous when grouped separately inside each active component.
Pooling just the active states already gives 3,960 ambiguous readings.
Including isolated states leaves that count unchanged.

### Counting the components independently

Fix the high-degree triple $U$. Write $a$ for the number of copies of $U$
and $b$ for the number of copies of $U^c$. In an active state $a\ge1$.
One step changes $(a,b)$ to $(b+1,a-1)$. The other columns each meet
$U$ in one or two rows. Their two multiplicities are $1+a-2b$ and
$4-2a+b$, obtained by counting columns and the nine incidences in $U$.
Requiring both to be nonnegative gives the five types below.

| Type $(a,b)$ | States per fixed U and fixed marked available label | All labeled states | Component role |
| --- | ---: | ---: | --- |
| (1,0) | 1,350 | 135,000 | End of a two-state edge |
| (1,1) | 144 | 14,400 | Leaf of a three-state path |
| (2,0) | 144 | 7,200 | Center of a three-state path |
| (2,1) | 216 | 10,800 | Vertex of a six-cycle |
| (3,2) | 6 | 200 | Vertex of a ten-state component |

To reproduce the second column, mark a label carrying $U$ and let each
row select two of the four remaining labels. Enumerate the $6^6$ choices,
keeping exactly three rows per column. For the third column multiply
by 20 choices of $U$ and five marks, then divide by $a$ possible marks
per state.

- Type (1,0) has one reversible move. Its states form 67,500 edges.
- Each (2,0) center has two different (1,1) leaves, giving 7,200 paths.
- At (2,1), the three labels carrying $U$ or $U^c$ form a triangle of
  choices for the sole $U^c$ label. The two remaining columns are
  complementary and exchange contents on each step. A circuit of the
  triangle reverses them. Two circuits restore them, giving 1,800 six-cycles.
- At (3,2), choosing the three labels carrying $U$ gives the connected
  ten-state graph for each $U$, hence 20 components.

The sum is **76,520 active components**. The test reconstructs these
counts from marked columns independently of the graph traversal.

## 6. Reproduction and limits

From the checkout or the unpacked study, use Python 3.11 or later.

```bash
python3 -I -S -B tools/check_rve_scope_transfer_v0.py
python3 -I -S -B tests/test_check_rve_scope_transfer_v0.py
```

The checker validates the [SHA-256 inventory](../../preservation/rve_scope_transfer_v0/SHA256SUMS),
recomputes the result, compares it byte for byte with the reference and
writes the verified JSON to standard output. It uses no network, external
dependencies or prior-run inputs. The SHA-256 of the UTF-8 output with LF
line endings is `1256bb85d7c5d765e7f0b67efe5d905fb6183fe6e06fafccc0af9afd29420f79`.

The tests also reconstruct the pooled table independently. Hold A at
`123` by row symmetry and enumerate B and each multiset of columns C, D
and E. Weight the 30,800 cases by their distinct orderings, then account
for all 20 choices of A. Unlike the checker, this calculation builds
the full matrix explicitly. Additional tests cover the witness, the
degree condition, other dimensions and changes to the saved record.

The [RVE criterion](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md)
and [target-relative evidence model](../PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md)
supply the starting definitions. For a change of environment or policy,
first identify which readings have the same meaning and which target
remains fixed. Test agreement on that shared domain and establish coverage
for any new readings. The finite counts apply to the stated incidence
model. They establish no completeness claim about observed services,
physical processes or release evidence. No policy or release authority
changes follow from this research. `authority_effect=none`.
