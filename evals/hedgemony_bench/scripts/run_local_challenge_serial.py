#!/usr/bin/env python3
"""Run the frozen local challenge matrix with global concurrency exactly one."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any
from urllib.request import urlopen


PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
CONTRACT_PATH = PACKAGE / "LOCAL_CHALLENGE_V1_CONTRACT.json"
ENDPOINTS_PATH = PACKAGE / "configs/local-challenge-endpoints.toml"
# Prime's local-environment resolver runs the backend from the environment root,
# so verifiers writes saved results beneath the package rather than repo root.
OUTPUT_ROOT = PACKAGE / "outputs/evals"


def load_contract() -> dict[str, Any]:
    check = subprocess.run(
        [sys.executable, str(PACKAGE / "scripts/freeze_local_challenge.py"), "--check"],
        cwd=REPO,
        check=False,
    )
    if check.returncode:
        raise SystemExit("frozen local challenge contract failed exact rebuild check")
    return json.loads(CONTRACT_PATH.read_text())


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


def command_for(model: dict[str, Any], prompt_condition: str) -> list[str]:
    return [
        "prime", "eval", "run", "hedgemony-bench", "--skip-upload",
        "-p", str(PACKAGE.parent),
        "-e", str(ENDPOINTS_PATH),
        "-m", model["endpoint_id"],
        "-b", "http://127.0.0.1:11434/v1",
        "-k", "OLLAMA_API_KEY",
        "-a", json.dumps({"suite": "challenge", "prompt_condition": prompt_condition}),
        "-n", "48", "-r", "3", "-c", "1", "-t", "800", "-T", "0",
        "-S", json.dumps({
            "response_format": {"type": "json_object"},
            "max_tokens": 800,
            "temperature": 0,
        }),
        "--max-retries", "0", "-s", "-d",
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--start-at", type=int, default=1, choices=range(1, 9))
    args = parser.parse_args()

    contract = load_contract()
    verify_local_artifacts(contract)
    models = {item["endpoint_id"]: item for item in contract["models"]}
    accepted: list[dict[str, Any]] = []
    environment = {**os.environ, "OLLAMA_API_KEY": "local"}

    for condition in contract["execution"]["serial_order"]:
        sequence = condition["sequence"]
        if sequence < args.start_at:
            continue
        model = models[condition["endpoint_id"]]
        command = command_for(model, condition["prompt_condition"])
        if args.dry_run:
            print(json.dumps({"sequence": sequence, "command": command}))
            continue

        before = run_directories(model["tag"])
        print(
            f"[{sequence}/8] {model['tag']} / {condition['prompt_condition']}",
            flush=True,
        )
        subprocess.run(command, cwd=REPO, env=environment, check=True)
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
