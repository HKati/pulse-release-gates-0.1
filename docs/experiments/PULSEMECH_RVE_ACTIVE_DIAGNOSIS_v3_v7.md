# When a return restores nonblocking diagnosis

**RVE research record v3–v7** · 2026-12-29 · Supporting research · `authority_effect = none`

Two systems can have the same transitions and the same distribution of
available operations in each phase, yet respond differently to the same
change. **Which menus belong to the same hidden start across phases matters.**

## The decisive example

In each v7 example, one of six possible starting rows is fixed but hidden.
The observer must determine its bit while leaving every compatible row at
least one legal response at every step. The environment may choose any
remaining response. Both examples initially lack a guaranteed strategy.

The three bit-1 rows are identical across the examples. Only the assignment
of the final phase's menus to the three bit-0 rows changes. Redirecting
response X from phase D back to the initial phase instead of E guarantees
a decision within five responses in the first system. In the second,
the environment can keep both bits possible indefinitely.

For the prefix followed by two alternating phases specified in v7 §3,
the test is exact. At each prefix phase, bit-0 rows offer every ordinary
name and bit-1 rows offer one each, plus a distinguishing response.
A return allows the observer to exclude the name seen there earlier.
Discard the ambiguity codes that require the redirected response at its
source. Diagnosis is guaranteed if and only if some prefix word leaves
no surviving code accepted by a compatible bit-1 row.

With three fixed bit-1 rows, the exhaustive comparison covered **18,424
systems**. Of these, 92 initially lacked a guarantee. Six possible returns
per such system gave **404 restorations and 148 unresolved cases**.
The static test agreed with direct strategy search on all 128,968 checks,
including the original systems and all six changes to each.

## What the five records establish

The [v2 study](PULSEMECH_RVE_ACTIVE_DIAGNOSIS_v2.md) introduced the
nonblocking question. A minimal obstruction is a family of starts that
admits no guaranteed finite strategy but becomes solvable upon removal
of any one start. For `p` phases and `d` ordinary names, H and J denote the
largest size of such a family under the transition rules below.

| Original study | Finding within its stated model |
| --- | --- |
| [v3 · Groups](../../preservation/rve_active_diagnosis_v3_v7/PULSEMECH_RVE_csoportok_v3_RESEARCH.zip) | Each pair of three types can be resolved, yet the three admit no common strategy. |
| [v4 · Operation-dependent phases](../../preservation/rve_active_diagnosis_v3_v7/PULSEMECH_RVE_muveletfuggo_fazisok_v4_RESEARCH.zip) | Changing one labelled transition restores diagnosis within three responses in a five-start example. |
| [v5 · Optional self-loops](../../preservation/rve_active_diagnosis_v3_v7/PULSEMECH_RVE_fazishatarok_v5_RESEARCH.zip) | With unrestricted transitions, `H(p,2) = 2^(p−1) + 2` for `p ≥ 2`. |
| [v6 · Mandatory phase changes](../../preservation/rve_active_diagnosis_v3_v7/PULSEMECH_RVE_onhurokmentes_v6_RESEARCH.zip) | `J(2,2) = 3`, `J(3,2) = 6` and `J(p,2) = 2^(p−2) + 5` for `p ≥ 4`. |
| [v7 · Three ordinary names](../../preservation/rve_active_diagnosis_v3_v7/PULSEMECH_RVE_harom_nev_v7_RESEARCH.zip) | With mandatory phase changes, `J(p,3)` is 3, 9 and 22 for 2, 3 and 4 phases respectively, and `3^(p−2) + 13` for `p ≥ 25`. |

For three names, the exact general values for 5–24 phases remain open.
In particular, `45 ≤ J(5,3) ≤ 58`. The threshold 25 is sufficient.
The return test above applies only to the stated class. Unresolved
observations remain `UNKNOWN`. This record leaves Q5 and release policy
unchanged.

## Offline replay

From the repository root, verify the [archive checksums](../../preservation/rve_active_diagnosis_v3_v7/SHA256SUMS)
and unpack each study into its own fresh directory. Use Python 3.11+
with assertions enabled and a shell with `sha256sum`.

```sh
set -eu
cd preservation/rve_active_diagnosis_v3_v7
sha256sum -c SHA256SUMS
work=$(mktemp -d)
while read -r hash bundle; do
    dest="$work/${bundle%.zip}"
    python3 -m zipfile -e "$bundle" "$dest"
    (cd "$dest" && python3 -B verify.py)
done < SHA256SUMS
```

The original Hungarian notes contain the derivations. The checks repeat
the finite computations using preserved measurements, including the
forecast discrepancies in v3 and v4. The general proofs require separate
mathematical review. No fresh device measurements are needed for replay.
