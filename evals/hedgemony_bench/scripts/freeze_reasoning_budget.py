#!/usr/bin/env python3
"""Freeze or verify the repeated Luna reasoning-by-output-budget contract."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from hedgemony_bench.hedgemony_bench import SYSTEM_PROMPT, build_dataset


PACKAGE = Path(__file__).resolve().parents[1]
COMMITMENT = PACKAGE / "CONSTRUCT_VALIDITY_COMMITMENT.json"
OUTPUT = PACKAGE / "OPENAI_REASONING_BUDGET_CONTRACT.json"
ANALYSIS_MODULE = PACKAGE / "hedgemony_bench/prospective_analysis.py"
FINALIZER = PACKAGE / "scripts/finalize_prospective.py"
MODEL = "gpt-5.6-luna"
EFFORTS = ("low", "high")
OUTPUT_BUDGETS = (1_000, 2_000, 4_000, 8_000)
ROLLOUTS = 5
INPUT_TOKEN_BOUND = 5_000
INPUT_PRICE = 0.20
OUTPUT_PRICE = 1.20
SAFETY_MULTIPLIER = 1.25
HARD_BUDGET_USD = 15.0


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def task_receipt() -> dict[str, Any]:
    rows = list(build_dataset(suite="challenge", prompt_condition="cued"))
    tasks = [
        {
            "episode_id": row["info"]["episode_id"],
            "prompt_sha256": sha256(
                (SYSTEM_PROMPT + "\n\n" + row["question"]).encode()
            ).hexdigest(),
            "answer_sha256": sha256(
                canonical_json(json.loads(row["answer"])).encode()
            ).hexdigest(),
        }
        for row in rows
    ]
    sizes = [
        len((SYSTEM_PROMPT + "\n\n" + row["question"]).encode("utf-8"))
        for row in rows
    ]
    return {
        "renderings": len(rows),
        "maximum_literal_prompt_bytes": max(sizes),
        "system_prompt_sha256": sha256(SYSTEM_PROMPT.encode()).hexdigest(),
        "task_root_sha256": sha256(canonical_json(tasks).encode()).hexdigest(),
    }


def build_contract() -> dict[str, Any]:
    commitment = json.loads(COMMITMENT.read_text())
    receipt = task_receipt()
    frozen_cued = next(
        item
        for item in commitment["prompt_ablation"]["conditions"]
        if item["condition"] == "cued"
    )
    if receipt["task_root_sha256"] != frozen_cued["task_root_sha256"]:
        raise AssertionError("reasoning-budget tasks differ from the v1 commitment")
    if receipt["maximum_literal_prompt_bytes"] + 512 > INPUT_TOKEN_BOUND:
        raise AssertionError("prompt no longer fits the conservative input bound")

    attempts_per_arm = 48 * ROLLOUTS
    total_attempts = len(EFFORTS) * len(OUTPUT_BUDGETS) * attempts_per_arm
    raw_worst_case = sum(
        attempts_per_arm
        * (INPUT_TOKEN_BOUND * INPUT_PRICE + output_tokens * OUTPUT_PRICE)
        / 1_000_000
        for _effort in EFFORTS
        for output_tokens in OUTPUT_BUDGETS
    )
    raw_worst_case = round(raw_worst_case, 6)
    preflight_ceiling = round(raw_worst_case * SAFETY_MULTIPLIER, 6)
    if preflight_ceiling >= HARD_BUDGET_USD:
        raise AssertionError("reasoning-budget ceiling exceeds the proposed cap")

    arm_order = [
        ("low", 1_000),
        ("high", 1_000),
        ("high", 8_000),
        ("low", 8_000),
        ("low", 2_000),
        ("high", 2_000),
        ("high", 4_000),
        ("low", 4_000),
    ]
    execution_order = []
    sequence = 1
    for batch_name, start_example, examples, order in (
        ("failure-gate", 0, 4, arm_order),
        ("remainder", 4, 44, list(reversed(arm_order))),
    ):
        for effort, output_tokens in order:
            execution_order.append(
                {
                    "sequence": sequence,
                    "batch": batch_name,
                    "reasoning_effort": effort,
                    "maximum_output_tokens": output_tokens,
                    "start_example": start_example,
                    "examples": examples,
                    "attempts": examples * ROLLOUTS,
                }
            )
            sequence += 1

    body = {
        "schema_version": "hedgemony-openai-reasoning-budget-contract-v1",
        "status": "frozen-unexecuted-awaiting-separate-authorization",
        "freeze_date": "2026-08-23",
        "model": {
            "id": MODEL,
            "developer": "OpenAI",
            "pricing_usd_per_million_tokens": {
                "input": INPUT_PRICE,
                "output": OUTPUT_PRICE,
            },
            "pricing_verified_date": "2026-08-23",
            "pricing_source": (
                "https://developers.openai.com/api/docs/models/gpt-5.6-luna"
            ),
        },
        "suite": {
            "name": "challenge",
            "prompt_condition": "cued",
            "construct_commitment_root_sha256": commitment[
                "commitment_root_sha256"
            ],
            "task_receipt": receipt,
            "underlying_cells": 12,
            "renderings_per_cell": 4,
        },
        "factorial": {
            "reasoning_effort": list(EFFORTS),
            "maximum_output_tokens": list(OUTPUT_BUDGETS),
            "rollouts_per_rendering": ROLLOUTS,
            "attempts_per_arm": attempts_per_arm,
            "total_attempts": total_attempts,
        },
        "request_envelope": {
            "maximum_input_tokens_for_cost_bound": INPUT_TOKEN_BOUND,
            "response_format": {"type": "json_object"},
            "temperature": "provider_default",
            "maximum_concurrency": 1,
            "benchmark_retries": 0,
            "client_transport_retries": 0,
            "completion_repair": "none",
        },
        "execution": {
            "accepted_runner": "scripts/run_reasoning_budget.py",
            "serial_order": execution_order,
            "counterbalancing": (
                "all eight 20-attempt failure-gate batches run before any remainder; "
                "remainder arm order reverses the pilot order"
            ),
        },
        "cost_controls": {
            "raw_worst_case_usd": raw_worst_case,
            "safety_multiplier": SAFETY_MULTIPLIER,
            "preflight_ceiling_usd": preflight_ceiling,
            "required_authorization_usd": HARD_BUDGET_USD,
            "current_five_dollar_authorization_is_sufficient": False,
            "execution_requires_exact_approved_budget_flag": True,
            "upload_results": False,
        },
        "stopping": {
            "score_based_stopping": "prohibited",
            "arm_failure_gate": (
                "after the first 20 attempts in an arm, omit its remainder only if "
                "provider errors or empty completions exceed 50%"
            ),
            "budget_gate": (
                "stop before any batch whose recorded spend plus the worst case for "
                "all remaining eligible batches could reach the $15 authorization"
            ),
            "snapshot_gate": "stop if the model ID or serving contract changes",
        },
        "estimands": {
            "confirmatory": [
                (
                    "all-attempt reward interaction: (high-low at 8000 tokens) minus "
                    "(high-low at 1000 tokens)"
                ),
                (
                    "final-answer coverage interaction: (high-low at 8000 tokens) "
                    "minus (high-low at 1000 tokens)"
                ),
            ],
            "secondary": [
                "component-first calibration, policy, hedge, legality, and format means",
                "answered-only reward, explicitly conditioned on answer production",
                "descriptive effort contrasts at 2000 and 4000 tokens",
                "observed input, reasoning/output, and latency distributions",
            ],
            "uncertainty": (
                "hierarchical bootstrap over 12 cells, four renderings within cell, "
                "and five rollouts; all eight arms paired by episode"
            ),
            "multiplicity": (
                "the two 8000-versus-1000 interactions are co-primary and reported "
                "with Holm-adjusted p-values plus unadjusted 95% intervals"
            ),
        },
        "analysis_protocol": {
            "module": "hedgemony_bench/prospective_analysis.py",
            "module_sha256": sha256(ANALYSIS_MODULE.read_bytes()).hexdigest(),
            "finalizer": "scripts/finalize_prospective.py",
            "finalizer_sha256": sha256(FINALIZER.read_bytes()).hexdigest(),
            "bootstrap_samples": 10_000,
            "bootstrap_seed": 20260823,
            "stored_scores_independently_recomputed": True,
            "operational_stop_disposition": (
                "publish partial arm means and no confirmatory interaction"
            ),
        },
        "interpretation_boundary": (
            "This is an operational interaction for one model endpoint. It separates "
            "all-attempt usefulness and final-answer reliability from answered-only "
            "quality; it is not a causal claim about hidden reasoning mechanisms."
        ),
    }
    return {
        **body,
        "contract_root_sha256": sha256(canonical_json(body).encode()).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(build_contract(), indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"reasoning-budget contract mismatch: {args.output}")
        print(f"reasoning-budget contract verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote reasoning-budget contract: {args.output}")


if __name__ == "__main__":
    main()
