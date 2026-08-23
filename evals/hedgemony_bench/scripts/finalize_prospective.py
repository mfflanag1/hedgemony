#!/usr/bin/env python3
"""Finalize either preregistered prospective study from its accepted progress."""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import fmean
from typing import Any

from hedgemony_bench.prospective_analysis import (
    CORE_METRICS,
    answer_coverage,
    construct_v2_summary,
    reasoning_budget_summary,
    recompute_rows,
    registry_from_progress,
)


PACKAGE = Path(__file__).resolve().parents[1]
EXPERIMENTS = {
    "construct-v2": {
        "contract": "OPENAI_CONSTRUCT_V2_CONTRACT.json",
        "progress": "outputs/OPENAI_CONSTRUCT_V2_PROGRESS.json",
        "registry": "outputs/OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json",
        "summary_dir": "results/openai-construct-v2",
    },
    "reasoning-budget": {
        "contract": "OPENAI_REASONING_BUDGET_CONTRACT.json",
        "progress": "outputs/OPENAI_REASONING_BUDGET_PROGRESS.json",
        "registry": "outputs/OPENAI_REASONING_BUDGET_RUN_REGISTRY.json",
        "summary_dir": "results/openai-reasoning-budget-v1",
    },
}


def _read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _verified_batch_rows(batch: dict[str, Any]) -> list[dict[str, Any]]:
    repo_root = PACKAGE.parents[1]
    return recompute_rows(_read_rows(repo_root / batch["path"] / "results.jsonl"))


def _terminal_summary(
    experiment: str, registry: dict[str, Any], grouped: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    return {
        "schema_version": "hedgemony-prospective-terminal-summary-v1",
        "experiment": experiment,
        "confirmatory_status": "not-estimable-after-preregistered-operational-stop",
        "stopped_conditions": registry["stopped_conditions"],
        "included_attempts": sum(len(rows) for rows in grouped.values()),
        "observed_batches": {
            arm: {
                "attempts": len(rows),
                "answer_coverage": fmean(float(answer_coverage(row)) for row in rows),
                "means": {
                    metric: fmean(float(row[metric]) for row in rows)
                    for metric in CORE_METRICS
                },
            }
            for arm, rows in sorted(grouped.items())
        },
        "interpretation_boundary": (
            "The frozen failure rule stopped at least one arm. Partial arm means are "
            "reported descriptively; no confirmatory interaction is estimated."
        ),
    }


def build_summary(experiment: str, registry: dict[str, Any]) -> dict[str, Any]:
    grouped_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    typed_reasoning: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    typed_construct: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for batch in registry["accepted_batches"]:
        rows = _verified_batch_rows(batch)
        if experiment == "reasoning-budget":
            key = (batch["reasoning_effort"], batch["maximum_output_tokens"])
            typed_reasoning[key].extend(rows)
            grouped_rows[f"{key[0]}-{key[1]}"] += rows
        else:
            key = (batch["model"], batch["prompt_condition"])
            typed_construct[key].extend(rows)
            grouped_rows[f"{key[0]}-{key[1]}"] += rows
    if registry["stopped_conditions"]:
        return _terminal_summary(experiment, registry, grouped_rows)
    if experiment == "reasoning-budget":
        return reasoning_budget_summary(dict(typed_reasoning))
    return construct_v2_summary(dict(typed_construct))


def render_markdown(summary: dict[str, Any]) -> str:
    lines = ["# Prospective validation result", ""]
    if summary.get("confirmatory_status"):
        lines.extend(
            [
                f"**{summary['confirmatory_status']}**",
                "",
                summary["interpretation_boundary"],
                "",
                f"Included attempts: **{summary['included_attempts']:,}**.",
            ]
        )
        return "\n".join(lines) + "\n"
    lines.extend(
        [
            f"Included attempts: **{summary['included_attempts']:,}**.",
            "",
            summary["interpretation_boundary"],
            "",
            "The machine-readable JSON is authoritative for component means, "
            "hierarchical intervals, paired interactions, and selection-conditioned fields.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment", choices=sorted(EXPERIMENTS))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    config = EXPERIMENTS[args.experiment]
    contract_path = PACKAGE / config["contract"]
    progress_path = PACKAGE / config["progress"]
    if not progress_path.exists():
        raise SystemExit(
            f"no accepted collection exists yet: {progress_path}; contract remains unexecuted"
        )
    registry = registry_from_progress(
        PACKAGE,
        progress_path=progress_path,
        contract_path=contract_path,
    )
    summary = build_summary(args.experiment, registry)
    registry_path = PACKAGE / config["registry"]
    summary_dir = PACKAGE / config["summary_dir"]
    rendered = {
        registry_path: json.dumps(registry, indent=2) + "\n",
        summary_dir / "summary.json": json.dumps(summary, indent=2) + "\n",
        summary_dir / "summary.md": render_markdown(summary),
    }
    if args.check:
        stale = [
            str(path)
            for path, value in rendered.items()
            if not path.exists() or path.read_text() != value
        ]
        if stale:
            raise SystemExit("stale prospective artifacts: " + ", ".join(stale))
        print(f"{args.experiment} prospective artifacts verified")
        return
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    summary_dir.mkdir(parents=True, exist_ok=True)
    for path, value in rendered.items():
        path.write_text(value)
    print(summary_dir / "summary.md")


if __name__ == "__main__":
    main()
