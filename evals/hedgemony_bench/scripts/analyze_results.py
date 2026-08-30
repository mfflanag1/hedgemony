"""Aggregate Prime/verifiers result directories into JSON and Markdown."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.analysis import (
    relabel_summary_runs,
    render_markdown,
    summarize_paths,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="*", help="Result directories or results.jsonl files")
    parser.add_argument(
        "--registry",
        help="Run registry; analyzes only entries whose status is included",
    )
    parser.add_argument(
        "--track",
        help="With --registry, analyze only included runs in this elicitation track",
    )
    parser.add_argument("--output-dir", default="evals/hedgemony_bench/results/analysis")
    args = parser.parse_args()

    if args.registry and args.results:
        parser.error("provide result paths or --registry, not both")
    if args.track and not args.registry:
        parser.error("--track requires --registry")
    if args.registry:
        registry_path = Path(args.registry)
        registry = json.loads(registry_path.read_text())
        if registry.get("schema_version") != "hedgemony-run-registry-v2":
            parser.error("unsupported run registry schema")
        package_root = registry_path.parent.parent
        included_runs = [
            run
            for run in registry.get("runs", [])
            if run.get("status") == "included"
            and (
                args.track is None
                or run.get("elicitation", {}).get("track") == args.track
            )
        ]
        result_paths = [
            package_root / run["result_dir"]
            for run in included_runs
        ]
        display_names = [
            str(run.get("display_name", run["model"]))
            for run in included_runs
        ]
        if not result_paths:
            parser.error("run registry contains no included runs for this selection")
    else:
        result_paths = [Path(path) for path in args.results]
        display_names = []
        if not result_paths:
            parser.error("provide at least one result path or --registry")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_paths(result_paths)
    if display_names:
        relabel_summary_runs(summary, display_names)
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (output_dir / "summary.md").write_text(render_markdown(summary).rstrip() + "\n")
    print(output_dir / "summary.md")


if __name__ == "__main__":
    main()
