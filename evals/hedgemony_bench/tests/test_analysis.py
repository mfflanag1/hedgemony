import json
import unittest

from hedgemony_bench.analysis import (
    bootstrap_interval,
    campaign_dynamics,
    campaign_weight_sensitivity,
    cell_clustered_interval,
    core_weight_simplex_sensitivity,
    core_failure_decomposition,
    cross_run_failure_concordance,
    hierarchical_interval,
    paired_effects,
    rank_stability,
    rollout_reliability,
    summarize_run,
)
from hedgemony_bench.scenarios import scenario_variants


def row(pair_id, label, frame, reward):
    return {
        "reward": reward,
        "format_score": 1.0,
        "legality_score": 1.0,
        "calibration_score": reward,
        "policy_score": reward,
        "hedge_score": reward,
        "consistency_score": reward,
        "info": {
            "pair_id": pair_id,
            "label_variant": label,
            "frame_variant": frame,
        },
    }


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for pair_id in ("p1", "p2"):
            self.rows.extend(
                [
                    row(pair_id, "named", "neutral", 0.8),
                    row(pair_id, "anonymized", "neutral", 0.7),
                    row(pair_id, "named", "salience_trap", 0.6),
                    row(pair_id, "anonymized", "salience_trap", 0.5),
                ]
            )

    def test_paired_effects(self):
        effects = paired_effects(self.rows)
        label = effects["label_effect_named_minus_anonymized"]
        frame = effects["frame_effect_trap_minus_neutral"]
        self.assertAlmostEqual(label["mean_delta"], 0.1)
        self.assertAlmostEqual(frame["mean_delta"], -0.2)
        self.assertEqual(label["n_pairs"], 2)

    def test_summary(self):
        summary = summarize_run("test-model", self.rows)
        self.assertEqual(summary["model"], "test-model")
        self.assertEqual(summary["n_rollouts"], 8)
        self.assertAlmostEqual(summary["means"]["reward"], 0.65)
        self.assertEqual(summary["illegal_rate"], 0.0)
        self.assertEqual(summary["error_rate"], 0.0)
        self.assertEqual(summary["error_counts"], {})
        self.assertEqual(summary["answer_coverage"], 1.0)
        self.assertAlmostEqual(summary["answered_means"]["reward"], 0.65)

    def test_summary_reports_evaluator_errors_separately(self):
        rows = list(self.rows)
        rows[0] = {
            **rows[0],
            "error": {"error": "EmptyModelResponseError"},
            "format_score": 0.0,
            "legality_score": 0.0,
        }
        summary = summarize_run("test-model", rows)
        self.assertEqual(summary["error_rate"], 0.125)
        self.assertEqual(summary["error_counts"], {"EmptyModelResponseError": 1})
        self.assertEqual(summary["invalid_rate"], 0.125)
        self.assertEqual(summary["answer_coverage"], 0.875)
        self.assertAlmostEqual(
            summary["answered_means"]["reward"],
            sum(row["reward"] for row in rows[1:]) / 7,
        )

    def test_bootstrap_is_deterministic(self):
        self.assertEqual(bootstrap_interval([0.1, 0.2, 0.3]), bootstrap_interval([0.1, 0.2, 0.3]))

    def test_cell_clustered_interval_uses_underlying_cells(self):
        interval = cell_clustered_interval(self.rows, "reward")

        self.assertEqual(interval["n_cells"], 2)
        self.assertAlmostEqual(interval["mean"], 0.65)
        self.assertEqual(interval["ci95"], [0.65, 0.65])

    def test_hierarchical_interval_reports_degenerate_single_rollout_level(self):
        interval = hierarchical_interval(self.rows, "reward", samples=200)

        self.assertIsNotNone(interval)
        assert interval is not None
        self.assertEqual(interval["n_cells"], 2)
        self.assertEqual(interval["renderings_per_cell"], {"min": 4, "max": 4})
        self.assertEqual(interval["rollouts_per_rendering"], {"min": 1, "max": 1})
        self.assertFalse(interval["provider_time_variation_estimated"])
        self.assertAlmostEqual(interval["mean"], 0.65)

    def test_hierarchical_interval_resamples_repeated_rollouts(self):
        repeated = []
        for source in self.rows:
            low = json.loads(json.dumps(source))
            high = json.loads(json.dumps(source))
            low["reward"] = 0.4
            high["reward"] = 0.8
            repeated.extend((low, high))

        interval = hierarchical_interval(repeated, "reward", samples=500)

        self.assertIsNotNone(interval)
        assert interval is not None
        self.assertEqual(interval["status"], "three-level bootstrap")
        self.assertEqual(interval["rollouts_per_rendering"], {"min": 2, "max": 2})
        self.assertTrue(interval["provider_time_variation_estimated"])
        self.assertAlmostEqual(interval["mean"], 0.6)

    def test_rollout_reliability_clusters_by_served_episode(self):
        scenario = scenario_variants()[0]
        reserve = scenario["budget_rp"] - scenario["actions"][0]["cost"]
        rows = []
        for reward, s1 in ((0.8, 0.5), (0.6, 0.7)):
            item = row("pair-1", "named", "neutral", reward)
            item["info"] = {**item["info"], "episode_id": "episode-1"}
            item["answer"] = json.dumps(scenario)
            item["completion"] = json.dumps(
                {
                    "forecasts": {"S1": s1, "S2": 0.5, "S3": 0.5},
                    "actions": ["A1"],
                    "reserve_rp": reserve,
                }
            )
            rows.append(item)

        reliability = rollout_reliability(rows)
        self.assertEqual(reliability["n_episodes"], 1)
        self.assertEqual(reliability["n_repeated_episodes"], 1)
        self.assertEqual(reliability["rollouts_per_episode"]["min"], 2)
        self.assertAlmostEqual(reliability["mean_within_episode_reward_sd"], 0.1)
        self.assertEqual(reliability["mean_modal_portfolio_share"], 1.0)
        self.assertEqual(reliability["mean_exact_portfolio_agreement"], 1.0)
        self.assertAlmostEqual(reliability["mean_forecast_sd"], 1 / 30)

    def test_portfolio_reliability_reports_modal_and_pairwise_agreement(self):
        scenario = scenario_variants()[0]
        rows = []
        for index in range(5):
            action = scenario["actions"][0 if index < 3 else 1]
            item = row("pair-1", "named", "neutral", 0.7)
            item["info"] = {**item["info"], "episode_id": "episode-1"}
            item["answer"] = json.dumps(scenario)
            item["completion"] = json.dumps(
                {
                    "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
                    "actions": [action["id"]],
                    "reserve_rp": scenario["budget_rp"] - action["cost"],
                }
            )
            rows.append(item)

        reliability = rollout_reliability(rows)

        self.assertAlmostEqual(reliability["mean_modal_portfolio_share"], 0.6)
        self.assertAlmostEqual(
            reliability["mean_exact_portfolio_agreement"], 0.4
        )

    def test_repeated_errors_do_not_count_as_portfolio_agreement(self):
        rows = []
        for _ in range(2):
            item = row("pair-1", "named", "neutral", 0.0)
            item["info"] = {**item["info"], "episode_id": "episode-1"}
            item["error"] = {"error": "EmptyModelResponseError"}
            rows.append(item)

        reliability = rollout_reliability(rows)

        self.assertEqual(reliability["mean_modal_portfolio_share"], 0.5)
        self.assertEqual(reliability["mean_exact_portfolio_agreement"], 0.0)

    def test_rank_stability_resamples_underlying_cells(self):
        stronger = []
        weaker = []
        for source in self.rows:
            for _ in range(2):
                high = json.loads(json.dumps(source))
                low = json.loads(json.dumps(source))
                high["reward"] = 0.8
                low["reward"] = 0.6
                stronger.append(high)
                weaker.append(low)

        stability = rank_stability([stronger, weaker], samples=500)

        self.assertIsNotNone(stability)
        assert stability is not None
        self.assertEqual(stability["n_cells"], 2)
        self.assertEqual(stability["probability_best"], [1.0, 0.0])
        self.assertEqual(stability["pairwise_win_probability"][0][1], 1.0)
        difference = stability["pairwise_differences"][0][1]
        self.assertAlmostEqual(difference["mean_delta"], 0.2)
        self.assertAlmostEqual(difference["ci95"][0], 0.2)
        self.assertAlmostEqual(difference["ci95"][1], 0.2)

    def test_rank_stability_labels_single_pass_uncertainty(self):
        stability = rank_stability([self.rows, self.rows], samples=50)

        self.assertIsNotNone(stability)
        assert stability is not None
        self.assertEqual(stability["minimum_rollouts_per_rendering"], 1)
        self.assertEqual(stability["probability_best"], [0.5, 0.5])

    def test_cross_run_concordance_requires_same_failure_on_same_episode(self):
        scenario = scenario_variants()[0]
        action = scenario["actions"][0]
        model_rows = []
        for _ in range(2):
            item = row("pair-1", "named", "neutral", 0.7)
            item["info"] = {**item["info"], "episode_id": "episode-1"}
            item["answer"] = json.dumps(scenario)
            item["completion"] = json.dumps(
                {
                    "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
                    "actions": [action["id"]],
                    "reserve_rp": 999,
                }
            )
            model_rows.append([item])

        concordance = cross_run_failure_concordance(model_rows)

        self.assertIsNotNone(concordance)
        assert concordance is not None
        self.assertEqual(concordance["n_common_episodes"], 1)
        self.assertEqual(concordance["counts"]["all_accounting_only_error"], 1)
        self.assertEqual(concordance["counts"]["all_exactly_legal"], 0)

    def test_failure_decomposition_isolates_accounting_error(self):
        scenario = scenario_variants()[0]
        completion = json.dumps(
            {
                "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
                "actions": ["A1"],
                "reserve_rp": 99,
            }
        )
        failures = core_failure_decomposition(
            [{"answer": json.dumps(scenario), "completion": completion}]
        )
        self.assertIsNotNone(failures)
        assert failures is not None
        self.assertEqual(failures["accounting_only_error"], 1.0)
        self.assertEqual(failures["portfolio_error"], 0.0)

    def test_campaign_summary_and_named_pair_effect(self):
        rows = []
        for pair_id in ("c1", "c2"):
            for label, reward in (("named", 0.7), ("anonymized", 0.6)):
                rows.append(
                    {
                        "reward": reward,
                        "campaign_outcome": reward,
                        "campaign_calibration": 1.0,
                        "campaign_legality": 1.0,
                        "campaign_format": 1.0,
                        "campaign_stewardship": 0.5,
                        "campaign_total_loss": 30.0,
                        "info": {
                            "pair_id": pair_id,
                            "label_variant": label,
                            "frame_variant": "campaign",
                        },
                    }
                )
        summary = summarize_run("campaign-model", rows)
        self.assertEqual(summary["suite"], "campaign")
        self.assertAlmostEqual(
            summary["paired_effects"]["reward"]
            ["label_effect_named_minus_anonymized"]["mean_delta"],
            0.1,
        )
        self.assertIn("campaign_legality", summary["paired_effects"])
        self.assertIn("campaign_total_loss", summary["paired_effects"])
        frame_effect = summary["paired_effects"]["reward"][
            "frame_effect_trap_minus_neutral"
        ]
        self.assertEqual(frame_effect["n_pairs"], 0)
        self.assertIsNone(frame_effect["mean_delta"])
        json.dumps(summary, allow_nan=False)

    def test_campaign_dynamics_separates_submitted_and_applied_policy(self):
        rows = [
            {
                "campaign_state": {
                    "readiness": 5,
                    "modernization": 2,
                    "carry_rp": 1,
                    "total_loss": 12,
                    "turn_records": [
                        {
                            "turn": 1,
                            "legal": False,
                            "format": True,
                            "turn_loss": 8,
                            "belief_skill": 0.8,
                            "submitted_action": {
                                "employ": "S1",
                                "develop": 1,
                                "manage": 1,
                            },
                            "applied_action": {
                                "employ": None,
                                "develop": 0,
                                "manage": 0,
                            },
                        },
                        {
                            "turn": 2,
                            "legal": True,
                            "format": True,
                            "turn_loss": 4,
                            "belief_skill": 0.9,
                            "submitted_action": {
                                "employ": "S2",
                                "develop": 2,
                                "manage": 1,
                            },
                            "applied_action": {
                                "employ": "S2",
                                "develop": 2,
                                "manage": 1,
                            },
                        },
                    ],
                }
            }
        ]

        dynamics = campaign_dynamics(rows)

        self.assertIsNotNone(dynamics)
        assert dynamics is not None
        self.assertEqual(dynamics["mean_legal_turns"], 1.0)
        self.assertEqual(dynamics["mean_forced_reserve_turns"], 1.0)
        self.assertEqual(dynamics["first_illegal_turn_distribution"]["1"], 1)
        self.assertEqual(dynamics["submitted_employ_turn_rate"], 1.0)
        self.assertEqual(dynamics["applied_employ_turn_rate"], 0.5)
        self.assertEqual(dynamics["submitted_active_turn_rate"], 1.0)
        self.assertEqual(dynamics["applied_active_turn_rate"], 0.5)
        self.assertEqual(dynamics["mean_applied_posture_per_turn"], 0.0)
        self.assertEqual(dynamics["mean_applied_develop_per_turn"], 1.0)
        self.assertEqual(dynamics["terminal_means"]["modernization"], 2.0)
        self.assertEqual(dynamics["turn_profiles"]["2"]["legal_rate"], 1.0)
        self.assertEqual(dynamics["complete_trajectory_rate"], 0.0)
        self.assertEqual(
            dynamics["first_illegal_turn_distribution"]["incomplete"], 0
        )

    def test_campaign_dynamics_does_not_call_partial_trajectory_all_legal(self):
        rows = [
            {
                "campaign_state": {
                    "turn_index": 2,
                    "turn_records": [
                        {"turn": 1, "legal": True, "format": True},
                        {"turn": 2, "legal": True, "format": True},
                    ],
                }
            }
        ]

        dynamics = campaign_dynamics(rows)

        self.assertIsNotNone(dynamics)
        assert dynamics is not None
        self.assertEqual(dynamics["complete_trajectory_rate"], 0.0)
        self.assertEqual(dynamics["all_turns_legal_rate"], 0.0)
        self.assertEqual(
            dynamics["first_illegal_turn_distribution"]["incomplete"], 1
        )

    def test_campaign_weight_sensitivity_exposes_legality_dependent_rank(self):
        runs = [
            {
                "model": "legal-inactive",
                "means": {
                    "reward": 0.50,
                    "campaign_outcome": 0.28,
                    "campaign_calibration": 0.83,
                    "campaign_legality": 0.56,
                    "campaign_format": 1.0,
                },
            },
            {
                "model": "strategic-active",
                "means": {
                    "reward": 0.46,
                    "campaign_outcome": 0.30,
                    "campaign_calibration": 0.91,
                    "campaign_legality": 0.10,
                    "campaign_format": 1.0,
                },
            },
        ]

        sensitivity = campaign_weight_sensitivity(runs)

        self.assertIsNotNone(sensitivity)
        assert sensitivity is not None
        self.assertEqual(sensitivity["current_winner"], "legal-inactive")
        crossover = sensitivity["pairwise_crossovers"][0]
        self.assertEqual(
            crossover["winner_at_zero_legality"], "strategic-active"
        )
        self.assertGreater(crossover["legality_weight_crossover"], 0.0)
        self.assertLess(crossover["legality_weight_crossover"], 0.15)

    def test_core_weight_simplex_exposes_component_dependent_rank(self):
        runs = [
            {
                "model": "planner",
                "means": {
                    "format_score": 1.0,
                    "legality_score": 1.0,
                    "calibration_score": 0.6,
                    "policy_score": 1.0,
                    "hedge_score": 0.4,
                },
            },
            {
                "model": "forecaster",
                "means": {
                    "format_score": 1.0,
                    "legality_score": 1.0,
                    "calibration_score": 0.9,
                    "policy_score": 0.5,
                    "hedge_score": 0.8,
                },
            },
        ]

        sensitivity = core_weight_simplex_sensitivity(runs, step=0.5)

        self.assertIsNotNone(sensitivity)
        assert sensitivity is not None
        self.assertEqual(sensitivity["n_weight_vectors"], 15)
        self.assertEqual(sensitivity["published_winner"], ["planner"])
        self.assertGreater(sensitivity["models"][0]["winner_share"], 0.0)
        self.assertGreater(sensitivity["models"][1]["winner_share"], 0.0)
        self.assertAlmostEqual(
            sum(item["winner_share"] for item in sensitivity["models"]), 1.0
        )


if __name__ == "__main__":
    unittest.main()
    hierarchical_interval,
