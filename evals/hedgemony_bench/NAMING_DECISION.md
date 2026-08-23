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

## Source-backed risk assessment

This is a release-risk assessment, not a legal opinion. As checked on
2026-08-23:

- [RAND's product page](https://www.rand.org/pubs/tools/TL301.html) identifies
  *Hedgemony* as a RAND wargame/tool published in 2020, offers physical copies
  for sale, and identifies the publication copyright as RAND Corporation.
- [RAND's permissions page](https://www.rand.org/about/publishing/permissions.html)
  permits direct text links to RAND documents without written permission, but
  requires written permission to reproduce or reuse RAND publications. The
  benchmark links to the HTML product page and republishes no RAND content.
- [USPTO guidance on likelihood of confusion](https://www.uspto.gov/trademarks/search/likelihood-confusion)
  says marks need not be identical: sound, appearance, meaning, commercial
  impression, and related goods or services can matter.
- [USPTO clearance guidance](https://www.uspto.gov/trademarks/search/comprehensive-clearance-search-similar-trademarks)
  says a meaningful search includes federal, state, domain, international, and
  internet/common-law sources. No federal-registration conclusion is asserted
  here because that comprehensive search and legal interpretation have not been
  completed.

The practical issue exists even without copying: “HedgemonyBench” repeats the
entire distinctive game name and applies it to a closely related strategic-game
evaluation. A footer disclaimer helps attribution but does not remove the
avoidable naming ambiguity. The default recommendation therefore remains a
clean public-brand rename.

## Rename boundary

[`NAMING_AUDIT.json`](NAMING_AUDIT.json) is the deterministic impact manifest.
If the owner selects **Strategic Hedge Bench**, rename reader-facing copy,
metadata, figures, and submission text. Preserve already frozen schema names,
environment IDs, paths, commitments, and raw-result identifiers as disclosed
legacy protocol identifiers; rewriting them would break provenance. The public
documentation must explain that boundary once and must retain one linked,
factual lineage citation plus the original-materials/non-endorsement notice.

## Decision record

- Owner: project author
- Deadline: before repository publication or microsite deployment
- Choice: **pending** — written clearance / rename to Strategic Hedge Bench
- Evidence retained: date, reviewer or permission source, exact approved usage
- Required follow-up: rerun tests, task-hash audit, link check, privacy audit,
  and release audit after any rename
