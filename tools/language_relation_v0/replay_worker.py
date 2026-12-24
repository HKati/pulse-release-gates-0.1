#!/usr/bin/env python3
"""Fixed isolated worker for an already bound LRM replay snapshot.

Only the trusted parent launches this worker, after identity and input checks.
It receives no preserved expected report and imports no ambient site packages.
"""

from __future__ import annotations

import json
from pathlib import Path
import resource
import sys


def _offline(event: str, args: tuple) -> None:
    if event.startswith("socket.") or event in {
            "urllib.Request", "http.client.connect", "subprocess.Popen", "os.system",
            "os.posix_spawn", "os.spawn", "pty.spawn"}:
        raise RuntimeError("network or child execution is outside deterministic LRM replay")


def main() -> int:
    stage = Path(__file__).resolve().parents[3]
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError("replay worker requires Python -I -S -B")
    if sys.pycache_prefix != str(stage / "bytecode-cache"):
        raise RuntimeError("replay worker requires a fresh private bytecode-cache prefix")
    # This worker has been matched to the installed trusted launcher. Package
    # contents cannot choose import roots or an alternate executable entrypoint.
    sys.path[:0] = [str(stage / "evaluator"), str(stage / "dependencies")]
    sys.addaudithook(_offline)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (55, 56))
    resource.setrlimit(resource.RLIMIT_AS, (768 * 1024 * 1024, 768 * 1024 * 1024))

    from tools.language_relation_v0.impact import measure_impact_bundle
    from tools.language_relation_v0.io import InputError, canonical_bytes, safe_read, strict_json

    try:
        options = strict_json(safe_read(stage, "runtime/options.json"))
        if (set(options) != {"schema_version", "with_impact", "trust_kinds"}
                or options["schema_version"] != "language_relation_replay_options_v0"
                or options["with_impact"] is not True
                or not isinstance(options["trust_kinds"], list)
                or any(kind not in {"source", "comparison", "impact"} for kind in options["trust_kinds"])
                or options["trust_kinds"] != sorted(set(options["trust_kinds"]))):
            raise InputError("invalid fixed replay invocation options")
        argument_names = {"source": "trust_config", "comparison": "comparison_trust_config",
                          "impact": "impact_trust_config"}
        kwargs = {argument_names[kind]: stage / "premises" / kind / "config.json"
                  for kind in options["trust_kinds"]}
        bundle = measure_impact_bundle(stage / "inputs/input.json", package_root=stage / "inputs",
                                       **kwargs)
        if set(bundle) != {"verification", "measurement", "impact"}:
            raise RuntimeError("unexpected deterministic core artifact set")
        output = stage / "result"
        output.mkdir(mode=0o700)
        for name, value in sorted(bundle.items()):
            raw = canonical_bytes(value)
            strict_json(raw)
            with (output / (name + ".json")).open("xb") as stream:
                stream.write(raw)
        return 0
    except InputError as exc:
        print(json.dumps({"error": "invalid_input", "detail": str(exc)[:1500]}), file=sys.stderr)
        return 2
    except Exception as exc:
        print(json.dumps({"error": "execution_error", "detail": str(exc)[:1500]}), file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
