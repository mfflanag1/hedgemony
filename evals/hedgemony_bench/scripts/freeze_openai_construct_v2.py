#!/usr/bin/env python3
"""Freeze or verify the sub-$5 OpenAI construct-v2 validation contract."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from hedgemony_bench.hedgemony_bench import (
    SYSTEM_PROMPT,
    UNCUED_SYSTEM_PROMPT,
    build_dataset,
)


PACKAGE = Path(__file__).resolve().parents[1]
COMMITMENT = PACKAGE / "CONSTRUCT_VALIDITY_V2_COMMITMENT.json"
OUTPUT = PACKAGE / "OPENAI_CONSTRUCT_V2_CONTRACT.json"
ANALYSIS_MODULE = PACKAGE / "hedgemony_bench/prospective_analysis.py"
FINALIZER = PACKAGE / "scripts/finalize_prospective.py"
INPUT_TOKEN_BOUND = 5_000
OUTPUT_TOKEN_BOUND = 1_000
ROLLOUTS = 2
MODELS = (
    {
        "model": "gpt-5.6-luna",
        "developer": "OpenAI",
        "tier": "cost-sensitive",
        "input_usd_per_million_tokens": 0.20,
        "output_usd_per_million_tokens": 1.20,
    },
    {
        "model": "gpt-5.6-terra",
        "developer": "OpenAI",
        "tier": "balanced",
        "input_usd_per_million_tokens": 2.00,
        "output_usd_per_million_tokens": 12.00,
    },
)


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def prompt_receipts() -> list[dict[str, Any]]:
    systems = {"cued": SYSTEM_PROMPT, "uncued": UNCUED_SYSTEM_PROMPT}
    receipts = []
    for condition, system_prompt in systems.items():
        rows = list(build_dataset(suite="challenge_v2", prompt_condition=condition))
        sizes = [
            len((system_prompt + "\n\n" + row["question"]).encode("utf-8"))
            for row in rows
        ]
        tasks = [
            {
                "episode_id": row["info"]["episode_id"],
                "prompt_sha256": sha256(
                    (system_prompt + "\n\n" + row["question"]).encode()
                ).hexdigest(),
                "answer_sha256": sha256(
                    canonical_json(json.loads(row["answer"])).encode()
                ).hexdigest(),
            }
            for row in rows
        ]
        receipts.append(
            {
                "condition": condition,
                "renderings": len(rows),
                "maximum_literal_prompt_bytes": max(sizes),
                "task_root_sha256": sha256(canonical_json(tasks).encode()).hexdigest(),
            }
        )
    return receipts


def build_contract() -> dict[str, Any]:
    commitment = json.loads(COMMITMENT.read_text())
    receipts = prompt_receipts()
    expected_roots = {
        item["condition"]: item["task_root_sha256"]
        for item in commitment["prompt_conditions"]
    }
    if any(
        receipt["task_root_sha256"] != expected_roots[receipt["condition"]]
        for receipt in receipts
    ):
        raise AssertionError("v2 task roots differ from the frozen commitment")
    if max(item["maximum_literal_prompt_bytes"] for item in receipts) + 512 > INPUT_TOKEN_BOUND:
        raise AssertionError("literal prompt no longer fits the conservative input bound")

    attempts_per_model = 48 * 2 * ROLLOUTS
    model_costs = {}
    for model in MODELS:
        model_costs[model["model"]] = attempts_per_model * (
            INPUT_TOKEN_BOUND * model["input_usd_per_million_tokens"]
            + OUTPUT_TOKEN_BOUND * model["output_usd_per_million_tokens"]
        ) / 1_000_000
    worst_case = sum(model_costs.values())
    if worst_case >= 5:
        raise AssertionError("worst-case token envelope is not below the authorization")

    execution_order = []
    sequence = 1
    for model in MODELS:
        for prompt_condition in ("cued", "uncued"):
            for start_example, examples in ((0, 10), (10, 38)):
                execution_order.append(
                    {
                        "sequence": sequence,
                        "model": model["model"],
                        "prompt_condition": prompt_condition,
                        "start_example": start_example,
                        "examples": examples,
                        "attempts": examples * ROLLOUTS,
                    }
                )
                sequence += 1

    body = {
        "schema_version": "hedgemony-openai-construct-v2-contract-v1",
        "status": "frozen-unexecuted",
        "freeze_date": "2026-08-23",
        "construct_commitment_root_sha256": commitment["commitment_root_sha256"],
        "suite": "challenge_v2",
        "prompt_receipts": receipts,
        "models": list(MODELS),
        "request_envelope": {
            "reasoning_effort": "low",
            "response_format": {"type": "json_object"},
            "temperature": "provider_default",
            "maximum_input_tokens_for_cost_bound": INPUT_TOKEN_BOUND,
            "maximum_output_tokens": OUTPUT_TOKEN_BOUND,
            "rollouts_per_rendering": ROLLOUTS,
            "maximum_concurrency": 1,
            "benchmark_retries": 0,
            "client_transport_retries": 0,
            "completion_repair": "none",
        },
        "execution": {
            "accepted_runner": "scripts/run_openai_construct_v2.py",
            "serial_order": execution_order,
            "total_attempts": len(MODELS) * 2 * 48 * ROLLOUTS,
            "first_batch_attempts_per_condition": 20,
        },
        "cost_controls": {
            "model_worst_case_usd": model_costs,
            "total_worst_case_usd": worst_case,
            "hard_authorization_usd": 5.0,
            "pricing_verified_date": "2026-08-23",
            "pricing_sources": [
                "https://developers.openai.com/api/docs/models/gpt-5.6-terra",
                "https://developers.openai.com/api/docs/models/gpt-5.6-luna",
            ],
            "execution_requires_exact_approved_budget_flag": True,
            "upload_results": False,
        },
        "stopping": {
            "score_based_stopping": "prohibited",
            "condition_failure_gate": (
                "after the first 20 attempts in each model/prompt condition, stop "
                "that condition if provider errors or empty completions exceed 50%"
            ),
            "budget_gate": "stop before any batch whose worst-case completion could exceed $5 total",
            "snapshot_gate": "stop if the model ID or serving contract changes",
        },
        "estimands": {
            "primary": "model-wise all-attempt reward on the frozen v2 suite",
            "secondary": [
                "component-first means",
                "completion and exact-legality rates",
                "within-model uncued-minus-cued paired effects",
                "shortcut-relative policy performance",
            ],
            "uncertainty": (
                "hierarchical bootstrap over 12 cells, four renderings within cell, "
                "and two rollouts; prompt arms paired by episode"
            ),
            "comparison_boundary": (
                "Terra and Luna are two tiers from one Western developer; this validates "
                "v2 model difficulty but does not satisfy the four-family origin matrix"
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
        "selection_boundary": (
            "all tasks, prompt hashes, models, conditions, repeats, token ceilings, "
            "stopping gates, and estimands were frozen before the first accepted v2 API call"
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
            raise SystemExit(f"OpenAI construct-v2 contract mismatch: {args.output}")
        print(f"OpenAI construct-v2 contract verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote OpenAI construct-v2 contract: {args.output}")


if __name__ == "__main__":
    main()
