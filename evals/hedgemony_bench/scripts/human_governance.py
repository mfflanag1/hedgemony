#!/usr/bin/env python3
"""Create/check public governance artifacts or validate a private launch record."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.human_governance import (
    build_governance_audit,
    governance_template,
    validate_governance,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("template")
    template.add_argument("--output", type=Path, required=True)
    audit = commands.add_parser("audit")
    audit.add_argument(
        "--output",
        type=Path,
        default=Path("evals/hedgemony_bench/HUMAN_GOVERNANCE_AUDIT.json"),
    )
    audit.add_argument("--check", action="store_true")
    validate = commands.add_parser("validate")
    validate.add_argument("--config", type=Path, required=True)
    validate.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if args.command == "template":
        args.output.write_text(json.dumps(governance_template(), indent=2) + "\n")
        print(args.output)
        return
    if args.command == "validate":
        receipt = validate_governance(json.loads(args.config.read_text()))
        args.output.write_text(json.dumps(receipt, indent=2) + "\n")
        print(args.output)
        return
    report = build_governance_audit()
    rendered = json.dumps(report, indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"stale human-governance audit: {args.output}")
        print(f"human-governance audit verified: {args.output}")
    else:
        args.output.write_text(rendered)
        print(f"wrote human-governance audit: {args.output}")


if __name__ == "__main__":
    main()
