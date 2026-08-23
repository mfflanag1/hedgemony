#!/usr/bin/env python3
"""Run the frozen local challenge matrix with global concurrency exactly one."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
from typing import Any
from urllib.request import urlopen

import verifiers as vf
from verifiers.types import ClientConfig, EvalConfig
from verifiers.utils.eval_utils import print_results, run_evaluation


PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
CONTRACT_PATH = PACKAGE / "LOCAL_CHALLENGE_V1_CONTRACT.json"
ENDPOINTS_PATH = PACKAGE / "configs/local-challenge-endpoints.toml"
# Prime's local-environment resolver runs the backend from the environment root,
# so verifiers writes saved results beneath the package rather than repo root.
OUTPUT_ROOT = PACKAGE / "outputs/evals"


def load_contract() -> dict[str, Any]:
    from freeze_local_challenge import build_contract

    recorded = json.loads(CONTRACT_PATH.read_text())
    if recorded != build_contract():
        raise SystemExit("frozen local challenge contract failed exact rebuild check")
    print(f"local challenge contract verified: {CONTRACT_PATH}")
    return recorded


def verify_local_artifacts(contract: dict[str, Any]) -> None:
    with urlopen("http://127.0.0.1:11434/api/tags", timeout=10) as response:
        tags = json.load(response)["models"]
    actual = {item["name"]: item["digest"] for item in tags}
    mismatches = [
        f"{model['tag']}: expected {model['digest']}, got {actual.get(model['tag'])}"
        for model in contract["models"]
        if actual.get(model["tag"]) != model["digest"]
    ]
    if mismatches:
        raise SystemExit("local artifact mismatch:\n" + "\n".join(mismatches))


def run_directories(model: str) -> set[Path]:
    root = OUTPUT_ROOT / f"hedgemony-bench--{model}"
    if not root.exists():
        return set()
    return {path.parent.resolve() for path in root.glob("*/metadata.json")}


def config_for(model: dict[str, Any], prompt_condition: str) -> EvalConfig:
    return EvalConfig(
        env_id="hedgemony-bench",
        env_args={"suite": "challenge", "prompt_condition": prompt_condition},
        env_dir_path=str(PACKAGE.parent),
        endpoint_id=model["endpoint_id"],
        model=model["tag"],
        client_config=ClientConfig(
            api_key_var="OLLAMA_API_KEY",
            api_base_url="http://127.0.0.1:11434/v1",
            timeout=600,
            max_retries=0,
        ),
        sampling_args={
            "response_format": {"type": "json_object"},
            "max_tokens": 800,
            "temperature": 0,
        },
        num_examples=48,
        rollouts_per_example=3,
        max_concurrent=1,
        max_retries=0,
        debug=True,
        save_results=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--start-at", type=int, default=1, choices=range(1, 9))
    args = parser.parse_args()

    contract = load_contract()
    verify_local_artifacts(contract)
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    # Fail before collection if the exact local environment cannot be imported.
    vf.load_environment(
        env_id="hedgemony-bench", suite="challenge", prompt_condition="cued"
    )
    models = {item["endpoint_id"]: item for item in contract["models"]}
    accepted: list[dict[str, Any]] = []
    os.environ["OLLAMA_API_KEY"] = "local"
    os.chdir(PACKAGE)

    for condition in contract["execution"]["serial_order"]:
        sequence = condition["sequence"]
        if sequence < args.start_at:
            continue
        model = models[condition["endpoint_id"]]
        config = config_for(model, condition["prompt_condition"])
        if args.dry_run:
            print(json.dumps({
                "sequence": sequence,
                "config": config.model_dump(mode="json"),
            }))
            continue

        before = run_directories(model["tag"])
        print(
            f"[{sequence}/8] {model['tag']} / {condition['prompt_condition']}",
            flush=True,
        )
        result = asyncio.run(run_evaluation(config))
        print_results(result)
        created = sorted(run_directories(model["tag"]) - before)
        if len(created) != 1:
            raise SystemExit(
                f"expected one new result directory for sequence {sequence}, got {created}"
            )
        rows = sum(1 for _ in (created[0] / "results.jsonl").open())
        if rows != 144:
            raise SystemExit(
                f"sequence {sequence} incomplete: expected 144 rows, found {rows}"
            )
        accepted.append({
            "sequence": sequence,
            "model": model["tag"],
            "prompt_condition": condition["prompt_condition"],
            "run_id": created[0].name,
            "rows": rows,
            "path": str(created[0].relative_to(REPO)),
        })
        progress = REPO / "outputs/local-challenge-v1-progress.json"
        progress.parent.mkdir(parents=True, exist_ok=True)
        progress.write_text(json.dumps({"accepted_runs": accepted}, indent=2) + "\n")

    if not args.dry_run:
        print(json.dumps({"accepted_runs": accepted}, indent=2))


if __name__ == "__main__":
    main()
