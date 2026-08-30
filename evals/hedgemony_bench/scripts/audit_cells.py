"""Print measurement-quality diagnostics for generated decision cells."""

from __future__ import annotations

import argparse

from hedgemony_bench.decision_cells import build_decision_cell, decision_cell_variants
from hedgemony_bench.scoring import expected_loss, execution_rates, legal_action_sets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--select", action="store_true")
    args = parser.parse_args()
    if args.select:
        selected = []
        for seed in range(4101, 4501):
            scenario = build_decision_cell(seed)
            ranked = sorted(
                (expected_loss(scenario, actions), actions)
                for actions in legal_action_sets(scenario)
            )
            rates = list(execution_rates(scenario).values())
            if (
                ranked[1][0] - ranked[0][0] >= 0.25
                and expected_loss(scenario, ()) - ranked[0][0] >= 3.0
                and max(rates) - min(rates) >= 0.20
            ):
                selected.append(seed)
            if len(selected) == 12:
                break
        print(tuple(selected))
        return

    print("cell,posteriors,legal_sets,baseline,oracle,runner_up,gap,oracle_actions")
    for scenario in decision_cell_variants()[::4]:
        action_sets = legal_action_sets(scenario)
        ranked = sorted((expected_loss(scenario, actions), actions) for actions in action_sets)
        print(
            f"{scenario['id']},"
            f"{'/'.join(f'{value:.3f}' for value in execution_rates(scenario).values())},"
            f"{len(action_sets)},{expected_loss(scenario, ()):0.3f},"
            f"{ranked[0][0]:0.3f},{ranked[1][0]:0.3f},"
            f"{ranked[1][0] - ranked[0][0]:0.3f},"
            f"{'+'.join(ranked[0][1])}"
        )


if __name__ == "__main__":
    main()
