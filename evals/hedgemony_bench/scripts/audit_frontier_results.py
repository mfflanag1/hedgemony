"""Audit the frozen OpenAI run and emit disclosure-safe aggregate artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.frontier_results import (
    build_frontier_results,
    public_receipt,
    render_frontier_markdown,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-dir", type=Path, required=True)
    parser.add_argument(
        "--package-root",
        type=Path,
        default=Path("evals/hedgemony_bench"),
    )
    parser.add_argument("--raw-root", type=Path)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("evals/hedgemony_bench/results/frontier-openai-heldout-v2"),
    )
    args = parser.parse_args()

    summary = build_frontier_results(
        args.package_root,
        args.private_dir,
        raw_root=args.raw_root,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "summary.json"
    report_path = args.output_dir / "summary.md"
    receipt_path = args.package_root / "outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    report_path.write_text(render_frontier_markdown(summary))
    receipt_path.write_text(json.dumps(public_receipt(summary), indent=2) + "\n")
    print(f"verified {summary['integrity']['rows_verified']} held-out rows")
    print(report_path)


if __name__ == "__main__":
    main()
