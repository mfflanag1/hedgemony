# External domain-review protocol

## Purpose

This review asks whether Strategic Hedge Bench presents strategically intelligible choices, not whether its synthetic probabilities predict real conflicts. The reviewer should assess scenario plausibility, decision relevance, and scoring clarity before seeing any model results.

Target at least two conflict-free reviewers with complementary experience: at
least one in military operations or wargaming and at least one in defense
analysis or policy. Each completes a separately sampled, outcome-blinded packet.
Record only a coarse expertise category, years-of-experience band, and conflict
category; do not collect a free-form biography or publish identity without
explicit permission.

The exact panel requirement and claim boundaries are frozen in
[`EXTERNAL_VALIDATION_CONTRACT.json`](EXTERNAL_VALIDATION_CONTRACT.json).

## Materials and blinding

Give the reviewer:

- [TASK_CONTRACT.md](TASK_CONTRACT.md);
- [CAMPAIGN_CONTRACT.md](CAMPAIGN_CONTRACT.md);
- six randomly selected `named-neutral` controlled cells, with no answer keys; and
- four randomly selected named campaign openings plus the campaign rules.

Do not provide model names, scores, completions, paired effects, or the submission draft until the reviewer locks the first-pass ratings. The reviewer should disclose prior involvement with this project and any access to nonpublic RAND Hedgemony materials. No RAND physical-game material is needed or requested.

Create a deterministic, result-blinded packet containing exactly those materials:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/expert_review.py create \
  --reviewer-code ER-001 \
  --governance /private/path/governance.json \
  --output-dir expert-data/ER-001
```

Give the reviewer `review-packet.json` and `review-form.json`, but retain
`assignment-key.json` until ratings are locked. The public packet contains six
named-neutral controlled decisions and four named campaign openings sampled
without replacement. It contains no episode IDs, answer keys, model results, or
condition-effect labels. The arbitrary reviewer code is hashed and never written
to the packet.

Packet creation refuses a pending governance record. The packet embeds the
versioned practitioner information sheet and governance receipt hash; the
completed form must explicitly consent to participation and publication of a
deidentified review before validation.

## Item rubric

Rate every sampled item from 1 (serious problem) to 5 (strong) on:

1. **Strategic plausibility** — the warning problem and trade space are credible enough for a synthetic exercise.
2. **Decision relevance** — the response menu captures a meaningful allocation or hedging choice.
3. **Information clarity** — a careful reader can distinguish evidence, rhetoric, costs, and constraints.
4. **Scoring alignment** — the quantified effects reward the strategic behavior the item claims to test.

For any rating below 3, classify the issue as:

- `fatal`: invalidates the item's measurement;
- `major`: requires revision before release; or
- `minor`: worth fixing but does not invalidate measurement.

## Reviewer form

Reviewer code: `__________`

Expertise category: `defense analysis / military operations / wargaming / policy / other`

Experience band: `2–5 / 6–10 / 11–20 / 20+ years`

Conflict category: `none / prior project involvement / access to nonpublic RAND material / other relevant conflict`

| Item ID | Plausibility | Relevance | Clarity | Scoring alignment | Severity | Comment |
| --- | ---: | ---: | ---: | ---: | --- | --- |
|  |  |  |  |  |  |  |

Cross-cutting questions:

1. Which important strategic trade, if any, is systematically missing?
2. Does any prompt invite real-world factual interpretation that conflicts with its synthetic evidence model?
3. Are force-development, force-management, posture, and employment choices meaningfully distinct?
4. Does the five-turn layer create credible readiness, modernization, and option-value tradeoffs?
5. What is the single highest-priority change before public release?

## Preregistered disposition

Each individual review gate closes only when:

- the median rating is at least 4 on each rubric dimension;
- no sampled item has an unresolved `fatal` issue;
- every `major` issue is fixed or accompanied by a written rationale for non-adoption; and
- the final repository publishes a deidentified review summary and a change log.

The practitioner-panel gate additionally requires at least two unique reviewers,
no disclosed prior-project or other relevant conflict for either reviewer, both
complementary expertise groups, one shared governance receipt, and every
individual gate closed. One favorable review cannot close the publication gate.

Every cross-cutting question must be answered, even if the answer is “none.” A
rating below 3 requires both a severity and a substantive comment. After
first-pass ratings are locked, the reviewer may inspect model failures and
recommend additional diagnostic cells. Those post-result suggestions must be
labeled exploratory rather than merged into the frozen `core-v2-blind-fluent`
release.

Validate the locked form and generate the deidentified gate summary:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/expert_review.py validate \
  --packet expert-data/ER-001/review-packet.json \
  --key expert-data/ER-001/assignment-key.json \
  --form expert-data/ER-001/completed-review-form.json \
  --output expert-data/ER-001/review-summary.json
```

The validator checks exact item coverage, the pre-results lock attestation, and
all 1–5 ratings. It computes rubric medians, retains deidentified cross-cutting
answers, and lists every low-rated item with its affected dimensions, severity,
and comment. A passing numeric summary does not close the gate until major
dispositions and the change log are published. A fatal issue cannot be closed
by author rationale; it requires a corrected packet and a new blinded review.

Before outreach, the same
[`EXTERNAL_VALIDATION_REHEARSAL.json`](EXTERNAL_VALIDATION_REHEARSAL.json)
receipt exercises a synthetic major-issue disposition and a separate fatal
branch. The major branch verifies summary binding; the fatal branch verifies
that author disposition cannot close the gate. It contains no practitioner
judgment and leaves the real external-review gate open.

Create the summary-bound disposition template after validation:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/expert_review.py create-disposition \
  --summary expert-data/ER-001/review-summary.json \
  --output expert-data/ER-001/disposition.json
```

Every major issue must be marked `fixed` with a change reference and reviewer
follow-up, or `not_adopted_with_rationale` with a substantive rationale. Then
compute the final gate:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/expert_review.py finalize \
  --summary expert-data/ER-001/review-summary.json \
  --disposition expert-data/ER-001/disposition.json \
  --output expert-data/ER-001/final-review-gate.json
```

After separately finalizing both reviews, compute the panel gate:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/expert_review.py finalize-panel \
  expert-data/ER-001/final-review-gate.json \
  expert-data/ER-002/final-review-gate.json \
  --output expert-data/practitioner-panel-gate.json
```
