#!/usr/bin/env python3
"""Build the immutable local-challenge registry and audited result summary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.local_challenge import build_registry, build_summary, render_markdown


PACKAGE = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    registry_path = PACKAGE / "outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json"
    summary_dir = PACKAGE / "results/local-challenge-v1"
    registry = build_registry(PACKAGE)
    summary = build_summary(PACKAGE, registry)
    rendered_registry = json.dumps(registry, indent=2) + "\n"
    rendered_summary = json.dumps(summary, indent=2) + "\n"
    rendered_markdown = render_markdown(summary)
    if args.check:
        expected = {
            registry_path: rendered_registry,
            summary_dir / "summary.json": rendered_summary,
            summary_dir / "summary.md": rendered_markdown,
        }
        stale = [str(path) for path, value in expected.items() if not path.exists() or path.read_text() != value]
        if stale:
            raise SystemExit("stale local challenge artifacts: " + ", ".join(stale))
        print("local challenge registry and summary verified")
        return
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    summary_dir.mkdir(parents=True, exist_ok=True)
    registry_path.write_text(rendered_registry)
    (summary_dir / "summary.json").write_text(rendered_summary)
    (summary_dir / "summary.md").write_text(rendered_markdown)
    print(summary_dir / "summary.md")


if __name__ == "__main__":
    main()
