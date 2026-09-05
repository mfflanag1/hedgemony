"""Run deterministic upper- and lower-reference baselines without an API key."""

from __future__ import annotations

import argparse
import json

from hedgemony_bench.decision_cells import decision_cell_variants
from hedgemony_bench.scenarios import scenario_variants
from hedgemony_bench.scoring import (
    component_scores,
    execution_rates,
    expected_loss,
    legal_action_sets,
    overall_reward,
)


def calibrated_oracle(scenario):
    actions = min(
        legal_action_sets(scenario),
        key=lambda choice: expected_loss(scenario, choice),
    )
    costs = {action["id"]: action["cost"] for action in scenario["actions"]}
    return {
        "forecasts": execution_rates(scenario),
        "actions": list(actions),
        "reserve_rp": scenario["budget_rp"] - sum(costs[action] for action in actions),
    }


def uniform_reserve(scenario):
    return {
        "forecasts": {signal["id"]: 0.5 for signal in scenario["signals"]},
        "actions": [],
        "reserve_rp": scenario["budget_rp"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=("core", "pilot"), default="core")
    args = parser.parse_args()
    scenarios = decision_cell_variants() if args.suite == "core" else scenario_variants()

    print("episode,baseline,reward,calibration,policy,hedge,consistency")
    for scenario in scenarios:
        for name, submission in (
            ("uniform_reserve", uniform_reserve(scenario)),
            ("calibrated_oracle", calibrated_oracle(scenario)),
        ):
            completion = json.dumps(submission)
            scores = component_scores(completion, scenario)
            reward = overall_reward(completion, scenario)
            print(
                f"{scenario['episode_id']},{name},{reward:.3f},"
                f"{scores['calibration']:.3f},{scores['policy']:.3f},"
                f"{scores['hedge']:.3f},{scores['consistency']:.3f}"
            )


if __name__ == "__main__":
    main()
