#!/usr/bin/env python3
"""Run the frozen sub-$5 OpenAI construct-v2 matrix in serial batches."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
from typing import Any

import verifiers as vf
from verifiers.types import ClientConfig, EvalConfig
from verifiers.utils.eval_utils import print_results, run_evaluation


PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
CONTRACT_PATH = PACKAGE / "OPENAI_CONSTRUCT_V2_CONTRACT.json"
PROGRESS_PATH = PACKAGE / "outputs/OPENAI_CONSTRUCT_V2_PROGRESS.json"
EXPECTED_BUDGET_USD = 5.0


def load_contract() -> dict[str, Any]:
    from freeze_openai_construct_v2 import build_contract

    recorded = json.loads(CONTRACT_PATH.read_text())
    if recorded != build_contract():
        raise SystemExit("frozen OpenAI construct-v2 contract failed exact rebuild")
    if recorded["status"] != "frozen-unexecuted":
        raise SystemExit("contract is not frozen-unexecuted")
    return recorded


def run_directories(model: str) -> set[Path]:
    return {
        path.parent.resolve()
        for path in PACKAGE.glob(
            f"**/outputs/evals/hedgemony-bench--{model}/*/metadata.json"
        )
    }


def config_for(batch: dict[str, Any], contract: dict[str, Any]) -> EvalConfig:
    envelope = contract["request_envelope"]
    return EvalConfig(
        env_id="hedgemony-bench",
        env_args={
            "suite": contract["suite"],
            "prompt_condition": batch["prompt_condition"],
            "start_example": batch["start_example"],
        },
        env_dir_path=str(PACKAGE.parent),
        endpoint_id=f"openai-{batch['model']}",
        model=batch["model"],
        client_config=ClientConfig(
            api_key_var="OPENAI_API_KEY",
            api_base_url="https://api.openai.com/v1",
            timeout=600,
            max_retries=0,
        ),
        sampling_args={
            "response_format": envelope["response_format"],
            "max_tokens": envelope["maximum_output_tokens"],
            "reasoning_effort": envelope["reasoning_effort"],
        },
        num_examples=batch["examples"],
        rollouts_per_example=envelope["rollouts_per_rendering"],
        max_concurrent=envelope["maximum_concurrency"],
        max_retries=envelope["benchmark_retries"],
        debug=True,
        save_results=True,
    )


def price_table(contract: dict[str, Any]) -> dict[str, tuple[float, float]]:
    return {
        item["model"]: (
            item["input_usd_per_million_tokens"],
            item["output_usd_per_million_tokens"],
        )
        for item in contract["models"]
    }


def worst_batch_cost(batch: dict[str, Any], contract: dict[str, Any]) -> float:
    input_price, output_price = price_table(contract)[batch["model"]]
    envelope = contract["request_envelope"]
    return batch["attempts"] * (
        envelope["maximum_input_tokens_for_cost_bound"] * input_price
        + envelope["maximum_output_tokens"] * output_price
    ) / 1_000_000


def audit_rows(path: Path, model: str, contract: dict[str, Any]) -> dict[str, Any]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    failures = 0
    input_tokens = 0.0
    output_tokens = 0.0
    usage_missing_rows = 0
    envelope = contract["request_envelope"]
    for row in rows:
        completion = row.get("completion") or []
        content = "".join(
            str(item.get("content") or "")
            for item in completion
            if isinstance(item, dict)
        ).strip()
        failures += int(bool(row.get("error")) or not content)
        usage = row.get("token_usage") or {}
        if usage.get("input_tokens") is None or usage.get("output_tokens") is None:
            usage_missing_rows += 1
            input_tokens += envelope["maximum_input_tokens_for_cost_bound"]
            output_tokens += envelope["maximum_output_tokens"]
        else:
            input_tokens += float(usage["input_tokens"])
            output_tokens += float(usage["output_tokens"])
    input_price, output_price = price_table(contract)[model]
    cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    return {
        "rows": len(rows),
        "provider_or_empty_failures": failures,
        "usage_missing_rows_costed_at_contract_maximum": usage_missing_rows,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "recorded_cost_usd": cost,
    }


def read_progress(contract: dict[str, Any]) -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        return {
            "contract_root_sha256": contract["contract_root_sha256"],
            "accepted_batches": [],
            "stopped_conditions": [],
            "recorded_cost_usd": 0.0,
        }
    progress = json.loads(PROGRESS_PATH.read_text())
    if progress["contract_root_sha256"] != contract["contract_root_sha256"]:
        raise SystemExit("progress belongs to a different contract")
    return progress


def write_progress(progress: dict[str, Any]) -> None:
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approved-budget-usd", type=float)
    args = parser.parse_args()
    contract = load_contract()
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    vf.load_environment(
        env_id="hedgemony-bench",
        suite="challenge_v2",
        prompt_condition="cued",
        start_example=0,
        max_examples=10,
    )
    print(
        json.dumps(
            {
                "status": "preflight-passed",
                "contract_root_sha256": contract["contract_root_sha256"],
                "attempts": contract["execution"]["total_attempts"],
                "worst_case_cost_usd": contract["cost_controls"][
                    "total_worst_case_usd"
                ],
                "paid_calls_made": False,
            },
            indent=2,
        )
    )
    if not args.execute:
        print("DRY RUN ONLY: no provider request was made.")
        return
    if args.approved_budget_usd != EXPECTED_BUDGET_USD:
        parser.error("execution requires --approved-budget-usd 5")
    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is not set")

    progress = read_progress(contract)
    completed = {item["sequence"] for item in progress["accepted_batches"]}
    stopped = {
        (item["model"], item["prompt_condition"])
        for item in progress["stopped_conditions"]
    }
    batches = contract["execution"]["serial_order"]
    os.chdir(PACKAGE)
    for batch in batches:
        condition = (batch["model"], batch["prompt_condition"])
        if batch["sequence"] in completed or condition in stopped:
            continue
        remaining_worst = sum(
            worst_batch_cost(item, contract)
            for item in batches
            if item["sequence"] not in completed
            and (item["model"], item["prompt_condition"]) not in stopped
            and item["sequence"] >= batch["sequence"]
        )
        if progress["recorded_cost_usd"] + remaining_worst >= EXPECTED_BUDGET_USD:
            raise SystemExit("hard budget preflight failed before next batch")

        before = run_directories(batch["model"])
        print(
            f"[{batch['sequence']}/8] {batch['model']} / "
            f"{batch['prompt_condition']} / examples "
            f"{batch['start_example']}..{batch['start_example'] + batch['examples'] - 1}",
            flush=True,
        )
        result = asyncio.run(run_evaluation(config_for(batch, contract)))
        print_results(result)
        created = sorted(run_directories(batch["model"]) - before)
        if len(created) != 1:
            raise SystemExit(f"expected one new result directory, got {created}")
        audit = audit_rows(created[0] / "results.jsonl", batch["model"], contract)
        if audit["rows"] != batch["attempts"]:
            raise SystemExit(
                f"batch {batch['sequence']} expected {batch['attempts']} rows, "
                f"found {audit['rows']}"
            )
        progress["accepted_batches"].append(
            {
                **batch,
                "run_id": created[0].name,
                "path": str(created[0].relative_to(REPO)),
                **audit,
            }
        )
        progress["recorded_cost_usd"] = sum(
            item["recorded_cost_usd"] for item in progress["accepted_batches"]
        )
        if batch["start_example"] == 0 and audit["provider_or_empty_failures"] > 10:
            progress["stopped_conditions"].append(
                {
                    "model": batch["model"],
                    "prompt_condition": batch["prompt_condition"],
                    "reason": "provider-or-empty failure rate exceeded 50% after 20 attempts",
                }
            )
            stopped.add(condition)
        write_progress(progress)

    print(json.dumps(progress, indent=2))


if __name__ == "__main__":
    main()
