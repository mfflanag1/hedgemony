"""Build or verify the committed publication-delta manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.publication_preflight import build_publication_preflight


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--base-ref")
    parser.add_argument("--head-ref", default="HEAD")
    parser.add_argument("--repository-url")
    parser.add_argument("--default-branch")
    parser.add_argument("--visibility")
    parser.add_argument("--release-branch")
    parser.add_argument("--release-branch-remote-exists", action="store_true")
    parser.add_argument("--observed-date")
    parser.add_argument("--output", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    output = Path(args.output)
    if args.check:
        recorded = json.loads(output.read_text())
        remote = recorded["remote"]
        rebuilt = build_publication_preflight(
            args.repo_root,
            base_ref=remote["observed_default_branch_sha"],
            head_ref=recorded["release_delta"]["verified_commit"],
            repository_url=remote["repository_url"],
            default_branch=remote["default_branch"],
            visibility=remote["visibility"],
            release_branch=remote["release_branch"],
            release_branch_remote_exists=remote["release_branch_remote_exists"],
            observed_date=recorded["observed_date"],
        )
        if rebuilt != recorded:
            raise SystemExit("publication preflight does not rebuild exactly")
        print(f"publication preflight verified: {output}")
        return

    required = {
        "--base-ref": args.base_ref,
        "--repository-url": args.repository_url,
        "--default-branch": args.default_branch,
        "--visibility": args.visibility,
        "--release-branch": args.release_branch,
        "--observed-date": args.observed_date,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        parser.error("missing generation arguments: " + ", ".join(missing))
    report = build_publication_preflight(
        args.repo_root,
        base_ref=args.base_ref,
        head_ref=args.head_ref,
        repository_url=args.repository_url,
        default_branch=args.default_branch,
        visibility=args.visibility,
        release_branch=args.release_branch,
        release_branch_remote_exists=args.release_branch_remote_exists,
        observed_date=args.observed_date,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"wrote publication preflight: {output}")


if __name__ == "__main__":
    main()
