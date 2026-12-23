#!/usr/bin/env python3
"""Evaluate the declared finite C09 repair model."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.paradox_c09_v0.contract import C09Error, encode_json, read_bytes
from tools.paradox_c09_v0.evaluator import evaluate_bytes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="C09 case bundle")
    args = parser.parse_args()
    try:
        result = evaluate_bytes(read_bytes(args.input))
    except C09Error as error:
        sys.stderr.buffer.write(encode_json({
            "error": error.kind, "code": error.code,
            "authority_effect": "none", "production_gate_eligible": False,
        }))
        return 1
    sys.stdout.buffer.write(encode_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
