#!/usr/bin/env python3
"""Finalize the superseding reasoning-budget mechanism study."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean
from typing import Any

from hedgemony_bench.mechanism_analysis import (
    CORE_METRICS,
    answer_coverage,
    mechanism_summary,
    recompute_row,
)


PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
CONTRACT_PATH = PACKAGE / "OPENAI_REASONING_BUDGET_CONTRACT.json"
PROGRESS_PATH = PACKAGE / "outputs/OPENAI_REASONING_BUDGET_PROGRESS.json"
REGISTRY_PATH = PACKAGE / "outputs/OPENAI_REASONING_BUDGET_RUN_REGISTRY.json"
SUMMARY_DIR = PACKAGE / "results/openai-reasoning-mechanism-v2"


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def build_registry() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    contract = json.loads(CONTRACT_PATH.read_text())
    progress = json.loads(PROGRESS_PATH.read_text())
    if progress["contract_root_sha256"] != contract["contract_root_sha256"]:
        raise AssertionError("progress and mechanism contract roots differ")
    raw_path = (REPO / progress["raw_results_path"]).resolve()
    if not raw_path.is_relative_to(PACKAGE.resolve()) or not raw_path.is_file():
        raise AssertionError("sealed raw mechanism result is missing or outside package")
    rows = _read_rows(raw_path)
    accepted = progress["accepted_sequences"]
    if accepted != list(range(1, len(accepted) + 1)):
        raise AssertionError("accepted mechanism requests are not an exact prefix")
    if len(rows) != len(accepted):
        raise AssertionError("mechanism progress and raw row count differ")
    schedule = contract["execution"]["request_schedule"]
    for row, sequence in zip(rows, accepted):
        frozen = schedule[sequence - 1]
        info = row.get("info", {})
        for field in (
            "sequence",
            "block_index",
            "position_in_block",
            "episode_id",
            "rollout_index",
            "task_mode",
            "reasoning_effort",
            "maximum_output_tokens",
        ):
            if info.get(field) != frozen[field]:
                raise AssertionError(f"row metadata differs from schedule: {field}")
        recompute_row(row)
    recorded_cost = sum(float(row["telemetry"]["recorded_cost_usd"]) for row in rows)
    if abs(recorded_cost - float(progress["recorded_cost_usd"])) > 1e-12:
        raise AssertionError("mechanism costs do not reconcile")
    if recorded_cost > contract["cost_controls"]["hard_authorization_usd"]:
        raise AssertionError("mechanism cost exceeds authorization")
    registry = {
        "schema_version": "hedgemony-reasoning-mechanism-registry-v1",
        "contract_root_sha256": contract["contract_root_sha256"],
        "accepted_attempts": len(rows),
        "planned_attempts": contract["factorial"]["total_attempts"],
        "terminal_status": progress["terminal_status"],
        "terminal_reason": progress.get("terminal_reason"),
        "observed_response_model": progress.get("observed_response_model"),
        "observed_system_fingerprint": progress.get("observed_system_fingerprint"),
        "recorded_cost_usd": recorded_cost,
        "raw_results_path": progress["raw_results_path"],
        "raw_results_sha256": _sha256(raw_path),
        "failure_categories": dict(
            sorted(Counter(recompute_row(row)["failure_category"] for row in rows).items())
        ),
        "telemetry_availability": {
            field: sum(row["telemetry"].get(field) is not None for row in rows)
            for field in contract["telemetry"]["response_fields"]
        },
        "raw_results_withheld": True,
    }
    return registry, rows


def terminal_summary(registry: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    verified = [recompute_row(row) for row in rows]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in verified:
        info = row["info"]
        grouped[
            f"{info['task_mode']}|{info['reasoning_effort']}|{info['maximum_output_tokens']}"
        ].append(row)
    return {
        "schema_version": "hedgemony-reasoning-mechanism-terminal-summary-v1",
        "confirmatory_status": "not-estimable-after-operational-stop",
        "included_attempts": len(rows),
        "terminal_reason": registry["terminal_reason"],
        "observed_arms": {
            arm: {
                "attempts": len(arm_rows),
                "answer_coverage": fmean(float(answer_coverage(row)) for row in arm_rows),
                "means": {
                    metric: fmean(float(row[metric]) for row in arm_rows)
                    for metric in CORE_METRICS
                },
            }
            for arm, arm_rows in sorted(grouped.items())
        },
        "interpretation_boundary": (
            "The exact balanced grid did not complete. Partial arm means are "
            "descriptive; no co-primary contrast is estimated."
        ),
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = ["# Reasoning-budget mechanism result", ""]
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
    else:
        lines.extend(
            [
                f"Included attempts: **{summary['included_attempts']:,}**.",
                "",
                summary["interpretation_boundary"],
                "",
                "The machine-readable summary is authoritative for all arm means, ",
                "paired intervals, exact sign-flip tests, Holm adjustments, telemetry, ",
                "and failure categories.",
            ]
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not PROGRESS_PATH.exists():
        raise SystemExit("no reasoning-mechanism collection exists")
    registry, rows = build_registry()
    if registry["terminal_status"] == "completed":
        summary = mechanism_summary(rows)
    else:
        summary = terminal_summary(registry, rows)
    rendered = {
        REGISTRY_PATH: json.dumps(registry, indent=2) + "\n",
        SUMMARY_DIR / "summary.json": json.dumps(summary, indent=2) + "\n",
        SUMMARY_DIR / "summary.md": render_markdown(summary),
    }
    if args.check:
        stale = [str(path) for path, value in rendered.items() if not path.exists() or path.read_text() != value]
        if stale:
            raise SystemExit("stale reasoning-mechanism artifacts: " + ", ".join(stale))
        print("reasoning-mechanism artifacts verified")
        return
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    for path, value in rendered.items():
        path.write_text(value)
    print(SUMMARY_DIR / "summary.md")


if __name__ == "__main__":
    main()
