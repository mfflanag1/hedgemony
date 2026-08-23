"""Initialize and verify Strategic Hedge Bench held-out material without printing secrets."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import secrets

from hedgemony_bench.heldout import (
    PRIVATE_KEY_FILENAME,
    PRIVATE_MANIFEST_FILENAME,
    PUBLIC_COMMITMENT_FILENAME,
    PUBLIC_SAMPLE_PATH,
    audit_private_split,
    audit_tracked_release,
    build_private_manifest,
    build_public_commitment,
    build_public_samples,
    read_private_material,
    verify_private_manifest,
    verify_public_samples,
)


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def initialize(private_dir: Path, package_root: Path) -> None:
    key_path = private_dir / PRIVATE_KEY_FILENAME
    manifest_path = private_dir / PRIVATE_MANIFEST_FILENAME
    if key_path.exists() or manifest_path.exists():
        raise SystemExit("refusing to overwrite existing held-out private material")

    key = secrets.token_bytes(32)
    manifest = build_private_manifest(key)
    samples = build_public_samples()
    commitment = build_public_commitment(manifest, samples, date.today().isoformat())
    audit_private_split(manifest)

    private_dir.mkdir(parents=True, exist_ok=True)
    key_path.write_text(key.hex() + "\n")
    key_path.chmod(0o600)
    _write_json(manifest_path, manifest)
    manifest_path.chmod(0o600)
    _write_json(package_root / PUBLIC_SAMPLE_PATH, samples)
    _write_json(package_root / PUBLIC_COMMITMENT_FILENAME, commitment)
    print(f"initialized private material at {private_dir}")
    print(f"public commitment root: {commitment['manifest_root_sha256']}")


def verify(private_dir: Path, package_root: Path, repository_root: Path | None) -> None:
    key, manifest = read_private_material(private_dir)
    commitment = json.loads((package_root / PUBLIC_COMMITMENT_FILENAME).read_text())
    samples = json.loads((package_root / PUBLIC_SAMPLE_PATH).read_text())
    verify_private_manifest(key, manifest, commitment)
    verify_public_samples(samples)
    if commitment["sample_root_sha256"] != samples["sample_root_sha256"]:
        raise AssertionError("public commitment does not match public samples")
    split = audit_private_split(manifest)
    if repository_root is not None:
        audit_tracked_release(repository_root, manifest, key)
    print(
        "verified held-out split: "
        f"{split['private_core_underlying']} core and "
        f"{split['private_campaign_underlying']} campaign seeds"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "verify", "audit-release"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--private-dir", type=Path, required=True)
        sub.add_argument("--package-root", type=Path, default=Path("evals/hedgemony_bench"))
        if command == "audit-release":
            sub.add_argument("--repository-root", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init":
        initialize(args.private_dir, args.package_root)
    else:
        verify(
            args.private_dir,
            args.package_root,
            getattr(args, "repository_root", None),
        )


if __name__ == "__main__":
    main()
