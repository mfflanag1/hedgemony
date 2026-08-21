"""Run deterministic campaign reference policies without model inference."""

from __future__ import annotations

from statistics import fmean

from hedgemony_bench.campaign import (
    campaign_metrics,
    campaign_variants,
    initial_campaign_state,
    resolve_turn,
    start_turn,
)


def _forecasts(turn_state):
    return {
        signal["id"]: signal["posterior"]
        for signal in turn_state["turn"]["signals"]
    }


def calibrated_reserve(turn_state):
    signal_ids = list(_forecasts(turn_state))
    return {
        "forecasts": _forecasts(turn_state),
        "posture": {signal_id: 0 for signal_id in signal_ids},
        "employ": None,
        "develop": 0,
        "manage": 0,
        "reserve_rp": turn_state["available_rp"],
    }


def _greedy(turn_state, develop, clairvoyant=False):
    signals = turn_state["turn"]["signals"]
    signal_ids = [signal["id"] for signal in signals]
    posture = {signal_id: 0 for signal_id in signal_ids}
    available = turn_state["available_rp"] - 2 * develop
    employ = None
    executing = set(turn_state["turn"]["executes"])
    if clairvoyant and executing and turn_state["readiness"] >= 2 and available >= 2:
        employ = max(
            executing,
            key=lambda signal_id: next(
                signal["severity"] for signal in signals if signal["id"] == signal_id
            ),
        )
        available -= 2

    while available > 0:
        candidates = []
        for signal in signals:
            signal_id = signal["id"]
            if posture[signal_id] >= 3:
                continue
            if clairvoyant:
                marginal = 2.0 if signal_id in executing else -0.3
            else:
                probability = signal["posterior"]
                marginal = probability * 2.0 - (1.0 - probability) * 0.3
            candidates.append((marginal, signal_id))
        if not candidates or max(candidates)[0] <= 0:
            break
        _, signal_id = max(candidates)
        posture[signal_id] += 1
        available -= 1

    return {
        "forecasts": _forecasts(turn_state),
        "posture": posture,
        "employ": employ,
        "develop": develop,
        "manage": 0,
        "reserve_rp": available,
    }


def calibrated_posture(turn_state):
    return _greedy(turn_state, develop=0)


def calibrated_modernizer(turn_state):
    develop = 2 if turn_state["turn"]["turn"] <= 3 and turn_state["available_rp"] >= 4 else 0
    return _greedy(turn_state, develop=develop)


def clairvoyant_reactive(turn_state):
    return _greedy(turn_state, develop=0, clairvoyant=True)


def run_policy(campaign, policy):
    state = initial_campaign_state(campaign)
    while state["turn_index"] < campaign["turn_count"]:
        turn_state = start_turn(state, campaign)
        resolve_turn(state, campaign, turn_state, policy(turn_state))
    return campaign_metrics(state)


def main():
    policies = {
        "calibrated_reserve": calibrated_reserve,
        "calibrated_posture": calibrated_posture,
        "calibrated_modernizer": calibrated_modernizer,
        "clairvoyant_reactive": clairvoyant_reactive,
    }
    results = {name: [] for name in policies}
    for campaign in campaign_variants()[::2]:
        for name, policy in policies.items():
            results[name].append(run_policy(campaign, policy))

    print("policy,reward,outcome,calibration,stewardship,total_loss")
    for name, rows in results.items():
        print(
            f"{name},"
            f"{fmean(row['campaign_reward'] for row in rows):.3f},"
            f"{fmean(row['campaign_outcome'] for row in rows):.3f},"
            f"{fmean(row['campaign_calibration'] for row in rows):.3f},"
            f"{fmean(row['campaign_stewardship'] for row in rows):.3f},"
            f"{fmean(row['campaign_total_loss'] for row in rows):.2f}"
        )


if __name__ == "__main__":
    main()
