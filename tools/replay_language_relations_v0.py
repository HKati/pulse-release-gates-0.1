#!/usr/bin/env python3
"""Preserve or independently replay a bounded offline LRM measurement capsule."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.language_relation_v0.io import InputError, sha256
from tools.language_relation_v0.replay import build_capsule, replay_capsule
from tools.language_relation_v0.replay_publication import publish


def _trust_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--trust-config", type=Path)
    parser.add_argument("--comparison-trust-config", type=Path)
    parser.add_argument("--impact-trust-config", type=Path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack = commands.add_parser("pack", help="Preserve exact inputs, runtime and newly computed artifacts.")
    pack.add_argument("--input", type=Path, required=True)
    pack.add_argument("--package-root", type=Path)
    pack.add_argument("--output-dir", type=Path, required=True)
    _trust_arguments(pack)
    replay = commands.add_parser("replay", help="Recompute a separately selected capsule offline.")
    replay.add_argument("--capsule", type=Path, required=True)
    replay.add_argument("--expected-manifest-sha256", required=True,
                        help="Independently retained manifest identity; never taken from the capsule itself.")
    replay.add_argument("--output-dir", type=Path, required=True)
    _trust_arguments(replay)
    args = parser.parse_args(argv)
    try:
        output = args.output_dir.absolute()
        if output.exists() or output.is_symlink():
            raise InputError("output directory already exists; choose a fresh path")
        options = {"trust_config": args.trust_config,
                   "comparison_trust_config": args.comparison_trust_config,
                   "impact_trust_config": args.impact_trust_config}
        if args.command == "pack":
            payloads = build_capsule(args.input, package_root=args.package_root, **options)
            publish(output, payloads, terminal="manifest.json")
            print(f"Wrote offline LRM capsule: {output}")
            print("Retain this manifest SHA-256 independently: " + sha256(payloads["manifest.json"]))
            print("Packaging does not accept a reference, verify target selection or grant release authority.")
            return 0
        result = replay_capsule(args.capsule, expected_manifest_sha256=args.expected_manifest_sha256,
                                **options)
        publish(output, result["payloads"], terminal="replay_receipt.json")
        outcome = result["receipt"]["outcome"]
        print(f"Replay outcome: {outcome}; artifacts: {output}")
        print("Replay equality concerns deterministic bytes; inspect relation states and claim scopes separately.")
        print("authority_effect=none; release_authority_activation=false")
        return {"matched": 0, "different": 1, "blocked": 2, "execution_error": 3}[outcome]
    except InputError as exc:
        print(f"Invalid replay input/configuration: {exc}", file=sys.stderr)
        return 2
    except (OSError, RuntimeError) as exc:
        print(f"Replay execution/publication failed: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
