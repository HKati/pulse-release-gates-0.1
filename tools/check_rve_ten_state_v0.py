#!/usr/bin/env python3
"""Exhaust the ten-state component using the six-row incidence rule."""
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1] / "preservation" / "rve_ten_state_v0"
MANIFEST_SHA256 = "f380313f13d1371aa954034e8ca3b5a8c305782c293201f38accca98d744127a"
LABELS = "ABCDE"
ROWS = frozenset(range(1, 7))
TOP = frozenset((1, 2, 3))
BOTTOM = ROWS - TOP
START = (TOP, TOP, TOP, BOTTOM, BOTTOM)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def gram(columns):
    return tuple(tuple(sum(i in c and j in c for c in columns)
                       for j in sorted(ROWS)) for i in sorted(ROWS))


def key(columns):
    require(len(columns) == 5 and all(c in (TOP, BOTTOM) for c in columns),
            "outside the selected component")
    name = "".join(h for h, c in zip(LABELS, columns) if c == TOP)
    require(len(name) == 3, "unexpected multiplicity")
    return name


def successors(columns):
    for k, label in enumerate(LABELS):
        remaining = columns[:k] + columns[k+1:]
        if all(sum(i in c for c in remaining) == 2 for i in ROWS):
            yield label, tuple(c if j == k else ROWS - c for j, c in enumerate(columns))


def component():
    # Visit full matrices. Use the three-letter encoding only to check and report them.
    queue = deque([START])
    matrices, edges = {}, {}
    while queue:
        cols = queue.popleft()
        x = key(cols)
        if x in matrices:
            require(matrices[x] == cols, "state encoding collision")
            continue
        matrices[x] = cols
        edges[x] = {}
        for op, nxt in successors(cols):
            y = key(nxt)
            require(op in x and set(y) == (set(LABELS) - set(x)) | {op}, "subset rule")
            edges[x][op] = y
            queue.append(nxt)
        require(set(edges[x]) == set(x), "operation guard")
    require(len(matrices) == 10 and sum(map(len, edges.values())) == 30, "component size")
    for x, choices in edges.items():
        for h, y in choices.items():
            require(edges[y].get(h) == x, "inverse step")
    return matrices, edges


def trace(edges, word):
    path = [key(START)]
    for h in word:
        require(h in edges[path[-1]], "inadmissible path")
        path.append(edges[path[-1]][h])
    return path


def build():
    matrices, edges = component()
    names = sorted(matrices)
    grams = {x: gram(matrices[x]) for x in names}
    require(len(set(grams.values())) == 1, "first-sheet Gram matrix changed")
    states = {}
    for x in names:
        states[x] = {
            "columns": ["".join(map(str, sorted(c))) for c in matrices[x]],
            "m": int("A" in edges[x]), "q": int("B" in edges[x]), "moves": edges[x]
        }

    # Ordered measurement/target choices, unordered pairs of distinct states.
    counts, ab_pairs = {}, []
    for measure, target in permutations(LABELS, 2):
        j = LABELS.index(measure)
        retained = {x: (grams[x], matrices[x][j], measure in edges[x]) for x in names}
        pairs = [[x, y] for x, y in combinations(names, 2)
                 if retained[x] == retained[y]
                 and (target in edges[x]) != (target in edges[y])]
        by_value = Counter(int(measure in edges[x]) for x, _ in pairs)
        require((by_value[0], by_value[1]) == (3, 9), "pair partition")
        counts[measure + target] = {
            "different_q_pairs": len(pairs), "at_m_zero": by_value[0], "at_m_one": by_value[1]
        }
        if measure + target == "AB":
            ab_pairs = pairs
    require(len(counts) == 20, "label coverage")
    paths = {word: trace(edges, word) for word in ("B", "C", "CEB", "CEE")}
    for first, second in (("B", "C"), ("CEB", "CEE")):
        left, right = paths[first], paths[second]
        require([matrices[x][0] for x in left] == [matrices[y][0] for y in right],
                "different measured-column histories")
        require([states[x]["m"] for x in left] == [states[y]["m"] for y in right],
                "different m histories")
        require(states[left[-1]]["m"] == 0 and
                states[left[-1]]["q"] == 1 and states[right[-1]]["q"] == 0,
                "path endpoints")
    return {
        "schema": "rve_ten_state_v0", "scope": "finite_component_only",
        "authority_effect": "none", "label_order": LABELS, "start": key(START),
        "gram": [list(row) for row in grams[key(START)]],
        "states": states, "directed_edges": sum(map(len, edges.values())),
        "m_label": "A", "q_label": "B", "paths": paths,
        "ab_zero_implies_zero_counterexamples": [
            x for x in names if states[x]["m"] == 0 and states[x]["q"] == 1
        ],
        "ab_unordered_witnesses": ab_pairs, "ordered_label_pairs": counts,
    }


def verify(folder=DATA):
    require(folder.is_dir() and not folder.is_symlink(), "evidence directory")
    require({x.name for x in folder.iterdir()} == {"SHA256SUMS", "verification.json"},
            "unexpected file set")
    manifest = folder / "SHA256SUMS"
    expected = folder / "verification.json"
    for path in (manifest, expected):
        require(path.is_file() and not path.is_symlink(), "regular files required")
    require(manifest.stat().st_size <= 256, "inventory length")
    inventory = manifest.read_bytes()
    require(sha256(inventory).hexdigest() == MANIFEST_SHA256, "inventory identity")
    raw = (json.dumps(build(), sort_keys=True, indent=2) + "\n").encode()
    require(inventory == (sha256(raw).hexdigest() + "  verification.json\n").encode(),
            "computed digest")
    require(expected.stat().st_size == len(raw) and expected.read_bytes() == raw,
            "reference mismatch")
    return raw


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 1, "this checker takes no arguments")
        sys.stdout.buffer.write(verify())
    except (OSError, ValueError, KeyError) as exc:
        print(f"Ten-state check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
