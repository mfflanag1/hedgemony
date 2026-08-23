#!/usr/bin/env python3
"""Freeze or verify the complementarity-v2 reasoning-mechanism contract."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from typing import Any

from hedgemony_bench.hedgemony_bench import (
    MECHANISM_TASK_MODES,
    build_dataset,
    system_prompt_for,
)


PACKAGE = Path(__file__).resolve().parents[1]
OUTPUT = PACKAGE / "OPENAI_REASONING_BUDGET_CONTRACT.json"
SUPERSEDED = PACKAGE / "superseded/OPENAI_REASONING_BUDGET_CONTRACT_V1.json"
ANALYSIS_MODULE = PACKAGE / "hedgemony_bench/mechanism_analysis.py"
FINALIZER = PACKAGE / "scripts/finalize_reasoning_mechanism.py"
RUNNER = PACKAGE / "scripts/run_reasoning_budget.py"
MODEL = "gpt-5.6-luna"
EFFORTS = ("low", "high")
OUTPUT_BUDGETS = (1_000, 2_000, 4_000, 8_000)
ROLLOUTS = 3
INPUT_TOKEN_BOUND = 5_000
INPUT_PRICE = 0.20
OUTPUT_PRICE = 1.20
SAFETY_MULTIPLIER = 1.25
HARD_BUDGET_USD = 15.0
SCHEDULE_SEED = 20260823


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def file_sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def task_rows() -> dict[str, list[dict[str, Any]]]:
    return {
        mode: [
            dict(row)
            for row in build_dataset(
                suite="challenge_v2",
                prompt_condition="cued",
                task_mode=mode,
                rendering_subset="neutral_pair",
            )
        ]
        for mode in MECHANISM_TASK_MODES
    }


def task_receipts(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    receipts: dict[str, Any] = {}
    episode_orders = []
    for mode, mode_rows in rows.items():
        system = system_prompt_for("cued", mode)
        tasks = []
        byte_counts = []
        for row in mode_rows:
            combined = system + "\n\n" + row["question"]
            # A BPE token contains at least one source byte. Adding 64 bytes for
            # message framing therefore gives an offline token upper bound.
            byte_counts.append(len(combined.encode()) + 64)
            tasks.append(
                {
                    "episode_id": row["info"]["episode_id"],
                    "pair_id": row["info"]["pair_id"],
                    "prompt_sha256": sha256(combined.encode()).hexdigest(),
                    "answer_sha256": sha256(row["answer"].encode()).hexdigest(),
                }
            )
        episode_orders.append([item["episode_id"] for item in tasks])
        receipts[mode] = {
            "renderings": len(tasks),
            "cells": len({item["pair_id"] for item in tasks}),
            "maximum_utf8_bytes_plus_chat_framing": max(byte_counts),
            "system_prompt_sha256": sha256(system.encode()).hexdigest(),
            "task_root_sha256": sha256(canonical_json(tasks).encode()).hexdigest(),
        }
    if any(order != episode_orders[0] for order in episode_orders[1:]):
        raise AssertionError("mechanism modes do not share episode order")
    if any(value["maximum_utf8_bytes_plus_chat_framing"] > INPUT_TOKEN_BOUND for value in receipts.values()):
        raise AssertionError("mechanism prompt exceeds the prospective input bound")
    return receipts


def request_schedule(rows: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    episodes = [
        {
            "episode_id": row["info"]["episode_id"],
            "pair_id": row["info"]["pair_id"],
        }
        for row in rows["full"]
    ]
    blocks = [
        {**episode, "rollout_index": rollout}
        for episode in episodes
        for rollout in range(1, ROLLOUTS + 1)
    ]
    arms = list(product(MECHANISM_TASK_MODES, EFFORTS, OUTPUT_BUDGETS))
    rng = random.Random(SCHEDULE_SEED)
    rng.shuffle(blocks)
    rng.shuffle(arms)
    schedule = []
    sequence = 1
    for block_index, block in enumerate(blocks, start=1):
        rotation = (block_index - 1) % len(arms)
        ordered_arms = arms[rotation:] + arms[:rotation]
        for position, (mode, effort, budget) in enumerate(ordered_arms, start=1):
            schedule.append(
                {
                    "sequence": sequence,
                    "block_index": block_index,
                    "position_in_block": position,
                    **block,
                    "task_mode": mode,
                    "reasoning_effort": effort,
                    "maximum_output_tokens": budget,
                }
            )
            sequence += 1
    position_counts = Counter(
        (item["task_mode"], item["reasoning_effort"], item["maximum_output_tokens"], item["position_in_block"])
        for item in schedule
    )
    if set(position_counts.values()) != {ROLLOUTS}:
        raise AssertionError("arm positions are not exactly counterbalanced")
    return schedule


def build_contract() -> dict[str, Any]:
    rows = task_rows()
    receipts = task_receipts(rows)
    schedule = request_schedule(rows)
    attempts_per_arm = len(rows["full"]) * ROLLOUTS
    total_attempts = len(schedule)
    raw_worst_case = round(
        total_attempts * INPUT_TOKEN_BOUND * INPUT_PRICE / 1_000_000
        + attempts_per_arm
        * len(MECHANISM_TASK_MODES)
        * len(EFFORTS)
        * sum(OUTPUT_BUDGETS)
        * OUTPUT_PRICE
        / 1_000_000,
        6,
    )
    preflight_ceiling = round(raw_worst_case * SAFETY_MULTIPLIER, 6)
    if (raw_worst_case, preflight_ceiling) != (9.504, 11.88):
        raise AssertionError("prospective cost arithmetic changed")

    body = {
        "schema_version": "hedgemony-openai-reasoning-mechanism-contract-v2",
        "status": "frozen-unexecuted-awaiting-separate-authorization",
        "freeze_date": "2026-08-23",
        "supersedes": {
            "path": "superseded/OPENAI_REASONING_BUDGET_CONTRACT_V1.json",
            "sha256": file_sha256(SUPERSEDED),
            "executed_attempts": 0,
            "reasons": [
                "v1 could not distinguish strategic optimization from final-answer reliability",
                "v1 used the shortcut-vulnerable challenge-v1 task rather than complementarity-v2",
                "v1 promised telemetry and Holm-adjusted p-values its frozen analyzer did not produce",
            ],
        },
        "model": {
            "id": MODEL,
            "api": "chat.completions",
            "developer": "OpenAI",
            "pricing_usd_per_million_tokens": {"input": INPUT_PRICE, "output": OUTPUT_PRICE},
            "pricing_verified_date": "2026-08-23",
            "pricing_source": "https://developers.openai.com/api/docs/models/gpt-5.6-luna",
            "execution_gate": "reverify model availability, snapshot behavior, and pricing immediately before calls",
        },
        "suite": {
            "name": "challenge_v2",
            "prompt_condition": "cued",
            "rendering_subset": "neutral_pair",
            "underlying_cells": 12,
            "renderings_per_cell": 2,
            "task_receipts": receipts,
        },
        "factorial": {
            "task_mode": list(MECHANISM_TASK_MODES),
            "reasoning_effort": list(EFFORTS),
            "maximum_output_tokens": list(OUTPUT_BUDGETS),
            "rollouts_per_rendering": ROLLOUTS,
            "renderings_per_arm": 24,
            "attempts_per_arm": attempts_per_arm,
            "arms": 24,
            "total_attempts": total_attempts,
        },
        "task_mode_interventions": {
            "full": "infer calibrated beliefs, optimize the legal portfolio, and serialize the answer",
            "strategy_only": "use supplied oracle beliefs, optimize the legal portfolio, and serialize the answer",
            "transcription_control": "copy a supplied oracle JSON answer exactly",
        },
        "request_envelope": {
            "maximum_input_tokens_for_cost_bound": INPUT_TOKEN_BOUND,
            "input_bound_method": "UTF-8 bytes plus 64-byte chat-framing allowance; because each token consumes at least one source byte, this is an offline conservative token upper bound",
            "response_format": {"type": "json_object"},
            "temperature": "provider_default",
            "maximum_concurrency": 1,
            "benchmark_retries": 0,
            "client_transport_retries": 0,
            "completion_repair": "none",
        },
        "execution": {
            "accepted_runner": "scripts/run_reasoning_budget.py",
            "runner_sha256": file_sha256(RUNNER),
            "schedule_seed": SCHEDULE_SEED,
            "blocks": 72,
            "requests_per_block": 24,
            "counterbalancing": "seeded shuffle of episode-repeat blocks; seeded arm order rotated once per block, giving every arm every within-block position exactly three times",
            "request_schedule": schedule,
        },
        "cost_controls": {
            "raw_worst_case_usd": raw_worst_case,
            "safety_multiplier": SAFETY_MULTIPLIER,
            "preflight_ceiling_usd": preflight_ceiling,
            "hard_authorization_usd": HARD_BUDGET_USD,
            "current_five_dollar_authorization_is_sufficient": False,
            "execution_requires_exact_approved_budget_flag": True,
            "upload_results": False,
        },
        "stopping": {
            "score_based_stopping": "prohibited",
            "empty_response_stopping": "prohibited; empty output is a primary outcome",
            "allowed": [
                "recorded spend plus the maximum cost of the next request would exceed $15",
                "observed response model or serving contract changes",
                "five consecutive transport, HTTP 5xx, or rate-limit failures",
            ],
            "operational_stop_disposition": "publish sealed partial descriptive arm means; estimate no confirmatory contrast",
        },
        "estimands": {
            "co_primary": [
                {
                    "id": "full_coverage_reasoning_by_budget_interaction",
                    "metric": "answer_coverage",
                    "contrast": "(high-low at 8000) - (high-low at 1000), full mode",
                },
                {
                    "id": "strategy_minus_transcription_policy_at_8000",
                    "metric": "policy_score",
                    "contrast": "strategy-only minus transcription-control at 8000, averaged equally over efforts",
                },
            ],
            "interface_control_gate": "at 8000 tokens, transcription-control answer coverage and exact legality must both be at least 0.95",
            "secondary": [
                "paired full-minus-strategy-only calibration at 8000 tokens, averaged equally over efforts, as the belief-formation contrast",
                "all 24 arm means for reward, component scores, legality, and answer coverage",
                "answered-only reward, policy, and legality labeled as selection-conditioned",
                "failure-category, latency, usage, finish-reason, and telemetry-availability distributions",
                "descriptive paired contrasts at 2000 and 4000 tokens",
            ],
            "uncertainty": "paired hierarchical bootstrap over 12 cells, two renderings, and three repeats",
            "testing": "exact two-sided 12-cell sign-flip tests; Holm adjustment across the two co-primary tests",
        },
        "failure_taxonomy": [
            "provider_or_transport_error",
            "output_limit_without_final_answer",
            "empty_success_response",
            "non_json_response",
            "schema_invalid",
            "forecast_invalid",
            "portfolio_inadmissible",
            "reserve_mismatch",
            "legal_but_strategically_suboptimal",
            "oracle_legal_success",
        ],
        "telemetry": {
            "response_fields": [
                "request_started_at_utc", "latency_ms", "http_status", "request_id",
                "response_id", "response_model", "system_fingerprint", "service_tier",
                "finish_reason", "usage", "error", "raw_response_sha256",
            ],
            "usage_fields": [
                "input_tokens", "output_tokens", "total_tokens", "reasoning_tokens",
                "cached_input_tokens", "accepted_prediction_tokens", "rejected_prediction_tokens",
            ],
            "raw_response_policy": "store canonical raw response locally; publish only hashes and aggregate telemetry",
        },
        "analysis_protocol": {
            "module": "hedgemony_bench/mechanism_analysis.py",
            "module_sha256": file_sha256(ANALYSIS_MODULE),
            "finalizer": "scripts/finalize_reasoning_mechanism.py",
            "finalizer_sha256": file_sha256(FINALIZER),
            "bootstrap_samples": 10_000,
            "bootstrap_seed": 20260823,
            "stored_scores_independently_recomputed": True,
        },
        "interpretation_boundary": "The three modes localize an observed gap to belief formation, strategic optimization, or interface/final-answer reliability only if the transcription gate passes. Results concern one endpoint and this synthetic game; they do not reveal hidden reasoning traces or establish general strategic competence.",
    }
    return {**body, "contract_root_sha256": sha256(canonical_json(body).encode()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(build_contract(), indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"reasoning-mechanism contract mismatch: {args.output}")
        print(f"reasoning-mechanism contract verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote reasoning-mechanism contract: {args.output}")


if __name__ == "__main__":
    main()
