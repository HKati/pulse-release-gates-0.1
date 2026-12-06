# PULSEmech Transition Meter — Identity-bound operational validity

## A finite 42,504-state witness for path opening, projection loss and local direction

```yaml
document_role: supporting_measurement_note
repository_integration_status: documentation_with_companion_source
canonical_dependency: PULSEMECH_TRANSITION_METER.md
foundational_issue: "#2858"
repository_preparation_base: 414b979766a7262159187c506657877eb8707701
repository_preparation_tree: f003915fb45bbf8fc56e934a270f792afe506c6d
preparation_date: 2026-12-06
measurement_object: identity_bound_operation_validity_change
finite_unlabeled_state_space: 42504
implementation_scope: standard_library_exhaustive_finite_probe
local_operational_direction_status: established_in_finite_model
global_irreversible_direction_status: not_established
extraparadoxon_direction_status: not_established
physical_validation_status: not_performed
authority_effect: none
```

## 1. Purpose and bounded contribution

The canonical [PULSEmech Transition Meter](../PULSEMECH_TRANSITION_METER.md)
separates measured states from the evidence-bound transition that connects them.
The [relation-preserving discrimination note](PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md)
shows that complete local and pairwise summaries can still omit a target-relevant
joint relation.

This note adds a different finite result:

> A relation-changing operation can make a previously invalid identity-bound
> operation valid, even while the selected pairwise projection remains exactly
> unchanged.

The result supplies:

- an exact five-column incidence model;
- an identity-bound operation-validity set;
- one explicit `U_E -> V_DE -> U_D` witness;
- a precise interpretation of the earlier `15 / 9` distinction;
- an exhaustive enumeration of all 42,504 unlabeled states;
- a formal Relation Validity Error condition;
- a local operational-order relation;
- and the exact boundary between local path opening and a global irreversible
  direction.

The companion files are:

- [finite probe](../examples/transition_meter_operational_validity_v0/operational_validity_probe.py);
- [regression and exhaustive checks](../examples/transition_meter_operational_validity_v0/test_operational_validity_probe.py);
- [deterministic result](../examples/transition_meter_operational_validity_v0/results.json).

The model is finite and synthetic. It does not establish a physical
correspondence, a causal law, the physical extraparadoxon direction or a new
release-authority mechanism.

---

## 2. Exact finite model

### 2.1 Two sheets and identity-bound columns

Let the first sheet contain six identified elements:

```text
F = {1, 2, 3, 4, 5, 6}.
```

Let the second sheet contain five identified elements:

```text
J = {A, B, C, D, E}.
```

Each second-sheet identity `j` has exactly three first-sheet partners:

```math
S_j \subset F,
\qquad
|S_j|=3.
```

An identity-bound state is:

```math
X=(S_A,S_B,S_C,S_D,S_E).
```

Its incidence matrix is:

```math
M^{\mathrm{id}}(X)\in\{0,1\}^{6\times5},
\qquad
M_{ij}=1 \iff i\in S_j.
```

The second-sheet identities are part of this state. Exchanging columns `D` and
`E` therefore changes the identity-bound state even when the unordered column
multiset remains the same.

### 2.2 The unlabeled quotient

For the exhaustive finite enumeration, forget the second-sheet column order and
retain only the multiset of five triples:

```math
[X]=\{\!\{S_A,S_B,S_C,S_D,S_E\}\!\}.
```

There are:

```math
\binom{6}{3}=20
```

possible column types. Choosing five columns with repetition and without order
gives:

```math
|\Omega|
=
\binom{20+5-1}{5}
=
\binom{24}{5}
=
42\,504.
```

This 42,504-state quotient is complete for the declared model. It is not a sample.

### 2.3 Pairwise first-sheet projection

The pairwise projection is:

```math
C(X)=M^{\mathrm{id}}(X)M^{\mathrm{id}}(X)^{\mathsf T}.
```

The diagonal records first-sheet degrees. The off-diagonal entries record how
many second-sheet columns contain each first-sheet pair.

Column permutation does not change `C`. Therefore `C` is a projection of the
unlabeled quotient rather than a complete identity-bound state.

---

## 3. The four-column complement operation

### 3.1 Degree condition

Define the degree of first-sheet element `i`:

```math
d_i(X)=\sum_{j\in J}M_{ij}.
```

An operation at second-sheet identity `j` is valid exactly when removing that
column leaves every first-sheet element with degree two:

```math
d_i(X)-M_{ij}=2
\qquad
\text{for every }i\in F.
```

Equivalently:

```math
d_i(X)=2+M_{ij}.
```

Define:

```math
H(X)=\{i\in F:d_i(X)=3\}.
```

Then an operation at `j` is valid exactly when:

```math
|H(X)|=3,
\qquad
S_j=H(X),
```

and every other degree is two.

The complete identity-bound validity set is:

```math
\mathcal A(X)=\{j\in J:T_j\text{ is valid at }X\}.
```

If several second-sheet identities carry the same `H(X)` triple, each of those
identity-bound operations is valid.

### 3.2 Operation definition

For a valid identity `j`, keep its column and complement the other four columns
inside `F`:

```math
M'_{\cdot j}=M_{\cdot j},
```

```math
M'_{\cdot k}=\mathbf 1-M_{\cdot k}
\qquad(k\ne j).
```

This defines:

```math
T_j:X\longrightarrow X'.
```

The operation changes relations. It does not add or remove a first-sheet or
second-sheet identity.

---

## 4. Three exact properties of the operation

### 4.1 Validity is identity-bound

The degree vector identifies the eligible triple `H(X)`, but not which
second-sheet identity carries it when that identity has been removed by a
projection.

Thus the validity question is not only:

```text
Does this triple occur?
```

It is:

```text
Which identified second-sheet element currently carries the eligible triple?
```

### 4.2 Every valid operation is an involution

The four nonselected columns contain every first-sheet element exactly twice.
Complementing all four therefore leaves every first-sheet element present twice
among those columns. The selected column remains valid, and complementing the
same four columns again restores the source state:

```math
T_j(T_j(X))=X.
```

This proves reversibility of each individual valid edge in the present model.

### 4.3 Every valid operation preserves `C=M M^T`

For one first-sheet element `a`, the four nonselected columns contain `a`
exactly twice. After complementing them, `a` still occurs twice. The diagonal of
`C` is unchanged.

For distinct first-sheet elements `a` and `b`, write the nonselected-column
contribution after complementation as:

```math
\sum_{k\ne j}(1-M_{ak})(1-M_{bk}).
```

The validity condition gives:

```math
\sum_{k\ne j}M_{ak}=2,
\qquad
\sum_{k\ne j}M_{bk}=2.
```

Therefore:

```math
\begin{aligned}
\sum_{k\ne j}(1-M_{ak})(1-M_{bk})
&=4
-\sum_{k\ne j}M_{ak}
-\sum_{k\ne j}M_{bk}
+\sum_{k\ne j}M_{ak}M_{bk}\\
&=4-2-2+\sum_{k\ne j}M_{ak}M_{bk}\\
&=\sum_{k\ne j}M_{ak}M_{bk}.
\end{aligned}
```

The selected column is unchanged, so:

```math
C(T_j(X))=C(X).
```

The operation is therefore invisible to this pairwise projection even when it
changes the identity-bound validity set.

---

## 5. The identity-bound `U_E -> V_DE -> U_D` witness

Use the second-sheet identity order `A,B,C,D,E`.

| State | A | B | C | D | E | Validity set |
|---|---|---|---|---|---|---|
| `U_E` | `124` | `135` | `236` | `456` | `123` | `{E}` |
| `V_DE` | `356` | `246` | `145` | `123` | `123` | `{D,E}` |
| `U_D` | `124` | `135` | `236` | `123` | `456` | `{D}` |

### 5.1 First operation

At `U_E`:

```math
\mathcal A(U_E)=\{E\}.
```

Execute `E`:

```math
T_E(U_E)=V_{DE}.
```

At the target:

```math
\mathcal A(V_{DE})=\{D,E\}.
```

Thus `D` was invalid before `T_E` and valid afterwards:

```math
D\notin\mathcal A(U_E),
\qquad
D\in\mathcal A(T_E(U_E)).
```

The operation at `E` opened the operation at `D`.

### 5.2 Two valid continuations

At `V_DE`, execute `E` again:

```math
T_E(V_{DE})=U_E.
```

Alternatively execute `D`:

```math
T_D(V_{DE})=U_D.
```

The identity-bound graph is:

```text
U_E  <--E-->  V_DE  <--D-->  U_D
```

The unlabeled states `U_E` and `U_D` are equal because their `D` and `E`
columns are exchanged. Their identity-bound validity sets are not equal.

---

## 6. Exact meaning of the `15 / 9` distinction

Define the identity-bound relation set:

```math
R(X)=\{(j,i)\in J\times F:i\in S_j\}.
```

Every state has exactly fifteen such relations:

```math
|R(X)|=5\cdot3=15.
```

For a source `X` and target `Y`, define retained identity-bound relations:

```math
\rho(X,Y)=|R(X)\cap R(Y)|.
```

For the two continuations from `V_DE`:

```math
\rho(U_E,T_E(V_{DE}))=15,
```

because the `E` continuation returns exactly to `U_E`.

For the `D` continuation:

```math
\rho(U_E,T_D(V_{DE}))=9.
```

The nine retained relations are exactly the three relations of each unchanged
identity `A`, `B` and `C`. The six `D`/`E` relations are exchanged between those
identities.

Thus `15 / 9` is not a difference in the total number of relations. Both targets
still contain fifteen relations. It is a difference in how many relations remain
bound to the same second-sheet identities relative to `U_E`.

---

## 7. Three representation levels and two distinct information losses

The model now separates three levels:

```text
identity-bound incidence state M^id
        -> unlabeled column multiset [M]
        -> pairwise first-sheet projection C=M M^T
```

### 7.1 Loss from `M^id` to `[M]`

`U_E` and `U_D` satisfy:

```math
[U_E]=[U_D].
```

But:

```math
\mathcal A(U_E)=\{E\},
\qquad
\mathcal A(U_D)=\{D\}.
```

The unlabeled column multiset preserves the five triples but loses which
second-sheet identity carries which triple. It is insufficient for an
identity-bound validity claim.

### 7.2 Loss from `[M]` to `C`

The witness satisfies:

```math
C(U_E)=C(V_{DE})=C(U_D).
```

Yet:

```math
[U_E]\ne[V_{DE}],
```

and:

```math
|\mathcal A(U_E)|=1,
\qquad
|\mathcal A(V_{DE})|=2.
```

The pairwise first-sheet projection loses a higher-order column distinction and
therefore also loses operation-validity information.

The two losses are different:

| Projection | Information lost |
|---|---|
| `M^id -> [M]` | Which identified second-sheet element carries a relation bundle and therefore which identity-bound operation is valid. |
| `[M] -> C` | Which five higher-order triples realize the same first-sheet degree and pair-count matrix. |

---

## 8. Relation Validity Error

Let `P` be a representation or projection of complete states. Let $\Phi(X)$ be a
relation-validity conclusion, such as the exact operation-validity set
$\mathcal A(X)$.

If there exist complete states `X` and `Y` such that:

```math
P(X)=P(Y),
```

while:

```math
\Phi(X)\ne\Phi(Y),
```

then `P` is not sufficient for determining $\Phi$ on that domain.

A **Relation Validity Error (RVE)** occurs when a conclusion about relation or
operation validity is nevertheless drawn as though `P` were sufficient.

The witness supplies both levels:

```math
[U_E]=[U_D]
\quad\text{but}\quad
\mathcal A(U_E)\ne\mathcal A(U_D),
```

and:

```math
C(U_E)=C(V_{DE})
\quad\text{but}\quad
\mathcal A(U_E)\ne\mathcal A(V_{DE}).
```

RVE is therefore not a numerical error inside `C`. The matrix is calculated
correctly. The error is promoting a projection beyond the validity boundary of
the claim it is used to support.

---

## 9. Exhaustive 42,504-state result

The companion enumerates every member of $\Omega$ and computes its pairwise
projection, validity multiplicity and operation target.

### 9.1 Pairwise-projection fibers

| Property | Exact count |
|---|---:|
| Unlabeled states | 42,504 |
| Distinct `C=M M^T` values | 42,204 |
| Fibers containing one state | 41,904 |
| Fibers containing two states | 300 |
| Fibers containing more than two states | 0 |

Every non-injective fiber therefore contains exactly two unlabeled states.

### 9.2 Operation-capable states

| Number of valid second-sheet identities | Unlabeled states |
|---:|---:|
| 1 | 1,380 |
| 2 | 300 |
| 3 | 20 |
| Total operation-capable states | 1,700 |

The remaining:

```math
42\,504-1\,700=40\,804
```

states admit no operation of this type.

Among the 1,700 operation-capable states:

- 1,100 map to themselves in the unlabeled quotient;
- 600 belong to 300 nontrivial two-state operation pairs.

A self-map in the unlabeled quotient does not by itself mean that every
identity-bound relation is unchanged. It means only that the unordered five-column
multiset is the same after the operation.

### 9.3 Exact equivalence between ambiguity and the operation

The exhaustive result is:

```math
\boxed{
\text{the 300 non-injective }C\text{-fibers}
=
\text{the 300 nontrivial complement-operation pairs}
}
```

Thus, in this complete finite universe, every ambiguity of the pairwise
projection is realized by this operation, and every nontrivial operation pair
lies in one pairwise-projection fiber.

This equality is an exhaustive computational result for the declared 42,504-state
model. It is not asserted as a theorem for arbitrary incidence systems.

### 9.4 Two classes under first-sheet relabeling

Under the action of all `6!` relabelings of the first-sheet elements, the 300
nontrivial pairs form exactly two classes:

| Validity multiplicities across the pair | Pair count | Representative |
|---|---:|---|
| `1 <-> 1` | 180 | `{123,124,135,256,346}` `<->` `{123,125,134,246,356}` |
| `1 <-> 2` | 120 | `{123,124,135,236,456}` `<->` `{123,123,145,246,356}` |

The `U_E / V_DE` witness belongs to the `1 <-> 2` class. It is therefore a
representative of one complete finite isomorphism class, not an isolated
accident.

---

## 10. Local operational direction

Define a state-relative opening relation:

```math
p\prec_X q
```

when:

```math
p\in\mathcal A(X),
\qquad
q\notin\mathcal A(X),
\qquad
q\in\mathcal A(T_p(X)).
```

This means that operation `p` is currently valid and makes operation `q` valid.

For the witness:

```math
E\prec_{U_E}D.
```

The composition:

```math
T_D\circ T_E
```

is defined at `U_E`, while:

```math
T_E\circ T_D
```

is not defined there because `D` is not initially valid.

This is an internal operational order. It is not imposed by naming one state
“before” and another “after”. It follows from which operation compositions are
defined at the source state.

The result identifies a first mathematical location for direction in this model:

```text
change in the validity of possible next operations.
```

---

## 11. Why this is not yet a global irreversible direction

Every valid operation is an involution:

```math
T_j^2=\mathrm{id}.
```

Every operation edge can therefore be traversed in both directions.

Moreover, from the opposite endpoint:

```math
D\prec_{U_D}E.
```

The local opening order reverses with the identity-bound state.

The finite result is therefore:

```text
local state-dependent path-opening direction: established

global irreversible direction: not established

physical extraparadoxon direction: not established
```

This is an evidence boundary, not a failed result. The model establishes the
minimal mechanism by which one relation change opens a previously unavailable
operation. Its present operation rule remains reversible.

---

## 12. No hidden historical memory is required

`U_E` and `U_D` are not the same complete identity-bound state:

```math
M^{\mathrm{id}}(U_E)\ne M^{\mathrm{id}}(U_D).
```

Their difference is present in the current relations, not stored only as an
invisible memory of the path.

The two paths:

```text
U_E --E--> V_DE
```

and:

```text
U_D --D--> V_DE
```

converge to the same complete identity-bound state `V_DE`. At that point they
have the same present validity set and the same possible next operations.

The Transition Meter may preserve the two transition histories as separate
records. It must not convert historical participation into a permanent hidden
future privilege once the complete current state no longer distinguishes the
paths.

The appropriate separation is:

```text
state:
what relations hold now

transition:
which identity-bound relations changed and which operations opened or closed

path record:
which evidenced transition sequence led here
```

Different transition records do not automatically require different current
state variables.

---

## 13. Minimal Transition Meter record obligations exposed by the witness

A later machine-readable carrier for this result would need to preserve at least:

```text
source identity-bound state reference
source unlabeled projection
source pairwise projection
executed operation identity
operation-validity evidence
source validity set
target identity-bound state reference
target validity set
opened operation identities
closed operation identities
identity-bound relation additions and removals
retained identity-bound relation count
projection-preservation result
transition-path predecessor binding
verification status
unresolved physical correspondence
```

This note does not add a schema or canonical status axis. The list records the
minimum distinctions required by this finite witness.

A carrier that stores only `C`, only `[M]`, or only the target state cannot
reconstruct all of these obligations.

---

## 14. Established and unestablished claims

### Established within the finite model

- The universe contains exactly 42,504 unlabeled states.
- The validity formula agrees with direct removal checking for every state.
- Every valid operation is involutive.
- Every valid operation preserves `C=M M^T`.
- `T_E` opens the previously invalid `D` operation at `U_E`.
- The `15 / 9` distinction is an identity-bound relation-retention distinction.
- `[M]` is insufficient for exact identity-bound validity.
- `C` is insufficient for the higher-order state and operation-validity set.
- The 300 non-injective `C` fibers are exactly the 300 nontrivial operation pairs.
- The nontrivial pairs form two classes under first-sheet relabeling.
- A local state-relative operational order exists.

### Not established

- A physical realization of the five-column model.
- A universal relation theory for arbitrary systems.
- Causal necessity or causal sufficiency.
- A global irreversible arrow.
- The physical extraparadoxon direction.
- A physical expansion, contraction or spacetime claim.
- A new canonical Transition Meter status axis.
- Gate activation, policy change or release authority.

---

## 15. Reproduction

From the companion directory:

```bash
python operational_validity_probe.py --output results.json
python test_operational_validity_probe.py
```

The probe uses only the Python standard library. It has no network access,
randomness, current time, external data or model call.

The prepared companion execution used CPython 3.13.5 on Linux x86_64 and
completed:

```text
42,504-state exhaustive enumeration: PASS
15 regression/exhaustive test methods: PASS
```

The generated `results.json` contains no authority-bearing result.

---

## 16. Incorporation point and next research question

This note extends the open foundational question in
[#2858 — Non-Injectivity of the Output Projection over Evidence-Bound Paths](https://github.com/HKati/pulse-release-gates-0.1/issues/2858).

The issue establishes that equal output projections do not imply equal
complete evidence-bound paths. The present finite witness adds:

```text
same pairwise projection
+
different higher-order relation state
+
different identity-bound operation-validity set
+
one operation opening another
```

The next research question is not how to attach permanent memory to the final
state. It is:

> Which currently existing relation or internally derived boundary condition
> can make one path opening non-involutive without inserting the desired
> direction as an external label?

Until such a condition is found and separately validated, the correct bounded
conclusion is:

> **The finite model establishes local, identity-bound path-opening direction.
> It does not yet establish a global irreversible or physical direction.**
