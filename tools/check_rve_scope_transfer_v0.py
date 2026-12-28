#!/usr/bin/env python3
"""Exhaust the 6 x 5 incidence model and replay the recorded scope-transfer test."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


DATA = Path(__file__).resolve().parents[1] / "preservation" / "rve_scope_transfer_v0"
MANIFEST_SHA256 = "0249b20f81d3352822d0db77dbb0b1a8889c31539a7fbf120506a9da8c064011"
ROWS = range(6)
LABELS = range(5)  # A, B, C, D, E
TRIPLES = tuple(frozenset(t) for t in combinations(ROWS, 3))
IDS = range(len(TRIPLES))
OTHER = tuple(TRIPLES.index(frozenset(ROWS) - t) for t in TRIPLES)
SHARED = tuple(tuple(len(a & b) for b in TRIPLES) for a in TRIPLES)

# Each digit counts at most five incidences. Addition in base six has no carries.
DIGITS = tuple(6**i for i in ROWS)
WEIGHT = tuple(sum(DIGITS[i] for i in t) for t in TRIPLES)
TWICE = 2 * sum(DIGITS)
# Exactly three degrees are 3 if all degrees are in {2,3} and their sum is 15.
HIGH = {TWICE + WEIGHT[u]: u for u in IDS}
UPPER = tuple((i, j) for i in ROWS for j in ROWS if i <= j)
GRAM = tuple(sum(6**k for k, (i, j) in enumerate(UPPER) if i in t and j in t)
             for t in TRIPLES)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def advance(x, h):
    return tuple(c if i == h else OTHER[c] for i, c in enumerate(x))


def direct_guard(x, h):
    return all(sum(i in TRIPLES[x[j]] for j in LABELS if j != h) == 2 for i in ROWS)


def check_witness():
    observations = []
    for cols in (("124", "123", "146", "356", "235"), ("124", "146", "123", "356", "235")):
        x = tuple(TRIPLES.index(frozenset(int(c) - 1 for c in col)) for col in cols)
        a, b = x[:2]
        observations.append((sum(GRAM[c] for c in x), a, direct_guard(x, 0), SHARED[a][b],
                             direct_guard(x, 1), sum(SHARED[b][j] for j in x)))
    require(observations[0][:4] == observations[1][:4], "witness observation differs")
    require([s[4:] for s in observations] == [(True, 9), (False, 7)], "witness outcomes")


def pooled_counts():
    """Enumerate all ordered states. Keep only the active graph for the second pass."""
    counts = Counter()
    seen_gram = set()
    live = {}
    totals = {k: Counter() for k in ("R", "R_equal_AB", "R_overlap_AB", "R_B_sum_bit")}
    # All four observations include A. Different A blocks cannot share a reading.
    for a in IDS:
        bins = {k: {} for k in totals}
        on_live = {}
        for b in IDS:
            overlap = SHARED[a][b]
            sb = SHARED[b]
            for c, d, e in product(IDS, repeat=3):
                tail = WEIGHT[c] + WEIGHT[d] + WEIGHT[e]
                # Determine m and q by omitting A and B respectively before
                # using any of the candidate prediction rules.
                m = WEIGHT[b] + tail == TWICE
                q = WEIGHT[a] + tail == TWICE
                u = HIGH.get(WEIGHT[a] + WEIGHT[b] + tail)
                h = GRAM[a] + GRAM[b] + GRAM[c] + GRAM[d] + GRAM[e]
                seen_gram.add(h)
                bit = overlap + 3 + sb[c] + sb[d] + sb[e] == 9
                require(((u is not None) and bit) == q, "degree and row-sum rule failed")
                counts["states"] += 1
                counts["q_true"] += q
                counts["sum_9"] += bit
                counts["sum_9_false_positive"] += bit and not q
                counts["degrees_2_or_3"] += u is not None

                # Pack the measured bit, then the optional one- or two-bit reading.
                r = 2 * h + m
                for name, key in (("R", r), ("R_equal_AB", 2*r + (overlap == 3)),
                                  ("R_overlap_AB", 4*r + overlap), ("R_B_sum_bit", 2*r + bit)):
                    groups = bins[name]
                    if key not in groups:
                        groups[key] = [0, 0]
                    groups[key][q] += 1

                if u is not None and u in (a, b, c, d, e):
                    eligible = b in (u, OTHER[u])
                    require((eligible and overlap == SHARED[a][u]) == q, "component rule failed")
                    live[a, b, c, d, e] = (u, q, eligible)
                    key = 4*r + overlap
                    on_live[key] = on_live.get(key, 0) | (1 << q)
        # Bit mask 3 means both target values occurred at this reading.
        counts["mixed_R_overlap_AB_active_only"] += sum(v == 3 for v in on_live.values())
        for name, groups in bins.items():
            totals[name].update(
                readouts=len(groups),
                ambiguous_readouts=sum(z > 0 and o > 0 for z, o in groups.values()),
                ambiguous_states=sum(z + o for z, o in groups.values() if z and o),
                unordered_pairs=sum(z * o for z, o in groups.values()),
            )
    counts["H_values"] = len(seen_gram)
    counts["active_states"] = len(live)
    counts["isolated_states"] = counts["states"] - len(live)
    return counts, totals, live


def components(live, counts):
    """Traverse each component, resetting observed target sets at every new start."""
    visited = set()
    histogram = Counter()
    mixed = 0
    for start in live:
        if start in visited:
            continue
        work = [start]
        size = 0
        local = {}
        u0, _, eligible0 = live[start]
        while work:
            x = work.pop()
            if x in visited:
                continue
            visited.add(x)
            size += 1
            u, q, eligible = live[x]
            require((u, eligible) == (u0, eligible0), "component invariant failed")
            require(q == direct_guard(x, 1), "B guard")
            a, b = x[:2]
            key = (sum(GRAM[t] for t in x), a, a == u, SHARED[a][b])
            local[key] = local.get(key, 0) | (1 << q)
            for h in LABELS:
                allowed = direct_guard(x, h)
                require(allowed == (x[h] == u), "degree shortcut")
                if allowed:
                    y = advance(x, h)
                    require(y in live and advance(y, h) == x and y[h] == live[y][0],
                            "inverse transition")
                    require(sum(GRAM[t] for t in x) == sum(GRAM[t] for t in y), "H changed")
                    counts["directed_transitions"] += 1
                    work.append(y)
        histogram[size] += 1
        mixed += sum(v == 3 for v in local.values())
    require(len(visited) == len(live) and not mixed, "component test")
    counts["active_components"] = sum(histogram.values())
    counts["mixed_R_overlap_AB_within_components"] = mixed
    return histogram


def build():
    check_witness()
    counts, totals, live = pooled_counts()
    histogram = components(live, counts)
    u = TRIPLES.index(frozenset((0, 1, 2)))
    ten = [(live[x][1], x[0] == u, x[0] == x[1]) for x in live
           if x.count(u) == 3 and x.count(OTHER[u]) == 2]
    require(len(ten) == 10 and all(q == (m == same) for q, m, same in ten), "ten-state result")
    counts["ten_state_unordered_pairs"] = sum(
        m == n and q != r for (q, m, _), (r, n, _) in combinations(ten, 2))
    require(counts["states"] == 20**5 and counts["H_values"] == 42204
            and counts["active_states"] == 167600 and counts["directed_transitions"] == 186000,
            "reference counts")
    # Keep numeric order for component sizes, lexical order for all other keys.
    return {
        "active_component_size_histogram": {str(k): histogram[k] for k in sorted(histogram)},
        "authority_effect": "none",
        "by_observation": {k: dict(sorted(totals[k].items())) for k in sorted(totals)},
        "counts": dict(sorted(counts.items())),
        "scope": "six rows, five labeled triples, omit B",
    }


def verify(folder=DATA):
    require(folder.is_dir() and not folder.is_symlink(), "reference directory")
    require({p.name for p in folder.iterdir()} == {"SHA256SUMS", "verification.json"},
            "unexpected file set")
    manifest = folder / "SHA256SUMS"
    reference = folder / "verification.json"
    for path in (manifest, reference):
        require(path.is_file() and not path.is_symlink(), "regular files required")
    require(manifest.stat().st_size <= 256, "inventory length")
    inventory = manifest.read_bytes()
    require(sha256(inventory).hexdigest() == MANIFEST_SHA256, "inventory identity")
    require(reference.stat().st_size <= 8192, "record length")
    saved = reference.read_bytes()
    require(inventory == (sha256(saved).hexdigest() + "  verification.json\n").encode(),
            "reference digest")
    raw = (json.dumps(build(), indent=2) + "\n").encode()
    require(raw == saved, "calculation differs from reference")
    return raw


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 1, "this checker takes no arguments")
        sys.stdout.buffer.write(verify())
    except (OSError, ValueError, KeyError) as exc:
        print(f"RVE scope transfer check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
