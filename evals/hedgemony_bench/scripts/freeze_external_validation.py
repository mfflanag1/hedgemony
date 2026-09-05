#!/usr/bin/env python3
"""Create or verify the frozen external-validation contract."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.external_validation_contract import (
    build_external_validation_contract,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evals/hedgemony_bench/EXTERNAL_VALIDATION_CONTRACT.json"),
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(build_external_validation_contract(), indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"stale external-validation contract: {args.output}")
        print(f"external-validation contract verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote external-validation contract: {args.output}")


if __name__ == "__main__":
    main()
