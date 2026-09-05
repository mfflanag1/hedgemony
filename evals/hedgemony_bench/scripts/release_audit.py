"""Create or verify the deterministic public evidence audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.release_audit import build_release_audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--package-root",
        default="evals/hedgemony_bench",
        help="Path to the Strategic Hedge Bench package from the current directory",
    )
    parser.add_argument(
        "--output",
        default="evals/hedgemony_bench/RELEASE_AUDIT.json",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if the recorded audit differs from current verified evidence",
    )
    args = parser.parse_args()

    report = build_release_audit(Path(args.package_root))
    rendered = json.dumps(report, indent=2) + "\n"
    output = Path(args.output)
    if args.check:
        if not output.exists() or output.read_text() != rendered:
            raise SystemExit(f"stale release audit: {output}")
        print(f"release audit verified: {output}")
    else:
        output.write_text(rendered)
        print(f"wrote release audit: {output}")


if __name__ == "__main__":
    main()
