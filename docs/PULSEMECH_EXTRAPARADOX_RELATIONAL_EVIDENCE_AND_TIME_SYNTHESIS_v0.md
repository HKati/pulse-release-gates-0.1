# PULSEmech Extraparadoxon Research: Relations, Observation and Time as Consequence

## Consolidated mathematical checkpoint

**Date:** 15 December 2026  
**Research context:** EPLabsAI · Katalin Horvat, human researcher, working with AI assistance  
**Status:** non-normative mathematical research checkpoint in a declared finite model  
**Delivery:** one standalone technical document with embedded reproduction material

This checkpoint consolidates four local continuations: order-sensitive shared contexts, equality-phase connections, relation-effect coverage, and acquisition from existing relations. A fifth supporting checker covers the complete-readout observation criterion. Their assumptions, proofs and evidence boundaries are preserved in one account.

This checkpoint follows the earlier [research-continuations overview](PULSEMECH_EXTRAPARADOX_RESEARCH_CONTINUATIONS_OVERVIEW_v0.md). It preserves the subsequent investigations in one self-contained document.

The original admission rule and its admitted inverses remain unchanged. The analysis adds no physical memory, clock, counter, selection rule or new model coordinate. Embedded counters and automata are verification instruments.

## 1. Established result

Under specified observations of existing partner relations, a necessary internal connection can be identified while the complete realized history and its length remain unresolved.

For the central application, all evidence concerns one finite parent interval with persistent identities. The two boundary occurrences have $g_{BC}=0$. Actual internal observations have

$$
g_{BC}=g_{AB}=3
\quad\text{and}\quad
g_{BC}=g_{BD}=3.
$$

In the declared ten-state component these identify ABC and BCD. If the evidence also establishes $c=n_B+n_C\le3$, then:

1. Exactly two B/C operations occurred.
2. There was exactly one maximal partner-equality phase.
3. The two internal observations belong to that same phase.
4. Read from ABC toward BCD, their intervening word is $A(AA\mid DD\mid EE)^*D$.
5. It contains an actual contiguous block $AE^{2k}D$, for some $k\ge0$. The reverse reading gives $DE^{2k}A$.

Other existing relations can supply the bound on c. Two complete aggregate variations can provide a sufficient upper bound; three can reconstruct c exactly. A complete, faithfully aligned joint change observation is another exact route.

| Research question | Established result | Qualification |
|---|---|---|
| Does identical first-sheet measurement imply identical relation structure? | An explicit U/V example disproves that inference | U/V and the later ten-state component have different scopes |
| Do exact local history summaries identify how occurrences join? | Not in general, even with known operation count | Occurrence joining must be preserved or otherwise identified |
| Can existing equality imply a necessary connection? | Yes, under the stated phase/role observations | The realized history need not be unique |
| Can common phase membership be derived? | Yes, from common parent scope and an actual-change bound | Common phase is weaker than same-event identity |
| Can other relation effects supply that bound? | Yes, under explicit variation or joint-change contracts | Acquisition completeness remains a premise |
| Has physical time or physical dimension opening been identified? | No correspondence theorem has been established | Physical mapping and acquisition remain open |

## 2. Original model, invariant and scope

The first sheet has $F=\{1,2,3,4,5,6\}$; persistent second-sheet labels are $L=\{A,B,C,D,E\}$. Each column $M_h$ of the binary $6\times5$ incidence matrix M is a three-element subset of F.

The original elementary operation $T_h$ keeps h and complements every other column in F. It is admitted exactly when

$$
\sum_{j\ne h}\mathbf 1_{i\in M_j}=2\qquad(i\in F).
$$

### First-sheet invariance and reversibility

Define $C(M)=MM^{\mathsf T}$. On the four complemented columns, each row has two ones. For rows i and j, complementing those columns changes their dot product to

$$
4-2-2+\sum_{k\ne h}M_{ik}M_{jk}
=\sum_{k\ne h}M_{ik}M_{jk}.
$$

The retained-column contribution is unchanged. Therefore

$$
\boxed{C(T_hM)=C(M)}
$$

on every admitted operation, including diagonal entries.

Repeating the same operation restores M and remains admitted. Every admitted operation is its own inverse. A fixed common admitted word is therefore injective on its starting states. Different states cannot merge under the same such word.

Different histories can reach the same complete state. Thereafter the original state-based rule gives them identical permitted future continuation languages.

### The earlier U/V example

$$
U=(124,135,236,456,123),
\qquad
V=(123,145,246,356,123).
$$

Their first-sheet Gram matrices agree. No two columns of U share all three partners; columns 1 and 5 of V do. This defeats an inference from the specified measurement to the whole relation structure; it does not make the measurement numerically incorrect.

There are $\binom63=20$ possible triple columns. Five columns with order ignored and repetition allowed give $\binom{24}{5}=42{,}504$ multisets; five persistently named columns give $20^5=3{,}200{,}000$ ordered states. These are state-space sizes, not new exhaustive verification claims here.

U/V are **not** states of the ten-state component below. Their first-sheet Gram matrix differs from that component's invariant Gram matrix. Results in the two scopes must not be silently transferred.

### The component used by the consolidated continuations

All four continuations use the component generated from

$$
(123,123,123,456,456).
$$

A state name lists the labels whose columns equal 123; all other columns equal 456. Within this component the name specifies the complete matrix:

| Name | Columns A, B, C, D, E |
|---|---|
| ABC | 123, 123, 123, 456, 456 |
| ADE | 123, 456, 456, 123, 123 |
| BCD | 456, 123, 123, 123, 456 |

For a three-label set $X\subset L$,

$$
X\xrightarrow h\{h\}\cup(L\setminus X),\qquad h\in X.
$$

There are ten full states and thirty directed edges. Component membership is a premise of the following history, phase and acquisition theorems.

For distinct labels $i\ne j$, use the existing overlaps

$$
g_{ij}=|M_i\cap M_j|=(M^{\mathsf T}M)_{ij},
\qquad q_{ij}=g_{ij}/3\in\{0,1\}.
$$

Their update is

$$
q_{ij}(T_hM)=
\begin{cases}
1-q_{ij}(M),&h\in\{i,j\},\\
q_{ij}(M),&h\notin\{i,j\}.
\end{cases}
$$

Diagonal overlaps remain 3. Throughout this consolidation, $q=q_{BC}$. Counts of joined fragments use J, avoiding the early source's different q notation.

## 3. Evidence, targets and occurrence identity

Let $\mathcal K(E)$ contain **all** original-rule histories compatible with every stated value, scope, identity, multiplicity, ordering and acquisition condition of evidence E. For target $\tau$, define

$$
V_\tau(E)=\{\tau(\gamma):\gamma\in\mathcal K(E)\}.
$$

| Compatible target values | Interpretation |
|---|---|
| Empty set | Incompatible evidence under the declared model and conditions |
| One value | The selected target is identified |
| More than one value | The target remains unresolved |

An empty compatible set is not an identified zero.

The project's relation-validity error, RVE, concerns treating evidence as if it determined a relation that varies across its compatible realizations. Any deterministic postprocessing of the same evidence, including nonlinear processing, remains identical on that evidence fibre.

These bindings differ:

| Binding | Meaning |
|---|---|
| Common parent scope | Reports concern one specified finite interval |
| Common equality phase | Reports belong to one maximal consecutive q=1 block |
| Common actual occurrence | Reports identify the same particular state or operation occurrence |
| Immediate phase-boundary role | A report concerns the state or edge immediately at phase entry or exit |

Matching full state values does not establish common occurrence. One phase may revisit the same full matrix repeatedly. A necessary AD connection does not by itself prove that two selected external reports share the same actual AD occurrence.

Proof indices mark positions in possible histories. They do not supply timestamps, acquired event identifiers or a physical clock. Reversing a bound history transports all occurrence bindings together; reports may not be independently remapped.

The observation families retain different length information:

| Evidence profile | Information about total operation count N |
|---|---|
| Complete directed-transition histogram | Supplies N by summing multiplicities |
| Justified all-interior equality assertion without enumeration | Need not supply N |
| Selected complete relation variations or change traces | Can leave N unbounded through invisible operations |

These are different inference experiments. Later positive results identify narrower targets under changed observation contracts; they do not resolve every earlier joining or global-history target.

## 4. Local contents do not determine actual joining

Define two five-operation closed excursions based at ABC:

| Excursion | Word | Complete state sequence |
|---|---|---|
| $\mathcal P$ | ADBEC | ABC, ADE, BCD, ABE, CDE, ABC |
| $\mathcal Q$ | ADCEB | ABC, ADE, BCD, ACE, BDE, ABC |

These are abbreviations for executions, not additional elementary operations or the earlier U/V exchange labels.

For a finite history $\gamma$, let $\mathcal H_k(\gamma)$ count every actual contiguous fragment with k transitions, retaining all labels and all $k+1$ full states. Windows do not cross the final-to-initial boundary. $\mathcal H_0$ counts state visits; $\mathcal H_1$ counts full directed transitions.

Compare

$$
W=\mathcal P\mathcal P\mathcal Q\mathcal Q,
\qquad
Z=\mathcal P\mathcal Q\mathcal P\mathcal Q.
$$

Both have 20 operations, the same full ABC boundaries, four occurrences of each operation, and identical state and directed-edge inventories. Nevertheless,

$$
\mathcal H_k(W)=\mathcal H_k(Z)\quad(0\le k\le3),
\qquad
\mathcal H_4(W)\ne\mathcal H_4(Z).
$$

The complete CAD and ADB fragments each occur twice in both histories. The full AD overlap value occurs four times in both. W has a CAD and an ADB fragment sharing the **same actual** AD occurrence, forming CADB. Z has matching values at different occurrences and no such joining.

Let J count actual full CADB and BADC fragments and their complete reverses. Then $J(W)=2$, $J(Z)=0$.

### Complete compatible sets

The directed inventory forces exactly two $\mathcal P$ excursions and two $\mathcal Q$ excursions. Its full rooted, oriented fibre is

$$
\{\mathcal P\mathcal P\mathcal Q\mathcal Q,
\mathcal P\mathcal Q\mathcal P\mathcal Q,
\mathcal P\mathcal Q\mathcal Q\mathcal P,
\mathcal Q\mathcal P\mathcal P\mathcal Q,
\mathcal Q\mathcal P\mathcal Q\mathcal P,
\mathcal Q\mathcal Q\mathcal P\mathcal P\}.
$$

Adding the common complete packet through width three leaves exactly:

| Compatible history | J |
|---|---:|
| $\mathcal P\mathcal P\mathcal Q\mathcal Q$ | 2 |
| $\mathcal P\mathcal Q\mathcal P\mathcal Q$ | 0 |
| $\mathcal Q\mathcal P\mathcal P\mathcal Q$ | 1 |

Width four separates all six inventory-compatible histories. A faithfully bound positive joined-fragment observation can identify the existential target without reconstructing the whole history. Absence and exact multiplicity additionally require adequate coverage.

Whole-history reversal uses one consistent reversal of the entire packet. It must not be replaced by independently reversing selected fragments. Cyclic rebasing is a declared comparison of closed paths, not permission to move actual report occurrences.

### No uniform finite local width for a fixed global target

For $r\ge0$, define

$$
W_r=\mathcal P^{r+2}\mathcal Q\mathcal P^r\mathcal Q,
\qquad
Z_r=(\mathcal P^{r+1}\mathcal Q)^2.
$$

Both have $N_r=10r+20$, identical operation/state/edge inventories and no immediate reversals. Inverses remain permitted by the model.

$$
\boxed{\mathcal H_k(W_r)=\mathcal H_k(Z_r)\quad(0\le k\le5r+3)}
$$

and their first separating width is $5r+4$.

To see this, replacing a $\mathcal P$ block by $\mathcal Q$ changes only the two branch states at offsets three and four. The nearest changed regions are $5r+4$ edges apart in $W_r$ and $5r+9$ apart in $Z_r$. A shorter window meets at most one replacement and has the same total replacement contribution in both periodic backgrounds. Their common prefix and suffix are at least $5r+5$ edges long, so subtracting cyclic seam-crossing windows gives the same actual finite-window counts. At width $5r+4$, the full fragment starting at BDE with word $B\mathcal P^rADC$ occurs once in $W_r$ and never in $Z_r$.

For a separately declared global target, cancel adjacent inverse edges in an analysis copy, remove inverse boundary tails cyclically, and retain the reduced directed-edge cycle up to rotation and full reversal. Let $\mu$ be its primitive repetition multiplicity, with $\mu=0$ for the empty core.

Reduction terminates by length and is confluent: disjoint cancellations commute, and the overlap $ee^{-1}e$ reduces to e either way. The cyclic class is therefore well defined and survives inserted immediate returns.

The two Q-specific BDE-to-ABC edges have unequal cyclic spacings in $W_r$ and equal spacings in $Z_r$. Any proper repetition exponent must divide their count, two. Thus

$$
\boxed{\mu(W_r)=1,\qquad\mu(Z_r)=2.}
$$

For every fixed finite K, choose r with $K\le5r+3$. The complete local packets agree while this same global target differs. Hence no **uniform fixed finite** fragment width identifies $\mu$ over closed histories of unbounded length.

This does not exclude other finite evidence or a width growing with N: $\mathcal H_N$ contains the whole finite history.

### Raw and reduced targets differ

Actual operations remain in the execution after analytical cancellation. AAAABBCC and AABBAACC have equal operation/edge/state inventories and empty reduced cores, but the raw ADE–ABC–ADE turn occurs once versus zero times.

The additional padding family replaces each excursion by $(AA)^r\mathcal P$ or $(AA)^r\mathcal Q$. The two PPQQ/PQPQ arrangements agree through width $2r+3$, first differ at $2r+4$, and retain their distinct reduced cores. Inserted returns can destroy a particular raw contiguous fragment while preserving $\mu$. These targets must not be interchanged.

Here every block has the common prefix $(AA)^rAD$ of length $2r+2$. A window of at most $2r+3$ transitions lies inside one block or crosses a boundary while seeing only that common prefix of the next block. Equal block multiplicities and equal preceding-block multisets at the three internal boundaries give equality of counts. The first longer fragment $C(AA)^rADB$, starting at CDE, separates the two arrangements.

## 5. Existing equality gives a necessary connection

The q=1 states and their original equality-preserving transitions form this tree:

| State | Transitions within q=1 |
|---|---|
| ABC | A to ADE |
| ADE | A to ABC; D to BCD; E to BCE |
| BCD | D to ADE |
| BCE | E to ADE |

This subgraph is selected by an observed relation. Original exits remain admitted wherever the original rule permits them.

### Original boundary-and-interior contract

For one bound finite interval, assume:

- first boundary: $g_{BC}=0,\ g_{DE}=3$;
- last boundary: $g_{BC}=0,\ g_{AE}=3$;
- a nonempty strict interior, every actual occurrence of which has $g_{BC}=3$.

The compatible first states are $\{BDE,CDE\}$; the last states are $\{ABE,ACE\}$. Every pairing is possible. Entry is B or C into ABC; exit is B or C from BCD.

The exact full language is

$$
\boxed{uA(AA\mid DD\mid EE)^*Dv,}
$$

where u and v are the entry/exit labels fixed by the selected endpoint pair.

The proof follows the tree: after entering ABC, A reaches ADE; each completed center-to-leaf return is AA, DD or EE; finally D reaches BCD. Every displayed word is admitted.

At length $4+2m$, there are $3^m$ histories per fixed endpoint pair and $4\cdot3^m$ under the partial endpoint relations. The complete word and N remain unresolved if the evidence supplies the all-interior assertion without enumerating its occurrences.

### Reduced connection versus an actual block

Cancelling adjacent inverse returns reduces the internal word to AD. An actual contiguous block

$$
\boxed{AE^{2k}D,\qquad k\ge0}
$$

is also necessary. Choose the first BCD in the oriented interval and the last ABC preceding it. After A leaves that ABC, another A would revisit it and an earlier D would already reach BCD. Only even E excursions can intervene.

This does not force contiguous AD, a unique block or a chosen external report identity. Whole reversal gives the actual block $DE^{2k}A$.

For an already bound phase satisfying this boundary contract, the first interior transition is a unique A occurrence and the last is a unique D occurrence. Two reports faithfully bound to that same phase **and** the same stated boundary-relative role refer to the same occurrence. The phase and role bindings are not inferred from equal contents.

CAAADB separates reduction from occurrence identity: cancelling different AA pairs leaves the same reduced CADB but can retain the original A at position 2 or at position 4. The first-interior role singles out position 2; reduction alone does not.

### Existing branch readouts

Define

$$
s=g_{AB}+g_{AC},\qquad \delta=g_{AB}-g_{AC}.
$$

In this component, $\delta=0\iff q=1$. Their update follows the original overlap law:

| Operation | $(s',\delta')$ |
|---|---|
| A | $(6-s,-\delta)$ |
| B | $(3-\delta,3-s)$ |
| C | $(3+\delta,s-3)$ |
| D or E | $(s,\delta)$ |

| First state | Last state | Reduced full word | $\delta_-\delta_+/9$ |
|---|---|---|---:|
| CDE | ABE | CADB | +1 |
| CDE | ACE | CADC | -1 |
| BDE | ABE | BADB | -1 |
| BDE | ACE | BADC | +1 |

At these boundaries $s=3$, so $\delta=2g_{AB}-3$. Reading that existing overlap at both correctly bound boundaries identifies agreement of branch signs. Either boundary alone leaves both possibilities. This refines branch values without selecting a branch, reconstructing the middle history or supplying provenance.

## 6. Deriving common phase inside a larger parent scope

For a finite, non-wrapping parent history, let

$$
c=n_B+n_C
=\sum_{r=1}^{N}|q(M_r)-q(M_{r-1})|.
$$

Only B/C toggle q. If K counts maximal nonempty q=1 blocks, including blocks truncated by a boundary, then

$$
\boxed{2K=c+q(M_0)+q(M_N).}
$$

Let e and x count entries and exits. Then $e+x=c$, $e-x=q(M_N)-q(M_0)$, and $K=q(M_0)+e$, proving the formula.

With q=0 at both boundaries, $c=2K$. An actual q=1 observation and justified $c\le3$ force $c=2,K=1$. Every actual equality report bound to that parent scope shares the unique phase.

Common parent-scope membership remains a premise. Common phase membership is derived.

The internal predicates

$$
\{M:q=1,g_{AB}=3\}=\{ABC\},
\qquad
\{M:q=1,g_{BD}=3\}=\{BCD\}
$$

then identify two role states in that unique phase. Their intervening word, read from ABC toward BCD, has the internal language and necessary block of Section 5. This application does not treat the outer parent boundaries as immediate phase boundaries.

### Sharp bound and scope controls

CBECB from CDE to ABE has full states

$$
CDE,\ ABC,\ BDE,\ ACE,\ BCD,\ ABE
$$

and q values $0,1,0,0,1,0$. It has c=4, both role reports, and no A or D. Thus allowing four critical changes breaks the inference under this profile.

CADB and CBECB have identical first and last complete transition records. Receiving those two records does not establish c=2. Even a received count used as a lower bound requires verified distinct actual events.

DBEDB has states CDE, ABD, BCE, ADE, BCD, ABE and q values $0,0,1,1,1,0$. It has one phase and the older DE/AE relations at the parent endpoints, but no A. Those endpoints are not the immediate boundaries required by Section 5.

For outside parent boundaries, equality throughout the entire nonempty strict interior is equivalent to c=2 **and** the first and last actual operations being B/C. Exact c=2 alone places one phase somewhere inside the parent.

| Evidence with outside boundaries and an actual equality occurrence | Phase-count conclusion |
|---|---|
| Upper bound c≤2 or c≤3 | K=1 |
| Upper bound c≤4 or c≤5 | K may be 1 or 2 |
| Exact c=2k, k≥1 | K=k |
| Exact c=0, or exact odd c | Incompatible |

More generally an integer upper bound c≤U gives $K\in\{1,\ldots,\lfloor U/2\rfloor\}$; all values occur through $(CC)^K$. Exact K above one does not assign individual reports to phases.

## 7. Other existing relation effects supply the count or bound

Define the complete variation of an existing normalized overlap:

$$
v_{ij}=\sum_{r=1}^{N}|q_{ij}(M_r)-q_{ij}(M_{r-1})|.
$$

The original edge law gives

$$
\boxed{v_{ij}=n_i+n_j.}
$$

An admitted ii or jj return contributes two changes to $v_{ij}$, even though its net endpoint change is zero. An immediate return in another label contributes zero to this selected variation. The variation is a history quantity; its definition does not demonstrate that the current state stores it.

### Two separately acquired variations: a sufficient bound

$$
v_{BE}+v_{CE}=c+2n_E\ge c.
$$

With the outside q=0 boundaries, an actual q=1 report and complete variation evidence $v_{BE}+v_{CE}\le3$, it follows that

$$
\boxed{c=2,\quad K=1,\quad n_E=0.}
$$

The absence of E is a conclusion about histories compatible with this evidence, not a change to the original rule. With actual ABC/BCD reports, the necessary block specializes to an actual contiguous AD or DA.

For every $m\ge0$, $CA^{2m+1}DB$ from CDE to ABE has $v_{BE}=v_{CE}=1$, c=2 and $N=4+2m$. The selected evidence is fixed while N is unbounded.

The E-only history has the same full endpoints and the same two variation values, but c=0. The actual equality-occurrence premise is therefore necessary. The two role reports remain necessary for the stronger connection conclusion.

Other valid upper bounds need not be useful for the same target. For example $v_{AB}+v_{AC}=c+2n_A$ is at least four in the one-phase ABC/BCD passage, because A must occur.

### Three separately acquired variations: exact reconstruction

$$
\boxed{
c=v_{AB}-v_{AD}+v_{CD}
=(n_A+n_B)-(n_A+n_D)+(n_C+n_D).
}
$$

The three variations must cover the same actual scope and identities. Individual changes need not be paired across channels. Here “separately acquired” does not mean probabilistically independent.

A conservative version is

$$
c\le U_{AB}-L_{AD}+U_{CD}
$$

when the positively signed variations have justified upper bounds and the subtracted variation a justified lower bound. Arbitrary incomplete received-event counts cannot replace these premises.

### Complete atomic joint changes: another exact route

For $X=(q_{AB},q_{AC})$, the XOR change masks are:

| Primitive operation | Mask |
|---|---|
| A | 11 |
| B | 10 |
| C | 01 |
| D or E | 00 |

A complete joint change trace retains every actual X change and removes only consecutive identical readings. It identifies c as the number of 10 or 01 masks. For c alone, a complete multiset of correctly bound atomic masks suffices; an ordering is extra information.

In this component

$$
q_{BC}=1\oplus q_{AB}\oplus q_{AC}.
$$

The derived binary readout is the same equality relation up to complement. The existing difference $\delta=g_{AB}-g_{AC}$ has magnitude-three jumps on B/C, magnitude zero or six on A, and zero on D/E. Its complete change trace also identifies c.

The family $CA(EE)^mDB$ has c=2 for every m. Its complete X trace is $(1,0),(1,1),(0,0),(1,0)$, and its complete delta trace is $3,0,3$, while $N=4+2m$.

### Separate complete channels are not automatically aligned

ADDA and BBCC both start and end at ABC and have length four. Each separate AB and AC change sequence is $1,0,1$, but c is 0 versus 4.

With a C prefix and suffix, CADDAC and CBBCCC both have full CDE boundaries, length six, ABC reports at positions 1 and 5, and identical complete separate change sequences:

| Quantity | CADDAC | CBBCCC |
|---|---|---|
| AB changes | 1, 0, 1 | 1, 0, 1 |
| AC changes | 0, 1, 0, 1, 0 | 0, 1, 0, 1, 0 |
| c | 2 | 6 |
| Equality phases | 1 | 3 |
| Interior reports share a phase | Yes | No |

Likewise A and BDCE from ABC to ADE have the same net joint change 11 and the same separate changes, but c=0 versus 2. A net difference must not be interpreted as one primitive effect.

Even a complete joint trace can be insufficient with the wrong channels: for AB/CD, AA and BB from ABC have the same full endpoints and joint trace but c=0 versus 2. CAAADB and CBBADB give a same-length passage-scale version with c=2 versus 4.

## 8. Exact history family under three fixed variation values

Use the stronger profile:

- full boundary states CDE and ABE, read in that direction;
- $v_{AB}=v_{AD}=v_{CD}=2$;
- actual internal ABC and BCD reports, with no supplied order.

Exact reconstruction gives c=2 and one phase. The connection requires A and D, while $n_A+n_D=2$. Hence

$$
\boxed{n_A=n_B=n_C=n_D=1,}
$$

with $n_E$ unbounded.

The complete compatible language is

$$
\boxed{
(EE)^*CA(EE)^*DB(EE)^*
\quad\text{or}\quad
E(EE)^*BD(EE)^*ACE(EE)^*.
}
$$

The unique A and D lie between the role reports. Outside the phase only E can remain, apart from its critical entry and exit. E alternates the outside states CDE and ABE. An even prefix permits C entry into ABC, followed by $A(EE)^*D$, B exit and an even suffix. An odd prefix permits B entry into BCD, followed by $D(EE)^*A$, C exit and an odd suffix. Every displayed word satisfies the original rule and evidence, proving necessity and sufficiency.

At $N=4+2m$, the two families contain respectively

$$
\binom{m+2}{2}\quad\text{and}\quad\binom{m+1}{2}
$$

words, with the second zero at m=0. Therefore

$$
\boxed{\#\{\text{compatible histories at }N=4+2m\}=(m+1)^2.}
$$

The counts at lengths 4, 6, 8, 10 and 12 are 1, 4, 9, 16 and 25. At length six the words are CADBEE, CAEEDB, EBDACE and EECADB.

These are combinatorial counts, not probabilities. This narrower profile is different from the earlier equality theorem's $3^m$ per-endpoint count. Both internal role orders remain possible, and N is not determined by the fixed variation values.

## 9. Universal classification of selected overlap channels

There are nine off-diagonal overlap channels other than BC, hence 512 selected channel sets. The following classification concerns universal sufficiency over histories of the declared component. Particular packets can identify a target with less evidence.

| Universal capability | Condition in this five-label model | Minimum non-BC channels | Qualifying sets |
|---|---|---:|---:|
| Finite bound on c from complete observations | B and C each have an incident selected overlap | 2 | 392 |
| Exact c from complete atomic joint changes | B and C are connected in the selected-overlap graph | 2 | 362 |
| Exact c from complete aggregate variations | $e_B+e_C$ is in the unsigned incidence row span | 3 | 256 |

The minimum exact joint pairs are AB/AC, BD/CD and BE/CE. There are nine minimum upper-bound pairs. The six other pairs also detect noncritical effects.

For aggregates, let H be the unsigned selected-channel incidence matrix and n the operation-count vector. Then $v=Hn$. Row-span membership makes $c=(e_B+e_C)^{\mathsf T}n$ a linear combination of v.

If membership fails, choose an integer z with $Hz=0$ but $(e_B+e_C)^{\mathsf T}z\ne0$. Its positive and negative parts are realized by even AA/BB/CC returns at ABC and even DD/EE returns during a common A-out/A-back excursion to ADE. The two actual histories have identical full endpoints and selected aggregates but different c. Thus nonlinear postprocessing of the same aggregates cannot universally recover c either.

In this five-label setting, aggregate recovery occurs when B/C lie in one non-bipartite component or on opposite sides of one bipartite component. The six minimum triples are odd three-edge paths from B to C, such as B–A–D–C.

No nonnegative linear combination of non-BC variations equals c universally: each term includes an unwanted label whose nonnegative coefficient cannot cancel. Appropriately weighted nonnegative combinations can give upper bounds: the combined coefficient of each of $n_B$ and $n_C$ must be at least one. Exact universal aggregate reconstruction requires subtraction.

The two-channel target-specific result in Section 7 uses extra phase-existence premises and a small bound. It does not contradict three-channel universal minimality or impose a universal physical sensor minimum.

## 10. Observation limits and decisive counterexamples

### Phase identity does not follow from matching snapshots

CAAC and CCCC have the same full CDE boundaries and length four. Their full states at positions 0, 1, 3 and 4 agree: CDE, ABC, ABC, CDE. Their critical counts are 2 and 4. The two ABC reports share one phase in CAAC and belong to different phases in CCCC. Even in CAAC they are distinct occurrences.

CAACCC and CCCAAC have length six, c=4, two phases, identical operation counts, state counts and directed-edge inventories, and ABC at report positions 1 and 3. Those reports share a phase only in the first. Appending $(CC)^{k-2}$ gives the same distinction at every exact phase count $k\ge2$.

### An exact sparse-snapshot family

At ABC, the complete set of two-step returns is AA, BB and CC. Only AA preserves q throughout. Therefore the profile realized by

$$
C(AA\mid BB\mid CC)^mADB
$$

from CDE to ABE has exactly $3^m$ compatible histories when its length $4+2m$ and full snapshots are specified at:

- 0: CDE;
- $1,3,\ldots,1+2m$: ABC;
- $2m+2,2m+3,2m+4$: ADE, BCD, ABE.

One history has equality throughout the strict interior. If j gaps use BB/CC, then c=2+2j, K=1+j, with multiplicity $\binom mj2^j$.

This same-length ambiguity does not make every sparse packet inconclusive. An exact two-operation ABC-to-BCD gap permits only AD; an exact two-operation ADE return permits only AA, DD or EE. Those profiles exclude hidden equality exits.

### Unbounded missing effects in an unconstrained gap

Every full state permits a closed return with two critical operations: BB when B is enabled; otherwise CC when C is enabled; at ADE, ABBA.

Suppose a compatible finite snapshot packet has an internal gap allowing arbitrarily many unreported operations, without an adjacency, operation-budget, fixed-inventory or complete-change constraint that prevents insertion. Repeating the appropriate return r times adds 2r to c while restoring the exact full matrix.

Old report occurrences are preserved by an order-preserving embedding: occurrences after insertion are shifted by the insertion length, and inserted occurrences receive fresh identities. Reports sharing an old occurrence continue to share it; distinct old occurrences remain distinct.

Every deterministic function of the retained packet, including nonlinear functions of all its complete matrices, remains identical. The compatible c is unbounded.

This theorem does not apply to a zero-length scope with one boundary occurrence, a tight gap bound, a protected contiguous fragment filling the gap or complete change evidence. It is a limit of the stated evidence and model, not a proof that the physical phenomenon has no other relations.

### Exact criterion for a complete readout-change trace

Let f be a current-state readout. A complete change trace keeps every actual change of f and removes only consecutive repetitions. Sparse samples do not meet that definition.

For evidence consisting of a trace $(a_0,\ldots,a_k)$ and boundary restrictions, with no additional operation budget or gap constraint, form product nodes $(i,s)$ only when $f(s)=a_i$. Starts lie at layer 0 and ends at layer k. Invisible transitions remain at i; visible transitions must produce $a_{i+1}$ and advance to $i+1$.

Retain only nodes reachable from a permitted start and able to reach a permitted end. Correlated endpoint pairs must remain paired, through separate cases or a pair tag; independently combining marginal endpoint sets can introduce forbidden histories.

For a compatible packet:

$$
\boxed{
c\text{ is unbounded}
\iff
\text{there is a feasible same-layer B/C edge}.
}
$$

Such an edge and its inverse can be inserted repeatedly without advancing the trace. If none exists, every critical operation advances the trace, so c is at most its number of changes. A finite count-augmented product then gives the exact possible counts.

The criterion is packet-specific: an invisible critical edge outside the feasible product does not make this packet unbounded. A finite count range need not be a singleton, and an incompatible packet is not an identified c=0.

### One phase does not make every parent interior equal

CAEEDB and CADBEE have the same full endpoints, length six, exact per-label counts, complete delta trace $3,0,3$ and c=2. Only the first has equality throughout the entire strict interior. The second exits earlier and then performs an outside EE return.

This complements DBEDB: neither count acquisition nor phase uniqueness silently supplies immediate phase-boundary roles.

## 11. What the current state and the physical interpretation do not yet supply

A positive accumulated count cannot be a single-valued current-state potential increasing by one on every critical edge. The admitted inverse would also have to increase it by one, yielding $0=2$ around the return.

The same full current M also has the same allowed futures under the bare rule. If $P_M$ are admitted prefixes ending at M and $F_M$ admitted suffixes starting there, every concatenation is allowed. For a prefix target a and suffix-only observation b,

$$
\{(a(p),b(f)):p\in P_M,f\in F_M\}
=a(P_M)\times b(F_M).
$$

This is a factorization of possibility sets, not probabilistic independence. Cross-boundary evidence can restrict the product; a suffix-only observation cannot independently select a past that the bare common-state rule leaves possible.

The acquire-and-infer results retain these evidence requirements:

- one common parent scope and persistent identities;
- complete selected variations, or justified bounds in the stated directions;
- faithful actual multiplicities, with omissions and duplication addressed;
- atomic cross-channel occurrence binding where joint masks are used.

Completeness of a received packet is not proved by its contents alone. Defining a history quantity or an analysis counter does not establish that the physical system generated and preserved it.

### Time as consequence

Under the stated boundary, role and small-count conditions, the established implication is:

$$
\begin{gathered}
\text{specified observations of existing relation effects}\\
\Longrightarrow\ c\le3\ \Longrightarrow\ c=2,\ K=1\\
\Longrightarrow\ \text{common phase and necessary internal connection}.
\end{gathered}
$$

The observation contract can leave the realized path and N unresolved. The infinite fixed-evidence families demonstrate this directly. Counts, variation, phase number, proof indices, local width and reduced-core repetition have not been identified with physical time or calibrated duration.

These are necessary-content results for completed histories compatible with evidence. They do not select the next operation, guarantee eventual exit or introduce an irreversible chronological arrow.

### Dimension terminology and open questions

The project's dimension-opening question concerns relations exceeding the plane or framework of a specified description, not another ordinary spatial coordinate. The formulas here are functions of the declared matrix or its histories. Their introduction alone establishes no physical dimension opening.

M is sufficient for the original state-based rule. Its completeness for the physical phenomenon has not been established.

| Open question | What would have to be established |
|---|---|
| Acquisition of relational evidence | An existing consequence or mechanism justifying actual variation coverage, multiplicity and scope binding |
| Arbitrary shared-occurrence identification | Evidence identifying the particular occurrence shared by reports, beyond common values or common phase |
| Operation generation or selection | How the realized operation, or the admission rule itself, follows from the intended phenomenon |
| Physical time correspondence | A justified mapping from relational consequences to the proposed time concept |
| Intrinsic direction | A mechanism-derived direction compatible with the intended interpretation, without assuming it |
| Physical extraparadoxon correspondence | Observable consequences linking this mathematical model to that phenomenon |

These questions remain open. The checkpoint supplies exact positive conditions, exact failures and reproducible model results from which they can be pursued.

## 12. Verification, provenance and reproduction

The existing evidence is preserved below without merging the five programs into one. Each is a standalone standard-library program; concatenating them would collide on global names and entry points.

| Evidence ID | Verified object | Recorded coverage |
|---|---|---|
| E1 | Local summaries, joining and reduced-history targets | Exact inventory fibre 6; short-packet fibre 3; general family r=0…12; proofs supply the all-r claim |
| E2 | Equality-tree connection | Four all-length language products, each 8 states/40 label edges; 39,364 explicit histories through length 20 |
| E3 | Phase-count and coverage inference | 98,410 histories of lengths 0–8; 2,688 eligible report pairs; six all-length phase products of 90 states each |
| E4 | Acquisition and exact three-value family | All 512 channel sets; 256 aggregate counterexamples; 30 joint collisions; all-length language product 73 states/365 transitions |
| E5 | General complete-readout criterion | Ten complete-trace cases, closed-return insertion at all ten states, exact classifiers and boundary controls |

Every checker reconstructs the original ten-state component and its thirty directed transitions. E3's 35,514 outside-to-outside subset includes six empty histories, which do not meet the positive report premises. E4 also records 10,930 histories through length six and 1,240 exact-family members through length 32.

Counts describe different objects and overlapping experiments. They must not be added as independent physical observations or unique test cases. Finite enumerations verify their declared ranges; the proofs and exhausted finite products support the corresponding all-length statements.

For consolidation, the canonical source documents, recorded results and embedded programs were checked for identity and consistency. Earlier exhaustive results are preserved as recorded; this document does not present them as newly executed repository CI, physical measurements or proof-assistant certification.

### Repository-readiness reproduction

For repository preparation on 15 December 2026, all five programs were extracted from this checkpoint and executed separately in fresh local directories with CPython 3.12.16 on Linux, using `-I` with assertions enabled. Every process exited with status 0, emitted no stderr and reported PASS. All five regenerated JSON outputs matched the embedded recorded outputs byte for byte, including the SHA-256 values in Section 13.

The repository formatting pass changes the prose math delimiters to GitHub's documented Markdown syntax. The five program sources and five recorded JSON outputs retain their original bytes. This local reproduction is separate from the subsequent pull request's hosted CI.

### Reproduction

Use Python 3.10 or later with assertions enabled, without optimization mode. No repository checkout, external input data, network access or third-party package is required.

Extract each named Python block and its expected JSON from the evidence appendices. Run the program into a **fresh** output filename, for example:

~~~sh
python relation_effect_acquisition_check.py > reproduced_acquisition.json
cmp relation_effect_acquisition_results.json reproduced_acquisition.json
~~~

The manifest binds the embedded UTF-8 bytes with LF line endings. A tool that changes line endings can change byte hashes. The programs are preserved separately and have no dependency on assembly drafts, caches, storage receipts or the other checkers.

### Pinned conceptual sources

The model results apply the complete-compatible-history and target-relative distinction in [Relation-preserving discrimination, sections 8.2–8.3](https://github.com/HKati/pulse-release-gates-0.1/blob/20d1f8871e57260f592d66ba503c5c8874d697cf/docs/PULSEMECH_RELATION_PRESERVING_DISCRIMINATION_v0.md), and the fixed-identity and pairing requirements in the [M1–M3 definition contract](https://github.com/HKati/pulse-release-gates-0.1/blob/20d1f8871e57260f592d66ba503c5c8874d697cf/docs/PULSEMECH_PARADOX_M1_M3_DEFINITION_CONTRACT_v0_2.md).

The [Time as Consequence note](https://github.com/HKati/pulse-release-gates-0.1/blob/20d1f8871e57260f592d66ba503c5c8874d697cf/docs/time_as_consequence_v0_1.md) supplies a non-normative research framing, not a proved physical correspondence.

All three links are pinned to revision 20d1f8871e57260f592d66ba503c5c8874d697cf. They are not claims about the current branch head. The four local checkpoints and the supplementary proof source are identified by their exact filenames and hashes below; local preservation does not assert repository merge status.

## 13. Source and artifact identity

This is a new consolidated document. The four source checkpoints and the supplementary proof source retain their own identities. The table records their original bytes; they are not required as external runtime inputs.

| Source | Exact filename | UTF-8 bytes | SHA-256 |
|---|---|---:|---|
| S1 | PULSEMECH_EXTRAPARADOX_ORDER_SENSITIVE_SHARED_CONTEXT_v0.md | 64480 | `6786bc1537f756a2fa3c8a12376f9b4bc25d2e6db7b75c3f94e643c5fcd99568` |
| S2 | PULSEMECH_EXTRAPARADOX_EQUALITY_PHASE_AND_NECESSARY_CONNECTION_v0.md | 58979 | `5ce9abd9bf28663626b26df2614e6fb550f5528a722cd3135517f40d8ab50b19` |
| S3 | PULSEMECH_EXTRAPARADOX_RELATION_EFFECT_COVERAGE_AND_PHASE_BINDING_v0.md | 57378 | `fa2f6b348f8b496bb3d7ac8978446e42bf08907ccbf5c9004ebf94f6981c5844` |
| S4 | PULSEMECH_EXTRAPARADOX_ACQUISITION_FROM_EXISTING_RELATIONS_v0.md | 119090 | `197444ff75f93c09672be87f286ce8163f0d79f785278e5323ab7eae6bae8b9e` |
| S5 | acquisition_invisible_proofs.md | 9355 | `b03f79a5dcc46e89029959f786529080e3dbf2478dd14d21b03775602b2fb6db` |

The embedded manifest binds every checker and its corresponding recorded result to the evidence ID used in Section 12. Extract the programs individually; do not concatenate them. The original source documents are identified for provenance, while the definitions, arguments and all reproduction code needed for this consolidated checkpoint are included here.

<details>
<summary>Reproduction manifest — source identities and recorded coverage</summary>

````json
{
  "document": "PULSEMECH_EXTRAPARADOX_RELATIONAL_EVIDENCE_AND_TIME_SYNTHESIS_v0.md",
  "date": "2026-12-15",
  "evidence_policy": "Original recorded outputs retained byte-for-byte; repository-readiness reproduction regenerated all five outputs identically in separate local Python processes. This is not a repository CI or physical measurement result.",
  "recommended_runtime": "Python 3.10 or later; standard library only; assertions enabled; do not use -O.",
  "entries": [
    {
      "evidence_id": "E1",
      "source_id": "S1",
      "title": "Order-sensitive shared contexts",
      "source_document": {
        "filename": "PULSEMECH_EXTRAPARADOX_ORDER_SENSITIVE_SHARED_CONTEXT_v0.md",
        "bytes": 64480,
        "sha256": "6786bc1537f756a2fa3c8a12376f9b4bc25d2e6db7b75c3f94e643c5fcd99568"
      },
      "checker": {
        "filename": "order_sensitive_shared_context_check.py",
        "bytes": 15924,
        "sha256": "e1f639e68003f384aeaabbe05209e95530e9d9967464df6258bdb86585b4f19d"
      },
      "recorded_result": {
        "filename": "order_sensitive_shared_context_results.json",
        "bytes": 20274,
        "sha256": "956a891f2f66cba5a1b9c39faee0e220571f4793206f6f9ce8af7f2508557fdd"
      },
      "recorded_status": "PASS",
      "recorded_metrics": {
        "conjugating_connector_controls": 20,
        "directed_edges": 30,
        "exact_inventory_fibre": 6,
        "exact_short_packet_fibre": 3,
        "half_period_rebase_reversal_cases": 4160,
        "immediate_return_insertions": 126,
        "no_return_family_instances": 13,
        "no_return_family_r_range": [
          0,
          12
        ],
        "padding_family_instances": 9,
        "padding_r_range": [
          0,
          8
        ],
        "raw_rebase_reversal_cases": 80,
        "reversal_fibres": {
          "inventory": 12,
          "short_packet": 6,
          "short_reversal_classes": 3
        },
        "states": 10
      },
      "self_contained_stdlib_program": true,
      "external_runtime_file_or_network_dependency": false,
      "assertions_required": true
    },
    {
      "evidence_id": "E2",
      "source_id": "S2",
      "title": "Equality phase and necessary connection",
      "source_document": {
        "filename": "PULSEMECH_EXTRAPARADOX_EQUALITY_PHASE_AND_NECESSARY_CONNECTION_v0.md",
        "bytes": 58979,
        "sha256": "5ce9abd9bf28663626b26df2614e6fb550f5528a722cd3135517f40d8ab50b19"
      },
      "checker": {
        "filename": "equality_phase_connection_check.py",
        "bytes": 16116,
        "sha256": "80c6a34a5b3470218e115c28a5d0e54a552346d6e78cd9f81d89d105b389c0af"
      },
      "recorded_result": {
        "filename": "equality_phase_connection_results.json",
        "bytes": 16402,
        "sha256": "8344dbd6c877783438dcef3be067415903ca4aa528c1df61a5845c9f480586ad"
      },
      "recorded_status": "PASS",
      "recorded_metrics": {
        "boundary_language_products": [
          {
            "acceptance_mismatch_reachable": false,
            "checked_label_edges": 40,
            "length_bound_used": false,
            "reachable_product_states": 8,
            "source": "BDE",
            "target": "ABE"
          },
          {
            "acceptance_mismatch_reachable": false,
            "checked_label_edges": 40,
            "length_bound_used": false,
            "reachable_product_states": 8,
            "source": "BDE",
            "target": "ACE"
          },
          {
            "acceptance_mismatch_reachable": false,
            "checked_label_edges": 40,
            "length_bound_used": false,
            "reachable_product_states": 8,
            "source": "CDE",
            "target": "ABE"
          },
          {
            "acceptance_mismatch_reachable": false,
            "checked_label_edges": 40,
            "length_bound_used": false,
            "reachable_product_states": 8,
            "source": "CDE",
            "target": "ACE"
          }
        ],
        "common_labeled_state_pair_steps": 180,
        "directed_edges": 30,
        "dynamic_count_lengths": [
          0,
          24
        ],
        "equal_column_pair_stars": 10,
        "explicit_histories_through_length_20": 39364,
        "states": 10
      },
      "self_contained_stdlib_program": true,
      "external_runtime_file_or_network_dependency": false,
      "assertions_required": true
    },
    {
      "evidence_id": "E3",
      "source_id": "S3",
      "title": "Relation-effect coverage and phase binding",
      "source_document": {
        "filename": "PULSEMECH_EXTRAPARADOX_RELATION_EFFECT_COVERAGE_AND_PHASE_BINDING_v0.md",
        "bytes": 57378,
        "sha256": "fa2f6b348f8b496bb3d7ac8978446e42bf08907ccbf5c9004ebf94f6981c5844"
      },
      "checker": {
        "filename": "relation_effect_coverage_check.py",
        "bytes": 13233,
        "sha256": "b034c5aeda6b81b1861ad8b9d71563769f732016e8c63cb07afe28070c994939"
      },
      "recorded_result": {
        "filename": "relation_effect_coverage_results.json",
        "bytes": 18240,
        "sha256": "b99e3a9c2ac1c7ac7b5ca63ff1defcaedd40c689f7b83a77c487f5d9b7b43110"
      },
      "recorded_status": "PASS",
      "recorded_metrics": {
        "all_length_products": [
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "ABD"
          },
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "ABE"
          },
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "ACD"
          },
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "ACE"
          },
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "BDE"
          },
          {
            "compatible_terminal_states": 6,
            "history_length_cutoff": null,
            "reachable_product_states": 90,
            "source": "CDE"
          }
        ],
        "bounded_checks": {
          "all_histories": 98410,
          "eligible_report_pairs": 2688,
          "maximum_length": 8,
          "outside_to_outside_histories": 35514
        },
        "directed_edges": 30,
        "multiphase_counterexample_k_range": [
          2,
          9
        ],
        "sparse_family_instances": 9841,
        "sparse_family_m_range": [
          0,
          8
        ],
        "states": 10
      },
      "self_contained_stdlib_program": true,
      "external_runtime_file_or_network_dependency": false,
      "assertions_required": true
    },
    {
      "evidence_id": "E4",
      "source_id": "S4",
      "title": "Acquisition from existing relations",
      "source_document": {
        "filename": "PULSEMECH_EXTRAPARADOX_ACQUISITION_FROM_EXISTING_RELATIONS_v0.md",
        "bytes": 119090,
        "sha256": "197444ff75f93c09672be87f286ce8163f0d79f785278e5323ab7eae6bae8b9e"
      },
      "checker": {
        "filename": "relation_effect_acquisition_check.py",
        "bytes": 23143,
        "sha256": "f43e9b0903142da99b4629c893f145c5841398fc1798b276bb26ab527c158eff"
      },
      "recorded_result": {
        "filename": "relation_effect_acquisition_results.json",
        "bytes": 68513,
        "sha256": "2b258b1dc7e2d5eb904d546a73a82a36d4b989a35a577a0833ff369f77e3329f"
      },
      "recorded_status": "PASS",
      "recorded_metrics": {
        "aggregate_nonidentification_witnesses": 256,
        "all_length_language_cutoff": null,
        "all_length_language_product_edges": 365,
        "all_length_language_product_states": 73,
        "bounded_history_checks": {
          "histories": 10930,
          "maximum_length": 6
        },
        "bounded_nonexact_joint_witnesses": 30,
        "channel_subsets": 512,
        "closed_returns_at_states": 10,
        "directed_edges": 30,
        "exact_aggregate_channel_sets": 256,
        "exact_joint_channel_sets": 362,
        "explicit_language_family_instances": 1240,
        "explicit_language_max_length": 32,
        "finite_upper_bound_channel_sets": 392,
        "states": 10
      },
      "self_contained_stdlib_program": true,
      "external_runtime_file_or_network_dependency": false,
      "assertions_required": true
    },
    {
      "evidence_id": "E5",
      "source_id": "S5",
      "title": "Invisible returns and the complete-readout criterion",
      "source_document": {
        "filename": "acquisition_invisible_proofs.md",
        "bytes": 9355,
        "sha256": "b03f79a5dcc46e89029959f786529080e3dbf2478dd14d21b03775602b2fb6db"
      },
      "checker": {
        "filename": "acquisition_invisible_check.py",
        "bytes": 12335,
        "sha256": "81afe45af6aeb331baa475a57069e80d101e6856d435fd8faf2d119ad4d1fe75"
      },
      "recorded_result": {
        "filename": "acquisition_invisible_results.json",
        "bytes": 10661,
        "sha256": "b4ad473e8f4fff428a70e7ce131956dbf094b7b52220bc3be1b790cda85bc2a8"
      },
      "recorded_status": "PASS",
      "recorded_metrics": {
        "closed_return_insertion_states": 10,
        "complete_trace_case_outcomes": {
          "all_critical_visible_but_count_not_identified": "bounded_ambiguous",
          "constant_readout": "unbounded",
          "delta_change_trace": "identified",
          "equality_change_trace": "identified",
          "full_state_trace": "identified",
          "hidden_edge_not_feasible_for_packet": "identified",
          "incompatible_full_trace": "incompatible",
          "joint_AB_AC_change_trace": "identified",
          "same_readout_hidden_edge_feasible": "unbounded",
          "single_overlap_AB_constant": "unbounded"
        },
        "complete_trace_cases": 10,
        "directed_edges": 30,
        "family_m_range": [
          0,
          8
        ],
        "fixed_trace_unknown_length_instances": 9,
        "phase_anchor_ablation": {
          "critical_count": 2,
          "inside": "CAEEDB",
          "outside_suffix": "CADBEE",
          "same_complete_delta_trace": [
            3,
            0,
            3
          ],
          "same_exact_operation_counts": {
            "A": 1,
            "B": 1,
            "C": 1,
            "D": 1,
            "E": 2
          },
          "same_full_endpoints": [
            "CDE",
            "ABE"
          ]
        },
        "states": 10
      },
      "self_contained_stdlib_program": true,
      "external_runtime_file_or_network_dependency": false,
      "assertions_required": true
    }
  ],
  "initial_consolidation_checks": [
    "source-document bytes and SHA-256 verified",
    "all five checker sources compiled for syntax without execution",
    "all five recorded result objects parsed and PASS status checked",
    "all ten embedded artifacts extracted and compared byte-for-byte"
  ],
  "repository_readiness_checks": {
    "date": "2026-12-15",
    "repository_base_commit": "ac085d22f0b38ff8f7ae64367082c571e5002d0b",
    "python": "CPython 3.12.16",
    "platform": "Linux x86_64",
    "execution_options": [
      "-I"
    ],
    "assertions_enabled": true,
    "separate_fresh_execution_directories": true,
    "all_five_programs_passed": true,
    "all_five_outputs_byte_identical": true,
    "all_ten_embedded_artifacts_unchanged": true,
    "prose_math_uses_documented_github_delimiters": true,
    "hosted_ci_result_claimed": false
  }
}
````

</details>

## Evidence E1: Order-sensitive shared contexts

The program and output below are the audited standalone source and its previously recorded result, preserved without changes.

<details>
<summary>order_sensitive_shared_context_check.py — complete source</summary>

**UTF-8 bytes:** 15924  
**SHA-256:** `e1f639e68003f384aeaabbe05209e95530e9d9967464df6258bdb86585b4f19d`

<!-- artifact-begin: order_sensitive_shared_context_check.py -->
````python
#!/usr/bin/env python3
"""Exact shared-context checks under the unchanged two-sheet operation.

No external packages. All history windows are actual linear windows unless
explicitly labelled as analysis controls. Return reduction is an analysis
target, never an update to the original state or operation rule.
"""
from collections import Counter, deque
from functools import lru_cache
import json

LABELS = "ABCDE"
FULL = frozenset(range(1, 7))


def parse(text):
    return tuple(frozenset(map(int, col)) for col in text.split())


def admissible(m, h):
    return all(sum(i in col for j, col in enumerate(m) if j != h) == 2
               for i in FULL)


def step(m, h):
    assert admissible(m, h)
    return tuple(col if j == h else FULL - col for j, col in enumerate(m))


def gram(m):
    return tuple(tuple(sum(i in col and j in col for col in m)
                       for j in sorted(FULL)) for i in sorted(FULL))


def component(start):
    todo, graph = [start], {}
    while todo:
        m = todo.pop()
        if m in graph:
            continue
        graph[m] = {LABELS[h]: step(m, h) for h in range(5) if admissible(m, h)}
        todo.extend(graph[m].values())
    return graph


def name(m):
    first = frozenset((1, 2, 3))
    assert all(col in (first, FULL - first) for col in m)
    return "".join(label for label, col in zip(LABELS, m) if col == first)


def walk(graph, start, word):
    states = [start]
    for label in word:
        states.append(graph[states[-1]][label])
    return tuple(states)


def trace(graph, start, word):
    return tuple(map(name, walk(graph, start, word)))


def windows(states, word, k):
    assert len(states) == len(word) + 1 and 0 <= k <= len(word)
    return Counter((states[i:i+k+1], word[i:i+k])
                   for i in range(len(word) - k + 1))


def packet(states, word, max_k):
    return tuple(tuple(sorted(windows(states, word, k).items()))
                 for k in range(max_k + 1))


def orientation_free_packet(states, word, max_k):
    return tuple(sorted((packet(states, word, max_k),
                         packet(states[::-1], word[::-1], max_k))))


def reverse_fragment(fragment):
    states, word = fragment
    return states[::-1], word[::-1]


def edge_path(states, word):
    return tuple(zip(states, word, states[1:]))


def inverse(edge):
    a, label, b = edge
    return b, label, a


def cyclic_core(states, word):
    assert states[0] == states[-1]
    reduced = []
    for edge in edge_path(states, word):
        if reduced and reduced[-1] == inverse(edge):
            reduced.pop()
        else:
            reduced.append(edge)
    while len(reduced) >= 2 and reduced[0] == inverse(reduced[-1]):
        reduced = reduced[1:-1]
    if not reduced:
        return ()
    forward = tuple(reduced)
    backward = tuple(inverse(e) for e in reversed(reduced))
    return min(seq[i:] + seq[:i]
               for seq in (forward, backward) for i in range(len(seq)))


def repetition(core):
    if not core:
        return {"length": 0, "least_period": 0, "multiplicity": 0}
    n = len(core)
    p = next(p for p in range(1, n + 1)
             if n % p == 0 and core == core[:p] * (n // p))
    return {"length": n, "least_period": p, "multiplicity": n // p}


def rows(counter):
    return [{"states": list(states), "word": word, "count": count}
            for (states, word), count in sorted(counter.items())]


def inventory_histories(graph, start, inventory):
    edges = tuple(sorted(inventory))
    indices = {edge: i for i, edge in enumerate(edges)}
    initial = tuple(inventory[edge] for edge in edges)

    @lru_cache(None)
    def consume(state, remaining):
        if not any(remaining):
            return ("",) if state == start else ()
        result = []
        for label, target in sorted(graph[state].items()):
            idx = indices.get((state, label, target))
            if idx is not None and remaining[idx]:
                rest = list(remaining)
                rest[idx] -= 1
                result.extend(label + suffix for suffix in consume(target, tuple(rest)))
        return tuple(result)

    return consume(start, initial)


def shortest(graph, start, target):
    todo, seen = deque([(start, "")]), {start}
    while todo:
        state, word = todo.popleft()
        if state == target:
            return word
        for label, nxt in sorted(graph[state].items()):
            if nxt not in seen:
                seen.add(nxt)
                todo.append((nxt, word + label))
    raise AssertionError("Disconnected component")


def main():
    initial = parse("123 123 123 456 456")
    full_graph = component(initial)
    assert len(full_graph) == 10
    assert sum(map(len, full_graph.values())) == 30
    assert len({name(m) for m in full_graph}) == 10
    for m, exits in full_graph.items():
        assert "".join(sorted(exits)) == name(m)
        for label, nxt in exits.items():
            assert full_graph[nxt][label] == m
            assert gram(m) == gram(nxt) == gram(initial)
    graph = {name(m): {h: name(t) for h, t in exits.items()}
             for m, exits in full_graph.items()}
    start = "ABC"

    def run(word, base=start):
        return walk(graph, base, word)

    P, Q = "ADBEC", "ADCEB"
    assert run(P) == ("ABC", "ADE", "BCD", "ABE", "CDE", "ABC")
    assert run(Q) == ("ABC", "ADE", "BCD", "ACE", "BDE", "ABC")
    words = (P + P + Q + Q, P + Q + P + Q)
    paths = tuple(map(run, words))
    inventory = Counter(edge_path(paths[0], words[0]))
    assert inventory == Counter(edge_path(paths[1], words[1]))
    assert Counter(paths[0]) == Counter(paths[1])
    assert Counter(words[0]) == Counter(words[1]) == Counter(dict.fromkeys(LABELS, 4))
    assert packet(paths[0], words[0], 3) == packet(paths[1], words[1], 3)
    assert windows(paths[0], words[0], 4) != windows(paths[1], words[1], 4)

    pp = (("CDE", "ABC", "ADE", "BCD", "ABE"), "CADB")
    qq = (("BDE", "ABC", "ADE", "BCD", "ACE"), "BADC")
    patterns = {pp, qq, reverse_fragment(pp), reverse_fragment(qq)}

    def q_count(states, word):
        counts = windows(states, word, 4)
        return sum(counts[pattern] for pattern in patterns)

    assert [q_count(s, w) for s, w in zip(paths, words)] == [2, 0]
    four = [windows(s, w, 4) for s, w in zip(paths, words)]
    diffs = [{"states": list(key[0]), "word": key[1],
              "PPQQ": four[0][key], "PQPQ": four[1][key]}
             for key in sorted(four[0].keys() | four[1].keys())
             if four[0][key] != four[1][key]]
    assert len(diffs) == 4
    cad = (("CDE", "ABC", "ADE", "BCD"), "CAD")
    adb = (("ABC", "ADE", "BCD", "ABE"), "ADB")
    binding = []
    for states, word in zip(paths, words):
        def starts(fragment):
            fs, fw = fragment
            return [i for i in range(len(word) - len(fw) + 1)
                    if (states[i:i+len(fs)], word[i:i+len(fw)]) == fragment]
        left, right = starts(cad), starts(adb)
        shared = sorted({i+1 for i in left}.intersection(right))
        assert len(left) == len(right) == 2
        binding.append({"CAD_starts_one_based": [i+1 for i in left],
                        "ADB_starts_one_based": [i+1 for i in right],
                        "actual_shared_AD_start_one_based": [i+1 for i in shared]})
    assert [len(row["actual_shared_AD_start_one_based"]) for row in binding] == [1, 0]

    fibre = inventory_histories(graph, start, inventory)
    assert len(fibre) == len(set(fibre)) == 6
    def blocks(word):
        return "".join({P: "P", Q: "Q"}[word[i:i+5]] for i in range(0, len(word), 5))
    assert sorted(map(blocks, fibre)) == ["PPQQ", "PQPQ", "PQQP", "QPPQ", "QPQP", "QQPP"]
    short_packet = packet(paths[0], words[0], 3)
    short_fibre = tuple(w for w in fibre if packet(run(w), w, 3) == short_packet)
    assert sorted(map(blocks, short_fibre)) == ["PPQQ", "PQPQ", "QPPQ"]
    assert sorted(q_count(run(w), w) for w in short_fibre) == [0, 1, 2]
    assert len({packet(run(w), w, 4) for w in fibre}) == 6
    both_directions = set(fibre) | {w[::-1] for w in fibre}
    assert len(both_directions) == 12
    free_short = orientation_free_packet(paths[0], words[0], 3)
    free_fibre = [w for w in both_directions
                  if orientation_free_packet(run(w), w, 3) == free_short]
    assert len(free_fibre) == 6
    assert len({orientation_free_packet(run(w), w, 4) for w in both_directions}) == 6

    cores = [cyclic_core(s, w) for s, w in zip(paths, words)]
    assert cores[0] != cores[1]
    assert [repetition(c)["multiplicity"] for c in cores] == [1, 2]
    assert len(cyclic_core(run(P), P)) == 5
    assert cyclic_core(run(P+Q), P+Q) == cyclic_core(run(Q+P), Q+P)
    rebase_counts, spikes, connectors = [], 0, 0
    for j, (states, word) in enumerate(zip(paths, words)):
        counts = []
        for shift in range(len(word)):
            rotated = word[shift:] + word[:shift]
            for oriented in (rotated, rotated[::-1]):
                s = run(oriented, states[shift])
                assert cyclic_core(s, oriented) == cores[j]
                count = q_count(s, oriented)
                assert bool(count) == (j == 0)
                counts.append(count)
        rebase_counts.append({"cases": len(counts), "raw_q_min": min(counts), "raw_q_max": max(counts)})
        for i, state in enumerate(states):
            for label in graph[state]:
                enlarged = word[:i] + label*2 + word[i:]
                assert cyclic_core(run(enlarged), enlarged) == cores[j]
                spikes += 1
        for other in sorted(graph):
            connector = shortest(graph, other, start)
            joined = connector + word + connector[::-1]
            assert cyclic_core(run(joined, other), joined) == cores[j]
            connectors += 1
    assert (sum(row["cases"] for row in rebase_counts), spikes, connectors) == (80, 126, 20)

    family = []
    for r in range(13):
        pair = (P*(r+2) + Q + P*r + Q, (P*(r+1) + Q)*2)
        states = tuple(map(run, pair))
        n, first_difference = 10*r+20, 5*r+4
        assert all(len(w) == n and s[0] == s[-1] == start for s, w in zip(states, pair))
        assert Counter(pair[0]) == Counter(pair[1])
        assert Counter(states[0]) == Counter(states[1])
        assert Counter(edge_path(states[0], pair[0])) == Counter(edge_path(states[1], pair[1]))
        for k in range(first_difference + 1):
            assert (windows(states[0], pair[0], k) == windows(states[1], pair[1], k)) == (k < first_difference)
        motif = "B" + P*r + "ADC"
        fragment = (run(motif, "BDE"), motif)
        assert fragment[0][-1] == "ACE"
        counts = [windows(s, w, first_difference)[fragment]
                  + windows(s, w, first_difference)[reverse_fragment(fragment)]
                  for s, w in zip(states, pair)]
        assert counts == [1, 0]
        reps = [repetition(cyclic_core(s, w)) for s, w in zip(states, pair)]
        assert [rep["multiplicity"] for rep in reps] == [1, 2]
        for s, w in zip(states, pair):
            assert all(s[(i-1) % n] != s[(i+1) % n] for i in range(n))
        for which, (s, w) in enumerate(zip(states, pair)):
            for shift in range(n):
                rotation = w[shift:] + w[:shift]
                for oriented in (rotation, rotation[::-1]):
                    t = run(oriented, s[shift])
                    half = n//2
                    has_half_period = (oriented[:half] == oriented[half:]
                                       and t[:half+1] == t[half:])
                    assert has_half_period == bool(which)
        family.append({"r": r, "length": n, "equal_window_widths": [0, first_difference-1],
                       "first_differing_width": first_difference,
                       "separating_actual_fragment_word": motif, "counts_including_reverse": counts,
                       "reduced_core_repetitions": reps,
                       "no_immediate_reversals": True,
                       "half_period_rebase_reversal_cases": 4*n})

    padding = []
    for r in range(9):
        pr, qr = "AA"*r+P, "AA"*r+Q
        pair = (pr+pr+qr+qr, pr+qr+pr+qr)
        states = tuple(map(run, pair))
        width = 2*r+4
        assert all(windows(states[0], pair[0], k) == windows(states[1], pair[1], k)
                   for k in range(width))
        motif = "C"+"AA"*r+"ADB"
        fragment = (run(motif, "CDE"), motif)
        assert [windows(s, w, width)[fragment] for s, w in zip(states, pair)] == [1, 0]
        assert [cyclic_core(s, w) for s, w in zip(states, pair)] == cores
        padding.append({"r": r, "length": len(pair[0]), "first_differing_width": width,
                        "raw_four_window_q": [q_count(s, w) for s, w in zip(states, pair)],
                        "fixed_core_multiplicities": [1, 2]})
    assert padding[1]["raw_four_window_q"] == [0, 0]
    control_words = ("AAAABBCC", "AABBAACC")
    controls = tuple(map(run, control_words))
    assert Counter(edge_path(controls[0], control_words[0])) == Counter(edge_path(controls[1], control_words[1]))
    assert Counter(controls[0]) == Counter(controls[1])
    assert all(not cyclic_core(s, w) for s, w in zip(controls, control_words))
    turn = (("ADE", "ABC", "ADE"), "AA")
    assert [windows(s, w, 2)[turn] for s, w in zip(controls, control_words)] == [1, 0]

    result = {
        "status": "PASS",
        "scope": "Original ten-state component; exact complete linear-window histograms; general theorems proved separately in the report.",
        "original_rule_modified": False, "physical_clock_or_record_added": False,
        "component": {"full_states": 10, "directed_edges": 30, "gram_invariant_all_edges": True,
                      "every_original_inverse_retained": True},
        "P": {"word": P, "states": list(run(P))}, "Q": {"word": Q, "states": list(run(Q))},
        "histories": [{"blocks": b, "word": w, "states": list(s),
                       "raw_q": q_count(s,w), "reduced_core": repetition(c)}
                      for b,w,s,c in zip(("PPQQ","PQPQ"),words,paths,cores)],
        "common_operation_counts": dict(sorted(Counter(words[0]).items())),
        "common_full_state_visit_counts": {m: Counter(paths[0])[m] for m in sorted(graph)},
        "common_directed_edges": [{"source": a,"operation": h,"target": b,"count": c}
                                  for (a,h,b),c in sorted(inventory.items())],
        "common_window_histograms_0_through_3": {str(k): rows(windows(paths[0],words[0],k)) for k in range(4)},
        "four_window_differences": diffs, "shared_AD_binding": binding,
        "exact_inventory_fibre": [{"blocks": blocks(w), "raw_q": q_count(run(w),w),
                                   "same_short_packet": w in short_fibre} for w in sorted(fibre)],
        "exact_inventory_fibre_size": len(fibre), "exact_short_packet_fibre_size": len(short_fibre),
        "whole_packet_reversal_fibre_sizes": {"inventory": 12,"short_packet": 6,"short_reversal_classes": 3},
        "distinct_four_window_signatures_in_inventory_fibre": 6,
        "raw_rebase_reversal_controls": rebase_counts,
        "return_invariance_finite_controls": {"single_hh_insertions": spikes,"conjugating_connectors": connectors,
                                              "PQ_QP_same_core": True,"nontrivial_five_cycle_retained": True},
        "no_immediate_return_family": family, "AA_padding_controls": padding,
        "return_reduction_not_neutral_for_all_raw_targets": {"words": list(control_words),
                                                           "both_cores_empty": True,"ADE_ABC_ADE_counts": [1,0]},
        "future_boundary": "The two histories end at the same complete M. The original state-based rule therefore gives identical future continuation languages; no history target is stored by this construction."
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
````
<!-- artifact-end: order_sensitive_shared_context_check.py -->

</details>

<details>
<summary>order_sensitive_shared_context_results.json — full recorded result</summary>

**UTF-8 bytes:** 20274  
**SHA-256:** `956a891f2f66cba5a1b9c39faee0e220571f4793206f6f9ce8af7f2508557fdd`

<!-- artifact-begin: order_sensitive_shared_context_results.json -->
````json
{
  "AA_padding_controls": [
    {
      "first_differing_width": 4,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 20,
      "r": 0,
      "raw_four_window_q": [
        2,
        0
      ]
    },
    {
      "first_differing_width": 6,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 28,
      "r": 1,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 8,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 36,
      "r": 2,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 10,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 44,
      "r": 3,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 12,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 52,
      "r": 4,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 14,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 60,
      "r": 5,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 16,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 68,
      "r": 6,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 18,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 76,
      "r": 7,
      "raw_four_window_q": [
        0,
        0
      ]
    },
    {
      "first_differing_width": 20,
      "fixed_core_multiplicities": [
        1,
        2
      ],
      "length": 84,
      "r": 8,
      "raw_four_window_q": [
        0,
        0
      ]
    }
  ],
  "P": {
    "states": [
      "ABC",
      "ADE",
      "BCD",
      "ABE",
      "CDE",
      "ABC"
    ],
    "word": "ADBEC"
  },
  "Q": {
    "states": [
      "ABC",
      "ADE",
      "BCD",
      "ACE",
      "BDE",
      "ABC"
    ],
    "word": "ADCEB"
  },
  "common_directed_edges": [
    {
      "count": 4,
      "operation": "A",
      "source": "ABC",
      "target": "ADE"
    },
    {
      "count": 2,
      "operation": "E",
      "source": "ABE",
      "target": "CDE"
    },
    {
      "count": 2,
      "operation": "E",
      "source": "ACE",
      "target": "BDE"
    },
    {
      "count": 4,
      "operation": "D",
      "source": "ADE",
      "target": "BCD"
    },
    {
      "count": 2,
      "operation": "B",
      "source": "BCD",
      "target": "ABE"
    },
    {
      "count": 2,
      "operation": "C",
      "source": "BCD",
      "target": "ACE"
    },
    {
      "count": 2,
      "operation": "B",
      "source": "BDE",
      "target": "ABC"
    },
    {
      "count": 2,
      "operation": "C",
      "source": "CDE",
      "target": "ABC"
    }
  ],
  "common_full_state_visit_counts": {
    "ABC": 5,
    "ABD": 0,
    "ABE": 2,
    "ACD": 0,
    "ACE": 2,
    "ADE": 4,
    "BCD": 4,
    "BCE": 0,
    "BDE": 2,
    "CDE": 2
  },
  "common_operation_counts": {
    "A": 4,
    "B": 4,
    "C": 4,
    "D": 4,
    "E": 4
  },
  "common_window_histograms_0_through_3": {
    "0": [
      {
        "count": 5,
        "states": [
          "ABC"
        ],
        "word": ""
      },
      {
        "count": 2,
        "states": [
          "ABE"
        ],
        "word": ""
      },
      {
        "count": 2,
        "states": [
          "ACE"
        ],
        "word": ""
      },
      {
        "count": 4,
        "states": [
          "ADE"
        ],
        "word": ""
      },
      {
        "count": 4,
        "states": [
          "BCD"
        ],
        "word": ""
      },
      {
        "count": 2,
        "states": [
          "BDE"
        ],
        "word": ""
      },
      {
        "count": 2,
        "states": [
          "CDE"
        ],
        "word": ""
      }
    ],
    "1": [
      {
        "count": 4,
        "states": [
          "ABC",
          "ADE"
        ],
        "word": "A"
      },
      {
        "count": 2,
        "states": [
          "ABE",
          "CDE"
        ],
        "word": "E"
      },
      {
        "count": 2,
        "states": [
          "ACE",
          "BDE"
        ],
        "word": "E"
      },
      {
        "count": 4,
        "states": [
          "ADE",
          "BCD"
        ],
        "word": "D"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ABE"
        ],
        "word": "B"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ACE"
        ],
        "word": "C"
      },
      {
        "count": 2,
        "states": [
          "BDE",
          "ABC"
        ],
        "word": "B"
      },
      {
        "count": 2,
        "states": [
          "CDE",
          "ABC"
        ],
        "word": "C"
      }
    ],
    "2": [
      {
        "count": 4,
        "states": [
          "ABC",
          "ADE",
          "BCD"
        ],
        "word": "AD"
      },
      {
        "count": 2,
        "states": [
          "ABE",
          "CDE",
          "ABC"
        ],
        "word": "EC"
      },
      {
        "count": 2,
        "states": [
          "ACE",
          "BDE",
          "ABC"
        ],
        "word": "EB"
      },
      {
        "count": 2,
        "states": [
          "ADE",
          "BCD",
          "ABE"
        ],
        "word": "DB"
      },
      {
        "count": 2,
        "states": [
          "ADE",
          "BCD",
          "ACE"
        ],
        "word": "DC"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ABE",
          "CDE"
        ],
        "word": "BE"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ACE",
          "BDE"
        ],
        "word": "CE"
      },
      {
        "count": 1,
        "states": [
          "BDE",
          "ABC",
          "ADE"
        ],
        "word": "BA"
      },
      {
        "count": 2,
        "states": [
          "CDE",
          "ABC",
          "ADE"
        ],
        "word": "CA"
      }
    ],
    "3": [
      {
        "count": 2,
        "states": [
          "ABC",
          "ADE",
          "BCD",
          "ABE"
        ],
        "word": "ADB"
      },
      {
        "count": 2,
        "states": [
          "ABC",
          "ADE",
          "BCD",
          "ACE"
        ],
        "word": "ADC"
      },
      {
        "count": 2,
        "states": [
          "ABE",
          "CDE",
          "ABC",
          "ADE"
        ],
        "word": "ECA"
      },
      {
        "count": 1,
        "states": [
          "ACE",
          "BDE",
          "ABC",
          "ADE"
        ],
        "word": "EBA"
      },
      {
        "count": 2,
        "states": [
          "ADE",
          "BCD",
          "ABE",
          "CDE"
        ],
        "word": "DBE"
      },
      {
        "count": 2,
        "states": [
          "ADE",
          "BCD",
          "ACE",
          "BDE"
        ],
        "word": "DCE"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ABE",
          "CDE",
          "ABC"
        ],
        "word": "BEC"
      },
      {
        "count": 2,
        "states": [
          "BCD",
          "ACE",
          "BDE",
          "ABC"
        ],
        "word": "CEB"
      },
      {
        "count": 1,
        "states": [
          "BDE",
          "ABC",
          "ADE",
          "BCD"
        ],
        "word": "BAD"
      },
      {
        "count": 2,
        "states": [
          "CDE",
          "ABC",
          "ADE",
          "BCD"
        ],
        "word": "CAD"
      }
    ]
  },
  "component": {
    "directed_edges": 30,
    "every_original_inverse_retained": true,
    "full_states": 10,
    "gram_invariant_all_edges": true
  },
  "distinct_four_window_signatures_in_inventory_fibre": 6,
  "exact_inventory_fibre": [
    {
      "blocks": "PPQQ",
      "raw_q": 2,
      "same_short_packet": true
    },
    {
      "blocks": "PQPQ",
      "raw_q": 0,
      "same_short_packet": true
    },
    {
      "blocks": "PQQP",
      "raw_q": 1,
      "same_short_packet": false
    },
    {
      "blocks": "QPPQ",
      "raw_q": 1,
      "same_short_packet": true
    },
    {
      "blocks": "QPQP",
      "raw_q": 0,
      "same_short_packet": false
    },
    {
      "blocks": "QQPP",
      "raw_q": 2,
      "same_short_packet": false
    }
  ],
  "exact_inventory_fibre_size": 6,
  "exact_short_packet_fibre_size": 3,
  "four_window_differences": [
    {
      "PPQQ": 0,
      "PQPQ": 1,
      "states": [
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "BADB"
    },
    {
      "PPQQ": 1,
      "PQPQ": 0,
      "states": [
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE"
      ],
      "word": "BADC"
    },
    {
      "PPQQ": 1,
      "PQPQ": 0,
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
      "PPQQ": 1,
      "PQPQ": 2,
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE"
      ],
      "word": "CADC"
    }
  ],
  "future_boundary": "The two histories end at the same complete M. The original state-based rule therefore gives identical future continuation languages; no history target is stored by this construction.",
  "histories": [
    {
      "blocks": "PPQQ",
      "raw_q": 2,
      "reduced_core": {
        "least_period": 20,
        "length": 20,
        "multiplicity": 1
      },
      "states": [
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE",
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE",
        "BDE",
        "ABC"
      ],
      "word": "ADBECADBECADCEBADCEB"
    },
    {
      "blocks": "PQPQ",
      "raw_q": 0,
      "reduced_core": {
        "least_period": 10,
        "length": 20,
        "multiplicity": 2
      },
      "states": [
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE",
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE",
        "BDE",
        "ABC"
      ],
      "word": "ADBECADCEBADBECADCEB"
    }
  ],
  "no_immediate_return_family": [
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        3
      ],
      "first_differing_width": 4,
      "half_period_rebase_reversal_cases": 80,
      "length": 20,
      "no_immediate_reversals": true,
      "r": 0,
      "reduced_core_repetitions": [
        {
          "least_period": 20,
          "length": 20,
          "multiplicity": 1
        },
        {
          "least_period": 10,
          "length": 20,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        8
      ],
      "first_differing_width": 9,
      "half_period_rebase_reversal_cases": 120,
      "length": 30,
      "no_immediate_reversals": true,
      "r": 1,
      "reduced_core_repetitions": [
        {
          "least_period": 30,
          "length": 30,
          "multiplicity": 1
        },
        {
          "least_period": 15,
          "length": 30,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        13
      ],
      "first_differing_width": 14,
      "half_period_rebase_reversal_cases": 160,
      "length": 40,
      "no_immediate_reversals": true,
      "r": 2,
      "reduced_core_repetitions": [
        {
          "least_period": 40,
          "length": 40,
          "multiplicity": 1
        },
        {
          "least_period": 20,
          "length": 40,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        18
      ],
      "first_differing_width": 19,
      "half_period_rebase_reversal_cases": 200,
      "length": 50,
      "no_immediate_reversals": true,
      "r": 3,
      "reduced_core_repetitions": [
        {
          "least_period": 50,
          "length": 50,
          "multiplicity": 1
        },
        {
          "least_period": 25,
          "length": 50,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        23
      ],
      "first_differing_width": 24,
      "half_period_rebase_reversal_cases": 240,
      "length": 60,
      "no_immediate_reversals": true,
      "r": 4,
      "reduced_core_repetitions": [
        {
          "least_period": 60,
          "length": 60,
          "multiplicity": 1
        },
        {
          "least_period": 30,
          "length": 60,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        28
      ],
      "first_differing_width": 29,
      "half_period_rebase_reversal_cases": 280,
      "length": 70,
      "no_immediate_reversals": true,
      "r": 5,
      "reduced_core_repetitions": [
        {
          "least_period": 70,
          "length": 70,
          "multiplicity": 1
        },
        {
          "least_period": 35,
          "length": 70,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        33
      ],
      "first_differing_width": 34,
      "half_period_rebase_reversal_cases": 320,
      "length": 80,
      "no_immediate_reversals": true,
      "r": 6,
      "reduced_core_repetitions": [
        {
          "least_period": 80,
          "length": 80,
          "multiplicity": 1
        },
        {
          "least_period": 40,
          "length": 80,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        38
      ],
      "first_differing_width": 39,
      "half_period_rebase_reversal_cases": 360,
      "length": 90,
      "no_immediate_reversals": true,
      "r": 7,
      "reduced_core_repetitions": [
        {
          "least_period": 90,
          "length": 90,
          "multiplicity": 1
        },
        {
          "least_period": 45,
          "length": 90,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        43
      ],
      "first_differing_width": 44,
      "half_period_rebase_reversal_cases": 400,
      "length": 100,
      "no_immediate_reversals": true,
      "r": 8,
      "reduced_core_repetitions": [
        {
          "least_period": 100,
          "length": 100,
          "multiplicity": 1
        },
        {
          "least_period": 50,
          "length": 100,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        48
      ],
      "first_differing_width": 49,
      "half_period_rebase_reversal_cases": 440,
      "length": 110,
      "no_immediate_reversals": true,
      "r": 9,
      "reduced_core_repetitions": [
        {
          "least_period": 110,
          "length": 110,
          "multiplicity": 1
        },
        {
          "least_period": 55,
          "length": 110,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        53
      ],
      "first_differing_width": 54,
      "half_period_rebase_reversal_cases": 480,
      "length": 120,
      "no_immediate_reversals": true,
      "r": 10,
      "reduced_core_repetitions": [
        {
          "least_period": 120,
          "length": 120,
          "multiplicity": 1
        },
        {
          "least_period": 60,
          "length": 120,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        58
      ],
      "first_differing_width": 59,
      "half_period_rebase_reversal_cases": 520,
      "length": 130,
      "no_immediate_reversals": true,
      "r": 11,
      "reduced_core_repetitions": [
        {
          "least_period": 130,
          "length": 130,
          "multiplicity": 1
        },
        {
          "least_period": 65,
          "length": 130,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADC"
    },
    {
      "counts_including_reverse": [
        1,
        0
      ],
      "equal_window_widths": [
        0,
        63
      ],
      "first_differing_width": 64,
      "half_period_rebase_reversal_cases": 560,
      "length": 140,
      "no_immediate_reversals": true,
      "r": 12,
      "reduced_core_repetitions": [
        {
          "least_period": 140,
          "length": 140,
          "multiplicity": 1
        },
        {
          "least_period": 70,
          "length": 140,
          "multiplicity": 2
        }
      ],
      "separating_actual_fragment_word": "BADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADBECADC"
    }
  ],
  "original_rule_modified": false,
  "physical_clock_or_record_added": false,
  "raw_rebase_reversal_controls": [
    {
      "cases": 40,
      "raw_q_max": 2,
      "raw_q_min": 1
    },
    {
      "cases": 40,
      "raw_q_max": 0,
      "raw_q_min": 0
    }
  ],
  "return_invariance_finite_controls": {
    "PQ_QP_same_core": true,
    "conjugating_connectors": 20,
    "nontrivial_five_cycle_retained": true,
    "single_hh_insertions": 126
  },
  "return_reduction_not_neutral_for_all_raw_targets": {
    "ADE_ABC_ADE_counts": [
      1,
      0
    ],
    "both_cores_empty": true,
    "words": [
      "AAAABBCC",
      "AABBAACC"
    ]
  },
  "scope": "Original ten-state component; exact complete linear-window histograms; general theorems proved separately in the report.",
  "shared_AD_binding": [
    {
      "ADB_starts_one_based": [
        1,
        6
      ],
      "CAD_starts_one_based": [
        5,
        10
      ],
      "actual_shared_AD_start_one_based": [
        6
      ]
    },
    {
      "ADB_starts_one_based": [
        1,
        11
      ],
      "CAD_starts_one_based": [
        5,
        15
      ],
      "actual_shared_AD_start_one_based": []
    }
  ],
  "status": "PASS",
  "whole_packet_reversal_fibre_sizes": {
    "inventory": 12,
    "short_packet": 6,
    "short_reversal_classes": 3
  }
}
````
<!-- artifact-end: order_sensitive_shared_context_results.json -->

</details>

## Evidence E2: Equality phase and necessary connection

The program and output below are the audited standalone source and its previously recorded result, preserved without changes.

<details>
<summary>equality_phase_connection_check.py — complete source</summary>

**UTF-8 bytes:** 16116  
**SHA-256:** `80c6a34a5b3470218e115c28a5d0e54a552346d6e78cd9f81d89d105b389c0af`

<!-- artifact-begin: equality_phase_connection_check.py -->
````python
#!/usr/bin/env python3
"""Existing partner equality and necessary connections: exact reproduction.

Original rule only. A nonempty, fully covered equality phase is an observation
predicate, never a new transition rule. Analysis reduction preserves a chosen
path value and does not identify surviving actual event occurrences.
"""
from collections import Counter, deque
from itertools import combinations, product
from functools import lru_cache
import json
import re

LABELS = "ABCDE"
FULL = (1 << 6) - 1
FIRST = 7


def enabled(m, h):
    j = LABELS.index(h)
    return all(sum((c >> i) & 1 for k, c in enumerate(m) if k != j) == 2
               for i in range(6))


def apply(m, h):
    assert enabled(m, h)
    return tuple(c if LABELS[j] == h else FULL ^ c for j, c in enumerate(m))


def component(seed):
    todo, graph = [seed], {}
    while todo:
        m = todo.pop()
        if m in graph:
            continue
        graph[m] = {h: apply(m, h) for h in LABELS if enabled(m, h)}
        todo.extend(graph[m].values())
    return graph


def name(m):
    assert all(c in (FIRST, FULL ^ FIRST) for c in m)
    return "".join(h for h, c in zip(LABELS, m) if c == FIRST)


def gram(m):
    return tuple(tuple(sum(((c >> i) & 1) * ((c >> j) & 1) for c in m)
                       for j in range(6)) for i in range(6))


def overlap(m, a, b):
    return (m[LABELS.index(a)] & m[LABELS.index(b)]).bit_count()


def walk(graph, source, word):
    states = [source]
    for h in word:
        states.append(graph[states[-1]][h])
    return tuple(states)


def reduce_word(word):
    out = []
    for h in word:
        if out and out[-1] == h:
            out.pop()
        else:
            out.append(h)
    return "".join(out)


@lru_cache(None)
def all_reduction_provenances(tokens):
    successors = []
    for i in range(len(tokens) - 1):
        if tokens[i][0] == tokens[i+1][0]:
            successors.append(tokens[:i] + tokens[i+2:])
    if not successors:
        return frozenset((tokens,))
    return frozenset(out for nxt in successors for out in all_reduction_provenances(nxt))


def observation_automaton(graph, zero, source, target):
    # START can enter only the equality set. This enforces nonempty interior.
    start, accept = "START", "ACCEPT"
    transitions = {start: {h: t for h, t in graph[source].items() if t in zero}, accept: {}}
    for state in sorted(zero):
        transitions[state] = {}
        for h, nxt in graph[state].items():
            if nxt in zero:
                transitions[state][h] = nxt
            elif nxt == target:
                transitions[state][h] = accept
    return transitions, start, accept


def expression_nfa(u, v):
    # Independently build u A (AA|DD|EE)* D v, preserving the D alternatives.
    nfa = {i: {} for i in range(8)}
    def add(a, h, b):
        nfa[a].setdefault(h, set()).add(b)
    add(0, u, 1)
    add(1, "A", 2)
    for h, mid in (("A", 3), ("D", 4), ("E", 5)):
        add(2, h, mid)
        add(mid, h, 2)
    add(2, "D", 6)
    add(6, v, 7)
    return nfa, frozenset((0,)), 7


def exact_language_equivalence(dfa, dstart, daccept, nfa, nstart, naccept):
    # Exhaust the finite product of the original observation DFA and NFA subsets.
    todo = deque([((dstart, nstart), "")])
    seen = {(dstart, nstart)}
    edges = 0
    while todo:
        (d, ns), witness = todo.popleft()
        assert (d == daccept) == (naccept in ns), ("Language mismatch", witness)
        for h in LABELS:
            dn = dfa.get(d, {}).get(h)
            nn = frozenset(t for q in ns for t in nfa[q].get(h, ()))
            pair = (dn, nn)
            edges += 1
            if pair not in seen:
                seen.add(pair)
                todo.append((pair, witness+h))
    return {"reachable_product_states": len(seen), "checked_label_edges": edges,
            "acceptance_mismatch_reachable": False, "length_bound_used": False}


def word_counts(dfa, start, accept, bound):
    counts, current = [], Counter({start: 1})
    for n in range(bound+1):
        counts.append(current[accept])
        nxt = Counter()
        for state, count in current.items():
            for target in dfa[state].values():
                nxt[target] += count
        current = nxt
    return counts


def main():
    seed = (FIRST, FIRST, FIRST, FULL ^ FIRST, FULL ^ FIRST)
    full_graph = component(seed)
    states = {name(m): m for m in full_graph}
    graph = {name(m): {h: name(t) for h, t in row.items()} for m, row in full_graph.items()}
    assert len(graph) == 10 and sum(map(len, graph.values())) == 30
    assert all(set(graph[s]) == set(s) for s in graph)

    def g(s, a, b):
        return overlap(states[s], a, b)

    def delta(s):
        return g(s, "A", "B") - g(s, "A", "C")

    for s, row in graph.items():
        for h, t in row.items():
            assert graph[t][h] == s
            assert gram(states[s]) == gram(states[t]) == gram(seed)
            for a, b in combinations(LABELS, 2):
                expected = 3-g(s,a,b) if h in (a,b) else g(s,a,b)
                assert g(t,a,b) == expected
            total, diff = g(s,"A","B")+g(s,"A","C"), delta(s)
            expected = {"A": (6-total,-diff), "B": (3-diff,3-total),
                        "C": (3+diff,total-3), "D": (total,diff), "E": (total,diff)}[h]
            assert expected == (g(t,"A","B")+g(t,"A","C"), delta(t))

    zero = {s for s in graph if g(s,"B","C") == 3}
    assert zero == {s for s in graph if delta(s) == 0} == {"ABC","ADE","BCD","BCE"}
    zero_graph = {s: {h:t for h,t in sorted(graph[s].items()) if t in zero} for s in sorted(zero)}
    assert zero_graph == {"ABC":{"A":"ADE"}, "ADE":{"A":"ABC","D":"BCD","E":"BCE"},
                          "BCD":{"D":"ADE"}, "BCE":{"E":"ADE"}}
    pair_stars = []
    for a,b in combinations(LABELS,2):
        center = "".join(h for h in LABELS if h not in (a,b))
        leaves = {"".join(sorted(a+b+h)):h for h in LABELS if h not in (a,b)}
        eq = {s for s in graph if g(s,a,b)==3}
        assert eq == {center} | set(leaves)
        inside = {s:{h:t for h,t in graph[s].items() if t in eq} for s in eq}
        assert inside[center] == {h:s for s,h in leaves.items()}
        assert all(inside[s] == {h:center} for s,h in leaves.items())
        pair_stars.append({"equal_columns":a+b,"center":center,"leaves":dict(sorted(leaves.items()))})

    # The readout is derived from existing overlaps, not a new model state.
    readouts = [{"state":s,"g_AB":g(s,"A","B"),"g_AC":g(s,"A","C"),
                 "g_BC":g(s,"B","C"),"delta":delta(s),
                 "role_code":[g(s,"A","D")//3,g(s,"A","E")//3]}
                for s in sorted(graph)]
    assert len({(delta(s),g(s,"A","D"),g(s,"A","E")) for s in graph}) == 10
    left = {"CDE":"C","BDE":"B"}
    right = {"ABE":"B","ACE":"C"}
    observed_left = {s for s in graph if g(s,"B","C")==0 and g(s,"D","E")==3}
    observed_right = {s for s in graph if g(s,"B","C")==0 and g(s,"A","E")==3}
    assert observed_left==set(left) and observed_right==set(right)
    all_finite_count = 0
    boundary_rows = []
    for source,u in sorted(left.items()):
        for target,v in sorted(right.items()):
            dfa, ds, da = observation_automaton(graph,zero,source,target)
            nfa, ns, na = expression_nfa(u,v)
            equivalence = exact_language_equivalence(dfa,ds,da,nfa,ns,na)
            count_list = word_counts(dfa,ds,da,24)
            for n,count in enumerate(count_list):
                expected = 3**((n-4)//2) if n>=4 and n%2==0 else 0
                assert count == expected
            finite_checked = 0
            for m in range(9):
                for loops in product("ADE",repeat=m):
                    word = u+"A"+"".join(h*2 for h in loops)+"D"+v
                    path = walk(graph,source,word)
                    assert path[-1] == target and path[1:-1]
                    assert all(s in zero for s in path[1:-1])
                    assert reduce_word(word) == u+"AD"+v
                    counts = Counter(word)
                    assert counts["A"]%2 == counts["D"]%2 == 1 and counts["E"]%2==0
                    assert counts["B"]+counts["C"]==2
                    assert word[1]=="A" and word[-2]=="D" and len(word)>=4
                    assert path[1]=="ABC" and path[2]=="ADE"
                    assert path[-3]=="ADE" and path[-2]=="BCD"
                    # Actual contiguous A E^(2k) D witness, not a fabricated AD.
                    first_target = next(i for i,s in enumerate(path) if s=="BCD")
                    last_source = max(i for i in range(first_target) if path[i]=="ABC")
                    actual_block = word[last_source:first_target]
                    assert re.fullmatch(r"A(?:EE)*D",actual_block)
                    # Reverse reading admits the inverse reduced route.
                    assert walk(graph,target,word[::-1]) == path[::-1]
                    assert reduce_word(word[::-1]) == (u+"AD"+v)[::-1]
                    finite_checked += 1
            all_finite_count += finite_checked
            boundary_rows.append({"source":source,"target":target,
                "expression":u+"A(AA|DD|EE)*D"+v,"reduced_word":u+"AD"+v,
                "joint_branch_value":delta(source)*delta(target)//9,
                "boundary_g_AB":[g(source,"A","B"),g(target,"A","B")],
                "exact_language_equivalence":equivalence,
                "finite_histories_verified_through_length_20":finite_checked,
                "dynamic_counts_through_length_24":[{"length":n,"count":c} for n,c in enumerate(count_list) if c]})
    assert all_finite_count == 39364

    control_specs = [
        ("empty_interior_is_vacuous","CDE","E"),
        ("sampled_zeros_miss_nonzero_states","CDE","CBECB"),
        ("endpoint_signs_do_not_fix_roles","CDE","CC"),
        ("no_actual_AD_despite_complete_equality_phase","CDE","CAEEDB"),
        ("one_actual_AD_still_no_raw_CADB","CDE","CAAADB"),
        ("left_role_relation_missing","ABD","BEDB"),
        ("right_role_relation_missing","CDE","CAEB"),
        ("left_boundary_inequality_missing","ADE","DB"),
        ("right_boundary_inequality_missing","CDE","CA"),
    ]
    controls=[]
    for role,source,word in control_specs:
        path=walk(graph,source,word)
        controls.append({"role":role,"word":word,"states":list(path),
            "g_BC":[g(s,"B","C") for s in path],"delta":[delta(s) for s in path],
            "interior_nonempty":bool(path[1:-1]),"every_interior_state_equal":all(s in zero for s in path[1:-1]),
            "raw_AD_count":sum(word[i:i+2]=="AD" and path[i:i+3]==("ABC","ADE","BCD") for i in range(len(word)-1)),
            "raw_CADB_count":sum(word[i:i+4]=="CADB" and path[i:i+5]==("CDE","ABC","ADE","BCD","ABE") for i in range(len(word)-3)),
            "reduced_word":reduce_word(word)})
    assert controls[0]["every_interior_state_equal"] and not controls[0]["interior_nonempty"]
    assert not controls[1]["every_interior_state_equal"] and "ADE" not in controls[1]["states"]
    assert controls[2]["reduced_word"]==""
    assert controls[3]["every_interior_state_equal"] and controls[3]["raw_AD_count"]==0
    assert controls[4]["raw_AD_count"]==1 and controls[4]["raw_CADB_count"]==0
    assert controls[5]["every_interior_state_equal"] and controls[5]["reduced_word"]=="BEDB"
    assert controls[6]["every_interior_state_equal"] and controls[6]["reduced_word"]=="CAEB"
    assert controls[7]["every_interior_state_equal"] and "A" not in controls[7]["word"]
    assert controls[8]["every_interior_state_equal"] and "D" not in controls[8]["word"]
    provenance_word="CAAADB"
    provenances=all_reduction_provenances(tuple((h,i+1) for i,h in enumerate(provenance_word)))
    assert {"".join(h for h,i in out) for out in provenances}=={"CADB"}
    assert {tuple(i for h,i in out) for out in provenances}=={(1,2,5,6),(1,4,5,6)}

    # Projection coalescence uses different operation labels; each operation is injective.
    assert graph["CDE"]["C"] == graph["BDE"]["B"] == "ABC"
    assert graph["ABC"]["C"] == "CDE" and graph["ABC"]["B"] == "BDE"
    common_step_controls=0
    for m in full_graph:
        for n in full_graph:
            xor_before=tuple(a^b for a,b in zip(m,n))
            for h in set(full_graph[m]).intersection(full_graph[n]):
                xor_after=tuple(a^b for a,b in zip(full_graph[m][h],full_graph[n][h]))
                assert xor_before==xor_after
                common_step_controls+=1

    # Observation-history splicing: all four past/future branch combinations are allowed.
    bridges=[]
    for source,u in sorted(left.items()):
        for target,v in sorted(right.items()):
            word=u+"AD"+v
            path=walk(graph,source,word)
            assert path[-1]==target
            bridges.append({"word":word,"states":list(path),"delta":[delta(s) for s in path]})
    assert {row["joint_branch_value"] for row in boundary_rows}=={-1,1}
    assert all(g(s,"A","B")+g(s,"A","C")==3 for s in set(left)|set(right))
    minimality={}
    for which in (0,1):
        groups={}
        for row in boundary_rows:
            key=row["boundary_g_AB"][which]
            groups.setdefault(key,set()).add(row["joint_branch_value"])
        assert all(v=={-1,1} for v in groups.values())
        minimality["retain_only_"+("left" if which==0 else "right")]= {str(k):sorted(v) for k,v in sorted(groups.items())}

    result={"status":"PASS","original_rule_modified":False,"physical_memory_or_clock_added":False,
       "scope":"Original ten-state component; conditional on one bound interval with a nonempty fully covered strict-interior equality phase.",
       "component":{"states":len(graph),"directed_edges":sum(map(len,graph.values())),"all_inverses_and_gram_invariance":True},
       "existing_overlap_readouts":readouts,"BC_equality_induced_graph":zero_graph,
       "partial_relational_boundary_observations":{
           "left_conditions":{"g_BC":0,"g_DE":3},"left_compatible_full_states":sorted(observed_left),
           "right_conditions":{"g_BC":0,"g_AE":3},"right_compatible_full_states":sorted(observed_right),
           "all_four_endpoint_pairs_remain_possible":True,
           "identified_interior_entry_state":"ABC","identified_interior_exit_state":"BCD",
           "identified_reduced_interior_word":"AD",
           "common_finite_history_count_at_length_4_plus_2m":"4 * 3^m"},
       "all_ten_equal_column_pair_stars":pair_stars,"four_direct_bridges":bridges,
       "exact_boundary_languages":boundary_rows,"finite_histories_verified":all_finite_count,
       "all_length_language_check":"Finite product reachability finds no acceptance mismatch, independent of maximum history length.",
       "actual_contiguous_block_required":"A E^(2k) D for some k>=0 in the indicated reading; full reverse in reversed reading.",
       "forced_boundary_relative_roles":{"first_interior_transition":"ABC --A--> ADE",
          "last_interior_transition":"ADE --D--> BCD",
          "uniqueness_scope":"One such first role and one such last role per already bound equality-phase occurrence; no claim that report-to-phase binding is generated."},
       "ablation_controls":controls,
       "reduction_value_not_occurrence_identity":{"word":provenance_word,"reduced_value":"CADB",
          "possible_surviving_original_operation_positions":sorted([list(i for h,i in out) for out in provenances])},
       "conditional_two_boundary_readout_minimality":minimality,
       "same_operation_injectivity":{"common_labeled_steps_checked":common_step_controls,
          "matrix_xor_difference_preserved":True,"two_coalescing_operations_are_different":["C","B"]},
       "future_boundary":"Same complete present state gives the same permitted continuations under the unchanged rule. Different full states do not coalesce under one common admissible operation word.",
       "physical_binding_boundary":"The construction does not automatically produce a record certifying interval identity or complete equality coverage."
    }
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
````
<!-- artifact-end: equality_phase_connection_check.py -->

</details>

<details>
<summary>equality_phase_connection_results.json — full recorded result</summary>

**UTF-8 bytes:** 16402  
**SHA-256:** `8344dbd6c877783438dcef3be067415903ca4aa528c1df61a5845c9f480586ad`

<!-- artifact-begin: equality_phase_connection_results.json -->
````json
{
  "BC_equality_induced_graph": {
    "ABC": {
      "A": "ADE"
    },
    "ADE": {
      "A": "ABC",
      "D": "BCD",
      "E": "BCE"
    },
    "BCD": {
      "D": "ADE"
    },
    "BCE": {
      "E": "ADE"
    }
  },
  "ablation_controls": [
    {
      "delta": [
        3,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        0
      ],
      "interior_nonempty": false,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "E",
      "role": "empty_interior_is_vacuous",
      "states": [
        "CDE",
        "ABE"
      ],
      "word": "E"
    },
    {
      "delta": [
        3,
        0,
        -3,
        -3,
        0,
        3
      ],
      "every_interior_state_equal": false,
      "g_BC": [
        0,
        3,
        0,
        0,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "CBECB",
      "role": "sampled_zeros_miss_nonzero_states",
      "states": [
        "CDE",
        "ABC",
        "BDE",
        "ACE",
        "BCD",
        "ABE"
      ],
      "word": "CBECB"
    },
    {
      "delta": [
        3,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "",
      "role": "endpoint_signs_do_not_fix_roles",
      "states": [
        "CDE",
        "ABC",
        "CDE"
      ],
      "word": "CC"
    },
    {
      "delta": [
        3,
        0,
        0,
        0,
        0,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        3,
        3,
        3,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "CADB",
      "role": "no_actual_AD_despite_complete_equality_phase",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCE",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CAEEDB"
    },
    {
      "delta": [
        3,
        0,
        0,
        0,
        0,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        3,
        3,
        3,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 1,
      "raw_CADB_count": 0,
      "reduced_word": "CADB",
      "role": "one_actual_AD_still_no_raw_CADB",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CAAADB"
    },
    {
      "delta": [
        3,
        0,
        0,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        3,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "BEDB",
      "role": "left_role_relation_missing",
      "states": [
        "ABD",
        "BCE",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "BEDB"
    },
    {
      "delta": [
        3,
        0,
        0,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        3,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "CAEB",
      "role": "right_role_relation_missing",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCE",
        "ABD"
      ],
      "word": "CAEB"
    },
    {
      "delta": [
        0,
        0,
        3
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        3,
        3,
        0
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "DB",
      "role": "left_boundary_inequality_missing",
      "states": [
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "DB"
    },
    {
      "delta": [
        3,
        0,
        0
      ],
      "every_interior_state_equal": true,
      "g_BC": [
        0,
        3,
        3
      ],
      "interior_nonempty": true,
      "raw_AD_count": 0,
      "raw_CADB_count": 0,
      "reduced_word": "CA",
      "role": "right_boundary_inequality_missing",
      "states": [
        "CDE",
        "ABC",
        "ADE"
      ],
      "word": "CA"
    }
  ],
  "actual_contiguous_block_required": "A E^(2k) D for some k>=0 in the indicated reading; full reverse in reversed reading.",
  "all_length_language_check": "Finite product reachability finds no acceptance mismatch, independent of maximum history length.",
  "all_ten_equal_column_pair_stars": [
    {
      "center": "CDE",
      "equal_columns": "AB",
      "leaves": {
        "ABC": "C",
        "ABD": "D",
        "ABE": "E"
      }
    },
    {
      "center": "BDE",
      "equal_columns": "AC",
      "leaves": {
        "ABC": "B",
        "ACD": "D",
        "ACE": "E"
      }
    },
    {
      "center": "BCE",
      "equal_columns": "AD",
      "leaves": {
        "ABD": "B",
        "ACD": "C",
        "ADE": "E"
      }
    },
    {
      "center": "BCD",
      "equal_columns": "AE",
      "leaves": {
        "ABE": "B",
        "ACE": "C",
        "ADE": "D"
      }
    },
    {
      "center": "ADE",
      "equal_columns": "BC",
      "leaves": {
        "ABC": "A",
        "BCD": "D",
        "BCE": "E"
      }
    },
    {
      "center": "ACE",
      "equal_columns": "BD",
      "leaves": {
        "ABD": "A",
        "BCD": "C",
        "BDE": "E"
      }
    },
    {
      "center": "ACD",
      "equal_columns": "BE",
      "leaves": {
        "ABE": "A",
        "BCE": "C",
        "BDE": "D"
      }
    },
    {
      "center": "ABE",
      "equal_columns": "CD",
      "leaves": {
        "ACD": "A",
        "BCD": "B",
        "CDE": "E"
      }
    },
    {
      "center": "ABD",
      "equal_columns": "CE",
      "leaves": {
        "ACE": "A",
        "BCE": "B",
        "CDE": "D"
      }
    },
    {
      "center": "ABC",
      "equal_columns": "DE",
      "leaves": {
        "ADE": "A",
        "BDE": "B",
        "CDE": "C"
      }
    }
  ],
  "component": {
    "all_inverses_and_gram_invariance": true,
    "directed_edges": 30,
    "states": 10
  },
  "conditional_two_boundary_readout_minimality": {
    "retain_only_left": {
      "0": [
        -1,
        1
      ],
      "3": [
        -1,
        1
      ]
    },
    "retain_only_right": {
      "0": [
        -1,
        1
      ],
      "3": [
        -1,
        1
      ]
    }
  },
  "exact_boundary_languages": [
    {
      "boundary_g_AB": [
        0,
        3
      ],
      "dynamic_counts_through_length_24": [
        {
          "count": 1,
          "length": 4
        },
        {
          "count": 3,
          "length": 6
        },
        {
          "count": 9,
          "length": 8
        },
        {
          "count": 27,
          "length": 10
        },
        {
          "count": 81,
          "length": 12
        },
        {
          "count": 243,
          "length": 14
        },
        {
          "count": 729,
          "length": 16
        },
        {
          "count": 2187,
          "length": 18
        },
        {
          "count": 6561,
          "length": 20
        },
        {
          "count": 19683,
          "length": 22
        },
        {
          "count": 59049,
          "length": 24
        }
      ],
      "exact_language_equivalence": {
        "acceptance_mismatch_reachable": false,
        "checked_label_edges": 40,
        "length_bound_used": false,
        "reachable_product_states": 8
      },
      "expression": "BA(AA|DD|EE)*DB",
      "finite_histories_verified_through_length_20": 9841,
      "joint_branch_value": -1,
      "reduced_word": "BADB",
      "source": "BDE",
      "target": "ABE"
    },
    {
      "boundary_g_AB": [
        0,
        0
      ],
      "dynamic_counts_through_length_24": [
        {
          "count": 1,
          "length": 4
        },
        {
          "count": 3,
          "length": 6
        },
        {
          "count": 9,
          "length": 8
        },
        {
          "count": 27,
          "length": 10
        },
        {
          "count": 81,
          "length": 12
        },
        {
          "count": 243,
          "length": 14
        },
        {
          "count": 729,
          "length": 16
        },
        {
          "count": 2187,
          "length": 18
        },
        {
          "count": 6561,
          "length": 20
        },
        {
          "count": 19683,
          "length": 22
        },
        {
          "count": 59049,
          "length": 24
        }
      ],
      "exact_language_equivalence": {
        "acceptance_mismatch_reachable": false,
        "checked_label_edges": 40,
        "length_bound_used": false,
        "reachable_product_states": 8
      },
      "expression": "BA(AA|DD|EE)*DC",
      "finite_histories_verified_through_length_20": 9841,
      "joint_branch_value": 1,
      "reduced_word": "BADC",
      "source": "BDE",
      "target": "ACE"
    },
    {
      "boundary_g_AB": [
        3,
        3
      ],
      "dynamic_counts_through_length_24": [
        {
          "count": 1,
          "length": 4
        },
        {
          "count": 3,
          "length": 6
        },
        {
          "count": 9,
          "length": 8
        },
        {
          "count": 27,
          "length": 10
        },
        {
          "count": 81,
          "length": 12
        },
        {
          "count": 243,
          "length": 14
        },
        {
          "count": 729,
          "length": 16
        },
        {
          "count": 2187,
          "length": 18
        },
        {
          "count": 6561,
          "length": 20
        },
        {
          "count": 19683,
          "length": 22
        },
        {
          "count": 59049,
          "length": 24
        }
      ],
      "exact_language_equivalence": {
        "acceptance_mismatch_reachable": false,
        "checked_label_edges": 40,
        "length_bound_used": false,
        "reachable_product_states": 8
      },
      "expression": "CA(AA|DD|EE)*DB",
      "finite_histories_verified_through_length_20": 9841,
      "joint_branch_value": 1,
      "reduced_word": "CADB",
      "source": "CDE",
      "target": "ABE"
    },
    {
      "boundary_g_AB": [
        3,
        0
      ],
      "dynamic_counts_through_length_24": [
        {
          "count": 1,
          "length": 4
        },
        {
          "count": 3,
          "length": 6
        },
        {
          "count": 9,
          "length": 8
        },
        {
          "count": 27,
          "length": 10
        },
        {
          "count": 81,
          "length": 12
        },
        {
          "count": 243,
          "length": 14
        },
        {
          "count": 729,
          "length": 16
        },
        {
          "count": 2187,
          "length": 18
        },
        {
          "count": 6561,
          "length": 20
        },
        {
          "count": 19683,
          "length": 22
        },
        {
          "count": 59049,
          "length": 24
        }
      ],
      "exact_language_equivalence": {
        "acceptance_mismatch_reachable": false,
        "checked_label_edges": 40,
        "length_bound_used": false,
        "reachable_product_states": 8
      },
      "expression": "CA(AA|DD|EE)*DC",
      "finite_histories_verified_through_length_20": 9841,
      "joint_branch_value": -1,
      "reduced_word": "CADC",
      "source": "CDE",
      "target": "ACE"
    }
  ],
  "existing_overlap_readouts": [
    {
      "delta": 0,
      "g_AB": 3,
      "g_AC": 3,
      "g_BC": 3,
      "role_code": [
        0,
        0
      ],
      "state": "ABC"
    },
    {
      "delta": 3,
      "g_AB": 3,
      "g_AC": 0,
      "g_BC": 0,
      "role_code": [
        1,
        0
      ],
      "state": "ABD"
    },
    {
      "delta": 3,
      "g_AB": 3,
      "g_AC": 0,
      "g_BC": 0,
      "role_code": [
        0,
        1
      ],
      "state": "ABE"
    },
    {
      "delta": -3,
      "g_AB": 0,
      "g_AC": 3,
      "g_BC": 0,
      "role_code": [
        1,
        0
      ],
      "state": "ACD"
    },
    {
      "delta": -3,
      "g_AB": 0,
      "g_AC": 3,
      "g_BC": 0,
      "role_code": [
        0,
        1
      ],
      "state": "ACE"
    },
    {
      "delta": 0,
      "g_AB": 0,
      "g_AC": 0,
      "g_BC": 3,
      "role_code": [
        1,
        1
      ],
      "state": "ADE"
    },
    {
      "delta": 0,
      "g_AB": 0,
      "g_AC": 0,
      "g_BC": 3,
      "role_code": [
        0,
        1
      ],
      "state": "BCD"
    },
    {
      "delta": 0,
      "g_AB": 0,
      "g_AC": 0,
      "g_BC": 3,
      "role_code": [
        1,
        0
      ],
      "state": "BCE"
    },
    {
      "delta": -3,
      "g_AB": 0,
      "g_AC": 3,
      "g_BC": 0,
      "role_code": [
        0,
        0
      ],
      "state": "BDE"
    },
    {
      "delta": 3,
      "g_AB": 3,
      "g_AC": 0,
      "g_BC": 0,
      "role_code": [
        0,
        0
      ],
      "state": "CDE"
    }
  ],
  "finite_histories_verified": 39364,
  "forced_boundary_relative_roles": {
    "first_interior_transition": "ABC --A--> ADE",
    "last_interior_transition": "ADE --D--> BCD",
    "uniqueness_scope": "One such first role and one such last role per already bound equality-phase occurrence; no claim that report-to-phase binding is generated."
  },
  "four_direct_bridges": [
    {
      "delta": [
        -3,
        0,
        0,
        0,
        3
      ],
      "states": [
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "BADB"
    },
    {
      "delta": [
        -3,
        0,
        0,
        0,
        -3
      ],
      "states": [
        "BDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE"
      ],
      "word": "BADC"
    },
    {
      "delta": [
        3,
        0,
        0,
        0,
        3
      ],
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
      "delta": [
        3,
        0,
        0,
        0,
        -3
      ],
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ACE"
      ],
      "word": "CADC"
    }
  ],
  "future_boundary": "Same complete present state gives the same permitted continuations under the unchanged rule. Different full states do not coalesce under one common admissible operation word.",
  "original_rule_modified": false,
  "partial_relational_boundary_observations": {
    "all_four_endpoint_pairs_remain_possible": true,
    "common_finite_history_count_at_length_4_plus_2m": "4 * 3^m",
    "identified_interior_entry_state": "ABC",
    "identified_interior_exit_state": "BCD",
    "identified_reduced_interior_word": "AD",
    "left_compatible_full_states": [
      "BDE",
      "CDE"
    ],
    "left_conditions": {
      "g_BC": 0,
      "g_DE": 3
    },
    "right_compatible_full_states": [
      "ABE",
      "ACE"
    ],
    "right_conditions": {
      "g_AE": 3,
      "g_BC": 0
    }
  },
  "physical_binding_boundary": "The construction does not automatically produce a record certifying interval identity or complete equality coverage.",
  "physical_memory_or_clock_added": false,
  "reduction_value_not_occurrence_identity": {
    "possible_surviving_original_operation_positions": [
      [
        1,
        2,
        5,
        6
      ],
      [
        1,
        4,
        5,
        6
      ]
    ],
    "reduced_value": "CADB",
    "word": "CAAADB"
  },
  "same_operation_injectivity": {
    "common_labeled_steps_checked": 180,
    "matrix_xor_difference_preserved": true,
    "two_coalescing_operations_are_different": [
      "C",
      "B"
    ]
  },
  "scope": "Original ten-state component; conditional on one bound interval with a nonempty fully covered strict-interior equality phase.",
  "status": "PASS"
}
````
<!-- artifact-end: equality_phase_connection_results.json -->

</details>

## Evidence E3: Relation-effect coverage and phase binding

The program and output below are the audited standalone source and its previously recorded result, preserved without changes.

<details>
<summary>relation_effect_coverage_check.py — complete source</summary>

**UTF-8 bytes:** 13233  
**SHA-256:** `b034c5aeda6b81b1861ad8b9d71563769f732016e8c63cb07afe28070c994939`

<!-- artifact-begin: relation_effect_coverage_check.py -->
````python
#!/usr/bin/env python3
"""Reproduce the relation-effect coverage checkpoint, using Python's stdlib.

Run: python relation_effect_coverage_check.py > relation_effect_coverage_results.json
Counters and phase identifiers are proof instrumentation, not model state.
The original admission condition, operation and all inverses are unchanged.
"""
from collections import Counter, deque
from itertools import product
from math import comb
import json
import re

LABELS = "ABCDE"
FULL = (1 << 6) - 1
TRIPLE = 0b000111


def enabled(matrix, label):
    h = LABELS.index(label)
    return all(sum((col >> i) & 1 for j, col in enumerate(matrix) if j != h) == 2
               for i in range(6))


def step(matrix, label):
    assert enabled(matrix, label)
    return tuple(col if j == LABELS.index(label) else FULL ^ col
                 for j, col in enumerate(matrix))


def name(matrix):
    assert all(col in (TRIPLE, FULL ^ TRIPLE) for col in matrix)
    result = "".join(h for h, col in zip(LABELS, matrix) if col == TRIPLE)
    assert len(result) == 3
    return result


def gram(matrix):
    return tuple(sum(((col >> i) & 1) * ((col >> j) & 1) for col in matrix)
                 for i in range(6) for j in range(6))


def component():
    seed = (TRIPLE, TRIPLE, TRIPLE, FULL ^ TRIPLE, FULL ^ TRIPLE)
    pending, graph = [seed], {}
    while pending:
        matrix = pending.pop()
        if matrix in graph:
            continue
        graph[matrix] = {h: step(matrix, h) for h in LABELS if enabled(matrix, h)}
        pending.extend(graph[matrix].values())
    return graph


def main():
    raw = component()
    matrices = {name(m): m for m in raw}
    graph = {name(m): {h: name(t) for h, t in edges.items()} for m, edges in raw.items()}
    assert len(graph) == 10 and sum(map(len, graph.values())) == 30

    def overlap(state, a, b):
        m = matrices[state]
        return (m[LABELS.index(a)] & m[LABELS.index(b)]).bit_count()

    def q(state):
        value = overlap(state, "B", "C")
        assert value in (0, 3)
        return value // 3

    for s, edges in graph.items():
        for h, t in edges.items():
            assert graph[t][h] == s
            assert gram(matrices[s]) == gram(matrices[t])
            assert q(t) == (q(s) ^ (h in "BC"))
            for a in LABELS:
                for b in LABELS:
                    if a == b:
                        assert overlap(t, a, b) == 3
                    else:
                        expected = 3 - overlap(s, a, b) if h in (a, b) else overlap(s, a, b)
                        assert overlap(t, a, b) == expected

    equal_graph = {s: {h: t for h, t in graph[s].items() if q(t)}
                   for s in graph if q(s)}
    assert equal_graph == {"ABC": {"A": "ADE"}, "BCD": {"D": "ADE"},
                          "BCE": {"E": "ADE"},
                          "ADE": {"A": "ABC", "D": "BCD", "E": "BCE"}}
    assert {s for s in graph if q(s) and overlap(s, "A", "B") == 3} == {"ABC"}
    assert {s for s in graph if q(s) and overlap(s, "B", "D") == 3} == {"BCD"}

    def walk(source, word):
        states = [source]
        for h in word:
            states.append(graph[states[-1]][h])
        return states

    def phases(values):
        ids, count, previous = [], 0, 0
        for value in values:
            if value and not previous:
                count += 1
            ids.append(count if value else None)
            previous = value
        return count, ids

    def reduce_word(word):
        stack = []
        for h in word:
            if stack and stack[-1] == h:
                stack.pop()
            else:
                stack.append(h)
        return "".join(stack)

    def describe(source, word):
        states = walk(source, word)
        values = list(map(q, states))
        count = sum(h in "BC" for h in word)
        number, ids = phases(values)
        assert count == sum(abs(a - b) for a, b in zip(values, values[1:]))
        assert 2 * number == count + values[0] + values[-1]
        assert values[-1] == (values[0] ^ (count % 2))
        return {"word": word, "states": states, "q": values,
                "critical_count": count, "phase_count": number, "phase_ids": ids,
                "reduced_word": reduce_word(word)}

    # Exact finite-product reachability; all finite history lengths are covered.
    # Saturation at c=4 and K=2 preserves the evidence and target predicates.
    finite_products = []
    for source in sorted(s for s in graph if not q(s)):
        initial = (source, 0, 0, False, False)
        pending, seen, accepted = deque([initial]), {initial}, 0
        while pending:
            s, c, k, seen_abc, seen_bcd = pending.popleft()
            if not q(s) and c <= 3 and seen_abc and seen_bcd:
                assert c == 2 and k == 1
                accepted += 1
            for h, t in graph[s].items():
                nxt = (t, min(4, c + (h in "BC")),
                       min(2, k + (not q(s) and q(t))),
                       seen_abc or t == "ABC", seen_bcd or t == "BCD")
                if nxt not in seen:
                    seen.add(nxt)
                    pending.append(nxt)
        finite_products.append({"source": source, "reachable_product_states": len(seen),
                                "compatible_terminal_states": accepted, "history_length_cutoff": None})

    # Independent bounded path checks include report positions and reversals.
    checked = outside = report_pairs = 0
    def visit(source, word, states, remaining):
        nonlocal checked, outside, report_pairs
        row = describe(source, word)
        checked += 1
        values, ids = row["q"], row["phase_ids"]
        reverse_k, reverse_ids = phases(values[::-1])
        assert reverse_k == row["phase_count"]
        for i in range(len(values)):
            if values[i]:
                assert reverse_ids[len(values)-1-i] == row["phase_count"] + 1 - ids[i]
        if not values[0] and not values[-1]:
            outside += 1
            covered = len(word) >= 2 and all(values[1:-1])
            anchored = row["critical_count"] == 2 and word[0] in "BC" and word[-1] in "BC"
            assert covered == anchored
            if row["critical_count"] <= 3 and any(values):
                assert row["phase_count"] == 1
                for i, s in enumerate(states):
                    if s != "ABC":
                        continue
                    for j, t in enumerate(states):
                        if t != "BCD":
                            continue
                        assert ids[i] == ids[j]
                        middle = word[i:j] if i < j else word[j:i][::-1]
                        assert re.fullmatch(r"A(?:AA|DD|EE)*D", middle)
                        assert reduce_word(middle) == "AD"
                        assert re.search(r"A(?:EE)*D", middle)
                        report_pairs += 1
        if remaining:
            for h, target in graph[states[-1]].items():
                visit(source, word+h, states+[target], remaining-1)
    for source in sorted(graph):
        visit(source, "", [source], 8)
    assert checked == 98410 and outside == 35514

    examples = {word: describe("CDE", word) for word in
                ["CADB", "CBECB", "CAAC", "CCCC", "CAACCC", "CCCAAC",
                 "DBEDB", "CAEEDB", "CBDABB", "CAAADB", "DAAACB", "CADBEE"]}
    assert examples["CBECB"]["q"] == [0,1,0,0,1,0]
    assert examples["CBECB"]["critical_count"] == 4
    assert "ADE" not in examples["CBECB"]["states"]
    for word in ("CAAC", "CCCC"):
        assert [examples[word]["states"][i] for i in (0,1,3,4)] == ["CDE","ABC","ABC","CDE"]
    assert examples["CAAC"]["phase_ids"][1] == examples["CAAC"]["phase_ids"][3]
    assert examples["CCCC"]["phase_ids"][1] != examples["CCCC"]["phase_ids"][3]
    assert examples["DBEDB"]["phase_count"] == 1 and "A" not in "DBEDB"
    assert overlap("CDE", "D", "E") == overlap("ABE", "A", "E") == 3
    for a,b in [("CAAADB","DAAACB"),("CAEEDB","CADBEE")]:
        assert Counter(a) == Counter(b)
        assert examples[a]["states"][-1] == examples[b]["states"][-1] == "ABE"
        assert examples[a]["critical_count"] == examples[b]["critical_count"] == 2
        assert all(examples[a]["q"][1:-1]) and not all(examples[b]["q"][1:-1])
    assert [examples["CAEEDB"]["states"][i] for i in (0,1,5,6)] == [examples["CBDABB"]["states"][i] for i in (0,1,5,6)]
    assert "ADE" not in examples["CBDABB"]["states"]
    # The same two received boundary-edge records can omit two actual toggles.
    edge_records = []
    for word in ("CADB", "CBECB"):
        p = examples[word]["states"]
        edge_records.append([(p[0],word[0],p[1]),(p[-2],word[-1],p[-1])])
    assert edge_records[0] == edge_records[1]

    exact_count_ambiguity = []
    for k in range(2,10):
        words = [base+"CC"*(k-2) for base in ("CAACCC","CCCAAC")]
        rows = [describe("CDE",word) for word in words]
        for row in rows:
            assert row["critical_count"] == 2*k and row["phase_count"] == k
            assert [row["states"][i] for i in (1,3)] == ["ABC","ABC"]
        assert rows[0]["phase_ids"][1] == rows[0]["phase_ids"][3]
        assert rows[1]["phase_ids"][1] != rows[1]["phase_ids"][3]
        assert Counter(words[0]) == Counter(words[1])
        assert Counter(rows[0]["states"]) == Counter(rows[1]["states"])
        edge_counts = [Counter(zip(row["states"],row["word"],row["states"][1:])) for row in rows]
        assert edge_counts[0] == edge_counts[1]
        exact_count_ambiguity.append({"phase_count": k, "words": words,
                                      "same_operation_state_directed_edge_counts": True})

    hidden = []
    for source in sorted(equal_graph):
        word = "ABBA" if source == "ADE" else "BB"
        row = describe(source,word)
        assert row["states"][-1] == source and 0 in row["q"]
        assert row["critical_count"] == 2
        hidden.append(row)

    two_step = {h+k for h,t in graph["ABC"].items() for k,u in graph[t].items() if u=="ABC"}
    assert two_step == {"AA","BB","CC"}
    sparse_family = []
    for m in range(9):
        distribution, observed, count = Counter(), None, 0
        for choices in product("ABC",repeat=m):
            row = describe("CDE", "C"+"".join(h*2 for h in choices)+"ADB")
            positions = [0]+[1+2*j for j in range(m+1)]+[2*m+2,2*m+3,2*m+4]
            packet = [(i,row["states"][i]) for i in positions]
            if observed is None:
                observed = packet
            assert packet == observed
            j = sum(h in "BC" for h in choices)
            assert row["critical_count"] == 2+2*j and row["phase_count"] == 1+j
            assert all(row["q"][1:-1]) == (j == 0)
            distribution[j] += 1
            count += 1
        assert count == 3**m
        assert distribution == {j:comb(m,j)*2**j for j in range(m+1)}
        sparse_family.append({"m":m,"compatible_histories":count,"fully_equal_histories":1,
                              "hidden_exit_histories":count-1,"fixed_samples":observed,
                              "multiplicity_by_hidden_excursions":dict(sorted(distribution.items()))})

    tight_gaps = []
    for source,target in [("ABC","BCD"),("ADE","ADE")]:
        words = sorted(h+k for h,t in graph[source].items() for k,u in graph[t].items() if u==target)
        assert words and all(all(describe(source,w)["q"]) for w in words)
        tight_gaps.append({"source":source,"target":target,"exact_length":2,"all_words":words})

    lattice = []
    for bound in range(10):
        possible = list(range(1,bound//2+1))
        for k in possible:
            row = describe("CDE","CC"*k)
            assert row["phase_count"] == k and row["critical_count"] <= bound
        lattice.append({"critical_upper_bound":bound,"compatible_phase_counts":possible})

    output = {
        "status":"PASS", "original_rule_modified":False,
        "analysis_counters_are_model_state":False,
        "component_states":len(graph), "directed_edges":sum(map(len,graph.values())),
        "equal_subgraph":equal_graph,
        "general_identity":"2K = c + q_start + q_end; c = total variation of q = n_B+n_C",
        "all_length_unique_phase_products":finite_products,
        "bounded_checks":{"maximum_length":8,"all_histories":checked,
                          "outside_to_outside_histories":outside,"eligible_report_pairs":report_pairs},
        "sharpness_and_scope_examples":examples,
        "identical_received_boundary_records":edge_records[0],
        "exact_multi_phase_count_does_not_bind_reports":exact_count_ambiguity,
        "hidden_excursions":hidden,"exact_sparse_snapshot_family":sparse_family,
        "sparse_family_instances_checked":sum(r["compatible_histories"] for r in sparse_family),
        "tight_gap_positive_controls":tight_gaps,"coarse_evidence_lattice":lattice,
        "evidence_boundary":"Actual-event coverage and common parent-scope binding are premises. Received records alone do not prove an upper bound or completeness.",
    }
    print(json.dumps(output,indent=2,sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O: assertions are verification checks.")
    main()
````
<!-- artifact-end: relation_effect_coverage_check.py -->

</details>

<details>
<summary>relation_effect_coverage_results.json — full recorded result</summary>

**UTF-8 bytes:** 18240  
**SHA-256:** `b99e3a9c2ac1c7ac7b5ca63ff1defcaedd40c689f7b83a77c487f5d9b7b43110`

<!-- artifact-begin: relation_effect_coverage_results.json -->
````json
{
  "all_length_unique_phase_products": [
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "ABD"
    },
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "ABE"
    },
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "ACD"
    },
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "ACE"
    },
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "BDE"
    },
    {
      "compatible_terminal_states": 6,
      "history_length_cutoff": null,
      "reachable_product_states": 90,
      "source": "CDE"
    }
  ],
  "analysis_counters_are_model_state": false,
  "bounded_checks": {
    "all_histories": 98410,
    "eligible_report_pairs": 2688,
    "maximum_length": 8,
    "outside_to_outside_histories": 35514
  },
  "coarse_evidence_lattice": [
    {
      "compatible_phase_counts": [],
      "critical_upper_bound": 0
    },
    {
      "compatible_phase_counts": [],
      "critical_upper_bound": 1
    },
    {
      "compatible_phase_counts": [
        1
      ],
      "critical_upper_bound": 2
    },
    {
      "compatible_phase_counts": [
        1
      ],
      "critical_upper_bound": 3
    },
    {
      "compatible_phase_counts": [
        1,
        2
      ],
      "critical_upper_bound": 4
    },
    {
      "compatible_phase_counts": [
        1,
        2
      ],
      "critical_upper_bound": 5
    },
    {
      "compatible_phase_counts": [
        1,
        2,
        3
      ],
      "critical_upper_bound": 6
    },
    {
      "compatible_phase_counts": [
        1,
        2,
        3
      ],
      "critical_upper_bound": 7
    },
    {
      "compatible_phase_counts": [
        1,
        2,
        3,
        4
      ],
      "critical_upper_bound": 8
    },
    {
      "compatible_phase_counts": [
        1,
        2,
        3,
        4
      ],
      "critical_upper_bound": 9
    }
  ],
  "component_states": 10,
  "directed_edges": 30,
  "equal_subgraph": {
    "ABC": {
      "A": "ADE"
    },
    "ADE": {
      "A": "ABC",
      "D": "BCD",
      "E": "BCE"
    },
    "BCD": {
      "D": "ADE"
    },
    "BCE": {
      "E": "ADE"
    }
  },
  "evidence_boundary": "Actual-event coverage and common parent-scope binding are premises. Received records alone do not prove an upper bound or completeness.",
  "exact_multi_phase_count_does_not_bind_reports": [
    {
      "phase_count": 2,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCC",
        "CCCAAC"
      ]
    },
    {
      "phase_count": 3,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCC",
        "CCCAACCC"
      ]
    },
    {
      "phase_count": 4,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCC",
        "CCCAACCCCC"
      ]
    },
    {
      "phase_count": 5,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCCCC",
        "CCCAACCCCCCC"
      ]
    },
    {
      "phase_count": 6,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCCCCCC",
        "CCCAACCCCCCCCC"
      ]
    },
    {
      "phase_count": 7,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCCCCCCCC",
        "CCCAACCCCCCCCCCC"
      ]
    },
    {
      "phase_count": 8,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCCCCCCCCCC",
        "CCCAACCCCCCCCCCCCC"
      ]
    },
    {
      "phase_count": 9,
      "same_operation_state_directed_edge_counts": true,
      "words": [
        "CAACCCCCCCCCCCCCCCCC",
        "CCCAACCCCCCCCCCCCCCC"
      ]
    }
  ],
  "exact_sparse_snapshot_family": [
    {
      "compatible_histories": 1,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          2,
          "ADE"
        ],
        [
          3,
          "BCD"
        ],
        [
          4,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 0,
      "m": 0,
      "multiplicity_by_hidden_excursions": {
        "0": 1
      }
    },
    {
      "compatible_histories": 3,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          4,
          "ADE"
        ],
        [
          5,
          "BCD"
        ],
        [
          6,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 2,
      "m": 1,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 2
      }
    },
    {
      "compatible_histories": 9,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          6,
          "ADE"
        ],
        [
          7,
          "BCD"
        ],
        [
          8,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 8,
      "m": 2,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 4,
        "2": 4
      }
    },
    {
      "compatible_histories": 27,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          8,
          "ADE"
        ],
        [
          9,
          "BCD"
        ],
        [
          10,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 26,
      "m": 3,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 6,
        "2": 12,
        "3": 8
      }
    },
    {
      "compatible_histories": 81,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          9,
          "ABC"
        ],
        [
          10,
          "ADE"
        ],
        [
          11,
          "BCD"
        ],
        [
          12,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 80,
      "m": 4,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 8,
        "2": 24,
        "3": 32,
        "4": 16
      }
    },
    {
      "compatible_histories": 243,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          9,
          "ABC"
        ],
        [
          11,
          "ABC"
        ],
        [
          12,
          "ADE"
        ],
        [
          13,
          "BCD"
        ],
        [
          14,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 242,
      "m": 5,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 10,
        "2": 40,
        "3": 80,
        "4": 80,
        "5": 32
      }
    },
    {
      "compatible_histories": 729,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          9,
          "ABC"
        ],
        [
          11,
          "ABC"
        ],
        [
          13,
          "ABC"
        ],
        [
          14,
          "ADE"
        ],
        [
          15,
          "BCD"
        ],
        [
          16,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 728,
      "m": 6,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 12,
        "2": 60,
        "3": 160,
        "4": 240,
        "5": 192,
        "6": 64
      }
    },
    {
      "compatible_histories": 2187,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          9,
          "ABC"
        ],
        [
          11,
          "ABC"
        ],
        [
          13,
          "ABC"
        ],
        [
          15,
          "ABC"
        ],
        [
          16,
          "ADE"
        ],
        [
          17,
          "BCD"
        ],
        [
          18,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 2186,
      "m": 7,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 14,
        "2": 84,
        "3": 280,
        "4": 560,
        "5": 672,
        "6": 448,
        "7": 128
      }
    },
    {
      "compatible_histories": 6561,
      "fixed_samples": [
        [
          0,
          "CDE"
        ],
        [
          1,
          "ABC"
        ],
        [
          3,
          "ABC"
        ],
        [
          5,
          "ABC"
        ],
        [
          7,
          "ABC"
        ],
        [
          9,
          "ABC"
        ],
        [
          11,
          "ABC"
        ],
        [
          13,
          "ABC"
        ],
        [
          15,
          "ABC"
        ],
        [
          17,
          "ABC"
        ],
        [
          18,
          "ADE"
        ],
        [
          19,
          "BCD"
        ],
        [
          20,
          "ABE"
        ]
      ],
      "fully_equal_histories": 1,
      "hidden_exit_histories": 6560,
      "m": 8,
      "multiplicity_by_hidden_excursions": {
        "0": 1,
        "1": 16,
        "2": 112,
        "3": 448,
        "4": 1120,
        "5": 1792,
        "6": 1792,
        "7": 1024,
        "8": 256
      }
    }
  ],
  "general_identity": "2K = c + q_start + q_end; c = total variation of q = n_B+n_C",
  "hidden_excursions": [
    {
      "critical_count": 2,
      "phase_count": 2,
      "phase_ids": [
        1,
        null,
        2
      ],
      "q": [
        1,
        0,
        1
      ],
      "reduced_word": "",
      "states": [
        "ABC",
        "BDE",
        "ABC"
      ],
      "word": "BB"
    },
    {
      "critical_count": 2,
      "phase_count": 2,
      "phase_ids": [
        1,
        1,
        null,
        2,
        2
      ],
      "q": [
        1,
        1,
        0,
        1,
        1
      ],
      "reduced_word": "",
      "states": [
        "ADE",
        "ABC",
        "BDE",
        "ABC",
        "ADE"
      ],
      "word": "ABBA"
    },
    {
      "critical_count": 2,
      "phase_count": 2,
      "phase_ids": [
        1,
        null,
        2
      ],
      "q": [
        1,
        0,
        1
      ],
      "reduced_word": "",
      "states": [
        "BCD",
        "ABE",
        "BCD"
      ],
      "word": "BB"
    },
    {
      "critical_count": 2,
      "phase_count": 2,
      "phase_ids": [
        1,
        null,
        2
      ],
      "q": [
        1,
        0,
        1
      ],
      "reduced_word": "",
      "states": [
        "BCE",
        "ABD",
        "BCE"
      ],
      "word": "BB"
    }
  ],
  "identical_received_boundary_records": [
    [
      "CDE",
      "C",
      "ABC"
    ],
    [
      "BCD",
      "B",
      "ABE"
    ]
  ],
  "original_rule_modified": false,
  "sharpness_and_scope_examples": {
    "CAAADB": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        1,
        1,
        1,
        1,
        1,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "CADB",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CAAADB"
    },
    "CAAC": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        1,
        1,
        1,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "ABC",
        "CDE"
      ],
      "word": "CAAC"
    },
    "CAACCC": {
      "critical_count": 4,
      "phase_count": 2,
      "phase_ids": [
        null,
        1,
        1,
        1,
        null,
        2,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        0,
        1,
        0
      ],
      "reduced_word": "",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "ABC",
        "CDE",
        "ABC",
        "CDE"
      ],
      "word": "CAACCC"
    },
    "CADB": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        1,
        1,
        1,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "CADB",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CADB"
    },
    "CADBEE": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        1,
        1,
        1,
        null,
        null,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        0,
        0,
        0
      ],
      "reduced_word": "CADB",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE",
        "CDE",
        "ABE"
      ],
      "word": "CADBEE"
    },
    "CAEEDB": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        1,
        1,
        1,
        1,
        1,
        null
      ],
      "q": [
        0,
        1,
        1,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "CADB",
      "states": [
        "CDE",
        "ABC",
        "ADE",
        "BCE",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "CAEEDB"
    },
    "CBDABB": {
      "critical_count": 4,
      "phase_count": 2,
      "phase_ids": [
        null,
        1,
        null,
        null,
        null,
        2,
        null
      ],
      "q": [
        0,
        1,
        0,
        0,
        0,
        1,
        0
      ],
      "reduced_word": "CBDA",
      "states": [
        "CDE",
        "ABC",
        "BDE",
        "ACD",
        "ABE",
        "BCD",
        "ABE"
      ],
      "word": "CBDABB"
    },
    "CBECB": {
      "critical_count": 4,
      "phase_count": 2,
      "phase_ids": [
        null,
        1,
        null,
        null,
        2,
        null
      ],
      "q": [
        0,
        1,
        0,
        0,
        1,
        0
      ],
      "reduced_word": "CBECB",
      "states": [
        "CDE",
        "ABC",
        "BDE",
        "ACE",
        "BCD",
        "ABE"
      ],
      "word": "CBECB"
    },
    "CCCAAC": {
      "critical_count": 4,
      "phase_count": 2,
      "phase_ids": [
        null,
        1,
        null,
        2,
        2,
        2,
        null
      ],
      "q": [
        0,
        1,
        0,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "",
      "states": [
        "CDE",
        "ABC",
        "CDE",
        "ABC",
        "ADE",
        "ABC",
        "CDE"
      ],
      "word": "CCCAAC"
    },
    "CCCC": {
      "critical_count": 4,
      "phase_count": 2,
      "phase_ids": [
        null,
        1,
        null,
        2,
        null
      ],
      "q": [
        0,
        1,
        0,
        1,
        0
      ],
      "reduced_word": "",
      "states": [
        "CDE",
        "ABC",
        "CDE",
        "ABC",
        "CDE"
      ],
      "word": "CCCC"
    },
    "DAAACB": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        null,
        null,
        null,
        null,
        1,
        null
      ],
      "q": [
        0,
        0,
        0,
        0,
        0,
        1,
        0
      ],
      "reduced_word": "DACB",
      "states": [
        "CDE",
        "ABD",
        "ACE",
        "ABD",
        "ACE",
        "BCD",
        "ABE"
      ],
      "word": "DAAACB"
    },
    "DBEDB": {
      "critical_count": 2,
      "phase_count": 1,
      "phase_ids": [
        null,
        null,
        1,
        1,
        1,
        null
      ],
      "q": [
        0,
        0,
        1,
        1,
        1,
        0
      ],
      "reduced_word": "DBEDB",
      "states": [
        "CDE",
        "ABD",
        "BCE",
        "ADE",
        "BCD",
        "ABE"
      ],
      "word": "DBEDB"
    }
  },
  "sparse_family_instances_checked": 9841,
  "status": "PASS",
  "tight_gap_positive_controls": [
    {
      "all_words": [
        "AD"
      ],
      "exact_length": 2,
      "source": "ABC",
      "target": "BCD"
    },
    {
      "all_words": [
        "AA",
        "DD",
        "EE"
      ],
      "exact_length": 2,
      "source": "ADE",
      "target": "ADE"
    }
  ]
}
````
<!-- artifact-end: relation_effect_coverage_results.json -->

</details>

## Evidence E4: Acquisition from existing relations

The program and output below are the audited standalone source and its previously recorded result, preserved without changes.

<details>
<summary>relation_effect_acquisition_check.py — complete source</summary>

**UTF-8 bytes:** 23143  
**SHA-256:** `f43e9b0903142da99b4629c893f145c5841398fc1798b276bb26ab527c158eff`

<!-- artifact-begin: relation_effect_acquisition_check.py -->
````python
#!/usr/bin/env python3
"""Exact audit of relation-effect acquisition; Python 3.10+ standard library.

No model state, admission rule, inverse, or clock is added. A complete change
trace and a common bound scope are observation premises, not simulated claims.
"""
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations
from math import lcm
import json

LABELS = "ABCDE"
F = frozenset(range(1, 7))
T = frozenset((1, 2, 3))
CHANNELS = tuple("".join(x) for x in combinations(LABELS, 2) if "".join(x) != "BC")
TARGET = (0, 1, 1, 0, 0)


def enabled(m, h):
    return all(sum(i in col for j, col in enumerate(m) if LABELS[j] != h) == 2 for i in F)


def operation(m, h):
    assert enabled(m, h)
    return tuple(col if LABELS[j] == h else F - col for j, col in enumerate(m))


def name(m):
    assert all(col in (T, F - T) for col in m)
    ans = "".join(h for h, col in zip(LABELS, m) if col == T)
    assert len(ans) == 3
    return ans


def model():
    seed = (T, T, T, F - T, F - T)
    todo, raw = [seed], {}
    while todo:
        m = todo.pop()
        if m in raw:
            continue
        raw[m] = {h: operation(m, h) for h in LABELS if enabled(m, h)}
        todo.extend(raw[m].values())
    return {name(m): m for m in raw}, {name(m): {h: name(n) for h, n in e.items()} for m, e in raw.items()}


def rref(rows, width=5):
    a = [[Fraction(x) for x in row] for row in rows]
    p, pivots = 0, []
    for j in range(width):
        i = next((i for i in range(p, len(a)) if a[i][j]), None)
        if i is None:
            continue
        a[p], a[i] = a[i], a[p]
        v = a[p][j]
        a[p] = [x / v for x in a[p]]
        for i in range(len(a)):
            if i != p and a[i][j]:
                v = a[i][j]
                a[i] = [x - v * y for x, y in zip(a[i], a[p])]
        pivots.append(j)
        p += 1
    return a, pivots


def rows_for(channels):
    return [[int(h in pair) for h in LABELS] for pair in channels]


def linear_recovery(channels):
    rows = rows_for(channels)
    return len(rref(rows)[1]) == len(rref(rows + [TARGET])[1])


def null_witness(channels):
    a, pivots = rref(rows_for(channels))
    for free in (j for j in range(5) if j not in pivots):
        z = [Fraction(0) for _ in LABELS]
        z[free] = Fraction(1)
        for i, p in enumerate(pivots):
            z[p] = -a[i][free]
        if sum(x * y for x, y in zip(z, TARGET)):
            den = lcm(*(x.denominator for x in z))
            return tuple(int(den * x) for x in z)
    raise AssertionError("Expected a target-changing null vector")


def coefficients(channels):
    # Solve incidence^T w = TARGET, choosing zero for free coefficients.
    cs = sorted(channels)
    a = [[Fraction(int(h in e)) for e in cs] + [Fraction(TARGET[i])] for i, h in enumerate(LABELS)]
    a, pivots = rref(a, len(cs))
    w = [Fraction(0) for _ in cs]
    for i, p in enumerate(pivots):
        w[p] = a[i][-1]
    assert all(sum(w[j] * int(h in e) for j, e in enumerate(cs)) == TARGET[i] for i, h in enumerate(LABELS))
    return {e: str(x) for e, x in zip(cs, w) if x}


def component_partition(channels):
    adjacent = {h: set() for h in LABELS}
    for u, v in channels:
        adjacent[u].add(v)
        adjacent[v].add(u)
    remaining, output = set(LABELS), []
    while remaining:
        root = min(remaining)
        colors, todo, bipartite = {root: 0}, [root], True
        while todo:
            u = todo.pop()
            for v in adjacent[u]:
                if v not in colors:
                    colors[v] = 1 - colors[u]
                    todo.append(v)
                elif colors[v] == colors[u]:
                    bipartite = False
        remaining -= colors.keys()
        output.append((colors, bipartite))
    return output


def classification_result():
    matrices, graph = model()
    assert len(graph) == 10 and sum(map(len, graph.values())) == 30

    def q(s, e):
        a, b = map(LABELS.index, e)
        n = len(matrices[s][a] & matrices[s][b])
        assert n in (0, 3)
        return n // 3

    for s, edges in graph.items():
        for h, t in edges.items():
            assert graph[t][h] == s
            for e in CHANNELS + ("BC",):
                assert abs(q(t, e) - q(s, e)) == int(h in e)

    def trace(source, word):
        states = [source]
        for h in word:
            states.append(graph[states[-1]][h])
        counts = Counter(word)
        variations = {e: sum(abs(q(t, e) - q(s, e)) for s, t in zip(states, states[1:])) for e in CHANNELS + ("BC",)}
        assert all(variations[e] == counts[e[0]] + counts[e[1]] for e in variations)
        return states, variations, counts["B"] + counts["C"]

    def observed(states, channels):
        ans = []
        for s in states:
            value = tuple(q(s, e) for e in channels)
            if not ans or value != ans[-1]:
                ans.append(value)
        return ans

    all_sets = [frozenset(c) for size in range(10) for c in combinations(CHANNELS, size)]
    recover, bounded, exact_trace, q_factor, full_counts_trace, total_count_trace, full_counts_linear = [], [], [], [], [], [], []
    aggregate_counterexamples = trace_alias_counterexamples = 0
    for selected in all_sets:
        cs = sorted(selected)
        projection = {s: tuple(q(s, e) for e in cs) for s in graph}
        signatures = {h: tuple(int(h in e) for e in cs) for h in LABELS}
        covered = all(any(h in e for e in cs) for h in "BC")
        parts = component_partition(cs)
        connected = any("B" in colors and "C" in colors for colors, _ in parts)
        signed_criterion = all(not bip or sum((1 if color == 0 else -1) * TARGET[LABELS.index(h)] for h, color in colors.items()) == 0 for colors, bip in parts)
        lin = linear_recovery(cs)
        assert lin == signed_criterion
        weight_sets, label_sets, blind_critical, any_blind = {}, {}, False, False
        for s, edges in graph.items():
            for h, t in edges.items():
                key = (projection[s], projection[t])
                critical = int(h in "BC")
                if key[0] == key[1]:
                    any_blind = True
                    blind_critical |= bool(critical)
                else:
                    weight_sets.setdefault(key, set()).add(critical)
                    label_sets.setdefault(key, set()).add(h)
        exact = not blind_critical and all(len(v) == 1 for v in weight_sets.values())
        factor_sets = {}
        for s in graph:
            factor_sets.setdefault(projection[s], set()).add(q(s, "BC"))
        factor = all(len(v) == 1 for v in factor_sets.values())
        assert covered == (not blind_critical)
        assert exact == connected == factor
        counts_exact = not any_blind and all(len(v) == 1 for v in label_sets.values())
        assert counts_exact == (len(parts) == 1)
        if lin:
            recover.append(selected)
        else:
            z = null_witness(cs)
            words = []
            for sign in (1, -1):
                w = "".join(h * (2 * max(sign * z[LABELS.index(h)], 0)) for h in "ABC")
                w += "A"
                w += "".join(h * (2 * max(sign * z[LABELS.index(h)], 0)) for h in "DE")
                w += "A"
                words.append(w)
            outcomes = [trace("ABC", w) for w in words]
            assert outcomes[0][0][-1] == outcomes[1][0][-1] == "ABC"
            assert all(outcomes[0][1][e] == outcomes[1][1][e] for e in cs)
            assert outcomes[0][2] != outcomes[1][2]
            aggregate_counterexamples += 1
        if covered:
            bounded.append(selected)
        if exact:
            exact_trace.append(selected)
        elif covered:
            collision = next((h, j) for h in "BC" for j in "ADE" if signatures[h] == signatures[j])
            h, j = collision
            source = next(s for s in graph if h in s and j in s)
            p, v, critical_h = trace(source, h * 2)
            r, w, critical_j = trace(source, j * 2)
            assert p[-1] == r[-1] == source
            assert observed(p, cs) == observed(r, cs)
            assert critical_h == 2 and critical_j == 0
            trace_alias_counterexamples += 1
        if factor:
            q_factor.append(selected)
        if counts_exact:
            full_counts_trace.append(selected)
        if not any_blind:
            total_count_trace.append(selected)
        if len(rref(rows_for(cs))[1]) == 5:
            full_counts_linear.append(selected)

    def summary(families):
        fam = set(families)
        minimal = sorted((sorted(s) for s in fam if not any(s - {e} in fam for e in s)), key=lambda s: (len(s), s))
        return {"families": len(fam), "counts_by_channel_count": dict(sorted(Counter(map(len, fam)).items())), "minimum_channel_count": min(map(len, fam)), "inclusion_minimal_sets": minimal}

    results = {"aggregate_exact": summary(recover), "finite_upper_bound": summary(bounded), "complete_joint_trace_exact": summary(exact_trace)}
    assert [results[k]["families"] for k in ("finite_upper_bound", "complete_joint_trace_exact", "aggregate_exact")] == [392, 362, 256]
    assert [results[k]["minimum_channel_count"] for k in ("finite_upper_bound", "complete_joint_trace_exact", "aggregate_exact")] == [2, 2, 3]
    results["minimal_linear_certificates"] = [{"channels": s, "coefficients": coefficients(s)} for s in results["aggregate_exact"]["inclusion_minimal_sets"]]
    results["complete_joint_trace_all_operation_counts"] = summary(full_counts_trace)
    results["complete_joint_trace_total_operation_count"] = summary(total_count_trace)
    results["aggregate_all_operation_counts"] = summary(full_counts_linear)

    # Every minimal bound pair also admits an explicit binary detector.
    detector_rows = []
    for cs in results["finite_upper_bound"]["inclusion_minimal_sets"]:
        assert len(cs) == 2
        toggled = set()
        for s, edges in graph.items():
            value = q(s, cs[0]) ^ q(s, cs[1])
            for h, t in edges.items():
                change = value != (q(t, cs[0]) ^ q(t, cs[1]))
                if change:
                    toggled.add(h)
                assert change == bool(sum(h in e for e in cs) % 2)
                if h in "BC":
                    assert change
        detector_rows.append({"channels": cs, "binary_xor_toggles_on": sorted(toggled), "exact_critical_detector": toggled == set("BC")})
    assert sum(r["exact_critical_detector"] for r in detector_rows) == 3
    results["minimal_binary_detectors"] = detector_rows

    # All-history identities follow edgewise; these independent bounded walks
    # additionally exercise acquisition formulas with stutter compression.
    checked = 0
    def visit(source, word, remaining):
        nonlocal checked
        states, v, c = trace(source, word)
        checked += 1
        joint = observed(states, ("AB", "AC"))
        recovered = sum(sum(x != y for x, y in zip(u, w)) == 1 for u, w in zip(joint, joint[1:]))
        assert recovered == c
        delta = [u[0] - u[1] for u in joint]
        compressed_delta = [x for i, x in enumerate(delta) if i == 0 or x != delta[i - 1]]
        assert sum(abs(y - x) == 1 for x, y in zip(compressed_delta, compressed_delta[1:])) == c
        assert all(q(s, "BC") == int(q(s, "AB") == q(s, "AC")) for s in states)
        assert c == v["AB"] - v["AD"] + v["CD"]
        assert c <= v["AB"] + v["AC"]
        assert c <= v["AB"] + v["CD"]
        if remaining:
            for h in graph[states[-1]]:
                visit(source, word + h, remaining - 1)
    for source in sorted(graph):
        visit(source, "", 6)
    assert checked == 10930

    examples = {}
    for source, words, cs in [("ABC", ("AA", "BBCC"), ("AB", "AC")), ("ABC", ("AA", "BB"), ("AB", "CD"))]:
        data = []
        for word in words:
            states, v, c = trace(source, word)
            data.append({"word": word, "states": states, "critical_count": c, "variations": {e: v[e] for e in cs}, "joint_change_trace": observed(states, cs), "marginal_change_traces": {e: observed(states, (e,)) for e in cs}})
        if cs == ("AB", "AC"):
            assert data[0]["variations"] == data[1]["variations"]
            assert data[0]["marginal_change_traces"] == data[1]["marginal_change_traces"]
            assert data[0]["joint_change_trace"] != data[1]["joint_change_trace"]
        else:
            assert data[0]["joint_change_trace"] == data[1]["joint_change_trace"]
        examples["_".join(cs)] = data

    output = {"status": "PASS", "component_states": len(graph), "directed_edges": 30, "channel_subsets_checked": len(all_sets), "classifications": results, "actual_history_aggregate_nonidentification_witnesses": aggregate_counterexamples, "bounded_but_nonexact_joint_trace_witnesses": trace_alias_counterexamples, "bounded_history_checks": {"maximum_length": 6, "histories": checked}, "examples": examples, "evidence_boundary": "All channels must concern the same persistent labels and bound scope. Complete change observation is an explicit premise. Exact two-channel trace recovery requires joint alignment; separate complete marginal traces do not supply it."}
    return output



def acquisition_scope_result():
    matrices, graph = model()
    def q(s, e="BC"):
        i, j = map(LABELS.index, e)
        return len(matrices[s][i] & matrices[s][j]) // 3
    def walk(source, word):
        states = [source]
        for h in word:
            states.append(graph[states[-1]][h])
        return states
    def compressed(values):
        return [v for i, v in enumerate(values) if not i or values[i-1] != v]
    def describe(source, word, channels=("AB", "AC")):
        states = walk(source, word)
        v = {e: sum(abs(q(t,e)-q(s,e)) for s,t in zip(states,states[1:]))
             for e in CHANNELS+("BC",)}
        counts = Counter(word)
        assert all(v[e] == counts[e[0]]+counts[e[1]] for e in v)
        c = counts["B"]+counts["C"]
        values = [q(s) for s in states]
        phases = values[0]+sum(a==0 and b==1 for a,b in zip(values,values[1:]))
        assert 2*phases == c+values[0]+values[-1]
        assert c == v["AB"]-v["AD"]+v["CD"]
        assert c <= v["BE"]+v["CE"]
        return {"source":source,"word":word,"states":states,"q":values,
                "critical_count":c,"phase_count":phases,"variations":v,
                "operation_counts":dict(sorted(counts.items())),
                "joint_change_trace":compressed([tuple(q(s,e) for e in channels) for s in states]),
                "marginal_change_traces":{e:compressed([q(s,e) for s in states]) for e in channels}}

    controls=[]
    for source,words,channels in [
        ("ABC",("ADDA","BBCC"),("AB","AC")),
        ("CDE",("CADDAC","CBBCCC"),("AB","AC")),
        ("ABC",("A","BDCE"),("AB","AC")),
        ("CDE",("CAAADB","CBBADB"),("AB","CD"))]:
        rows=[describe(source,w,channels) for w in words]
        assert rows[0]["states"][-1]==rows[1]["states"][-1]
        assert rows[0]["marginal_change_traces"]==rows[1]["marginal_change_traces"]
        assert rows[0]["critical_count"]!=rows[1]["critical_count"]
        if words!=("A","BDCE"):
            assert len(words[0])==len(words[1])
        if channels==("AB","AC"):
            assert rows[0]["joint_change_trace"]!=rows[1]["joint_change_trace"]
        else:
            assert rows[0]["joint_change_trace"]==rows[1]["joint_change_trace"]
        if source=="CDE" and channels==("AB","AC"):
            assert [rows[0]["states"][i] for i in (0,1,5,6)]==[rows[1]["states"][i] for i in (0,1,5,6)]
        controls.append({"channels":list(channels),"histories":rows})

    baseline=describe("CDE","CADB")
    existence_control=[describe("CDE",w,("BE","CE")) for w in ("E","CADB")]
    assert all(r["variations"]["BE"]==r["variations"]["CE"]==1 for r in existence_control)
    assert existence_control[0]["marginal_change_traces"]==existence_control[1]["marginal_change_traces"]
    assert [r["critical_count"] for r in existence_control]==[0,2]
    assert 1 not in existence_control[0]["q"] and 1 in existence_control[1]["q"]
    unbounded_length=[]
    for m in range(13):
        row=describe("CDE","CA"+"EE"*m+"DB")
        assert row["joint_change_trace"]==baseline["joint_change_trace"]
        assert [row["variations"][e] for e in ("AB","AD","CD")]==[2,2,2]
        assert row["critical_count"]==2
        unbounded_length.append({"m":m,"word":row["word"],"length":len(row["word"]),
                                 "critical_count":2,"selected_variations":[2,2,2]})
    two_aggregate_examples=[]
    for m in range(10):
        row=describe("CDE","C"+"A"*(2*m+1)+"DB")
        assert row["variations"]["BE"]==row["variations"]["CE"]==1
        assert row["critical_count"]==2 and row["phase_count"]==1
        two_aggregate_examples.append({"m":m,"word":row["word"],"critical_count":2,
                                       "vBE":1,"vCE":1,"length":len(row["word"])})

    closed=[]
    for source in sorted(graph):
        word="BB" if "B" in graph[source] else "CC" if "C" in graph[source] else "ABBA"
        row=describe(source,word)
        assert row["states"][-1]==source and row["critical_count"]==2
        closed.append(row)
    insertion=[]
    for r in range(6):
        word="C"+"BB"*r+"ADB"
        row=describe("CDE",word)
        positions=[0,1,2+2*r,3+2*r,4+2*r]
        assert [row["states"][i] for i in positions]==["CDE","ABC","ADE","BCD","ABE"]
        assert row["critical_count"]==2+2*r and row["phase_count"]==1+r
        insertion.append({"inserted_returns":r,"word":word,"retained_occurrence_positions":positions,
                          "critical_count":row["critical_count"],"phase_count":row["phase_count"]})

    count_identity_checks=0
    bound_pair_rows=[]
    for pair in combinations(CHANNELS,2):
        if not all(any(h in e for e in pair) for h in "BC"):
            continue
        count_identity_checks+=1
        minimum=sum(h in e for e in pair for h in "ABCD")
        baseline_sum=sum(baseline["variations"][e] for e in pair)
        assert minimum==baseline_sum
        bound_pair_rows.append({"channels":list(pair),"minimum_sum_with_required_A_B_C_D":minimum,
                                "can_meet_bound_three":minimum<=3})
    assert count_identity_checks==9
    assert sum(r["can_meet_bound_three"] for r in bound_pair_rows)==5

    language_result=aggregate_language_result(graph)
    return {"status":"PASS","strong_marginal_and_joint_alias_controls":controls,
            "equality_occurrence_premise_control":existence_control,
            "same_joint_trace_and_three_variations_unbounded_length":unbounded_length,
            "two_independent_variations_unbounded_length":two_aggregate_examples,
            "critical_closed_returns_at_all_states":closed,
            "sparse_packet_insertion_family":insertion,
            "bound_pairs_for_fixed_CADB_counts":bound_pair_rows,
            "three_aggregate_exact_language":language_result}


def aggregate_language_result(graph):
    """All-length DFA/NFA equivalence for exact variations AB=AD=CD=2."""
    initial=("CDE",(0,0,0,0),False,False)
    def original_next(node,h):
        if node is None:
            return None
        s,counts,has_abc,has_bcd=node
        if h not in graph[s]:
            return None
        updated=list(counts)
        if h in "ABCD":
            updated["ABCD".index(h)]+=1
        a,b,c,d=updated
        if max(a+b,a+d,c+d)>2:
            return None
        t=graph[s][h]
        return (t,tuple(updated),has_abc or t=="ABC",has_bcd or t=="BCD")
    def original_accept(node):
        if node is None:
            return False
        s,(a,b,c,d),has_abc,has_bcd=node
        return s=="ABE" and (a+b,a+d,c+d)==(2,2,2) and has_abc and has_bcd
    pattern_initial=frozenset({("F",0,0),("R",0,0)})
    def pattern_next(nodes,h):
        out=set()
        for branch,k,parity in nodes:
            spine="CADB" if branch=="F" else "BDAC"
            if h=="E":
                if k in (0,2,4):
                    out.add((branch,k,1-parity))
            elif k<4 and h==spine[k]:
                required=int(branch=="R" and k==0)
                if parity==required:
                    out.add((branch,k+1,0))
        return frozenset(out)
    def pattern_accept(nodes):
        return any(k==4 and parity==int(branch=="R") for branch,k,parity in nodes)
    start=(initial,pattern_initial)
    pending,seen=deque([start]),{start}
    checks=edges=0
    while pending:
        original,pattern=pending.popleft()
        assert original_accept(original)==pattern_accept(pattern),(original,pattern)
        checks+=1
        for h in LABELS:
            nxt=(original_next(original,h),pattern_next(pattern,h))
            edges+=1
            if nxt not in seen:
                seen.add(nxt)
                pending.append(nxt)

    families=[]
    instances=0
    for m in range(15):
        forward,reverse=set(),set()
        for i in range(m+1):
            for j in range(m-i+1):
                k=m-i-j
                forward.add("E"*(2*i)+"CA"+"E"*(2*j)+"DB"+"E"*(2*k))
        if m:
            for i in range(m):
                for j in range(m-i):
                    k=m-1-i-j
                    reverse.add("E"*(2*i+1)+"BD"+"E"*(2*j)+"AC"+"E"*(2*k+1))
        assert not forward&reverse
        assert len(forward)==(m+1)*(m+2)//2
        assert len(reverse)==m*(m+1)//2
        assert len(forward|reverse)==(m+1)**2
        for word in forward|reverse:
            original,pattern=initial,pattern_initial
            for h in word:
                original=original_next(original,h)
                pattern=pattern_next(pattern,h)
            assert original_accept(original) and pattern_accept(pattern)
            assert len(word)==4+2*m
            instances+=1
        row={"m":m,"length":4+2*m,"forward_histories":len(forward),
             "reverse_histories":len(reverse),"all_histories":len(forward|reverse)}
        if m<=1:
            row["words"]=sorted(forward|reverse)
        families.append(row)
    assert instances==1240
    return {"status":"PASS","history_length_cutoff_for_equivalence":None,
            "equivalence_product_states":checks,"equivalence_product_edges":edges,
            "finite_family_instances":instances,"family_counts":families,
            "premises":{"full_start":"CDE","full_end":"ABE",
                        "exact_variations":{"AB":2,"AD":2,"CD":2},
                        "actual_role_reports":["ABC","BCD"],"role_order_supplied":False},
            "exact_language":["(EE)*CA(EE)*DB(EE)*","E(EE)*BD(EE)*ACE(EE)*"]}


def main():
    classification=classification_result()
    scope=acquisition_scope_result()
    output={"status":"PASS","original_model_modified":False,
            "acquisition_completeness_assumed_when_stated":True,
            "classification":classification,"scope_and_language":scope}
    print(json.dumps(output,indent=2,sort_keys=True))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O: assertions are verification checks.")
    main()
````
<!-- artifact-end: relation_effect_acquisition_check.py -->

</details>

<details>
<summary>relation_effect_acquisition_results.json — full recorded result</summary>

**UTF-8 bytes:** 68513  
**SHA-256:** `2b258b1dc7e2d5eb904d546a73a82a36d4b989a35a577a0833ff369f77e3329f`

<!-- artifact-begin: relation_effect_acquisition_results.json -->
````json
{
  "acquisition_completeness_assumed_when_stated": true,
  "classification": {
    "actual_history_aggregate_nonidentification_witnesses": 256,
    "bounded_but_nonexact_joint_trace_witnesses": 30,
    "bounded_history_checks": {
      "histories": 10930,
      "maximum_length": 6
    },
    "channel_subsets_checked": 512,
    "classifications": {
      "aggregate_all_operation_counts": {
        "counts_by_channel_count": {
          "5": 81,
          "6": 78,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 205,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "BD"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "BE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "BD",
            "BE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "BD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "BD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "AD",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "BD",
            "BE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "AE",
            "BE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "BE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AD",
            "AE",
            "BD",
            "CD"
          ],
          [
            "AB",
            "AD",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AB",
            "AD",
            "AE",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AD",
            "AE",
            "BE",
            "CE"
          ],
          [
            "AB",
            "AD",
            "AE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AD",
            "AE",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AD",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AD",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AB",
            "AD",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AD",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AD",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AD",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AE",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AE",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AB",
            "AE",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AE",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AE",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AE",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "BD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "BD",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AB",
            "BD",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "BE",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BD",
            "CD"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BD",
            "DE"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BE",
            "CD"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BE",
            "CE"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BE",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AC",
            "AD",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "BE",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AC",
            "AE",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "BE",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AC",
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AC",
            "BD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AC",
            "BD",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AC",
            "BD",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AC",
            "BE",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AD",
            "BD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AD",
            "BD",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AD",
            "BD",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AD",
            "BE",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AE",
            "BD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AE",
            "BD",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AE",
            "BD",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AE",
            "BE",
            "CD",
            "CE",
            "DE"
          ]
        ],
        "minimum_channel_count": 5
      },
      "aggregate_exact": {
        "counts_by_channel_count": {
          "3": 6,
          "4": 36,
          "5": 90,
          "6": 78,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 256,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AD",
            "CD"
          ],
          [
            "AB",
            "AE",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BD"
          ],
          [
            "AC",
            "AE",
            "BE"
          ],
          [
            "BD",
            "CE",
            "DE"
          ],
          [
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "BE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "CD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AD",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AB",
            "AE",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AC",
            "AD",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CE",
            "DE"
          ]
        ],
        "minimum_channel_count": 3
      },
      "complete_joint_trace_all_operation_counts": {
        "counts_by_channel_count": {
          "4": 75,
          "5": 111,
          "6": 82,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 314,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AC",
            "AD",
            "AE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "BE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "AD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "AE",
            "BD"
          ],
          [
            "AB",
            "AC",
            "AE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "AE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "BE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "BD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "BE",
            "DE"
          ],
          [
            "AB",
            "AC",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AC",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AC",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AD",
            "AE",
            "CD"
          ],
          [
            "AB",
            "AD",
            "AE",
            "CE"
          ],
          [
            "AB",
            "AD",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AD",
            "BE",
            "CE"
          ],
          [
            "AB",
            "AD",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AD",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AE",
            "BD",
            "CD"
          ],
          [
            "AB",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AB",
            "AE",
            "CD",
            "CE"
          ],
          [
            "AB",
            "AE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AE",
            "CE",
            "DE"
          ],
          [
            "AB",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AB",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AB",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AB",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AB",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AB",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BD"
          ],
          [
            "AC",
            "AD",
            "AE",
            "BE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "BE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BD",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BE",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BE",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "BE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "CD"
          ],
          [
            "AC",
            "AE",
            "BD",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BE",
            "CD"
          ],
          [
            "AC",
            "AE",
            "BE",
            "DE"
          ],
          [
            "AC",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AC",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AC",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AC",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AC",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AC",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AC",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AC",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CD"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CD"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CE"
          ],
          [
            "AD",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AD",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AD",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AD",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AD",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AD",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AD",
            "BE",
            "CE",
            "DE"
          ],
          [
            "AE",
            "BD",
            "BE",
            "CD"
          ],
          [
            "AE",
            "BD",
            "BE",
            "CE"
          ],
          [
            "AE",
            "BD",
            "CD",
            "CE"
          ],
          [
            "AE",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AE",
            "BD",
            "CE",
            "DE"
          ],
          [
            "AE",
            "BE",
            "CD",
            "CE"
          ],
          [
            "AE",
            "BE",
            "CD",
            "DE"
          ],
          [
            "AE",
            "BE",
            "CE",
            "DE"
          ]
        ],
        "minimum_channel_count": 4
      },
      "complete_joint_trace_exact": {
        "counts_by_channel_count": {
          "2": 3,
          "3": 27,
          "4": 90,
          "5": 114,
          "6": 82,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 362,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AC"
          ],
          [
            "BD",
            "CD"
          ],
          [
            "BE",
            "CE"
          ],
          [
            "AB",
            "AD",
            "CD"
          ],
          [
            "AB",
            "AE",
            "CE"
          ],
          [
            "AC",
            "AD",
            "BD"
          ],
          [
            "AC",
            "AE",
            "BE"
          ],
          [
            "BD",
            "CE",
            "DE"
          ],
          [
            "BE",
            "CD",
            "DE"
          ],
          [
            "AB",
            "AD",
            "CE",
            "DE"
          ],
          [
            "AB",
            "AE",
            "CD",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BE",
            "DE"
          ],
          [
            "AC",
            "AE",
            "BD",
            "DE"
          ],
          [
            "AD",
            "AE",
            "BD",
            "CE"
          ],
          [
            "AD",
            "AE",
            "BE",
            "CD"
          ]
        ],
        "minimum_channel_count": 2
      },
      "complete_joint_trace_total_operation_count": {
        "counts_by_channel_count": {
          "3": 21,
          "4": 81,
          "5": 111,
          "6": 82,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 341,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AC",
            "DE"
          ],
          [
            "AB",
            "AD",
            "CE"
          ],
          [
            "AB",
            "AE",
            "CD"
          ],
          [
            "AB",
            "BD",
            "CE"
          ],
          [
            "AB",
            "BE",
            "CD"
          ],
          [
            "AB",
            "CD",
            "CE"
          ],
          [
            "AB",
            "CD",
            "DE"
          ],
          [
            "AB",
            "CE",
            "DE"
          ],
          [
            "AC",
            "AD",
            "BE"
          ],
          [
            "AC",
            "AE",
            "BD"
          ],
          [
            "AC",
            "BD",
            "BE"
          ],
          [
            "AC",
            "BD",
            "CE"
          ],
          [
            "AC",
            "BD",
            "DE"
          ],
          [
            "AC",
            "BE",
            "CD"
          ],
          [
            "AC",
            "BE",
            "DE"
          ],
          [
            "AD",
            "BD",
            "CE"
          ],
          [
            "AD",
            "BE",
            "CD"
          ],
          [
            "AD",
            "BE",
            "CE"
          ],
          [
            "AE",
            "BD",
            "CD"
          ],
          [
            "AE",
            "BD",
            "CE"
          ],
          [
            "AE",
            "BE",
            "CD"
          ],
          [
            "AB",
            "AC",
            "AD",
            "AE"
          ],
          [
            "AD",
            "BD",
            "CD",
            "DE"
          ],
          [
            "AE",
            "BE",
            "CE",
            "DE"
          ]
        ],
        "minimum_channel_count": 3
      },
      "finite_upper_bound": {
        "counts_by_channel_count": {
          "2": 9,
          "3": 45,
          "4": 96,
          "5": 114,
          "6": 82,
          "7": 36,
          "8": 9,
          "9": 1
        },
        "families": 392,
        "inclusion_minimal_sets": [
          [
            "AB",
            "AC"
          ],
          [
            "AB",
            "CD"
          ],
          [
            "AB",
            "CE"
          ],
          [
            "AC",
            "BD"
          ],
          [
            "AC",
            "BE"
          ],
          [
            "BD",
            "CD"
          ],
          [
            "BD",
            "CE"
          ],
          [
            "BE",
            "CD"
          ],
          [
            "BE",
            "CE"
          ]
        ],
        "minimum_channel_count": 2
      },
      "minimal_binary_detectors": [
        {
          "binary_xor_toggles_on": [
            "B",
            "C"
          ],
          "channels": [
            "AB",
            "AC"
          ],
          "exact_critical_detector": true
        },
        {
          "binary_xor_toggles_on": [
            "A",
            "B",
            "C",
            "D"
          ],
          "channels": [
            "AB",
            "CD"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "A",
            "B",
            "C",
            "E"
          ],
          "channels": [
            "AB",
            "CE"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "A",
            "B",
            "C",
            "D"
          ],
          "channels": [
            "AC",
            "BD"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "A",
            "B",
            "C",
            "E"
          ],
          "channels": [
            "AC",
            "BE"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "B",
            "C"
          ],
          "channels": [
            "BD",
            "CD"
          ],
          "exact_critical_detector": true
        },
        {
          "binary_xor_toggles_on": [
            "B",
            "C",
            "D",
            "E"
          ],
          "channels": [
            "BD",
            "CE"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "B",
            "C",
            "D",
            "E"
          ],
          "channels": [
            "BE",
            "CD"
          ],
          "exact_critical_detector": false
        },
        {
          "binary_xor_toggles_on": [
            "B",
            "C"
          ],
          "channels": [
            "BE",
            "CE"
          ],
          "exact_critical_detector": true
        }
      ],
      "minimal_linear_certificates": [
        {
          "channels": [
            "AB",
            "AD",
            "CD"
          ],
          "coefficients": {
            "AB": "1",
            "AD": "-1",
            "CD": "1"
          }
        },
        {
          "channels": [
            "AB",
            "AE",
            "CE"
          ],
          "coefficients": {
            "AB": "1",
            "AE": "-1",
            "CE": "1"
          }
        },
        {
          "channels": [
            "AC",
            "AD",
            "BD"
          ],
          "coefficients": {
            "AC": "1",
            "AD": "-1",
            "BD": "1"
          }
        },
        {
          "channels": [
            "AC",
            "AE",
            "BE"
          ],
          "coefficients": {
            "AC": "1",
            "AE": "-1",
            "BE": "1"
          }
        },
        {
          "channels": [
            "BD",
            "CE",
            "DE"
          ],
          "coefficients": {
            "BD": "1",
            "CE": "1",
            "DE": "-1"
          }
        },
        {
          "channels": [
            "BE",
            "CD",
            "DE"
          ],
          "coefficients": {
            "BE": "1",
            "CD": "1",
            "DE": "-1"
          }
        },
        {
          "channels": [
            "AB",
            "AC",
            "AD",
            "AE",
            "DE"
          ],
          "coefficients": {
            "AB": "1",
            "AC": "1",
            "AD": "-1",
            "AE": "-1",
            "DE": "1"
          }
        },
        {
          "channels": [
            "AB",
            "AC",
            "BD",
            "BE",
            "DE"
          ],
          "coefficients": {
            "AB": "-1",
            "AC": "1",
            "BD": "1",
            "BE": "1",
            "DE": "-1"
          }
        },
        {
          "channels": [
            "AB",
            "AC",
            "CD",
            "CE",
            "DE"
          ],
          "coefficients": {
            "AB": "1",
            "AC": "-1",
            "CD": "1",
            "CE": "1",
            "DE": "-1"
          }
        },
        {
          "channels": [
            "AB",
            "AD",
            "BD",
            "BE",
            "CE"
          ],
          "coefficients": {
            "AB": "1",
            "AD": "-1",
            "BD": "1",
            "BE": "-1",
            "CE": "1"
          }
        },
        {
          "channels": [
            "AB",
            "AE",
            "BD",
            "BE",
            "CD"
          ],
          "coefficients": {
            "AB": "1",
            "AE": "-1",
            "BD": "-1",
            "BE": "1",
            "CD": "1"
          }
        },
        {
          "channels": [
            "AC",
            "AD",
            "BE",
            "CD",
            "CE"
          ],
          "coefficients": {
            "AC": "1",
            "AD": "-1",
            "BE": "1",
            "CD": "1",
            "CE": "-1"
          }
        },
        {
          "channels": [
            "AC",
            "AE",
            "BD",
            "CD",
            "CE"
          ],
          "coefficients": {
            "AC": "1",
            "AE": "-1",
            "BD": "1",
            "CD": "-1",
            "CE": "1"
          }
        },
        {
          "channels": [
            "AD",
            "AE",
            "BD",
            "CD",
            "DE"
          ],
          "coefficients": {
            "AD": "-1",
            "AE": "1",
            "BD": "1",
            "CD": "1",
            "DE": "-1"
          }
        },
        {
          "channels": [
            "AD",
            "AE",
            "BE",
            "CE",
            "DE"
          ],
          "coefficients": {
            "AD": "1",
            "AE": "-1",
            "BE": "1",
            "CE": "1",
            "DE": "-1"
          }
        }
      ]
    },
    "component_states": 10,
    "directed_edges": 30,
    "evidence_boundary": "All channels must concern the same persistent labels and bound scope. Complete change observation is an explicit premise. Exact two-channel trace recovery requires joint alignment; separate complete marginal traces do not supply it.",
    "examples": {
      "AB_AC": [
        {
          "critical_count": 0,
          "joint_change_trace": [
            [
              1,
              1
            ],
            [
              0,
              0
            ],
            [
              1,
              1
            ]
          ],
          "marginal_change_traces": {
            "AB": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ],
            "AC": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ]
          },
          "states": [
            "ABC",
            "ADE",
            "ABC"
          ],
          "variations": {
            "AB": 2,
            "AC": 2
          },
          "word": "AA"
        },
        {
          "critical_count": 4,
          "joint_change_trace": [
            [
              1,
              1
            ],
            [
              0,
              1
            ],
            [
              1,
              1
            ],
            [
              1,
              0
            ],
            [
              1,
              1
            ]
          ],
          "marginal_change_traces": {
            "AB": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ],
            "AC": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ]
          },
          "states": [
            "ABC",
            "BDE",
            "ABC",
            "CDE",
            "ABC"
          ],
          "variations": {
            "AB": 2,
            "AC": 2
          },
          "word": "BBCC"
        }
      ],
      "AB_CD": [
        {
          "critical_count": 0,
          "joint_change_trace": [
            [
              1,
              0
            ],
            [
              0,
              0
            ],
            [
              1,
              0
            ]
          ],
          "marginal_change_traces": {
            "AB": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ],
            "CD": [
              [
                0
              ]
            ]
          },
          "states": [
            "ABC",
            "ADE",
            "ABC"
          ],
          "variations": {
            "AB": 2,
            "CD": 0
          },
          "word": "AA"
        },
        {
          "critical_count": 2,
          "joint_change_trace": [
            [
              1,
              0
            ],
            [
              0,
              0
            ],
            [
              1,
              0
            ]
          ],
          "marginal_change_traces": {
            "AB": [
              [
                1
              ],
              [
                0
              ],
              [
                1
              ]
            ],
            "CD": [
              [
                0
              ]
            ]
          },
          "states": [
            "ABC",
            "BDE",
            "ABC"
          ],
          "variations": {
            "AB": 2,
            "CD": 0
          },
          "word": "BB"
        }
      ]
    },
    "status": "PASS"
  },
  "original_model_modified": false,
  "scope_and_language": {
    "bound_pairs_for_fixed_CADB_counts": [
      {
        "can_meet_bound_three": false,
        "channels": [
          "AB",
          "AC"
        ],
        "minimum_sum_with_required_A_B_C_D": 4
      },
      {
        "can_meet_bound_three": false,
        "channels": [
          "AB",
          "CD"
        ],
        "minimum_sum_with_required_A_B_C_D": 4
      },
      {
        "can_meet_bound_three": true,
        "channels": [
          "AB",
          "CE"
        ],
        "minimum_sum_with_required_A_B_C_D": 3
      },
      {
        "can_meet_bound_three": false,
        "channels": [
          "AC",
          "BD"
        ],
        "minimum_sum_with_required_A_B_C_D": 4
      },
      {
        "can_meet_bound_three": true,
        "channels": [
          "AC",
          "BE"
        ],
        "minimum_sum_with_required_A_B_C_D": 3
      },
      {
        "can_meet_bound_three": false,
        "channels": [
          "BD",
          "CD"
        ],
        "minimum_sum_with_required_A_B_C_D": 4
      },
      {
        "can_meet_bound_three": true,
        "channels": [
          "BD",
          "CE"
        ],
        "minimum_sum_with_required_A_B_C_D": 3
      },
      {
        "can_meet_bound_three": true,
        "channels": [
          "BE",
          "CD"
        ],
        "minimum_sum_with_required_A_B_C_D": 3
      },
      {
        "can_meet_bound_three": true,
        "channels": [
          "BE",
          "CE"
        ],
        "minimum_sum_with_required_A_B_C_D": 2
      }
    ],
    "critical_closed_returns_at_all_states": [
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            1,
            1
          ],
          [
            0,
            1
          ],
          [
            1,
            1
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            1,
            0,
            1
          ],
          "AC": [
            1
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 2,
        "q": [
          1,
          0,
          1
        ],
        "source": "ABC",
        "states": [
          "ABC",
          "BDE",
          "ABC"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            1,
            0
          ],
          [
            0,
            0
          ],
          [
            1,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            1,
            0,
            1
          ],
          "AC": [
            0
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "ABD",
        "states": [
          "ABD",
          "BCE",
          "ABD"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            1,
            0
          ],
          [
            0,
            0
          ],
          [
            1,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            1,
            0,
            1
          ],
          "AC": [
            0
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "ABE",
        "states": [
          "ABE",
          "BCD",
          "ABE"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            1
          ],
          [
            0,
            0
          ],
          [
            0,
            1
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0
          ],
          "AC": [
            1,
            0,
            1
          ]
        },
        "operation_counts": {
          "C": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "ACD",
        "states": [
          "ACD",
          "BCE",
          "ACD"
        ],
        "variations": {
          "AB": 0,
          "AC": 2,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 0,
          "BE": 0,
          "CD": 2,
          "CE": 2,
          "DE": 0
        },
        "word": "CC"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            1
          ],
          [
            0,
            0
          ],
          [
            0,
            1
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0
          ],
          "AC": [
            1,
            0,
            1
          ]
        },
        "operation_counts": {
          "C": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "ACE",
        "states": [
          "ACE",
          "BCD",
          "ACE"
        ],
        "variations": {
          "AB": 0,
          "AC": 2,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 0,
          "BE": 0,
          "CD": 2,
          "CE": 2,
          "DE": 0
        },
        "word": "CC"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            0
          ],
          [
            1,
            1
          ],
          [
            0,
            1
          ],
          [
            1,
            1
          ],
          [
            0,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0,
            1,
            0,
            1,
            0
          ],
          "AC": [
            0,
            1,
            0
          ]
        },
        "operation_counts": {
          "A": 2,
          "B": 2
        },
        "phase_count": 2,
        "q": [
          1,
          1,
          0,
          1,
          1
        ],
        "source": "ADE",
        "states": [
          "ADE",
          "ABC",
          "BDE",
          "ABC",
          "ADE"
        ],
        "variations": {
          "AB": 4,
          "AC": 2,
          "AD": 2,
          "AE": 2,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "ABBA"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            0
          ],
          [
            1,
            0
          ],
          [
            0,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0,
            1,
            0
          ],
          "AC": [
            0
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 2,
        "q": [
          1,
          0,
          1
        ],
        "source": "BCD",
        "states": [
          "BCD",
          "ABE",
          "BCD"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            0
          ],
          [
            1,
            0
          ],
          [
            0,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0,
            1,
            0
          ],
          "AC": [
            0
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 2,
        "q": [
          1,
          0,
          1
        ],
        "source": "BCE",
        "states": [
          "BCE",
          "ABD",
          "BCE"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            1
          ],
          [
            1,
            1
          ],
          [
            0,
            1
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            0,
            1,
            0
          ],
          "AC": [
            1
          ]
        },
        "operation_counts": {
          "B": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "BDE",
        "states": [
          "BDE",
          "ABC",
          "BDE"
        ],
        "variations": {
          "AB": 2,
          "AC": 0,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 2,
          "BE": 2,
          "CD": 0,
          "CE": 0,
          "DE": 0
        },
        "word": "BB"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            1,
            0
          ],
          [
            1,
            1
          ],
          [
            1,
            0
          ]
        ],
        "marginal_change_traces": {
          "AB": [
            1
          ],
          "AC": [
            0,
            1,
            0
          ]
        },
        "operation_counts": {
          "C": 2
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          0
        ],
        "source": "CDE",
        "states": [
          "CDE",
          "ABC",
          "CDE"
        ],
        "variations": {
          "AB": 0,
          "AC": 2,
          "AD": 0,
          "AE": 0,
          "BC": 2,
          "BD": 0,
          "BE": 0,
          "CD": 2,
          "CE": 2,
          "DE": 0
        },
        "word": "CC"
      }
    ],
    "equality_occurrence_premise_control": [
      {
        "critical_count": 0,
        "joint_change_trace": [
          [
            0,
            1
          ],
          [
            1,
            0
          ]
        ],
        "marginal_change_traces": {
          "BE": [
            0,
            1
          ],
          "CE": [
            1,
            0
          ]
        },
        "operation_counts": {
          "E": 1
        },
        "phase_count": 0,
        "q": [
          0,
          0
        ],
        "source": "CDE",
        "states": [
          "CDE",
          "ABE"
        ],
        "variations": {
          "AB": 0,
          "AC": 0,
          "AD": 0,
          "AE": 1,
          "BC": 0,
          "BD": 0,
          "BE": 1,
          "CD": 0,
          "CE": 1,
          "DE": 1
        },
        "word": "E"
      },
      {
        "critical_count": 2,
        "joint_change_trace": [
          [
            0,
            1
          ],
          [
            0,
            0
          ],
          [
            1,
            0
          ]
        ],
        "marginal_change_traces": {
          "BE": [
            0,
            1
          ],
          "CE": [
            1,
            0
          ]
        },
        "operation_counts": {
          "A": 1,
          "B": 1,
          "C": 1,
          "D": 1
        },
        "phase_count": 1,
        "q": [
          0,
          1,
          1,
          1,
          0
        ],
        "source": "CDE",
        "states": [
          "CDE",
          "ABC",
          "ADE",
          "BCD",
          "ABE"
        ],
        "variations": {
          "AB": 2,
          "AC": 2,
          "AD": 2,
          "AE": 1,
          "BC": 2,
          "BD": 2,
          "BE": 1,
          "CD": 2,
          "CE": 1,
          "DE": 1
        },
        "word": "CADB"
      }
    ],
    "same_joint_trace_and_three_variations_unbounded_length": [
      {
        "critical_count": 2,
        "length": 4,
        "m": 0,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CADB"
      },
      {
        "critical_count": 2,
        "length": 6,
        "m": 1,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEDB"
      },
      {
        "critical_count": 2,
        "length": 8,
        "m": 2,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 10,
        "m": 3,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 12,
        "m": 4,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 14,
        "m": 5,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 16,
        "m": 6,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 18,
        "m": 7,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 20,
        "m": 8,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 22,
        "m": 9,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 24,
        "m": 10,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 26,
        "m": 11,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEEEEEEEEEDB"
      },
      {
        "critical_count": 2,
        "length": 28,
        "m": 12,
        "selected_variations": [
          2,
          2,
          2
        ],
        "word": "CAEEEEEEEEEEEEEEEEEEEEEEEEDB"
      }
    ],
    "sparse_packet_insertion_family": [
      {
        "critical_count": 2,
        "inserted_returns": 0,
        "phase_count": 1,
        "retained_occurrence_positions": [
          0,
          1,
          2,
          3,
          4
        ],
        "word": "CADB"
      },
      {
        "critical_count": 4,
        "inserted_returns": 1,
        "phase_count": 2,
        "retained_occurrence_positions": [
          0,
          1,
          4,
          5,
          6
        ],
        "word": "CBBADB"
      },
      {
        "critical_count": 6,
        "inserted_returns": 2,
        "phase_count": 3,
        "retained_occurrence_positions": [
          0,
          1,
          6,
          7,
          8
        ],
        "word": "CBBBBADB"
      },
      {
        "critical_count": 8,
        "inserted_returns": 3,
        "phase_count": 4,
        "retained_occurrence_positions": [
          0,
          1,
          8,
          9,
          10
        ],
        "word": "CBBBBBBADB"
      },
      {
        "critical_count": 10,
        "inserted_returns": 4,
        "phase_count": 5,
        "retained_occurrence_positions": [
          0,
          1,
          10,
          11,
          12
        ],
        "word": "CBBBBBBBBADB"
      },
      {
        "critical_count": 12,
        "inserted_returns": 5,
        "phase_count": 6,
        "retained_occurrence_positions": [
          0,
          1,
          12,
          13,
          14
        ],
        "word": "CBBBBBBBBBBADB"
      }
    ],
    "status": "PASS",
    "strong_marginal_and_joint_alias_controls": [
      {
        "channels": [
          "AB",
          "AC"
        ],
        "histories": [
          {
            "critical_count": 0,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                0,
                0
              ],
              [
                1,
                1
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1
              ],
              "AC": [
                1,
                0,
                1
              ]
            },
            "operation_counts": {
              "A": 2,
              "D": 2
            },
            "phase_count": 1,
            "q": [
              1,
              1,
              1,
              1,
              1
            ],
            "source": "ABC",
            "states": [
              "ABC",
              "ADE",
              "BCD",
              "ADE",
              "ABC"
            ],
            "variations": {
              "AB": 2,
              "AC": 2,
              "AD": 4,
              "AE": 2,
              "BC": 0,
              "BD": 2,
              "BE": 0,
              "CD": 2,
              "CE": 0,
              "DE": 2
            },
            "word": "ADDA"
          },
          {
            "critical_count": 4,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                0,
                1
              ],
              [
                1,
                1
              ],
              [
                1,
                0
              ],
              [
                1,
                1
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1
              ],
              "AC": [
                1,
                0,
                1
              ]
            },
            "operation_counts": {
              "B": 2,
              "C": 2
            },
            "phase_count": 3,
            "q": [
              1,
              0,
              1,
              0,
              1
            ],
            "source": "ABC",
            "states": [
              "ABC",
              "BDE",
              "ABC",
              "CDE",
              "ABC"
            ],
            "variations": {
              "AB": 2,
              "AC": 2,
              "AD": 0,
              "AE": 0,
              "BC": 4,
              "BD": 2,
              "BE": 2,
              "CD": 2,
              "CE": 2,
              "DE": 0
            },
            "word": "BBCC"
          }
        ]
      },
      {
        "channels": [
          "AB",
          "AC"
        ],
        "histories": [
          {
            "critical_count": 2,
            "joint_change_trace": [
              [
                1,
                0
              ],
              [
                1,
                1
              ],
              [
                0,
                0
              ],
              [
                1,
                1
              ],
              [
                1,
                0
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1
              ],
              "AC": [
                0,
                1,
                0,
                1,
                0
              ]
            },
            "operation_counts": {
              "A": 2,
              "C": 2,
              "D": 2
            },
            "phase_count": 1,
            "q": [
              0,
              1,
              1,
              1,
              1,
              1,
              0
            ],
            "source": "CDE",
            "states": [
              "CDE",
              "ABC",
              "ADE",
              "BCD",
              "ADE",
              "ABC",
              "CDE"
            ],
            "variations": {
              "AB": 2,
              "AC": 4,
              "AD": 4,
              "AE": 2,
              "BC": 2,
              "BD": 2,
              "BE": 0,
              "CD": 4,
              "CE": 2,
              "DE": 2
            },
            "word": "CADDAC"
          },
          {
            "critical_count": 6,
            "joint_change_trace": [
              [
                1,
                0
              ],
              [
                1,
                1
              ],
              [
                0,
                1
              ],
              [
                1,
                1
              ],
              [
                1,
                0
              ],
              [
                1,
                1
              ],
              [
                1,
                0
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1
              ],
              "AC": [
                0,
                1,
                0,
                1,
                0
              ]
            },
            "operation_counts": {
              "B": 2,
              "C": 4
            },
            "phase_count": 3,
            "q": [
              0,
              1,
              0,
              1,
              0,
              1,
              0
            ],
            "source": "CDE",
            "states": [
              "CDE",
              "ABC",
              "BDE",
              "ABC",
              "CDE",
              "ABC",
              "CDE"
            ],
            "variations": {
              "AB": 2,
              "AC": 4,
              "AD": 0,
              "AE": 0,
              "BC": 6,
              "BD": 2,
              "BE": 2,
              "CD": 4,
              "CE": 4,
              "DE": 0
            },
            "word": "CBBCCC"
          }
        ]
      },
      {
        "channels": [
          "AB",
          "AC"
        ],
        "histories": [
          {
            "critical_count": 0,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                0,
                0
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0
              ],
              "AC": [
                1,
                0
              ]
            },
            "operation_counts": {
              "A": 1
            },
            "phase_count": 1,
            "q": [
              1,
              1
            ],
            "source": "ABC",
            "states": [
              "ABC",
              "ADE"
            ],
            "variations": {
              "AB": 1,
              "AC": 1,
              "AD": 1,
              "AE": 1,
              "BC": 0,
              "BD": 0,
              "BE": 0,
              "CD": 0,
              "CE": 0,
              "DE": 0
            },
            "word": "A"
          },
          {
            "critical_count": 2,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                0,
                1
              ],
              [
                0,
                0
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0
              ],
              "AC": [
                1,
                0
              ]
            },
            "operation_counts": {
              "B": 1,
              "C": 1,
              "D": 1,
              "E": 1
            },
            "phase_count": 2,
            "q": [
              1,
              0,
              0,
              1,
              1
            ],
            "source": "ABC",
            "states": [
              "ABC",
              "BDE",
              "ACD",
              "BCE",
              "ADE"
            ],
            "variations": {
              "AB": 1,
              "AC": 1,
              "AD": 1,
              "AE": 1,
              "BC": 2,
              "BD": 2,
              "BE": 2,
              "CD": 2,
              "CE": 2,
              "DE": 2
            },
            "word": "BDCE"
          }
        ]
      },
      {
        "channels": [
          "AB",
          "CD"
        ],
        "histories": [
          {
            "critical_count": 2,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                1,
                0
              ],
              [
                0,
                0
              ],
              [
                1,
                0
              ],
              [
                0,
                0
              ],
              [
                0,
                1
              ],
              [
                1,
                1
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1,
                0,
                1
              ],
              "CD": [
                1,
                0,
                1
              ]
            },
            "operation_counts": {
              "A": 3,
              "B": 1,
              "C": 1,
              "D": 1
            },
            "phase_count": 1,
            "q": [
              0,
              1,
              1,
              1,
              1,
              1,
              0
            ],
            "source": "CDE",
            "states": [
              "CDE",
              "ABC",
              "ADE",
              "ABC",
              "ADE",
              "BCD",
              "ABE"
            ],
            "variations": {
              "AB": 4,
              "AC": 4,
              "AD": 4,
              "AE": 3,
              "BC": 2,
              "BD": 2,
              "BE": 1,
              "CD": 2,
              "CE": 1,
              "DE": 1
            },
            "word": "CAAADB"
          },
          {
            "critical_count": 4,
            "joint_change_trace": [
              [
                1,
                1
              ],
              [
                1,
                0
              ],
              [
                0,
                0
              ],
              [
                1,
                0
              ],
              [
                0,
                0
              ],
              [
                0,
                1
              ],
              [
                1,
                1
              ]
            ],
            "marginal_change_traces": {
              "AB": [
                1,
                0,
                1,
                0,
                1
              ],
              "CD": [
                1,
                0,
                1
              ]
            },
            "operation_counts": {
              "A": 1,
              "B": 3,
              "C": 1,
              "D": 1
            },
            "phase_count": 2,
            "q": [
              0,
              1,
              0,
              1,
              1,
              1,
              0
            ],
            "source": "CDE",
            "states": [
              "CDE",
              "ABC",
              "BDE",
              "ABC",
              "ADE",
              "BCD",
              "ABE"
            ],
            "variations": {
              "AB": 4,
              "AC": 2,
              "AD": 2,
              "AE": 1,
              "BC": 4,
              "BD": 4,
              "BE": 3,
              "CD": 2,
              "CE": 1,
              "DE": 1
            },
            "word": "CBBADB"
          }
        ]
      }
    ],
    "three_aggregate_exact_language": {
      "equivalence_product_edges": 365,
      "equivalence_product_states": 73,
      "exact_language": [
        "(EE)*CA(EE)*DB(EE)*",
        "E(EE)*BD(EE)*ACE(EE)*"
      ],
      "family_counts": [
        {
          "all_histories": 1,
          "forward_histories": 1,
          "length": 4,
          "m": 0,
          "reverse_histories": 0,
          "words": [
            "CADB"
          ]
        },
        {
          "all_histories": 4,
          "forward_histories": 3,
          "length": 6,
          "m": 1,
          "reverse_histories": 1,
          "words": [
            "CADBEE",
            "CAEEDB",
            "EBDACE",
            "EECADB"
          ]
        },
        {
          "all_histories": 9,
          "forward_histories": 6,
          "length": 8,
          "m": 2,
          "reverse_histories": 3
        },
        {
          "all_histories": 16,
          "forward_histories": 10,
          "length": 10,
          "m": 3,
          "reverse_histories": 6
        },
        {
          "all_histories": 25,
          "forward_histories": 15,
          "length": 12,
          "m": 4,
          "reverse_histories": 10
        },
        {
          "all_histories": 36,
          "forward_histories": 21,
          "length": 14,
          "m": 5,
          "reverse_histories": 15
        },
        {
          "all_histories": 49,
          "forward_histories": 28,
          "length": 16,
          "m": 6,
          "reverse_histories": 21
        },
        {
          "all_histories": 64,
          "forward_histories": 36,
          "length": 18,
          "m": 7,
          "reverse_histories": 28
        },
        {
          "all_histories": 81,
          "forward_histories": 45,
          "length": 20,
          "m": 8,
          "reverse_histories": 36
        },
        {
          "all_histories": 100,
          "forward_histories": 55,
          "length": 22,
          "m": 9,
          "reverse_histories": 45
        },
        {
          "all_histories": 121,
          "forward_histories": 66,
          "length": 24,
          "m": 10,
          "reverse_histories": 55
        },
        {
          "all_histories": 144,
          "forward_histories": 78,
          "length": 26,
          "m": 11,
          "reverse_histories": 66
        },
        {
          "all_histories": 169,
          "forward_histories": 91,
          "length": 28,
          "m": 12,
          "reverse_histories": 78
        },
        {
          "all_histories": 196,
          "forward_histories": 105,
          "length": 30,
          "m": 13,
          "reverse_histories": 91
        },
        {
          "all_histories": 225,
          "forward_histories": 120,
          "length": 32,
          "m": 14,
          "reverse_histories": 105
        }
      ],
      "finite_family_instances": 1240,
      "history_length_cutoff_for_equivalence": null,
      "premises": {
        "actual_role_reports": [
          "ABC",
          "BCD"
        ],
        "exact_variations": {
          "AB": 2,
          "AD": 2,
          "CD": 2
        },
        "full_end": "ABE",
        "full_start": "CDE",
        "role_order_supplied": false
      },
      "status": "PASS"
    },
    "two_independent_variations_unbounded_length": [
      {
        "critical_count": 2,
        "length": 4,
        "m": 0,
        "vBE": 1,
        "vCE": 1,
        "word": "CADB"
      },
      {
        "critical_count": 2,
        "length": 6,
        "m": 1,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAADB"
      },
      {
        "critical_count": 2,
        "length": 8,
        "m": 2,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 10,
        "m": 3,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 12,
        "m": 4,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 14,
        "m": 5,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 16,
        "m": 6,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 18,
        "m": 7,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 20,
        "m": 8,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAAAAAAAAAADB"
      },
      {
        "critical_count": 2,
        "length": 22,
        "m": 9,
        "vBE": 1,
        "vCE": 1,
        "word": "CAAAAAAAAAAAAAAAAAAADB"
      }
    ]
  },
  "status": "PASS"
}
````
<!-- artifact-end: relation_effect_acquisition_results.json -->

</details>

## Evidence E5: Invisible returns and the complete-readout criterion

The program and output below are the audited standalone source and its previously recorded result, preserved without changes.

<details>
<summary>acquisition_invisible_check.py — complete source</summary>

**UTF-8 bytes:** 12335  
**SHA-256:** `81afe45af6aeb331baa475a57069e80d101e6856d435fd8faf2d119ad4d1fe75`

<!-- artifact-begin: acquisition_invisible_check.py -->
````python
#!/usr/bin/env python3
"""Sparse snapshots and complete state-readout change traces.

Original rule only. Readout traces are observational inputs, not generated
physical records. A complete stutter trace preserves EVERY readout change.
"""
from collections import Counter, deque
from itertools import combinations
import json

LABELS='ABCDE'
FULL=63
FIRST=7

def matrix(name):
    return tuple(FIRST if h in name else FULL^FIRST for h in LABELS)

def enabled(m,h):
    return all(sum((c>>i)&1 for j,c in zip(LABELS,m) if j!=h)==2 for i in range(6))

def step(m,h):
    assert enabled(m,h)
    return tuple(c if j==h else FULL^c for j,c in zip(LABELS,m))

def state_name(m):
    assert all(c in (FIRST,FULL^FIRST) for c in m)
    return ''.join(h for h,c in zip(LABELS,m) if c==FIRST)

def model():
    states=[''.join(t) for t in combinations(LABELS,3)]
    graph={s:{h:state_name(step(matrix(s),h)) for h in LABELS if enabled(matrix(s),h)} for s in states}
    assert len(graph)==10 and sum(map(len,graph.values()))==30
    assert all(graph[t][h]==s for s,row in graph.items() for h,t in row.items())
    reachable={'ABC'};todo=['ABC']
    while todo:
        for t in graph[todo.pop()].values():
            if t not in reachable:reachable.add(t);todo.append(t)
    assert reachable==set(states)
    return graph

def overlap(s,a,b):
    m=matrix(s)
    return (m[LABELS.index(a)]&m[LABELS.index(b)]).bit_count()

def q(s):return overlap(s,'B','C')//3
def critical(h):return int(h in 'BC')

def walk(graph,source,word):
    path=[source]
    for h in word:path.append(graph[path[-1]][h])
    return tuple(path)

def collapse(values):
    out=[]
    for value in values:
        if not out or value!=out[-1]:out.append(value)
    return tuple(out)

def readout_trace(graph,f,source,word):
    return collapse(f[s] for s in walk(graph,source,word))

def reachable(adjacency,initial):
    seen=set(initial);todo=list(initial)
    while todo:
        for _,nxt in adjacency[todo.pop()]:
            if nxt not in seen:seen.add(nxt);todo.append(nxt)
    return seen

def first_path(adjacency,initial,targets):
    todo=deque(sorted(initial));parents={s:None for s in initial}
    while todo:
        node=todo.popleft()
        if node in targets:
            word=[];nodes=[node]
            while parents[node] is not None:
                previous,h=parents[node]
                word.append(h);nodes.append(previous);node=previous
            return tuple(reversed(nodes)),''.join(reversed(word))
        for h,nxt in adjacency[node]:
            if nxt not in parents:parents[nxt]=(node,h);todo.append(nxt)
    raise AssertionError('No path')

def analyze_complete_trace(graph,f,values,allowed_starts=None,allowed_ends=None):
    """Exact boundedness and, when finite, exact critical-count possibilities.

    Endpoint sets here are independent permitted sets. Additional endpoint
    pairing constraints must be retained separately, e.g. run per permitted pair.
    """
    values=tuple(values)
    assert values and all(a!=b for a,b in zip(values,values[1:]))
    starts=set(graph) if allowed_starts is None else set(allowed_starts)
    ends=set(graph) if allowed_ends is None else set(allowed_ends)
    nodes={(i,s) for i,a in enumerate(values) for s in graph if f[s]==a}
    adjacency={node:[] for node in nodes};reverse={node:[] for node in nodes}
    for i,s in sorted(nodes):
        for h,t in sorted(graph[s].items()):
            target=None
            if f[t]==values[i]:target=(i,t)
            elif i+1<len(values) and f[t]==values[i+1]:target=(i+1,t)
            if target is not None:
                adjacency[(i,s)].append((h,target));reverse[target].append((h,(i,s)))
    initial={(0,s) for s in starts if (0,s) in nodes}
    final={(len(values)-1,s) for s in ends if (len(values)-1,s) in nodes}
    forward=reachable(adjacency,initial)
    backward=reachable(reverse,final)
    feasible=forward&backward
    if not feasible:
        return {'status':'incompatible','possible_counts':[],'unbounded':False,'feasible_product_states':0}
    hidden=[(node,h,nxt) for node in sorted(feasible) for h,nxt in adjacency[node]
            if nxt in feasible and node[0]==nxt[0] and critical(h)]
    if hidden:
        node,h,nxt=hidden[0]
        prefix_nodes,prefix=first_path(adjacency,initial,{node})
        suffix_nodes,suffix=first_path(adjacency,{node},final)
        source=prefix_nodes[0][1];target=suffix_nodes[-1][1]
        assert graph[nxt[1]][h]==node[1] and f[node[1]]==f[nxt[1]]
        base=prefix+suffix
        for repetitions in range(5):
            word=prefix+h*(2*repetitions)+suffix
            assert readout_trace(graph,f,source,word)==values
            assert walk(graph,source,word)[-1]==target
            assert sum(map(critical,word))==sum(map(critical,base))+2*repetitions
        return {'status':'unbounded','unbounded':True,'feasible_product_states':len(feasible),
                'hidden_critical_edge':{'stage':node[0],'source':node[1],'operation':h,'target':nxt[1]},
                'witness_family':{'source':source,'target':target,'prefix':prefix,'repeatable_return':h*2,
                                  'suffix':suffix,'base_count':sum(map(critical,base)),'increment_per_return':2}}
    maximum=len(values)-1
    todo=deque((node,0,'',node[1]) for node in sorted(initial&feasible))
    seen={(node,0) for node in initial&feasible};answers={}
    while todo:
        node,count,word,source=todo.popleft()
        if node in final and count not in answers:
            assert readout_trace(graph,f,source,word)==values
            answers[count]={'source':source,'target':node[1],'word':word}
        for h,nxt in adjacency[node]:
            if nxt not in feasible:continue
            new=count+critical(h)
            assert new<=maximum
            key=(nxt,new)
            if key not in seen:
                seen.add(key);todo.append((nxt,new,word+h,source))
    assert answers
    return {'status':'identified' if len(answers)==1 else 'bounded_ambiguous','unbounded':False,
            'possible_counts':sorted(answers),'change_count_upper_bound':maximum,
            'feasible_product_states':len(feasible),'count_product_states':len(seen),
            'witnesses':{str(k):answers[k] for k in sorted(answers)}}

def main():
    graph=model()
    for s,row in graph.items():
        for h,t in row.items():assert q(t)==(q(s)^critical(h))

    # Any old observed occurrence remains the same occurrence under an explicit
    # order-preserving embedding; newly inserted occurrences receive fresh IDs.
    insertion_rows=[]
    for s in sorted(graph):
        safe=next(h for h in graph[s] if h not in 'BC')
        baseline=safe*2
        loop='BB' if 'B' in graph[s] else 'CC' if 'C' in graph[s] else 'ABBA'
        assert walk(graph,s,loop)[-1]==s and sum(map(critical,loop))==2
        base_path=walk(graph,s,baseline)
        for r in range(1,5):
            word=loop*r+baseline;path=walk(graph,s,word)
            embedding={0:0,1:len(loop)*r+1,2:len(loop)*r+2}
            assert all(base_path[i]==path[j] for i,j in embedding.items())
            assert sum(map(critical,word))==2*r
            # Two reports sharing old occurrence zero still share zero;
            # the old final occurrence stays distinct at the shifted endpoint.
            old_bindings={'start':0,'same_start_again':0,'end':2}
            new_bindings={report:embedding[i] for report,i in old_bindings.items()}
            assert new_bindings['start']==new_bindings['same_start_again']<new_bindings['end']
        insertion_rows.append({'state':s,'q':q(s),'baseline':baseline,'closed_insertion':loop,
                               'critical_increment':2,'full_state_restored':True})

    qf={s:q(s) for s in graph}
    delta={s:overlap(s,'A','B')-overlap(s,'A','C') for s in graph}
    pair={s:(overlap(s,'A','B'),overlap(s,'A','C')) for s in graph}
    single={s:overlap(s,'A','B') for s in graph}
    full={s:s for s in graph}
    constant={s:0 for s in graph}
    merged={s:'X' if s in ('ABC','CDE') else s for s in graph}
    leaves={s:int(q(s)==1 and s!='ADE') for s in graph}
    specs=[
        ('constant_readout',constant,(0,),{'ABC'},{'ABC'},'unbounded',None),
        ('single_overlap_AB_constant',single,(3,),{'ABC'},{'ABC'},'unbounded',None),
        ('full_state_trace',full,walk(graph,'CDE','CADB'),{'CDE'},{'ABE'},'identified',[2]),
        ('equality_change_trace',qf,(0,1,0),{'CDE'},{'ABE'},'identified',[2]),
        ('delta_change_trace',delta,(3,0,3),{'CDE'},{'ABE'},'identified',[2]),
        ('joint_AB_AC_change_trace',pair,readout_trace(graph,pair,'CDE','CADB'),{'CDE'},{'ABE'},'identified',[2]),
        ('hidden_edge_not_feasible_for_packet',merged,('ADE','BCD'),{'ADE'},{'BCD'},'identified',[0]),
        ('same_readout_hidden_edge_feasible',merged,('X',),{'ABC'},{'ABC'},'unbounded',None),
        ('all_critical_visible_but_count_not_identified',leaves,(0,1,0),None,None,'bounded_ambiguous',[0,1,2]),
        ('incompatible_full_trace',full,('ABC','ABE'),{'ABC'},{'ABE'},'incompatible',[]),
    ]
    cases=[]
    for title,f,values,starts,ends,expected,counts in specs:
        result=analyze_complete_trace(graph,f,values,starts,ends)
        assert result['status']==expected,(title,result)
        if counts is not None:assert result['possible_counts']==counts
        cases.append({'case':title,'values':values,'starts':None if starts is None else sorted(starts),
                      'ends':None if ends is None else sorted(ends),'analysis':result})

    # Direct per-edge classifiers for two sufficient readouts, without logging
    # the D/E operations that leave those readouts unchanged.
    for s,row in graph.items():
        for h,t in row.items():
            assert int(abs(delta[t]-delta[s])==3)==critical(h)
            changes=sum(a!=b for a,b in zip(pair[s],pair[t]))
            assert int(changes==1)==critical(h)

    compressed_family=[]
    for m in range(9):
        word='CA'+'EE'*m+'DB'
        assert readout_trace(graph,qf,'CDE',word)==(0,1,0)
        assert readout_trace(graph,delta,'CDE',word)==(3,0,3)
        assert sum(map(critical,word))==2 and len(word)==4+2*m
        compressed_family.append({'m':m,'word':word,'operation_count':len(word),'critical_count':2})
    # Complete change observation still does not anchor the outer scope to the phase.
    outside_suffix='CADBEE';inside_return='CAEEDB'
    assert Counter(outside_suffix)==Counter(inside_return)
    assert readout_trace(graph,delta,'CDE',outside_suffix)==readout_trace(graph,delta,'CDE',inside_return)==(3,0,3)
    assert not all(q(s) for s in walk(graph,'CDE',outside_suffix)[1:-1])
    assert all(q(s) for s in walk(graph,'CDE',inside_return)[1:-1])

    result={'status':'PASS','original_rule_modified':False,'physical_record_or_memory_added':False,
       'model_states':10,'directed_original_edges':30,
       'sparse_snapshot_insertions':insertion_rows,
       'sparse_packet_scope':'At least one gap permits insertion; no exact operation bound, complete change assertion, or certified adjacency blocks it. Existing observation occurrences are preserved by an order embedding.',
       'complete_stutter_trace_cases':cases,
       'generic_criterion':'On the reachable/co-reachable layered observation product, a same-stage critical edge exists iff the compatible critical count is unbounded; otherwise c is at most the number of observed readout changes.',
       'complete_trace_requirement':'Every actual change of f must be retained; arbitrary sparse f samples are not a complete stutter trace.',
       'exact_classifiers':{'delta':'critical iff absolute delta jump equals 3','joint_AB_AC':'critical iff exactly one coordinate changes'},
       'fixed_complete_change_trace_unknown_length_family':compressed_family,
       'phase_anchor_ablation':{'inside':inside_return,'outside_suffix':outside_suffix,
          'same_complete_delta_trace':[3,0,3],'same_exact_operation_counts':dict(sorted(Counter(inside_return).items())),
          'same_full_endpoints':['CDE','ABE'],'critical_count':2},
       'scope_boundary':'Acquisition completeness and scope provenance are observational obligations, not inferred from the trace values or manufactured by this checker.'}
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
````
<!-- artifact-end: acquisition_invisible_check.py -->

</details>

<details>
<summary>acquisition_invisible_results.json — full recorded result</summary>

**UTF-8 bytes:** 10661  
**SHA-256:** `b4ad473e8f4fff428a70e7ce131956dbf094b7b52220bc3be1b790cda85bc2a8`

<!-- artifact-begin: acquisition_invisible_results.json -->
````json
{
  "complete_stutter_trace_cases": [
    {
      "analysis": {
        "feasible_product_states": 10,
        "hidden_critical_edge": {
          "operation": "B",
          "source": "ABC",
          "stage": 0,
          "target": "BDE"
        },
        "status": "unbounded",
        "unbounded": true,
        "witness_family": {
          "base_count": 0,
          "increment_per_return": 2,
          "prefix": "",
          "repeatable_return": "BB",
          "source": "ABC",
          "suffix": "",
          "target": "ABC"
        }
      },
      "case": "constant_readout",
      "ends": [
        "ABC"
      ],
      "starts": [
        "ABC"
      ],
      "values": [
        0
      ]
    },
    {
      "analysis": {
        "feasible_product_states": 4,
        "hidden_critical_edge": {
          "operation": "C",
          "source": "ABC",
          "stage": 0,
          "target": "CDE"
        },
        "status": "unbounded",
        "unbounded": true,
        "witness_family": {
          "base_count": 0,
          "increment_per_return": 2,
          "prefix": "",
          "repeatable_return": "CC",
          "source": "ABC",
          "suffix": "",
          "target": "ABC"
        }
      },
      "case": "single_overlap_AB_constant",
      "ends": [
        "ABC"
      ],
      "starts": [
        "ABC"
      ],
      "values": [
        3
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 4,
        "count_product_states": 5,
        "feasible_product_states": 5,
        "possible_counts": [
          2
        ],
        "status": "identified",
        "unbounded": false,
        "witnesses": {
          "2": {
            "source": "CDE",
            "target": "ABE",
            "word": "CADB"
          }
        }
      },
      "case": "full_state_trace",
      "ends": [
        "ABE"
      ],
      "starts": [
        "CDE"
      ],
      "values": [
        "CDE",
        "ABC",
        "ADE",
        "BCD",
        "ABE"
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 2,
        "count_product_states": 16,
        "feasible_product_states": 16,
        "possible_counts": [
          2
        ],
        "status": "identified",
        "unbounded": false,
        "witnesses": {
          "2": {
            "source": "CDE",
            "target": "ABE",
            "word": "CCE"
          }
        }
      },
      "case": "equality_change_trace",
      "ends": [
        "ABE"
      ],
      "starts": [
        "CDE"
      ],
      "values": [
        0,
        1,
        0
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 2,
        "count_product_states": 10,
        "feasible_product_states": 10,
        "possible_counts": [
          2
        ],
        "status": "identified",
        "unbounded": false,
        "witnesses": {
          "2": {
            "source": "CDE",
            "target": "ABE",
            "word": "CCE"
          }
        }
      },
      "case": "delta_change_trace",
      "ends": [
        "ABE"
      ],
      "starts": [
        "CDE"
      ],
      "values": [
        3,
        0,
        3
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 3,
        "count_product_states": 10,
        "feasible_product_states": 10,
        "possible_counts": [
          2
        ],
        "status": "identified",
        "unbounded": false,
        "witnesses": {
          "2": {
            "source": "CDE",
            "target": "ABE",
            "word": "CADB"
          }
        }
      },
      "case": "joint_AB_AC_change_trace",
      "ends": [
        "ABE"
      ],
      "starts": [
        "CDE"
      ],
      "values": [
        [
          3,
          0
        ],
        [
          3,
          3
        ],
        [
          0,
          0
        ],
        [
          3,
          0
        ]
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 1,
        "count_product_states": 2,
        "feasible_product_states": 2,
        "possible_counts": [
          0
        ],
        "status": "identified",
        "unbounded": false,
        "witnesses": {
          "0": {
            "source": "ADE",
            "target": "BCD",
            "word": "D"
          }
        }
      },
      "case": "hidden_edge_not_feasible_for_packet",
      "ends": [
        "BCD"
      ],
      "starts": [
        "ADE"
      ],
      "values": [
        "ADE",
        "BCD"
      ]
    },
    {
      "analysis": {
        "feasible_product_states": 2,
        "hidden_critical_edge": {
          "operation": "C",
          "source": "ABC",
          "stage": 0,
          "target": "CDE"
        },
        "status": "unbounded",
        "unbounded": true,
        "witness_family": {
          "base_count": 0,
          "increment_per_return": 2,
          "prefix": "",
          "repeatable_return": "CC",
          "source": "ABC",
          "suffix": "",
          "target": "ABC"
        }
      },
      "case": "same_readout_hidden_edge_feasible",
      "ends": [
        "ABC"
      ],
      "starts": [
        "ABC"
      ],
      "values": [
        "X"
      ]
    },
    {
      "analysis": {
        "change_count_upper_bound": 2,
        "count_product_states": 27,
        "feasible_product_states": 17,
        "possible_counts": [
          0,
          1,
          2
        ],
        "status": "bounded_ambiguous",
        "unbounded": false,
        "witnesses": {
          "0": {
            "source": "ADE",
            "target": "ADE",
            "word": "AA"
          },
          "1": {
            "source": "ABD",
            "target": "ADE",
            "word": "BE"
          },
          "2": {
            "source": "ABD",
            "target": "ABD",
            "word": "BB"
          }
        }
      },
      "case": "all_critical_visible_but_count_not_identified",
      "ends": null,
      "starts": null,
      "values": [
        0,
        1,
        0
      ]
    },
    {
      "analysis": {
        "feasible_product_states": 0,
        "possible_counts": [],
        "status": "incompatible",
        "unbounded": false
      },
      "case": "incompatible_full_trace",
      "ends": [
        "ABE"
      ],
      "starts": [
        "ABC"
      ],
      "values": [
        "ABC",
        "ABE"
      ]
    }
  ],
  "complete_trace_requirement": "Every actual change of f must be retained; arbitrary sparse f samples are not a complete stutter trace.",
  "directed_original_edges": 30,
  "exact_classifiers": {
    "delta": "critical iff absolute delta jump equals 3",
    "joint_AB_AC": "critical iff exactly one coordinate changes"
  },
  "fixed_complete_change_trace_unknown_length_family": [
    {
      "critical_count": 2,
      "m": 0,
      "operation_count": 4,
      "word": "CADB"
    },
    {
      "critical_count": 2,
      "m": 1,
      "operation_count": 6,
      "word": "CAEEDB"
    },
    {
      "critical_count": 2,
      "m": 2,
      "operation_count": 8,
      "word": "CAEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 3,
      "operation_count": 10,
      "word": "CAEEEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 4,
      "operation_count": 12,
      "word": "CAEEEEEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 5,
      "operation_count": 14,
      "word": "CAEEEEEEEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 6,
      "operation_count": 16,
      "word": "CAEEEEEEEEEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 7,
      "operation_count": 18,
      "word": "CAEEEEEEEEEEEEEEDB"
    },
    {
      "critical_count": 2,
      "m": 8,
      "operation_count": 20,
      "word": "CAEEEEEEEEEEEEEEEEDB"
    }
  ],
  "generic_criterion": "On the reachable/co-reachable layered observation product, a same-stage critical edge exists iff the compatible critical count is unbounded; otherwise c is at most the number of observed readout changes.",
  "model_states": 10,
  "original_rule_modified": false,
  "phase_anchor_ablation": {
    "critical_count": 2,
    "inside": "CAEEDB",
    "outside_suffix": "CADBEE",
    "same_complete_delta_trace": [
      3,
      0,
      3
    ],
    "same_exact_operation_counts": {
      "A": 1,
      "B": 1,
      "C": 1,
      "D": 1,
      "E": 2
    },
    "same_full_endpoints": [
      "CDE",
      "ABE"
    ]
  },
  "physical_record_or_memory_added": false,
  "scope_boundary": "Acquisition completeness and scope provenance are observational obligations, not inferred from the trace values or manufactured by this checker.",
  "sparse_packet_scope": "At least one gap permits insertion; no exact operation bound, complete change assertion, or certified adjacency blocks it. Existing observation occurrences are preserved by an order embedding.",
  "sparse_snapshot_insertions": [
    {
      "baseline": "AA",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 1,
      "state": "ABC"
    },
    {
      "baseline": "AA",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "ABD"
    },
    {
      "baseline": "AA",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "ABE"
    },
    {
      "baseline": "AA",
      "closed_insertion": "CC",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "ACD"
    },
    {
      "baseline": "AA",
      "closed_insertion": "CC",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "ACE"
    },
    {
      "baseline": "AA",
      "closed_insertion": "ABBA",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 1,
      "state": "ADE"
    },
    {
      "baseline": "DD",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 1,
      "state": "BCD"
    },
    {
      "baseline": "EE",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 1,
      "state": "BCE"
    },
    {
      "baseline": "DD",
      "closed_insertion": "BB",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "BDE"
    },
    {
      "baseline": "DD",
      "closed_insertion": "CC",
      "critical_increment": 2,
      "full_state_restored": true,
      "q": 0,
      "state": "CDE"
    }
  ],
  "status": "PASS"
}
````
<!-- artifact-end: acquisition_invisible_results.json -->

</details>

