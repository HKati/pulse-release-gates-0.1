#!/usr/bin/env python3
"""Replay the three-system RVE pilot as data. Never load code from its ZIP."""
from collections import Counter, defaultdict
from datetime import datetime
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import combinations, combinations_with_replacement, product
import json
from pathlib import Path
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
DATA = "preservation/rve_three_system_transfer_v0"
ARCHIVE = "three_system_pilot_v0.zip"
ZIP_SHA = "196b8e0fe72f64c2a36596161ac5039007da26d6363f332340d45faac51f09d4"
FREEZE_SHA = "d90e06a3f0dea5f4803f41fdb0ca0accf7402310b795e3f828393558d7fc211a"
RAW_SHA = "149fc3fbc3d4fd869feea848482ddd235766c4cd367d22d10b07e779979a36d7"
MANIFEST_SHA = "80d9a56aff530638d9b51f3558bd6602d04d2a48299e907e8035644d2a4b4180"
# Original sha256sum ordering puts the Python sources ahead of the inputs.
PLAN = ("clock_observer.py", "model.py", "pipe_observer.py", "sql_observer.py",
        "test_transfer.py", "design.json", "challenge.json")
MEMBERS = PLAN + ("README.md", "SHA256SUMS", "registered.sha256", "freeze.sha256",
                  "forecast.json", "observations.json.gz", "model_bridge.py",
                  "verify.py", "result.json")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def formatted(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def inventory(files, keys):
    return "".join(f"{digest(files[k])}  {k}\n" for k in keys).encode()


def read_inputs(root):
    folder = root
    for part in Path(DATA).parts:
        folder = folder / part
        require(not folder.is_symlink() and folder.is_dir(), "study directory")
    limits = {ARCHIVE: 74391, "SHA256SUMS": 256, "verification.json": 16384}
    require({p.name for p in folder.iterdir()} == set(limits), "study file set")
    files = {}
    for name, limit in limits.items():
        path = folder / name
        require(not path.is_symlink() and path.is_file(), "regular file required")
        with path.open("rb") as stream:
            files[name] = stream.read(limit + 1)
        require(len(files[name]) <= limit, "oversize file")
    require(digest(files["SHA256SUMS"]) == MANIFEST_SHA, "study manifest identity")
    require(files["SHA256SUMS"] == inventory(files, (ARCHIVE, "verification.json")),
            "study file digest")
    return files


def unpack(raw):
    require(digest(raw) == ZIP_SHA, "archive identity")
    with ZipFile(BytesIO(raw)) as z:
        require(z.namelist() == sorted(MEMBERS), "archive member list")
        parts = {k: z.read(k) for k in MEMBERS}
    require(parts["SHA256SUMS"] == inventory(parts, sorted(set(MEMBERS) - {"SHA256SUMS"})),
            "archive inventory")
    require(parts["registered.sha256"] == inventory(parts, PLAN), "input list")
    require(digest(parts["freeze.sha256"]) == FREEZE_SHA and
            parts["freeze.sha256"] == inventory(parts, PLAN + ("forecast.json",)),
            "forecast identity")
    require(digest(parts["observations.json.gz"]) == RAW_SHA, "observations identity")
    return parts


def reconstruct(batch, domain, rows, design, challenge):
    """Match the complete ordered trial grid, keeping outcomes out of the decoders."""
    require(batch in ("initial", "challenge") and type(rows) is list, "trial batch")
    config = design["domains"]
    out = []

    def cases(name, key):
        return config[name]["initial"] if batch == "initial" else challenge[key]

    def match(**expected):
        i = len(out)
        require(i < len(rows) and type(rows[i]) is dict
                and canonical(rows[i]) == canonical(expected),
                f"{batch}/{domain} row {i}")
        return rows[i]

    if domain == "pipe":
        sizes = cases("pipe", "sizes")
        require(all(type(n) is int and 0 <= n <= 512 for n in sizes), "pipe sizes")
        writers = {"both": (1, 1), "original": (1, 0), "duplicate": (0, 1), "neither": (0, 0)}
        for trial, n in product(range(3), sizes):
            for k, mode in product(range(n + 1), writers):
                original, duplicate = writers[mode]
                closed = int(not (original or duplicate))
                kind = "data" if n > k else ("eof" if closed else "again")
                row = match(trial=trial, n=n, k=k, mode=mode, available=n-k,
                            hup=closed, kind=kind, q=int(kind == "eof"))
                r = (row["available"],)
                extra = dict(original=original, duplicate=duplicate, hup=row["hup"])
                weak = int(r[0] == 0 and not original)
                repaired = int(r[0] == 0 and extra["hup"])
                out.append((r, mode, extra, (), int(row["kind"] == "eof"),
                            weak, repaired, mode != "duplicate"))

    elif domain == "sql":
        words = cases("sql", "words")
        require(all(type(s) is str and "\x00" not in s for s in words), "SQL strings")
        # UTF-8 bytes.lower() changes only ASCII letters, as required by NOCASE.
        transforms = {"BINARY": bytes, "NOCASE": bytes.lower, "RTRIM": lambda s: s.rstrip(b" ")}
        for mode, a, b in product(transforms, words, words):
            key = transforms[mode]
            accepted = int(key(a.encode()) != key(b.encode()))
            row = match(mode=mode, a=a, b=b, q=accepted, rows=1+accepted)
            extra = dict(nocase=int(mode == "NOCASE"), rtrim=int(mode == "RTRIM"))
            weak = int(a.encode().lower() != b.encode().lower()) if extra["nocase"] else int(a != b)
            repaired = int(a.rstrip(" ") != b.rstrip(" ")) if extra["rtrim"] else weak
            out.append(((a, b), mode, extra, (a,), row["rows"] - 1,
                        weak, repaired, mode != "RTRIM"))

    else:
        windows = [w for w in config["clock"]["windows"] if w[0] == domain]
        require(len(windows) == 1, "clock window")
        _, zone, pivot, before, after, dst0, dst1 = windows[0]
        anchor = datetime.fromisoformat(pivot)
        minute = anchor.toordinal()*1440 + anchor.hour*60 + anchor.minute
        durations = cases("clock", "durations")
        require(all(type(d) is int and d >= 0 for d in durations), "durations")

        def decode(wall, duration, offset):
            # A local timestamp plus the candidate starting offset locates the step.
            remaining = minute - (wall - offset)
            return int(before == after or not (0 < remaining <= duration))

        for t, d in product(range(*config["clock"]["range"]), durations):
            offset = before if t < 0 else after
            start = minute + t + offset
            end = minute + t + d + (before if t+d < 0 else after)
            row = match(t=t, d=d, start=start, delta=end-start, offset=offset,
                        dst=dst0 if t < 0 else dst1, q=int(end-start == d))
            extra = dict(dst=row["dst"], offset=row["offset"])
            weak = decode(start, d, before if extra["dst"] == dst0 else after)
            repaired = decode(start, d, extra["offset"])
            out.append(((zone, start, d), "before" if t < 0 else "after",
                        extra, (zone, start), int(row["delta"] == d),
                        weak, repaired, domain == "Budapest_fall"))

    require(len(out) == len(rows) and out, "unexpected trial count")
    return out


def incidence(entries):
    """Support columns for each context. A diagonal conflict contributes twice."""
    columns = defaultdict(set)
    for r, c, q in entries:
        columns[c].add((r, q))
    names = sorted(columns)
    flip = {c: {(r, 1-q) for r, q in columns[c]} for c in names}
    matrix = [[len(columns[c] & flip[d]) for d in names] for c in names]
    size = len(names)
    edges = [(i, j) for i, j in combinations(range(size), 2) if matrix[i][j]]
    message = None
    if all(matrix[i][i] == 0 for i in range(size)):
        # At most four contexts. First proper coloring in lexical order.
        for k in range(1, size+1):
            code = next((v for v in product(range(k), repeat=size)
                         if all(v[i] != v[j] for i, j in edges)), None)
            if code is not None:
                message = {"alphabet": k, "bits": (k-1).bit_length(),
                           "code": dict(zip(names, code))}
                break
    return {"contexts": names, "cross": matrix, "message": message}


def sensor_counts(records):
    """Exhaust the declared subsets. Return inclusion-minimal sufficient sets."""
    available = sorted(records[0][2])
    counts, minimal = {}, []
    for size in range(len(available)+1):
        for subset in combinations(available, size):
            groups = defaultdict(int)
            for r, _, extra, _, q, *_ in records:
                key = r, tuple(extra[f] for f in subset)
                groups[key] |= 1 << q
            count = sum(mask == 3 for mask in groups.values())
            counts["+".join(subset) or "base"] = count
            if count == 0 and not any(set(s).issubset(subset) for s in minimal):
                minimal.append(list(subset))
    return counts, minimal


def evaluate(records, raw, earlier):
    matrix = incidence((r, c, q) for r, c, _, _, q, *_ in records)
    coarse = incidence((small, c, q) for _, c, _, small, q, *_ in records)
    require(matrix["message"] is not None, "within-context conflict")
    groups, contexts = defaultdict(Counter), defaultdict(set)
    old_errors = extended_errors = repaired_errors = old_count = 0
    for r, c, _, _, q, weak, repaired, old in records:
        groups[r][q] += 1
        contexts[r].add(c)
        old_count += old
        old_errors += old and q != weak
        extended_errors += not old and q != weak
        repaired_errors += q != repaired
    mixed = sorted(r for r, count in groups.items() if count[0] and count[1])
    shared = sum(len(v) > 1 for v in contexts.values())
    frequencies, minimal = sensor_counts(records)
    require(frequencies["base"] == len(mixed), "ambiguous reading count")
    # The archived forecast keys each base reading with an empty sensor tuple.
    keys = [(r, ()) for r in mixed]
    forecast = {
        "trials": len(records), "yes": sum(count[1] for count in groups.values()),
        "readings": len(groups), "mixed": len(mixed), "first_mixed": keys[:1],
        "mixed_sha256": digest(canonical(keys)), "effect_sha256": digest(canonical(raw)),
        "matrix": matrix, "coarsened": coarse, "mixed_by_sensor": frequencies,
        "inclusion_minimal": minimal, "weak_errors": old_errors + extended_errors,
        "old_scope_weak_errors": old_errors, "repaired_errors": repaired_errors,
    }
    result = {
        "trials": len(records), "readings": len(groups), "shared": shared,
        "agree_on_shared": shared-len(mixed), "mixed": len(mixed),
        "mixed_new": len(set(mixed)-earlier), "new_readings": len(groups.keys()-earlier),
        "trials_new_readings": sum(sum(v.values()) for r, v in groups.items() if r not in earlier),
        "unavoidable_base_errors": sum(min(v[0], v[1]) for v in groups.values()),
        "old_scope": old_count, "old_errors": old_errors, "extended_scope": len(records)-old_count,
        "extension_errors": extended_errors, "repaired_errors": repaired_errors,
        "alphabet": matrix["message"]["alphabet"], "minimal_sensors": minimal,
        "cross": matrix["cross"], "contexts": matrix["contexts"],
    }
    return forecast, result, set(groups)


def retrospective():
    """Rebuild the #3151 active domain independently of the three measurements."""
    universe = frozenset(range(6))
    triples = tuple(map(frozenset, combinations(sorted(universe), 3)))
    a = triples[0]
    support = set()
    active = errors = 0
    # The reading includes A, so the 20 row-relabelled blocks are disjoint.
    for b in triples:
        for tail in combinations_with_replacement(triples, 3):
            cols = (a, b) + tail
            degrees = tuple(sum(i in c for c in cols) for i in range(6))
            high = frozenset(i for i, d in enumerate(degrees) if d == 3)
            if high not in cols or not all(d in (2, 3) for d in degrees):
                continue
            weight = len(triples) * {1: 1, 2: 3, 3: 6}[len(set(tail))]
            active += weight
            h = tuple(sum(i in c and j in c for c in cols)
                      for i, j in combinations_with_replacement(range(6), 2))
            q = int(all(sum(i in c for c in (a,) + tail) == 2 for i in range(6)))
            e = int(b in (high, universe-high))
            r = h, a, a == high, len(a & b)
            support.add((r, e, q))
            errors += weight * (q != (e and len(a & b) == len(a & high)))
    info = incidence(support)
    pooled = defaultdict(set)
    for r, _, q in support:
        pooled[r].add(q)
    return {
        "scope": "Retrospective bridge to #3151, excluded from held-out scoring",
        "active_states": active, "contexts": info["contexts"],
        "readings": len(triples)*len(pooled),
        "mixed_readings": len(triples)*sum(len(v) > 1 for v in pooled.values()),
        "cross": [[len(triples)*n for n in row] for row in info["cross"]],
        "minimum_context_bits": info["message"]["bits"], "decoder_errors": errors,
    }


def replay(parts):
    design = json.loads(parts["design.json"])
    require(digest(parts["challenge.json"]) == design["challenge_sha256"], "challenge binding")
    challenge = json.loads(parts["challenge.json"])
    raw = gzip.decompress(parts["observations.json.gz"])
    observations = json.loads(raw)
    require(raw == canonical(observations), "observation encoding")
    forecast, batches, previous = {}, {}, {}
    names = ["pipe", "sql"] + [w[0] for w in design["domains"]["clock"]["windows"]]
    require(set(observations) == {"initial", "challenge"}, "batch set")
    for batch in ("initial", "challenge"):
        require(set(observations[batch]) == set(names), "domain set")
        forecast[batch], batches[batch] = {}, {}
        for name in names:
            rows = observations[batch][name]
            items = list(reconstruct(batch, name, rows, design, challenge))
            require(len(items) == len(rows) > 0, "row count")
            expected, summary, readings = evaluate(items, rows, previous.get(name, set()))
            forecast[batch][name] = expected
            batches[batch][name] = summary
            previous[name] = readings
    require(formatted(forecast) == parts["forecast.json"], "forecast mismatch")
    tests = batches["challenge"]
    totals = {k: sum(v[k] for v in tests.values()) for k, n in tests["pipe"].items()
              if type(n) is int and k != "alphabet"}
    result = {
        "all_operations": sum(v["trials"] for b in batches.values() for v in b.values()),
        "observations_sha256": RAW_SHA, "predictions_sha256": FREEZE_SHA,
        "retrospective": retrospective(), "batches": batches, "challenge_totals": totals,
    }
    require(formatted(result) == parts["result.json"], "pilot result mismatch")
    return {
        "record_type": "rve_three_system_transfer_v0", "authority_effect": "none",
        "metric_pass": None, "archive_sha256": ZIP_SHA, "freeze_sha256": FREEZE_SHA,
        "forecast_sha256": digest(parts["forecast.json"]), "observations_sha256": RAW_SHA,
        "result_sha256": digest(parts["result.json"]), "all_operations": result["all_operations"],
        "challenge_totals": totals, "retrospective": result["retrospective"],
        "challenge": {name: {key: data[key] for key in
                      ("trials", "shared", "mixed", "extension_errors", "repaired_errors",
                       "alphabet", "minimal_sensors")} for name, data in tests.items()},
    }


def verify(root=ROOT):
    files = read_inputs(root)
    calculated = formatted(replay(unpack(files[ARCHIVE])))
    require(calculated == files["verification.json"], "reference mismatch")
    return calculated


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 1, "no arguments accepted")
        sys.stdout.buffer.write(verify())
    except (ValueError, KeyError, OSError) as exc:
        print(f"RVE three-system replay failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
