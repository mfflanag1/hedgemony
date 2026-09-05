"""Frozen preregistration for human and practitioner external validation."""

from __future__ import annotations

from hashlib import sha256
import json
from typing import Any

from .expert_review import (
    EXPERT_PACKET_SCHEMA,
    PRACTITIONER_EXPERTISE_REQUIREMENTS,
    PRACTITIONER_REVIEW_TARGET,
    RUBRIC_DIMENSIONS,
)
from .human_baseline import (
    ASSIGNMENT_BLOCKS,
    HUMAN_COHORT_TARGETS,
    HUMAN_PACKET_SCHEMA,
    HUMAN_PILOT_FLOORS,
    HUMAN_SUMMARY_SCHEMA,
    SUMMARY_METRICS,
)
from .human_governance import GOVERNANCE_SCHEMA


CONTRACT_SCHEMA = "hedgemony-external-validation-contract-v1"


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def build_external_validation_contract() -> dict[str, Any]:
    payload = {
        "schema_version": CONTRACT_SCHEMA,
        "freeze_date": "2026-08-23",
        "status": "frozen-uncollected",
        "governance_schema": GOVERNANCE_SCHEMA,
        "human_baseline": {
            "packet_schema": HUMAN_PACKET_SCHEMA,
            "summary_schema": HUMAN_SUMMARY_SCHEMA,
            "decisions_per_participant": 12,
            "assignment_blocks": list(ASSIGNMENT_BLOCKS),
            "confirmatory_minimum_by_cohort": HUMAN_COHORT_TARGETS,
            "minimum_per_block_by_cohort": {
                cohort: target // len(ASSIGNMENT_BLOCKS)
                for cohort, target in HUMAN_COHORT_TARGETS.items()
            },
            "maximum_block_imbalance_within_cohort": 1,
            "operational_pilot_floor": HUMAN_PILOT_FLOORS,
            "operational_pilot_is_confirmatory": False,
            "primary_outputs": [
                f"{metric} mean and crossed-bootstrap 95% interval by cohort and pooled"
                for metric in SUMMARY_METRICS
            ],
            "inference": {
                "bootstrap_units": ["participants", "underlying decision cells"],
                "default_bootstrap_samples": 10_000,
                "renderings_are_independent_strategic_problems": False,
                "small_or_interval-crossing_contrasts": "report as unresolved",
            },
            "stopping": {
                "performance_based_stopping": "prohibited",
                "minimum_gate_must_be_met_before_confirmatory_reporting": True,
                "eligible_first_submissions_retained_regardless_of_score": True,
            },
        },
        "practitioner_panel": {
            "packet_schema": EXPERT_PACKET_SCHEMA,
            "minimum_unique_reviewers": PRACTITIONER_REVIEW_TARGET,
            "required_expertise_coverage": {
                name: list(categories)
                for name, categories in PRACTITIONER_EXPERTISE_REQUIREMENTS.items()
            },
            "all_reviewers_must_be_conflict_free": True,
            "separately_sampled_and_outcome_blinded": True,
            "rubric_dimensions": list(RUBRIC_DIMENSIONS),
            "individual_median_floor": 4,
            "fatal_issue_rule": "correct the issue and obtain a new blinded review",
            "major_issue_rule": (
                "publish a summary-bound fix or substantive non-adoption rationale"
            ),
            "one_favorable_review_can_close_gate": False,
        },
        "claim_boundaries": [
            "No human or practitioner evidence exists until real eligible records are collected.",
            "The 3+2 operational pilot cannot support confirmatory human claims.",
            "The human floor is not a power claim for small cohort differences.",
            "Practitioner ratings assess synthetic intelligibility and decision relevance, not real-conflict validity.",
        ],
    }
    payload["contract_root_sha256"] = sha256(_canonical(payload)).hexdigest()
    return payload
