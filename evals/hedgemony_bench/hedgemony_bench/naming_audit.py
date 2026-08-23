"""Deterministic naming-risk and rename-impact audit for public release."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re
from typing import Any

from .privacy_audit import TEXT_SUFFIXES, _public_files


EXCLUDED_FILES = {"NAMING_AUDIT.json"}
PUBLIC_BRAND = re.compile(r"Strategic Hedge Bench|STRATEGIC HEDGE BENCH")
LEGACY_PROJECT_BRAND = re.compile(r"HedgemonyBench|HEDGEMONYBENCH")
TECHNICAL_IDENTIFIER = re.compile(
    r"hedgemony[-_]bench|@hedgemony/|github\.com/mfflanag1/hedgemony",
    re.IGNORECASE,
)
LINEAGE_REFERENCE = re.compile(
    r"(?:RAND(?:'s)?(?: classic)? Hedgemony|classic Hedgemony)", re.IGNORECASE
)
FORBIDDEN_PUBLIC_CLAIMS = {
    "official_rand_evaluation": re.compile(
        r"official RAND (?:evaluation|benchmark)", re.I
    ),
    "rand_approved": re.compile(r"RAND[- ]approved", re.I),
    "rand_endorsed": re.compile(r"RAND[- ]endorsed", re.I),
    "rand_partnership": re.compile(
        r"(?:developed|built) (?:with|in partnership with) RAND", re.I
    ),
}
IMMUTABLE_PARTS = {"outputs", "results", "superseded"}
IMMUTABLE_NAME_FRAGMENTS = ("_COMMITMENT.json", "_CONTRACT.json", "_AUDIT.json")

OFFICIAL_SOURCES = [
    {
        "url": "https://www.rand.org/pubs/tools/TL301.html",
        "observation": (
            "RAND identifies Hedgemony as a 2020 RAND tool and wargame, offers "
            "physical copies for purchase, and marks the publication copyright RAND."
        ),
    },
    {
        "url": "https://www.rand.org/about/publishing/permissions.html",
        "observation": (
            "RAND allows direct text links to its documents without written permission "
            "but requires written permission to reproduce or reuse its publications."
        ),
    },
    {
        "url": "https://www.uspto.gov/trademarks/search/likelihood-confusion",
        "observation": (
            "USPTO guidance says marks need not be identical; similarity in sound, "
            "appearance, meaning, or commercial impression can matter."
        ),
    },
    {
        "url": (
            "https://www.uspto.gov/trademarks/search/"
            "comprehensive-clearance-search-similar-trademarks"
        ),
        "observation": (
            "USPTO guidance recommends federal, state, domain, international, and "
            "internet searches because common-law use can matter."
        ),
    },
]


def _category(relative: str) -> str:
    path = Path(relative)
    if any(part in IMMUTABLE_PARTS for part in path.parts) or path.name.endswith(
        IMMUTABLE_NAME_FRAGMENTS
    ):
        return "immutable_evidence_or_protocol"
    if relative.startswith("web/apps/frontend/src/app/bench/"):
        return "public_brand_copy"
    if relative == ".github/workflows/hedgemony-bench.yml":
        return "public_brand_copy"
    if relative.startswith("evals/hedgemony_bench/submission/"):
        return "public_brand_copy"
    if path.parent.as_posix() == "evals/hedgemony_bench" and path.suffix == ".md":
        return "public_brand_copy"
    return "technical_identifier_surface"


def _path_root(rows: list[dict[str, Any]]) -> str:
    encoded = "\n".join(item["path"] for item in rows).encode()
    return sha256(encoded).hexdigest()


def build_naming_audit(package_root: str | Path) -> dict[str, Any]:
    root = Path(package_root).resolve()
    repo_root = root.parents[1]
    brand_rows: dict[str, list[dict[str, Any]]] = {
        "public_brand_copy": [],
        "immutable_evidence_or_protocol": [],
        "technical_identifier_surface": [],
    }
    legacy_brand_rows: dict[str, list[dict[str, Any]]] = {
        "public_brand_copy": [],
        "immutable_evidence_or_protocol": [],
        "technical_identifier_surface": [],
    }
    technical_rows: list[dict[str, Any]] = []
    lineage_rows: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []

    files = [path for path in _public_files(root) if path.name not in EXCLUDED_FILES]
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(errors="replace")
        relative = path.relative_to(repo_root).as_posix()
        category = _category(relative)
        brand_count = len(PUBLIC_BRAND.findall(text))
        if brand_count:
            brand_rows[category].append({"path": relative, "occurrences": brand_count})
        legacy_brand_count = len(LEGACY_PROJECT_BRAND.findall(text))
        if legacy_brand_count:
            legacy_brand_rows[category].append(
                {"path": relative, "occurrences": legacy_brand_count}
            )
            if category == "public_brand_copy":
                findings.append(
                    {
                        "rule": "legacy_brand_in_reader_facing_copy",
                        "path": relative,
                        "occurrences": legacy_brand_count,
                    }
                )
        technical_count = len(TECHNICAL_IDENTIFIER.findall(text))
        if technical_count:
            technical_rows.append({"path": relative, "occurrences": technical_count})
        lineage_count = len(LINEAGE_REFERENCE.findall(text))
        if lineage_count:
            lineage_rows.append({"path": relative, "occurrences": lineage_count})
        if category != "public_brand_copy":
            continue
        for rule, pattern in FORBIDDEN_PUBLIC_CLAIMS.items():
            for match in pattern.finditer(text):
                findings.append(
                    {
                        "rule": rule,
                        "path": relative,
                        "line": text.count("\n", 0, match.start()) + 1,
                    }
                )

    for rows in [
        *brand_rows.values(),
        *legacy_brand_rows.values(),
        technical_rows,
        lineage_rows,
    ]:
        rows.sort(key=lambda item: item["path"])

    required_notices = {
        "microsite_original_materials_and_no_components": (
            "Original evaluation materials inspired by the publicly described strategic "
            "structure of RAND Hedgemony. No physical-game components are reproduced."
            in (repo_root / "web/apps/frontend/src/app/bench/page.tsx").read_text()
        ),
        "readme_original_materials_boundary": (
            "The scenarios, action menus, latent worlds, and scoring rules here are "
            "newly authored for this benchmark." in (root / "README.md").read_text()
        ),
        "essay_no_endorsement_boundary": (
            "It does not reproduce RAND's physical components or claim RAND endorsement."
            in (root / "submission/ESSAY.md").read_text()
        ),
    }
    for notice, present in required_notices.items():
        if not present:
            findings.append({"rule": "missing_required_notice", "notice": notice})

    def summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "files": len(rows),
            "occurrences": sum(item["occurrences"] for item in rows),
            "path_manifest_sha256": _path_root(rows),
            "manifest": rows,
        }

    return {
        "schema_version": "hedgemony-naming-audit-v2",
        "observed_date": "2026-08-23",
        "decision": {
            "status": "public-brand-renamed",
            "public_name": "Strategic Hedge Bench",
            "public_brand_rename_complete": True,
            "legal_clearance_asserted": False,
            "legal_opinion_provided": False,
            "federal_registration_conclusion": "not asserted",
        },
        "official_source_evidence": OFFICIAL_SOURCES,
        "rename_policy": {
            "public_brand_copy": "use Strategic Hedge Bench and reject the former brand",
            "immutable_evidence_or_protocol": (
                "retain as disclosed legacy identifiers; never rewrite frozen evidence"
            ),
            "technical_identifier_surface": (
                "retain for compatibility in the first public release, then migrate only "
                "under a versioned protocol"
            ),
            "lineage_reference": (
                "retain one factual, linked attribution with an explicit non-endorsement "
                "and original-materials boundary"
            ),
        },
        "impact": {
            **{name: summary(rows) for name, rows in brand_rows.items()},
            "legacy_brand": {
                name: summary(rows) for name, rows in legacy_brand_rows.items()
            },
            "technical_identifiers": summary(technical_rows),
            "lineage_references": summary(lineage_rows),
        },
        "required_notices": required_notices,
        "findings": findings,
        "technical_audit_passed": not findings,
        "release_name_gate_closed": not findings
        and not legacy_brand_rows["public_brand_copy"]
        and bool(brand_rows["public_brand_copy"]),
    }
