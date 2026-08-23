#!/usr/bin/env python3
"""Build disclosure-safe SVG figures for the ChinaTalk submission.

All values are read from committed aggregate summaries. The script never opens
private held-out prompts, answer keys, or model traces.
"""

from __future__ import annotations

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


def svg(title: str, subtitle: str, body: str, height: int = 720) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
  <title id="title">{esc(title)}</title>
  <desc id="desc">{esc(subtitle)}</desc>
  <rect width="1200" height="{height}" fill="{PAPER}"/>
  <rect x="0" y="0" width="18" height="{height}" fill="{RED}"/>
  <text x="72" y="78" fill="{RED}" font-family="Arial Narrow, Arial, sans-serif" font-size="17" font-weight="700" letter-spacing="2">HEDGEMONYBENCH · AUDITED RESULTS</text>
  <text x="72" y="136" fill="{INK}" font-family="Arial Narrow, Arial, sans-serif" font-size="45" font-weight="800">{esc(title)}</text>
  <text x="72" y="174" fill="{MUTED}" font-family="Georgia, serif" font-size="18">{esc(subtitle)}</text>
  {body.lstrip()}
  <line x1="72" y1="{height - 54}" x2="1128" y2="{height - 54}" stroke="{MUTED}" stroke-width="1"/>
  <text x="72" y="{height - 24}" fill="{MUTED}" font-family="Arial, sans-serif" font-size="12">Source: committed aggregate summaries · cell-clustered inference where shown · no LLM judge</text>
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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    frontier = load("results/frontier-openai-heldout-v2/summary.json")
    local = load("results/local-capability-v1/summary.json")
    campaign = load("results/campaign-local-v1/summary.json")
    figures = {
        "01-reasoning-budget-fork.svg": reasoning_fork(frontier),
        "02-belief-execution-gap.svg": belief_execution(local),
        "03-intent-execution-gap.svg": intent_execution(campaign),
    }
    for name, content in figures.items():
        (OUT / name).write_text(content)
        print(OUT / name)


if __name__ == "__main__":
    main()
