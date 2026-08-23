#!/usr/bin/env python3
"""Run the frozen complementarity-v2 mechanism factorial, serially and resumably."""

from __future__ import annotations

import argparse
import asyncio
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
from typing import Any

from openai import AsyncOpenAI, APIError, APIStatusError

from hedgemony_bench.hedgemony_bench import build_dataset, system_prompt_for
from hedgemony_bench.mechanism_analysis import canonical_json, content_sha256, recompute_row
from hedgemony_bench.scoring import component_scores, overall_reward


PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
CONTRACT_PATH = PACKAGE / "OPENAI_REASONING_BUDGET_CONTRACT.json"
PROGRESS_PATH = PACKAGE / "outputs/OPENAI_REASONING_BUDGET_PROGRESS.json"
RAW_PATH = PACKAGE / "outputs/evals/hedgemony-bench--gpt-5.6-luna/reasoning-mechanism-v2/results.jsonl"
EXPECTED_BUDGET_USD = 15.0


def load_contract() -> dict[str, Any]:
    from freeze_reasoning_budget import build_contract

    recorded = json.loads(CONTRACT_PATH.read_text())
    if recorded != build_contract():
        raise SystemExit("frozen reasoning-mechanism contract failed exact rebuild")
    if recorded["status"] != "frozen-unexecuted-awaiting-separate-authorization":
        raise SystemExit("reasoning-mechanism contract is not executable")
    return recorded


def task_lookup() -> dict[tuple[str, str], dict[str, Any]]:
    lookup = {}
    for mode in ("full", "strategy_only", "transcription_control"):
        for row in build_dataset(
            suite="challenge_v2",
            prompt_condition="cued",
            task_mode=mode,
            rendering_subset="neutral_pair",
        ):
            lookup[(mode, row["info"]["episode_id"])] = dict(row)
    return lookup


def initial_progress(contract: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "hedgemony-reasoning-mechanism-progress-v1",
        "contract_root_sha256": contract["contract_root_sha256"],
        "raw_results_path": str(RAW_PATH.relative_to(REPO)),
        "accepted_sequences": [],
        "recorded_cost_usd": 0.0,
        "consecutive_operational_failures": 0,
        "observed_response_model": None,
        "observed_system_fingerprint": None,
        "terminal_status": "running",
        "terminal_reason": None,
    }


def read_progress(contract: dict[str, Any]) -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        if RAW_PATH.exists() and RAW_PATH.stat().st_size:
            raise SystemExit("raw rows exist without progress; refuse ambiguous resume")
        return initial_progress(contract)
    progress = json.loads(PROGRESS_PATH.read_text())
    if progress["contract_root_sha256"] != contract["contract_root_sha256"]:
        raise SystemExit("progress belongs to another mechanism contract")
    lines = [line for line in RAW_PATH.read_text().splitlines() if line.strip()]
    if len(lines) != len(progress["accepted_sequences"]):
        raise SystemExit("raw row count and progress disagree")
    if progress["accepted_sequences"] != list(range(1, len(lines) + 1)):
        raise SystemExit("resume is not an exact request-schedule prefix")
    return progress


def atomic_progress(progress: dict[str, Any]) -> None:
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = PROGRESS_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(progress, indent=2) + "\n")
    temporary.replace(PROGRESS_PATH)


def append_row(row: dict[str, Any]) -> None:
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RAW_PATH.open("a") as stream:
        stream.write(json.dumps(row, separators=(",", ":"), ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def nested(value: Any, *names: str) -> Any:
    for name in names:
        if value is None:
            return None
        value = value.get(name) if isinstance(value, dict) else getattr(value, name, None)
    return value


def usage_envelope(raw: dict[str, Any]) -> dict[str, Any]:
    usage = raw.get("usage") or {}
    details = usage.get("completion_tokens_details") or {}
    prompt_details = usage.get("prompt_tokens_details") or {}
    return {
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
        "total_tokens": usage.get("total_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
        "cached_input_tokens": prompt_details.get("cached_tokens"),
        "accepted_prediction_tokens": details.get("accepted_prediction_tokens"),
        "rejected_prediction_tokens": details.get("rejected_prediction_tokens"),
    }


def cost_for(usage: dict[str, Any], schedule: dict[str, Any], contract: dict[str, Any]) -> float:
    prices = contract["model"]["pricing_usd_per_million_tokens"]
    input_tokens = usage["input_tokens"]
    output_tokens = usage["output_tokens"]
    if input_tokens is None:
        input_tokens = contract["request_envelope"]["maximum_input_tokens_for_cost_bound"]
    if output_tokens is None:
        output_tokens = schedule["maximum_output_tokens"]
    return (float(input_tokens) * prices["input"] + float(output_tokens) * prices["output"]) / 1_000_000


def request_worst_case(schedule: dict[str, Any], contract: dict[str, Any]) -> float:
    return cost_for(
        {"input_tokens": None, "output_tokens": None}, schedule, contract
    )


def operational_failure(error: dict[str, Any] | None) -> bool:
    if error is None:
        return False
    status = error.get("http_status")
    return status is None or status == 429 or int(status) >= 500


async def collect_one(
    client: AsyncOpenAI,
    schedule: dict[str, Any],
    task: dict[str, Any],
    contract: dict[str, Any],
) -> dict[str, Any]:
    started = datetime.now(timezone.utc).isoformat()
    clock = time.perf_counter()
    raw: dict[str, Any]
    headers: dict[str, str] = {}
    status: int | None = None
    error: dict[str, Any] | None = None
    try:
        wrapped = await client.chat.completions.with_raw_response.create(
            model=contract["model"]["id"],
            messages=[
                {"role": "system", "content": system_prompt_for("cued", schedule["task_mode"])},
                {"role": "user", "content": task["question"]},
            ],
            reasoning_effort=schedule["reasoning_effort"],
            max_completion_tokens=schedule["maximum_output_tokens"],
            response_format=contract["request_envelope"]["response_format"],
        )
        status = wrapped.status_code
        headers = {key.lower(): value for key, value in wrapped.headers.items()}
        response = wrapped.parse()
        raw = response.model_dump(mode="json")
    except APIError as exc:
        status = exc.status_code if isinstance(exc, APIStatusError) else None
        request_id = getattr(exc, "request_id", None)
        error = {
            "type": type(exc).__name__,
            "message": str(exc)[:1000],
            "http_status": status,
            "request_id": request_id,
        }
        raw = {"error": error}
    latency_ms = (time.perf_counter() - clock) * 1000
    choice = (raw.get("choices") or [{}])[0]
    content = nested(choice, "message", "content") or ""
    usage = usage_envelope(raw)
    telemetry = {
        "request_started_at_utc": started,
        "latency_ms": latency_ms,
        "http_status": status,
        "request_id": headers.get("x-request-id") or (error or {}).get("request_id"),
        "response_id": raw.get("id"),
        "response_model": raw.get("model"),
        "system_fingerprint": raw.get("system_fingerprint"),
        "service_tier": raw.get("service_tier"),
        "finish_reason": choice.get("finish_reason"),
        "usage": usage,
        "error": error,
        "raw_response_sha256": content_sha256(raw),
        "recorded_cost_usd": cost_for(usage, schedule, contract),
    }
    info = {**task["info"], **schedule}
    completion = [{"role": "assistant", "content": content}]
    components = component_scores(completion, task["answer"])
    row = {
        "prompt": [
            {"role": "system", "content": system_prompt_for("cued", schedule["task_mode"])},
            {"role": "user", "content": task["question"]},
        ],
        "completion": completion,
        "answer": task["answer"],
        "info": info,
        "error": error,
        "telemetry": telemetry,
        "raw_response": raw,
        "reward": float(overall_reward(completion, task["answer"])),
        **{f"{name}_score": float(value) for name, value in components.items()},
        "answer_coverage": float(error is None and bool(content.strip())),
    }
    recompute_row(row)
    return row


async def execute(contract: dict[str, Any], progress: dict[str, Any]) -> None:
    client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"], max_retries=0, timeout=900)
    tasks = task_lookup()
    schedule = contract["execution"]["request_schedule"]
    start = len(progress["accepted_sequences"])
    for item in schedule[start:]:
        if progress["recorded_cost_usd"] + request_worst_case(item, contract) > EXPECTED_BUDGET_USD:
            progress["terminal_status"] = "operational-stop"
            progress["terminal_reason"] = "hard authorization gate before next request"
            atomic_progress(progress)
            return
        row = await collect_one(client, item, tasks[(item["task_mode"], item["episode_id"])], contract)
        append_row(row)
        progress["accepted_sequences"].append(item["sequence"])
        progress["recorded_cost_usd"] += row["telemetry"]["recorded_cost_usd"]
        if operational_failure(row["telemetry"]["error"]):
            progress["consecutive_operational_failures"] += 1
        else:
            progress["consecutive_operational_failures"] = 0
        response_model = row["telemetry"]["response_model"]
        fingerprint = row["telemetry"]["system_fingerprint"]
        if response_model:
            if progress["observed_response_model"] is None:
                progress["observed_response_model"] = response_model
            elif progress["observed_response_model"] != response_model:
                progress["terminal_status"] = "operational-stop"
                progress["terminal_reason"] = "observed response model changed"
        if fingerprint:
            if progress["observed_system_fingerprint"] is None:
                progress["observed_system_fingerprint"] = fingerprint
            elif progress["observed_system_fingerprint"] != fingerprint:
                progress["terminal_status"] = "operational-stop"
                progress["terminal_reason"] = "observed system fingerprint changed"
        if progress["consecutive_operational_failures"] >= 5:
            progress["terminal_status"] = "operational-stop"
            progress["terminal_reason"] = "five consecutive transport, 429, or HTTP 5xx failures"
        atomic_progress(progress)
        print(
            f"[{item['sequence']}/{len(schedule)}] {item['task_mode']} / "
            f"{item['reasoning_effort']} / {item['maximum_output_tokens']} / "
            f"${progress['recorded_cost_usd']:.6f}",
            flush=True,
        )
        if progress["terminal_status"] == "operational-stop":
            return
    progress["terminal_status"] = "completed"
    atomic_progress(progress)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approved-budget-usd", type=float)
    args = parser.parse_args()
    contract = load_contract()
    print(json.dumps({
        "status": "preflight-passed",
        "contract_root_sha256": contract["contract_root_sha256"],
        "attempts": contract["factorial"]["total_attempts"],
        "task_modes": contract["factorial"]["task_mode"],
        "raw_worst_case_usd": contract["cost_controls"]["raw_worst_case_usd"],
        "preflight_ceiling_usd": contract["cost_controls"]["preflight_ceiling_usd"],
        "required_authorization_usd": EXPECTED_BUDGET_USD,
        "paid_calls_made": False,
    }, indent=2))
    if not args.execute:
        print("DRY RUN ONLY: no provider request was made.")
        return
    if args.approved_budget_usd != EXPECTED_BUDGET_USD:
        parser.error("execution requires a new exact --approved-budget-usd 15")
    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is not set")
    progress = read_progress(contract)
    if progress["terminal_status"] not in {"running", "operational-stop"}:
        raise SystemExit(f"collection is already {progress['terminal_status']}")
    if progress["terminal_status"] == "operational-stop":
        raise SystemExit("operationally stopped collection cannot be resumed under this contract")
    asyncio.run(execute(contract, progress))


if __name__ == "__main__":
    main()
