#!/usr/bin/env python3
"""Create or verify the deterministic naming and rename-impact audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.naming_audit import build_naming_audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--package-root", type=Path, default=Path("evals/hedgemony_bench")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("evals/hedgemony_bench/NAMING_AUDIT.json")
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build_naming_audit(args.package_root)
    if not report["technical_audit_passed"]:
        raise SystemExit(json.dumps(report["findings"], indent=2))
    rendered = json.dumps(report, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"stale naming audit: {args.output}")
        print(f"naming audit verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote naming audit: {args.output}")


if __name__ == "__main__":
    main()
