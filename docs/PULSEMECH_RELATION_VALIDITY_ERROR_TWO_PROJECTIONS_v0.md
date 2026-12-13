# Relation Validity Error — what two pairwise measurements can determine

*PULSEmech supporting research note, v0. First formulation of RVE on 5 December 2026. Synthesis on 6 December 2026. Origin in PULSEmech human–AI research on the extraparadoxon.*

The Transition Meter witness established that a named operation can open a second operation while every first-sheet pairwise measurement stays constant. This note asks which measurements suffice to predict that opening. It compares the pairwise measurements on the two sheets of the same finite model. The result extends the question of what survives projection over evidence-bound paths. [Prior operational-validity witness](PULSEMECH_TRANSITION_METER_OPERATIONAL_VALIDITY_WITNESS_v0.md) · [Research issue #2858](https://github.com/HKati/pulse-release-gates-0.1/issues/2858)

## The proposed methodological error

**Viszonyérvényességi hiba — Relation Validity Error (RVE).** A relation validity error occurs when the description, measurement, investigation or explanation of a phenomenon relies on selecting, applying or omitting a relation whose conditions of validity for that phenomenon are unmet or have yet to be established.

**Original Hungarian definition**

> A viszonyérvényességi hiba olyan metodológiai hiba, amely akkor keletkezik, amikor egy jelenség leírása, mérése, vizsgálata vagy magyarázata olyan viszony alkalmazására, kiválasztására vagy elhagyására épül, amelynek érvényességi feltételei az adott jelenségre vonatkozóan nem teljesülnek vagy nincsenek igazolva.

**Central thesis**

> A számítás pontossága elfedheti a viszony hibáját.
>
> The precision of a calculation can conceal an error in the relation on which it rests.

A relation with unestablished applicability can serve as a research hypothesis. The methodological error arises when a conclusion takes that applicability as established. A counterexample establishes that a claimed condition fails on the specified domain. The original proposal also covers extending a relation beyond its established domain, omitting relevant relations, treating a partial system of relations as complete, assigning an unsupported meaning to a result and inferring identity of phenomena from identity of representations. These categories may overlap. Their completeness, scientific novelty and relation to established accounts of measurement validity remain open.

## A test for one form of RVE

Specify a domain of states $X$, a representation $R$, and a target question with a definite answer $q(x)$ at every state in that domain. The representation suffices to decide the question exactly when

```math
\forall x,y\in X,\qquad R(x)=R(y)\implies q(x)=q(y).
```

Group states by the observed value of $R$. A group with two different answers provides a witness of insufficiency. If every observed group has one answer, the group value determines the answer throughout the tested domain. Any deterministic calculation on the same input, including a nonlinear one, gives identical output for two states with identical input. This criterion tests representation sufficiency for the specified question. Assessing the choice of domain and the physical meaning of the quantities requires separate evidence. [Related note on relation-preserving discrimination](PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md)

## Two measurements on the same state

The six rows of the binary incidence matrix $M$ identify first-sheet elements. Its five columns identify second-sheet elements `A` through `E`. Each column contains exactly three distinct row identities. The operation $T_h$ is valid when removing column $h$ leaves each row covered twice. It keeps $h$ and replaces each of the other four triples by its complement in the six-row universe.

- The first-sheet matrix $C=MM^{\mathsf T}$ counts columns shared by each pair of rows. Its diagonal retains the individual row degrees.
- The second-sheet matrix $G=M^{\mathsf T}M$ counts rows shared by each pair of **named columns**. Its diagonal entries are all three.

The audit covers 42,504 column multisets and all $20^5=3{,}200{,}000$ assignments to the five names. Of these labeled states, 167,600 admit at least one operation. They give 186,000 valid state–operation pairs.

| Question | Ambiguous / observed first-sheet matrices $C$ | Ambiguous / observed second-sheet matrices $G$ |
| --- | ---: | ---: |
| Is any operation valid? | 0 / 42,204 | 0 / 3,008 |
| How many named operations are valid? | 120 / 42,204 | 0 / 3,008 |
| Is `D` valid now? | 1,400 / 42,204 | 0 / 3,008 |
| Given that `E` is valid now, is `D` valid immediately after `E`? | 320 / 1,400 | 0 / 74 |

The units in the table are distinct matrix values. An ambiguous value occurs in states that give different answers to that row's question. The final row is conditional on the 37,200 labeled states where `E` is valid. Of those, 1,860 admit `D` immediately after `E`. An application using this conditional result must establish the initial validity of `E`.

## A witness with the same currently available operations

Start with the prior witness and exchange the contents of the named `C` and `D` columns. In this table the header `C column` denotes a column name, while the first-sheet matrix is $C=MM^{\mathsf T}$.

| State | A | B | C column | D | E | Shared rows of D and E | Valid before E | Valid after E |
| --- | --- | --- | --- | --- | --- | ---: | --- | --- |
| Original | 124 | 135 | 236 | 456 | 123 | 0 | E | D, E |
| After exchanging C and D contents | 124 | 135 | 456 | 236 | 123 | 2 | E | C, E |

The exchange preserves the unlabeled column multiset, the complete first-sheet matrix and the currently valid set `{E}`. After executing `E`, the selected triple `123` remains fixed. In the first state `D` changes from `456` to `123`. In the second it changes from `236` to `145`. At the target, removing `E` leaves every row covered twice. Removing `D` instead gives the same row counts exactly when the target columns `D` and `E` coincide. Before the step, this requires that `D` and `E` be complementary triples. On the domain of valid `E` steps this is equivalent to **$G_{DE}=0$**.

## Why the second-sheet measurement suffices for every finite named sequence

For a candidate operation $h$, let $r_i$ count how often row $i$ occurs in the four columns left after omitting $h$. Those columns have twelve incidences in total. Let $S_h$ sum the six pairwise overlaps among them. Counting pairs containing a given row yields

```math
S_h=\sum_{\substack{k<\ell\\k,\ell\ne h}}G_{k\ell}
   =\sum_{i=1}^{6}\binom{r_i}{2}
   =6+\frac12\sum_{i=1}^{6}(r_i-2)^2.
```

Thus $S_h=6$ exactly when every $r_i=2$, which decides validity directly from $G$. After a valid $h$, each off-diagonal entry incident to $h$ changes to $3-G_{hk}$. Every other entry retains its value. Indeed, complementing two triples preserves their overlap because the universe has six elements and each triple has size three. Complementing one triple changes the number of shared rows to three minus the original overlap.

These rules determine the first step's validity and the successor matrix. Applying them inductively decides the executability of every finite sequence of named operations. Executing $h$ leaves the six entries in its own validity test intact, so the return step remains valid. Applying it restores the original columns.

## Evidence and scope

The executable probe enumerates all column multisets, accounts for their exact label multiplicities and checks the second-sheet update against every valid named step. Column permutations act on $G$ by permuting its two indices together. This recovers all observed named second-sheet matrices, including those of inactive states. [Probe](../examples/rve_two_projections_v0/rve_two_projections.py) · [Tests](../examples/rve_two_projections_v0/test_rve_two_projections.py) · [Reference results](../examples/rve_two_projections_v0/results.json)

Run from the repository root with Python 3.10 or later.

```bash
python examples/rve_two_projections_v0/rve_two_projections.py
python -m unittest discover -s examples/rve_two_projections_v0 -p "test_rve_two_projections.py"
```

The first command prints the reference report to standard output. Each row of the audit pairs a claim with the domain on which it was tested. The proof for arbitrary finite sequences concerns the declared operation family with fixed column names. Reconstruction of individual first-sheet relations, physical correspondence, a global irreversible direction and the physical extraparadoxon direction are separate questions. RVE remains a proposed research concept. This example has diagnostic scope and `authority_effect = none`.

## Research continuation

The [relations-and-time checkpoint](PULSEMECH_EXTRAPARADOX_RELATIONS_AND_TIME_RESEARCH_STATUS_v0.md)
continues this operation rule. Specified endpoint relations, or the sufficient
named-score observations, imply a necessary internal C operation in every
admissible connecting history. Equal first-sheet measurements and equal
available-operation sets alone do not establish that conclusion. The note
includes a ten-state counterexample and reproducible checks. Physical-time
correspondence remains open; `authority_effect = none`.
