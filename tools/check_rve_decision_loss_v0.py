#!/usr/bin/env python3
"""Replay finite decision loss and a separate, recorded Q5 wait projection."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
DATA = "preservation/rve_decision_loss_v0"
MANIFEST_SHA256 = "eea0cd26e2a6d83ed9fef48e8ae114dda1ffdbbb65594b0f1656a5be0dcc8209"
ROWS = range(6)
TRIPLES = tuple(frozenset(t) for t in combinations(ROWS, 3))
KEYS = ("R", "R_equal_AB", "R_overlap_AB", "R_B_sum_bit")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_regular(root, relative, limit):
    """Read only fixed local files in a stable checkout, with bounded lengths."""
    path = root
    require(path.is_dir() and not path.is_symlink(), "root directory")
    for part in Path(relative).parts:
        path = path / part
        require(not path.is_symlink(), "symlink in input path")
    require(path.is_file() and path.stat().st_size <= limit, "file type or size")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, "oversize input")
    return raw


def measurements(columns):
    """Compute each target by direct omission before testing any decision rule."""
    a, b = columns[:2]
    allowed = tuple(all(sum(i in c for j, c in enumerate(columns) if j != k) == 2
                        for i in ROWS) for k in range(5))
    h = tuple(tuple(sum(i in c and j in c for c in columns) for j in ROWS)
              for i in ROWS)
    r = (h, a, allowed[0])
    score_bit = sum(len(b & c) for c in columns) == 9
    degrees_ok = all(h[i][i] in (2, 3) for i in ROWS)
    require((degrees_ok and score_bit) == allowed[1], "guarded sum rule")
    return (r, (r, a == b), (r, len(a & b)), (r, score_bit)), allowed[1], any(allowed)


def histograms():
    """Count readouts by (YES, NO) multiplicities in two different populations."""
    full = {key: defaultdict(Counter) for key in KEYS}
    active = defaultdict(Counter)
    # Row permutations give 20 isomorphic, disjoint A blocks. Only C,D,E
    # are exchangeable inside a readout. Retain the distinct orderings as mass.
    a = TRIPLES[0]
    for b in TRIPLES:
        for tail in combinations_with_replacement(TRIPLES, 3):
            weight = {1: 1, 2: 3, 3: 6}[len(set(tail))]
            readings, q, live = measurements((a, b) + tail)
            for key, reading in zip(KEYS, readings):
                full[key][reading][q] += weight
            if live:
                active[readings[2]][q] += weight

    def expand(table):
        sizes = Counter((group[True], group[False]) for group in table.values())
        return {size: n * len(TRIPLES) for size, n in sizes.items()}

    return {key: expand(table) for key, table in full.items()}, expand(active)


def summarize(hist):
    """A rule must give the same answer to every state in a readout group."""
    total = sum((y + n) * count for (y, n), count in hist.items())
    positive = sum(y * count for (y, n), count in hist.items())
    mixed = {(y, n): count for (y, n), count in sorted(hist.items()) if y and n}
    lost = sum(y * count for (y, n), count in mixed.items())
    exposed = sum(n * count for (y, n), count in mixed.items())
    minimum = sum(min(y, n) * count for (y, n), count in hist.items())

    def majority(yes_on_tie):
        fp = fn = 0
        for (y, n), count in hist.items():
            if y > n or (yes_on_tie and y == n):
                fp += n * count
            else:
                fn += y * count
        require(fp + fn == minimum, "majority bound")
        return {"false_yes": fp, "false_no": fn}

    return {
        "states": total,
        "true_yes": positive,
        "readouts": sum(hist.values()),
        "ambiguous_readouts": sum(mixed.values()),
        "ambiguous_states": lost + exposed,
        "unordered_pairs": sum(y * n * count for (y, n), count in mixed.items()),
        "mixed_groups": [{"yes": y, "no": n, "readouts": k}
                         for (y, n), k in mixed.items()],
        "minimum_binary_errors": minimum,
        "maximum_binary_correct": total - minimum,
        "majority_ties_no": majority(False),
        "majority_ties_yes": majority(True),
        "binary_zero_false_yes": {"maximum_true_yes": positive - lost,
                                  "minimum_false_no": lost},
        "exact_partial": {"yes": positive - lost, "no": total - positive - exposed,
                          "minimum_unknown": lost + exposed, "unknown_true_yes": lost,
                          "unknown_true_no": exposed},
    }


def model_report():
    full, active = histograms()
    reports = {key: summarize(hist) for key, hist in full.items()}
    for result in reports.values():
        require(result["states"] == 20**5 and result["true_yes"] == 37200, "domain totals")
    restricted = summarize(active)
    require(restricted["states"] == 167600 and restricted["true_yes"] == 37200,
            "active totals")
    require(restricted["mixed_groups"] == reports["R_overlap_AB"]["mixed_groups"],
            "active mixed counts")
    require(reports["R_B_sum_bit"]["ambiguous_states"] == 0, "repaired observation")
    return {
        "weight": "one per labeled state",
        "target": "omitting B leaves two incidences in every row",
        "all": reports,
        "active_only_R_overlap_AB": restricted,
    }


# Reuse the unchanged #3149 archive. This is a projection of a single control.
ARCHIVE = ("preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0/"
           "run_52278846971_attempt_1/b2-traced-cleanup-52278846971-1.zip")
ARCHIVE_SHA256 = "b50f3fa792687f4da46e317955f40b549116f9c7916c2b1cdfe264723d6e7e3b"


def wait_projection(value):
    """Keep the target fields out of both observation keys and the extra bit."""
    after = value["after"]
    fd = after["pidfd"]
    narrow = (value["status"], after["peek"]["errno"])
    rich = narrow + (value["waited_pid"], tuple(sorted(value["offered"].items())),
                     fd["device"], fd["inode"])
    bit = bool(after["poll"] & 16)
    retired = fd["pid"] == fd["ns_pid"] == -1
    return narrow, rich, bit, retired


def wait_report(root=ROOT):
    raw = read_regular(root, ARCHIVE, 4757)
    require(sha256(raw).hexdigest() == ARCHIVE_SHA256, "Q5 archive identity")
    with ZipFile(BytesIO(raw)) as archive:
        data = archive.read("packet/events.json")
        receipt = archive.read("packet/receipt.json")
        run = archive.read("run.json")
        require(archive.read("record.json") == receipt == archive.read("verified.json"),
                "Q5 receipt copies")
    packet, record = json.loads(data), json.loads(receipt)
    require(record["events"] == {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)},
            "Q5 events binding")
    require(record["run_sha256"] == sha256(run).hexdigest()
            and packet["run"] == json.loads(run), "Q5 run binding")
    context = packet["run"]
    run_ref = context["GITHUB_RUN_ID"] + "/" + context["GITHUB_RUN_ATTEMPT"]
    require(run_ref == "52278846971/1", "Q5 run identity")
    events = packet["events"]
    require(record["event_count"] == len(events) == 23
            and [e["seq"] for e in events] == list(range(23)), "Q5 event order")

    groups = {name: defaultdict(list) for name in ("narrow", "rich", "narrow_with_poll_bit")}
    targets = {}
    rows = []
    for event in events:
        if event["kind"] != "wait":
            continue
        seq, value = event["seq"], event["value"]
        narrow, rich, bit, retired = wait_projection(value)
        groups["narrow"][narrow].append(seq)
        groups["rich"][rich].append(seq)
        groups["narrow_with_poll_bit"][narrow + (bit,)].append(seq)
        targets[seq] = retired
        rows.append({"seq": seq, "waited_pid": value["waited_pid"],
                     "status": narrow[0], "after_peek_errno": narrow[1],
                     "after_state": value["after"].get("state"),
                     "after_poll": value["after"]["poll"], "pid_fields_retired": retired})

    require(record["terminal_wait_count"] == len(rows) == 5, "Q5 wait count")
    pairs = {}
    for name, partition in groups.items():
        pairs[name] = [[i, j] for group in partition.values() for i, j in combinations(group, 2)
                       if targets[i] != targets[j]]
    require(len(pairs["narrow"]) == 6 and pairs["rich"] == [[14, 16], [17, 20]]
            and not pairs["narrow_with_poll_bit"], "Q5 observed pairs")
    return {
        "scope": "one preserved Q5 B2 control, post hoc",
        "run": run_ref, "source_commit": context["GITHUB_SHA"],
        "archive": ARCHIVE, "archive_sha256": ARCHIVE_SHA256,
        "events_sha256": record["events"]["sha256"], "event_count": len(events),
        "receipt_sha256": sha256(receipt).hexdigest(),
        "target": "after.pidfd.pid == after.pidfd.ns_pid == -1",
        "waits": rows,
        "groups_by_seq": {name: list(p.values()) for name, p in groups.items()},
        "opposite_target_pairs": pairs,
    }


def build(root=ROOT):
    waits = wait_report(root)
    return {
        "record_type": "rve_decision_loss_v0",
        "authority_effect": "none",
        "metric_pass": None,
        "model": model_report(),
        "q5_control": waits,
    }


def encode(report):
    return (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8")


def verify(root=ROOT):
    inventory = read_regular(root, DATA + "/SHA256SUMS", 256)
    require(sha256(inventory).hexdigest() == MANIFEST_SHA256, "inventory identity")
    require({p.name for p in (root / DATA).iterdir()} == {"verification.json", "SHA256SUMS"},
            "unexpected reference file set")
    saved = read_regular(root, DATA + "/verification.json", 32768)
    require(inventory == (sha256(saved).hexdigest() + "  verification.json\n").encode(),
            "reference digest")
    actual = encode(build(root))
    require(actual == saved, "calculation differs from reference")
    return actual


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 1, "this checker takes no arguments")
        sys.stdout.buffer.write(verify())
    except (OSError, ValueError, KeyError) as exc:
        print(f"RVE decision loss check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
