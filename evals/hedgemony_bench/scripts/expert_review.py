"""Create and validate outcome-blinded external-review packets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hedgemony_bench.expert_review import (
    make_expert_review_packet,
    validate_expert_review,
)


def _read(path: str) -> dict:
    return json.loads(Path(path).read_text())


def _write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def create_packet(args: argparse.Namespace) -> None:
    packet, key, form = make_expert_review_packet(args.reviewer_code)
    output_dir = Path(args.output_dir)
    _write(output_dir / "review-packet.json", packet)
    _write(output_dir / "assignment-key.json", key)
    _write(output_dir / "review-form.json", form)
    print(output_dir / "review-packet.json")


def validate_packet(args: argparse.Namespace) -> None:
    summary = validate_expert_review(
        _read(args.packet), _read(args.key), _read(args.form)
    )
    _write(Path(args.output), summary)
    print(args.output)


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create")
    create.add_argument("--reviewer-code", required=True)
    create.add_argument("--output-dir", required=True)
    create.set_defaults(func=create_packet)

    validate = commands.add_parser("validate")
    validate.add_argument("--packet", required=True)
    validate.add_argument("--key", required=True)
    validate.add_argument("--form", required=True)
    validate.add_argument("--output", required=True)
    validate.set_defaults(func=validate_packet)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
