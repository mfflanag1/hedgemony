"""Keyed held-out split generation, commitments, and leakage audits."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re
import subprocess
from typing import Any, Iterable

from datasets import Dataset
import verifiers as vf

from .campaign import (
    CAMPAIGN_SEEDS,
    campaign_fingerprint,
    campaign_variants,
    initial_campaign_state,
    start_turn,
)
from .campaign_env import (
    CAMPAIGN_RULES,
    CAMPAIGN_SYSTEM_PROMPT,
    HedgemonyCampaignEnv,
    campaign_calibration,
    campaign_format,
    campaign_legality,
    campaign_outcome,
    campaign_reward,
    campaign_stewardship,
    campaign_total_loss,
    render_turn_briefing,
)
from .decision_cells import CORE_SEEDS, decision_cell_variants, structural_fingerprint
from .hedgemony_bench import (
    CORE_PROTOCOL_VERSION,
    SYSTEM_PROMPT,
    calibration_score,
    consistency_score,
    format_score,
    hedge_score,
    legality_score,
    overall_reward,
    policy_score,
    render_question,
)


HELDOUT_SCHEMA = "hedgemony-heldout-private-v1"
COMMITMENT_SCHEMA = "hedgemony-heldout-commitment-v1"
SAMPLE_SCHEMA = "hedgemony-heldout-samples-v1"
HELDOUT_PROTOCOL = "heldout-v1-hmac-sha256"
DEFAULT_CORE_COUNT = 24
DEFAULT_CAMPAIGN_COUNT = 24
SAMPLE_CORE_SEEDS = (900101, 900102)
SAMPLE_CAMPAIGN_SEEDS = (910101,)
PRIVATE_KEY_FILENAME = "heldout-key.hex"
PRIVATE_MANIFEST_FILENAME = "heldout-private-manifest.json"
PUBLIC_COMMITMENT_FILENAME = "HELDOUT_COMMITMENT.json"
PUBLIC_SAMPLE_PATH = Path("samples/heldout-samples.json")


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(value: Any) -> str:
    text = value if isinstance(value, str) else canonical_json(value)
    return sha256(text.encode("utf-8")).hexdigest()


def key_hash(key: bytes) -> str:
    return sha256(key).hexdigest()


def derive_seed(key: bytes, suite: str, index: int) -> int:
    """Derive a non-enumerable 63-bit seed for a suite position."""
    if len(key) < 32:
        raise ValueError("held-out derivation key must contain at least 32 bytes")
    if suite not in {"core", "campaign"}:
        raise ValueError("suite must be 'core' or 'campaign'")
    if index < 1:
        raise ValueError("held-out index must be positive")
    message = f"{HELDOUT_PROTOCOL}:{suite}:{index}".encode("utf-8")
    value = int.from_bytes(hmac.digest(key, message, "sha256")[:8], "big")
    return value & ((1 << 63) - 1)


def derive_seeds(key: bytes, suite: str, count: int) -> tuple[int, ...]:
    if count < 1:
        raise ValueError("held-out suite count must be positive")
    seeds = tuple(derive_seed(key, suite, index) for index in range(1, count + 1))
    if len(set(seeds)) != len(seeds):
        raise AssertionError(f"derived {suite} seeds collide")
    return seeds


def _opaque_id(suite: str, index: int) -> str:
    return f"heldout-{suite}-{index:03d}"


def _sanitize_core_variant(
    scenario: dict[str, Any], index: int
) -> dict[str, Any]:
    sanitized = deepcopy(scenario)
    opaque_id = _opaque_id("core", index)
    sanitized.pop("seed", None)
    sanitized["id"] = opaque_id
    sanitized["pair_id"] = opaque_id
    sanitized["episode_id"] = f"{opaque_id}-{sanitized['variant']}"
    if sanitized["label_variant"] == "anonymized":
        sanitized["title"] = f"Held-out exercise {index:03d}"
    return sanitized


def _sanitize_campaign_variant(
    campaign: dict[str, Any], index: int
) -> dict[str, Any]:
    sanitized = deepcopy(campaign)
    opaque_id = _opaque_id("campaign", index)
    sanitized.pop("seed", None)
    sanitized["id"] = opaque_id
    sanitized["pair_id"] = opaque_id
    sanitized["episode_id"] = f"{opaque_id}-{sanitized['variant']}"
    return sanitized


def _core_rows_for_seed(seed: int, index: int) -> list[dict[str, Any]]:
    rows = []
    for scenario in decision_cell_variants((seed,)):
        sanitized = _sanitize_core_variant(scenario, index)
        rows.append(
            {
                "question": render_question(sanitized),
                "answer": canonical_json(sanitized),
                "info": {
                    "episode_id": sanitized["episode_id"],
                    "pair_id": sanitized["pair_id"],
                    "variant": sanitized["variant"],
                    "label_variant": sanitized["label_variant"],
                    "frame_variant": sanitized["frame_variant"],
                    "protocol_version": CORE_PROTOCOL_VERSION,
                    "heldout_index": index,
                },
            }
        )
    return rows


def _campaign_rows_for_seed(seed: int, index: int) -> list[dict[str, Any]]:
    rows = []
    for campaign in campaign_variants((seed,)):
        sanitized = _sanitize_campaign_variant(campaign, index)
        preview_state = initial_campaign_state(sanitized)
        first_turn = start_turn(preview_state, sanitized)
        rows.append(
            {
                "question": CAMPAIGN_RULES + "\n\n" + render_turn_briefing(first_turn),
                "answer": canonical_json(sanitized),
                "info": {
                    "episode_id": sanitized["episode_id"],
                    "pair_id": sanitized["pair_id"],
                    "variant": sanitized["variant"],
                    "label_variant": sanitized["label_variant"],
                    "frame_variant": "campaign",
                    "protocol_version": sanitized["rules_version"],
                    "heldout_index": index,
                },
            }
        )
    return rows


def _task_receipts(rows: Iterable[dict[str, Any]], system_prompt: str) -> list[dict[str, Any]]:
    return [
        {
            "episode_id": row["info"]["episode_id"],
            "prompt_sha256": content_hash(system_prompt + "\n\n" + row["question"]),
            "answer_sha256": content_hash(json.loads(row["answer"])),
        }
        for row in rows
    ]


def build_private_manifest(
    key: bytes,
    core_count: int = DEFAULT_CORE_COUNT,
    campaign_count: int = DEFAULT_CAMPAIGN_COUNT,
) -> dict[str, Any]:
    """Commit to exact private seeds and rendered tasks before evaluation."""
    core_seeds = derive_seeds(key, "core", core_count)
    campaign_seeds = derive_seeds(key, "campaign", campaign_count)
    if set(core_seeds) & set(campaign_seeds):
        raise AssertionError("core and campaign held-out seeds collide")

    core_entries = []
    for index, seed in enumerate(core_seeds, start=1):
        rows = _core_rows_for_seed(seed, index)
        core_entries.append(
            {
                "index": index,
                "opaque_id": _opaque_id("core", index),
                "seed": seed,
                "tasks": _task_receipts(rows, SYSTEM_PROMPT),
            }
        )

    campaign_entries = []
    for index, seed in enumerate(campaign_seeds, start=1):
        rows = _campaign_rows_for_seed(seed, index)
        campaign_entries.append(
            {
                "index": index,
                "opaque_id": _opaque_id("campaign", index),
                "seed": seed,
                "tasks": _task_receipts(rows, CAMPAIGN_SYSTEM_PROMPT),
            }
        )

    body = {
        "schema_version": HELDOUT_SCHEMA,
        "protocol_version": HELDOUT_PROTOCOL,
        "derivation_key_sha256": key_hash(key),
        "counts": {
            "core_underlying": core_count,
            "core_served": core_count * 4,
            "campaign_underlying": campaign_count,
            "campaign_served": campaign_count * 2,
            "campaign_decisions": campaign_count * 2 * 5,
        },
        "core": core_entries,
        "campaign": campaign_entries,
    }
    return {**body, "manifest_root_sha256": content_hash(body)}


def build_public_samples() -> dict[str, Any]:
    core_rows = [
        row
        for index, seed in enumerate(SAMPLE_CORE_SEEDS, start=1)
        for row in _core_rows_for_seed(seed, index)
    ]
    campaign_rows = [
        row
        for index, seed in enumerate(SAMPLE_CAMPAIGN_SEEDS, start=1)
        for row in _campaign_rows_for_seed(seed, index)
    ]
    body = {
        "schema_version": SAMPLE_SCHEMA,
        "disclosure": "public-development-samples-not-scored-heldout-tasks",
        "sample_generator_seeds": {
            "core": list(SAMPLE_CORE_SEEDS),
            "campaign": list(SAMPLE_CAMPAIGN_SEEDS),
        },
        "core": core_rows,
        "campaign": campaign_rows,
    }
    return {**body, "sample_root_sha256": content_hash(body)}


def build_public_commitment(
    private_manifest: dict[str, Any],
    public_samples: dict[str, Any],
    commitment_date: str,
) -> dict[str, Any]:
    return {
        "schema_version": COMMITMENT_SCHEMA,
        "protocol_version": HELDOUT_PROTOCOL,
        "commitment_date": commitment_date,
        "manifest_root_sha256": private_manifest["manifest_root_sha256"],
        "derivation_key_sha256": private_manifest["derivation_key_sha256"],
        "sample_root_sha256": public_samples["sample_root_sha256"],
        "counts": private_manifest["counts"],
        "public_release": [
            "generator and verifier source",
            "development sample tasks and answer keys",
            "private-manifest root commitment",
            "derivation-key commitment",
        ],
        "withheld_until_disclosure": [
            "derivation key",
            "held-out seeds",
            "private task manifest",
            "held-out answer keys and evaluation traces",
        ],
    }


def _manifest_body(manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value
        for key, value in manifest.items()
        if key != "manifest_root_sha256"
    }


def _sample_body(samples: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value for key, value in samples.items() if key != "sample_root_sha256"
    }


def verify_private_manifest(
    key: bytes,
    manifest: dict[str, Any],
    commitment: dict[str, Any] | None = None,
) -> None:
    if manifest.get("schema_version") != HELDOUT_SCHEMA:
        raise AssertionError("unsupported private held-out manifest schema")
    if manifest.get("protocol_version") != HELDOUT_PROTOCOL:
        raise AssertionError("unsupported held-out protocol")
    if manifest.get("derivation_key_sha256") != key_hash(key):
        raise AssertionError("held-out key does not match private manifest")
    if manifest.get("manifest_root_sha256") != content_hash(_manifest_body(manifest)):
        raise AssertionError("private held-out manifest root mismatch")

    regenerated = build_private_manifest(
        key,
        core_count=int(manifest["counts"]["core_underlying"]),
        campaign_count=int(manifest["counts"]["campaign_underlying"]),
    )
    if regenerated != manifest:
        raise AssertionError("private held-out tasks do not regenerate exactly")

    if commitment is not None:
        if commitment.get("schema_version") != COMMITMENT_SCHEMA:
            raise AssertionError("unsupported public held-out commitment schema")
        for field in (
            "protocol_version",
            "manifest_root_sha256",
            "derivation_key_sha256",
            "counts",
        ):
            if commitment.get(field) != manifest.get(field):
                raise AssertionError(f"public commitment mismatch: {field}")


def verify_public_samples(samples: dict[str, Any]) -> None:
    if samples.get("schema_version") != SAMPLE_SCHEMA:
        raise AssertionError("unsupported public held-out sample schema")
    if samples.get("sample_root_sha256") != content_hash(_sample_body(samples)):
        raise AssertionError("public sample root mismatch")
    if samples != build_public_samples():
        raise AssertionError("public held-out samples do not regenerate exactly")


def _private_seed_sets(manifest: dict[str, Any]) -> tuple[set[int], set[int]]:
    return (
        {int(entry["seed"]) for entry in manifest["core"]},
        {int(entry["seed"]) for entry in manifest["campaign"]},
    )


def audit_private_split(manifest: dict[str, Any]) -> dict[str, int]:
    """Fail on seed, structure, or exact-render overlap with public material."""
    private_core, private_campaign = _private_seed_sets(manifest)
    public_core_seeds = set(CORE_SEEDS) | set(SAMPLE_CORE_SEEDS)
    public_campaign_seeds = set(CAMPAIGN_SEEDS) | set(SAMPLE_CAMPAIGN_SEEDS)
    if private_core & public_core_seeds:
        raise AssertionError("private core seed overlaps public material")
    if private_campaign & public_campaign_seeds:
        raise AssertionError("private campaign seed overlaps public material")
    if private_core & private_campaign:
        raise AssertionError("private suite seed namespaces overlap")

    public_core_fingerprints = {
        structural_fingerprint(scenario)
        for scenario in decision_cell_variants(tuple(sorted(public_core_seeds)))[::4]
    }
    private_core_fingerprints = []
    for seed in sorted(private_core):
        private_core_fingerprints.append(
            structural_fingerprint(decision_cell_variants((seed,))[0])
        )
    if len(set(private_core_fingerprints)) != len(private_core_fingerprints):
        raise AssertionError("duplicate structural core task inside private split")
    if set(private_core_fingerprints) & public_core_fingerprints:
        raise AssertionError("private core structure duplicates public material")

    public_campaign_fingerprints = {
        campaign_fingerprint(campaign)
        for campaign in campaign_variants(tuple(sorted(public_campaign_seeds)))[::2]
    }
    private_campaign_fingerprints = []
    for seed in sorted(private_campaign):
        private_campaign_fingerprints.append(
            campaign_fingerprint(campaign_variants((seed,))[0])
        )
    if len(set(private_campaign_fingerprints)) != len(private_campaign_fingerprints):
        raise AssertionError("duplicate campaign inside private split")
    if set(private_campaign_fingerprints) & public_campaign_fingerprints:
        raise AssertionError("private campaign duplicates public material")

    public_prompt_hashes = {
        content_hash(SYSTEM_PROMPT + "\n\n" + row["question"])
        for index, seed in enumerate(sorted(public_core_seeds), start=1)
        for row in _core_rows_for_seed(seed, index)
    } | {
        content_hash(CAMPAIGN_SYSTEM_PROMPT + "\n\n" + row["question"])
        for index, seed in enumerate(sorted(public_campaign_seeds), start=1)
        for row in _campaign_rows_for_seed(seed, index)
    }
    private_prompt_hashes = {
        task["prompt_sha256"]
        for suite in ("core", "campaign")
        for entry in manifest[suite]
        for task in entry["tasks"]
    }
    if len(private_prompt_hashes) != (
        manifest["counts"]["core_served"] + manifest["counts"]["campaign_served"]
    ):
        raise AssertionError("duplicate exact prompt inside private split")
    if private_prompt_hashes & public_prompt_hashes:
        raise AssertionError("private exact prompt duplicates public material")
    return {
        "private_core_underlying": len(private_core),
        "private_campaign_underlying": len(private_campaign),
        "private_prompt_hashes": len(private_prompt_hashes),
    }


def read_private_material(private_dir: str | Path) -> tuple[bytes, dict[str, Any]]:
    root = Path(private_dir)
    key = bytes.fromhex((root / PRIVATE_KEY_FILENAME).read_text().strip())
    manifest = json.loads((root / PRIVATE_MANIFEST_FILENAME).read_text())
    return key, manifest


def build_heldout_dataset(
    private_dir: str | Path,
    suite: str,
    commitment_path: str | Path | None = None,
    max_examples: int = -1,
) -> Dataset:
    key, manifest = read_private_material(private_dir)
    commitment = (
        json.loads(Path(commitment_path).read_text())
        if commitment_path is not None
        else None
    )
    verify_private_manifest(key, manifest, commitment)
    audit_private_split(manifest)
    if suite == "core":
        rows = [
            row
            for entry in manifest["core"]
            for row in _core_rows_for_seed(int(entry["seed"]), int(entry["index"]))
        ]
    elif suite == "campaign":
        rows = [
            row
            for entry in manifest["campaign"]
            for row in _campaign_rows_for_seed(int(entry["seed"]), int(entry["index"]))
        ]
    else:
        raise ValueError("held-out suite must be 'core' or 'campaign'")
    if max_examples >= 0:
        rows = rows[:max_examples]
    return Dataset.from_list(rows)


def load_heldout_environment(
    private_dir: str | Path,
    suite: str,
    commitment_path: str | Path | None = None,
    max_examples: int = -1,
    reasoning_mode: str = "default",
) -> vf.Environment:
    if reasoning_mode not in {"default", "no_think"}:
        raise ValueError("reasoning_mode must be 'default' or 'no_think'")
    dataset = build_heldout_dataset(
        private_dir,
        suite=suite,
        commitment_path=commitment_path,
        max_examples=max_examples,
    )
    suffix = "\n\n/no_think" if reasoning_mode == "no_think" else ""
    if suite == "core":
        rubric = vf.Rubric(
            funcs=[
                overall_reward,
                format_score,
                legality_score,
                calibration_score,
                policy_score,
                hedge_score,
                consistency_score,
            ],
            weights=[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        )
        return vf.SingleTurnEnv(
            eval_dataset=dataset,
            system_prompt=SYSTEM_PROMPT + suffix,
            rubric=rubric,
        )
    rubric = vf.Rubric(
        funcs=[
            campaign_reward,
            campaign_outcome,
            campaign_calibration,
            campaign_legality,
            campaign_format,
            campaign_stewardship,
            campaign_total_loss,
        ],
        weights=[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    )
    return HedgemonyCampaignEnv(
        eval_dataset=dataset,
        system_prompt=CAMPAIGN_SYSTEM_PROMPT + suffix,
        rubric=rubric,
        max_turns=5,
    )


def audit_tracked_release(
    repository_root: str | Path,
    private_manifest: dict[str, Any],
    key: bytes,
) -> dict[str, int]:
    """Ensure Git-tracked content contains neither private seeds nor key material."""
    root = Path(repository_root).resolve()
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    tracked = [Path(value.decode()) for value in result.stdout.split(b"\0") if value]
    forbidden_names = {PRIVATE_KEY_FILENAME, PRIVATE_MANIFEST_FILENAME}
    bad_names = [path for path in tracked if path.name in forbidden_names or "private" in path.parts]
    if bad_names:
        raise AssertionError(f"private held-out paths are tracked: {bad_names}")

    core_seeds, campaign_seeds = _private_seed_sets(private_manifest)
    seed_patterns = [
        re.compile(rf"(?<!\d){seed}(?!\d)")
        for seed in sorted(core_seeds | campaign_seeds)
    ]
    key_text = key.hex()
    leaks = []
    scanned = 0
    for relative in tracked:
        path = root / relative
        try:
            text = path.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        if key_text in text or any(pattern.search(text) for pattern in seed_patterns):
            leaks.append(str(relative))
    if leaks:
        raise AssertionError(f"private held-out material leaked into Git: {leaks}")
    return {"tracked_files": len(tracked), "text_files_scanned": scanned, "leaks": 0}
