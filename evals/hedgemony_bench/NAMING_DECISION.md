# Naming and IP release decision

## Current boundary

The codebase implements an original, simplified strategic-resource evaluation.
It does not reproduce RAND boards, cards, scenarios, rulebook text, or physical
components. [`CLASSIC_FIDELITY.md`](CLASSIC_FIDELITY.md) documents what is and is
not inherited from the publicly described game structure.

That technical boundary does not itself resolve whether “HedgemonyBench” is an
appropriate public name. The name is close to RAND's *Hedgemony* and can imply
affiliation or endorsement even when the footer disclaims it.

## Recommended release rule

Use **Strategic Hedge Bench** as the public name unless written permission or a
documented naming review clears “HedgemonyBench” before publication. Describe
the design lineage once, factually: “an original synthetic evaluation inspired
by the publicly described strategic structure of RAND Hedgemony.” Do not use a
RAND logo, trade dress, or imagery.

This default is reversible in copy but a full rename touches package metadata,
paths, documentation, site URLs, commitments, and artifact hashes. Therefore it
must occur before the public release tag, not after submissions are circulated.

## Decision record

- Owner: project author
- Deadline: before repository publication or microsite deployment
- Choice: **pending** — written clearance / rename to Strategic Hedge Bench
- Evidence retained: date, reviewer or permission source, exact approved usage
- Required follow-up: rerun tests, task-hash audit, link check, privacy audit,
  and release audit after any rename

