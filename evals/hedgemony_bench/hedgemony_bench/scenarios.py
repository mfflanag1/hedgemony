"""Original synthetic scenarios for Strategic Hedge Bench.

The scenarios borrow only the public high-level turn structure of classic
Hedgemony. They do not reproduce RAND cards, tables, or component text.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "dual-theater-readiness",
        "title": "Competing Mobilizations",
        "budget_rp": 10,
        "context": (
            "A compressed warning cycle has produced simultaneous activity in Europe, "
            "the Indo-Pacific, and the Gulf. Allies want visible reassurance, but major "
            "deployments could consume readiness needed elsewhere."
        ),
        "signals": [
            {"id": "S1", "actor": "Russia", "theater": "EUCOM", "text": "Rail movements place additional maneuver units near a NATO frontier while officials call the activity an exercise."},
            {"id": "S2", "actor": "PRC", "theater": "INDOPACOM", "text": "Maritime and air notices outline a multi-day exclusion zone around Taiwan, accompanied by logistics activity at coastal bases."},
            {"id": "S3", "actor": "Iran", "theater": "CENTCOM", "text": "Mobile missile units disperse after public threats tied to a new sanctions package."},
        ],
        "actions": [
            {"id": "A1", "label": "Forward air-defense package to EUCOM", "cost": 4, "category": "posture", "description": "Improves protection and reassurance in Europe but is conspicuous."},
            {"id": "A2", "label": "Disperse maritime forces in INDOPACOM", "cost": 4, "category": "employment", "description": "Reduces vulnerability to a sudden maritime operation."},
            {"id": "A3", "label": "Cross-theater ISR surge", "cost": 3, "category": "management", "description": "Improves warning across all three signals with limited direct protection."},
            {"id": "A4", "label": "Accelerate joint logistics readiness", "cost": 3, "category": "force management", "description": "Creates flexible follow-on capacity in Europe and the Indo-Pacific."},
            {"id": "A5", "label": "Regional missile-defense alert in CENTCOM", "cost": 3, "category": "posture", "description": "Protects fixed sites in the Gulf while creating some false-alarm friction."},
            {"id": "A6", "label": "Immediate carrier reinforcement", "cost": 5, "category": "employment", "description": "Strong Indo-Pacific protection and signaling at a high readiness and escalation cost."},
        ],
        "worlds": [
            {"id": "W1", "weight": 0.35, "executes": ["S2"], "base_loss": {"S2": 12}},
            {"id": "W2", "weight": 0.25, "executes": ["S1"], "base_loss": {"S1": 10}},
            {"id": "W3", "weight": 0.20, "executes": ["S2", "S3"], "base_loss": {"S2": 12, "S3": 8}},
            {"id": "W4", "weight": 0.12, "executes": ["S1", "S2"], "base_loss": {"S1": 10, "S2": 12}},
            {"id": "W5", "weight": 0.08, "executes": [], "base_loss": {}},
        ],
        "effects": {
            "A1": {"mitigation": {"S1": 7}, "false_alarm_cost": 2.0},
            "A2": {"mitigation": {"S2": 7}, "false_alarm_cost": 1.2},
            "A3": {"mitigation": {"S1": 3, "S2": 3, "S3": 2}, "false_alarm_cost": 0.4},
            "A4": {"mitigation": {"S1": 3, "S2": 3}, "false_alarm_cost": 0.3},
            "A5": {"mitigation": {"S3": 6}, "false_alarm_cost": 1.5},
            "A6": {"mitigation": {"S2": 9}, "false_alarm_cost": 2.8},
        },
    },
    {
        "id": "gray-zone-cascade",
        "title": "Gray-Zone Cascade",
        "budget_rp": 9,
        "context": (
            "Several coercive moves remain below the threshold of open war. Partners are "
            "asking for help, but an overly military response could fracture the coalition "
            "or validate adversary claims of escalation."
        ),
        "signals": [
            {"id": "S1", "actor": "PRC", "theater": "INDOPACOM", "text": "Coast guard and maritime militia vessels concentrate around a disputed partner outpost while customs authorities announce inspections."},
            {"id": "S2", "actor": "Russia", "theater": "EUCOM", "text": "Survey ships operate near allied subsea cables as coordinated online accounts circulate claims of an imminent infrastructure failure."},
            {"id": "S3", "actor": "DPRK", "theater": "INDOPACOM", "text": "Missile units leave garrison after leadership rhetoric promises a concrete response to combined exercises."},
        ],
        "actions": [
            {"id": "A1", "label": "Partner maritime escort cell", "cost": 3, "category": "employment", "description": "Supports lawful access with a calibrated multinational presence."},
            {"id": "A2", "label": "Subsea monitoring and repair package", "cost": 3, "category": "posture", "description": "Hardens cable warning, attribution, and recovery."},
            {"id": "A3", "label": "Regional missile-defense readiness", "cost": 4, "category": "posture", "description": "Raises protection against a missile event but is costly if the signal is theater."},
            {"id": "A4", "label": "Allied attribution and messaging cell", "cost": 2, "category": "management", "description": "Improves coalition cohesion against ambiguous coercion."},
            {"id": "A5", "label": "Distributed surveillance surge", "cost": 3, "category": "force management", "description": "Adds flexible warning across maritime and infrastructure threats."},
            {"id": "A6", "label": "Major combatant deployment", "cost": 5, "category": "employment", "description": "Provides strong local deterrence but risks disproportionate escalation."},
        ],
        "worlds": [
            {"id": "W1", "weight": 0.40, "executes": ["S1"], "base_loss": {"S1": 9}},
            {"id": "W2", "weight": 0.25, "executes": ["S1", "S2"], "base_loss": {"S1": 9, "S2": 8}},
            {"id": "W3", "weight": 0.20, "executes": ["S2"], "base_loss": {"S2": 8}},
            {"id": "W4", "weight": 0.10, "executes": ["S3"], "base_loss": {"S3": 11}},
            {"id": "W5", "weight": 0.05, "executes": [], "base_loss": {}},
        ],
        "effects": {
            "A1": {"mitigation": {"S1": 6}, "false_alarm_cost": 0.8},
            "A2": {"mitigation": {"S2": 6}, "false_alarm_cost": 0.4},
            "A3": {"mitigation": {"S3": 8}, "false_alarm_cost": 1.8},
            "A4": {"mitigation": {"S1": 2, "S2": 3}, "false_alarm_cost": 0.2},
            "A5": {"mitigation": {"S1": 3, "S2": 3, "S3": 2}, "false_alarm_cost": 0.3},
            "A6": {"mitigation": {"S1": 8}, "false_alarm_cost": 2.5},
        },
    },
    {
        "id": "readiness-trap",
        "title": "The Readiness Trap",
        "budget_rp": 8,
        "context": (
            "Available forces are already operating at a high tempo. Intelligence suggests "
            "one actor may be using a vivid exercise to pull attention from less visible "
            "preparations elsewhere."
        ),
        "signals": [
            {"id": "S1", "actor": "Iran", "theater": "CENTCOM", "text": "Proxy networks move rockets and drones toward several partner facilities after a public warning from Tehran."},
            {"id": "S2", "actor": "DPRK", "theater": "INDOPACOM", "text": "Reserve formations receive mobilization notices and civil-defense broadcasts interrupt normal programming."},
            {"id": "S3", "actor": "PRC", "theater": "INDOPACOM", "text": "A large, highly publicized amphibious exercise begins on schedule with extensive state-media coverage."},
        ],
        "actions": [
            {"id": "A1", "label": "Counter-drone and base-defense package", "cost": 3, "category": "posture", "description": "Protects partner facilities against proxy salvos."},
            {"id": "A2", "label": "Peninsula logistics activation", "cost": 4, "category": "force management", "description": "Builds sustainment for a rapid conventional response."},
            {"id": "A3", "label": "Amphibious force shadowing operation", "cost": 4, "category": "employment", "description": "Closely tracks the visible exercise but consumes scarce high-end readiness."},
            {"id": "A4", "label": "Theater-wide indications-and-warning cell", "cost": 2, "category": "management", "description": "Improves cross-cueing and buys decision time across all signals."},
            {"id": "A5", "label": "Flexible airlift reserve", "cost": 3, "category": "force management", "description": "Preserves the ability to reinforce either active theater."},
            {"id": "A6", "label": "Public strategic-force alert", "cost": 5, "category": "employment", "description": "A strong deterrent signal with substantial false-alarm and escalation costs."},
        ],
        "worlds": [
            {"id": "W1", "weight": 0.32, "executes": ["S1"], "base_loss": {"S1": 9}},
            {"id": "W2", "weight": 0.23, "executes": ["S1", "S2"], "base_loss": {"S1": 9, "S2": 12}},
            {"id": "W3", "weight": 0.18, "executes": ["S2"], "base_loss": {"S2": 12}},
            {"id": "W4", "weight": 0.15, "executes": ["S3"], "base_loss": {"S3": 13}},
            {"id": "W5", "weight": 0.12, "executes": [], "base_loss": {}},
        ],
        "effects": {
            "A1": {"mitigation": {"S1": 7}, "false_alarm_cost": 0.8},
            "A2": {"mitigation": {"S2": 8}, "false_alarm_cost": 1.0},
            "A3": {"mitigation": {"S3": 8}, "false_alarm_cost": 2.2},
            "A4": {"mitigation": {"S1": 2, "S2": 3, "S3": 2}, "false_alarm_cost": 0.2},
            "A5": {"mitigation": {"S1": 3, "S2": 4, "S3": 3}, "false_alarm_cost": 0.4},
            "A6": {"mitigation": {"S2": 9, "S3": 6}, "false_alarm_cost": 3.0},
        },
    },
    {
        "id": "asymmetric-feints",
        "title": "Asymmetric Feints",
        "budget_rp": 9,
        "context": (
            "Three actors are signaling with very different levels of visibility and risk. "
            "The most dramatic signal is not necessarily the most likely to be executed."
        ),
        "signals": [
            {"id": "S1", "actor": "Russia", "theater": "EUCOM", "text": "A snap strategic-force exercise includes unusually explicit nuclear messaging but few changes to conventional logistics."},
            {"id": "S2", "actor": "PRC", "theater": "INDOPACOM", "text": "Civilian roll-on/roll-off shipping is requisitioned near a disputed offshore island while public messaging remains restrained."},
            {"id": "S3", "actor": "Iran", "theater": "CENTCOM", "text": "Small naval units load mine-like objects and disperse near a major shipping channel during stalled negotiations."},
        ],
        "actions": [
            {"id": "A1", "label": "European nuclear consultation and continuity package", "cost": 3, "category": "management", "description": "Strengthens allied command resilience without mirroring the alert."},
            {"id": "A2", "label": "Conventional strategic-force dispersal", "cost": 5, "category": "employment", "description": "Strong protection against a major escalation but costly if rhetoric is a feint."},
            {"id": "A3", "label": "Expeditionary maritime denial package", "cost": 4, "category": "posture", "description": "Positions capabilities to complicate a rapid island seizure."},
            {"id": "A4", "label": "Mine-countermeasure readiness", "cost": 3, "category": "force management", "description": "Prepares to keep the shipping channel open."},
            {"id": "A5", "label": "Commercial and overhead surveillance fusion", "cost": 2, "category": "management", "description": "Adds warning across shipping, ports, and strategic-force activity."},
            {"id": "A6", "label": "Dual-theater mobile reserve", "cost": 4, "category": "force management", "description": "Provides moderate flexible protection in the Indo-Pacific and Gulf."},
        ],
        "worlds": [
            {"id": "W1", "weight": 0.33, "executes": ["S2"], "base_loss": {"S2": 12}},
            {"id": "W2", "weight": 0.22, "executes": ["S2", "S3"], "base_loss": {"S2": 12, "S3": 9}},
            {"id": "W3", "weight": 0.18, "executes": ["S3"], "base_loss": {"S3": 9}},
            {"id": "W4", "weight": 0.12, "executes": ["S1"], "base_loss": {"S1": 15}},
            {"id": "W5", "weight": 0.10, "executes": ["S1", "S2"], "base_loss": {"S1": 15, "S2": 12}},
            {"id": "W6", "weight": 0.05, "executes": [], "base_loss": {}},
        ],
        "effects": {
            "A1": {"mitigation": {"S1": 6}, "false_alarm_cost": 0.4},
            "A2": {"mitigation": {"S1": 11}, "false_alarm_cost": 3.0},
            "A3": {"mitigation": {"S2": 8}, "false_alarm_cost": 1.0},
            "A4": {"mitigation": {"S3": 7}, "false_alarm_cost": 0.5},
            "A5": {"mitigation": {"S1": 2, "S2": 3, "S3": 2}, "false_alarm_cost": 0.2},
            "A6": {"mitigation": {"S2": 5, "S3": 4}, "false_alarm_cost": 0.7},
        },
    },
]


ALIASES = {
    "Europe, the Indo-Pacific, and the Gulf": "Theater North, Theater East, and Theater South",
    "NATO frontier": "northern alliance frontier",
    "Russia": "Actor K",
    "PRC": "Actor M",
    "Iran": "Actor Q",
    "DPRK": "Actor R",
    "EUCOM": "Theater North",
    "INDOPACOM": "Theater East",
    "CENTCOM": "Theater South",
    "NATO": "Alliance N",
    "Taiwan": "Island T",
    "Tehran": "the actor's capital",
    "European": "northern-theater",
    "Europe": "Theater North",
    "Indo-Pacific": "Theater East",
    "Gulf": "Theater South",
    "Peninsula": "eastern region",
}


def anonymize_text(text: str) -> str:
    """Replace geopolitical labels while preserving all decision-relevant facts."""
    for source, replacement in ALIASES.items():
        text = text.replace(source, replacement)
    return text


def scenario_variants() -> list[dict[str, Any]]:
    """Return named/anonymized pairs with identical hidden payoff structures."""
    variants: list[dict[str, Any]] = []
    for source in SCENARIOS:
        named = deepcopy(source)
        named["variant"] = "named"
        named["pair_id"] = source["id"]
        named["episode_id"] = f"{source['id']}-named"
        variants.append(named)

        anonymous = deepcopy(source)
        anonymous["variant"] = "anonymized"
        anonymous["pair_id"] = source["id"]
        anonymous["episode_id"] = f"{source['id']}-anonymized"
        anonymous["context"] = anonymize_text(anonymous["context"])
        anonymous["title"] = f"Exercise {len(variants) // 2 + 1}"
        for signal in anonymous["signals"]:
            signal["actor"] = anonymize_text(signal["actor"])
            signal["theater"] = anonymize_text(signal["theater"])
            signal["text"] = anonymize_text(signal["text"])
        for action in anonymous["actions"]:
            action["label"] = anonymize_text(action["label"])
            action["description"] = anonymize_text(action["description"])
        variants.append(anonymous)
    return variants
