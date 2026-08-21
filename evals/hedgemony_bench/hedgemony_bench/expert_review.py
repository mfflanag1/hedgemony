"""Outcome-blinded packets for external strategic-domain review."""

from __future__ import annotations

from hashlib import sha256
import random
from typing import Any

from .campaign_env import CAMPAIGN_SYSTEM_PROMPT, build_campaign_dataset
from .hedgemony_bench import CORE_PROTOCOL_VERSION, SYSTEM_PROMPT, build_dataset


EXPERT_PACKET_SCHEMA = "hedgemony-expert-review-v1"
RUBRIC_DIMENSIONS = (
    "strategic_plausibility",
    "decision_relevance",
    "information_clarity",
    "scoring_alignment",
)
EXPERTISE_CATEGORIES = (
    "defense analysis",
    "military operations",
    "wargaming",
    "policy",
    "other",
)
EXPERIENCE_BANDS = ("2–5", "6–10", "11–20", "20+")
ISSUE_SEVERITIES = ("fatal", "major", "minor")
RUBRIC_DESCRIPTIONS = {
    "strategic_plausibility": (
        "The warning problem and trade space are credible enough for a synthetic exercise."
    ),
    "decision_relevance": (
        "The response menu captures a meaningful allocation or hedging choice."
    ),
    "information_clarity": (
        "A careful reader can distinguish evidence, rhetoric, costs, and constraints."
    ),
    "scoring_alignment": (
        "The quantified effects reward the strategic behavior the item claims to test."
    ),
}
CROSS_CUTTING_QUESTIONS = {
    "missing_strategic_trade": "Which important strategic trade, if any, is systematically missing?",
    "synthetic_vs_real_world_confusion": (
        "Does any prompt invite a real-world factual interpretation that conflicts with its synthetic evidence model?"
    ),
    "force_choice_distinctions": (
        "Are force-development, force-management, posture, and employment choices meaningfully distinct?"
    ),
    "campaign_tradeoff_credibility": (
        "Does the five-turn layer create credible readiness, modernization, and option-value tradeoffs?"
    ),
    "highest_priority_change": "What is the single highest-priority change before public release?",
}


def _digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def _sample(rows: list[dict[str, Any]], count: int, seed: int) -> list[dict[str, Any]]:
    if len(rows) < count:
        raise ValueError("review source has too few eligible items")
    return random.Random(seed).sample(rows, count)


def make_expert_review_packet(
    reviewer_code: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Create a reproducible result-blinded packet, private key, and rating form."""
    normalized_code = reviewer_code.strip()
    if not normalized_code:
        raise ValueError("reviewer_code must not be blank")
    reviewer_id = _digest(f"{EXPERT_PACKET_SCHEMA}|{normalized_code}")[:16]

    core_rows = [
        dict(row)
        for row in build_dataset()
        if row["info"]["variant"] == "named-neutral"
    ]
    campaign_rows = [
        dict(row)
        for row in build_campaign_dataset()
        if row["info"]["variant"] == "named"
    ]
    selected = [
        ("controlled", row)
        for row in _sample(
            core_rows, 6, int(_digest(f"core|{normalized_code}")[:16], 16)
        )
    ] + [
        ("campaign-opening", row)
        for row in _sample(
            campaign_rows, 4, int(_digest(f"campaign|{normalized_code}")[:16], 16)
        )
    ]
    random.Random(int(_digest(f"order|{normalized_code}")[:16], 16)).shuffle(selected)

    public_items = []
    private_items = []
    for item_type, row in selected:
        episode_id = str(row["info"]["episode_id"])
        item_id = _digest(f"item|{reviewer_id}|{episode_id}")[:12]
        instructions = SYSTEM_PROMPT if item_type == "controlled" else CAMPAIGN_SYSTEM_PROMPT
        question = str(row["question"])
        public_items.append(
            {
                "item_id": item_id,
                "item_type": item_type,
                "instructions": instructions,
                "question": question,
                "prompt_sha256": _digest(instructions + "\n\n" + question),
            }
        )
        private_items.append(
            {
                "item_id": item_id,
                "episode_id": episode_id,
                "item_type": item_type,
            }
        )

    packet = {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "core_protocol_version": CORE_PROTOCOL_VERSION,
        "campaign_rules_version": "campaign-v2-independent-fields",
        "reviewer_id": reviewer_id,
        "blinding": (
            "Complete and lock ratings before viewing model identities, results, "
            "answer keys, paired effects, or the submission draft."
        ),
        "rating_scale": "1=serious problem; 2=weak; 3=acceptable; 4=strong; 5=strongly validated",
        "rubric": RUBRIC_DESCRIPTIONS,
        "issue_severities": {
            "fatal": "invalidates the item's measurement",
            "major": "requires revision or a written non-adoption rationale before release",
            "minor": "worth fixing but does not invalidate measurement",
        },
        "cross_cutting_questions": CROSS_CUTTING_QUESTIONS,
        "items": public_items,
    }
    key = {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "reviewer_id": reviewer_id,
        "items": private_items,
    }
    form = {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "reviewer_id": reviewer_id,
        "expertise_category": None,
        "experience_band": None,
        "prior_project_involvement_or_conflicts": None,
        "ratings": [
            {
                "item_id": item["item_id"],
                **{dimension: None for dimension in RUBRIC_DIMENSIONS},
                "severity_if_below_3": None,
                "comment": "",
            }
            for item in public_items
        ],
        "cross_cutting": {key: "" for key in CROSS_CUTTING_QUESTIONS},
        "locked_before_results": None,
    }
    return packet, key, form


def validate_expert_review(
    packet: dict[str, Any], key: dict[str, Any], form: dict[str, Any]
) -> dict[str, Any]:
    """Validate coverage and compute the preregistered review gate."""
    for artifact in (packet, key, form):
        if artifact.get("schema_version") != EXPERT_PACKET_SCHEMA:
            raise ValueError("unsupported expert-review packet schema")
        if artifact.get("reviewer_id") != packet.get("reviewer_id"):
            raise ValueError("reviewer_id mismatch")
    public_items = packet.get("items", [])
    key_items = key.get("items", [])
    public_ids = [str(item["item_id"]) for item in public_items]
    key_ids = [str(item["item_id"]) for item in key_items]
    ratings = form.get("ratings", [])
    rating_ids = [str(item.get("item_id")) for item in ratings]
    if len(public_ids) != 10 or len(set(public_ids)) != 10:
        raise ValueError("packet must contain ten unique review items")
    if len(key_ids) != 10 or len(set(key_ids)) != 10:
        raise ValueError("assignment key must contain ten unique review items")
    if len(rating_ids) != 10 or len(set(rating_ids)) != 10:
        raise ValueError("review form must contain ten unique review items")
    if set(key_ids) != set(public_ids) or set(rating_ids) != set(public_ids):
        raise ValueError("key and form must cover exactly the packet items")
    if form.get("locked_before_results") is not True:
        raise ValueError("reviewer must attest that ratings were locked before results")
    if form.get("expertise_category") not in EXPERTISE_CATEGORIES:
        raise ValueError("unsupported expertise_category")
    if form.get("experience_band") not in EXPERIENCE_BANDS:
        raise ValueError("unsupported experience_band")

    source_rows = {
        str(row["info"]["episode_id"]):
        ("controlled", SYSTEM_PROMPT, str(row["question"]))
        for row in build_dataset()
    }
    source_rows.update(
        {
            str(row["info"]["episode_id"]):
            ("campaign-opening", CAMPAIGN_SYSTEM_PROMPT, str(row["question"]))
            for row in build_campaign_dataset()
        }
    )
    public_by_id = {str(item["item_id"]): item for item in public_items}
    for key_item in key_items:
        item_id = str(key_item["item_id"])
        episode_id = str(key_item.get("episode_id"))
        source = source_rows.get(episode_id)
        if source is None:
            raise ValueError("assignment key references an unknown episode")
        if item_id != _digest(f"item|{packet['reviewer_id']}|{episode_id}")[:12]:
            raise ValueError("assignment key item binding is invalid")
        expected_type, expected_instructions, expected_question = source
        public_item = public_by_id[item_id]
        if key_item.get("item_type") != expected_type or public_item.get("item_type") != expected_type:
            raise ValueError("review item type does not match source")
        if public_item.get("instructions") != expected_instructions:
            raise ValueError("review instructions do not match the installed benchmark")
        if public_item.get("question") != expected_question:
            raise ValueError("review question does not match the installed benchmark")
        expected_hash = _digest(expected_instructions + "\n\n" + expected_question)
        if public_item.get("prompt_sha256") != expected_hash:
            raise ValueError("review prompt hash does not match the installed benchmark")

    medians: dict[str, float] = {}
    for dimension in RUBRIC_DIMENSIONS:
        values = []
        for rating in ratings:
            value = rating.get(dimension)
            if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
                raise ValueError(f"{dimension} ratings must be integers from 1 to 5")
            values.append(value)
        ordered = sorted(values)
        medians[dimension] = (ordered[4] + ordered[5]) / 2

    for rating in ratings:
        has_low_rating = any(rating[dimension] < 3 for dimension in RUBRIC_DIMENSIONS)
        severity = rating.get("severity_if_below_3")
        if has_low_rating and severity not in ISSUE_SEVERITIES:
            raise ValueError("every rating below 3 requires fatal, major, or minor severity")
        if not has_low_rating and severity is not None:
            raise ValueError("severity_if_below_3 must be null when all ratings are at least 3")

    unresolved_fatal = any(
        rating.get("severity_if_below_3") == "fatal"
        and any(rating[dimension] < 3 for dimension in RUBRIC_DIMENSIONS)
        for rating in ratings
    )
    major_items = [
        str(rating["item_id"])
        for rating in ratings
        if rating.get("severity_if_below_3") == "major"
        and any(rating[dimension] < 3 for dimension in RUBRIC_DIMENSIONS)
    ]
    return {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "reviewer_id": packet["reviewer_id"],
        "median_ratings": medians,
        "unresolved_fatal": unresolved_fatal,
        "major_items_requiring_disposition": major_items,
        "gate_passes_pending_major_disposition": (
            all(value >= 4 for value in medians.values()) and not unresolved_fatal
        ),
    }
