"""Create, collect, and score blinded human-baseline packets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

from hedgemony_bench.human_baseline import (
    HUMAN_COHORTS,
    HUMAN_EXPERTISE_CATEGORIES,
    make_confirmatory_batch,
    make_human_packet,
    response_template,
    score_human_responses,
    summarize_human_results,
)
from hedgemony_bench.human_governance import (
    PARTICIPANT_INFORMATION,
    validate_governance,
)


def _read(path: str) -> dict:
    return json.loads(Path(path).read_text())


def _write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def _select(prompt: str, choices: tuple[str, ...]) -> str:
    print(prompt)
    for index, choice in enumerate(choices, start=1):
        print(f"  {index}. {choice}")
    while True:
        raw = input("> ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(choices):
            return choices[int(raw) - 1]
        print(f"Enter a number from 1 to {len(choices)}.")


def _yes_no(prompt: str) -> bool:
    while True:
        raw = input(f"{prompt} [yes/no]: ").strip().lower()
        if raw in {"yes", "y"}:
            return True
        if raw in {"no", "n"}:
            return False
        print("Enter yes or no.")


def create_packet(args: argparse.Namespace) -> None:
    packet, key = make_human_packet(args.participant_code, args.assignment_block)
    output_dir = Path(args.output_dir)
    _write(output_dir / "packet.json", packet)
    _write(output_dir / "assignment-key.json", key)
    _write(output_dir / "responses.json", response_template(packet))
    print(output_dir / "packet.json")


def create_batch(args: argparse.Namespace) -> None:
    batch = make_confirmatory_batch(args.participant_prefix)
    output_dir = Path(args.output_dir)
    public_root = output_dir / "participant-packets"
    key_root = output_dir / "private-keys"
    manifest_assignments = []
    for assignment in batch["assignments"]:
        code = assignment["participant_code"]
        public_dir = public_root / code
        private_dir = key_root / code
        _write(public_dir / "packet.json", assignment["packet"])
        _write(public_dir / "responses.json", assignment["response_template"])
        _write(private_dir / "assignment-key.json", assignment["assignment_key"])
        manifest_assignments.append(
            {
                key: assignment[key]
                for key in (
                    "participant_code",
                    "participant_id",
                    "cohort",
                    "assignment_block",
                )
            }
        )
    manifest = {key: value for key, value in batch.items() if key != "assignments"}
    manifest["assignments"] = manifest_assignments
    _write(output_dir / "private-assignment-manifest.json", manifest)
    print(output_dir / "private-assignment-manifest.json")


def collect_responses(args: argparse.Namespace) -> None:
    packet = _read(args.packet)
    governance = validate_governance(_read(args.governance))
    print("\nPARTICIPANT INFORMATION")
    for field, value in PARTICIPANT_INFORMATION.items():
        if field != "version":
            print(f"{field.replace('_', ' ').title()}: {value}")
    if not _yes_no(
        "Do you consent to participate and to publication of the deidentified data described above?"
    ):
        raise SystemExit("consent declined; no decisions were collected")
    print(packet["instructions"])
    print("\nThis is a synthetic decision exercise, not a forecast of real conflict.")
    print(
        "Do not enter names, employers, contact details, classified material, or other personal information."
    )
    cohort = _select("Select the preregistered cohort:", HUMAN_COHORTS)
    expertise_category = _select(
        "Select one coarse expertise category:", HUMAN_EXPERTISE_CATEGORIES
    )
    attestations = {
        "informed_consent_and_deidentified_publication": True,
        "adult_and_voluntary": _yes_no(
            "Are you an adult participating voluntarily and free to stop?"
        ),
        "no_prior_rendering_or_answer_key_exposure": _yes_no(
            "Before this packet, had you avoided other renderings and answer keys for these decisions?"
        ),
        "no_personal_or_confidential_information": _yes_no(
            "Will your responses contain no personal, employer-confidential, classified, or controlled information?"
        ),
        "first_submission_only": True,
    }
    collected = []
    for index, item in enumerate(packet["items"], start=1):
        print(f"\n--- Decision {index} of {len(packet['items'])} ---\n")
        print(item["question"])
        print(
            "\nEnter one JSON object on a single line. Your first submission is recorded."
        )
        started = time.monotonic()
        raw = input("> ")
        elapsed = round(time.monotonic() - started, 3)
        try:
            completion = json.loads(raw)
        except json.JSONDecodeError:
            completion = raw
        collected.append(
            {
                "item_id": item["item_id"],
                "elapsed_seconds": elapsed,
                "completion": completion,
            }
        )
    responses = {
        "schema_version": packet["schema_version"],
        "protocol_version": packet["protocol_version"],
        "participant_id": packet["participant_id"],
        "participant_information_version": governance[
            "participant_information_version"
        ],
        "governance_record_sha256": governance["governance_record_sha256"],
        "cohort": cohort,
        "expertise_category": expertise_category,
        "confirmatory_attestations": attestations,
        "responses": collected,
    }
    _write(Path(args.output), responses)
    print(args.output)


def score_packet(args: argparse.Namespace) -> None:
    metadata, rows = score_human_responses(
        _read(args.packet), _read(args.key), _read(args.responses)
    )
    output_dir = Path(args.output_dir)
    _write(output_dir / "metadata.json", metadata)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    )
    print(output_dir / "results.jsonl")


def summarize_packets(args: argparse.Namespace) -> None:
    bundles = []
    for result_dir_value in args.result_dirs:
        result_dir = Path(result_dir_value)
        metadata = _read(str(result_dir / "metadata.json"))
        rows = [
            json.loads(line)
            for line in (result_dir / "results.jsonl").read_text().splitlines()
            if line.strip()
        ]
        bundles.append((metadata, rows))
    summary = summarize_human_results(
        bundles, bootstrap_samples=args.bootstrap_samples, seed=args.seed
    )
    output_dir = Path(args.output_dir)
    _write(output_dir / "summary.json", summary)
    lines = [
        "# Strategic Hedge Bench human baseline",
        "",
        f"Participants: {summary['participant_count']}; underlying cells per participant: {summary['underlying_cell_count']}.",
        f"Confirmatory 24-generalist/12-domain-expert balanced-block gate: {'PASSED' if summary['confirmatory_gate']['passes'] else 'OPEN'}.",
        "",
        "Intervals use a crossed bootstrap over participants and underlying decision cells. Renderings are not treated as independent strategic problems.",
        "",
        "| Cohort | Participants | Overall | Belief | Policy | Hedge | Exact legal |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cohort, values in summary["cohorts"].items():
        metrics = values["metrics"]
        lines.append(
            "| "
            + " | ".join(
                [
                    cohort,
                    str(values["participant_count"]),
                    f"{metrics['reward']['mean']:.3f}",
                    f"{metrics['calibration_score']['mean']:.3f}",
                    f"{metrics['policy_score']['mean']:.3f}",
                    f"{metrics['hedge_score']['mean']:.3f}",
                    f"{metrics['legality_score']['mean']:.1%}",
                ]
            )
            + " |"
        )
    (output_dir / "summary.md").write_text("\n".join(lines) + "\n")
    print(output_dir / "summary.md")


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create")
    create.add_argument("--participant-code", required=True)
    create.add_argument("--assignment-block", type=int, choices=range(4), required=True)
    create.add_argument("--output-dir", required=True)
    create.set_defaults(func=create_packet)

    create_batch_parser = commands.add_parser("create-batch")
    create_batch_parser.add_argument("--participant-prefix", default="SHB-HB")
    create_batch_parser.add_argument("--output-dir", required=True)
    create_batch_parser.set_defaults(func=create_batch)

    collect = commands.add_parser("collect")
    collect.add_argument("--packet", required=True)
    collect.add_argument("--governance", required=True)
    collect.add_argument("--output", required=True)
    collect.set_defaults(func=collect_responses)

    score = commands.add_parser("score")
    score.add_argument("--packet", required=True)
    score.add_argument("--key", required=True)
    score.add_argument("--responses", required=True)
    score.add_argument("--output-dir", required=True)
    score.set_defaults(func=score_packet)

    summarize = commands.add_parser("summarize")
    summarize.add_argument("result_dirs", nargs="+")
    summarize.add_argument("--output-dir", required=True)
    summarize.add_argument("--bootstrap-samples", type=int, default=10_000)
    summarize.add_argument("--seed", type=int, default=20260810)
    summarize.set_defaults(func=summarize_packets)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
