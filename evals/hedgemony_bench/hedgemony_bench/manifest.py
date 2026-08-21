"""Cryptographic manifest for exact benchmark prompts and answer keys."""

from __future__ import annotations

from hashlib import sha256
import json
from typing import Any

from .campaign_env import CAMPAIGN_SYSTEM_PROMPT, build_campaign_dataset
from .hedgemony_bench import CORE_PROTOCOL_VERSION, SYSTEM_PROMPT, build_dataset


MANIFEST_SCHEMA = "hedgemony-manifest-v1"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(value: Any) -> str:
    text = value if isinstance(value, str) else canonical_json(value)
    return sha256(text.encode("utf-8")).hexdigest()


def build_protocol_manifest() -> dict[str, Any]:
    core_entries = []
    for row in build_dataset():
        info = dict(row["info"])
        core_entries.append(
            {
                "episode_id": info["episode_id"],
                "pair_id": info["pair_id"],
                "label_variant": info["label_variant"],
                "frame_variant": info["frame_variant"],
                "seed": info["seed"],
                "prompt_sha256": content_hash(SYSTEM_PROMPT + "\n\n" + row["question"]),
                "answer_sha256": content_hash(json.loads(row["answer"])),
            }
        )

    campaign_entries = []
    campaign_versions = set()
    for row in build_campaign_dataset():
        info = dict(row["info"])
        campaign = json.loads(row["answer"])
        campaign_versions.add(str(campaign["rules_version"]))
        campaign_entries.append(
            {
                "episode_id": info["episode_id"],
                "pair_id": info["pair_id"],
                "label_variant": info["label_variant"],
                "seed": info["seed"],
                "turn_count": campaign["turn_count"],
                "prompt_sha256": content_hash(
                    CAMPAIGN_SYSTEM_PROMPT + "\n\n" + row["question"]
                ),
                "answer_sha256": content_hash(campaign),
            }
        )

    if len(campaign_versions) != 1:
        raise ValueError("campaign dataset must use exactly one protocol version")
    core_entries.sort(key=lambda item: str(item["episode_id"]))
    campaign_entries.sort(key=lambda item: str(item["episode_id"]))
    core_pairs = {str(item["pair_id"]) for item in core_entries}
    campaign_pairs = {str(item["pair_id"]) for item in campaign_entries}
    campaign_turns_by_pair = {
        pair_id: {
            int(item["turn_count"])
            for item in campaign_entries
            if str(item["pair_id"]) == pair_id
        }
        for pair_id in campaign_pairs
    }
    if any(len(turn_counts) != 1 for turn_counts in campaign_turns_by_pair.values()):
        raise ValueError("matched campaign renderings disagree on turn count")
    unique_campaign_decisions = sum(
        next(iter(turn_counts)) for turn_counts in campaign_turns_by_pair.values()
    )
    body = {
        "schema_version": MANIFEST_SCHEMA,
        "core_protocol_version": CORE_PROTOCOL_VERSION,
        "campaign_protocol_version": next(iter(campaign_versions)),
        "counts": {
            "core_underlying_cells": len(core_pairs),
            "core_served_episodes": len(core_entries),
            "campaign_underlying_games": len(campaign_pairs),
            "campaign_served_rollouts": len(campaign_entries),
            "campaign_decisions": sum(item["turn_count"] for item in campaign_entries),
            "unique_underlying_decisions": len(core_pairs) + unique_campaign_decisions,
            "served_decisions": len(core_entries) + sum(
                item["turn_count"] for item in campaign_entries
            ),
        },
        "core": core_entries,
        "campaign": campaign_entries,
    }
    return {**body, "root_sha256": content_hash(body)}
