"""Deterministic integrity audit for the public Strategic Hedge Bench evidence bundle."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from .analysis import relabel_summary_runs, summarize_paths
from .construct_challenges_v2 import build_construct_v2_commitment
from .campaign import campaign_metrics
from .external_validation_rehearsal import build_external_validation_rehearsal
from .external_validation_contract import build_external_validation_contract
from .frontier_results import public_receipt, render_frontier_markdown
from .human_governance import build_governance_audit
from .local_challenge import (
    build_registry as build_local_challenge_registry,
    build_summary as build_local_challenge_summary,
    render_markdown as render_local_challenge_markdown,
)
from .manifest import build_protocol_manifest
from .naming_audit import build_naming_audit
from .privacy_audit import build_privacy_audit
from .scoring import component_scores, overall_reward


REGISTRY_SUMMARIES = (
    (
        "RUN_REGISTRY.json",
        None,
        "results/core-v2-blind-fluent-models/summary.json",
        "results/core-v2-blind-fluent-models/summary.md",
    ),
    (
        "RELIABILITY_RUN_REGISTRY.json",
        None,
        "results/core-v2-reliability-qwen/summary.json",
        "results/core-v2-reliability-qwen/summary.md",
    ),
    (
        "FAMILY_RUN_REGISTRY.json",
        "local-capability-v1",
        "results/local-capability-v1/summary.json",
        "results/local-capability-v1/summary.md",
    ),
    (
        "CAMPAIGN_RUN_REGISTRY.json",
        "campaign-local-v1",
        "results/campaign-local-v1/summary.json",
        "results/campaign-local-v1/summary.md",
    ),
    (
        "CAMPAIGN_RUN_REGISTRY.json",
        "campaign-china-v1",
        "results/campaign-china-v1/summary.json",
        "results/campaign-china-v1/summary.md",
    ),
)


IMPLEMENTATION_GLOBS = (
    "hedgemony_bench/*.py",
    "scripts/*.py",
    "tests/*.py",
    "runners/Modelfile.*",
    "configs/*.toml",
    "pyproject.toml",
    "CLASSIC_FIDELITY.md",
    "FRONTIER_RUNBOOK.md",
    "HELDOUT_COMMITMENT.json",
    "HELDOUT_POLICY.md",
    "OPENAI_HELDOUT_V2_CONTRACT.json",
    "OPENAI_CONSTRUCT_V2_CONTRACT.json",
    "OPENAI_REASONING_BUDGET_CONTRACT.json",
    "CLEAN_CHECKOUT_RECEIPT.json",
    "EXTERNAL_VALIDATION_REHEARSAL.json",
    "EXTERNAL_VALIDATION_CONTRACT.json",
    "HUMAN_GOVERNANCE_AUDIT.json",
    "HUMAN_RESEARCH_GOVERNANCE.md",
    "HUMAN_RESEARCH_GOVERNANCE_TEMPLATE.json",
    "CONSTRUCT_VALIDITY_COMMITMENT.json",
    "CONSTRUCT_VALIDITY_V2_COMMITMENT.json",
    "LOCAL_CHALLENGE_V1_CONTRACT.json",
    "LOCAL_CHALLENGE_V1_EXCLUSIONS.json",
    "CONSTRUCT_VALIDITY.md",
    "VALIDATION_CAMPAIGN.md",
    "NAMING_DECISION.md",
    "NAMING_AUDIT.json",
    "PRIVACY_AUDIT.json",
    "CLAIMS_TO_EVIDENCE.md",
    "FINAL_SUBMISSION.md",
    "SUBMISSION_CHECKLIST.md",
    "HOSTILE_JUDGE_REVIEW.md",
    "AUDIT_FINDINGS.md",
    "REPRODUCIBILITY.md",
    "PUBLICATION_RUNBOOK.md",
    "PUBLICATION_PREFLIGHT.json",
    "README.md",
    "submission/*.md",
    "submission/figures/*.svg",
    "samples/*.json",
    "superseded/*.json",
    "outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json",
    "outputs/OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json",
    "outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json",
    "results/frontier-openai-heldout-v2/*.json",
    "results/frontier-openai-heldout-v2/*.md",
    "results/openai-construct-v2/*.json",
    "results/openai-construct-v2/*.md",
    "results/local-challenge-v1/*.json",
    "results/local-challenge-v1/*.md",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _implementation_receipt(root: Path) -> dict[str, Any]:
    paths = sorted(
        {
            path
            for pattern in IMPLEMENTATION_GLOBS
            for path in root.glob(pattern)
            if path.is_file()
        }
    )
    files = [
        {"path": path.relative_to(root).as_posix(), "sha256": _sha256(path)}
        for path in paths
    ]
    encoded = json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
    return {
        "verified": True,
        "root_sha256": hashlib.sha256(encoded).hexdigest(),
        "files": files,
    }


def _assert_close(actual: Any, expected: float, label: str) -> None:
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        raise AssertionError(f"missing numeric score: {label}")
    if not math.isclose(float(actual), expected, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError(
            f"score mismatch for {label}: stored={actual!r}, rebuilt={expected!r}"
        )


def _verify_row_scores(run: dict[str, Any], rows: list[dict[str, Any]]) -> int:
    """Recompute every included score from raw completions or campaign state."""
    for row in rows:
        episode = str(row.get("info", {}).get("episode_id", "missing-episode"))
        prefix = f"{run['run_id']}:{episode}"
        if run["suite"] == "campaign":
            rebuilt = campaign_metrics(row["campaign_state"])
            for name, value in rebuilt.items():
                _assert_close(row.get(name), value, f"{prefix}:{name}")
                _assert_close(
                    row.get("metrics", {}).get(name), value, f"{prefix}:metrics.{name}"
                )
            _assert_close(
                row.get("reward"), rebuilt["campaign_reward"], f"{prefix}:reward"
            )
            continue

        rebuilt_components = component_scores(row.get("completion"), row["answer"])
        for name, value in rebuilt_components.items():
            metric_name = f"{name}_score"
            _assert_close(row.get(metric_name), value, f"{prefix}:{metric_name}")
            _assert_close(
                row.get("metrics", {}).get(metric_name),
                value,
                f"{prefix}:metrics.{metric_name}",
            )
        rebuilt_reward = overall_reward(row.get("completion"), row["answer"])
        _assert_close(
            row.get("overall_reward"), rebuilt_reward, f"{prefix}:overall_reward"
        )
        _assert_close(
            row.get("metrics", {}).get("overall_reward"),
            rebuilt_reward,
            f"{prefix}:metrics.overall_reward",
        )
        _assert_close(row.get("reward"), rebuilt_reward, f"{prefix}:reward")
    return len(rows)


def _included_runs(registry: dict[str, Any], track: str | None) -> list[dict[str, Any]]:
    return [
        run
        for run in registry["runs"]
        if run["status"] == "included"
        and (track is None or run["elicitation"]["track"] == track)
    ]


def _rebuild_summary(package_root: Path, runs: list[dict[str, Any]]) -> dict[str, Any]:
    summary = summarize_paths([package_root / run["result_dir"] for run in runs])
    display_names = [str(run.get("display_name", run["model"])) for run in runs]
    return relabel_summary_runs(summary, display_names)


def _verify_construct_v2_public_result(
    root: Path, contract: dict[str, Any]
) -> dict[str, Any]:
    """Verify the disclosure-safe registry and terminal summary without raw traces."""
    registry_path = root / "outputs/OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json"
    summary_path = root / "results/openai-construct-v2/summary.json"
    markdown_path = root / "results/openai-construct-v2/summary.md"
    registry = json.loads(registry_path.read_text())
    summary = json.loads(summary_path.read_text())
    if registry.get("schema_version") != "hedgemony-prospective-batch-registry-v1":
        raise AssertionError("unsupported construct-v2 registry schema")
    if registry.get("contract_root_sha256") != contract["contract_root_sha256"]:
        raise AssertionError("construct-v2 registry differs from frozen contract")

    expected = {
        batch["sequence"]: batch for batch in contract["execution"]["serial_order"]
    }
    accepted = registry.get("accepted_batches", [])
    if len({batch["sequence"] for batch in accepted}) != len(accepted):
        raise AssertionError("duplicate construct-v2 accepted batch")
    for batch in accepted:
        frozen = expected.get(batch["sequence"])
        if frozen is None or any(batch.get(key) != value for key, value in frozen.items()):
            raise AssertionError("construct-v2 batch metadata differs from contract")
        if batch.get("rows") != batch["attempts"]:
            raise AssertionError("construct-v2 accepted batch row mismatch")
        for digest in (batch.get("metadata_sha256"), batch.get("results_sha256")):
            if not isinstance(digest, str) or len(digest) != 64:
                raise AssertionError("construct-v2 batch lacks a SHA-256 receipt")

    stopped = registry.get("stopped_conditions", [])
    if stopped != [
        {
            "model": "gpt-5.6-luna",
            "prompt_condition": "uncued",
            "reason": "provider-or-empty failure rate exceeded 50% after 20 attempts",
        }
    ]:
        raise AssertionError("unexpected construct-v2 stop disposition")
    if [batch["sequence"] for batch in accepted] != [1, 2, 3, 5, 6, 7, 8]:
        raise AssertionError("unexpected construct-v2 accepted sequence")
    recorded_cost = sum(float(batch["recorded_cost_usd"]) for batch in accepted)
    if not math.isclose(
        recorded_cost, float(registry["recorded_cost_usd"]), rel_tol=0, abs_tol=1e-12
    ):
        raise AssertionError("construct-v2 batch costs do not reconcile")
    if recorded_cost > contract["cost_controls"]["hard_authorization_usd"]:
        raise AssertionError("construct-v2 recorded cost exceeds authorization")

    attempts_by_arm: dict[str, int] = {}
    failures_by_arm: dict[str, int] = {}
    for batch in accepted:
        arm = f"{batch['model']}-{batch['prompt_condition']}"
        attempts_by_arm[arm] = attempts_by_arm.get(arm, 0) + int(batch["rows"])
        failures_by_arm[arm] = failures_by_arm.get(arm, 0) + int(
            batch["provider_or_empty_failures"]
        )
    if summary.get("confirmatory_status") != (
        "not-estimable-after-preregistered-operational-stop"
    ) or summary.get("stopped_conditions") != stopped:
        raise AssertionError("construct-v2 terminal analysis boundary is stale")
    if summary.get("included_attempts") != sum(attempts_by_arm.values()):
        raise AssertionError("construct-v2 terminal attempt count is stale")
    if set(summary.get("observed_batches", {})) != set(attempts_by_arm):
        raise AssertionError("construct-v2 terminal arms are stale")
    for arm, attempts in attempts_by_arm.items():
        report = summary["observed_batches"][arm]
        expected_coverage = (attempts - failures_by_arm[arm]) / attempts
        if report.get("attempts") != attempts or not math.isclose(
            float(report.get("answer_coverage")), expected_coverage, rel_tol=0, abs_tol=1e-12
        ):
            raise AssertionError(f"construct-v2 coverage mismatch for {arm}")
        if any(
            not isinstance(value, (int, float)) or not 0 <= float(value) <= 1
            for value in report.get("means", {}).values()
        ):
            raise AssertionError(f"invalid construct-v2 component mean for {arm}")
    expected_markdown = (
        "# Prospective validation result\n\n"
        "**not-estimable-after-preregistered-operational-stop**\n\n"
        f"{summary['interpretation_boundary']}\n\n"
        f"Included attempts: **{summary['included_attempts']:,}**.\n"
    )
    if markdown_path.read_text() != expected_markdown:
        raise AssertionError("stale construct-v2 terminal Markdown")
    return {
        "verified": True,
        "planned_attempts": contract["execution"]["total_attempts"],
        "accepted_attempts": summary["included_attempts"],
        "confirmatory_status": summary["confirmatory_status"],
        "stopped_conditions": stopped,
        "recorded_cost_usd": registry["recorded_cost_usd"],
        "registry_sha256": _sha256(registry_path),
        "summary_json_sha256": _sha256(summary_path),
        "summary_markdown_sha256": _sha256(markdown_path),
        "raw_results_withheld": True,
    }


def _verify_reasoning_mechanism_public_result(
    root: Path, contract: dict[str, Any]
) -> dict[str, Any]:
    """Verify the disclosure-safe completed mechanism registry and summaries."""
    registry_path = root / "outputs/OPENAI_REASONING_BUDGET_RUN_REGISTRY.json"
    summary_path = root / "results/openai-reasoning-mechanism-v2/summary.json"
    markdown_path = root / "results/openai-reasoning-mechanism-v2/summary.md"
    reader_path = root / "results/openai-reasoning-mechanism-v2/RESULTS.md"
    registry = json.loads(registry_path.read_text())
    summary = json.loads(summary_path.read_text())

    if registry.get("schema_version") != "hedgemony-reasoning-mechanism-registry-v1":
        raise AssertionError("unsupported reasoning-mechanism registry schema")
    if registry.get("contract_root_sha256") != contract["contract_root_sha256"]:
        raise AssertionError("reasoning-mechanism registry differs from frozen contract")
    if (
        registry.get("terminal_status") != "completed"
        or registry.get("terminal_reason") is not None
        or registry.get("accepted_attempts") != 1_728
        or registry.get("planned_attempts") != 1_728
        or registry.get("observed_response_model") != contract["model"]["id"]
    ):
        raise AssertionError("reasoning-mechanism completion ledger is stale")
    if not math.isclose(
        float(registry["recorded_cost_usd"]), 2.4611704000000083, rel_tol=0, abs_tol=1e-12
    ) or float(registry["recorded_cost_usd"]) > contract["cost_controls"][
        "hard_authorization_usd"
    ]:
        raise AssertionError("reasoning-mechanism cost ledger is invalid")
    expected_raw_sha256 = "eefa14688f3f29bfb7909cf19c5bb5bb03a8c1a597777faaa4b5aab7b3e9b955"
    expected_failures = {
        "legal_but_strategically_suboptimal": 23,
        "oracle_legal_success": 585,
        "output_limit_without_final_answer": 327,
        "portfolio_inadmissible": 788,
        "provider_or_transport_error": 4,
        "reserve_mismatch": 1,
    }
    if (
        not registry.get("raw_results_withheld")
        or registry.get("raw_results_sha256") != expected_raw_sha256
        or registry.get("failure_categories") != expected_failures
        or sum(expected_failures.values()) != registry["accepted_attempts"]
    ):
        raise AssertionError("reasoning-mechanism raw-artifact receipt is invalid")

    if (
        summary.get("schema_version") != "hedgemony-reasoning-mechanism-summary-v1"
        or summary.get("included_attempts") != 1_728
        or len(summary.get("arms", {})) != 24
        or {arm["attempts"] for arm in summary["arms"].values()} != {72}
    ):
        raise AssertionError("reasoning-mechanism balanced summary is stale")
    gate = summary.get("interface_control_gate", {})
    if (
        not gate.get("passed")
        or gate.get("answer_coverage") != 1.0
        or gate.get("exact_legality") != 1.0
    ):
        raise AssertionError("reasoning-mechanism interface gate did not pass")
    co_primary = summary.get("co_primary", {})
    if set(co_primary) != {
        "full_coverage_reasoning_by_budget_interaction",
        "strategy_minus_transcription_policy_at_8000",
    } or any(
        result.get("holm_adjusted_p") is None
        for result in co_primary.values()
    ):
        raise AssertionError("reasoning-mechanism co-primary analysis is stale")
    expected_effects = {
        "full_coverage_reasoning_by_budget_interaction": (
            0.7083333333333334,
            [0.5, 0.875],
        ),
        "strategy_minus_transcription_policy_at_8000": (
            -0.9878866631014572,
            [-1.0, -0.9481533119420767],
        ),
    }
    for name, (estimate, interval) in expected_effects.items():
        result = co_primary[name]
        if (
            not math.isclose(result["estimate"], estimate, rel_tol=0, abs_tol=1e-15)
            or result["ci95"] != interval
            or result["exact_cell_sign_flip_p"] != 0.00048828125
            or result["holm_adjusted_p"] != 0.0009765625
        ):
            raise AssertionError(f"reasoning-mechanism result changed: {name}")
    belief = summary.get("mechanism_decomposition", {}).get(
        "belief_formation_full_minus_supplied_beliefs_calibration_at_8000", {}
    )
    if (
        not math.isclose(
            belief.get("estimate", math.inf),
            -0.006944453278429898,
            rel_tol=0,
            abs_tol=1e-15,
        )
        or belief.get("ci95")
        != [-0.04166667700878274, -1.1522530152241472e-9]
    ):
        raise AssertionError("reasoning-mechanism belief localization is stale")
    expected_markdown = (
        "# Reasoning-budget mechanism result\n\n"
        "Included attempts: **1,728**.\n\n"
        f"{summary['interpretation_boundary']}\n\n"
        "The machine-readable summary is authoritative for all arm means, \n"
        "paired intervals, exact sign-flip tests, Holm adjustments, telemetry, \n"
        "and failure categories.\n"
    )
    if markdown_path.read_text() != expected_markdown or not reader_path.is_file():
        raise AssertionError("reasoning-mechanism public report is stale")
    return {
        "verified": True,
        "planned_attempts": 1_728,
        "accepted_attempts": 1_728,
        "recorded_cost_usd": registry["recorded_cost_usd"],
        "interface_control_gate": gate,
        "co_primary": co_primary,
        "failure_categories": registry["failure_categories"],
        "registry_sha256": _sha256(registry_path),
        "summary_json_sha256": _sha256(summary_path),
        "summary_markdown_sha256": _sha256(markdown_path),
        "reader_report_sha256": _sha256(reader_path),
        "raw_results_sha256": registry["raw_results_sha256"],
        "raw_results_withheld": True,
    }


def build_release_audit(package_root: str | Path) -> dict[str, Any]:
    """Verify frozen tasks, raw runs, digests, and generated analyses."""
    root = Path(package_root)
    recorded_manifest = json.loads((root / "PROTOCOL_MANIFEST.json").read_text())
    regenerated_manifest = build_protocol_manifest()
    if recorded_manifest != regenerated_manifest:
        raise AssertionError("PROTOCOL_MANIFEST.json does not match regenerated tasks")

    construct_v2_path = root / "CONSTRUCT_VALIDITY_V2_COMMITMENT.json"
    recorded_construct_v2 = json.loads(construct_v2_path.read_text())
    if recorded_construct_v2 != build_construct_v2_commitment():
        raise AssertionError(
            "CONSTRUCT_VALIDITY_V2_COMMITMENT.json does not rebuild exactly"
        )
    construct_run_contract_path = root / "OPENAI_CONSTRUCT_V2_CONTRACT.json"
    construct_run_contract = json.loads(construct_run_contract_path.read_text())
    if (
        construct_run_contract["status"] != "frozen-unexecuted"
        or construct_run_contract["construct_commitment_root_sha256"]
        != recorded_construct_v2["commitment_root_sha256"]
        or construct_run_contract["execution"]["total_attempts"] != 384
        or construct_run_contract["cost_controls"]["total_worst_case_usd"] >= 5
    ):
        raise AssertionError("OpenAI construct-v2 run contract failed release gates")
    construct_v2_result = _verify_construct_v2_public_result(
        root, construct_run_contract
    )
    reasoning_budget_path = root / "OPENAI_REASONING_BUDGET_CONTRACT.json"
    reasoning_budget_contract = json.loads(reasoning_budget_path.read_text())
    reasoning_schedule = reasoning_budget_contract["execution"]["request_schedule"]
    reasoning_positions = Counter(
        (
            row["task_mode"],
            row["reasoning_effort"],
            row["maximum_output_tokens"],
            row["position_in_block"],
        )
        for row in reasoning_schedule
    )
    superseded_reasoning_path = root / reasoning_budget_contract["supersedes"]["path"]
    if (
        reasoning_budget_contract["schema_version"]
        != "hedgemony-openai-reasoning-mechanism-contract-v2"
        or reasoning_budget_contract["status"]
        != "frozen-unexecuted-awaiting-separate-authorization"
        or reasoning_budget_contract["factorial"]["task_mode"]
        != ["full", "strategy_only", "transcription_control"]
        or reasoning_budget_contract["factorial"]["total_attempts"] != 1_728
        or len(reasoning_schedule) != 1_728
        or set(reasoning_positions.values()) != {3}
        or reasoning_budget_contract["cost_controls"]["preflight_ceiling_usd"]
        >= reasoning_budget_contract["cost_controls"]["hard_authorization_usd"]
        or reasoning_budget_contract["cost_controls"][
            "current_five_dollar_authorization_is_sufficient"
        ]
        or _sha256(superseded_reasoning_path)
        != reasoning_budget_contract["supersedes"]["sha256"]
    ):
        raise AssertionError("reasoning-budget run contract failed release gates")
    reasoning_mechanism_result = _verify_reasoning_mechanism_public_result(
        root, reasoning_budget_contract
    )

    registry_reports = []
    total_included_rows = 0
    total_excluded_rows = 0
    total_recomputed_rows = 0
    for registry_name in (
        "RUN_REGISTRY.json",
        "RELIABILITY_RUN_REGISTRY.json",
        "FAMILY_RUN_REGISTRY.json",
        "CAMPAIGN_RUN_REGISTRY.json",
        "LOCAL_CHALLENGE_RUN_REGISTRY.json",
    ):
        registry_path = root / "outputs" / registry_name
        registry = json.loads(registry_path.read_text())
        if registry.get("schema_version") != "hedgemony-run-registry-v2":
            raise AssertionError(f"unsupported schema in {registry_name}")
        included = 0
        excluded = 0
        for run in registry["runs"]:
            result_dir = root / run["result_dir"]
            metadata_path = result_dir / "metadata.json"
            results_path = result_dir / "results.jsonl"
            metadata = json.loads(metadata_path.read_text())
            rows = _load_rows(results_path)
            if len(rows) != run["expected_rows"]:
                raise AssertionError(f"row mismatch for {run['run_id']}")
            if metadata["model"] != run["model"]:
                raise AssertionError(f"model mismatch for {run['run_id']}")
            if metadata["env_args"]["suite"] != run["suite"]:
                raise AssertionError(f"suite mismatch for {run['run_id']}")
            protocols = {
                row.get("info", {}).get("protocol_version", "legacy-unversioned")
                for row in rows
            }
            if run["status"] == "included":
                if protocols != {run["protocol_version"]}:
                    raise AssertionError(f"protocol mismatch for {run['run_id']}")
                artifact = run["artifact"]
                if _sha256(metadata_path) != artifact.get("metadata_sha256"):
                    raise AssertionError(
                        f"metadata digest mismatch for {run['run_id']}"
                    )
                if _sha256(results_path) != artifact.get("results_sha256"):
                    raise AssertionError(f"results digest mismatch for {run['run_id']}")
                total_recomputed_rows += _verify_row_scores(run, rows)
                if run["suite"] == "campaign":
                    completed = [
                        row
                        for row in rows
                        if row.get("campaign_state", {}).get("turn_index") == 5
                        and len(row.get("campaign_state", {}).get("turn_records", []))
                        == 5
                    ]
                    if len(completed) != len(rows):
                        raise AssertionError(
                            f"incomplete campaign trajectory for {run['run_id']}"
                        )
                    episode_ids = [
                        row.get("info", {}).get("episode_id") for row in rows
                    ]
                    if None in episode_ids or len(set(episode_ids)) != len(rows):
                        raise AssertionError(
                            f"duplicate or missing campaign episode for {run['run_id']}"
                        )
                    pair_ids = [row.get("info", {}).get("pair_id") for row in rows]
                    label_variants = [
                        row.get("info", {}).get("label_variant") for row in rows
                    ]
                    if (
                        len(set(pair_ids)) * 2 != len(rows)
                        or label_variants.count("named") != len(rows) // 2
                        or label_variants.count("anonymized") != len(rows) // 2
                    ):
                        raise AssertionError(
                            f"unbalanced campaign pairs for {run['run_id']}"
                        )
                included += len(rows)
            else:
                excluded += len(rows)
        total_included_rows += included
        total_excluded_rows += excluded
        registry_reports.append(
            {
                "registry": registry_name,
                "sha256": _sha256(registry_path),
                "included_rows_verified": included,
                "excluded_rows_quarantined": excluded,
            }
        )

    serving_path = root / "outputs" / "SERVING_FAILURES.json"
    serving = json.loads(serving_path.read_text())
    if serving.get("schema_version") != "hedgemony-serving-failures-v1":
        raise AssertionError("unsupported serving-failure schema")
    for failure in serving["failures"]:
        result_dir = root / failure["result_dir"]
        results_path = result_dir / "results.jsonl"
        rows = _load_rows(results_path) if results_path.exists() else []
        if rows or failure["rows_returned"] != 0:
            raise AssertionError(
                f"score-bearing serving failure {failure['attempt_id']}"
            )

    summary_reports = []
    for registry_name, track, summary_json, summary_markdown in REGISTRY_SUMMARIES:
        registry = json.loads((root / "outputs" / registry_name).read_text())
        runs = _included_runs(registry, track)
        rebuilt = _rebuild_summary(root, runs)
        summary_json_path = root / summary_json
        if json.loads(summary_json_path.read_text()) != rebuilt:
            raise AssertionError(f"stale generated analysis: {summary_json}")
        summary_markdown_path = root / summary_markdown
        from .analysis import render_markdown

        if (
            summary_markdown_path.read_text()
            != render_markdown(rebuilt).rstrip() + "\n"
        ):
            raise AssertionError(f"stale generated report: {summary_markdown}")
        summary_reports.append(
            {
                "registry": registry_name,
                "track": track,
                "included_conditions": len(runs),
                "summary_json_sha256": _sha256(summary_json_path),
                "summary_markdown_sha256": _sha256(summary_markdown_path),
            }
        )

    local_registry_path = root / "outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json"
    local_registry = json.loads(local_registry_path.read_text())
    rebuilt_local_registry = build_local_challenge_registry(root)
    if local_registry != rebuilt_local_registry:
        raise AssertionError("stale local challenge run registry")
    rebuilt_local_summary = build_local_challenge_summary(root, local_registry)
    local_summary_path = root / "results/local-challenge-v1/summary.json"
    local_markdown_path = root / "results/local-challenge-v1/summary.md"
    if json.loads(local_summary_path.read_text()) != rebuilt_local_summary:
        raise AssertionError("stale generated analysis: local challenge summary")
    if local_markdown_path.read_text() != render_local_challenge_markdown(
        rebuilt_local_summary
    ):
        raise AssertionError("stale generated report: local challenge summary")
    summary_reports.append(
        {
            "registry": "LOCAL_CHALLENGE_RUN_REGISTRY.json",
            "track": "local-challenge-v1",
            "included_conditions": len(local_registry["runs"]),
            "summary_json_sha256": _sha256(local_summary_path),
            "summary_markdown_sha256": _sha256(local_markdown_path),
        }
    )

    frontier_summary_path = root / "results/frontier-openai-heldout-v2/summary.json"
    frontier_markdown_path = root / "results/frontier-openai-heldout-v2/summary.md"
    frontier_receipt_path = root / "outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json"
    frontier_summary = json.loads(frontier_summary_path.read_text())
    frontier_receipt = json.loads(frontier_receipt_path.read_text())
    if frontier_receipt != public_receipt(frontier_summary):
        raise AssertionError("frontier held-out receipt differs from audited summary")
    if frontier_markdown_path.read_text() != render_frontier_markdown(frontier_summary):
        raise AssertionError("stale frontier held-out Markdown report")

    privacy_path = root / "PRIVACY_AUDIT.json"
    privacy_report = json.loads(privacy_path.read_text())
    regenerated_privacy = build_privacy_audit(root)
    if privacy_report != regenerated_privacy or not privacy_report["passed"]:
        raise AssertionError("stale or failing privacy audit")

    naming_path = root / "NAMING_AUDIT.json"
    naming_report = json.loads(naming_path.read_text())
    regenerated_naming = build_naming_audit(root)
    if (
        naming_report != regenerated_naming
        or not naming_report["technical_audit_passed"]
    ):
        raise AssertionError("stale or failing naming audit")

    rehearsal_path = root / "EXTERNAL_VALIDATION_REHEARSAL.json"
    rehearsal_report = json.loads(rehearsal_path.read_text())
    regenerated_rehearsal = build_external_validation_rehearsal()
    if (
        rehearsal_report != regenerated_rehearsal
        or not rehearsal_report["rehearsal_passed"]
    ):
        raise AssertionError("stale or failing external-validation rehearsal")

    external_contract_path = root / "EXTERNAL_VALIDATION_CONTRACT.json"
    external_contract = json.loads(external_contract_path.read_text())
    if (
        external_contract != build_external_validation_contract()
        or external_contract["status"] != "frozen-uncollected"
    ):
        raise AssertionError("stale or failing external-validation contract")

    governance_path = root / "HUMAN_GOVERNANCE_AUDIT.json"
    governance_report = json.loads(governance_path.read_text())
    if (
        governance_report != build_governance_audit()
        or not governance_report["audit_passed"]
    ):
        raise AssertionError("stale or failing human-governance audit")

    return {
        "schema_version": "hedgemony-release-audit-v2",
        "protocol": {
            "core": recorded_manifest["core_protocol_version"],
            "campaign": recorded_manifest["campaign_protocol_version"],
            "root_sha256": recorded_manifest["root_sha256"],
            "counts": recorded_manifest["counts"],
        },
        "raw_run_integrity": {
            "verified": True,
            "included_rows": total_included_rows,
            "excluded_rows_quarantined": total_excluded_rows,
            "score_rows_recomputed": total_recomputed_rows,
            "registries": registry_reports,
        },
        "implementation_integrity": _implementation_receipt(root),
        "construct_validity_v2_integrity": {
            "verified": True,
            "tasks": sum(
                condition["tasks"]
                for condition in recorded_construct_v2["prompt_conditions"]
            ),
            "shortcut_policies": len(
                recorded_construct_v2["challenge_suite"]["observed"][
                    "mean_shortcut_policy_scores"
                ]
            ),
            "report_sha256": _sha256(construct_v2_path),
        },
        "construct_v2_run_contract_integrity": {
            "verified": True,
            "status": construct_run_contract["status"],
            "attempts": construct_run_contract["execution"]["total_attempts"],
            "worst_case_cost_usd": construct_run_contract["cost_controls"][
                "total_worst_case_usd"
            ],
            "contract_sha256": _sha256(construct_run_contract_path),
        },
        "construct_v2_results_integrity": construct_v2_result,
        "reasoning_budget_contract_integrity": {
            "verified": True,
            "status": reasoning_budget_contract["status"],
            "attempts": reasoning_budget_contract["factorial"]["total_attempts"],
            "preflight_ceiling_usd": reasoning_budget_contract["cost_controls"][
                "preflight_ceiling_usd"
            ],
            "required_authorization_usd": reasoning_budget_contract["cost_controls"][
                "hard_authorization_usd"
            ],
            "contract_sha256": _sha256(reasoning_budget_path),
        },
        "reasoning_mechanism_results_integrity": reasoning_mechanism_result,
        "privacy_integrity": {
            "verified": True,
            "files_scanned": privacy_report["files_scanned"],
            "findings": len(privacy_report["findings"]),
            "report_sha256": _sha256(privacy_path),
        },
        "naming_integrity": {
            "verified": True,
            "technical_audit_passed": naming_report["technical_audit_passed"],
            "release_name_gate_closed": naming_report["release_name_gate_closed"],
            "public_brand_files": naming_report["impact"]["public_brand_copy"]["files"],
            "report_sha256": _sha256(naming_path),
        },
        "external_validation_rehearsal_integrity": {
            "verified": True,
            "status": rehearsal_report["status"],
            "synthetic_participants": rehearsal_report["human_pipeline"][
                "synthetic_participants_created"
            ],
            "external_validation_gate_closed": rehearsal_report["evidence_guardrails"][
                "external_validation_gate_closed"
            ],
            "external_people_contacted": rehearsal_report["evidence_guardrails"][
                "external_people_contacted"
            ],
            "report_sha256": _sha256(rehearsal_path),
        },
        "external_validation_contract_integrity": {
            "verified": True,
            "status": external_contract["status"],
            "human_confirmatory_minimum": external_contract["human_baseline"][
                "confirmatory_minimum_by_cohort"
            ],
            "practitioner_minimum": external_contract["practitioner_panel"][
                "minimum_unique_reviewers"
            ],
            "contract_root_sha256": external_contract["contract_root_sha256"],
            "report_sha256": _sha256(external_contract_path),
        },
        "human_governance_integrity": {
            "verified": True,
            "governance_gate_closed": governance_report["governance_gate_closed"],
            "external_recruitment_authorized": governance_report[
                "external_recruitment_authorized"
            ],
            "legal_or_irb_determination_made_by_codex": governance_report[
                "legal_or_irb_determination_made_by_codex"
            ],
            "report_sha256": _sha256(governance_path),
        },
        "zero_row_serving_failures": {
            "verified": True,
            "attempts": len(serving["failures"]),
            "ledger_sha256": _sha256(serving_path),
        },
        "generated_analysis_integrity": {
            "verified": True,
            "summaries": summary_reports,
        },
        "frontier_heldout_results_integrity": {
            "verified": True,
            "rows_audited_from_private_receipt": frontier_receipt["rows_verified"],
            "score_rows_recomputed_at_freeze": frontier_receipt[
                "score_rows_recomputed"
            ],
            "summary_json_sha256": _sha256(frontier_summary_path),
            "summary_markdown_sha256": _sha256(frontier_markdown_path),
            "run_receipt_sha256": _sha256(frontier_receipt_path),
            "raw_results_withheld": True,
        },
    }
