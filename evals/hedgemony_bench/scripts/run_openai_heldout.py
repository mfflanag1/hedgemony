#!/usr/bin/env python3
"""Validate and, only with explicit authorization, run the frozen OpenAI pilot."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 compatibility
    import tomli as tomllib

from hedgemony_bench.heldout import (
    SYSTEM_PROMPT,
    audit_private_split,
    build_heldout_dataset,
    read_private_material,
    verify_private_manifest,
)


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = PACKAGE_ROOT / "OPENAI_HELDOUT_V2_CONTRACT.json"
TEMPLATE_PATH = PACKAGE_ROOT / "configs/frontier-openai-heldout-v2.toml"
COMMITMENT_PATH = PACKAGE_ROOT / "HELDOUT_COMMITMENT.json"
EXPECTED_BUDGET_USD = 25.0


def load_and_validate(private_dir: Path) -> tuple[dict, float, int]:
    contract = json.loads(CONTRACT_PATH.read_text())
    commitment = json.loads(COMMITMENT_PATH.read_text())
    key, manifest = read_private_material(private_dir)
    verify_private_manifest(key, manifest, commitment)
    audit_private_split(manifest)

    if commitment["manifest_root_sha256"] != contract["manifest_root_sha256"]:
        raise AssertionError("contract does not name the current held-out commitment")
    if contract["status"] != "frozen-unexecuted":
        raise AssertionError("contract is not in the frozen-unexecuted state")
    if sum(item["episodes"] for item in contract["conditions"]) != 384:
        raise AssertionError("contract request count changed")

    dataset = build_heldout_dataset(
        private_dir,
        suite="core",
        commitment_path=COMMITMENT_PATH,
    )
    max_text_bytes = max(
        len((SYSTEM_PROMPT + "\n\n" + row["question"]).encode("utf-8"))
        for row in dataset
    )
    input_bound = int(
        contract["request_envelope"]["max_input_tokens_per_request_for_cost_bound"]
    )
    # UTF-8 byte count upper-bounds ordinary text tokens; 2,048 tokens cover
    # chat framing and request metadata beyond the literal prompt text.
    if max_text_bytes + 2048 > input_bound:
        raise AssertionError("a prompt exceeds the frozen conservative input bound")

    output_bound = int(
        contract["request_envelope"]["max_completion_tokens_per_request"]
    )
    prices = contract["pricing_usd_per_million_tokens"]
    raw_cost = sum(
        item["episodes"]
        * (
            input_bound * prices[item["model"]]["input"]
            + output_bound * prices[item["model"]]["output"]
        )
        / 1_000_000
        for item in contract["conditions"]
    )
    ceiling = raw_cost * contract["cost_controls"]["safety_multiplier"]
    if abs(raw_cost - contract["cost_controls"]["raw_worst_case_usd"]) > 1e-9:
        raise AssertionError("contract raw cost receipt is stale")
    if abs(ceiling - contract["cost_controls"]["preflight_ceiling_usd"]) > 1e-9:
        raise AssertionError("contract safety cost receipt is stale")
    if ceiling >= EXPECTED_BUDGET_USD:
        raise AssertionError("frozen preflight ceiling is not below authorization")
    return contract, ceiling, max_text_bytes


def render_runtime_config(private_dir: Path, contract: dict) -> str:
    template = TEMPLATE_PATH.read_text()
    rendered = template.replace(
        "__HEDGEMONY_PRIVATE_DIR__", str(private_dir)
    ).replace("__HEDGEMONY_COMMITMENT_PATH__", str(COMMITMENT_PATH))
    config = tomllib.loads(rendered)
    expected_conditions = [
        (item["model"], item["reasoning_effort"], item["episodes"])
        for item in contract["conditions"]
    ]
    endpoints = tomllib.loads(
        (PACKAGE_ROOT / "configs/frontier-openai-endpoints.toml").read_text()
    )["endpoint"]
    endpoint_models = {item["endpoint_id"]: item["model"] for item in endpoints}
    actual_conditions = [
        (
            endpoint_models[item["endpoint_id"]],
            item["sampling_args"]["reasoning_effort"],
            item["num_examples"],
        )
        for item in config["eval"]
    ]
    envelope = contract["request_envelope"]
    if actual_conditions != expected_conditions:
        raise AssertionError("runtime conditions differ from the frozen contract")
    if (
        config["rollouts_per_example"] != envelope["rollouts_per_episode"]
        or config["max_concurrent"] != envelope["max_concurrent"]
        or config["max_retries"] != envelope["benchmark_retries"]
        or config["max_tokens"] != envelope["max_completion_tokens_per_request"]
        or any(
            item["sampling_args"]["max_tokens"]
            != envelope["max_completion_tokens_per_request"]
            for item in config["eval"]
        )
    ):
        raise AssertionError("runtime request envelope differs from the contract")
    return rendered


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--private-dir",
        default=os.environ.get("HEDGEMONY_PRIVATE_DIR"),
        help="external heldout-v2 directory (or set HEDGEMONY_PRIVATE_DIR)",
    )
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approved-budget-usd", type=float)
    args = parser.parse_args()
    if not args.private_dir:
        parser.error("set HEDGEMONY_PRIVATE_DIR or pass --private-dir")

    private_dir = Path(args.private_dir).expanduser().resolve()
    contract, ceiling, max_text_bytes = load_and_validate(private_dir)
    runtime_config = render_runtime_config(private_dir, contract)
    print(json.dumps({
        "status": "preflight-passed",
        "manifest_root_sha256": contract["manifest_root_sha256"],
        "requests": contract["request_envelope"]["total_requests"],
        "maximum_prompt_text_bytes": max_text_bytes,
        "conservative_cost_ceiling_usd": ceiling,
        "paid_calls_made": False,
    }, indent=2))

    if not args.execute:
        print("DRY RUN ONLY: no provider request was made.")
        return
    if args.approved_budget_usd != EXPECTED_BUDGET_USD:
        parser.error("execution requires --approved-budget-usd 25")
    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is not set")

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".toml",
        prefix="hedgemony-openai-v2-",
        dir=PACKAGE_ROOT / "configs",
        delete=False,
    ) as handle:
        handle.write(runtime_config)
        runtime_path = Path(handle.name)
    try:
        subprocess.run(
            ["prime", "eval", "run", str(runtime_path), "--skip-upload"],
            cwd=PACKAGE_ROOT,
            check=True,
        )
    finally:
        runtime_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
