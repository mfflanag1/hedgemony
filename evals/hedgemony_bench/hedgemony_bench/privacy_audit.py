"""Deterministic public-release privacy and secret scan."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re
import subprocess
from typing import Any


EXCLUDED_PARTS = {
    ".git",
    ".pytest_cache",
    "__pycache__",
    "node_modules",
}
EXCLUDED_FILES = {"PRIVACY_AUDIT.json", "RELEASE_AUDIT.json"}
CONTENT_SCAN_EXCLUSIONS = {
    "evals/hedgemony_bench/hedgemony_bench/privacy_audit.py",
    "evals/hedgemony_bench/scripts/privacy_audit.py",
}
TEXT_SUFFIXES = {
    ".css",
    ".html",
    ".js",
    ".json",
    ".jsonl",
    ".md",
    ".mjs",
    ".py",
    ".svg",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}
SECRET_PATTERNS = {
    "openai_or_provider_secret": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private_key_block": re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    ),
    "assigned_api_key": re.compile(
        r"\b(?:OPENAI|ANTHROPIC|GOOGLE|GEMINI)_API_KEY\s*=\s*['\"]?[A-Za-z0-9_-]{16,}"
    ),
}
PERSONAL_PATTERNS = {
    "email_address": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "local_user_path": re.compile(r"/(?:Users|home)/[^/\s]+/"),
    "temporary_private_path": re.compile(r"/private/tmp/"),
}


def _public_files(package_root: Path) -> list[Path]:
    repo_root = package_root.parents[1]
    result = subprocess.run(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            "evals/hedgemony_bench",
            "web/apps/frontend/src/app/bench",
            "web/vercel.json",
            ".github/workflows/hedgemony-bench.yml",
        ],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    files = []
    for relative in result.stdout.splitlines():
        path = repo_root / relative
        if not path.is_file() or path.name in EXCLUDED_FILES:
            continue
        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        files.append(path)
    return sorted(set(files))


def build_privacy_audit(package_root: str | Path) -> dict[str, Any]:
    root = Path(package_root).resolve()
    repo_root = root.parents[1]
    files = _public_files(root)
    findings: list[dict[str, Any]] = []
    text_files = 0
    binary_files = 0
    total_bytes = 0
    largest_path = ""
    largest_bytes = 0
    digest = sha256()
    for path in files:
        data = path.read_bytes()
        total_bytes += len(data)
        relative = str(path.relative_to(repo_root))
        digest.update(relative.encode())
        digest.update(b"\0")
        digest.update(sha256(data).digest())
        if len(data) > largest_bytes:
            largest_path = relative
            largest_bytes = len(data)
        if len(data) > 10_000_000:
            findings.append(
                {"rule": "oversized_public_artifact", "path": relative}
            )
        if path.suffix.lower() not in TEXT_SUFFIXES:
            binary_files += 1
            continue
        if relative in CONTENT_SCAN_EXCLUSIONS:
            continue
        text_files += 1
        text = data.decode("utf-8", errors="replace")
        for rule, pattern in {**SECRET_PATTERNS, **PERSONAL_PATTERNS}.items():
            for match in pattern.finditer(text):
                findings.append(
                    {
                        "rule": rule,
                        "path": relative,
                        "line": text.count("\n", 0, match.start()) + 1,
                    }
                )

    return {
        "schema_version": "hedgemony-privacy-audit-v1",
        "scope": [
            "evals/hedgemony_bench",
            "web/apps/frontend/src/app/bench",
            "web/vercel.json",
            ".github/workflows/hedgemony-bench.yml",
        ],
        "exclusions": sorted(EXCLUDED_FILES),
        "content_scan_exclusions": sorted(CONTENT_SCAN_EXCLUSIONS),
        "checks": {
            "secret_patterns": sorted(SECRET_PATTERNS),
            "personal_data_patterns": sorted(PERSONAL_PATTERNS),
            "maximum_public_file_bytes": 10_000_000,
            "human_and_expert_packet_blinding": (
                "covered by test_human_baseline.py and test_expert_review.py"
            ),
            "private_heldout_material": "outside scanned public roots by design",
        },
        "files_scanned": len(files),
        "text_files_scanned": text_files,
        "binary_files_hashed": binary_files,
        "total_bytes_scanned": total_bytes,
        "largest_file": {"path": largest_path, "bytes": largest_bytes},
        "public_tree_content_root_sha256": digest.hexdigest(),
        "findings": findings,
        "passed": not findings,
    }
