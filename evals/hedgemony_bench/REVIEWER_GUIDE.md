# Ten-minute reviewer audit

Contest judges can use the shorter [five-minute path](FIVE_MINUTE_REVIEW.md). This guide is the deeper evidence audit.

Strategic Hedge Bench is designed so a reviewer can verify the evidence without trusting the submission narrative, an LLM judge, or an external API.

## 1. Verify the public bundle

From the repository root:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/release_audit.py --check
```

This rebuilds the frozen prompt-and-answer manifest, verifies every included raw-result digest and row count, confirms excluded runs remain quarantined, proves zero-row serving failures were never scored, regenerates the public raw-score summaries byte for byte, and verifies the disclosure-safe hosted mechanism registry and result. The resulting evidence receipt is [`RELEASE_AUDIT.json`](RELEASE_AUDIT.json).

## 2. Inspect the held-out frontier result

Open [`results/frontier-openai-heldout-v2/summary.md`](results/frontier-openai-heldout-v2/summary.md).
The same 96 held-out episodes were served to four conditions. Terra high minus
low was +0.004 reward (95% cell-clustered CI −0.003 to +0.011). Luna high minus
low was −0.094 (CI −0.183 to −0.024), with twelve empty high-effort responses;
among jointly answered episodes the descriptive difference reversed to +0.018.
The report therefore identifies an operational reasoning/output-budget
interaction, not a universal benefit or harm from more reasoning.

The public release audit verifies that the summary and raw-artifact receipt are
internally consistent. Maintainers can use the sealed private directory to bind
all 384 rows to the commitment and recompute every score.

## 3. Inspect the completed reasoning mechanism study

Open [`results/openai-reasoning-mechanism-v2/RESULTS.md`](results/openai-reasoning-mechanism-v2/RESULTS.md).
All 1,728 preregistered Luna attempts are retained. Exact transcription reached
100% answer coverage and legality. The full-task reasoning-by-budget coverage
interaction was +0.708 (95% CI 0.500 to 0.875), but at 8K supplied-belief
strategy remained 0.988 policy points below transcription (95% CI -1.000 to
-0.948). The release audit binds the public aggregate to the withheld raw
artifact hash. Treat this as one endpoint and an intentionally easier control,
not a causal result about hidden reasoning.

## 4. Inspect the local execution mechanism

Open [`results/local-capability-v1/summary.md`](results/local-capability-v1/summary.md). The matched native-chat screen shows:

- Llama minus Granite: +0.001 reward, cell-clustered 95% CI −0.044 to +0.049;
- 48/48 strict-format and belief-valid episodes for every model;
- 29/48 episodes where Gemma, Llama, and Granite all chose admissible portfolios but independently failed exact reserve accounting; and
- no episode on which all three models produced an exactly legal answer.

Those claims are calculated from 144 raw outputs selected by [`outputs/FAMILY_RUN_REGISTRY.json`](outputs/FAMILY_RUN_REGISTRY.json), not copied into the report by hand.

## 5. Inspect the five-turn campaign finding

Open [`results/campaign-local-v1/summary.md`](results/campaign-local-v1/summary.md). Across 120 complete campaigns and 600 decisions:

- all three models retained strong belief scores (0.830–0.906) but applied a non-reserve action on only 2.5%–10.0% of turns;
- Gemma and Granite submitted active plans on every turn, yet 90% and 97% of their turns were illegal and therefore forced to all-reserve;
- Llama's higher 0.494 reward chiefly reflects legal inactivity, not better strategic outcomes—its 0.277 outcome nearly equals the calibrated all-reserve control's 0.274; and
- the post-hoc weight diagnostic reports that, with format fixed at 5% and the published outcome-to-belief ratio preserved, Llama overtakes Gemma at 7.5% legality weight versus the published 15%; and
- every raw trajectory is bound to [`outputs/CAMPAIGN_RUN_REGISTRY.json`](outputs/CAMPAIGN_RUN_REGISTRY.json) and checked for five complete turns, balanced matched pairs, and exact file hashes.

## 6. Inspect the Chinese-family extension

Before leaving the campaign evidence, open [`results/campaign-china-v1/summary.md`](results/campaign-china-v1/summary.md). This separately preregistered bounded Qwen3 4B extension adds 40 complete campaigns and shows that the execution mechanism transfers to a Chinese-developed family: 86.0% of turns submitted an active policy, but only 11.5% applied one after legality. Its 0.319 outcome is higher than every native-chat condition, but it is deliberately absent from the `campaign-local-v1` rank analysis because the elicitation template differs.

## 7. Check repeated-rollout evidence

Open [`results/core-v2-reliability-qwen/summary.md`](results/core-v2-reliability-qwen/summary.md). Five repeats per served episode show that Qwen3 8B is steadier than 4B but not decisively better overall. The bootstrap resamples twelve underlying decisions while preserving all matched renderings and repeats.

## 8. Inspect the scorer

The task contract is in [`TASK_CONTRACT.md`](TASK_CONTRACT.md); deterministic scoring lives in [`hedgemony_bench/scoring.py`](hedgemony_bench/scoring.py). Metric failures are deliberately non-cascading: a bookkeeping error loses legality credit without erasing measurable belief or portfolio quality.

Before accepting the construct-hardness claim, open
[`CONSTRUCT_VALIDITY.md`](CONSTRUCT_VALIDITY.md). It records a deliberately
unflattering post-hoc result: v1 marginal-gain arithmetic averaged 0.981 and
matched the oracle on 11/12 cells. Then run the v2 commitment check in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). The separately frozen v2 suite holds
fourteen defined shortcuts below 0.75 in every cell and remains exactly solvable
by exhaustive enumeration. Its hosted validation ended at the preregistered
308/384 operational stop, so inspect partial means without claiming a
confirmatory prompt effect.

## 9. Run the test suite

```bash
python -m pytest -q evals/hedgemony_bench/tests
```

The tests cover scenario invariants, oracle separation, scorer behavior, campaign transitions, paired and clustered inference, human/expert packet validation, registry binding, raw-output hashes, and the release audit itself.

## Claim boundary

The Terra/Luna pilot and repeated Luna mechanism study are not the broader six-family frontier matrix or a universal leaderboard. Real human baselines, external domain review, deployment, and broader provider coverage remain explicit release gates in [`SUBMISSION.md`](SUBMISSION.md); the Strategic Hedge Bench public-brand rename is complete. The exact completed collection conditions are recorded in [`FRONTIER_RUNBOOK.md`](FRONTIER_RUNBOOK.md) and the two frozen hosted contracts.
