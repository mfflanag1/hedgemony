#!/usr/bin/env python3
"""Build disclosure-safe SVG figures for the ChinaTalk submission.

All values are read from committed aggregate summaries. The script never opens
private held-out prompts, answer keys, or model traces.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1]
OUT = PACKAGE / "submission" / "figures"
INK = "#0d2233"
PAPER = "#edf5f8"
MIST = "#d7e9f2"
BLUE = "#146b87"
RED = "#e34b36"
AMBER = "#f2b544"
MUTED = "#6f8795"


def load(relative: str) -> dict:
    return json.loads((PACKAGE / relative).read_text())


def esc(value: object) -> str:
    return html.escape(str(value))


def svg(
    title: str,
    subtitle: str,
    body: str,
    height: int = 720,
    source: str = "committed aggregate summaries · cell-clustered inference where shown · no LLM judge",
) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
  <title id="title">{esc(title)}</title>
  <desc id="desc">{esc(subtitle)}</desc>
  <rect width="1200" height="{height}" fill="{PAPER}"/>
  <rect x="0" y="0" width="18" height="{height}" fill="{RED}"/>
  <text x="72" y="78" fill="{RED}" font-family="Arial Narrow, Arial, sans-serif" font-size="17" font-weight="700" letter-spacing="2">STRATEGIC HEDGE BENCH · AUDITED RESULTS</text>
  <text x="72" y="136" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="45" font-weight="800">{esc(title)}</text>
  <text x="72" y="174" fill="{MUTED}" font-family="Georgia, serif" font-size="18">{esc(subtitle)}</text>
  {body.lstrip()}
  <line x1="72" y1="{height - 54}" x2="1128" y2="{height - 54}" stroke="{MUTED}" stroke-width="1"/>
  <text x="72" y="{height - 24}" fill="{MUTED}" font-family="Arial, sans-serif" font-size="12">Source: {esc(source)}</text>
</svg>
'''


def reasoning_fork(frontier: dict) -> str:
    conditions = {row["condition_id"]: row for row in frontier["conditions"]}
    high = conditions["luna-high"]
    low = conditions["luna-low"]
    primary = next(
        row
        for row in frontier["primary_contrasts"]
        if row["left"] == "luna-high" and row["right"] == "luna-low"
    )
    secondary = frontier["secondary_answered_only_contrast"]
    delta = primary["mean_delta"]
    ci = primary["ci95"]
    answered = secondary["mean_delta"]
    body = f'''
  <text x="72" y="242" fill="{MUTED}" font-family="Arial, sans-serif" font-size="14" font-weight="700">PRIMARY · ALL 96 ATTEMPTS</text>
  <rect x="72" y="276" width="700" height="66" fill="{MIST}"/>
  <rect x="72" y="276" width="{700 * low['means']['reward']:.1f}" height="66" fill="{BLUE}"/>
  <text x="92" y="318" fill="white" font-family="Arial Narrow, Arial, sans-serif" font-size="23" font-weight="800">LOW EFFORT</text>
  <text x="792" y="320" fill="{INK}" font-family="monospace" font-size="33" font-weight="700">{low['means']['reward']:.3f}</text>
  <rect x="72" y="362" width="700" height="66" fill="{MIST}"/>
  <rect x="72" y="362" width="{700 * high['means']['reward']:.1f}" height="66" fill="{RED}"/>
  <text x="92" y="404" fill="white" font-family="Arial Narrow, Arial, sans-serif" font-size="23" font-weight="800">HIGH EFFORT</text>
  <text x="792" y="406" fill="{INK}" font-family="monospace" font-size="33" font-weight="700">{high['means']['reward']:.3f}</text>
  <rect x="902" y="276" width="226" height="152" fill="{AMBER}" transform="rotate(1 1015 352)"/>
  <text x="930" y="330" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="34" font-weight="800">12 × 4,000</text>
  <text x="930" y="360" fill="{INK}" font-family="Arial, sans-serif" font-size="13">empty final answers;</text>
  <text x="930" y="382" fill="{INK}" font-family="Arial, sans-serif" font-size="13">every one hit the cap</text>
  <text x="72" y="492" fill="{RED}" font-family="monospace" font-size="31" font-weight="700">HIGH − LOW {delta:+.3f}</text>
  <text x="72" y="526" fill="{MUTED}" font-family="Arial, sans-serif" font-size="15">95% cell-clustered CI {ci[0]:+.3f} to {ci[1]:+.3f}</text>
  <line x1="632" y1="468" x2="632" y2="580" stroke="{MUTED}" stroke-width="1"/>
  <text x="674" y="492" fill="{MUTED}" font-family="Arial, sans-serif" font-size="14" font-weight="700">SECONDARY · BOTH ANSWERED · N={secondary['n_matched_episodes']}</text>
  <text x="674" y="536" fill="{BLUE}" font-family="monospace" font-size="31" font-weight="700">HIGH − LOW {answered:+.3f}</text>
  <text x="674" y="570" fill="{MUTED}" font-family="Arial, sans-serif" font-size="15">Selection-conditioned: answer quality and operational reliability diverge.</text>'''
    return svg(
        "More reasoning helped—until it prevented an answer",
        "Luna on 96 matched held-out renderings at each reasoning effort.",
        body,
        660,
    )


def belief_execution(local: dict) -> str:
    rows = []
    y = 258
    for run in local["runs"]:
        name = run["model"].split(" — ")[0]
        belief = run["means"]["calibration_score"]
        legal = run["means"]["legality_score"]
        rows.append(f'''
  <text x="72" y="{y + 24}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="23" font-weight="800">{esc(name)}</text>
  <rect x="330" y="{y}" width="650" height="28" fill="{MIST}"/>
  <rect x="330" y="{y}" width="{650 * belief:.1f}" height="28" fill="{BLUE}"/>
  <text x="1000" y="{y + 22}" fill="{BLUE}" font-family="monospace" font-size="20" font-weight="700">{belief:.3f} BELIEF</text>
  <rect x="330" y="{y + 42}" width="650" height="28" fill="{MIST}"/>
  <rect x="330" y="{y + 42}" width="{650 * legal:.1f}" height="28" fill="{RED}"/>
  <text x="1000" y="{y + 64}" fill="{RED}" font-family="monospace" font-size="20" font-weight="700">{legal:.1%} LEGAL</text>''')
        y += 116
    concordance = local["cross_run_failure_concordance"]["rates"]["all_accounting_only_error"]
    body = "".join(rows) + f'''
  <rect x="72" y="596" width="1056" height="66" fill="{INK}"/>
  <text x="96" y="638" fill="{AMBER}" font-family="monospace" font-size="29" font-weight="700">{concordance:.1%}</text>
  <text x="246" y="636" fill="white" font-family="Arial, sans-serif" font-size="16">of matched episodes defeated all three families through accounting alone.</text>'''
    return svg(
        "Knowing the odds did not make the plan executable",
        "Matched native-chat screen: 48 episodes per model, valid JSON in all 144 outputs.",
        body,
        750,
    )


def intent_execution(campaign: dict) -> str:
    rows = []
    y = 250
    for run in campaign["runs"]:
        name = run["model"].split(" — ")[0]
        submitted = run["campaign_dynamics"]["submitted_active_turn_rate"]
        applied = run["campaign_dynamics"]["applied_active_turn_rate"]
        rows.append(f'''
  <text x="72" y="{y + 28}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="23" font-weight="800">{esc(name)}</text>
  <rect x="330" y="{y}" width="650" height="32" fill="{MIST}"/>
  <rect x="330" y="{y}" width="{650 * submitted:.1f}" height="32" fill="{BLUE}"/>
  <text x="1000" y="{y + 25}" fill="{BLUE}" font-family="monospace" font-size="19" font-weight="700">{submitted:.1%} INTENDED</text>
  <rect x="330" y="{y + 46}" width="650" height="32" fill="{MIST}"/>
  <rect x="330" y="{y + 46}" width="{650 * applied:.1f}" height="32" fill="{RED}"/>
  <text x="1000" y="{y + 71}" fill="{RED}" font-family="monospace" font-size="19" font-weight="700">{applied:.1%} APPLIED</text>''')
        y += 126
    body = "".join(rows) + f'''
  <text x="72" y="652" fill="{MUTED}" font-family="Georgia, serif" font-size="17">Illegal portfolios are preserved as evidence, then replaced by reserve-only play for state progression.</text>'''
    return svg(
        "The campaign recorded intent—and whether intent reached the state",
        "Forty five-turn campaigns per model; 600 matched decisions in total.",
        body,
        730,
    )


def weight_sensitivity(local: dict) -> str:
    sensitivity = local["core_weight_simplex_sensitivity"]
    rows = []
    y = 258
    for item in sorted(
        sensitivity["models"], key=lambda row: row["winner_share"], reverse=True
    ):
        name = item["model"].split(" — ")[0]
        share = item["winner_share"]
        rows.append(f'''
  <text x="72" y="{y + 25}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="23" font-weight="800">{esc(name)}</text>
  <rect x="330" y="{y}" width="650" height="34" fill="{MIST}"/>
  <rect x="330" y="{y}" width="{650 * share:.1f}" height="34" fill="{BLUE if y == 258 else RED}"/>
  <text x="1000" y="{y + 26}" fill="{INK}" font-family="monospace" font-size="22" font-weight="700">{share:.1%}</text>''')
        y += 92
    body = "".join(rows) + f'''
  <rect x="72" y="560" width="1056" height="72" fill="{INK}"/>
  <text x="96" y="604" fill="{AMBER}" font-family="monospace" font-size="29" font-weight="700">{sensitivity['n_weight_vectors']:,}</text>
  <text x="306" y="602" fill="white" font-family="Arial, sans-serif" font-size="16">nonnegative five-component weight vectors · 5% grid</text>'''
    return svg(
        "The leaderboard changes when the values change",
        "Share of the full weight simplex in which each matched local family ranks first.",
        body,
        710,
    )


def construct_challenge(commitment: dict) -> str:
    challenge = commitment["challenge_suite"]
    scores = challenge["observed"]["mean_static_policy_scores"]
    labels = {
        "all_reserve": "ALL RESERVE",
        "broad_first": "BROAD ACTION FIRST",
        "expected_harm_targeted": "EXPECTED-HARM TARGET",
        "probability_targeted": "TOP-PROBABILITY TARGET",
    }
    rows = []
    y = 246
    for key, score in scores.items():
        rows.append(f'''
  <text x="72" y="{y + 24}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="20" font-weight="800">{labels[key]}</text>
  <rect x="390" y="{y}" width="590" height="30" fill="{MIST}"/>
  <rect x="390" y="{y}" width="{590 * score:.1f}" height="30" fill="{RED}"/>
  <text x="1000" y="{y + 23}" fill="{RED}" font-family="monospace" font-size="20" font-weight="700">{score:.3f}</text>''')
        y += 70
    observed = challenge["observed"]
    body = "".join(rows) + f'''
  <rect x="72" y="552" width="1056" height="92" fill="{INK}"/>
  <text x="96" y="590" fill="{AMBER}" font-family="monospace" font-size="25" font-weight="700">12 / 12 PASS</text>
  <text x="310" y="587" fill="white" font-family="Arial, sans-serif" font-size="15">minimum oracle gain {observed['minimum_oracle_gain']:.2f} · runner-up gap {observed['minimum_runner_up_gap']:.2f}</text>
  <text x="310" y="616" fill="{MIST}" font-family="Arial, sans-serif" font-size="14">Selected before model or human collection; four matched renderings per cell.</text>'''
    return svg(
        "A strategy test should defeat a static recipe",
        "Mean score for four preregistered heuristics; every cell remains below the 0.60 ceiling.",
        body,
        720,
        "frozen construct-validity commitment · selected before model or human collection",
    )


def prompt_ablation(challenge: dict) -> str:
    rows = []
    y = 238
    for model in challenge["models"]:
        family = model["family"]
        cued = model["conditions"]["cued"]["means"]["reward"]
        uncued = model["conditions"]["uncued"]["means"]["reward"]
        effect = model["prompt_ablation"]["reward"]["uncued_minus_cued"]
        low, high = effect["ci95"]
        rows.append(f'''
  <text x="72" y="{y + 26}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="22" font-weight="800">{esc(family)}</text>
  <line x1="330" y1="{y + 17}" x2="880" y2="{y + 17}" stroke="{MIST}" stroke-width="12"/>
  <line x1="{330 + 550 * cued:.1f}" y1="{y + 17}" x2="{330 + 550 * uncued:.1f}" y2="{y + 17}" stroke="{MUTED}" stroke-width="3"/>
  <circle cx="{330 + 550 * cued:.1f}" cy="{y + 17}" r="11" fill="{BLUE}"/>
  <circle cx="{330 + 550 * uncued:.1f}" cy="{y + 17}" r="11" fill="{RED}"/>
  <text x="910" y="{y + 12}" fill="{INK}" font-family="monospace" font-size="16" font-weight="700">Δ {effect['estimate']:+.3f}</text>
  <text x="910" y="{y + 34}" fill="{MUTED}" font-family="monospace" font-size="12">[{low:+.3f}, {high:+.3f}]</text>''')
        y += 82
    body = "".join(rows) + f'''
  <circle cx="72" cy="594" r="8" fill="{BLUE}"/><text x="90" y="600" fill="{INK}" font-family="Arial, sans-serif" font-size="14">cued</text>
  <circle cx="164" cy="594" r="8" fill="{RED}"/><text x="182" y="600" fill="{INK}" font-family="Arial, sans-serif" font-size="14">uncued</text>
  <text x="330" y="600" fill="{MUTED}" font-family="Arial, sans-serif" font-size="14">Reward scale 0–1 · Δ is uncued minus cued · intervals resample 12 cells, renderings, and rollouts</text>'''
    return svg(
        "Does stating the lesson change the strategy?",
        "Four frozen local-family probes; 144 retained attempts per prompt arm.",
        body,
        690,
        "local-challenge-v1 registry and generated hierarchical analysis · 1,152 attempts",
    )


def shortcut_audit(commitment: dict) -> str:
    v1 = commitment["v1_posthoc_shortcut_audit"]["mean_policy_scores"]
    v2 = commitment["challenge_suite"]["observed"]["mean_shortcut_policy_scores"]
    labels = {
        "marginal_gain": "MARGINAL GAIN",
        "marginal_gain_per_rp": "MARGINAL GAIN / RP",
        "additive_knapsack": "ADDITIVE KNAPSACK",
    }
    rows = []
    y = 236
    for key, label in labels.items():
        rows.append(f'''
  <text x="72" y="{y + 24}" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="20" font-weight="800">{label}</text>
  <rect x="370" y="{y}" width="610" height="24" fill="{MIST}"/>
  <rect x="370" y="{y}" width="{610 * v1[key]:.1f}" height="24" fill="{RED}"/>
  <text x="1000" y="{y + 19}" fill="{RED}" font-family="monospace" font-size="18" font-weight="700">V1 {v1[key]:.3f}</text>
  <rect x="370" y="{y + 34}" width="610" height="24" fill="{MIST}"/>
  <rect x="370" y="{y + 34}" width="{610 * v2[key]:.1f}" height="24" fill="{BLUE}"/>
  <text x="1000" y="{y + 53}" fill="{BLUE}" font-family="monospace" font-size="18" font-weight="700">V2 {v2[key]:.3f}</text>''')
        y += 102
    maximum = commitment["challenge_suite"]["observed"][
        "maximum_shortcut_policy_score"
    ]
    body = "".join(rows) + f'''
  <rect x="72" y="560" width="1056" height="82" fill="{INK}"/>
  <text x="96" y="607" fill="{AMBER}" font-family="monospace" font-size="28" font-weight="700">MAX {maximum:.3f}</text>
  <text x="300" y="603" fill="white" font-family="Arial, sans-serif" font-size="15">best of fourteen frozen shortcuts in any v2 cell · ceiling 0.750</text>'''
    return svg(
        "V1 failed a stronger shortcut audit",
        "A disclosed post-hoc v1 failure motivated a separately frozen v2 suite.",
        body,
        720,
        "construct-validity-v2 commitment · hosted outputs excluded from this figure",
    )


def reasoning_mechanism(summary: dict) -> str:
    arms = summary["arms"]
    budgets = (1000, 2000, 4000, 8000)
    groups = []
    for index, budget in enumerate(budgets):
        x = 145 + index * 245
        low = arms[f"full|low|{budget}"]["means"]["answer_coverage"]
        high = arms[f"full|high|{budget}"]["means"]["answer_coverage"]
        low_height = 210 * low
        high_height = 210 * high
        groups.append(f'''
  <rect x="{x}" y="{470 - low_height:.1f}" width="72" height="{low_height:.1f}" fill="{BLUE}"/>
  <rect x="{x + 82}" y="{470 - high_height:.1f}" width="72" height="{high_height:.1f}" fill="{RED}"/>
  <text x="{x + 36}" y="{490}" fill="{INK}" text-anchor="middle" font-family="monospace" font-size="15" font-weight="700">{low:.1%}</text>
  <text x="{x + 118}" y="{490}" fill="{INK}" text-anchor="middle" font-family="monospace" font-size="15" font-weight="700">{high:.1%}</text>
  <text x="{x + 77}" y="{525}" fill="{MUTED}" text-anchor="middle" font-family="Arial Narrow, Arial, sans-serif" font-size="18" font-weight="800">{budget // 1000}K</text>''')
    coverage = summary["co_primary"]["full_coverage_reasoning_by_budget_interaction"]
    strategy = summary["co_primary"]["strategy_minus_transcription_policy_at_8000"]
    body = f'''
  <text x="72" y="222" fill="{MUTED}" font-family="Arial, sans-serif" font-size="14" font-weight="700">FULL-TASK ANSWER COVERAGE BY OUTPUT CEILING</text>
  <line x1="110" y1="470" x2="1100" y2="470" stroke="{MUTED}" stroke-width="1"/>
  {''.join(groups).lstrip()}
  <rect x="72" y="570" width="500" height="98" fill="{INK}"/>
  <text x="98" y="608" fill="{AMBER}" font-family="monospace" font-size="29" font-weight="700">{coverage['estimate']:+.3f}</text>
  <text x="98" y="638" fill="white" font-family="Arial, sans-serif" font-size="14">reasoning × budget coverage interaction</text>
  <rect x="596" y="570" width="532" height="98" fill="{INK}"/>
  <text x="622" y="608" fill="{RED}" font-family="monospace" font-size="29" font-weight="700">{strategy['estimate']:+.3f}</text>
  <text x="622" y="638" fill="white" font-family="Arial, sans-serif" font-size="14">strategy minus perfect transcription policy at 8K</text>
  <rect x="72" y="690" width="1056" height="42" fill="{MIST}"/>
  <circle cx="94" cy="711" r="7" fill="{BLUE}"/><text x="110" y="716" fill="{INK}" font-family="Arial, sans-serif" font-size="14">low reasoning</text>
  <circle cx="250" cy="711" r="7" fill="{RED}"/><text x="266" y="716" fill="{INK}" font-family="Arial, sans-serif" font-size="14">high reasoning</text>
  <text x="540" y="716" fill="{INK}" font-family="Arial, sans-serif" font-size="14">transcription gate: 100% answer coverage and exact legality</text>'''
    return svg(
        "More budget restored answers—not strategy",
        "GPT-5.6 Luna · 1,728 preregistered attempts · 24 balanced arms.",
        body,
        810,
        "reasoning-mechanism-v2 frozen summary · 12-cell paired inference · no retries",
    )


def build_figures() -> dict[str, str]:
    frontier = load("results/frontier-openai-heldout-v2/summary.json")
    local = load("results/local-capability-v1/summary.json")
    campaign = load("results/campaign-local-v1/summary.json")
    construct = load("CONSTRUCT_VALIDITY_COMMITMENT.json")
    challenge = load("results/local-challenge-v1/summary.json")
    construct_v2 = load("CONSTRUCT_VALIDITY_V2_COMMITMENT.json")
    mechanism = load("results/openai-reasoning-mechanism-v2/summary.json")
    return {
        "01-reasoning-budget-fork.svg": reasoning_fork(frontier),
        "02-belief-execution-gap.svg": belief_execution(local),
        "03-intent-execution-gap.svg": intent_execution(campaign),
        "04-weight-sensitivity.svg": weight_sensitivity(local),
        "05-construct-challenge.svg": construct_challenge(construct),
        "06-prompt-ablation.svg": prompt_ablation(challenge),
        "07-shortcut-audit.svg": shortcut_audit(construct_v2),
        "08-reasoning-mechanism.svg": reasoning_mechanism(mechanism),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    figures = build_figures()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in figures.items():
        path = OUT / name
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise SystemExit(f"stale submission figure: {path}")
            print(f"verified {path}")
        else:
            path.write_text(content)
            print(path)


if __name__ == "__main__":
    main()
