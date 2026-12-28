# Nonblocking active diagnosis in the two-sheet model

**RVE research record v2** · 2026-12-28 · Supporting research · `authority_effect = none`

Can an observer learn whether B will become available while leaving at least
one legal move in every state still consistent with the observations? This
study follows [decision loss under ambiguous observations](PULSEMECH_RVE_DECISION_LOSS_v0.md).
The [original research package](../../preservation/rve_active_diagnosis_v2/PULSEMECH_RVE_aktiv_felismeres_v2_RESEARCH.zip)
contains the Hungarian derivation, predictions, measurements and replay code.
Its [SHA-256 inventory](../../preservation/rve_active_diagnosis_v2/SHA256SUMS)
covers the complete ZIP.

## Observation and intervention

For an active binary incidence matrix with `2t + 1` named columns, let U
contain the rows of degree `t + 1` and V be its complement. A legal column
has support U. Executing it complements every other column. The observer
retains the first-sheet Gram matrix, A, its availability, the A/B overlap
and the sequence of executed names. The observer can temporarily exclude
names other than A and B. The executor can choose any remaining legal move.

Consider the initial readings where B is unavailable and both values of
the invariant bit `e = 1[B belongs to {U,V}]` are possible. For the odd
column weights in this study, learning this bit resolves subsequent B
availability from the retained readings.

## Threshold and cost

Count the initial V columns outside A and B. Let `u` be the largest count
among compatible starts with `e = 1`, and `v` the smallest with `e = 0`.
Under full exchangeability of the hidden names, a finite guarantee exists
exactly when `u < v`. On each even choice, withhold previously executed
hidden names that are currently available. Leave odd choices unrestricted.
With `r = u + 1`, this policy attains all three worst-case minima.

| Quantity | Minimum |
| --- | ---: |
| Executed moves | `2r` |
| Simultaneous exclusions | `r` |
| Cumulative exclusions | `r(r + 1)/2` |

For six rows and 13 columns, the cut calculation and direct enumeration
agree on 10,765 symmetry representatives covering 1,937,700 initial readings.
The table counts readings by the minimum length of an additional fixed-length
signal invariant under renaming all columns except A, including B.

| Extra bits | Initial readings |
| ---: | ---: |
| 0 | 713,520 |
| 1 | 1,111,500 |
| 2 | 112,680 |

The accompanying SQLite and filesystem experiments cover 40 parameter
settings across two controlled protocols. All 40 recorded outcomes match
the predictions. The choice restrictions are experimental assumptions.
The result does not establish a general property of storage systems or
change release policy. An unresolved reading remains `UNKNOWN`.

## Reproduction

From the repository root, verify the archive before unpacking it into a
fresh directory. The programs use the Python 3.11+ standard library.

```sh
set -eu
cd preservation/rve_active_diagnosis_v2
sha256sum -c SHA256SUMS
replay=$(mktemp -d)
python3 -m zipfile -e PULSEMECH_RVE_aktiv_felismeres_v2_RESEARCH.zip "$replay"
cd "$replay"
python3 -B verify.py
```

The full note is `PULSEMECH_RVE_aktiv_felismeres_v2.md` in the extracted
directory. The default replay uses preserved transition tables. To repeat
the measurements, run `python3 -B verify.py --live` in the same directory
on a host with SQLite foreign keys and hard-link support. The probes use
in-memory databases and temporary files. Local checksums establish byte
integrity. External replication and independent timestamping remain open.
