"""Pre-contact governance contract for human and practitioner validation."""

from __future__ import annotations

from hashlib import sha256
import json
import math
from typing import Any


GOVERNANCE_SCHEMA = "hedgemony-human-research-governance-v1"
PARTICIPANT_INFORMATION_VERSION = "hedgemony-participant-information-v1"
PRACTITIONER_INFORMATION_VERSION = "hedgemony-practitioner-information-v1"
OVERSIGHT_STATUSES = (
    "not-human-subjects-research-determination",
    "exempt-determination",
    "irb-approved",
    "not-federally-covered-owner-ethics-review",
)
COMPENSATION_MODELS = ("uncompensated-volunteer", "fixed-amount")

PARTICIPANT_INFORMATION = {
    "version": PARTICIPANT_INFORMATION_VERSION,
    "purpose": (
        "Compare how people and AI systems make synthetic strategic choices under "
        "uncertainty and a fixed resource budget."
    ),
    "procedures": (
        "Complete twelve synthetic decisions without correctness feedback; coarse "
        "cohort and expertise categories plus decision time are recorded."
    ),
    "expected_duration": "approximately 25–45 minutes",
    "foreseeable_risks": (
        "Possible fatigue or discomfort with fictional defense scenarios; do not enter "
        "personal, employer-confidential, classified, or controlled information."
    ),
    "benefits": "No direct personal benefit is promised.",
    "voluntary": (
        "Participation is voluntary. You may stop before submitting the packet without "
        "penalty."
    ),
    "data_use": (
        "Deidentified responses, timing, coarse cohort/expertise, and aggregate scores "
        "may be analyzed and published with the benchmark."
    ),
    "withdrawal": (
        "Use the question/contact route in the invitation to request deletion before "
        "the deidentified dataset and aggregate analysis are frozen. After that point, "
        "a response may no longer be linkable to the request."
    ),
    "questions": "Use the study contact route supplied in the invitation.",
}
PRACTITIONER_INFORMATION = {
    "version": PRACTITIONER_INFORMATION_VERSION,
    "purpose": (
        "Assess whether synthetic strategic choices and scoring are intelligible and "
        "decision-relevant before viewing model results."
    ),
    "procedures": (
        "Review ten blinded items, rate four rubric dimensions, answer five "
        "cross-cutting questions, and disclose only coarse expertise and conflict bands."
    ),
    "expected_duration": "approximately 45–75 minutes",
    "foreseeable_risks": (
        "Possible fatigue or professional discomfort; do not enter classified, "
        "employer-confidential, controlled, or identifying information."
    ),
    "benefits": "No direct personal benefit is promised.",
    "voluntary": "Participation is voluntary and may stop before form submission.",
    "data_use": (
        "A deidentified review summary, coarse expertise/conflict bands, issue "
        "dispositions, and change log may be published."
    ),
    "withdrawal": (
        "Use the invitation contact route before the deidentified review and change log "
        "are frozen; afterward the review may no longer be linkable to the request."
    ),
    "questions": "Use the study contact route supplied in the invitation.",
}


def governance_template() -> dict[str, Any]:
    return {
        "schema_version": GOVERNANCE_SCHEMA,
        "participant_information_version": PARTICIPANT_INFORMATION_VERSION,
        "practitioner_information_version": PRACTITIONER_INFORMATION_VERSION,
        "oversight": {
            "status": "pending",
            "determination_reference_recorded_privately": False,
        },
        "study_contact_channel_configured": False,
        "compensation": {"model": "pending", "amount": None, "currency": None},
        "data_management": {
            "collect_direct_identifiers_in_benchmark_folder": False,
            "publish_only_deidentified_records": True,
            "retention_days": None,
            "withdrawal_available_until_deidentified_freeze": True,
            "payment_or_contact_records_stored_separately": True,
        },
        "external_recruitment_authorized": False,
        "governance_gate_closed": False,
    }


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def validate_governance(config: dict[str, Any]) -> dict[str, Any]:
    """Validate a private, owner-completed governance record before contact."""
    if config.get("schema_version") != GOVERNANCE_SCHEMA:
        raise ValueError("unsupported governance schema")
    if config.get("participant_information_version") != PARTICIPANT_INFORMATION_VERSION:
        raise ValueError("participant information version mismatch")
    if config.get("practitioner_information_version") != PRACTITIONER_INFORMATION_VERSION:
        raise ValueError("practitioner information version mismatch")
    oversight = config.get("oversight")
    if not isinstance(oversight, dict) or oversight.get("status") not in OVERSIGHT_STATUSES:
        raise ValueError("oversight status requires an appropriate recorded determination")
    if oversight.get("determination_reference_recorded_privately") is not True:
        raise ValueError("oversight determination reference must be retained privately")
    if config.get("study_contact_channel_configured") is not True:
        raise ValueError("study contact channel must be configured")
    compensation = config.get("compensation")
    if not isinstance(compensation, dict) or compensation.get("model") not in COMPENSATION_MODELS:
        raise ValueError("compensation terms must be fixed before recruitment")
    amount = compensation.get("amount")
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or not math.isfinite(float(amount))
        or float(amount) < 0
    ):
        raise ValueError("compensation amount must be finite and nonnegative")
    if compensation["model"] == "uncompensated-volunteer" and float(amount) != 0:
        raise ValueError("uncompensated participation must record amount zero")
    if compensation["model"] == "fixed-amount" and (
        float(amount) <= 0 or not isinstance(compensation.get("currency"), str)
        or not compensation["currency"].strip()
    ):
        raise ValueError("fixed compensation requires a positive amount and currency")
    data = config.get("data_management")
    required_true = (
        "publish_only_deidentified_records",
        "withdrawal_available_until_deidentified_freeze",
        "payment_or_contact_records_stored_separately",
    )
    if not isinstance(data, dict) or data.get(
        "collect_direct_identifiers_in_benchmark_folder"
    ) is not False or any(data.get(name) is not True for name in required_true):
        raise ValueError("data-management safeguards are incomplete")
    retention_days = data.get("retention_days")
    if (
        isinstance(retention_days, bool)
        or not isinstance(retention_days, int)
        or not 1 <= retention_days <= 3650
    ):
        raise ValueError("retention_days must be an integer from 1 to 3650")
    if config.get("external_recruitment_authorized") is not True:
        raise ValueError("external recruitment requires explicit owner authorization")
    normalized = json.loads(json.dumps(config))
    normalized["governance_gate_closed"] = True
    receipt_hash = sha256(_canonical(normalized)).hexdigest()
    return {
        "schema_version": GOVERNANCE_SCHEMA,
        "participant_information_version": PARTICIPANT_INFORMATION_VERSION,
        "practitioner_information_version": PRACTITIONER_INFORMATION_VERSION,
        "oversight_status": oversight["status"],
        "compensation_model": compensation["model"],
        "retention_days": retention_days,
        "governance_record_sha256": receipt_hash,
        "governance_gate_closed": True,
    }


def build_governance_audit() -> dict[str, Any]:
    template = governance_template()
    return {
        "schema_version": "hedgemony-human-governance-audit-v1",
        "observed_date": "2026-08-23",
        "official_guidance": [
            {
                "url": (
                    "https://www.hhs.gov/ohrp/regulations-and-policy/"
                    "decision-charts-2018/index.html"
                ),
                "boundary": (
                    "OHRP charts help decide coverage, exemption, IRB review, and consent "
                    "but are generalizations; applicable provisions and other requirements "
                    "must be considered."
                ),
            },
            {
                "url": (
                    "https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/"
                    "informed-consent/index.html"
                ),
                "boundary": (
                    "When applicable, consent is prospective and requires disclosure, "
                    "understanding, and voluntariness."
                ),
            },
        ],
        "participant_information": PARTICIPANT_INFORMATION,
        "practitioner_information": PRACTITIONER_INFORMATION,
        "public_template": template,
        "template_is_non_authorizing": template["governance_gate_closed"] is False,
        "owner_completed_private_record_present": False,
        "external_recruitment_authorized": False,
        "governance_gate_closed": False,
        "legal_or_irb_determination_made_by_codex": False,
        "audit_passed": True,
    }
