"""Offline-verifiable manifest for the exact public release delta."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any


PUBLICATION_PREFLIGHT_SCHEMA = "hedgemony-publication-preflight-v1"


def _git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def _git_bytes(repo_root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=repo_root, check=True, capture_output=True
    )
    return result.stdout


def _category(path: str) -> str | None:
    if path == ".gitignore":
        return "repository_hygiene"
    if path == ".github/workflows/hedgemony-bench.yml" or path == "web/vercel.json":
        return "release_infrastructure"
    if path.startswith("evals/hedgemony_bench/"):
        return "benchmark_package"
    if path.startswith("web/apps/frontend/src/app/bench/"):
        return "microsite"
    return None


def _tree_blobs(repo_root: Path, commit: str) -> dict[str, dict[str, Any]]:
    blobs: dict[str, dict[str, Any]] = {}
    for line in _git(repo_root, "ls-tree", "-rl", commit).splitlines():
        left, path = line.split("\t", 1)
        mode, object_type, sha, size_value = left.split(None, 3)
        if object_type == "blob":
            blobs[path] = {
                "mode": mode,
                "blob_sha": sha,
                "bytes": int(size_value),
            }
    return blobs


def _json_at(repo_root: Path, commit: str, path: str) -> tuple[dict[str, Any], str]:
    payload = _git_bytes(repo_root, "show", f"{commit}:{path}")
    return json.loads(payload), hashlib.sha256(payload).hexdigest()


def build_publication_preflight(
    repo_root: str | Path,
    *,
    base_ref: str,
    head_ref: str,
    repository_url: str,
    default_branch: str,
    visibility: str,
    release_branch: str,
    release_branch_remote_exists: bool,
    observed_date: str,
) -> dict[str, Any]:
    """Describe and verify the committed delta without reading the worktree."""
    root = Path(repo_root).resolve()
    base_sha = _git(root, "rev-parse", base_ref).strip()
    head_sha = _git(root, "rev-parse", head_ref).strip()
    merge_base = _git(root, "merge-base", base_sha, head_sha).strip()

    statuses: dict[str, str] = {}
    for line in _git(root, "diff", "--name-status", f"{base_sha}..{head_sha}").splitlines():
        parts = line.split("\t")
        statuses[parts[-1]] = parts[0]

    numstat: dict[str, tuple[int, int]] = {}
    for line in _git(root, "diff", "--numstat", f"{base_sha}..{head_sha}").splitlines():
        added_value, deleted_value, path = line.split("\t", 2)
        added = 0 if added_value == "-" else int(added_value)
        deleted = 0 if deleted_value == "-" else int(deleted_value)
        numstat[path] = (added, deleted)

    blobs = _tree_blobs(root, head_sha)
    manifest = []
    for path in sorted(statuses):
        blob = blobs.get(path)
        added, deleted = numstat.get(path, (0, 0))
        manifest.append(
            {
                "path": path,
                "status": statuses[path],
                "category": _category(path),
                "added_lines": added,
                "deleted_lines": deleted,
                "blob_sha": None if blob is None else blob["blob_sha"],
                "bytes": 0 if blob is None else blob["bytes"],
            }
        )

    encoded_manifest = json.dumps(
        manifest, sort_keys=True, separators=(",", ":")
    ).encode()
    unexpected_paths = [item["path"] for item in manifest if item["category"] is None]
    deleted_paths = [
        item["path"] for item in manifest if item["status"].startswith("D")
    ]
    category_counts = {
        category: sum(item["category"] == category for item in manifest)
        for category in (
            "benchmark_package",
            "microsite",
            "release_infrastructure",
            "repository_hygiene",
        )
    }
    largest = sorted(manifest, key=lambda item: (-item["bytes"], item["path"]))[:10]

    privacy, privacy_sha = _json_at(
        root, head_sha, "evals/hedgemony_bench/PRIVACY_AUDIT.json"
    )
    release, release_sha = _json_at(
        root, head_sha, "evals/hedgemony_bench/RELEASE_AUDIT.json"
    )
    privacy_passed = privacy.get("passed") is True and privacy.get("findings") == []
    release_passed = (
        release.get("raw_run_integrity", {}).get("verified") is True
        and release.get("raw_run_integrity", {}).get("score_rows_recomputed") == 2_128
        and release.get("privacy_integrity", {}).get("verified") is True
    )
    scope_passed = (
        merge_base == base_sha
        and not unexpected_paths
        and not deleted_paths
        and all(item["status"] in {"A", "M"} for item in manifest)
    )
    technical_preflight_passed = (
        scope_passed
        and privacy_passed
        and release_passed
        and visibility.upper() == "PUBLIC"
        and default_branch == "main"
        and not release_branch_remote_exists
    )
    return {
        "schema_version": PUBLICATION_PREFLIGHT_SCHEMA,
        "observed_date": observed_date,
        "remote": {
            "repository_url": repository_url,
            "visibility": visibility.upper(),
            "default_branch": default_branch,
            "observed_default_branch_sha": base_sha,
            "release_branch": release_branch,
            "release_branch_remote_exists": release_branch_remote_exists,
        },
        "release_delta": {
            "verified_commit": head_sha,
            "base_is_ancestor": merge_base == base_sha,
            "commits_ahead": int(
                _git(root, "rev-list", "--count", f"{base_sha}..{head_sha}").strip()
            ),
            "changed_files": len(manifest),
            "added_lines": sum(item["added_lines"] for item in manifest),
            "deleted_lines": sum(item["deleted_lines"] for item in manifest),
            "changed_blob_bytes": sum(item["bytes"] for item in manifest),
            "path_manifest_sha256": hashlib.sha256(encoded_manifest).hexdigest(),
            "category_counts": category_counts,
            "unexpected_paths": unexpected_paths,
            "deleted_paths": deleted_paths,
            "largest_changed_files": [
                {"path": item["path"], "bytes": item["bytes"]} for item in largest
            ],
        },
        "integrity": {
            "scope_passed": scope_passed,
            "privacy_audit_passed": privacy_passed,
            "privacy_audit_sha256": privacy_sha,
            "public_tree_content_root_sha256": privacy.get(
                "public_tree_content_root_sha256"
            ),
            "release_audit_passed": release_passed,
            "release_audit_sha256": release_sha,
            "score_rows_recomputed": release.get("raw_run_integrity", {}).get(
                "score_rows_recomputed"
            ),
            "committed_tree_only": True,
            "worktree_changes_cannot_enter_without_a_new_commit_and_preflight": True,
        },
        "actions_performed": {
            "branch_pushed": False,
            "pull_request_opened": False,
            "repository_published": False,
            "microsite_deployed": False,
        },
        "blocking_gates": [
            "explicit publication and deployment approval",
            "owner naming decision or documented clearance",
        ],
        "technical_preflight_passed": technical_preflight_passed,
        "publication_gate_closed": False,
    }
