# Extraparadoxon: Relations, Admissible Operations and Time as Consequence

## Research Summary for the Study of Time as Consequence

**Date:** 13 December 2026  
**Repository version:** v0  
**Research framework:** the two-sheet test model of the EPLabsAI human–AI workshop.

**Status:** non-normative research checkpoint, with derivations limited to the specified finite model.

```text
document_role: supporting_research_checkpoint
language: en
model_scope: named_two_sheet_finite_relation_model
physical_time_correspondence: open
authority_effect: none
```

**Scope.** This checkpoint preserves the declared two-sheet model, a necessary intervening-operation result for specified named endpoints, a sufficient certificate using named score observations, and a ten-state counterexample. Complete executable checks and deterministic results are included in the appendices. The result constrains every finite admissible connecting history without selecting a unique history. Correspondence with physical time and the extraparadoxon remains open.

In the six-state test model, we identified a relational change that requires an internal C operation in every admissible connecting operation sequence. C is admissible at neither endpoint. The complete sequence and its length may nevertheless remain undetermined. The result establishes a necessary intervening operation that can be reconstructed from the operational consequence.

The central research question is: **what operational relation can be inferred from the consequences of the connections, and how might this relate to an interpretation of time as consequence?** This document summarizes the statements established in the finite model. Correspondence with the physical extraparadoxon and physical time remains a research question.


| Reading purpose | Sections |
|---|---|
| Model, admissibility and local operation order | 1–4 |
| Necessary internal operation and sufficient observations | 5 |
| Counterexample, time boundary and Workshop applicability | 6–7 |
| Verification and continuation | 8–10 |
| Complete programs, results and content hashes | Appendices A–E |

## 1. Conceptual Starting Point and Scope

**Meaning of operational dimension opening.** In the [Workshop theorem][workshop], this term denotes a change in what a specified system can execute or distinguish, caused by activation of an identified operational relation. The claim requires a previously unavailable operational path or distinction, and restoration of its absence when the responsible unit is disabled and the same mechanism is replayed under the declared comparison conditions. This is a relation-based operational definition. It does not assert an additional spatial axis, growth of classical vector-space dimension, or a spatial opening into another visible region.

**Meaning of plane and direction in extraparadoxon research.** Here, “plane” denotes the entire framework of a given description. The “dimension” being sought concerns a relation that cannot be distinguished within that framework. Introducing additional conventional coordinates does not, by itself, establish a departure from that framework. This research terminology is recorded in [terminology issue #3097](https://github.com/HKati/pulse-release-gates-0.1/issues/3097). The sought direction is investigated through the relation and its consequences; a geometrically drawable opening or passage is not an observational requirement. An inference from consequences must still identify the observations, operational rule and conditions that justify it, as in Section 5.4.

**The two sheets are labelled sets.** Their connections are represented by the incidence matrix M. The model assigns no spatial geometry, distance or orientation to the sheets. Their number and the shape of the matrix therefore do not define the operational dimension discussed here. The Workshop criterion supplies a specific operational comparison; identifying its relation to the extraparadoxon remains a separate research task. Section 7.1 records which parts of that comparison the present result does and does not establish.

The two-sheet model makes it possible to calculate which relational and operational differences can persist while a selected measurement remains unchanged. We assess the adequacy of a representation against the specific research question. A description can suffice for the specified exchange rule without representing the physical phenomenon in its entirety.

A **Relation Validity Error (RVE)** can arise when a relation is applied beyond its established domain of validity, or when complete identity is inferred from a partial description. The [RVE note on two projections](https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md) uses the following condition for the model: a representation R determines a question q if equal representations always yield equal answers within the domain under examination.

$$
R(x)=R(y)\ \Longrightarrow\ q(x)=q(y).
$$

In this line of research, time is studied as a consequence to be derived from operation. We do not identify it in advance with an operation count, a phase variable or an irreversible arrow.

## 2. The Fixed Two-Sheet Model

The elements of the first sheet form the set F. The second sheet contains five identified elements: A, B, C, D and E. Each element of the second sheet has three partners on the first sheet.

$$
F=\{1,2,3,4,5,6\},\qquad M\in\{0,1\}^{6\times5}.
$$

The columns of M specify the partner sets. H is the complete pairwise readout of the first sheet, while G is the pairwise readout of the second sheet with its identifiers fixed:

$$
H=MM^{\mathsf T},\qquad G=M^{\mathsf T}M.
$$

The notation H avoids confusion with the operation label C. The identifiers of the second sheet remain fixed throughout, so exchanging D and E can produce a different state.

### The Operation and Its Admissibility

The operation $T_h$ leaves column h unchanged and replaces each of the other four partner sets by its complement in F. It is admissible when the four changing columns cover every first-sheet element exactly twice. The rule is specified in the [operational validity witness model](https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_TRANSITION_METER_OPERATIONAL_VALIDITY_WITNESS_v0.md).

If $r_i$ is the sum of row i over the four columns remaining after h is omitted, then:

$$
S_h=\sum_{\substack{j<k\\j,k\ne h}}G_{jk}
=6+\frac12\sum_{i=1}^{6}(r_i-2)^2.
$$

Consequently, $T_h$ is admissible exactly when $S_h=6$. For every admissible operation:

$$
H'=H,\qquad S'_h=6,\qquad S'_j=15-S_j\quad(j\ne h).
$$

Reversal is part of the original rule: $T_h$ remains admissible, and applying it twice in succession restores M. We did not exclude this possibility during the investigation. The rule specifies what can be executed; it does not select which admissible possibility is realized.

## 3. How the Results Relate

### Unchanged Measurement and Changing Operation

The first-sheet measurement H remains unchanged under every admissible operation, while individual connections and the admissible next operations can change. **Equality of measurement results does not imply equality of operational behavior.**

The second-sheet matrix G, with its identifiers fixed, suffices to calculate the executability of every finite sequence of named operations under the specified rule. In fact, the named score vector $S=(S_A,S_B,S_C,S_D,S_E)$ is already sufficient for this question: $S_h=6$ determines whether h is admissible, and the score update determines the next vector, so the procedure can be repeated for every step of any finite word. This sufficiency concerns executability under the stated rule. It does not assert reconstruction of the full named matrix M or a complete description of a physical phenomenon.

### Possibilities That Become Available

Let P(M) denote the currently admissible operations, and Q(M) the elements whose value is 9:

$$
P(M)=\{j:S_j=6\},\qquad Q(M)=\{j:S_j=9\}.
$$

After an admissible operation h:

$$
\boxed{P(T_hM)=Q(M)\cup\{h\}},\qquad
Q(T_hM)=P(M)\setminus\{h\}.
$$

Every element of the preceding Q becomes available, regardless of which admissible h is realized. The executed h remains admissible, while the other previously admissible elements temporarily become unavailable. This availability establishes a condition; it does not prescribe the occurrence of the next event.

### Undetermined Points and a Determined Relation

[Sections 4.2–4.4 of the M1–M3 definition contract](https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_PARADOX_M1_M3_DEFINITION_CONTRACT_v0_2.md) distinguish individual possibility sets from the pairing between them. The identity relation and the exchange relation can differ even when the possibility sets are the same.

In the two-sheet example, the particular partner assignments of D and E can each remain undetermined, while the change in their relation can be determined from the original rule and a verified operation. However, a relation obtained from a known rule and a known execution cannot serve as independent evidence of that same execution.

### Partial Return and Complete Return

In the six-state structure, without immediate reversal, the set of admissible operations can first return after three steps, while the complete identified connection system first returns after six. The connections of D and E carry this difference. The original rule also permits immediate reversal, which allows a complete return in just two steps. The three-versus-six distinction is therefore a property of paths without immediate reversal.

## 4. Order Derived from Operational Conditions

For two distinct operations h and k, execution in the order h followed by k satisfies exactly:

$$
T_k\circ T_h\text{ is admissible from }M
\quad\Longleftrightarrow\quad S_h(M)=6,\ S_k(M)=9.
$$

**Proof.** The first operation requires $S_h=6$. After it, the value for the second operation is $15-S_k$, which equals 6 exactly when its initial value is $S_k=9$.

From the same initial state, the order k followed by h is inadmissible because k is initially unavailable. Meanwhile, the algebraic formulas for column complementation commute. Accounting for the admissibility conditions therefore preserves an ordering difference that the combined algebraic endpoint can conceal.

If exactly two distinct operations occurred, the differences between the initial and final sets of admissible operations identify their order:

$$
P_0\setminus P_2=\{h\},\qquad P_2\setminus P_0=\{k\}.
$$

This identification depends on the condition that exactly two distinct operations occurred. It does not extend by itself to a connecting sequence of unknown length.

For three distinct operations, if h and l are initially admissible and k has value 9, both the order h, k, l and the order l, k, h are admissible and produce the same final state. In these three-operation realizations, k necessarily occupies the middle position, although the full order is not unique.

## 5. An Intervening Operation Required by the Consequence in the Six-State Structure

### 5.1. The Endpoint Relation

Consider the following two states with fixed identifiers. The notation 123 abbreviates the partner set {1, 2, 3}.

| Element | Initial partners | Final partners | Initial and final S |
|:---|:---|:---|:---|
| A | 123 | 123 | 6 → 6 |
| B | 123 | 123 | 6 → 6 |
| C | 456 | 456 | 9 → 9 |
| D | 124 | 356 | 7 → 8 |
| E | 356 | 124 | 8 → 7 |

The connections of A, B and C return to their initial values; the connections of D and E are exchanged. The set of admissible operations is {A, B} at both endpoints, and H is unchanged. The operations labeled D and E are never admissible within this component.

**Theorem.** In every finite admissible operation sequence connecting these two complete endpoints, each of A, B and C occurs an odd number of times. C can be neither the first nor the last operation. Consequently, every such sequence contains an internal occurrence of C.

### 5.2. Proof for Operation Sequences of Arbitrary Length

Let n be the number of operations in the sequence, and let $c_j$ be the number of occurrences of operation j. These are auxiliary quantities in the proof; no counter or memory is added to the system.

Every operation complements column j except operation j itself. Column j therefore undergoes $n-c_j$ complementations. If $\delta_j$ is 0 for a restored column and 1 for a complemented column, then:

$$
\delta_j\equiv n-c_j\pmod2.
$$

D and E can never be executed, so $c_D=c_E=0$. Since those two columns have changed to their complements, n is odd. A, B and C have been restored, so $n-c_A$, $n-c_B$ and $n-c_C$ are even. It follows that:

$$
\boxed{c_A\equiv c_B\equiv c_C\equiv1\pmod2.}
$$

An occurrence of C is therefore necessary. It cannot be first because initially $S_C=9$. It cannot be last either: the label of the last executed operation remains admissible in the final state, whereas here the final value is also $S_C=9$.

The conclusion holds for every finite admissible connecting path, including repetitions and reversals. The investigation was not restricted to a selected three-step path.

### 5.3. What Can Be Stated About the Order of Intervention?

With exactly three operations, the two admissible connecting sequences are:

$$
A,C,B\qquad\text{and}\qquad B,C,A.
$$

For arbitrary lengths, every connecting operation sequence contains a subsequence in the order A … C … B or B … C … A. These occurrences need not be adjacent, and the statement concerns particular occurrences of operations. Removing closed detours from any connecting walk on the six-state cycle leaves one of the two three-edge simple paths. Its edges also occur in their original order within the full walk. This is an extraction used in the proof, not a prohibition on actual detours.

For example, the path A, C, C, C, B reaches the same final state. It contains no contiguous A, C, B triple, but it does contain a subsequence in that order.

**A necessary intervening relation therefore remains determined even while the complete path is undetermined.**

### 5.4. Sufficient Observation Conditions

The verified complete endpoint pair in Section 5.1 is sufficient to infer the necessary internal C operation, provided that admissible operations under the original rule produced the change. The same conclusion can also be certified by the following score vectors, with their entries attached to the fixed labels A, B, C, D and E:

$$
S_0=(6,6,9,7,8),\qquad S_1=(6,6,9,8,7).
$$

These are sufficient observation conditions. Neither is asserted to be a minimal or necessary set of direct observations.

To see why the score vectors suffice, first note that whenever the scores of D and E belong to $\{7,8\}$, neither of their operations is admissible. Any operation that can execute therefore updates both scores by $S'_j=15-S_j$, keeping them in $\{7,8\}$. Starting from their initial values, induction shows that D and E can never operate. Every executed operation consequently changes $S_D$ from 7 to 8 or from 8 to 7. The observed change $7\to8$ implies an odd operation count n.

For each $j\in\{A,B,C\}$, its own operation leaves its score unchanged, while every other operation exchanges 6 and 9. Returning each of these three scores to its initial value therefore requires $n-c_j$ to be even, where $c_j$ is the number of occurrences of operation j. Since n is odd,

$$
c_A\equiv c_B\equiv c_C\equiv1\pmod2.
$$

C must therefore occur. It cannot be first because its initial score is 9. It cannot be last because the label just executed remains admissible, whereas the final score of C is 9. As in Section 5.2, n and the occurrence counts are auxiliary quantities in the proof; they add no clock or memory to the model. This argument uses the labelled scores and the stated update rule, without requiring reconstruction of the complete partner assignments.

Unchanged H and the same admissible set $\{A,B\}$ alone are insufficient. The reversal sequences A, A and B, B restore the complete initial state and have those same two readouts without any C operation.

The labels must remain fixed when interpreting these observations. If exchanging the identifiers D and E is treated as preserving the state, the two full endpoints in Section 5.1 become identical, and the empty operation sequence would also qualify.

The inference about actual occurrence remains conditional: if the verified change was produced by admissible operations under the original rule, an intervening C is necessary. Two static configurations or score readouts alone do not establish that a connecting operation sequence actually occurred.

## 6. The Ten-State Counterexample

From the following initial state, operation A leads to the specified final state:

$$
M=(123,123,123,456,456),
$$

$$
N=T_A(M)=(123,456,456,123,123).
$$

The operation sequence C, E, B, D reaches the same complete state N. The sets of admissible operations, from the initial state through the results of the four operations, are:

$$
\{A,B,C\}\ \to\ \{C,D,E\}\ \to\ \{A,B,E\}\ \to\ \{B,C,D\}\ \to\ \{A,D,E\}.
$$

The label sets of the single operation A and the path C, E, B, D are disjoint. For this endpoint pair, there is therefore no particular operation label that occurs in every admissible connecting history. This does not imply the loss of all historical information; the necessity of a particular operational contribution does not hold as it does in the preceding six-state example.

## 7. What Is Currently Known About Time as Consequence?

In both structures, operation changes the conditions for subsequent executability. In the six-state example, a relational consequence additionally requires a particular internal intervening operation. This is a relation of consequence derived from operation; it does not yet provide a duration or a law selecting the realized operation.

Ordered operation composition is already part of the model. The theorem derives a necessary internal ordering constraint shared by all connecting histories with the stated observations. It does not derive order itself from an order-free foundation. The result therefore provides a specific relational constraint for the study of time as consequence, while the origin of physical time remains outside the proved claim.

In the earlier phase analysis, a readout formed from the existing $S_D$ value in the six-state component alternates under every admissible operation:

$$
\phi(M)=S_D(M)-7,\qquad \phi(T_hM)=1-\phi(M).
$$

In the ten-state component, the admissible five-cycle A, D, B, E, C restores the complete state. Consequently, that component cannot support a two-valued state readout that flips under every operation. This limit concerns the chosen phase readout; it does not exclude relational consequences in general or the consequence being investigated as time.

| Established in the model | Still to be derived or related |
|:---|:---|
| Operation changes subsequent possibilities. | What selects the operation that is actually realized? |
| The conditions determine the order of certain compositions. | Can the chosen operation rule itself be derived? |
| Certain consequences imply a necessary intervening operation. | How can this be related to the consequence being investigated as time? |
| The complete path and operation count can still remain undetermined. | What would provide duration or a comparable measure of time? |
| The inference available depends on the structure and the readout. | Which measurable physical relation would identify the extraparadoxon? |

Reversibility and the existence of cycles are properties of the specified rule. We do not infer from them that the extraparadoxon, as defined in this research, is excluded. Likewise, we do not identify the mere existence of internal order or phase with the physical extraparadoxon.

**Related research.** [Time as Consequence v0.1](time_as_consequence_v0_1.md) and its [one-page summary](time_as_consequence_one_pager_v0_1.md) study operational time as an ordering reconstructed from stable, identifiable and comparable records. The present note derives a necessary intervening operation from identified endpoint relations, or the sufficient named score observations in Section 5.4, under the fixed rule. The auxiliary quantities $n$ and $c_j$ in the proof do not constitute an added clock or event record. The physical correspondence between the two research approaches remains open.

### 7.1. Application of the Workshop Operational Framework

The six-state result proves that every admissible finite path between one specified pair of named endpoint states contains an internal C operation. It identifies a necessary contribution while leaving the complete path unresolved. The connection to the newer Workshop mathematics must preserve this claim boundary.

**Status under the operational definition.** Operational dimension opening has not yet been established for the present two-sheet result under Section 5.4 of the Workshop theorem. The necessary intervening-operation result is established within the unchanged finite model. Comparing old, new and ablated machines through one fixed response boundary, and reproducing restoration of the claimed capability relation, remain open applicability obligations. These are obligations concerning relational operation and its consequences. No spatial axis, geometric aperture or directly visible passage is required by this definition.

The following table applies the [Workshop requirements][workshop] in §§3–5 to the current result.

| Required structure or witness | What the two-sheet result supplies |
|:---|:---|
| Fixed system boundary and typed states/inputs | A finite incidence-state domain, identified first-sheet elements and second-sheet columns, and named candidate operations. These labels carry no established physical interpretation. |
| Fixed evaluator and transition semantics | The original validity-conditioned complement rule, including its return steps. It decides executability; it does not select an actual event. |
| Old/new machines and meaning-preserving state/input embeddings | Not specified. Two endpoint states of one fixed transition system do not by themselves supply this machine comparison. |
| Common complete-response codomain, or one fixed response projection | H, G, S and P are defined readouts. A shared semantic-state/output/consequence response and any single comparison projection have not been declared for old/new/ablated machines. |
| Identified operational unit and activation | Existing relations change which operations are executable. No typed unit and its activation have been bound to the required machine comparison. |
| Reachability or discrimination witness | Necessary C participation for the named endpoint pair is proved. The required before/after/ablation definedness or equality relations are not supplied. |
| Same-ambient ablation and evaluator replay | Not defined or performed. Carrier-removal admissibility would require its own neutrality contract. Deleting C transitions alone would not satisfy the remaining obligations. |
| Restoration of the claimed capability relation and reproduction | The original-model proof is reproducible. Restoration under an admissible ablation remains unproved. No physical correspondence follows from either status. |

Switching from H to G or to the full incidence matrix changes what an observer retains. Such a change can expose an existing distinction; it is not, by itself, the Workshop discrimination-opening comparison. Workshop §5.3 requires the same response projection across all compared machines. Hiding or revealing information by changing that projection cannot supply the missing witness.

#### Claim-Specific Sufficiency and Justified Pairing

The [RVE criterion][rve] asks whether a representation preserves the answer to a specified question on a declared domain:

$$
R(x)=R(y)\;\Longrightarrow\;q(x)=q(y).
$$

For the present historical question, the objects can be admissible finite paths, the representation their named endpoint pair, and the answer whether an internal C occurs. That answer is uniformly positive on the proved endpoint fibre; the complete path need not be unique. This is a question-specific result, not a reconstruction of every transition. Likewise, G determines whether a supplied operation word is executable; it does not identify which executable word occurred.

Section 5.4 provides a certificate using the named endpoint scores alone. That proof preserves the answer on the stated observation class without reconstructing the full incidence matrices. It is not a claim that endpoint observations determine every historical question across the entire model.

The [M1–M3 contract][m1m3], §§4.2–4.4, separately preserves joint possibilities and justified pairings between variants. Equal individual possibility sets do not establish equal joint structure; equal possibility spaces do not establish equal pairings. In this example, a swap of D/E assignments is a cross-state correspondence. It must not be confused with their within-state overlap, which remains zero. A pairing inferred from an assumed execution cannot independently establish that same execution. Physical occurrence additionally requires evidence binding the observations to a transition governed by the stated rule.

[workshop]: https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_WORKSHOP_DECIMAL_ACCUMULATION_AND_DIMENSION_OPENING_THEOREM_EN_v0.md
[rve]: https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md
[m1m3]: https://github.com/HKati/pulse-release-gates-0.1/blob/e70876faf45a91f914dfa65b3b4df60e499deba3/docs/PULSEMECH_PARADOX_M1_M3_DEFINITION_CONTRACT_v0_2.md

## 8. Verification Basis and Evidence Status

An independent reproduction on 13 December 2026 enumerated the complete declared domain and rechecked the two finite components. It agrees with the earlier full-domain counts cited by the RVE note. The present reproduction is identified by the complete programs, deterministic result records and SHA-256 bindings in Appendices A–E; a workbook date alone is not the evidence reference.

| Verification | Quantity or result | Preserved evidence |
|:---|---:|:---|
| Triple lists with column order disregarded | 42,504 | Appendices B–C |
| States with five fixed column identifiers | 3,200,000 | Appendices B–C |
| States admitting at least one operation | 167,600 | Appendices B–C |
| Admissible directed state–operation pairs | 186,000 | Appendices B–C |
| Two-operation sequences, including immediate reversal | 223,200 | Appendices B–C |
| Two-operation sequences with distinct labels | 37,200 | Appendices B–C |
| Distinct first-sheet pairwise projections | 42,204 | Appendices B–C |
| Projection fibres containing one / two unordered states | 41,904 / 300 | Appendices B–C |
| Six-state components with the stated three/six nonbacktracking return | 1,800 components; 10,800 states | Appendices B–C |
| Simple undirected cycles of length five / six in the examined ten-state component | 12 / 10 | Appendices B–C |
| Specified six-state component | 6 states; 12 directed transitions; 12 two-distinct-label sequences | Appendices D–E |
| Specified ten-state component | 10 states; 30 directed transitions; 60 two-distinct-label sequences | Appendices D–E |
| Named-endpoint internal-C and subsequence claims | Every finite admissible connecting sequence | Sections 5.2–5.3; Appendices D–E |
| Named-score sufficient certificate | Every finite history obeying the rule with the stated score endpoints | Section 5.4; Appendices D–E |

The exhaustive program checks the score identity on every state, and the score update, first-sheet invariance and involution on every admissible directed transition. It verifies the first nonbacktracking P and full-state returns from every state in the 1,800 six-state components. The companion program independently uses direct row-coverage admissibility, complete component exploration and finite product reachability. Product reachability covers arbitrary finite histories; it is not a search truncated at a selected path length.

The four-column reciprocity check covers all 160,000 ordered four-column configurations. Exactly 1,860 satisfy the original degree condition. On all of those admissible configurations, the two selected pairwise row sums add to two and exchange under complementation. This statement is conditional on admissibility.

Immediate reversals remain admissible in both programs. Operation counts, parity and the auxiliary product automata are proof devices, not added physical state variables. Each portable program was executed twice and produced byte-identical result JSON. The recorded preparation environment was CPython 3.12.16; the exhaustive program used NumPy 2.3.5. Environment identifiers and elapsed time are excluded from the deterministic result records.

The model and theorem sources are pinned to e70876faf45a91f914dfa65b3b4df60e499deba3. The four existing documentation files used for integration are pinned to 853129af59288dc12b16a4ff4569ea0cc9d5fd42. The earlier related-note and navigation review at 6311939449074a4447959525f90df0ddc889752e remains a historical source check. The new intervening-operation proof and the present reproduction are preserved here; they are not attributed to the older repository files.

## 9. The Current Research Result

**A suitably identified relational consequence can imply a necessary internal operational contribution and an intervening order, while the complete history and its length remain undetermined.**

In the six-state example, this is carried by the difference in the first-sheet partner relations assigned to the fixed identifiers D and E. The operations of these two elements can never become admissible in their own right. Their mutual overlap remains zero throughout; the distinguishing information is the change in their individual partner assignments. This consequence demonstrably distinguishes operation requiring C from a return that can be produced without C. Section 5.4 shows that the necessary-C inference can also be certified at the named-score level, without treating those scores as a global reconstruction of the complete incidence state.

This provides the current concrete basis for studying time as consequence. The next task is to clarify the connection between the relation of consequence identified in this way and the consequence being sought as time, while retaining the original operational conditions.

## 10. Continuation Point

The concrete starting point for continuation is the pair of endpoints with fixed identifiers in Section 5.1 and the theorem in Sections 5.2–5.4, which holds for every finite admissible connecting sequence. The ten-state counterexample in Section 6 establishes one limit on generalization.

The main open question is: **what further consequence, derived from operation, would allow the necessary intervening relation to be related to the consequence being investigated as time?** The next investigation must clarify this connection. Equality with an operation count or a two-valued phase is not an initial assumption.

The basic model data remain available for this purpose: the set F, the five fixed column identifiers, the original complementation rule, the admissible reversals and the initial states of the two components under examination. A future claim of operational dimension opening in the Workshop sense must additionally discharge the comparison and ablation obligations in Section 7.1. Each next result should be preserved together with its conditions, proof, counterexamples and reproducible evidence, following the content bindings below.

## Appendix A. Reproduction and Content Bindings

The two Python code blocks below are complete programs. Save them under the listed filenames using UTF-8, LF line endings and one final newline. The result blocks preserve the exact output produced in this preparation. Their hashes bind the supplied code and results; they do not confer release authority or establish a physical correspondence.

The exhaustive program requires NumPy and was checked with version 2.3.5. The component program uses the Python standard library. Both were run with CPython 3.12.16. They perform integer computations and take an explicit output filename. No network request or model call is made by either program.

Run the saved programs in a working directory:

```bash
python extraparadoxon_exhaustive_evidence.py --output extraparadoxon_exhaustive_results.json
python extraparadoxon_exact_evidence.py --output extraparadoxon_exact_results.json
```

These are manual reproduction commands for the embedded evidence. The documentation change does not register either program in repository CI or alter repository dependencies. The executable evidence remains inside this Markdown document.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `extraparadoxon_exhaustive_evidence.py` | 8791 | `7b74e5361f1789b6f03f948b3e3474b0d71fde787bc79b5f489ec9229a2caad3` |
| `extraparadoxon_exhaustive_results.json` | 1885 | `ac8f395d5f8f1b6bd5a68df96d2e649d91f374e6ac064c65db12ab2901c90463` |
| `extraparadoxon_exact_evidence.py` | 19294 | `ec98fa51fa6957bb10c05ef82a5ff1f1d4ad8c5c06f24a4ee5bae5e81dcc3735` |
| `extraparadoxon_exact_results.json` | 16019 | `48ca6c53e61418d390eb4ea0cca085c92376864bc23782d6f8579500cb9c757e` |

## Appendix B. Complete Exhaustive Checker

Filename: `extraparadoxon_exhaustive_evidence.py`.

```python
#!/usr/bin/env python3
"""Independent exact enumeration of the declared two-sheet finite model.

No source or output from the earlier mathematical checks is imported.
Only the model definition is used: five named 3-of-6 columns; keep h and
complement the other four iff each first-sheet element occurs twice there.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
import json
import numpy as np

def run_audit():
    TRIPLES = list(combinations(range(6), 3))
    FEATURES = np.array([[int(i in c) for i in range(6)] for c in TRIPLES], dtype=np.int16)
    COMP = np.array([TRIPLES.index(tuple(i for i in range(6) if i not in c)) for c in TRIPLES], dtype=np.int32)
    OVERLAP = FEATURES @ FEATURES.T
    POWERS = np.array([20**j for j in range(5)], dtype=np.int32)
    PAIRSETS = [[(j,k) for j in range(5) for k in range(j+1,5) if j!=h and k!=h] for h in range(5)]
    TOTAL = 20**5
    valid_bits = np.zeros(TOTAL, dtype=np.uint8)
    active_scores = set()

    def digits(codes):
        return (np.asarray(codes, dtype=np.int32)[:,None] // POWERS[None,:]) % 20

    def direct_valid(d):
        x = FEATURES[d]
        remaining = x.sum(axis=1)[:,None,:] - x
        return np.all(remaining == 2, axis=2)

    def scores(d):
        return np.stack([sum(OVERLAP[d[:,j],d[:,k]] for j,k in pairs) for pairs in PAIRSETS], axis=1)

    for start in range(0,TOTAL,100000):
        stop = min(start+100000,TOTAL)
        d = digits(np.arange(start,stop,dtype=np.int32))
        x = FEATURES[d]
        remaining = x.sum(axis=1)[:,None,:] - x
        direct = np.all(remaining==2,axis=2)
        s = scores(d)
        assert np.array_equal(direct,s==6)
        assert np.array_equal(2*s,12+np.square(remaining-2).sum(axis=2))
        valid_bits[start:stop] = (direct * (1<<np.arange(5))).sum(axis=1).astype(np.uint8)
        active_scores.update(int(v) for v in np.unique(s[np.any(direct,axis=1)]))

    degree_table = np.array([int(n).bit_count() for n in range(32)], dtype=np.uint8)
    degrees = degree_table[valid_bits]
    active_ids = np.flatnonzero(valid_bits)
    adj = defaultdict(list)
    two_steps = 0
    distinct_two_steps = 0
    edge_count = 0
    for h in range(5):
        src = np.flatnonzero(valid_bits & (1<<h))
        d = digits(src)
        target_d = COMP[d]
        target_d[:,h] = d[:,h]
        target = (target_d*POWERS).sum(axis=1)
        assert np.all(valid_bits[target] & (1<<h))
        back_d = COMP[target_d]
        back_d[:,h] = target_d[:,h]
        assert np.array_equal(back_d,d)
        x,y = FEATURES[d],FEATURES[target_d]
        assert np.array_equal(np.einsum('nki,nkj->nij',x,x),np.einsum('nki,nkj->nij',y,y))
        before_s,after_s = scores(d),scores(target_d)
        expected_s = 15-before_s
        expected_s[:,h] = 6
        assert np.array_equal(after_s,expected_s)
        two_steps += int(degrees[target].sum())
        distinct_two_steps += int((degrees[target]-1).sum())
        edge_count += len(src)
        for a,b in zip(src.tolist(),target.tolist()):
            adj[a].append((h,b))

    visited=set()
    components=Counter()
    representatives={}
    component_state_counts=Counter()
    six_all_states=[]
    for source in active_ids.tolist():
        if source in visited:
            continue
        queue=[source]
        visited.add(source)
        members=[]
        while queue:
            node=queue.pop()
            members.append(node)
            for label,target in adj[node]:
                if target not in visited:
                    visited.add(target)
                    queue.append(target)
        signature=(len(members),sum(len(adj[node]) for node in members))
        components[signature]+=1
        component_state_counts[signature]+=len(members)
        representatives.setdefault(signature,members)
        if signature==(6,12):
            six_all_states.extend(members)

    def cycle_count(members,length):
        cycles=set()
        for first in members:
            stack=[(first,[first])]
            while stack:
                node,path=stack.pop()
                if len(path)==length:
                    if any(target==first for _,target in adj[node]):
                        variants=[]
                        for seq in (path,path[::-1]):
                            variants.extend(tuple(seq[k:]+seq[:k]) for k in range(length))
                        cycles.add(min(variants))
                    continue
                for label,target in adj[node]:
                    if target not in path:
                        stack.append((target,path+[target]))
        return len(cycles)

    six_nodes=representatives[(6,12)]
    ten_nodes=representatives[(10,30)]
    six_returns=[]
    for source in six_all_states:
        for first_label,first_target in adj[source]:
            node=first_target
            prev_label=first_label
            first_p_return=None
            first_full_return=None
            for step in range(1,7):
                if first_p_return is None and valid_bits[node]==valid_bits[source]:
                    first_p_return=step
                if first_full_return is None and node==source:
                    first_full_return=step
                if step<6:
                    choices=[pair for pair in adj[node] if pair[0]!=prev_label]
                    assert len(choices)==1
                    prev_label,node=choices[0]
            six_returns.append([first_p_return,first_full_return])
    assert all(pair==[3,6] for pair in six_returns)

    unlabeled=np.array(list(combinations_with_replacement(range(20),5)),dtype=np.int32)
    assert len(unlabeled)==comb(24,5)
    tri=np.triu_indices(6)
    projection_feature=np.array([np.outer(row,row)[tri] for row in FEATURES])
    projections=projection_feature[unlabeled].sum(axis=1)
    unique_h,hcounts=np.unique(projections,axis=0,return_counts=True)
    unlab_degrees=direct_valid(unlabeled).sum(axis=1)

    four=np.array(list(__import__('itertools').product(range(20),repeat=4)),dtype=np.int32)
    four_x=FEATURES[four]
    four_valid=np.all(four_x.sum(axis=1)==2,axis=1)
    r_bc=four_x[four_valid,:2,:].sum(axis=1)
    r_de=four_x[four_valid,2:,:].sum(axis=1)
    assert np.all(r_bc+r_de==2)
    assert np.array_equal(2-r_bc,r_de)
    assert np.array_equal(2-r_de,r_bc)

    report={
     'method':'Independent exhaustive enumeration from the original degree/complement rule',
     'ordered_states':TOTAL,'unordered_column_multisets':len(unlabeled),
     'active_ordered_states':len(active_ids),'allowed_directed_state_operation_pairs':edge_count,
     'two_step_sequences_including_immediate_reversal':two_steps,
     'two_step_sequences_with_distinct_labels':distinct_two_steps,
     'eligible_operation_count_distribution_ordered':{str(k):int(v) for k,v in sorted(Counter(degrees.tolist()).items())},
     'active_score_values':sorted(active_scores),
     'score_identity_verified_states':TOTAL,
     'score_update_involution_and_H_invariance_verified_edges':edge_count,
     'connected_active_components':[{'states_per_component':a,'directed_edges_per_component':b,'components':n,'total_states':component_state_counts[(a,b)]} for (a,b),n in sorted(components.items())],
     'six_state_nonbacktracking_first_returns':{'P':3,'full_state':6,'state_count':component_state_counts[(6,12)],'directed_edge_count':components[(6,12)]*12},
     'ten_state_simple_undirected_cycles':{'length_5':cycle_count(ten_nodes,5),'length_6':cycle_count(ten_nodes,6)},
     'distinct_first_sheet_projections':len(unique_h),
     'projection_fiber_size_counts':{str(k):int(v) for k,v in sorted(Counter(hcounts.tolist()).items())},
     'eligible_operation_count_distribution_unordered':{str(k):int(v) for k,v in sorted(Counter(unlab_degrees.tolist()).items())},
     'four_column_reciprocity':{'all_ordered_configurations':len(four),'admissible_configurations':int(four_valid.sum()),'identity_holds_on_all_admissible':True},
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("extraparadoxon_exhaustive_results.json"),
                        help="result JSON path (default: current directory)")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O or PYTHONOPTIMIZE; assertions must remain enabled.")
    report = run_audit()
    data = (json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(data.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
```

## Appendix C. Exhaustive Expected Result

Filename: `extraparadoxon_exhaustive_results.json`.

```json
{
  "active_ordered_states": 167600,
  "active_score_values": [
    6,
    7,
    8,
    9
  ],
  "allowed_directed_state_operation_pairs": 186000,
  "connected_active_components": [
    {
      "components": 67500,
      "directed_edges_per_component": 2,
      "states_per_component": 2,
      "total_states": 135000
    },
    {
      "components": 7200,
      "directed_edges_per_component": 4,
      "states_per_component": 3,
      "total_states": 21600
    },
    {
      "components": 1800,
      "directed_edges_per_component": 12,
      "states_per_component": 6,
      "total_states": 10800
    },
    {
      "components": 20,
      "directed_edges_per_component": 30,
      "states_per_component": 10,
      "total_states": 200
    }
  ],
  "distinct_first_sheet_projections": 42204,
  "eligible_operation_count_distribution_ordered": {
    "0": 3032400,
    "1": 149400,
    "2": 18000,
    "3": 200
  },
  "eligible_operation_count_distribution_unordered": {
    "0": 40804,
    "1": 1380,
    "2": 300,
    "3": 20
  },
  "four_column_reciprocity": {
    "admissible_configurations": 1860,
    "all_ordered_configurations": 160000,
    "identity_holds_on_all_admissible": true
  },
  "method": "Independent exhaustive enumeration from the original degree/complement rule",
  "ordered_states": 3200000,
  "projection_fiber_size_counts": {
    "1": 41904,
    "2": 300
  },
  "score_identity_verified_states": 3200000,
  "score_update_involution_and_H_invariance_verified_edges": 186000,
  "six_state_nonbacktracking_first_returns": {
    "P": 3,
    "directed_edge_count": 21600,
    "full_state": 6,
    "state_count": 10800
  },
  "ten_state_simple_undirected_cycles": {
    "length_5": 12,
    "length_6": 10
  },
  "two_step_sequences_including_immediate_reversal": 223200,
  "two_step_sequences_with_distinct_labels": 37200,
  "unordered_column_multisets": 42504
}
```

## Appendix D. Complete Component and Path Checker

Filename: `extraparadoxon_exact_evidence.py`.

```python
#!/usr/bin/env python3
"""Independent exact audit, derived directly from the stated transition rule.

No earlier audit code is imported. A column is a six-bit mask. Admissibility
is determined by counting row coverage directly, never by assuming the score
criterion being tested. The all-finite-path checks use finite product graphs,
not an arbitrary maximum length.
"""

import argparse
from collections import deque
from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path
import json

LABELS = "ABCDE"
FULL = (1 << 6) - 1
TRIPLES = tuple(sum(1 << r for r in comb) for comb in combinations(range(6), 3))


def column(text):
    return sum(1 << (int(c) - 1) for c in text)


def state(*texts):
    return tuple(map(column, texts))


def display(m):
    return ["".join(str(r + 1) for r in range(6) if c & (1 << r)) for c in m]


def admissible(m, h):
    return all(sum((c >> r) & 1 for j, c in enumerate(m) if j != h) == 2
               for r in range(6))


def transform(m, h):
    return tuple(c if j == h else FULL ^ c for j, c in enumerate(m))


def g_readout(m):
    return tuple(tuple((c & d).bit_count() for d in m) for c in m)


def h_readout(m):
    return tuple(tuple(sum(((c >> r) & 1) * ((c >> s) & 1) for c in m)
                       for s in range(6)) for r in range(6))


def scores_from_g(g):
    return tuple(sum(g[j][k] for j in range(5) for k in range(j + 1, 5)
                     if j != h and k != h) for h in range(5))


def scores(m):
    return scores_from_g(g_readout(m))


def pq(m):
    s = scores(m)
    return {j for j in range(5) if s[j] == 6}, {j for j in range(5) if s[j] == 9}


def g_transform(g, h):
    return tuple(tuple(3 - g[j][k] if j != k and (j == h or k == h) else g[j][k]
                       for k in range(5)) for j in range(5))


def run_word(m, word):
    route = [m]
    for symbol in word:
        h = LABELS.index(symbol)
        if not admissible(m, h):
            return None
        m = transform(m, h)
        route.append(m)
    return route


def component(start):
    todo = deque([start])
    ids = {start: 0}
    ordered = [start]
    edges = []
    while todo:
        m = todo.popleft()
        for h in range(5):
            if admissible(m, h):
                n = transform(m, h)
                if n not in ids:
                    ids[n] = len(ordered)
                    ordered.append(n)
                    todo.append(n)
                edges.append((ids[m], LABELS[h], ids[n]))
    return ordered, ids, edges


def connected_without_label(start, target, banned):
    todo = deque([start])
    seen = {start}
    while todo:
        m = todo.popleft()
        if m == target:
            return True
        for h in range(5):
            if LABELS[h] != banned and admissible(m, h):
                n = transform(m, h)
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
    return False


def check_one_step(m, h):
    """Verify claims without using their statements to define an edge."""
    s = scores(m)
    r = [sum((c >> row) & 1 for j, c in enumerate(m) if j != h) for row in range(6)]
    assert 2 * s[h] == 12 + sum((entry - 2) ** 2 for entry in r)
    assert admissible(m, h) == (s[h] == 6)
    n = transform(m, h)
    assert g_transform(g_readout(m), h) == g_readout(n)
    if not admissible(m, h):
        return
    assert h_readout(n) == h_readout(m)
    assert admissible(n, h)
    assert transform(n, h) == m
    t = scores(n)
    assert t[h] == 6
    assert all(t[j] == 15 - s[j] for j in range(5) if j != h)
    p, q = pq(m)
    pn, qn = pq(n)
    assert pn == q | {h}
    assert qn == p - {h}
    assert all(s[j] == 9 - g_readout(m)[h][j] for j in range(5) if j != h)


def verify_general_representatives():
    """All 4-column multisets plus every retained column, modulo symmetry.

    For the S identity and the direct admissibility criterion, the retained
    column is irrelevant. For each admissible multiset we verify every one of
    the 20 possible retained columns. Permuting the four changing columns or
    renaming the retained column preserves the claimed equations, so these
    representatives cover all valid one-step instances, without enumerating
    all 3.2 million named states.
    """
    examined = 0
    eligible = 0
    checked_edges = 0
    for four in combinations_with_replacement(TRIPLES, 4):
        examined += 1
        row_sums = [sum((c >> r) & 1 for c in four) for r in range(6)]
        pair_score = sum((four[j] & four[k]).bit_count()
                         for j in range(4) for k in range(j + 1, 4))
        assert 2 * pair_score == 12 + sum((r - 2) ** 2 for r in row_sums)
        direct = all(r == 2 for r in row_sums)
        assert direct == (pair_score == 6)
        if direct:
            eligible += 1
            for keep in TRIPLES:
                m = four + (keep,)
                check_one_step(m, 4)
                checked_edges += 1
    return {
        "unordered_four_column_multisets_checked": examined,
        "admissible_four_column_multisets": eligible,
        "admissible_one_step_representatives_checked": checked_edges,
        "coverage": "all one-step instances up to permutation of the four changing columns and renaming of retained h",
    }


def verify_component(start):
    ordered, ids, edges = component(start)
    two = []
    three = 0
    for m in ordered:
        p0, q0 = pq(m)
        for h in range(5):
            check_one_step(m, h)
        for h, k in permutations(range(5), 2):
            word = LABELS[h] + LABELS[k]
            route = run_word(m, word)
            expected = h in p0 and k in q0
            assert (route is not None) == expected
            if route is not None:
                p2, _ = pq(route[-1])
                assert p0 - p2 == {h}
                assert p2 - p0 == {k}
                assert run_word(m, word[::-1]) is None
                two.append([ids[m], word, ids[route[-1]]])
        for h, k, ell in permutations(range(5), 3):
            if h in p0 and ell in p0 and k in q0:
                expected_words = {LABELS[h] + LABELS[k] + LABELS[ell],
                                  LABELS[ell] + LABELS[k] + LABELS[h]}
                valid_words = {"".join(LABELS[j] for j in perm)
                               for perm in permutations((h, k, ell))
                               if run_word(m, "".join(LABELS[j] for j in perm)) is not None}
                assert valid_words == expected_words
                results = {run_word(m, word)[-1] for word in valid_words}
                assert len(results) == 1
                three += 1
    return {
        "state_count": len(ordered),
        "directed_edge_count": len(edges),
        "two_distinct_operation_count": len(two),
        "three_label_ordered_h_k_l_cases_checked": three,
        "states": [{"id": ids[m], "columns": display(m), "scores": list(scores(m)),
                    "P": "".join(LABELS[j] for j in sorted(pq(m)[0])),
                    "Q": "".join(LABELS[j] for j in sorted(pq(m)[1]))} for m in ordered],
        "edges": edges,
        "two_step_words": two,
    }


def parity_product(start, target):
    todo = deque([(start, 0)])
    seen = {(start, 0)}
    while todo:
        m, parity = todo.popleft()
        for h in range(5):
            if admissible(m, h):
                nxt = (transform(m, h), parity ^ (1 << h))
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
    target_parities = sorted(parity for m, parity in seen if m == target)
    assert target_parities == [0b00111]
    return {"reachable_product_states": len(seen),
            "target_operation_count_parities_ABCDE": [[(parity >> j) & 1 for j in range(5)]
                                                       for parity in target_parities]}


def pattern_product(start, target):
    """Find all paths that avoid both A-C-B and B-C-A as subsequences.

    Prefix progress is monotone. States reaching a complete subsequence are
    excluded. Any reachable endpoint would be a counterexample of some finite
    length; exhausting the product proves there is no such path at any length.
    """
    patterns = ("ACB", "BCA")
    todo = deque([(start, (0, 0))])
    seen = {(start, (0, 0))}
    while todo:
        m, progress = todo.popleft()
        assert m != target, "Counterexample to the all-finite-path subsequence claim"
        for h in range(5):
            if not admissible(m, h):
                continue
            letter = LABELS[h]
            nxt_progress = tuple(p + int(pattern[p] == letter)
                                 for pattern, p in zip(patterns, progress))
            if 3 in nxt_progress:
                continue
            nxt = (transform(m, h), nxt_progress)
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return {"reachable_product_states_avoiding_both_subsequences": len(seen),
            "target_reachable_while_avoiding_both": False,
            "proof_scope": "all finite admissible paths, via exhaustive finite product reachability"}


def nonbacktracking_returns(start):
    records = []
    pstart, _ = pq(start)
    for initial in sorted(pstart):
        m = start
        previous = None
        word = ""
        p_return = None
        m_return = None
        for i in range(1, 13):
            choices = [j for j in range(5) if admissible(m, j) and j != previous]
            selected = initial if previous is None else choices[0]
            if previous is not None:
                assert len(choices) == 1
            m = transform(m, selected)
            word += LABELS[selected]
            previous = selected
            if p_return is None and pq(m)[0] == pstart:
                p_return = i
            if m_return is None and m == start:
                m_return = i
        assert (p_return, m_return) == (3, 6)
        records.append({"first_letter": LABELS[initial], "twelve_step_word": word,
                        "first_P_return": p_return, "first_full_state_return": m_return})
    return records


def six_endpoint_checks(start, target):
    states, _, edges = component(start)
    assert target in states
    assert scores(start) == (6, 6, 9, 7, 8)
    assert scores(target) == (6, 6, 9, 8, 7)
    assert all(scores(m)[3] in (7, 8) and scores(m)[4] in (7, 8) for m in states)
    assert all(not admissible(m, 3) and not admissible(m, 4) for m in states)
    assert all((m[3] & m[4]) == 0 for m in states)
    assert not admissible(start, 2) and not admissible(target, 2)
    assert all(label != "C" for source, label, dest in edges if states[dest] == target)
    three_words = ["".join(word) for word in __import__("itertools").product(LABELS, repeat=3)
                   if (route := run_word(start, "".join(word))) is not None and route[-1] == target]
    assert three_words == ["ACB", "BCA"]
    assert run_word(start, "ACCCB")[-1] == target
    assert "ACB" not in "ACCCB" and "BCA" not in "ACCCB"
    for word in ("AA", "BB"):
        assert run_word(start, word)[-1] == start
        assert pq(start)[0] == pq(target)[0]
        assert h_readout(start) == h_readout(target)
    forced = [label for label in LABELS if not connected_without_label(start, target, label)]
    assert forced == ["A", "B", "C"]
    phase_edges = []
    for source, label, dest in edges:
        phi = scores(states[source])[3] - 7
        phi_next = scores(states[dest])[3] - 7
        assert phi in (0, 1) and phi_next == 1 - phi
        phase_edges.append([source, label, dest, phi, phi_next])
    reduced_observation_matches = [display(m) for m in states
                                   if pq(m)[0] == {0, 1} and scores(m)[3] == 8]
    assert reduced_observation_matches == [display(target)]
    return {
        "start": display(start), "target": display(target),
        "forced_labels_by_edge_deletion": forced,
        "C_can_be_first": admissible(start, 2),
        "C_can_be_last": any(label == "C" for _, label, dest in edges if states[dest] == target),
        "all_exactly_three_operation_words": three_words,
        "valid_noncontiguous_witness": "ACCCB",
        "parity_product": parity_product(start, target),
        "subsequence_product": pattern_product(start, target),
        "nonbacktracking_returns": nonbacktracking_returns(start),
        "phase_edges": phase_edges,
        "reduced_observation_note": "Within this already identified component, P={A,B} and S_D=8 uniquely select the target; full endpoint data are sufficient but not minimal.",
    }


def ten_checks(start):
    target = run_word(start, "A")[-1]
    other = run_word(start, "CEBD")
    assert other is not None and other[-1] == target
    assert set("A").isdisjoint(set("CEBD"))
    p_route = ["".join(LABELS[j] for j in sorted(pq(m)[0])) for m in other]
    assert p_route == ["ABC", "CDE", "ABE", "BCD", "ADE"]
    odd_cycle = run_word(start, "ADBEC")
    assert odd_cycle is not None and odd_cycle[-1] == start
    assert len(set(odd_cycle[:-1])) == 5
    forced = [label for label in LABELS if not connected_without_label(start, target, label)]
    assert forced == []
    return {"start": display(start), "target": display(target),
            "disjoint_connecting_words": ["A", "CEBD"],
            "four_step_P_route": p_route,
            "forced_labels_by_edge_deletion": forced,
            "odd_cycle_word": "ADBEC",
            "odd_cycle_states": [display(m) for m in odd_cycle],
            "binary_flipping_state_readout_possible": False}


def score_only_inference(start, target):
    """Check sufficient endpoint observations without full partner assignments.

    This uses only S_h=6 for admissibility and the exact score update already
    checked independently against direct row coverage and complementation.
    Finite reachability after deleting a label covers paths of every finite
    length; no operation-count cutoff is introduced.
    """
    assert start == (6, 6, 9, 7, 8)
    assert target == (6, 6, 9, 8, 7)

    def successors(s):
        for h in range(5):
            if s[h] == 6:
                yield h, tuple(6 if j == h else 15 - s[j] for j in range(5))

    todo = deque([start])
    ids = {start: 0}
    ordered = [start]
    edges = []
    while todo:
        s = todo.popleft()
        for h, t in successors(s):
            if t not in ids:
                ids[t] = len(ordered)
                ordered.append(t)
                todo.append(t)
            edges.append((ids[s], LABELS[h], ids[t]))
    assert len(ordered) == 6 and len(edges) == 12
    assert target in ids
    assert all(s[3] in (7, 8) and s[4] in (7, 8) for s in ordered)

    # Compare the independently generated score graph with the direct model.
    model_states, _, model_edges = component(state("123", "123", "456", "124", "356"))
    assert len({scores(m) for m in model_states}) == len(model_states)
    assert {scores(m) for m in model_states} == set(ordered)
    assert {(scores(model_states[a]), label, scores(model_states[b]))
            for a, label, b in model_edges} == {
                (ordered[a], label, ordered[b]) for a, label, b in edges}

    forced = []
    for banned in range(5):
        todo = deque([start])
        seen = {start}
        while todo:
            s = todo.popleft()
            for h, t in successors(s):
                if h != banned and t not in seen:
                    seen.add(t)
                    todo.append(t)
        if target not in seen:
            forced.append(LABELS[banned])
    assert forced == ["A", "B", "C"]
    assert start[2] == target[2] == 9
    assert all(label != "C" for _, label, b in edges if ordered[b] == target)

    todo = deque([(start, 0)])
    seen = {(start, 0)}
    while todo:
        s, parity = todo.popleft()
        for h, t in successors(s):
            nxt = (t, parity ^ (1 << h))
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    target_parities = sorted(parity for s, parity in seen if s == target)
    assert target_parities == [0b00111]

    return {
        "initial_scores_ABCDE": list(start),
        "final_scores_ABCDE": list(target),
        "reachable_score_states": len(ordered),
        "directed_score_transitions": len(edges),
        "score_vectors_ABCDE": [list(s) for s in ordered],
        "score_graph_matches_direct_component_projection": True,
        "forced_labels_by_score_edge_deletion": forced,
        "C_can_be_first": False,
        "C_can_be_last": False,
        "reachable_parity_product_states": len(seen),
        "target_operation_count_parities_ABCDE": [
            [(parity >> j) & 1 for j in range(5)] for parity in target_parities],
        "scope": "All finite histories obeying the original model and having these initial and final S vectors; the endpoint observations are sufficient without full partner assignments.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("extraparadoxon_exact_results.json"),
                        help="result JSON path (default: current directory)")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O or PYTHONOPTIMIZE; assertions must remain enabled.")
    six = state("123", "123", "456", "124", "356")
    six_target = state("123", "123", "456", "356", "124")
    ten = state("123", "123", "123", "456", "456")
    report = {
        "method": "Independent exact integer computation from direct row-coverage admissibility",
        "general_one_step": verify_general_representatives(),
        "six_component": verify_component(six),
        "six_endpoint_theorem": six_endpoint_checks(six, six_target),
        "ten_component": verify_component(ten),
        "ten_counterexample_and_phase": ten_checks(ten),
        "score_only_inference": score_only_inference(scores(six), scores(six_target)),
        "all_assertions_passed": True,
    }
    destination = args.output
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes((json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    print(json.dumps({key: value for key, value in report.items()
                      if key in ("method", "general_one_step", "all_assertions_passed")}, indent=2))
    print(json.dumps({"six_states": report["six_component"]["state_count"],
                      "six_directed_edges": report["six_component"]["directed_edge_count"],
                      "six_two_distinct_steps": report["six_component"]["two_distinct_operation_count"],
                      "ten_states": report["ten_component"]["state_count"],
                      "ten_directed_edges": report["ten_component"]["directed_edge_count"],
                      "ten_two_distinct_steps": report["ten_component"]["two_distinct_operation_count"],
                      "parity_product": report["six_endpoint_theorem"]["parity_product"],
                      "subsequence_product": report["six_endpoint_theorem"]["subsequence_product"],
                      "report": str(destination)}, indent=2))


if __name__ == "__main__":
    main()
```

## Appendix E. Component and Path Expected Result

Filename: `extraparadoxon_exact_results.json`.

```json
{
  "all_assertions_passed": true,
  "general_one_step": {
    "admissible_four_column_multisets": 85,
    "admissible_one_step_representatives_checked": 1700,
    "coverage": "all one-step instances up to permutation of the four changing columns and renaming of retained h",
    "unordered_four_column_multisets_checked": 8855
  },
  "method": "Independent exact integer computation from direct row-coverage admissibility",
  "score_only_inference": {
    "C_can_be_first": false,
    "C_can_be_last": false,
    "directed_score_transitions": 12,
    "final_scores_ABCDE": [
      6,
      6,
      9,
      8,
      7
    ],
    "forced_labels_by_score_edge_deletion": [
      "A",
      "B",
      "C"
    ],
    "initial_scores_ABCDE": [
      6,
      6,
      9,
      7,
      8
    ],
    "reachable_parity_product_states": 6,
    "reachable_score_states": 6,
    "scope": "All finite histories obeying the original model and having these initial and final S vectors; the endpoint observations are sufficient without full partner assignments.",
    "score_graph_matches_direct_component_projection": true,
    "score_vectors_ABCDE": [
      [
        6,
        6,
        9,
        7,
        8
      ],
      [
        6,
        9,
        6,
        8,
        7
      ],
      [
        9,
        6,
        6,
        8,
        7
      ],
      [
        9,
        6,
        6,
        7,
        8
      ],
      [
        6,
        9,
        6,
        7,
        8
      ],
      [
        6,
        6,
        9,
        8,
        7
      ]
    ],
    "target_operation_count_parities_ABCDE": [
      [
        1,
        1,
        1,
        0,
        0
      ]
    ]
  },
  "six_component": {
    "directed_edge_count": 12,
    "edges": [
      [
        0,
        "A",
        1
      ],
      [
        0,
        "B",
        2
      ],
      [
        1,
        "A",
        0
      ],
      [
        1,
        "C",
        3
      ],
      [
        2,
        "B",
        0
      ],
      [
        2,
        "C",
        4
      ],
      [
        3,
        "B",
        5
      ],
      [
        3,
        "C",
        1
      ],
      [
        4,
        "A",
        5
      ],
      [
        4,
        "C",
        2
      ],
      [
        5,
        "A",
        4
      ],
      [
        5,
        "B",
        3
      ]
    ],
    "state_count": 6,
    "states": [
      {
        "P": "AB",
        "Q": "C",
        "columns": [
          "123",
          "123",
          "456",
          "124",
          "356"
        ],
        "id": 0,
        "scores": [
          6,
          6,
          9,
          7,
          8
        ]
      },
      {
        "P": "AC",
        "Q": "B",
        "columns": [
          "123",
          "456",
          "123",
          "356",
          "124"
        ],
        "id": 1,
        "scores": [
          6,
          9,
          6,
          8,
          7
        ]
      },
      {
        "P": "BC",
        "Q": "A",
        "columns": [
          "456",
          "123",
          "123",
          "356",
          "124"
        ],
        "id": 2,
        "scores": [
          9,
          6,
          6,
          8,
          7
        ]
      },
      {
        "P": "BC",
        "Q": "A",
        "columns": [
          "456",
          "123",
          "123",
          "124",
          "356"
        ],
        "id": 3,
        "scores": [
          9,
          6,
          6,
          7,
          8
        ]
      },
      {
        "P": "AC",
        "Q": "B",
        "columns": [
          "123",
          "456",
          "123",
          "124",
          "356"
        ],
        "id": 4,
        "scores": [
          6,
          9,
          6,
          7,
          8
        ]
      },
      {
        "P": "AB",
        "Q": "C",
        "columns": [
          "123",
          "123",
          "456",
          "356",
          "124"
        ],
        "id": 5,
        "scores": [
          6,
          6,
          9,
          8,
          7
        ]
      }
    ],
    "three_label_ordered_h_k_l_cases_checked": 12,
    "two_distinct_operation_count": 12,
    "two_step_words": [
      [
        0,
        "AC",
        3
      ],
      [
        0,
        "BC",
        4
      ],
      [
        1,
        "AB",
        2
      ],
      [
        1,
        "CB",
        5
      ],
      [
        2,
        "BA",
        1
      ],
      [
        2,
        "CA",
        5
      ],
      [
        3,
        "BA",
        4
      ],
      [
        3,
        "CA",
        0
      ],
      [
        4,
        "AB",
        3
      ],
      [
        4,
        "CB",
        0
      ],
      [
        5,
        "AC",
        2
      ],
      [
        5,
        "BC",
        1
      ]
    ]
  },
  "six_endpoint_theorem": {
    "C_can_be_first": false,
    "C_can_be_last": false,
    "all_exactly_three_operation_words": [
      "ACB",
      "BCA"
    ],
    "forced_labels_by_edge_deletion": [
      "A",
      "B",
      "C"
    ],
    "nonbacktracking_returns": [
      {
        "first_P_return": 3,
        "first_full_state_return": 6,
        "first_letter": "A",
        "twelve_step_word": "ACBACBACBACB"
      },
      {
        "first_P_return": 3,
        "first_full_state_return": 6,
        "first_letter": "B",
        "twelve_step_word": "BCABCABCABCA"
      }
    ],
    "parity_product": {
      "reachable_product_states": 6,
      "target_operation_count_parities_ABCDE": [
        [
          1,
          1,
          1,
          0,
          0
        ]
      ]
    },
    "phase_edges": [
      [
        0,
        "A",
        1,
        0,
        1
      ],
      [
        0,
        "B",
        2,
        0,
        1
      ],
      [
        1,
        "A",
        0,
        1,
        0
      ],
      [
        1,
        "C",
        3,
        1,
        0
      ],
      [
        2,
        "B",
        0,
        1,
        0
      ],
      [
        2,
        "C",
        4,
        1,
        0
      ],
      [
        3,
        "B",
        5,
        0,
        1
      ],
      [
        3,
        "C",
        1,
        0,
        1
      ],
      [
        4,
        "A",
        5,
        0,
        1
      ],
      [
        4,
        "C",
        2,
        0,
        1
      ],
      [
        5,
        "A",
        4,
        1,
        0
      ],
      [
        5,
        "B",
        3,
        1,
        0
      ]
    ],
    "reduced_observation_note": "Within this already identified component, P={A,B} and S_D=8 uniquely select the target; full endpoint data are sufficient but not minimal.",
    "start": [
      "123",
      "123",
      "456",
      "124",
      "356"
    ],
    "subsequence_product": {
      "proof_scope": "all finite admissible paths, via exhaustive finite product reachability",
      "reachable_product_states_avoiding_both_subsequences": 18,
      "target_reachable_while_avoiding_both": false
    },
    "target": [
      "123",
      "123",
      "456",
      "356",
      "124"
    ],
    "valid_noncontiguous_witness": "ACCCB"
  },
  "ten_component": {
    "directed_edge_count": 30,
    "edges": [
      [
        0,
        "A",
        1
      ],
      [
        0,
        "B",
        2
      ],
      [
        0,
        "C",
        3
      ],
      [
        1,
        "A",
        0
      ],
      [
        1,
        "D",
        4
      ],
      [
        1,
        "E",
        5
      ],
      [
        2,
        "B",
        0
      ],
      [
        2,
        "D",
        6
      ],
      [
        2,
        "E",
        7
      ],
      [
        3,
        "C",
        0
      ],
      [
        3,
        "D",
        8
      ],
      [
        3,
        "E",
        9
      ],
      [
        4,
        "B",
        9
      ],
      [
        4,
        "C",
        7
      ],
      [
        4,
        "D",
        1
      ],
      [
        5,
        "B",
        8
      ],
      [
        5,
        "C",
        6
      ],
      [
        5,
        "E",
        1
      ],
      [
        6,
        "A",
        9
      ],
      [
        6,
        "C",
        5
      ],
      [
        6,
        "D",
        2
      ],
      [
        7,
        "A",
        8
      ],
      [
        7,
        "C",
        4
      ],
      [
        7,
        "E",
        2
      ],
      [
        8,
        "A",
        7
      ],
      [
        8,
        "B",
        5
      ],
      [
        8,
        "D",
        3
      ],
      [
        9,
        "A",
        6
      ],
      [
        9,
        "B",
        4
      ],
      [
        9,
        "E",
        3
      ]
    ],
    "state_count": 10,
    "states": [
      {
        "P": "ABC",
        "Q": "DE",
        "columns": [
          "123",
          "123",
          "123",
          "456",
          "456"
        ],
        "id": 0,
        "scores": [
          6,
          6,
          6,
          9,
          9
        ]
      },
      {
        "P": "ADE",
        "Q": "BC",
        "columns": [
          "123",
          "456",
          "456",
          "123",
          "123"
        ],
        "id": 1,
        "scores": [
          6,
          9,
          9,
          6,
          6
        ]
      },
      {
        "P": "BDE",
        "Q": "AC",
        "columns": [
          "456",
          "123",
          "456",
          "123",
          "123"
        ],
        "id": 2,
        "scores": [
          9,
          6,
          9,
          6,
          6
        ]
      },
      {
        "P": "CDE",
        "Q": "AB",
        "columns": [
          "456",
          "456",
          "123",
          "123",
          "123"
        ],
        "id": 3,
        "scores": [
          9,
          9,
          6,
          6,
          6
        ]
      },
      {
        "P": "BCD",
        "Q": "AE",
        "columns": [
          "456",
          "123",
          "123",
          "123",
          "456"
        ],
        "id": 4,
        "scores": [
          9,
          6,
          6,
          6,
          9
        ]
      },
      {
        "P": "BCE",
        "Q": "AD",
        "columns": [
          "456",
          "123",
          "123",
          "456",
          "123"
        ],
        "id": 5,
        "scores": [
          9,
          6,
          6,
          9,
          6
        ]
      },
      {
        "P": "ACD",
        "Q": "BE",
        "columns": [
          "123",
          "456",
          "123",
          "123",
          "456"
        ],
        "id": 6,
        "scores": [
          6,
          9,
          6,
          6,
          9
        ]
      },
      {
        "P": "ACE",
        "Q": "BD",
        "columns": [
          "123",
          "456",
          "123",
          "456",
          "123"
        ],
        "id": 7,
        "scores": [
          6,
          9,
          6,
          9,
          6
        ]
      },
      {
        "P": "ABD",
        "Q": "CE",
        "columns": [
          "123",
          "123",
          "456",
          "123",
          "456"
        ],
        "id": 8,
        "scores": [
          6,
          6,
          9,
          6,
          9
        ]
      },
      {
        "P": "ABE",
        "Q": "CD",
        "columns": [
          "123",
          "123",
          "456",
          "456",
          "123"
        ],
        "id": 9,
        "scores": [
          6,
          6,
          9,
          9,
          6
        ]
      }
    ],
    "three_label_ordered_h_k_l_cases_checked": 120,
    "two_distinct_operation_count": 60,
    "two_step_words": [
      [
        0,
        "AD",
        4
      ],
      [
        0,
        "AE",
        5
      ],
      [
        0,
        "BD",
        6
      ],
      [
        0,
        "BE",
        7
      ],
      [
        0,
        "CD",
        8
      ],
      [
        0,
        "CE",
        9
      ],
      [
        1,
        "AB",
        2
      ],
      [
        1,
        "AC",
        3
      ],
      [
        1,
        "DB",
        9
      ],
      [
        1,
        "DC",
        7
      ],
      [
        1,
        "EB",
        8
      ],
      [
        1,
        "EC",
        6
      ],
      [
        2,
        "BA",
        1
      ],
      [
        2,
        "BC",
        3
      ],
      [
        2,
        "DA",
        9
      ],
      [
        2,
        "DC",
        5
      ],
      [
        2,
        "EA",
        8
      ],
      [
        2,
        "EC",
        4
      ],
      [
        3,
        "CA",
        1
      ],
      [
        3,
        "CB",
        2
      ],
      [
        3,
        "DA",
        7
      ],
      [
        3,
        "DB",
        5
      ],
      [
        3,
        "EA",
        6
      ],
      [
        3,
        "EB",
        4
      ],
      [
        4,
        "BA",
        6
      ],
      [
        4,
        "BE",
        3
      ],
      [
        4,
        "CA",
        8
      ],
      [
        4,
        "CE",
        2
      ],
      [
        4,
        "DA",
        0
      ],
      [
        4,
        "DE",
        5
      ],
      [
        5,
        "BA",
        7
      ],
      [
        5,
        "BD",
        3
      ],
      [
        5,
        "CA",
        9
      ],
      [
        5,
        "CD",
        2
      ],
      [
        5,
        "EA",
        0
      ],
      [
        5,
        "ED",
        4
      ],
      [
        6,
        "AB",
        4
      ],
      [
        6,
        "AE",
        3
      ],
      [
        6,
        "CB",
        8
      ],
      [
        6,
        "CE",
        1
      ],
      [
        6,
        "DB",
        0
      ],
      [
        6,
        "DE",
        7
      ],
      [
        7,
        "AB",
        5
      ],
      [
        7,
        "AD",
        3
      ],
      [
        7,
        "CB",
        9
      ],
      [
        7,
        "CD",
        1
      ],
      [
        7,
        "EB",
        0
      ],
      [
        7,
        "ED",
        6
      ],
      [
        8,
        "AC",
        4
      ],
      [
        8,
        "AE",
        2
      ],
      [
        8,
        "BC",
        6
      ],
      [
        8,
        "BE",
        1
      ],
      [
        8,
        "DC",
        0
      ],
      [
        8,
        "DE",
        9
      ],
      [
        9,
        "AC",
        5
      ],
      [
        9,
        "AD",
        2
      ],
      [
        9,
        "BC",
        7
      ],
      [
        9,
        "BD",
        1
      ],
      [
        9,
        "EC",
        0
      ],
      [
        9,
        "ED",
        8
      ]
    ]
  },
  "ten_counterexample_and_phase": {
    "binary_flipping_state_readout_possible": false,
    "disjoint_connecting_words": [
      "A",
      "CEBD"
    ],
    "forced_labels_by_edge_deletion": [],
    "four_step_P_route": [
      "ABC",
      "CDE",
      "ABE",
      "BCD",
      "ADE"
    ],
    "odd_cycle_states": [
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
        "123",
        "123",
        "456",
        "456",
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
        "123",
        "123",
        "456",
        "456"
      ]
    ],
    "odd_cycle_word": "ADBEC",
    "start": [
      "123",
      "123",
      "123",
      "456",
      "456"
    ],
    "target": [
      "123",
      "456",
      "456",
      "123",
      "123"
    ]
  }
}
```
