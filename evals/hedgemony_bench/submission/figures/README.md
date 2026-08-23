# Submission figures

These disclosure-safe SVGs are generated from committed aggregate summaries:

1. [`01-reasoning-budget-fork.svg`](01-reasoning-budget-fork.svg) — Luna's all-attempt effort reversal and answered-only diagnostic.
2. [`02-belief-execution-gap.svg`](02-belief-execution-gap.svg) — belief quality versus exact legality across three matched local families.
3. [`03-intent-execution-gap.svg`](03-intent-execution-gap.svg) — submitted versus legally applied active policy in the five-turn campaign.

Regenerate from the repository root:

```bash
python evals/hedgemony_bench/scripts/submission_figures.py
```

The generator reads only:

- `results/frontier-openai-heldout-v2/summary.json`
- `results/local-capability-v1/summary.json`
- `results/campaign-local-v1/summary.json`

It does not access the private held-out directory or raw hosted traces. SVG titles and descriptions provide basic accessibility metadata. Captions and claim boundaries are in [ESSAY.md](../ESSAY.md).
