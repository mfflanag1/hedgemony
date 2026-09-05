#!/usr/bin/env python3
"""Create or verify the deterministic public-release privacy audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.privacy_audit import build_privacy_audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--package-root", type=Path, default=Path("evals/hedgemony_bench")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("evals/hedgemony_bench/PRIVACY_AUDIT.json")
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build_privacy_audit(args.package_root)
    if not report["passed"]:
        raise SystemExit(json.dumps(report["findings"], indent=2))
    rendered = json.dumps(report, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"stale privacy audit: {args.output}")
        print(f"privacy audit verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote privacy audit: {args.output}")


if __name__ == "__main__":
    main()

