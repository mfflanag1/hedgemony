#!/usr/bin/env python3
"""Run the frozen Luna reasoning-by-output-budget factorial in serial batches."""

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
CONTRACT_PATH = PACKAGE / "OPENAI_REASONING_BUDGET_CONTRACT.json"
PROGRESS_PATH = PACKAGE / "outputs/OPENAI_REASONING_BUDGET_PROGRESS.json"
EXPECTED_BUDGET_USD = 15.0


def load_contract() -> dict[str, Any]:
    from freeze_reasoning_budget import build_contract

    recorded = json.loads(CONTRACT_PATH.read_text())
    if recorded != build_contract():
        raise SystemExit("frozen reasoning-budget contract failed exact rebuild")
    if recorded["status"] != "frozen-unexecuted-awaiting-separate-authorization":
        raise SystemExit("reasoning-budget contract is not executable")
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
    model = contract["model"]["id"]
    return EvalConfig(
        env_id="hedgemony-bench",
        env_args={
            "suite": contract["suite"]["name"],
            "prompt_condition": contract["suite"]["prompt_condition"],
            "start_example": batch["start_example"],
        },
        env_dir_path=str(PACKAGE.parent),
        endpoint_id=f"openai-{model}",
        model=model,
        client_config=ClientConfig(
            api_key_var="OPENAI_API_KEY",
            api_base_url="https://api.openai.com/v1",
            timeout=900,
            max_retries=0,
        ),
        sampling_args={
            "response_format": envelope["response_format"],
            "max_tokens": batch["maximum_output_tokens"],
            "reasoning_effort": batch["reasoning_effort"],
        },
        num_examples=batch["examples"],
        rollouts_per_example=contract["factorial"]["rollouts_per_rendering"],
        max_concurrent=envelope["maximum_concurrency"],
        max_retries=envelope["benchmark_retries"],
        debug=True,
        save_results=True,
    )


def worst_batch_cost(batch: dict[str, Any], contract: dict[str, Any]) -> float:
    prices = contract["model"]["pricing_usd_per_million_tokens"]
    return batch["attempts"] * (
        contract["request_envelope"]["maximum_input_tokens_for_cost_bound"]
        * prices["input"]
        + batch["maximum_output_tokens"] * prices["output"]
    ) / 1_000_000


def audit_rows(path: Path, batch: dict[str, Any], contract: dict[str, Any]) -> dict[str, Any]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    failures = 0
    input_tokens = 0.0
    output_tokens = 0.0
    usage_missing_rows = 0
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
            input_tokens += contract["request_envelope"][
                "maximum_input_tokens_for_cost_bound"
            ]
            output_tokens += batch["maximum_output_tokens"]
        else:
            input_tokens += float(usage["input_tokens"])
            output_tokens += float(usage["output_tokens"])
    prices = contract["model"]["pricing_usd_per_million_tokens"]
    cost = (
        input_tokens * prices["input"] + output_tokens * prices["output"]
    ) / 1_000_000
    return {
        "rows": len(rows),
        "provider_or_empty_failures": failures,
        "usage_missing_rows_costed_at_contract_maximum": usage_missing_rows,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "recorded_cost_usd": cost,
    }


def arm(batch: dict[str, Any]) -> tuple[str, int]:
    return batch["reasoning_effort"], batch["maximum_output_tokens"]


def read_progress(contract: dict[str, Any]) -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        return {
            "contract_root_sha256": contract["contract_root_sha256"],
            "accepted_batches": [],
            "stopped_arms": [],
            "recorded_cost_usd": 0.0,
        }
    progress = json.loads(PROGRESS_PATH.read_text())
    if progress["contract_root_sha256"] != contract["contract_root_sha256"]:
        raise SystemExit("progress belongs to a different reasoning-budget contract")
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
        suite="challenge",
        prompt_condition="cued",
        start_example=0,
        max_examples=4,
    )
    print(
        json.dumps(
            {
                "status": "preflight-passed",
                "contract_root_sha256": contract["contract_root_sha256"],
                "attempts": contract["factorial"]["total_attempts"],
                "raw_worst_case_usd": contract["cost_controls"][
                    "raw_worst_case_usd"
                ],
                "preflight_ceiling_usd": contract["cost_controls"][
                    "preflight_ceiling_usd"
                ],
                "required_authorization_usd": EXPECTED_BUDGET_USD,
                "paid_calls_made": False,
            },
            indent=2,
        )
    )
    if not args.execute:
        print("DRY RUN ONLY: no provider request was made.")
        return
    if args.approved_budget_usd != EXPECTED_BUDGET_USD:
        parser.error("execution requires a separate --approved-budget-usd 15")
    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is not set")

    progress = read_progress(contract)
    completed = {item["sequence"] for item in progress["accepted_batches"]}
    stopped = {
        (item["reasoning_effort"], item["maximum_output_tokens"])
        for item in progress["stopped_arms"]
    }
    batches = contract["execution"]["serial_order"]
    model = contract["model"]["id"]
    os.chdir(PACKAGE)
    for batch in batches:
        if batch["sequence"] in completed or arm(batch) in stopped:
            continue
        remaining_worst = sum(
            worst_batch_cost(item, contract)
            for item in batches
            if item["sequence"] not in completed
            and arm(item) not in stopped
            and item["sequence"] >= batch["sequence"]
        )
        if progress["recorded_cost_usd"] + remaining_worst >= EXPECTED_BUDGET_USD:
            raise SystemExit("hard budget preflight failed before next batch")

        before = run_directories(model)
        print(
            f"[{batch['sequence']}/16] {model} / {batch['reasoning_effort']} / "
            f"{batch['maximum_output_tokens']} tokens / {batch['batch']}",
            flush=True,
        )
        result = asyncio.run(run_evaluation(config_for(batch, contract)))
        print_results(result)
        created = sorted(run_directories(model) - before)
        if len(created) != 1:
            raise SystemExit(f"expected one new result directory, got {created}")
        audit = audit_rows(created[0] / "results.jsonl", batch, contract)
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
        if batch["batch"] == "failure-gate" and audit[
            "provider_or_empty_failures"
        ] > 10:
            progress["stopped_arms"].append(
                {
                    "reasoning_effort": batch["reasoning_effort"],
                    "maximum_output_tokens": batch["maximum_output_tokens"],
                    "reason": "provider-or-empty failure rate exceeded 50% after 20 attempts",
                }
            )
            stopped.add(arm(batch))
        write_progress(progress)

    print(json.dumps(progress, indent=2))


if __name__ == "__main__":
    main()
