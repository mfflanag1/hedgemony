# Human and expert evidence handoff

The collection tooling is ready; real responses and independent review are not yet present. This handoff makes those external gates executable without exposing participant identities or model outcomes.

## Recommended resumption order

1. After the governance gate closes, recruit the balanced 24-generalist/12-domain-expert human cohort and two separately outcome-blinded practitioners; these gates depend on other people's calendars and can run while technical work continues.
2. Confirm contributor identity fields and authorize publishing the benchmark directory plus deploying `/bench`, so every contest-form link can be tested before submission day.
3. Treat the completed Terra/Luna pilot as bounded evidence; authorize a separate contract before expanding to the broader provider matrix or repeated rollouts.
4. Verify the completed Strategic Hedge Bench public-brand rename and preserve the original-materials/non-endorsement boundary during any public release.
5. Rebuild `RELEASE_AUDIT.json`, rerun the full test/build/visual suite, replace every pending link, and freeze the final contest copy only after the evidence gates close.

Current internal checkpoint: the preregistered Qwen3 4B campaign extension is sealed, the public release audit binds 2,128 bundled rows including a completed 1,152-attempt four-family prompt ablation, and the separately committed Terra/Luna pilot has 384 audited held-out rows plus a disclosure-safe receipt. No repository publication, deployment, recruitment message, or contest submission has been performed.

## Confirmatory collection floor

- Twenty-four generalist participants, six in each private assignment block, each completing one blinded rendering of all twelve underlying cells.
- Twelve domain-expert participants, three in each assignment block, under the same blinded design.
- Two separately sampled, outcome-blinded, conflict-free practitioners completing the preregistered realism rubric before seeing any model results: at least one with operations or wargaming expertise and at least one with defense-analysis or policy expertise.

The earlier three-generalist/two-domain-expert cohort is an operational pilot
only. It may verify packet delivery and analysis plumbing, but it cannot support
confirmatory human claims. The 24+12 floor is itself a preregistered credibility
gate, not a power claim for small population differences. Wider recruitment is
welcome, but the stopping rule cannot depend on observed performance; the
analysis continues to weight participants equally and bootstrap participants
crossed with underlying cells.

## Human packet workflow

From the repository root, freeze the complete balanced assignment batch before
recruitment. Participant packets and private keys are written to separate trees:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_baseline.py create-batch \
  --participant-prefix SHB-HB \
  --output-dir /private/path/human-confirmatory
```

Retain `private-assignment-manifest.json` and `private-keys/` outside Git. For
an individually issued pilot or replacement packet, use the next
coordinator-controlled block in the balanced assignment schedule:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_baseline.py create \
  --participant-code P001 --assignment-block 0 \
  --output-dir private-human/P001
```

Move `assignment-key.json` outside the participant-facing folder before delivery. Collect the preregistered cohort, one coarse expertise category, exact eligibility attestations, the first submitted JSON, and elapsed time without correctness feedback. Do not substitute a free-form expertise field:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_baseline.py collect \
  --packet private-human/P001/packet.json \
  --governance /private/path/governance.json \
  --output private-human/P001/responses-collected.json

PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_baseline.py score \
  --packet private-human/P001/packet.json \
  --key private-keys/P001-assignment-key.json \
  --responses private-human/P001/responses-collected.json \
  --output-dir private-human/P001/scored
```

Summarize every scored directory together using the crossed bootstrap documented in [`HUMAN_BASELINE.md`](HUMAN_BASELINE.md). Do not place names, emails, employers, or recruitment messages in benchmark result files.

## Expert-review workflow

Generate the outcome-blinded packet and private key:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/expert_review.py create \
  --reviewer-code R001 \
  --governance /private/path/governance.json \
  --output-dir private-review/R001
```

The reviewer rates strategic intelligibility, realism, decision relevance, and scoring clarity before receiving model names or results. Validate the locked form, generate the summary-bound disposition template, and run the finalizer using the commands in [`EXPERT_REVIEW.md`](EXPERT_REVIEW.md). Retain only the deidentified summary, disposition/change log, and final gate artifact in the eventual public release. Any fatal first-pass issue requires a corrected packet and a new blinded review.

## Suggested invitation language

> I am validating a synthetic strategic-choice benchmark inspired by the publicly described structure of classic RAND Hedgemony. The study is not asking you to estimate real conflict probabilities or disclose nonpublic information. You would review twelve short decisions (or a smaller outcome-blinded realism packet), and your responses would be stored under a random ID with no employer or contact details in the research data. I will not show model results until your first-pass responses are locked.

Recruitment logistics and consent records should remain separate from benchmark data. Do not imply RAND sponsorship, endorsement, or access to physical-game materials.

## Evidence required to close the gates

- Deidentified scored bundles for at least 24 generalists and 12 domain experts,
  balanced across the four private assignment blocks.
- Two separately blinded, conflict-free practitioner reviews with complementary
  operations/wargaming and analysis/policy expertise, plus the panel-gate artifact.
- A generated cohort summary reporting participant-level means and crossed-bootstrap intervals.
- A validated expert-review form meeting the preregistered median/severity thresholds in [`EXPERT_REVIEW.md`](EXPERT_REVIEW.md).
- A summary-bound disposition/change log and `external_review_gate_closed: true` final artifact; an author-authored rationale alone cannot close a fatal issue.
- A short limitations note covering sample size, convenience sampling, interface effects, and reviewer conflicts.

Until those artifacts exist, submission language must say the protocols and tooling are ready—not that human or expert baselines were collected.
