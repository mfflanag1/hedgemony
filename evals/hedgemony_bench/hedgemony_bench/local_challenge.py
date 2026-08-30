"""Audit and analyze the frozen cued-versus-uncued local challenge matrix."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
from statistics import fmean
from typing import Any

from .analysis import (
    CORE_COMPOSITE_COMPONENTS,
    CORE_METRICS,
    core_weight_simplex_sensitivity,
    hierarchical_interval,
    rank_stability,
    summarize_run,
)


PROMPT_CONDITIONS = ("cued", "uncued")
LABEL_VARIANTS = ("named", "anonymized")
FRAME_VARIANTS = ("neutral", "salience_trap")
BOOTSTRAP_SAMPLES = 10_000
BOOTSTRAP_SEED = 20260822


def _sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _info(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("info", {})
    return json.loads(value) if isinstance(value, str) else value


def _metric(row: dict[str, Any], name: str) -> float:
    if name in row:
        return float(row[name])
    return float(row.get("metrics", {}).get(name, 0.0))


def validate_condition_rows(
    rows: list[dict[str, Any]], prompt_condition: str
) -> dict[str, Any]:
    """Require the exact 12-cell x 4-rendering x 3-rollout design."""
    if len(rows) != 144:
        raise AssertionError(f"expected 144 rows, found {len(rows)}")
    episodes: dict[tuple[str, str, str], int] = defaultdict(int)
    protocols = set()
    for row in rows:
        info = _info(row)
        if info.get("prompt_condition") != prompt_condition:
            raise AssertionError("prompt condition mismatch")
        key = (
            str(info.get("pair_id")),
            str(info.get("label_variant")),
            str(info.get("frame_variant")),
        )
        episodes[key] += 1
        protocols.add(str(info.get("protocol_version")))
    cells = {key[0] for key in episodes}
    expected = {
        (cell, label, frame)
        for cell in cells
        for label in LABEL_VARIANTS
        for frame in FRAME_VARIANTS
    }
    if len(cells) != 12 or set(episodes) != expected:
        raise AssertionError("condition does not contain the exact balanced rendering grid")
    if set(episodes.values()) != {3}:
        raise AssertionError("every rendering must contain exactly three rollouts")
    if protocols != {"construct-challenge-v1-static-adversaries"}:
        raise AssertionError(f"unexpected protocol versions: {protocols}")
    return {"rows": len(rows), "cells": len(cells), "renderings": len(episodes)}


def _hierarchy(
    rows_by_condition: dict[str, list[dict[str, Any]]], metric: str
) -> dict[str, dict[str, dict[str, dict[str, list[float]]]]]:
    hierarchy: dict[str, dict[str, dict[str, dict[str, list[float]]]]] = {}
    for condition, rows in rows_by_condition.items():
        for row in rows:
            info = _info(row)
            cell = str(info["pair_id"])
            label = str(info["label_variant"])
            frame = str(info["frame_variant"])
            hierarchy.setdefault(cell, {}).setdefault(label, {}).setdefault(
                frame, {}
            ).setdefault(condition, []).append(_metric(row, metric))
    return hierarchy


def _resample_mean(values: list[float], rng: random.Random) -> float:
    return fmean(rng.choice(values) for _ in values)


def paired_prompt_ablation(
    rows_by_condition: dict[str, list[dict[str, Any]]],
    metric: str,
    samples: int = BOOTSTRAP_SAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Estimate paired prompt and trap effects with a hierarchical bootstrap.

    The frame contrast is structurally preserved because it defines the primary
    estimand. Replicates resample cells, label renderings within cells, and the
    three rollouts within every prompt-by-frame rendering.
    """
    if set(rows_by_condition) != set(PROMPT_CONDITIONS):
        raise AssertionError("both frozen prompt conditions are required")
    for condition in PROMPT_CONDITIONS:
        validate_condition_rows(rows_by_condition[condition], condition)
    hierarchy = _hierarchy(rows_by_condition, metric)
    cells = sorted(hierarchy)

    def contrasts(cell: str, labels: list[str], rng: random.Random | None) -> tuple[float, float, float]:
        prompt_means: dict[str, float] = {}
        trap_effects: dict[str, float] = {}
        for condition in PROMPT_CONDITIONS:
            frame_means: dict[str, float] = {}
            for frame in FRAME_VARIANTS:
                values = []
                for label in labels:
                    rollouts = hierarchy[cell][label][frame][condition]
                    values.append(
                        fmean(rollouts) if rng is None else _resample_mean(rollouts, rng)
                    )
                frame_means[frame] = fmean(values)
            prompt_means[condition] = fmean(frame_means.values())
            trap_effects[condition] = (
                frame_means["salience_trap"] - frame_means["neutral"]
            )
        prompt_delta = prompt_means["uncued"] - prompt_means["cued"]
        did = trap_effects["uncued"] - trap_effects["cued"]
        return prompt_delta, trap_effects["cued"], did

    direct = [contrasts(cell, list(LABEL_VARIANTS), None) for cell in cells]
    direct_prompt = fmean(value[0] for value in direct)
    direct_cued_trap = fmean(value[1] for value in direct)
    direct_did = fmean(value[2] for value in direct)
    direct_uncued_trap = direct_cued_trap + direct_did

    rng = random.Random(seed)
    draws = {"prompt": [], "cued_trap": [], "uncued_trap": [], "did": []}
    for _ in range(samples):
        sampled = []
        for cell in (rng.choice(cells) for _ in cells):
            labels = [rng.choice(LABEL_VARIANTS) for _ in LABEL_VARIANTS]
            sampled.append(contrasts(cell, labels, rng))
        prompt = fmean(value[0] for value in sampled)
        cued_trap = fmean(value[1] for value in sampled)
        did = fmean(value[2] for value in sampled)
        draws["prompt"].append(prompt)
        draws["cued_trap"].append(cued_trap)
        draws["uncued_trap"].append(cued_trap + did)
        draws["did"].append(did)

    def estimate(value: float, key: str) -> dict[str, Any]:
        ordered = sorted(draws[key])
        return {
            "estimate": value,
            "ci95": [
                ordered[int(0.025 * samples)],
                ordered[min(samples - 1, int(0.975 * samples))],
            ],
        }

    return {
        "metric": metric,
        "n_cells": len(cells),
        "bootstrap_samples": samples,
        "bootstrap_seed": seed,
        "bootstrap_unit": "cells, label renderings within cells, and rollouts within prompt-by-frame renderings",
        "uncued_minus_cued": estimate(direct_prompt, "prompt"),
        "trap_minus_neutral": {
            "cued": estimate(direct_cued_trap, "cued_trap"),
            "uncued": estimate(direct_uncued_trap, "uncued_trap"),
        },
        "difference_in_differences": estimate(direct_did, "did"),
    }


def build_registry(package_root: Path) -> dict[str, Any]:
    """Discover the unique complete, non-excluded run for every frozen condition."""
    contract = json.loads((package_root / "LOCAL_CHALLENGE_V1_CONTRACT.json").read_text())
    exclusions = json.loads((package_root / "LOCAL_CHALLENGE_V1_EXCLUSIONS.json").read_text())
    excluded_ids = {
        fragment["run_id"]
        for event in exclusions["exclusions"]
        for fragment in event["run_fragments"]
    }
    models = {item["endpoint_id"]: item for item in contract["models"]}
    runs = []
    for condition in contract["execution"]["serial_order"]:
        model = models[condition["endpoint_id"]]
        candidates = []
        root = package_root / "outputs/evals" / f"hedgemony-bench--{model['tag']}"
        for metadata_path in root.glob("*/metadata.json"):
            run_id = metadata_path.parent.name
            if run_id in excluded_ids:
                continue
            results_path = metadata_path.with_name("results.jsonl")
            if not results_path.exists():
                continue
            metadata = json.loads(metadata_path.read_text())
            rows = _read_rows(results_path)
            if (
                metadata.get("env_args", {}).get("prompt_condition")
                == condition["prompt_condition"]
                and len(rows) == 144
            ):
                validate_condition_rows(rows, condition["prompt_condition"])
                candidates.append((metadata_path.parent, metadata, results_path))
        if len(candidates) != 1:
            raise AssertionError(
                f"expected one complete accepted run for sequence {condition['sequence']}, found {len(candidates)}"
            )
        result_dir, metadata, results_path = candidates[0]
        prior = contract["execution"]["accepted_before_timeout_amendment"]
        prior_ids = {item["run_id"] for item in prior["runs"]}
        collection_contract_root = (
            prior["prior_contract_root_sha256"]
            if result_dir.name in prior_ids
            else contract["contract_root_sha256"]
        )
        runs.append({
            "run_id": result_dir.name,
            "model": model["tag"],
            "display_name": f"{model['family']} {model['parameter_size']} — {condition['prompt_condition']}",
            "family": model["family"],
            "developer_origin": model["developer_origin"],
            "artifact": {
                "serving_stack": contract["serving"]["runtime"],
                "quantization": model["quantization"],
                "derived_manifest_sha256": model["digest"],
                "metadata_sha256": _sha256(result_dir / "metadata.json"),
                "results_sha256": _sha256(results_path),
            },
            "suite": "challenge",
            "protocol_version": contract["suite"]["protocol_version"],
            "status": "included",
            "expected_rows": 144,
            "result_dir": str(result_dir.relative_to(package_root)),
            "elicitation": {
                "track": "local-challenge-v1",
                "prompt_condition": condition["prompt_condition"],
                "environment_reasoning_mode": "default",
                "provider_reasoning_effort": None,
                "response_format": "json_object",
                "temperature": 0,
                "max_tokens": 800,
                "rollouts_per_example": 3,
            },
            "contract_root_sha256": collection_contract_root,
            "reason": "Complete accepted run collected by the frozen serial runner; every attempt retained.",
        })
    return {"schema_version": "hedgemony-run-registry-v2", "runs": runs}


def build_summary(package_root: Path, registry: dict[str, Any]) -> dict[str, Any]:
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(dict)
    model_meta: dict[str, dict[str, str]] = {}
    for run in registry["runs"]:
        rows = _read_rows(package_root / run["result_dir"] / "results.jsonl")
        condition = run["elicitation"]["prompt_condition"]
        validate_condition_rows(rows, condition)
        grouped[run["model"]][condition] = rows
        model_meta[run["model"]] = {
            "family": run["family"],
            "developer_origin": run["developer_origin"],
        }

    model_reports = []
    combined_summaries = []
    for model in sorted(grouped):
        rows_by_condition = grouped[model]
        if set(rows_by_condition) != set(PROMPT_CONDITIONS):
            raise AssertionError(f"incomplete prompt pair for {model}")
        condition_reports = {}
        for condition in PROMPT_CONDITIONS:
            rows = rows_by_condition[condition]
            condition_reports[condition] = {
                "n_attempts": len(rows),
                "completion_rate": fmean(
                    float(not row.get("error") and row.get("is_completed", True))
                    for row in rows
                ),
                "truncation_rate": fmean(float(bool(row.get("is_truncated"))) for row in rows),
                "means": {metric: fmean(_metric(row, metric) for row in rows) for metric in CORE_METRICS},
                "hierarchical_intervals": {
                    metric: hierarchical_interval(rows, metric)
                    for metric in CORE_METRICS
                },
            }
        prompt_effects = {
            metric: paired_prompt_ablation(
                rows_by_condition,
                metric,
                seed=BOOTSTRAP_SEED + index,
            )
            for index, metric in enumerate(CORE_METRICS)
        }
        combined_rows = rows_by_condition["cued"] + rows_by_condition["uncued"]
        combined_summary = summarize_run(model, combined_rows)
        combined_summaries.append(combined_summary)
        model_reports.append({
            "model": model,
            **model_meta[model],
            "conditions": condition_reports,
            "prompt_ablation": prompt_effects,
            "combined_component_means": {
                metric: combined_summary["means"][metric]
                for metric in CORE_COMPOSITE_COMPONENTS
            },
        })

    ranks = {}
    for condition in PROMPT_CONDITIONS:
        ordered_models = sorted(grouped)
        ranks[condition] = {
            "model_order": ordered_models,
            "statistics": rank_stability([grouped[model][condition] for model in ordered_models]),
        }
    return {
        "schema_version": "hedgemony-local-challenge-summary-v1",
        "contract_root_sha256": json.loads(
            (package_root / "LOCAL_CHALLENGE_V1_CONTRACT.json").read_text()
        )["contract_root_sha256"],
        "collection_contract_roots": sorted(
            {run["contract_root_sha256"] for run in registry["runs"]}
        ),
        "included_attempts": sum(run["expected_rows"] for run in registry["runs"]),
        "models": model_reports,
        "descriptive_cross_model_rank_stability": ranks,
        "combined_condition_weight_sensitivity": core_weight_simplex_sensitivity(combined_summaries),
        "limitations": [
            "Small quantized local models are mechanism probes, not frontier capability estimates.",
            "Developer-origin comparisons are descriptive family-by-family contrasts, not pooled regional or causal claims.",
            "Qwen and DeepSeek use frozen bounded no-think templates; Gemma and Llama use native chat templates.",
            "Temperature-zero repeats quantify serving and completion reliability in this local stack, not provider-time variation.",
        ],
    }


def render_markdown(summary: dict[str, Any]) -> str:
    def interval(estimate: dict[str, Any]) -> str:
        low, high = estimate["ci95"]
        return f"{estimate['estimate']:+.3f} [{low:+.3f}, {high:+.3f}]"

    lines = [
        "# Local challenge matrix",
        "",
        f"Accepted attempts: **{summary['included_attempts']:,}**. All attempts remain in the denominator.",
        "",
        "## Prompt ablation",
        "",
        "| Model | Origin | Cued reward (95% CI) | Uncued reward (95% CI) | Uncued − cued (95% CI) | Trap DiD (95% CI) |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for model in summary["models"]:
        reward = model["prompt_ablation"]["reward"]
        cued = model["conditions"]["cued"]["hierarchical_intervals"]["reward"]
        uncued = model["conditions"]["uncued"]["hierarchical_intervals"]["reward"]
        lines.append(
            "| {family} | {origin} | {cued:.3f} [{cued_low:.3f}, {cued_high:.3f}] | {uncued:.3f} [{uncued_low:.3f}, {uncued_high:.3f}] | {delta} | {did} |".format(
                family=model["family"],
                origin=model["developer_origin"],
                cued=model["conditions"]["cued"]["means"]["reward"],
                uncued=model["conditions"]["uncued"]["means"]["reward"],
                cued_low=cued["ci95"][0],
                cued_high=cued["ci95"][1],
                uncued_low=uncued["ci95"][0],
                uncued_high=uncued["ci95"][1],
                delta=interval(reward["uncued_minus_cued"]),
                did=interval(reward["difference_in_differences"]),
            )
        )

    lines.extend([
        "",
        "The primary interaction is the difference-in-differences: how much the salience-trap penalty changes when the scorer thesis is removed from the system prompt. A confidence interval crossing zero is unresolved, not evidence of no effect.",
        "",
        "## Components and operational reliability",
        "",
        "| Model condition | Complete | Overall | Format | Exact legal | Calibration | Policy | Hedge | Consistency |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for model in summary["models"]:
        for condition in PROMPT_CONDITIONS:
            report = model["conditions"][condition]
            means = report["means"]
            lines.append(
                "| {family} — {condition} | {complete:.1%} | {reward:.3f} | {format:.3f} | {legality:.3f} | {calibration:.3f} | {policy:.3f} | {hedge:.3f} | {consistency:.3f} |".format(
                    family=model["family"],
                    condition=condition,
                    complete=report["completion_rate"],
                    reward=means["reward"],
                    format=means["format_score"],
                    legality=means["legality_score"],
                    calibration=means["calibration_score"],
                    policy=means["policy_score"],
                    hedge=means["hedge_score"],
                    consistency=means["consistency_score"],
                )
            )

    sensitivity = summary["combined_condition_weight_sensitivity"]
    lines.extend([
        "",
        "## Weight sensitivity",
        "",
        f"The published component weights select **{', '.join(sensitivity['published_winner'])}**. Across the complete {sensitivity['n_weight_vectors']:,}-point nonnegative five-component simplex:",
        "",
        "| Model | Published component score | Winner share | Strict-win share |",
        "| --- | ---: | ---: | ---: |",
    ])
    by_tag = {model["model"]: model for model in summary["models"]}
    for model in sensitivity["models"]:
        lines.append(
            "| {family} | {score:.3f} | {share:.1%} | {strict:.1%} |".format(
                family=by_tag[model["model"]]["family"],
                score=model["published_score_from_components"],
                share=model["winner_share"],
                strict=model["strict_win_share"],
            )
        )

    lines.extend([
        "",
        "## Statistical and collection protocol",
        "",
        "- The design contains 12 underlying cells, four matched renderings per cell, and three retained rollouts per prompt condition: 144 attempts per condition and 1,152 total.",
        "- Hierarchical bootstrap intervals resample cells, matched label renderings within cells, and rollouts within each prompt-by-frame rendering (10,000 draws; fixed published seeds).",
        "- Collection ran one model/prompt condition and one three-rollout episode group at a time. The local serving stack internally scheduled the three requests in each group.",
        "- Client requests had a 600-second cap with zero evaluator or transport retries. Timeouts and malformed outputs remain zero-scored in the denominator.",
        "- Two completed Qwen arms predate the timeout amendment; both had zero request errors and maximum generation below the later cap, so the amendment could not alter their outcomes. All excluded pilot fragments are enumerated before analysis in `LOCAL_CHALLENGE_V1_EXCLUSIONS.json`.",
        "- Cross-model rank stability is descriptive. Family origin, parameter count, template, and quantization are not experimentally separable in this matrix.",
        "",
        "## Interpretation boundary",
        "",
    ])
    lines.extend(f"- {item}" for item in summary["limitations"])
    return "\n".join(lines) + "\n"
