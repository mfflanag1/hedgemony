#!/usr/bin/env python3
"""Create or verify the deterministic synthetic external-validation rehearsal."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.external_validation_rehearsal import (
    build_external_validation_rehearsal,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evals/hedgemony_bench/EXTERNAL_VALIDATION_REHEARSAL.json"),
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build_external_validation_rehearsal()
    if not report["rehearsal_passed"]:
        raise SystemExit("synthetic external-validation rehearsal failed")
    rendered = json.dumps(report, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"stale external-validation rehearsal: {args.output}")
        print(f"external-validation rehearsal verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote external-validation rehearsal: {args.output}")


if __name__ == "__main__":
    main()
