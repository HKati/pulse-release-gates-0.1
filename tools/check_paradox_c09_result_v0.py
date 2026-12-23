#!/usr/bin/env python3
"""Verify a bounded C09 report against its exact model input bytes."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.paradox_c09_v0.checker import verify_bytes
from tools.paradox_c09_v0.contract import C09Error, encode_json, read_bytes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="C09 case bundle JSON")
    parser.add_argument("--report", required=True, help="C09 evaluation report JSON")
    arguments = parser.parse_args()
    try:
        input_raw = read_bytes(arguments.input)
        try:
            report_raw = read_bytes(arguments.report)
        except C09Error as error:
            raise C09Error(error.code, kind="REPORT_REJECTED") from error
        result = verify_bytes(input_raw, report_raw)
    except C09Error as error:
        sys.stderr.buffer.write(
            encode_json(
                {
                    "error": error.kind,
                    "code": error.code,
                    "authority_effect": "none",
                    "production_gate_eligible": False,
                }
            )
        )
        return 1
    sys.stdout.buffer.write(encode_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
