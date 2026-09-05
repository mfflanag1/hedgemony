#!/usr/bin/env python3
"""Freeze or verify the complementarity challenge and v1 shortcut audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.construct_challenges_v2 import (
    build_construct_v2_commitment,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(
            "evals/hedgemony_bench/CONSTRUCT_VALIDITY_V2_COMMITMENT.json"
        ),
    )
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--verify-search",
        action="store_true",
        help="replay the seed search in addition to checking the commitment bytes",
    )
    args = parser.parse_args()
    commitment = build_construct_v2_commitment(verify_search=args.verify_search)
    rendered = json.dumps(commitment, indent=2, sort_keys=True) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"construct-validity-v2 commitment mismatch: {args.output}")
        print(f"construct-validity-v2 commitment verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote construct-validity-v2 commitment: {args.output}")


if __name__ == "__main__":
    main()
