"""Deterministic, synthetic-only rehearsal of external-validation operations."""

from __future__ import annotations

from hashlib import sha256
import json
from typing import Any

from .expert_review import (
    CROSS_CUTTING_QUESTIONS,
    EXPERT_PACKET_SCHEMA,
    RUBRIC_DIMENSIONS,
    finalize_expert_review,
    make_expert_disposition_template,
    make_expert_review_packet,
    validate_expert_review,
)
from .hedgemony_bench import build_dataset
from .human_baseline import (
    HUMAN_CONFIRMATORY_ATTESTATIONS,
    HUMAN_PACKET_SCHEMA,
    make_human_packet,
    score_human_responses,
    summarize_human_results,
)
from .human_governance import governance_template, validate_governance
from .scoring import decode_answer, execution_rates, expected_loss, legal_action_sets


REHEARSAL_SCHEMA = "hedgemony-external-validation-rehearsal-v1"


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _oracle_completion(answer: Any) -> dict[str, Any]:
    scenario = decode_answer(answer)
    choices = legal_action_sets(scenario)
    actions = min(choices, key=lambda item: (expected_loss(scenario, item), item))
    costs = {item["id"]: int(item["cost"]) for item in scenario["actions"]}
    spent = sum(costs[action] for action in actions)
    return {
        "forecasts": execution_rates(scenario),
        "actions": list(actions),
        "reserve_rp": int(scenario["budget_rp"]) - spent,
    }


def _human_bundle(
    participant_code: str,
    cohort: str,
    expertise_category: str,
    *,
    eligible: bool,
    governance_record_sha256: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    packet, key = make_human_packet(participant_code)
    source = {str(row["info"]["episode_id"]): row for row in build_dataset()}
    episode_by_item = {
        str(item["item_id"]): str(item["episode_id"]) for item in key["items"]
    }
    attestations = {name: True for name in HUMAN_CONFIRMATORY_ATTESTATIONS}
    if not eligible:
        attestations["no_prior_rendering_or_answer_key_exposure"] = False
    responses = {
        "schema_version": packet["schema_version"],
        "protocol_version": packet["protocol_version"],
        "participant_id": packet["participant_id"],
        "participant_information_version": packet["participant_information_version"],
        "governance_record_sha256": governance_record_sha256,
        "cohort": cohort,
        "expertise_category": expertise_category,
        "confirmatory_attestations": attestations,
        "responses": [
            {
                "item_id": item["item_id"],
                "elapsed_seconds": float(index + 30),
                "completion": _oracle_completion(
                    source[episode_by_item[str(item["item_id"])]]["answer"]
                ),
            }
            for index, item in enumerate(packet["items"])
        ],
    }
    metadata, rows = score_human_responses(packet, key, responses)
    public_text = json.dumps(packet, sort_keys=True)
    blinding = {
        "participant_code_absent": participant_code not in public_text,
        "episode_ids_absent": all(
            str(item["episode_id"]) not in public_text for item in key["items"]
        ),
        "condition_labels_absent": all(
            label not in public_text
            for label in (
                "named-neutral",
                "named-salience_trap",
                "anonymized-neutral",
                "anonymized-salience_trap",
            )
        ),
    }
    return (
        metadata,
        rows,
        {
            "packet": packet,
            "key": key,
            "responses": responses,
            "metadata": metadata,
            "rows": rows,
            "blinding": blinding,
        },
    )


def _expert_rehearsal(
    governance_record_sha256: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    reviewer_code = "SYNTHETIC-REHEARSAL-REVIEWER"
    packet, key, form = make_expert_review_packet(
        reviewer_code, governance_record_sha256
    )
    form["expertise_category"] = "wargaming"
    form["experience_band"] = "6–10"
    form["conflict_category"] = "none"
    form["locked_before_results"] = True
    form["consent_to_participate_and_publish_deidentified_review"] = True
    form["cross_cutting"] = {
        name: f"Synthetic rehearsal response for {name}; not practitioner evidence."
        for name in CROSS_CUTTING_QUESTIONS
    }
    for rating in form["ratings"]:
        for dimension in RUBRIC_DIMENSIONS:
            rating[dimension] = 4
        rating["severity_if_below_3"] = None
        rating["comment"] = ""
    form["ratings"][0]["information_clarity"] = 2
    form["ratings"][0]["severity_if_below_3"] = "major"
    form["ratings"][0]["comment"] = (
        "Synthetic major issue used only to rehearse disposition handling."
    )
    summary = validate_expert_review(packet, key, form)
    disposition = make_expert_disposition_template(summary)
    disposition["change_log_ready_for_publication"] = True
    for entry in disposition["dispositions"]:
        entry["decision"] = "not_adopted_with_rationale"
        entry["rationale"] = (
            "Synthetic issue has no substantive repository target; this tests the "
            "summary-bound non-adoption path only."
        )
        entry["change_reference"] = ""
        entry["reviewer_followup_confirmed"] = False
    final = finalize_expert_review(summary, disposition)

    fatal_form = json.loads(json.dumps(form))
    fatal_form["ratings"][0]["severity_if_below_3"] = "fatal"
    fatal_form["ratings"][0]["comment"] = (
        "Synthetic fatal issue used to verify that author disposition cannot close the gate."
    )
    fatal_summary = validate_expert_review(packet, key, fatal_form)
    fatal_disposition = make_expert_disposition_template(fatal_summary)
    fatal_disposition["change_log_ready_for_publication"] = True
    fatal_final = finalize_expert_review(fatal_summary, fatal_disposition)

    public_text = json.dumps(packet, sort_keys=True)
    blinding = {
        "reviewer_code_absent": reviewer_code not in public_text,
        "episode_ids_absent": all(
            str(item["episode_id"]) not in public_text for item in key["items"]
        ),
        "model_result_terms_absent": all(
            token not in public_text
            for token in ("model_score", "completion", "paired_effect", "answer_key")
        ),
    }
    artifacts = {
        "packet": packet,
        "key": key,
        "form": form,
        "summary": summary,
        "disposition": disposition,
        "final": final,
        "fatal_summary": fatal_summary,
        "fatal_disposition": fatal_disposition,
        "fatal_final": fatal_final,
    }
    result = {
        "packet_schema": EXPERT_PACKET_SCHEMA,
        "items": len(packet["items"]),
        "blinding": blinding,
        "major_issue_branch": {
            "numeric_gate_passes": summary["numeric_gate_passes"],
            "major_items": len(summary["major_items_requiring_disposition"]),
            "summary_bound_disposition_accepted": final["external_review_gate_closed"],
        },
        "fatal_issue_branch": {
            "fatal_items": len(
                fatal_summary["fatal_items_requiring_new_blinded_review"]
            ),
            "author_disposition_cannot_close_gate": not fatal_final[
                "external_review_gate_closed"
            ],
        },
    }
    return result, artifacts


def build_external_validation_rehearsal() -> dict[str, Any]:
    """Exercise real collection gates using synthetic data that is never evidence."""
    governance = governance_template()
    governance["oversight"] = {
        "status": "not-federally-covered-owner-ethics-review",
        "determination_reference_recorded_privately": True,
    }
    governance["study_contact_channel_configured"] = True
    governance["compensation"] = {
        "model": "uncompensated-volunteer",
        "amount": 0,
        "currency": None,
    }
    governance["data_management"]["retention_days"] = 365
    governance["external_recruitment_authorized"] = True
    governance_receipt = validate_governance(governance)
    specifications = [
        ("SYNTH-G-01", "generalist", "general quantitative", True),
        ("SYNTH-G-02", "generalist", "general quantitative", True),
        ("SYNTH-G-03", "generalist", "general quantitative", True),
        ("SYNTH-E-01", "domain-expert", "defense analysis", True),
        ("SYNTH-E-02", "domain-expert", "wargaming", True),
        ("SYNTH-X-01", "generalist", "general quantitative", False),
    ]
    eligible: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    all_bundles: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    artifacts: list[dict[str, Any]] = []
    for code, cohort, expertise, is_eligible in specifications:
        metadata, rows, artifact = _human_bundle(
            code,
            cohort,
            expertise,
            eligible=is_eligible,
            governance_record_sha256=governance_receipt["governance_record_sha256"],
        )
        all_bundles.append((metadata, rows))
        artifacts.append(artifact)
        if is_eligible:
            eligible.append((metadata, rows))
    summary = summarize_human_results(eligible, bootstrap_samples=250, seed=20260823)
    ineligible_rejected = False
    try:
        summarize_human_results(all_bundles, bootstrap_samples=10, seed=20260823)
    except ValueError as error:
        ineligible_rejected = str(error) == (
            "ineligible participants cannot enter the confirmatory summary"
        )
    expert_result, expert_artifacts = _expert_rehearsal(
        governance_receipt["governance_record_sha256"]
    )
    all_artifacts = {"humans": artifacts, "expert": expert_artifacts}
    artifact_root = sha256(_canonical(all_artifacts)).hexdigest()
    all_human_blinding = all(
        all(value for value in artifact["blinding"].values()) for artifact in artifacts
    )
    all_expert_blinding = all(expert_result["blinding"].values())
    rehearsal_passed = all(
        (
            summary["confirmatory_gate"]["passes"],
            ineligible_rejected,
            all_human_blinding,
            all_expert_blinding,
            expert_result["major_issue_branch"]["summary_bound_disposition_accepted"],
            expert_result["fatal_issue_branch"]["author_disposition_cannot_close_gate"],
        )
    )
    return {
        "schema_version": REHEARSAL_SCHEMA,
        "rehearsal_date": "2026-08-23",
        "status": "synthetic-rehearsal-only",
        "synthetic_governance": {
            "governance_gate_rehearsed": governance_receipt["governance_gate_closed"],
            "real_owner_governance_gate_closed": False,
        },
        "human_pipeline": {
            "packet_schema": HUMAN_PACKET_SCHEMA,
            "synthetic_participants_created": len(specifications),
            "eligible_synthetic_participants": len(eligible),
            "eligible_cohort_counts": summary["confirmatory_gate"][
                "observed_participants_by_cohort"
            ],
            "twelve_items_per_participant": all(
                len(artifact["packet"]["items"]) == 12 for artifact in artifacts
            ),
            "blinding_checks_passed": all_human_blinding,
            "synthetic_target_gate_rehearsed": summary["confirmatory_gate"]["passes"],
            "ineligible_bundle_rejected_from_summary": ineligible_rejected,
        },
        "practitioner_pipeline": expert_result,
        "synthetic_artifact_root_sha256": artifact_root,
        "evidence_guardrails": {
            "human_baseline_evidence_collected": False,
            "practitioner_evidence_collected": False,
            "external_people_contacted": False,
            "participant_or_reviewer_identity_data_present": False,
            "synthetic_scores_publishable_as_baseline": False,
            "external_validation_gate_closed": False,
        },
        "rehearsal_passed": rehearsal_passed,
    }
