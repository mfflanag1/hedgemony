"""Outcome-blinded packets for external strategic-domain review."""

from __future__ import annotations

from hashlib import sha256
import json
import random
from typing import Any

from .campaign_env import CAMPAIGN_SYSTEM_PROMPT, build_campaign_dataset
from .hedgemony_bench import CORE_PROTOCOL_VERSION, SYSTEM_PROMPT, build_dataset
from .human_governance import PRACTITIONER_INFORMATION, PRACTITIONER_INFORMATION_VERSION


EXPERT_PACKET_SCHEMA = "hedgemony-expert-review-v4"
EXPERT_DISPOSITION_SCHEMA = "hedgemony-expert-disposition-v2"
EXPERT_PANEL_SCHEMA = "hedgemony-expert-panel-v1"
PRACTITIONER_REVIEW_TARGET = 2
PRACTITIONER_EXPERTISE_REQUIREMENTS = {
    "operations_or_wargaming": ("military operations", "wargaming"),
    "analysis_or_policy": ("defense analysis", "policy"),
}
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
CONFLICT_CATEGORIES = (
    "none",
    "prior project involvement",
    "access to nonpublic RAND material",
    "other relevant conflict",
)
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
    governance_record_sha256: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Create a reproducible result-blinded packet, private key, and rating form."""
    normalized_code = reviewer_code.strip()
    if not normalized_code:
        raise ValueError("reviewer_code must not be blank")
    if (
        not isinstance(governance_record_sha256, str)
        or len(governance_record_sha256) != 64
        or any(
            character not in "0123456789abcdef"
            for character in governance_record_sha256
        )
    ):
        raise ValueError("governance_record_sha256 must be a lowercase SHA-256 digest")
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
        instructions = (
            SYSTEM_PROMPT if item_type == "controlled" else CAMPAIGN_SYSTEM_PROMPT
        )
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
        "practitioner_information": PRACTITIONER_INFORMATION,
        "governance_record_sha256": governance_record_sha256,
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
        "governance_record_sha256": governance_record_sha256,
        "items": private_items,
    }
    form = {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "reviewer_id": reviewer_id,
        "practitioner_information_version": PRACTITIONER_INFORMATION_VERSION,
        "governance_record_sha256": governance_record_sha256,
        "consent_to_participate_and_publish_deidentified_review": None,
        "expertise_category": None,
        "experience_band": None,
        "conflict_category": None,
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
        if artifact.get("governance_record_sha256") != packet.get(
            "governance_record_sha256"
        ):
            raise ValueError("governance record mismatch")
    if packet.get("practitioner_information") != PRACTITIONER_INFORMATION:
        raise ValueError(
            "practitioner information does not match the installed protocol"
        )
    if form.get("practitioner_information_version") != PRACTITIONER_INFORMATION_VERSION:
        raise ValueError("practitioner information version mismatch")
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
    if form.get("consent_to_participate_and_publish_deidentified_review") is not True:
        raise ValueError("reviewer consent must be recorded before validation")
    if form.get("expertise_category") not in EXPERTISE_CATEGORIES:
        raise ValueError("unsupported expertise_category")
    if form.get("experience_band") not in EXPERIENCE_BANDS:
        raise ValueError("unsupported experience_band")
    if form.get("conflict_category") not in CONFLICT_CATEGORIES:
        raise ValueError("unsupported conflict_category")
    cross_cutting = form.get("cross_cutting")
    if not isinstance(cross_cutting, dict) or set(cross_cutting) != set(
        CROSS_CUTTING_QUESTIONS
    ):
        raise ValueError("cross_cutting must contain the exact protocol questions")
    if any(
        not isinstance(cross_cutting[name], str) or not cross_cutting[name].strip()
        for name in CROSS_CUTTING_QUESTIONS
    ):
        raise ValueError("every cross-cutting response must be completed")

    source_rows = {
        str(row["info"]["episode_id"]): (
            "controlled",
            SYSTEM_PROMPT,
            str(row["question"]),
        )
        for row in build_dataset()
    }
    source_rows.update(
        {
            str(row["info"]["episode_id"]): (
                "campaign-opening",
                CAMPAIGN_SYSTEM_PROMPT,
                str(row["question"]),
            )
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
        if (
            key_item.get("item_type") != expected_type
            or public_item.get("item_type") != expected_type
        ):
            raise ValueError("review item type does not match source")
        if public_item.get("instructions") != expected_instructions:
            raise ValueError("review instructions do not match the installed benchmark")
        if public_item.get("question") != expected_question:
            raise ValueError("review question does not match the installed benchmark")
        expected_hash = _digest(expected_instructions + "\n\n" + expected_question)
        if public_item.get("prompt_sha256") != expected_hash:
            raise ValueError(
                "review prompt hash does not match the installed benchmark"
            )

    medians: dict[str, float] = {}
    for dimension in RUBRIC_DIMENSIONS:
        values = []
        for rating in ratings:
            value = rating.get(dimension)
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or not 1 <= value <= 5
            ):
                raise ValueError(f"{dimension} ratings must be integers from 1 to 5")
            values.append(value)
        ordered = sorted(values)
        medians[dimension] = (ordered[4] + ordered[5]) / 2

    for rating in ratings:
        has_low_rating = any(rating[dimension] < 3 for dimension in RUBRIC_DIMENSIONS)
        severity = rating.get("severity_if_below_3")
        if has_low_rating and severity not in ISSUE_SEVERITIES:
            raise ValueError(
                "every rating below 3 requires fatal, major, or minor severity"
            )
        if not has_low_rating and severity is not None:
            raise ValueError(
                "severity_if_below_3 must be null when all ratings are at least 3"
            )
        if has_low_rating and (
            not isinstance(rating.get("comment"), str) or not rating["comment"].strip()
        ):
            raise ValueError("every rating below 3 requires a substantive comment")

    issues = [
        {
            "item_id": str(rating["item_id"]),
            "severity": str(rating["severity_if_below_3"]),
            "dimensions_below_3": [
                dimension for dimension in RUBRIC_DIMENSIONS if rating[dimension] < 3
            ],
            "comment": rating["comment"].strip(),
        }
        for rating in ratings
        if any(rating[dimension] < 3 for dimension in RUBRIC_DIMENSIONS)
    ]
    fatal_items = [issue["item_id"] for issue in issues if issue["severity"] == "fatal"]
    major_items = [issue["item_id"] for issue in issues if issue["severity"] == "major"]
    numeric_gate_passes = all(value >= 4 for value in medians.values())
    return {
        "schema_version": EXPERT_PACKET_SCHEMA,
        "reviewer_id": packet["reviewer_id"],
        "governance_record_sha256": packet["governance_record_sha256"],
        "expertise_category": form["expertise_category"],
        "experience_band": form["experience_band"],
        "conflict_category": form["conflict_category"],
        "median_ratings": medians,
        "cross_cutting": {
            name: cross_cutting[name].strip() for name in CROSS_CUTTING_QUESTIONS
        },
        "issues": issues,
        "fatal_items_requiring_new_blinded_review": fatal_items,
        "unresolved_fatal": bool(fatal_items),
        "major_items_requiring_disposition": major_items,
        "numeric_gate_passes": numeric_gate_passes,
        "gate_passes_pending_major_disposition": numeric_gate_passes
        and not fatal_items,
    }


def make_expert_disposition_template(review_summary: dict[str, Any]) -> dict[str, Any]:
    """Create the only accepted major-issue disposition record."""
    if review_summary.get("schema_version") != EXPERT_PACKET_SCHEMA:
        raise ValueError("unsupported expert-review summary schema")
    return {
        "schema_version": EXPERT_DISPOSITION_SCHEMA,
        "reviewer_id": review_summary["reviewer_id"],
        "review_summary_sha256": _digest(
            json.dumps(review_summary, sort_keys=True, separators=(",", ":"))
        ),
        "change_log_ready_for_publication": None,
        "dispositions": [
            {
                "item_id": item_id,
                "decision": None,
                "rationale": "",
                "change_reference": "",
                "reviewer_followup_confirmed": None,
            }
            for item_id in review_summary.get("major_items_requiring_disposition", [])
        ],
    }


def finalize_expert_review(
    review_summary: dict[str, Any], disposition: dict[str, Any]
) -> dict[str, Any]:
    """Verify major dispositions and compute the final external-review gate."""
    if review_summary.get("schema_version") != EXPERT_PACKET_SCHEMA:
        raise ValueError("unsupported expert-review summary schema")
    if disposition.get("schema_version") != EXPERT_DISPOSITION_SCHEMA:
        raise ValueError("unsupported expert-disposition schema")
    if disposition.get("reviewer_id") != review_summary.get("reviewer_id"):
        raise ValueError("reviewer_id mismatch")
    expected_digest = _digest(
        json.dumps(review_summary, sort_keys=True, separators=(",", ":"))
    )
    if disposition.get("review_summary_sha256") != expected_digest:
        raise ValueError("disposition does not bind the locked review summary")
    entries = disposition.get("dispositions")
    if not isinstance(entries, list):
        raise ValueError("dispositions must be a list")
    expected_ids = list(review_summary.get("major_items_requiring_disposition", []))
    received_ids = [str(entry.get("item_id")) for entry in entries]
    if len(received_ids) != len(set(received_ids)) or set(received_ids) != set(
        expected_ids
    ):
        raise ValueError("dispositions must cover exactly the major review items")
    for entry in entries:
        decision = entry.get("decision")
        if decision not in {"fixed", "not_adopted_with_rationale"}:
            raise ValueError(
                "major disposition decision must be fixed or not_adopted_with_rationale"
            )
        if (
            not isinstance(entry.get("rationale"), str)
            or not entry["rationale"].strip()
        ):
            raise ValueError("every major disposition requires a rationale")
        if decision == "fixed" and (
            not isinstance(entry.get("change_reference"), str)
            or not entry["change_reference"].strip()
            or entry.get("reviewer_followup_confirmed") is not True
        ):
            raise ValueError(
                "fixed major issues require a change reference and reviewer follow-up"
            )
    publication_ready = disposition.get("change_log_ready_for_publication") is True
    gate_closed = (
        review_summary.get("numeric_gate_passes") is True
        and not review_summary.get("fatal_items_requiring_new_blinded_review")
        and publication_ready
    )
    return {
        "schema_version": EXPERT_DISPOSITION_SCHEMA,
        "reviewer_id": review_summary["reviewer_id"],
        "governance_record_sha256": review_summary["governance_record_sha256"],
        "review_summary_sha256": expected_digest,
        "expertise_category": review_summary["expertise_category"],
        "experience_band": review_summary["experience_band"],
        "conflict_category": review_summary["conflict_category"],
        "median_ratings": review_summary["median_ratings"],
        "numeric_gate_passes": review_summary.get("numeric_gate_passes") is True,
        "fatal_items_requiring_new_blinded_review": review_summary.get(
            "fatal_items_requiring_new_blinded_review", []
        ),
        "major_dispositions": entries,
        "change_log_ready_for_publication": publication_ready,
        "external_review_gate_closed": gate_closed,
    }


def finalize_expert_panel(final_reviews: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate independent blinded reviews into the publication panel gate."""
    if not final_reviews:
        raise ValueError("provide at least one finalized practitioner review")
    for review in final_reviews:
        if review.get("schema_version") != EXPERT_DISPOSITION_SCHEMA:
            raise ValueError("unsupported finalized practitioner-review schema")
        medians = review.get("median_ratings")
        if not isinstance(medians, dict) or set(medians) != set(RUBRIC_DIMENSIONS):
            raise ValueError("finalized review is missing rubric medians")
        if any(
            isinstance(medians[name], bool)
            or not isinstance(medians[name], (int, float))
            or not 1 <= float(medians[name]) <= 5
            for name in RUBRIC_DIMENSIONS
        ):
            raise ValueError("finalized rubric medians must be numeric from 1 to 5")
    reviewer_ids = [str(review.get("reviewer_id")) for review in final_reviews]
    if len(reviewer_ids) != len(set(reviewer_ids)):
        raise ValueError("practitioner panel cannot contain a duplicate reviewer")
    governance_receipts = {
        str(review.get("governance_record_sha256")) for review in final_reviews
    }
    if (
        len(governance_receipts) != 1
        or len(next(iter(governance_receipts))) != 64
        or any(
            character not in "0123456789abcdef"
            for character in next(iter(governance_receipts))
        )
    ):
        raise ValueError("practitioner panel must share one governance receipt")
    expertise_categories = {
        str(review.get("expertise_category")) for review in final_reviews
    }
    expertise_coverage = {
        name: any(category in accepted for category in expertise_categories)
        for name, accepted in PRACTITIONER_EXPERTISE_REQUIREMENTS.items()
    }
    independent_reviews = all(
        review.get("conflict_category") == "none" for review in final_reviews
    )
    individual_gates_pass = all(
        review.get("external_review_gate_closed") is True for review in final_reviews
    )
    panel_medians = {}
    for dimension in RUBRIC_DIMENSIONS:
        values = sorted(
            float(review["median_ratings"][dimension]) for review in final_reviews
        )
        midpoint = len(values) // 2
        panel_medians[dimension] = (
            values[midpoint]
            if len(values) % 2
            else (values[midpoint - 1] + values[midpoint]) / 2
        )
    panel_gate_closed = all(
        (
            len(final_reviews) >= PRACTITIONER_REVIEW_TARGET,
            independent_reviews,
            all(expertise_coverage.values()),
            individual_gates_pass,
        )
    )
    return {
        "schema_version": EXPERT_PANEL_SCHEMA,
        "governance_record_sha256": next(iter(governance_receipts)),
        "minimum_reviewers": PRACTITIONER_REVIEW_TARGET,
        "reviewer_count": len(final_reviews),
        "unique_reviewer_ids": reviewer_ids,
        "all_reviewers_conflict_free": independent_reviews,
        "expertise_coverage": expertise_coverage,
        "individual_review_gates_pass": individual_gates_pass,
        "panel_median_ratings": panel_medians,
        "final_review_sha256": [
            _digest(json.dumps(review, sort_keys=True, separators=(",", ":")))
            for review in final_reviews
        ],
        "practitioner_panel_gate_closed": panel_gate_closed,
    }
