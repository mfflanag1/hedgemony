"""Write the exact deterministic task manifest used by published results."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.manifest import build_protocol_manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default="evals/hedgemony_bench/PROTOCOL_MANIFEST.json",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if the existing manifest differs from regenerated content.",
    )
    args = parser.parse_args()
    output = Path(args.output)
    rendered = json.dumps(build_protocol_manifest(), indent=2) + "\n"
    if args.check:
        if not output.exists() or output.read_text() != rendered:
            raise SystemExit(f"stale protocol manifest: {output}")
        print(f"manifest verified: {output}")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered)
    print(output)


if __name__ == "__main__":
    main()
