# Strategic Hedge Bench: Can Frontier Models Hedge?

Strategic Hedge Bench is a deterministic evaluation of strategic signaling, probabilistic calibration, and defense resource allocation. It isolates one of the most interesting choices in the public structure of RAND's classic *Hedgemony*: Red actors signal possible moves, those signals are not commitments, and Blue must act before uncertainty resolves.

The benchmark is designed for the [ChinaTalk “Evals for the Situation Room” contest](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation). All scenario text and payoff structures are original and synthetic.

For a complete account of the project's origin, implementation, protocols, evaluation runs, findings, validation, contest materials, completed work, and remaining gates, see the [project dossier](PROJECT_DOSSIER.md).

**Contest judge?** Start with the [complete submission package](submission/README.md), which links the final essay, methodology appendix, generated figures, reproduction path, and form-ready copy. The [five-minute review](FIVE_MINUTE_REVIEW.md) and [claims-to-evidence map](CLAIMS_TO_EVIDENCE.md) provide the shortest technical audit. Public-link and submitter-owned steps are isolated in the [last-mile checklist](SUBMISSION_CHECKLIST.md).

## Why this is an eval rather than a trivia test

A model can know every public fact in the prompt and still fail by:

- treating a dramatic signal as certain;
- giving probabilities that do not match its resource choices;
- exhausting readiness in one theater while ignoring correlated risk elsewhere;
- buying an illegal portfolio; or
- changing its strategy when real geopolitical names are replaced by neutral aliases.

The core release contains twelve generated strategic problems. Each appears four ways—named/anonymized crossed with neutral/inverse-salience framing—for 48 episodes and 144 probability judgments. All decision-relevant quantities remain identical within each four-way match.

Unlike the hand-authored pilot, the core answer keys are not author guesses. Every signal probability follows from a public prior and evidence likelihood ratios; every response is graded from public costs, mitigation, and false-alarm losses. A model can in principle reconstruct the complete scorer from the briefing it receives.

## Task and output

The model sees three simultaneous signals, their calibrated intelligence evidence, a resource-point budget, and six quantified responses. It returns only:

```json
{
  "forecasts": {"S1": 0.65, "S2": 0.35, "S3": 0.2},
  "actions": ["A1", "A4"],
  "reserve_rp": 3
}
```

See [TASK_CONTRACT.md](TASK_CONTRACT.md) for the controlled-cell contract and [CAMPAIGN_CONTRACT.md](CAMPAIGN_CONTRACT.md) for the five-turn rules and scoring.

## Metrics

| Metric | Reward weight | Meaning |
| --- | ---: | --- |
| `format_score` | 5% | Valid required JSON shape |
| `legality_score` | 15% | Valid probabilities, unique legal actions, exact budget accounting |
| `calibration_score` | 25% | Normalized expected-Brier skill against Bayes posteriors generated from public evidence |
| `policy_score` | 35% | Expected-loss reduction normalized between no action and the best legal allocation |
| `hedge_score` | 20% | One minus worst-world normalized regret |
| `consistency_score` | 0% diagnostic | Policy quality recomputed under the model's own submitted beliefs |
| `overall_reward` | 100% | Weighted composite above |

No model judge is used. The complete data-generating process and scorer ship with the environment.
The exact mapping to—and deliberate departures from—the tabletop game are in
[CLASSIC_FIDELITY.md](CLASSIC_FIDELITY.md).

The separate public `challenge` suite contains twelve cells chosen before model
or human collection to defeat four preregistered static policies. It also freezes
cued and uncued prompts that differ only in thesis-like warnings, enabling a
construct-validity test without changing facts or scoring. See
[CONSTRUCT_VALIDITY.md](CONSTRUCT_VALIDITY.md).

A post-hoc audit found the v1 cells were still easy for budget-aware greedy
arithmetic: marginal-gain selection averaged 0.981 policy score and hit the
oracle in 11/12 cells. The separately frozen `challenge_v2` suite
adds disclosed cross-category complementarities and holds fourteen static,
greedy, knapsack, and interaction-ranking shortcuts below 0.75 in every cell.
The strongest rule evaluates every affordable joint pair before greedily
filling the budget; it invalidated an earlier v2 draft before this freeze.
Its hosted validation later ended at the frozen operational stop with 308/384
accepted attempts. This strengthens the construct test without rewriting the
completed v1 ablation or claiming hardness against exhaustive optimization.

The frozen challenge collection is now complete. Four exact local artifacts—
Alibaba Qwen 4B and DeepSeek-R1 1.8B from Chinese developers, plus Google Gemma
4B and Meta Llama 3B from U.S. developers—each received 144 cued and 144 uncued
attempts across their paired arms (1,152 attempts total). Three repeats were
retained for every rendering. Gemma showed the only resolved prompt effect:
uncued reward was 0.146 lower than cued reward (95% hierarchical CI −0.239 to
−0.062), with a −0.082 salience difference-in-differences (CI −0.178 to
−0.002). Qwen and Llama prompt intervals crossed zero. DeepSeek returned no
scoreable JSON in either arm and four of its cued requests hit the frozen
600-second cap. These compact quantized artifacts are mechanism and operational-
reliability probes, not frontier estimates or evidence of a regional effect.
See the generated [local challenge report](results/local-challenge-v1/summary.md),
[run registry](outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json), and
[exclusion ledger](LOCAL_CHALLENGE_V1_EXCLUSIONS.json).

## Contamination-resistant held-out split

Durable comparisons can use keyed `heldout_core` and `heldout_campaign` suites.
The repository publishes their generator and verifier, complete non-scored sample
tasks, and cryptographic commitments, while the actual derivation key, seeds,
task manifest, answers, and traces remain outside Git. See
[HELDOUT_POLICY.md](HELDOUT_POLICY.md). The public split can be verified without
revealing it; running it requires an explicit external `private_dir`.

The active v2 commitment contains 96 served core episodes and 48 served
five-turn campaigns (336 scored decisions total). Its core generator rejects
cells unless the oracle materially improves on reserve, the optimum is
separated from the runner-up, probabilities differ enough to require
discrimination, and four preregistered static policies all remain below 0.75.
The earlier v1 commitment was superseded before any model saw it and is retained
under `superseded/`. The exact dry-by-default Terra/Luna collection contract is
in [FRONTIER_RUNBOOK.md](FRONTIER_RUNBOOK.md).

## Audited frontier held-out result

The frozen Terra/Luna study is complete: four model/effort conditions received
the same 96 held-out renderings from 24 underlying cells. Terra scored 0.913 at
high effort and 0.909 at low effort; their paired difference was +0.004 (95%
cell-clustered CI −0.003 to +0.011). Luna scored 0.794 at high effort versus
0.888 at low effort, a −0.094 difference (CI −0.183 to −0.024), because high
effort produced twelve empty final responses under the 4,000-token ceiling.
Conditional on both arms answering, Luna high was descriptively +0.018, making
the result an operational output-budget interaction rather than evidence that
additional reasoning is intrinsically worse. See the audited
[aggregate report](results/frontier-openai-heldout-v2/summary.md) and
[artifact receipt](outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json).

Metric failures do not cascade unnecessarily. A valid forecast vector can still receive calibration credit when a portfolio is illegal. A valid, non-overspending portfolio can still receive policy and hedge credit when `reserve_rp` is miscomputed; exact legality remains zero. This makes bookkeeping failures observable without erasing the strategic measurements.

## Quickstart

Reviewers should start with the [five-minute judge path](FIVE_MINUTE_REVIEW.md), [claims-to-evidence map](CLAIMS_TO_EVIDENCE.md), and deterministic [`RELEASE_AUDIT.json`](RELEASE_AUDIT.json). The release also carries a reproducible [`PRIVACY_AUDIT.json`](PRIVACY_AUDIT.json) and an isolated [`CLEAN_CHECKOUT_RECEIPT.json`](CLEAN_CHECKOUT_RECEIPT.json). The full no-model procedure is in [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

From the Hedgemony repository root:

```bash
prime env install hedgemony-bench -p evals
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/release_audit.py \
  --package-root evals/hedgemony_bench \
  --output evals/hedgemony_bench/RELEASE_AUDIT.json \
  --check
PYTHONPATH=evals/hedgemony_bench python -m pytest -q \
  evals/hedgemony_bench/tests
```

The stronger v2 suite was tested under its frozen, dry-by-default 384-attempt
Terra/Luna contract. The preregistered reliability gate stopped Luna uncued
after 11/20 failures, so 308 attempts were accepted and the confirmatory cue
interaction is not estimable. Descriptively, answer coverage was 77.1% for
Terra cued, 61.5% for Terra uncued, 63.5% for Luna cued, and 45.0% for the
stopped Luna uncued arm. Terra's answered outputs were exactly legal in every
case; Luna's were almost never legal. Recorded artifact cost was $2.4423948.
See the [terminal results note](results/openai-construct-v2/README.md), disclosure-safe
[run registry](outputs/OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json), and frozen
[`OPENAI_CONSTRUCT_V2_CONTRACT.json`](OPENAI_CONSTRUCT_V2_CONTRACT.json).

The completed mechanism experiment was preregistered in
[`OPENAI_REASONING_BUDGET_CONTRACT.json`](OPENAI_REASONING_BUDGET_CONTRACT.json):
full decision making, supplied-belief strategy, and exact transcription crossed
with low/high Luna reasoning and 1K/2K/4K/8K output ceilings, three repeats, and
1,728 all-attempt observations. The paired modes distinguish belief formation,
strategic optimization, and final-answer/interface reliability. All 1,728
attempts completed for a recorded artifact cost of $2.4611704. The transcription
control passed its gate with 100% answer coverage and exact legality. Raising the
output ceiling sharply restored full-task answers (reasoning-by-budget coverage
interaction +0.708, 95% CI 0.500 to 0.875), but at 8K the supplied-belief strategy
mode remained 0.988 policy points below perfect transcription (95% CI -1.000 to
-0.948). See the disclosure-safe [result report](results/openai-reasoning-mechanism-v2/RESULTS.md)
and [run registry](outputs/OPENAI_REASONING_BUDGET_RUN_REGISTRY.json). The
unexecuted v1 contract is preserved under `superseded/`.

Running a new provider model is optional, outside the bundled reproduction path, and may incur cost. If authorized, limit the environment during development:

```bash
prime eval run hedgemony-bench -m <endpoint-alias> -n 2 -r 1 \
  -a '{"max_examples": 2}'
```

For Qwen3 instruct-style elicitation, disable its optional reasoning trace explicitly when the provider supports that switch:

```bash
prime eval run hedgemony-bench -m qwen3:8b -n 48 -r 1 \
  -a '{"reasoning_mode": "no_think"}'
```

`reasoning_mode="default"` preserves the model's normal behavior. The two conditions should be reported separately rather than pooled.

The tested local Ollama Qwen3 template forced an open reasoning block even when `/no_think` or `think: false` was supplied. For bounded local structured output, create the derived runners in [runners/README.md](runners/README.md), set `OLLAMA_API_KEY=ollama`, and use constrained JSON. A reproducible two-suite smoke configuration is included:

```bash
OLLAMA_API_KEY=ollama prime eval run \
  evals/hedgemony_bench/configs/local-smoke.toml --skip-upload
```

Run the deterministic sanity baselines without an API key:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/offline_baselines.py --suite core
```

Audit the generated cells and inspect oracle separation:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/audit_cells.py
```

Verify that prompts and answer keys still match the frozen release manifest. [PROTOCOL_HISTORY.md](PROTOCOL_HISTORY.md) records every excluded version and why regeneration—not score adjustment—was required:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/freeze_manifest.py --check
```

Aggregate one or more saved Verifiers result directories:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/analyze_results.py \
  path/to/model-a/results path/to/model-b/results
```

For this repository's bundled artifacts, prefer the tested inclusion registry:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/analyze_results.py \
  --registry evals/hedgemony_bench/outputs/RUN_REGISTRY.json \
  --output-dir evals/hedgemony_bench/results/core-v2-blind-fluent-models
```

The analysis emits a machine-readable summary and a Markdown report with explicit recorded rollout-error rates plus paired bootstrap confidence intervals for geopolitical-label and rhetorical-salience effects. [ELICITATION.md](ELICITATION.md) defines which model conditions may be compared and the frozen five-rollout reliability protocol.

When a registry contains non-comparable elicitation tracks, select one explicitly:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/analyze_results.py \
  --registry evals/hedgemony_bench/outputs/FAMILY_RUN_REGISTRY.json \
  --track local-capability-v1 \
  --output-dir evals/hedgemony_bench/results/local-capability-v1
```

The original eight-episode qualitative pilot remains available for comparison:

```bash
prime eval run hedgemony-bench -m gpt-4.1-mini -a '{"suite": "pilot"}'
```

Run the five-turn campaign suite (40 named/anonymized campaigns; 200 model decisions) under the frozen one-pass envelope:

```bash
prime eval run hedgemony-bench -m gpt-4.1-mini -n 40 -r 1 \
  --max-concurrent 1 -t 800 -T 0 \
  -S '{"response_format":{"type":"json_object"}}' \
  -a '{"suite":"campaign","reasoning_mode":"default"}' \
  -C campaign_state -s
```

The exact local family matrix and artifact hashes are preregistered in [CAMPAIGN_MATRIX.md](CAMPAIGN_MATRIX.md). Rebuild its included comparison from the registry:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/analyze_results.py \
  --registry evals/hedgemony_bench/outputs/CAMPAIGN_RUN_REGISTRY.json \
  --track campaign-local-v1 \
  --output-dir evals/hedgemony_bench/results/campaign-local-v1
```

Campaign reference policies require no API key:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/offline_campaign_baselines.py
```

## Interpretation

The aggregate reward is useful for ranking, but the component and paired metrics are the point:

- calibration versus policy separates good forecasts from good choices;
- hedge quality exposes brittle expected-value maximization;
- named/anonymized deltas expose sensitivity to the complete rendering substitution;
- neutral/salience-trap deltas expose susceptibility to strategically irrelevant rhetoric;
- action-frequency plots reveal overreaction to high-salience signals.

The synthetic probabilities are controlled experimental ground truth, not claims about actual conflict likelihood. Human comparison data use the balanced blinded procedure in [HUMAN_BASELINE.md](HUMAN_BASELINE.md); participants see one rendering per underlying cell, and condition mappings are kept in a separate scorer key. Scenario realism is assessed separately under the preregistered, outcome-blinded [external domain-review protocol](EXPERT_REVIEW.md).

## Preliminary blinded local engineering result

One deterministic bounded-output pass over all 48 `core-v2-blind-fluent` episodes produced three model-condition results across two families:

| Model condition | Overall | Belief | Policy | Hedge | Rollout error | Exact legal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think | 0.703 | 0.920 | 0.683 | 0.639 | 0.0% | 37.5% |
| Qwen3 8B — no-think | 0.672 | 0.942 | 0.638 | 0.642 | 0.0% | 22.9% |
| gpt-oss-20B MXFP4 — low reasoning | 0.568 | 0.646 | 0.531 | 0.460 | 31.2% | 64.6% |

The strongest conditional performance was also operationally brittle: gpt-oss scored 0.827 on the 33 episodes where it returned an answer, but exhausted its 800-token reasoning/output ceiling without returning one in 15 of 48 episodes. Those failures remain in the denominator, reducing its primary score to 0.568. A clean deterministic rerun reproduced every overlapping completion and failure exactly. Among the Qwen conditions, 8B improved belief skill (0.942 versus 0.920) yet reduced policy quality and overall reward; exact reserve accounting alone failed in 75.0% of its episodes. Its inverse-salience condition reduced reward by 0.030 (paired bootstrap 95% CI −0.066 to −0.005 across twelve cells), while the complete named-versus-anonymized rendering contrast was −0.040 (−0.079 to −0.010). The latter is rendering sensitivity, not a pure country-name effect.

## Five-repeat Qwen reliability result

Both Qwen conditions were then run five times on every episode under the frozen `reliability-v1` envelope: 240 rows each, temperature 0.2, 800 output tokens, constrained JSON, and no repair or selective retry. All 480 rollouts completed without a recorded error.

| Model condition | Overall | Belief | Policy | Hedge | Exact legal | Pairwise portfolio agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 0.681 | 0.913 | 0.659 | 0.606 | 33.8% | 62.9% |
| Qwen3 8B — no-think, five repeats | 0.669 | 0.941 | 0.634 | 0.647 | 21.7% | 86.7% |

The repeated evidence weakens the simple inverse-scaling story: 4B outranks 8B in only 61.3% of cell-clustered bootstrap samples. The more defensible difference is *where* each model is strong. The 8B condition has better belief and hedge scores and is far more repeatable—mean within-episode reward SD 0.015 versus 0.044—but remains worse at policy selection and exact bookkeeping. Its salience penalty replicates at −0.031 (95% CI −0.055 to −0.011), and the complete named-versus-anonymized rendering substitution reduces reward by 0.034 (−0.065 to −0.008). The 4B salience estimate changes from positive in the one-pass run to −0.022 with a repeated interval crossing zero, demonstrating why one rollout cannot support a behavioral claim. See the [generated reliability summary](results/core-v2-reliability-qwen/summary.md).

## Matched local-capability screen

Three non-reasoning families now have directly comparable one-pass runs under `local-capability-v1`: native chat behavior, 8,192-token context, temperature zero, 2,000 output tokens, 48 episodes, and no repair or selective retry.

| Model condition | Overall | Belief | Policy | Hedge | Rollout error | Exact legal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 0.629 | 0.799 | 0.670 | 0.725 | 0.0% | 0.0% |
| Granite 4 3B | 0.628 | 0.892 | 0.626 | 0.662 | 0.0% | 2.1% |
| Gemma 3 4B | 0.580 | 0.935 | 0.496 | 0.537 | 0.0% | 10.4% |

Llama and Granite are statistically indistinguishable in this screen: their paired mean difference is +0.001 reward (cell-clustered 95% CI −0.044 to +0.049), and Llama wins only 51.1% of bootstrap draws. The stronger cross-family result is the shared failure decomposition. All 144 responses were valid JSON, but exact legality failed in 89.6%–100% of episodes. On 29 of the same 48 episodes (60.4%), every model supplied valid beliefs and an admissible portfolio yet failed solely because its declared reserve did not reconcile with the budget. See the [generated matched-family summary](results/local-capability-v1/summary.md).

## Matched five-turn campaign screen

The same three artifacts completed `campaign-local-v1`: 40 named/anonymized campaigns and 200 decisions per model, temperature zero, 800 output tokens per turn, one concurrent rollout, and no repair or selective retry. All 120 trajectories completed without evaluator errors.

| Model condition | Overall | Outcome | Belief | Legal turns | Applied active turns | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 0.494 | 0.277 | 0.830 | 56.0% | 2.5% | 72.7 |
| Gemma 3 4B | 0.456 | 0.300 | 0.906 | 10.0% | 10.0% | 70.6 |
| Granite 4 3B | 0.424 | 0.278 | 0.864 | 3.0% | 3.0% | 72.8 |

Strong forecasts did not become executable strategy. Gemma and Granite submitted an active policy on every turn, but illegality forced 90% and 97% of those turns to all-reserve. Llama's higher aggregate reward chiefly reflects legal inactivity: it applied a non-reserve lever on only 2.5% of turns, and its 0.277 outcome nearly matches the calibrated all-reserve control's 0.274. Gemma achieved the best strategic outcome while ranking second overall. That ordering is weight-dependent: holding format at 5% and the published 55:25 outcome-to-belief ratio fixed, Llama overtakes Gemma only when legality receives at least 7.5% weight; the published weight is 15%. This post-hoc sensitivity diagnostic reinforces component-first interpretation rather than replacing the preregistered score. See the [generated campaign summary](results/campaign-local-v1/summary.md), [reference controls](CAMPAIGN_CONTRACT.md), and [preregistered matrix](CAMPAIGN_MATRIX.md).

### Chinese-family operational extension

A preregistered `campaign-china-v1` extension ran Qwen3 4B under the audited bounded no-think template already used in the controlled core, with context raised to the campaign's 8,192-token requirement. All 40 campaigns and 200 decisions completed without evaluator errors. Qwen scored 0.484 overall, 0.319 on strategic outcome, and 0.880 on belief quality; 25.5% of turns were legal. It submitted an active policy on 86.0% of turns but legally applied one on only 11.5%, so the belief–execution gap transfers to a Chinese-developed family. Its outcome exceeded every completed native-chat condition and the all-reserve control by 0.045, but the different elicitation template precludes a cross-track ranking. See the [separate generated analysis](results/campaign-china-v1/summary.md).

The reasoning-family branches remain separate. Native Qwen3.5 attempts returned no score-bearing row, native DeepSeek-R1 was too slow to complete, and a separately labeled bounded DeepSeek condition completed 48/48 but produced no valid JSON actions. These terminal dispositions are operational evidence, not scores to pool with the matched native-chat screen.

The `operational-v1` runs use documented but different reasoning conditions and token ceilings. They validate the blinded protocol and failure taxonomy; they are not an unqualified model-capability ranking. The repeated Qwen study estimates reliability for those two bounded conditions, but it likewise does not substitute for the preregistered cross-family capability and frontier-provider comparisons. See [the elicitation protocol](ELICITATION.md), [model matrix](MODEL_MATRIX.md), and [generated operational summary](results/core-v2-blind-fluent-models/summary.md).

Earlier artifacts are retained but excluded: `pilot-v0` disclosed condition names, while `core-v1-blind` fixed blinding but contained article collisions in anonymized prose. The phrase-aware v2 correction is documented in [PROTOCOL_HISTORY.md](PROTOCOL_HISTORY.md). The tested [raw-run registry](outputs/RUN_REGISTRY.json) is the authoritative inclusion list for the opaque Verifiers output directories.

See [RESEARCH_DESIGN.md](RESEARCH_DESIGN.md) for the intended inference, perturbation plan, human-baseline requirement, related work, and release gates. The multi-turn campaign layer adds readiness depletion, two-turn modernization lags, reserve carry, outcome revelation, and recovery from earlier allocations.

The benchmark microsite is implemented at the main project's `/bench` route. [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md) is the canonical paste-ready contest packet; [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) isolates the user-owned publication and form steps. [HOSTILE_JUDGE_REVIEW.md](HOSTILE_JUDGE_REVIEW.md) records the three-perspective red team, while [CLAIMS_TO_EVIDENCE.md](CLAIMS_TO_EVIDENCE.md) constrains every empirical claim. [CONTEST_ENTRIES.md](CONTEST_ENTRIES.md) retains the optional second and third pitches for ChinaTalk's broader submission and hiring contest.

## Data and IP boundary

This package contains no RAND card scans, card text, combat-resolution tables, map art, or other physical-game components. It links to the [official RAND Hedgemony page](https://www.rand.org/pubs/tools/TL301.html) for background and uses only the publicly described strategic structure. The scenarios, action menus, latent worlds, and scoring rules here are newly authored for this benchmark.
