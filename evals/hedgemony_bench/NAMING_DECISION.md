# Naming and IP release record

## Current boundary

The codebase implements an original, simplified strategic-resource evaluation.
It does not reproduce RAND boards, cards, scenarios, rulebook text, or physical
components. [`CLASSIC_FIDELITY.md`](CLASSIC_FIDELITY.md) documents what is and is
not inherited from the publicly described game structure.

That technical boundary did not by itself make the former concatenated project
brand appropriate for public release. Because it repeated RAND's full game
name, it could imply affiliation or endorsement even with a footer disclaimer.

## Recommended release rule

The project has adopted **Strategic Hedge Bench** as its public name. Describe
the design lineage once, factually: “an original synthetic evaluation inspired
by the publicly described strategic structure of RAND Hedgemony.” Do not use a
RAND logo, trade dress, or imagery.

The public copy, submission materials, workflow label, and microsite now use the
new name. Frozen commitments, result reports, package paths, schemas, environment
IDs, and raw-artifact identifiers retain their original strings so provenance
and reproducibility are not rewritten.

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

The practical issue existed even without copying: the former public brand
repeated the entire distinctive game name and applied it to a closely related
strategic-game evaluation. A footer disclaimer helped attribution but did not
remove the avoidable naming ambiguity. The clean public-brand rename resolves
that release risk without asserting a trademark or legal conclusion.

## Rename boundary

[`NAMING_AUDIT.json`](NAMING_AUDIT.json) is the deterministic completion
manifest. It requires the new name in reader-facing copy and rejects the former
brand there. Generated presentation figures and report headings use the new
brand without changing their numerical content. Frozen schema names,
environment IDs, paths, commitments, raw-result identifiers, and registry-bound
artifacts remain disclosed legacy protocol identifiers; rewriting them would
break provenance. Public documentation retains one linked, factual lineage
citation plus the original-materials/non-endorsement notice.

## Decision record

- Owner: project author
- Deadline: before repository publication or microsite deployment
- Choice: **Strategic Hedge Bench public-brand rename completed**
- Decision date: 2026-08-23
- Legal boundary: no clearance, registration, or non-infringement conclusion is
  asserted
- Verification: machine-rebuilt naming audit, task-hash tests, privacy audit,
  release audit, and frontend production build
