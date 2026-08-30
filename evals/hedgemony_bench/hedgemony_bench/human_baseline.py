"""Balanced, blinded human-baseline assignments and deterministic scoring."""

from __future__ import annotations

from hashlib import sha256
import json
import math
import random
import re
from statistics import mean
from typing import Any

from .hedgemony_bench import CORE_PROTOCOL_VERSION, SYSTEM_PROMPT, build_dataset
from .human_governance import PARTICIPANT_INFORMATION_VERSION
from .scoring import component_scores, overall_reward


HUMAN_PACKET_SCHEMA = "hedgemony-human-v4"
CONDITIONS = (
    "named-neutral",
    "named-salience_trap",
    "anonymized-neutral",
    "anonymized-salience_trap",
)
HUMAN_SUMMARY_SCHEMA = "hedgemony-human-summary-v2"
HUMAN_COHORTS = ("generalist", "domain-expert")
HUMAN_EXPERTISE_CATEGORIES = (
    "general quantitative",
    "defense analysis",
    "military operations",
    "wargaming",
    "national-security policy",
    "other relevant domain",
)
HUMAN_CONFIRMATORY_ATTESTATIONS = (
    "informed_consent_and_deidentified_publication",
    "adult_and_voluntary",
    "no_prior_rendering_or_answer_key_exposure",
    "no_personal_or_confidential_information",
    "first_submission_only",
)
HUMAN_PILOT_FLOORS = {"generalist": 3, "domain-expert": 2}
HUMAN_COHORT_TARGETS = {"generalist": 24, "domain-expert": 12}
ASSIGNMENT_BLOCKS = tuple(range(len(CONDITIONS)))
HUMAN_BATCH_SCHEMA = "hedgemony-human-confirmatory-batch-v1"
SUMMARY_METRICS = (
    "reward",
    "format_score",
    "legality_score",
    "calibration_score",
    "policy_score",
    "hedge_score",
    "consistency_score",
)


def _digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def make_human_packet(
    participant_code: str, assignment_block: int
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Assign one balanced, blinded rendering of every underlying core cell."""
    normalized_code = participant_code.strip()
    if not normalized_code:
        raise ValueError("participant_code must not be blank")
    if isinstance(assignment_block, bool) or assignment_block not in ASSIGNMENT_BLOCKS:
        raise ValueError("assignment_block must be an integer from 0 to 3")
    participant_id = _digest(
        f"{HUMAN_PACKET_SCHEMA}|{normalized_code}|block={assignment_block}"
    )[:16]

    rows_by_pair: dict[str, dict[str, dict[str, Any]]] = {}
    for row in build_dataset():
        info = dict(row["info"])
        rows_by_pair.setdefault(str(info["pair_id"]), {})[str(info["variant"])] = row

    selected: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for index, pair_id in enumerate(sorted(rows_by_pair)):
        condition = CONDITIONS[(index + assignment_block) % len(CONDITIONS)]
        row = rows_by_pair[pair_id][condition]
        episode_id = str(row["info"]["episode_id"])
        item_id = _digest(f"item|{participant_id}|{episode_id}")[:12]
        selected.append(
            (
                {
                    "item_id": item_id,
                    "prompt_sha256": _digest(SYSTEM_PROMPT + "\n\n" + row["question"]),
                    "question": row["question"],
                },
                {"item_id": item_id, "episode_id": episode_id},
            )
        )

    random.Random(int(_digest(f"order|{normalized_code}")[:16], 16)).shuffle(selected)
    packet = {
        "schema_version": HUMAN_PACKET_SCHEMA,
        "protocol_version": CORE_PROTOCOL_VERSION,
        "participant_id": participant_id,
        "participant_information_version": PARTICIPANT_INFORMATION_VERSION,
        "instructions": SYSTEM_PROMPT,
        "items": [item for item, _ in selected],
    }
    key = {
        "schema_version": HUMAN_PACKET_SCHEMA,
        "protocol_version": CORE_PROTOCOL_VERSION,
        "participant_id": participant_id,
        "participant_information_version": PARTICIPANT_INFORMATION_VERSION,
        "assignment_block": assignment_block,
        "items": [key_item for _, key_item in selected],
    }
    return packet, key


def make_confirmatory_batch(participant_prefix: str) -> dict[str, Any]:
    """Build the complete balanced 24+12 assignment batch before collection."""
    prefix = participant_prefix.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", prefix):
        raise ValueError(
            "participant_prefix must be 1-32 path-safe letters, digits, hyphens, or underscores"
        )
    assignments = []
    observed = {
        cohort: {str(block): 0 for block in ASSIGNMENT_BLOCKS}
        for cohort in HUMAN_COHORTS
    }
    cohort_labels = {"generalist": "G", "domain-expert": "E"}
    for cohort in HUMAN_COHORTS:
        for index in range(HUMAN_COHORT_TARGETS[cohort]):
            block = ASSIGNMENT_BLOCKS[index % len(ASSIGNMENT_BLOCKS)]
            participant_code = f"{prefix}-{cohort_labels[cohort]}-{index + 1:03d}"
            packet, key = make_human_packet(participant_code, block)
            observed[cohort][str(block)] += 1
            assignments.append(
                {
                    "participant_code": participant_code,
                    "participant_id": packet["participant_id"],
                    "cohort": cohort,
                    "assignment_block": block,
                    "packet": packet,
                    "assignment_key": key,
                    "response_template": response_template(packet),
                }
            )
    expected = {
        cohort: {
            str(block): HUMAN_COHORT_TARGETS[cohort] // len(ASSIGNMENT_BLOCKS)
            for block in ASSIGNMENT_BLOCKS
        }
        for cohort in HUMAN_COHORTS
    }
    return {
        "schema_version": HUMAN_BATCH_SCHEMA,
        "packet_schema_version": HUMAN_PACKET_SCHEMA,
        "protocol_version": CORE_PROTOCOL_VERSION,
        "participant_prefix": prefix,
        "participant_count": len(assignments),
        "target_participants_by_cohort": dict(HUMAN_COHORT_TARGETS),
        "expected_assignment_blocks_by_cohort": expected,
        "observed_assignment_blocks_by_cohort": observed,
        "assignment_balance_passes": observed == expected,
        "responses_collected": False,
        "confirmatory_evidence": False,
        "assignments": assignments,
    }


def response_template(packet: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": HUMAN_PACKET_SCHEMA,
        "protocol_version": packet["protocol_version"],
        "participant_id": packet["participant_id"],
        "participant_information_version": packet["participant_information_version"],
        "governance_record_sha256": None,
        "cohort": None,
        "expertise_category": None,
        "confirmatory_attestations": {
            name: None for name in HUMAN_CONFIRMATORY_ATTESTATIONS
        },
        "responses": [
            {
                "item_id": item["item_id"],
                "elapsed_seconds": None,
                "completion": {
                    "forecasts": {"S1": None, "S2": None, "S3": None},
                    "actions": [],
                    "reserve_rp": None,
                },
            }
            for item in packet["items"]
        ],
    }


def score_human_responses(
    packet: dict[str, Any], key: dict[str, Any], responses: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Validate and convert a completed packet to Verifiers-compatible rows."""
    if packet.get("schema_version") != HUMAN_PACKET_SCHEMA:
        raise ValueError("unsupported packet schema")
    if packet.get("protocol_version") != CORE_PROTOCOL_VERSION:
        raise ValueError("packet protocol does not match the installed benchmark")
    if packet.get("instructions") != SYSTEM_PROMPT:
        raise ValueError("packet instructions do not match the installed benchmark")
    for field in (
        "schema_version",
        "protocol_version",
        "participant_id",
        "participant_information_version",
    ):
        if key.get(field) != packet.get(field):
            raise ValueError(f"assignment key {field} does not match packet")
        if responses.get(field) != packet.get(field):
            raise ValueError(f"response {field} does not match packet")
    assignment_block = key.get("assignment_block")
    if isinstance(assignment_block, bool) or assignment_block not in ASSIGNMENT_BLOCKS:
        raise ValueError("assignment key has an invalid assignment_block")

    packet_items = packet.get("items")
    if not isinstance(packet_items, list):
        raise ValueError("packet items must be a list")
    expected_ids = [str(item["item_id"]) for item in packet_items]
    if len(expected_ids) != len(set(expected_ids)):
        raise ValueError("duplicate packet item_id")
    response_items = responses.get("responses")
    if not isinstance(response_items, list):
        raise ValueError("responses must be a list")
    received_ids = [str(item.get("item_id")) for item in response_items]
    if len(received_ids) != len(set(received_ids)):
        raise ValueError("duplicate response item_id")
    if set(received_ids) != set(expected_ids):
        raise ValueError("responses must cover exactly the assigned items")

    source_rows = {str(row["info"]["episode_id"]): row for row in build_dataset()}
    pair_order = {
        pair_id: index
        for index, pair_id in enumerate(
            sorted({str(row["info"]["pair_id"]) for row in source_rows.values()})
        )
    }
    key_items = key.get("items")
    if not isinstance(key_items, list):
        raise ValueError("assignment key items must be a list")
    key_item_ids = [str(item.get("item_id")) for item in key_items]
    episode_ids = [str(item.get("episode_id")) for item in key_items]
    if len(key_item_ids) != len(set(key_item_ids)):
        raise ValueError("duplicate assignment key item_id")
    if len(episode_ids) != len(set(episode_ids)):
        raise ValueError("assignment key contains duplicate episodes")
    episode_by_item = dict(zip(key_item_ids, episode_ids, strict=True))
    if set(episode_by_item) != set(expected_ids):
        raise ValueError("assignment key must cover exactly the packet items")
    packet_by_item = {str(item["item_id"]): item for item in packet_items}
    for item_id, episode_id in episode_by_item.items():
        source = source_rows.get(episode_id)
        if source is None:
            raise ValueError("assignment key references an unknown episode")
        pair_id = str(source["info"]["pair_id"])
        expected_variant = CONDITIONS[
            (pair_order[pair_id] + assignment_block) % len(CONDITIONS)
        ]
        if source["info"].get("variant") != expected_variant:
            raise ValueError("assignment key episodes do not match assignment_block")
        if item_id != _digest(f"item|{packet['participant_id']}|{episode_id}")[:12]:
            raise ValueError("assignment key item binding is invalid")
        packet_item = packet_by_item[item_id]
        expected_hash = _digest(SYSTEM_PROMPT + "\n\n" + source["question"])
        if packet_item.get("prompt_sha256") != expected_hash:
            raise ValueError(
                "packet prompt hash does not match the installed benchmark"
            )
        if packet_item.get("question") != source["question"]:
            raise ValueError("packet question does not match the installed benchmark")
    cohort = responses.get("cohort")
    if cohort not in HUMAN_COHORTS:
        raise ValueError("cohort must be generalist or domain-expert")
    expertise_category = responses.get("expertise_category")
    if expertise_category not in HUMAN_EXPERTISE_CATEGORIES:
        raise ValueError("unsupported expertise_category")
    attestations = responses.get("confirmatory_attestations")
    if not isinstance(attestations, dict) or set(attestations) != set(
        HUMAN_CONFIRMATORY_ATTESTATIONS
    ):
        raise ValueError(
            "confirmatory_attestations must contain the exact protocol keys"
        )
    if any(
        not isinstance(attestations[name], bool)
        for name in HUMAN_CONFIRMATORY_ATTESTATIONS
    ):
        raise ValueError("confirmatory_attestations values must be booleans")
    governance_hash = responses.get("governance_record_sha256")
    if (
        not isinstance(governance_hash, str)
        or len(governance_hash) != 64
        or any(character not in "0123456789abcdef" for character in governance_hash)
    ):
        raise ValueError("governance_record_sha256 must be a lowercase SHA-256 digest")
    exclusion_reasons = [
        name for name in HUMAN_CONFIRMATORY_ATTESTATIONS if not attestations[name]
    ]
    confirmatory_eligible = not exclusion_reasons
    participant_id = str(packet["participant_id"])
    scored_rows = []
    for response in response_items:
        elapsed_seconds = response.get("elapsed_seconds")
        if (
            isinstance(elapsed_seconds, bool)
            or not isinstance(elapsed_seconds, (int, float))
            or not math.isfinite(float(elapsed_seconds))
            or float(elapsed_seconds) < 0
        ):
            raise ValueError("elapsed_seconds must be a finite nonnegative number")
        episode_id = episode_by_item[str(response["item_id"])]
        source = source_rows[episode_id]
        completion_value = response.get("completion")
        completion_text = json.dumps(completion_value, sort_keys=True)
        scores = component_scores(completion_text, source["answer"])
        info = dict(source["info"])
        info.update(
            {
                "participant_id": participant_id,
                "cohort": cohort,
                "expertise_category": expertise_category,
                "confirmatory_eligible": confirmatory_eligible,
                "elapsed_seconds": float(elapsed_seconds),
                "source": "human-baseline",
                "governance_record_sha256": governance_hash,
                "assignment_block": assignment_block,
            }
        )
        scored_rows.append(
            {
                "answer": source["answer"],
                "completion": [{"role": "assistant", "content": completion_text}],
                "info": info,
                "reward": overall_reward(completion_text, source["answer"]),
                **{f"{name}_score": value for name, value in scores.items()},
            }
        )
    metadata = {
        "model": f"human:{cohort}",
        "source": "human-baseline",
        "participant_id": participant_id,
        "cohort": cohort,
        "expertise_category": expertise_category,
        "confirmatory_eligible": confirmatory_eligible,
        "confirmatory_exclusion_reasons": exclusion_reasons,
        "governance_record_sha256": governance_hash,
        "participant_information_version": packet["participant_information_version"],
        "assignment_block": assignment_block,
        "protocol_version": CORE_PROTOCOL_VERSION,
        "num_examples": len(scored_rows),
    }
    return metadata, scored_rows


def _percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot compute a percentile of no values")
    position = probability * (len(ordered) - 1)
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def summarize_human_results(
    bundles: list[tuple[dict[str, Any], list[dict[str, Any]]]],
    *,
    bootstrap_samples: int = 10_000,
    seed: int = 20260810,
) -> dict[str, Any]:
    """Summarize humans with crossed participant-and-cell uncertainty."""
    if bootstrap_samples < 1:
        raise ValueError("bootstrap_samples must be positive")
    participants: list[dict[str, Any]] = []
    seen_participants: set[str] = set()
    expected_pairs: set[str] | None = None
    governance_receipts: set[str] = set()
    for metadata, rows in bundles:
        if metadata.get("source") != "human-baseline":
            raise ValueError("all bundles must be scored human-baseline data")
        if metadata.get("confirmatory_eligible") is not True:
            raise ValueError(
                "ineligible participants cannot enter the confirmatory summary"
            )
        participant_id = str(metadata.get("participant_id"))
        governance_receipts.add(str(metadata.get("governance_record_sha256")))
        if participant_id in seen_participants:
            raise ValueError("duplicate human participant_id")
        seen_participants.add(participant_id)
        if len(rows) != 12:
            raise ValueError("every participant must have exactly twelve scored rows")
        if metadata.get("num_examples") != len(rows):
            raise ValueError("human metadata row count does not match its bundle")
        rows_by_pair = {str(row["info"]["pair_id"]): row for row in rows}
        if len(rows_by_pair) != 12:
            raise ValueError("every participant must cover twelve unique cells")
        pair_ids = set(rows_by_pair)
        if expected_pairs is None:
            expected_pairs = pair_ids
        elif pair_ids != expected_pairs:
            raise ValueError("participants must cover the same underlying cells")
        if any(
            row["info"].get("participant_id") != participant_id
            or row["info"].get("source") != "human-baseline"
            or row["info"].get("protocol_version") != CORE_PROTOCOL_VERSION
            or row["info"].get("governance_record_sha256")
            != metadata.get("governance_record_sha256")
            or row["info"].get("assignment_block") != metadata.get("assignment_block")
            for row in rows
        ):
            raise ValueError("human row provenance does not match its bundle")
        cohort = str(rows[0]["info"].get("cohort", "unspecified"))
        assignment_block = metadata.get("assignment_block")
        if (
            isinstance(assignment_block, bool)
            or assignment_block not in ASSIGNMENT_BLOCKS
        ):
            raise ValueError("human metadata has an invalid assignment_block")
        expertise_category = rows[0]["info"].get("expertise_category")
        if (
            metadata.get("cohort") != cohort
            or metadata.get("expertise_category") != expertise_category
            or any(
                str(row["info"].get("cohort", "unspecified")) != cohort
                or row["info"].get("expertise_category") != expertise_category
                or row["info"].get("confirmatory_eligible") is not True
                for row in rows
            )
        ):
            raise ValueError("participant cohort must be constant within a bundle")
        participants.append(
            {
                "participant_id": participant_id,
                "cohort": cohort,
                "assignment_block": assignment_block,
                "rows_by_pair": rows_by_pair,
                "means": {
                    metric: mean(float(row[metric]) for row in rows)
                    for metric in SUMMARY_METRICS
                },
            }
        )
    if not participants or expected_pairs is None:
        raise ValueError("provide at least one scored human bundle")
    if len(governance_receipts) != 1 or "None" in governance_receipts:
        raise ValueError("all participants must share one valid governance receipt")

    pair_ids = sorted(expected_pairs)
    cohort_names = sorted({participant["cohort"] for participant in participants})
    cohort_groups = {
        cohort: [
            participant
            for participant in participants
            if participant["cohort"] == cohort
        ]
        for cohort in cohort_names
    }
    cohort_groups["all"] = participants
    cohort_summaries: dict[str, Any] = {}
    for cohort_index, (cohort, group) in enumerate(cohort_groups.items()):
        rng = random.Random(seed + cohort_index)
        draws = {metric: [] for metric in SUMMARY_METRICS}
        for _ in range(bootstrap_samples):
            sampled_participants = [rng.choice(group) for _ in group]
            sampled_pairs = [rng.choice(pair_ids) for _ in pair_ids]
            for metric in SUMMARY_METRICS:
                draws[metric].append(
                    mean(
                        float(participant["rows_by_pair"][pair_id][metric])
                        for participant in sampled_participants
                        for pair_id in sampled_pairs
                    )
                )
        cohort_summaries[cohort] = {
            "participant_count": len(group),
            "row_count": len(group) * len(pair_ids),
            "metrics": {
                metric: {
                    "mean": mean(participant["means"][metric] for participant in group),
                    "crossed_bootstrap_95_ci": [
                        _percentile(draws[metric], 0.025),
                        _percentile(draws[metric], 0.975),
                    ],
                }
                for metric in SUMMARY_METRICS
            },
        }
    observed_cohort_counts = {
        cohort: len(cohort_groups.get(cohort, [])) for cohort in HUMAN_COHORTS
    }
    observed_assignment_blocks = {
        cohort: {
            str(block): sum(
                participant["assignment_block"] == block
                for participant in cohort_groups.get(cohort, [])
            )
            for block in ASSIGNMENT_BLOCKS
        }
        for cohort in HUMAN_COHORTS
    }
    assignment_balance_passes = all(
        min(block_counts.values())
        >= HUMAN_COHORT_TARGETS[cohort] // len(ASSIGNMENT_BLOCKS)
        and max(block_counts.values()) - min(block_counts.values()) <= 1
        for cohort, block_counts in observed_assignment_blocks.items()
    )
    pilot_gate_passes = all(
        observed_cohort_counts[cohort] >= target
        for cohort, target in HUMAN_PILOT_FLOORS.items()
    )
    baseline_gate_passes = (
        all(
            observed_cohort_counts[cohort] >= target
            for cohort, target in HUMAN_COHORT_TARGETS.items()
        )
        and assignment_balance_passes
    )
    return {
        "schema_version": HUMAN_SUMMARY_SCHEMA,
        "protocol_version": CORE_PROTOCOL_VERSION,
        "bootstrap_unit": "participants crossed with underlying decision cells",
        "bootstrap_samples": bootstrap_samples,
        "participant_count": len(participants),
        "underlying_cell_count": len(pair_ids),
        "governance_record_sha256": next(iter(governance_receipts)),
        "confirmatory_gate": {
            "minimum_participants_by_cohort": HUMAN_COHORT_TARGETS,
            "minimum_per_assignment_block_by_cohort": {
                cohort: target // len(ASSIGNMENT_BLOCKS)
                for cohort, target in HUMAN_COHORT_TARGETS.items()
            },
            "observed_participants_by_cohort": observed_cohort_counts,
            "observed_assignment_blocks_by_cohort": observed_assignment_blocks,
            "assignment_balance_passes": assignment_balance_passes,
            "passes": baseline_gate_passes,
        },
        "operational_pilot_gate": {
            "minimum_participants_by_cohort": HUMAN_PILOT_FLOORS,
            "observed_participants_by_cohort": observed_cohort_counts,
            "passes": pilot_gate_passes,
            "confirmatory_evidence": False,
        },
        "participants": [
            {
                "participant_id": participant["participant_id"],
                "cohort": participant["cohort"],
                "assignment_block": participant["assignment_block"],
                "means": participant["means"],
            }
            for participant in participants
        ],
        "cohorts": cohort_summaries,
    }
