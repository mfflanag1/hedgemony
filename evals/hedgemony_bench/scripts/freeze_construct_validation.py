#!/usr/bin/env python3
"""Freeze or verify the public construct-validity and prompt-ablation protocol."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from hedgemony_bench.construct_challenges import construct_challenge_receipt
from hedgemony_bench.hedgemony_bench import (
    SYSTEM_PROMPT,
    UNCUED_SYSTEM_PROMPT,
    build_dataset,
)


SCHEMA = "hedgemony-construct-validation-v1"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(value: Any) -> str:
    text = value if isinstance(value, str) else canonical_json(value)
    return sha256(text.encode("utf-8")).hexdigest()


def prompt_condition_receipt(condition: str) -> dict[str, Any]:
    system_prompt = SYSTEM_PROMPT if condition == "cued" else UNCUED_SYSTEM_PROMPT
    rows = [dict(row) for row in build_dataset(suite="challenge", prompt_condition=condition)]
    tasks = [
        {
            "episode_id": row["info"]["episode_id"],
            "prompt_sha256": content_hash(system_prompt + "\n\n" + row["question"]),
            "answer_sha256": content_hash(json.loads(row["answer"])),
        }
        for row in rows
    ]
    return {
        "condition": condition,
        "system_prompt_sha256": content_hash(system_prompt),
        "tasks": len(tasks),
        "task_root_sha256": content_hash(tasks),
    }


def build_commitment() -> dict[str, Any]:
    challenge = construct_challenge_receipt()
    prompt_conditions = [
        prompt_condition_receipt("cued"),
        prompt_condition_receipt("uncued"),
    ]
    body = {
        "schema_version": SCHEMA,
        "status": "frozen-awaiting-model-and-human-collection",
        "freeze_date": "2026-08-22",
        "challenge_suite": challenge,
        "prompt_ablation": {
            "conditions": prompt_conditions,
            "invariant": (
                "answers, scenarios, scoring, and output contract are identical; only the "
                "thesis/trap warning text differs"
            ),
            "primary_estimand": (
                "difference-in-differences: uncued-minus-cued change in trap-minus-neutral reward"
            ),
            "primary_metrics": [
                "all-attempt reward",
                "answer coverage",
                "calibration",
                "policy",
                "hedge",
                "exact legality",
            ],
            "uncertainty_unit": (
                "underlying cell; prompt conditions, renderings, and repeats remain clustered"
            ),
            "multiplicity": (
                "reward interaction is primary; component interactions are descriptive"
            ),
        },
        "selection_disclosure": (
            "challenge seeds were selected only against deterministic static policies before "
            "any model or human saw the suite"
        ),
        "execution_gate": (
            "model identities, repeats, output ceilings, and maximum spend must be locked in a "
            "separate run contract before collection"
        ),
    }
    return {**body, "commitment_root_sha256": content_hash(body)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evals/hedgemony_bench/CONSTRUCT_VALIDITY_COMMITMENT.json"),
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    commitment = build_commitment()
    rendered = json.dumps(commitment, indent=2, sort_keys=True) + "\n"
    if args.check:
        if not args.output.exists() or args.output.read_text() != rendered:
            raise SystemExit(f"construct-validity commitment mismatch: {args.output}")
        print(f"construct-validity commitment verified: {args.output}")
        return
    args.output.write_text(rendered)
    print(f"wrote construct-validity commitment: {args.output}")


if __name__ == "__main__":
    main()
