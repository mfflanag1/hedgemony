# Submission figures

These disclosure-safe SVGs are generated from committed aggregate summaries and
the frozen public construct commitment:

1. [`01-reasoning-budget-fork.svg`](01-reasoning-budget-fork.svg) — Luna's all-attempt effort reversal and answered-only diagnostic.
2. [`02-belief-execution-gap.svg`](02-belief-execution-gap.svg) — belief quality versus exact legality across three matched local families.
3. [`03-intent-execution-gap.svg`](03-intent-execution-gap.svg) — submitted versus legally applied active policy in the five-turn campaign.
4. [`04-weight-sensitivity.svg`](04-weight-sensitivity.svg) — how often each matched local family leads across the complete five-component weight simplex.
5. [`05-construct-challenge.svg`](05-construct-challenge.svg) — performance of four preregistered static policies on the completed v1 challenge; the later greedy-shortcut limitation is disclosed in the essay and methodology.
6. [`06-prompt-ablation.svg`](06-prompt-ablation.svg) — cued and uncued challenge rewards for four frozen local-family probes with hierarchical intervals.
7. [`07-shortcut-audit.svg`](07-shortcut-audit.svg) — the disclosed v1 greedy-shortcut failure and the separately frozen v2 complementarity-suite correction.
8. [`08-reasoning-mechanism.svg`](08-reasoning-mechanism.svg) — output-budget recovery in full-task answer coverage versus the remaining strategy-to-transcription policy gap.

Regenerate from the repository root:

```bash
python evals/hedgemony_bench/scripts/submission_figures.py
```

The generator reads only:

- `results/frontier-openai-heldout-v2/summary.json`
- `results/local-capability-v1/summary.json`
- `results/campaign-local-v1/summary.json`
- `CONSTRUCT_VALIDITY_COMMITMENT.json`
- `results/local-challenge-v1/summary.json`
- `CONSTRUCT_VALIDITY_V2_COMMITMENT.json`
- `results/openai-reasoning-mechanism-v2/summary.json`

It does not access the private held-out directory or raw hosted traces. SVG titles and descriptions provide basic accessibility metadata. Captions and claim boundaries are in [ESSAY.md](../ESSAY.md).
