#!/usr/bin/env python3
"""Freeze or verify the no-cost local challenge collection contract."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from typing import Any


PACKAGE = Path(__file__).resolve().parents[1]
CONSTRUCT = PACKAGE / "CONSTRUCT_VALIDITY_COMMITMENT.json"

MODEL_ARTIFACTS = [
    {
        "endpoint_id": "local-qwen3-4b-bounded",
        "tag": "qwen3:4b-no-think-8k",
        "digest": "bd5de50a391b6a59d9e4aebcabb7459609cc5c170696f888a18c9d281f03d302",
        "size_bytes": 2_497_292_848,
        "developer_origin": "China",
        "family": "Alibaba Qwen",
        "parameter_size": "4.0B",
        "quantization": "Q4_K_M",
        "template_condition": "bounded no-think; 8,192 context",
    },
    {
        "endpoint_id": "local-deepseek-r1-1.5b-bounded",
        "tag": "deepseek-r1:1.5b-no-think-8k",
        "digest": "6be90dc4882c8b15c9b4ca81a50395b99a1336c4ad8a3b6fc05ac3034bd4fb65",
        "size_bytes": 1_117_322_731,
        "developer_origin": "China",
        "family": "DeepSeek",
        "parameter_size": "1.8B",
        "quantization": "Q4_K_M",
        "template_condition": "bounded no-think; 8,192 context",
    },
    {
        "endpoint_id": "local-gemma3-4b-native",
        "tag": "gemma3:4b-8k",
        "digest": "9a85bcc81573558a742063baad488e6ee38ed7bc840a47259d9f2d4369dc3b80",
        "size_bytes": 3_338_801_819,
        "developer_origin": "United States",
        "family": "Google Gemma",
        "parameter_size": "4.3B",
        "quantization": "Q4_K_M",
        "template_condition": "native chat; 8,192 context",
    },
    {
        "endpoint_id": "local-llama3.2-3b-native",
        "tag": "llama3.2:3b-8k",
        "digest": "b7e10c3a892230224537a0405d82a9dc088fb081de77644e12a17c0e98cd9266",
        "size_bytes": 2_019_393_204,
        "developer_origin": "United States",
        "family": "Meta Llama",
        "parameter_size": "3.2B",
        "quantization": "Q4_K_M",
        "template_condition": "native chat; 8,192 context",
    },
]


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def build_contract() -> dict[str, Any]:
    construct = json.loads(CONSTRUCT.read_text())
    serial_order = [
        {
            "sequence": sequence,
            "endpoint_id": model["endpoint_id"],
            "prompt_condition": prompt_condition,
        }
        for sequence, (model, prompt_condition) in enumerate(
            (
                (model, prompt_condition)
                for model in MODEL_ARTIFACTS
                for prompt_condition in ("cued", "uncued")
            ),
            start=1,
        )
    ]
    body = {
        "schema_version": "hedgemony-local-challenge-contract-v1",
        "status": "amended-before-accepted-collection-after-excluded-pilot",
        "freeze_date": "2026-08-22",
        "amendment_date": "2026-08-22",
        "cost_ceiling_usd": 0,
        "suite": {
            "name": "challenge",
            "protocol_version": construct["challenge_suite"]["protocol_version"],
            "underlying_cells": 12,
            "renderings_per_cell": 4,
            "prompt_conditions": ["cued", "uncued"],
            "construct_commitment_root_sha256": construct[
                "commitment_root_sha256"
            ],
            "prompt_condition_receipts": construct["prompt_ablation"][
                "conditions"
            ],
        },
        "models": MODEL_ARTIFACTS,
        "serving": {
            "runtime": "Ollama 0.20.0 OpenAI-compatible local endpoint",
            "base_url": "http://127.0.0.1:11434/v1",
            "temperature": 0,
            "maximum_output_tokens": 800,
            "response_format": {"type": "json_object"},
            "rollouts_per_rendering": 3,
            "maximum_concurrency": 1,
            "maximum_concurrency_scope": "global across the complete matrix",
            "selective_retries": 0,
            "completion_repair": "none",
            "reasoning_mode_prompt_argument": "default",
        },
        "execution": {
            "accepted_runner": "scripts/run_local_challenge_serial.py",
            "serial_order": serial_order,
            "pilot_exclusion_registry": "LOCAL_CHALLENGE_V1_EXCLUSIONS.json",
            "matrix_toml_role": (
                "declarative matrix only; do not execute directly because verifiers 0.1.10 "
                "runs top-level [[eval]] entries concurrently"
            ),
        },
        "counts": {
            "model_conditions": 4,
            "prompt_conditions": 2,
            "rows_per_model_prompt_condition": 144,
            "total_attempts": 1_152,
        },
        "estimands": {
            "primary": construct["prompt_ablation"]["primary_estimand"],
            "primary_metric": "all-attempt reward",
            "components": construct["prompt_ablation"]["primary_metrics"][2:],
            "uncertainty": (
                "hierarchical bootstrap over cells, renderings, and three rollouts; "
                "prompt conditions paired within model and episode"
            ),
            "origin_comparison": (
                "descriptive family-by-family comparison only; no pooled China-versus-West "
                "causal or capability claim"
            ),
        },
        "comparison_boundary": (
            "Tasks, prompts, request arguments, context, and runtime are matched. The two "
            "reasoning-family artifacts use frozen bounded no-think templates while Gemma "
            "and Llama use native chat; cross-model results are operational conditions, not "
            "intrinsic family rankings. Within-model cued-versus-uncued contrasts remain clean."
        ),
        "stopping": (
            "Run every accepted attempt. Stop only for host instability, artifact digest "
            "mismatch, or a runtime/configuration change; never stop on benchmark score."
        ),
        "amendment_reason": (
            "The first launch revealed before completion that verifiers 0.1.10 applies "
            "max_concurrent within each [[eval]] and runs the eight top-level entries with "
            "asyncio.gather. It was interrupted after 72 partial rows. Those rows are "
            "irrevocably excluded; no scores were inspected before this amendment. The "
            "accepted runner launches one condition process at a time. Model artifacts, "
            "tasks, prompts, sampling arguments, estimands, counts, and stopping rule are "
            "unchanged."
        ),
    }
    return {
        **body,
        "contract_root_sha256": sha256(canonical_json(body).encode()).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=PACKAGE / "LOCAL_CHALLENGE_V1_CONTRACT.json"
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(build_contract(), indent=2) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"local challenge contract mismatch: {args.output}")
        print(f"local challenge contract verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote local challenge contract: {args.output}")


if __name__ == "__main__":
    main()
