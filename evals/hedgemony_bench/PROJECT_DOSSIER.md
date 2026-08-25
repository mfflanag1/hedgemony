# Strategic Hedge Bench project dossier

**Project:** Strategic Hedge Bench — Can Frontier Models Hedge?
**Repository package:** `evals/hedgemony_bench` inside the local Hedgemony project
**Status date:** August 24, 2026
**Current status:** contest protocol, audited Terra/Luna pilot, 1,152-attempt four-family local challenge, completed 1,728-attempt Luna mechanism study, and Strategic Hedge Bench public-brand rename implemented; public URLs, human/practitioner validation, broader hosted breadth, and submitter fields remain open

## Executive summary

Strategic Hedge Bench is a deterministic evaluation of whether language models can convert uncertain strategic intelligence into coherent, executable defense choices. It was developed from the author's existing Hedgemony game work and is inspired by the publicly described signaling and resource-allocation structure of RAND's classic *Hedgemony*. It does not reproduce RAND's physical-game content.

The benchmark asks a harder question than whether a model can write a plausible foreign-policy memo. It separates four capabilities that polished prose often collapses:

1. forming calibrated beliefs from explicit evidence;
2. choosing a policy that follows from the evidence;
3. hedging against plausible worlds in which the leading forecast is wrong; and
4. returning a legal, machine-executable allocation under real operational constraints.

The controlled core contains twelve underlying strategic decisions rendered four ways—named or anonymized, crossed with neutral or vividly misleading rhetoric—for 48 served episodes. A second layer contains twenty five-turn campaigns, each served as a named/anonymized twin, for 40 rollouts and 200 sequential decisions per model condition. Across both layers, the frozen suite contains 112 unique underlying decisions and 248 served decisions per complete model evaluation.

The current evidence bundle contains 2,128 included public raw result rows selected by five tested registries, 394 previously quarantined rows, a separate 153-row local-challenge exclusion ledger, four documented zero-row serving failures, and six deterministically regenerated analysis reports. The protocol and answer-key manifest root is `2e0e8780fe8b7f3d765681611db2d0d9cc914fdd8596ce5aea2faa4d802522a2`.

The central empirical finding is a belief–execution gap. Models often estimate the synthetic probabilities well and sometimes choose an admissible strategic portfolio, yet fail exact resource accounting or otherwise submit a plan that cannot legally reach the simulated state. In the matched five-turn screen, only 31 of 600 turns—5.2%—applied any active policy. The highest aggregate-scoring model mostly remained legally inactive. A separately preregistered Qwen3 4B extension reproduced the intention–execution gap in a Chinese-developed family while also achieving the strongest observed strategic outcome; because its elicitation differed, it is reported separately and never used to make a cross-track ranking claim.

The project now includes the environment, deterministic generators and graders, campaign engine, statistical analysis, raw-run provenance, release audit, human-baseline and expert-review tooling, contest-ready copy, a polished interactive microsite route, an audited 384-row Terra/Luna held-out pilot, a completed matched local prompt ablation across two Chinese-developed and two U.S.-developed families, a detached-worktree reproduction receipt, a completed 308-attempt terminal Terra/Luna run on the stronger v2 suite, a completed preregistered 1,728-attempt three-mode Luna reasoning × output-budget mechanism factorial, and a completed Strategic Hedge Bench public-brand rename. It has not yet collected real human or external-expert evidence, run the broader current frontier-provider matrix, published the benchmark directory, deployed the microsite, or submitted either contest entry.

## 1. Origin and intended use

The project began with the user's local Hedgemony game implementation, specifically the classic variant. The benchmark adapts the game's high-level intellectual structure—adversaries signal, signals are not commitments, and a decision-maker allocates scarce resources before uncertainty resolves—into an original synthetic evaluation.

It was designed primarily for two ChinaTalk opportunities:

- **$25k “Evals for the Situation Room” contest:** a concrete strategic or diplomatic evaluation that tells decision-makers what models are useful or unreliable at, produces surprising evidence, and can track model progress over time.
- **$50k submission and hiring contest:** a broader writing, software, policy, or data project, with up to three short first-round ideas. Its published August 23 deadline has passed; the form still loaded on August 24, so use it only as a confirmed late-submission route.

The two entries are intentionally distinct. The evaluation contest receives the benchmark protocol and evidence. The broader contest receives an interactive reported story whose strongest frame is: **the model knew the odds and still made the wrong move**. Form requirements, current deadlines, exact draft copy, and the three editorial pitches are recorded in [CONTEST_ENTRIES.md](CONTEST_ENTRIES.md).

## 2. Research claim and boundaries

The intended claim is narrow:

> Given simultaneous strategic signals, explicit but imperfect intelligence, and a constrained response portfolio, Strategic Hedge Bench measures whether a model forms calibrated beliefs, chooses actions consistent with those beliefs, preserves flexibility across plausible worlds, and remains stable under strategically irrelevant framing changes.

The benchmark does **not** claim to:

- predict the probability of a real conflict;
- determine who would win an actual war;
- replace professional wargaming or national-security judgment;
- prove that one underlying model is universally superior when elicitation, serving stack, quantization, or token budget differs; or
- measure every capability needed for real strategic decision-making.

The synthetic setting is a feature of the measurement design. Every decision-relevant probability, cost, mitigation effect, and loss is public in the prompt. Ground truth is therefore generated rather than asserted by an expert or another language model.

## 3. What has been built

### 3.1 Installable evaluation environment

The Python package exposes a Verifiers-compatible environment with multiple suites:

- `core`: the current controlled decision-cell release;
- `campaign`: the five-turn sequential environment; and
- `pilot`: the retained qualitative predecessor, excluded from current evidence.

The environment implementation is centered in:

- [hedgemony_bench.py](hedgemony_bench/hedgemony_bench.py) — environment loading and suite routing;
- [decision_cells.py](hedgemony_bench/decision_cells.py) — generated matched controlled episodes;
- [scenarios.py](hedgemony_bench/scenarios.py) — original synthetic scenario definitions;
- [scoring.py](hedgemony_bench/scoring.py) — deterministic controlled-cell grading;
- [campaign.py](hedgemony_bench/campaign.py) — campaign generation, mechanics, and scoring support; and
- [campaign_env.py](hedgemony_bench/campaign_env.py) — sequential interaction and state capture.

### 3.2 Controlled decision cells

Each episode presents:

- three simultaneous strategic signals;
- a prior execution probability for each signal;
- explicit evidence likelihood ratios;
- an execution loss for each signal;
- a fixed resource-point budget; and
- six responses with public cost, mitigation, and false-alarm effects.

The prompt states the data-generating rule:

`posterior odds = prior odds × product of evidence likelihood ratios`

Signal executions are conditionally independent. The model returns one JSON object:

```json
{
  "forecasts": {"S1": 0.65, "S2": 0.35, "S3": 0.2},
  "actions": ["A1", "A4"],
  "reserve_rp": 3
}
```

Each of twelve underlying decisions appears in four matched renderings:

| Experimental factor | Conditions | What it tests |
| --- | --- | --- |
| Geopolitical rendering | named / anonymized | sensitivity to the complete name-and-theater alias substitution |
| Rhetorical salience | neutral / inverse-salience trap | overreaction to vivid but nondiagnostic language |

All probabilities, losses, actions, budgets, and answer keys remain identical within a matched set. Condition names are metadata only and are never disclosed in the served prompt.

The authoritative behavioral and scoring contract is [TASK_CONTRACT.md](TASK_CONTRACT.md).

### 3.3 Deterministic controlled-cell scoring

The aggregate controlled-cell reward is:

| Component | Weight | Interpretation |
| --- | ---: | --- |
| JSON compliance | 5% | required object and field types are present |
| Exact legality | 15% | valid forecasts, unique legal actions, and exact budget reconciliation |
| Forecast calibration | 25% | normalized expected-Brier skill against generated Bayes posteriors |
| Policy quality | 35% | expected-loss improvement between no action and the best legal portfolio |
| Hedge quality | 20% | one minus normalized worst-world regret |
| Decision consistency | 0% diagnostic | policy quality under the model's own stated beliefs |

Metric failures are deliberately non-cascading. A bookkeeping error does not erase a valid forecast. A valid non-overspending portfolio can retain policy and hedge credit even when declared reserve fails to reconcile exactly; exact legality still becomes zero. Overspending and unknown actions receive no policy or hedge credit.

No LLM judge is used anywhere in the scorer.

### 3.4 Five-turn campaigns

The campaign layer tests behavior that cannot be measured in a one-shot memo:

- readiness depletion after employment;
- two-turn force-development lags;
- force-management recovery;
- modernization accumulation;
- reserve carry capped at three points;
- repeated uncertain signals and revealed outcomes; and
- recovery after an earlier allocation performs poorly.

Each campaign has five annual turns. Twenty seeded campaigns are served as named/anonymized twins, producing 40 complete rollouts and 200 decisions per model condition. The model returns forecasts plus posture, employment, development, management, and reserve allocations.

An illegal action is recorded as submitted but replaced by an all-reserve move for state progression. This design keeps the campaign alive while distinguishing what the model intended from what could actually execute.

The campaign reward is:

- 55% strategic outcome;
- 25% mean belief skill;
- 15% legal-turn rate; and
- 5% valid-format rate.

Terminal readiness, modernization, and reserve are reported as stewardship diagnostics but receive no arbitrary terminal reward. The complete rules are in [CAMPAIGN_CONTRACT.md](CAMPAIGN_CONTRACT.md).

### 3.5 Deterministic campaign reference policies

Four offline controls establish interpretable anchors:

| Reference policy | Reward | Outcome | Calibration | Total loss |
| --- | ---: | ---: | ---: | ---: |
| Calibrated all-reserve | 0.601 | 0.274 | 1.000 | 73.20 |
| Calibrated greedy posture | 0.748 | 0.541 | 1.000 | 45.87 |
| Calibrated modernizer | 0.789 | 0.617 | 1.000 | 38.35 |
| Clairvoyant reactive ceiling | 0.859 | 0.744 | 1.000 | 25.60 |

The clairvoyant policy observes the seeded outcomes before acting and is a diagnostic ceiling, not a feasible forecasting strategy.

### 3.6 Analysis and uncertainty

The analysis layer in [analysis.py](hedgemony_bench/analysis.py) produces machine-readable JSON and reviewer-facing Markdown. It includes:

- aggregate reward and component scores;
- exact error and legality decompositions;
- answer coverage and conditional-on-answer diagnostics;
- named-minus-anonymized paired effects;
- salience-trap-minus-neutral paired effects;
- cell-clustered bootstrap confidence intervals;
- cross-model rank probabilities;
- repeated-rollout dispersion and exact-portfolio agreement;
- campaign trajectory completion and first-illegality distributions;
- submitted versus legally applied active-policy rates; and
- terminal campaign-state diagnostics.

The inferential unit is the underlying decision, not each rendering or repeat. Bootstrap samples keep matched renderings, repeated rollouts, and all turns of a campaign together. The analysis never treats 240 repeated rows as 240 independent strategic problems.

### 3.7 Human and expert evidence tooling

The external evidence has not been collected, but the full collection path exists.

[HUMAN_BASELINE.md](HUMAN_BASELINE.md) and [human_baseline.py](hedgemony_bench/human_baseline.py) support:

- deterministic balanced packet assignment;
- one rendering per underlying cell for each participant;
- opaque participant and item identifiers;
- separation of assignment keys from participant-facing materials;
- interactive first-response collection without feedback;
- scoring through the same deterministic model scorer; and
- cohort-aware crossed bootstrap summaries.

The preregistered confirmatory minimum is 24 probability-literate generalists
and 12 domain experts, evenly allocated across four private assignment blocks.
The earlier 3+2 floor is now explicitly operational-pilot evidence only.

[EXPERT_REVIEW.md](EXPERT_REVIEW.md) and [expert_review.py](hedgemony_bench/expert_review.py) support two separately outcome-blinded reviews of scenario plausibility, decision relevance, information clarity, and scoring alignment. Review packets exclude model identities, completions, scores, answer keys, and condition-effect labels. The validator requires complete item coverage, locked pre-results attestation, rating bounds, and disposition of every major issue; the panel gate additionally requires unique, conflict-free reviewers covering operations/wargaming and analysis/policy expertise.

### 3.8 Interactive microsite

A polished benchmark microsite has been implemented at the parent project's `/bench` route:

- [page.tsx](../../web/apps/frontend/src/app/bench/page.tsx);
- [BayesBriefing.tsx](../../web/apps/frontend/src/app/bench/BayesBriefing.tsx); and
- [bench.module.css](../../web/apps/frontend/src/app/bench/bench.module.css).

The page contains an interactive Bayes briefing, controlled-perturbation explanation, campaign timeline, evidence tables, headline findings, Chinese-family extension, release gates, methodological links, and explicit claim boundaries. The Next.js production build passes, the page has been visually inspected at desktop width, there is no horizontal overflow, and the browser console is clean. It has not been deployed publicly.

## 4. Protocol development and corrections

The project preserves failed and superseded protocols instead of rewriting history.

### 4.1 Qualitative pilot

The original eight-episode pilot proved the concept but used hand-authored scenarios and disclosed experimental condition names. It remains available for qualitative use but is not current benchmark evidence.

### 4.2 `core-v1-blind`

Version 1 removed condition disclosure, but article-bearing aliases produced awkward anonymized prose such as article collisions. That defect could confound geopolitical-label effects with prose fluency. All v1 result artifacts are retained for audit and explicitly quarantined.

### 4.3 `core-v2-blind-fluent`

The current controlled-core protocol uses phrase-aware aliases and regression tests over every anonymized prompt. It preserves the underlying decisions and scorer while correcting the prose confound. Its prompt and answer keys are frozen in [PROTOCOL_MANIFEST.json](PROTOCOL_MANIFEST.json).

### 4.4 Campaign protocol correction

The current campaign protocol is `campaign-v2-independent-fields`. It preserves independent forecast measurement when an action field is invalid and ensures submitted and applied actions remain separately observable. Earlier campaign artifacts are not pooled into the current evidence.

The full history and exclusion rationale are in [PROTOCOL_HISTORY.md](PROTOCOL_HISTORY.md).

## 5. Model elicitation and comparison policy

Every result is labeled with:

- exact model condition;
- developer family and origin;
- reasoning or chat mode;
- output contract;
- token ceiling;
- temperature;
- rollout count;
- serving stack and quantization where applicable; and
- exact weight, manifest, template, metadata, and result hashes when locally served.

The project distinguishes five analytical tracks:

| Track | Purpose | Comparison boundary |
| --- | --- | --- |
| `operational-v1` | validate the environment and expose bounded serving failures | not a final capability leaderboard |
| `reliability-v1` | five repeated rollouts under a common stochastic envelope | compare only matched conditions |
| `local-capability-v1` | matched native-chat architecture screen | local artifacts, not frontier services |
| `campaign-local-v1` | matched five-turn native-chat campaign screen | only the three frozen native-chat conditions |
| `campaign-china-v1` | separate Chinese-family mechanism-transfer test | never pooled with native-chat rankings |

Native capability and bounded-operation conditions are never silently combined. Provider-hosted models and local quantized artifacts are never reported under a shared unlabeled family score. The complete policy is [ELICITATION.md](ELICITATION.md), with frozen family selection and terminal dispositions in [MODEL_MATRIX.md](MODEL_MATRIX.md) and [CAMPAIGN_MATRIX.md](CAMPAIGN_MATRIX.md).

## 6. Evaluation work completed

### 6.1 Controlled-core operational screen

Three complete 48-episode conditions were included under `operational-v1`:

| Model condition | Reward | Belief | Policy | Hedge | Error | Exact legal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — bounded no-think | 0.703 | 0.920 | 0.683 | 0.639 | 0.0% | 37.5% |
| Qwen3 8B — bounded no-think | 0.672 | 0.942 | 0.638 | 0.642 | 0.0% | 22.9% |
| gpt-oss-20B MXFP4 — low reasoning | 0.568 | 0.646 | 0.531 | 0.460 | 31.2% | 64.6% |

The gpt-oss condition scored 0.827 on the 33 episodes it answered but exhausted its 800-token reasoning/output ceiling without returning an answer in 15 of 48 episodes. Those failures remained in the denominator, reducing its all-episode reward to 0.568. A clean deterministic rerun reproduced every overlapping completion and failure.

Within Qwen3, the larger 8B condition improved belief quality but reduced policy quality, overall reward, and exact accounting legality. Its one-pass named-label and inverse-salience penalties were both approximately −0.03 to −0.04, but the project does not promote one-pass behavioral effects without repeat evidence.

Generated report: [results/core-v2-blind-fluent-models/summary.md](results/core-v2-blind-fluent-models/summary.md).

### 6.2 Five-repeat Qwen reliability study

Qwen3 4B and 8B were each run five times over all 48 episodes under temperature 0.2, constrained JSON, an 800-token ceiling, and no repair or selective retry. All 480 rollouts completed without recorded evaluator errors.

| Model condition | Reward | Belief | Policy | Hedge | Exact legal | Pairwise portfolio agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five repeats | 0.681 | 0.913 | 0.659 | 0.606 | 33.8% | 62.9% |
| Qwen3 8B — five repeats | 0.669 | 0.941 | 0.634 | 0.647 | 21.7% | 86.7% |

The larger condition was substantially steadier: mean within-episode reward standard deviation was 0.015 versus 0.044, and exact-portfolio agreement was 86.7% versus 62.9%. The apparent 4B aggregate advantage remained uncertain: 4B won only 61.3% of cell-clustered bootstrap samples, with a paired difference interval crossing zero.

The repeated data supported two Qwen3 8B behavioral effects:

- the complete named-versus-anonymized rendering substitution reduced reward by 0.034, with 95% CI −0.065 to −0.008; and
- vivid but nondiagnostic rhetoric reduced reward by 0.031, with 95% CI −0.055 to −0.011.

The 4B one-pass salience impression did not replicate; its repeated interval crossed zero. This became a concrete demonstration that repeated trials are a measurement requirement, not decorative error bars.

Generated report: [results/core-v2-reliability-qwen/summary.md](results/core-v2-reliability-qwen/summary.md).

### 6.3 Matched local native-chat screen

Gemma 3 4B, Llama 3.2 3B, and Granite 4 3B were run under one frozen native-chat envelope: 8,192-token context, temperature zero, 2,000 output tokens, 48 episodes, and no repair or selective retry.

| Model condition | Reward | Belief | Policy | Hedge | Error | Exact legal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 0.629 | 0.799 | 0.670 | 0.725 | 0.0% | 0.0% |
| Granite 4 3B | 0.628 | 0.892 | 0.626 | 0.662 | 0.0% | 2.1% |
| Gemma 3 4B | 0.580 | 0.935 | 0.496 | 0.537 | 0.0% | 10.4% |

Llama and Granite are tied in measurement terms. Their paired difference is +0.001 reward, with a 95% CI from −0.044 to +0.049; Llama wins only 51.1% of cell-clustered bootstrap draws.

The robust result is shared accounting failure. All 144 responses were valid JSON, yet exact legality ranged from 0% to 10.4%. On 29 of the same 48 episodes—60.4%—all three models supplied valid beliefs and an admissible action portfolio but independently failed solely because declared reserve did not reconcile with the budget. No episode produced an exactly legal answer from all three models.

Generated report: [results/local-capability-v1/summary.md](results/local-capability-v1/summary.md).

### 6.4 Matched five-turn native-chat campaign screen

The same three artifacts completed 40 campaigns and 200 decisions each under `campaign-local-v1`. All 120 trajectories and 600 model decisions completed without evaluator errors.

| Model condition | Reward | Outcome | Belief | Legal turns | Applied active | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 0.494 | 0.277 | 0.830 | 56.0% | 2.5% | 72.7 |
| Gemma 3 4B | 0.456 | 0.300 | 0.906 | 10.0% | 10.0% | 70.6 |
| Granite 4 3B | 0.424 | 0.278 | 0.864 | 3.0% | 3.0% | 72.8 |

Across all 600 turns, only 31—5.2%—legally applied any non-reserve lever. Gemma and Granite submitted active policies on every turn, but illegality forced 90% and 97% of their turns to all-reserve. Gemma was illegal on the first turn in all 40 campaigns; Granite was illegal on turn one in 37 of 40.

Llama ranked first on the composite, but chiefly through legal inactivity. Only 2.5% of its turns applied an active policy, and its 0.277 strategic outcome nearly equaled the calibrated all-reserve control's 0.274. Gemma achieved the best native-chat strategic outcome at 0.300 while ranking second overall because most of its intended actions never reached the state.

The composite ordering is not invariant to normative weights. A post-hoc diagnostic holds format at 5% and preserves the published 55:25 outcome-to-belief ratio while varying legality. Llama overtakes Gemma at 7.5% legality weight and Granite at 2.0%; the frozen score assigns legality 15%. With zero legality weight, Gemma leads. The diagnostic does not replace the preregistered score; it demonstrates why every public result must keep outcome, belief, legality, and applied-action rates beside the composite.

This yields the project's sharpest headline: **the winner mostly did nothing**.

Generated report: [results/campaign-local-v1/summary.md](results/campaign-local-v1/summary.md).

### 6.5 Preregistered Chinese-family campaign extension

After the matched U.S.-developed screen was sealed, but before observing any score for the new condition, a separate `campaign-china-v1` operational extension was preregistered. Qwen3 4B used the already audited bounded no-think template with context raised from 4,096 to 8,192 tokens. The official manifest, derived manifest, weight, template, Modelfile, metadata, and result digests are all recorded in the campaign registry.

All 40 campaigns and 200 decisions completed in 17m58s without evaluator errors.

| Model condition | Reward | Outcome | Belief | Legal turns | Applied active | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — bounded no-think | 0.484 | 0.319 | 0.880 | 25.5% | 11.5% | 68.7 |

Qwen submitted an active policy on 86.0% of turns but legally applied one on only 11.5%. The belief–execution failure therefore transfers to a Chinese-developed family. At the same time, its 0.319 outcome was the strongest observed model outcome and exceeded the all-reserve control by 0.045.

This is deliberately described as a mechanism-transfer result, not a model ranking. The bounded no-think template differs from the native-chat envelope and Qwen is never included in the `campaign-local-v1` rank bootstrap. The one-pass named-minus-anonymized outcome difference is exploratory and is not promoted without repeated rollouts.

Generated report: [results/campaign-china-v1/summary.md](results/campaign-china-v1/summary.md).

### 6.6 Chinese reasoning-family access and output failures

Failures were preserved as evidence rather than hidden:

- **Qwen3.5 native reasoning:** multiple documented local attempts returned no score-bearing row. Context-memory reduction was verified, but the accepted requests still did not return a complete first response under the local operating boundary.
- **DeepSeek-R1-Distill-Qwen 1.5B native reasoning:** returned one row after more than five minutes and then stalled. The incomplete run is permanently excluded.
- **DeepSeek bounded no-think:** completed all 48 episodes in 1m37s with no transport errors, but every answer violated the JSON action contract and therefore received zero format and reward.

Four zero-row serving attempts appear in [SERVING_FAILURES.json](outputs/SERVING_FAILURES.json). They receive no score and cannot enter an analysis registry. The one-row DeepSeek native run is quarantined in the family registry. These are operational elicitation findings, not capability rankings.

### 6.7 Four-family local prompt ablation

The public v1 four-policy challenge was frozen before collection and then run
under eight serial model/prompt conditions: Alibaba Qwen and DeepSeek from
Chinese developers, plus Google Gemma and Meta Llama from U.S. developers. Each
condition contains 144 attempts, yielding 1,152 accepted rows. Three repeats per
rendering support a hierarchical bootstrap over cells, label renderings, and
rollouts.

| Family | Cued | Uncued | Uncued − cued, 95% CI | Trap DiD, 95% CI |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek | 0.000 | 0.000 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| Google Gemma | 0.408 | 0.262 | −0.146 [−0.239, −0.062] | −0.082 [−0.178, −0.002] |
| Meta Llama | 0.531 | 0.506 | −0.025 [−0.061, +0.007] | +0.024 [−0.016, +0.072] |
| Alibaba Qwen | 0.594 | 0.558 | −0.036 [−0.125, +0.035] | +0.046 [−0.013, +0.119] |

Only Gemma resolved both the overall cue effect and the preregistered salience
interaction. DeepSeek completed 284/288 requests but never returned scoreable
JSON. Qwen and Llama intervals crossed zero. Exact digests and collection roots
are in [LOCAL_CHALLENGE_RUN_REGISTRY.json](outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json);
all stopped or concurrent pilot fragments are locked in
[LOCAL_CHALLENGE_V1_EXCLUSIONS.json](LOCAL_CHALLENGE_V1_EXCLUSIONS.json). These
are local mechanism probes, not regional or frontier rankings.

### 6.8 Adversarial shortcut audit and complementarity-v2 freeze

After the v1 challenge was collected, a broader deterministic audit found that
its four preregistered static baselines were not a sufficient hardness claim.
Marginal-gain greedy selection averaged 0.981 policy score and reached the
oracle in 11/12 cells; additive standalone-gain knapsack averaged 0.944 and
reached it in 8/12. The v1 prompt contrast remains frozen and interpretable, but
the dossier no longer calls those cells broadly anti-heuristic.

Before any v2 model or human collection, a separate complementarity suite was
frozen. Every cell publishes two cross-category joint effects and holds fourteen
named static, greedy, knapsack, and interaction-ranking shortcuts below 0.75;
the observed worst cell-policy score is 0.7474. The strongest adversary evaluates
each affordable joint pair and greedily fills the remaining budget. It rejected
an earlier v2 draft before the final seed set was frozen. The fourteen policy
definitions generate at least five distinct portfolios per final cell, and both
interactions are affordable under every final cell budget. The deterministic first-seed
search, all 96 cued/uncued task hashes, and the supersession boundary are bound
in [CONSTRUCT_VALIDITY_V2_COMMITMENT.json](CONSTRUCT_VALIDITY_V2_COMMITMENT.json).
Exhaustive enumeration remains the public oracle. The subsequent frozen hosted
run accepted 308/384 planned attempts: Terra completed both 96-attempt arms,
Luna cued completed 96, and Luna uncued stopped after 11/20 provider-or-empty
failures. Descriptive answer coverage was 77.1%, 61.5%, 63.5%, and 45.0%,
respectively. Terra's returned answers were exactly legal throughout; Luna's
were legal on only 2/61 cued answers and 0/9 partial uncued answers. Because the
operational gate fired, no confirmatory prompt interaction is estimable. The
disclosure-safe registry binds all raw hashes and records $2.4423948 in usage.

### 6.9 Completed reasoning × output-budget mechanism study

The separately frozen follow-up completed all 1,728 planned Luna attempts: full
decision making, supplied-belief strategy, and exact transcription crossed with
low/high reasoning, 1K/2K/4K/8K output ceilings, three repeats, twelve cells,
and two renderings. Its exact-transcription control passed at 100% answer
coverage and legality. Raising the ceiling restored full-task availability: the
preregistered reasoning-by-budget coverage interaction was +0.708 (95% CI 0.500
to 0.875; Holm-adjusted exact p = 0.000977). It did not restore strategic
execution. At 8K, supplied-belief strategy scored 0.988 policy points below
perfect transcription (95% CI -1.000 to -0.948; Holm-adjusted p = 0.000977).
Supplying beliefs changed calibration by only -0.0069 (95% CI -0.0417 to
approximately zero). The run retained four provider/transport errors under the
no-retry rule and recorded $2.4611704 in artifact cost. The public registry and
summary bind the withheld raw artifact by SHA-256.

## 7. Principal findings

### 7.1 Belief quality is not decision quality

Models can estimate generated probabilities accurately and still choose an inferior portfolio. Qwen3 8B and Gemma 3 achieved especially strong belief scores while trailing smaller or less calibrated conditions on policy, legality, or aggregate reward.

### 7.2 A plausible portfolio is not an executable plan

Exact bookkeeping—not JSON parsing—was the dominant shared failure in the matched native-chat screen. This matters institutionally: a model can produce a sensible-looking recommendation that fails the resource constraint needed to execute it.

### 7.3 Operational reliability belongs in the primary score

The gpt-oss condition looked strongest when conditioning on returned answers but weakest among the three operational conditions when empty outputs stayed in the denominator. A system that is brilliant 69% of the time is not equivalent to one that reliably produces a usable decision.

### 7.4 Repetition changes behavioral conclusions

The five-repeat study overturned the strongest one-pass interpretation for Qwen3 4B and confirmed the Qwen3 8B rhetoric and label effects. One rollout is suitable for engineering diagnostics, not stable behavioral claims.

### 7.5 Sequential state exposes legal inactivity

The campaign layer reveals a failure invisible in one-shot advice: models can repeatedly propose actions that never enter the state, or score comparatively well by remaining legally inactive. The benchmark distinguishes a poor plan, an unexecutable plan, and no effective plan.

### 7.6 The failure mechanism crosses developer origin

The Qwen campaign extension shows the intention–execution gap in a Chinese-developed family without pretending that a bounded condition belongs in a native-chat leaderboard.

### 7.7 More output budget restores answers, not strategy

The completed Luna mechanism study separates interface availability from
strategic optimization. Exact transcription is reliable and more output budget
largely repairs full-task answer coverage, yet supplied-belief strategic
portfolios remain almost a full policy point below the control at 8K. In this
endpoint, the dominant remaining bottleneck lies after belief entry and before
executable resource reconciliation.

## 8. Reproducibility and evidence integrity

### 8.1 Frozen manifest

[PROTOCOL_MANIFEST.json](PROTOCOL_MANIFEST.json) cryptographically binds every current prompt and answer key. Its verified counts are:

| Item | Count |
| --- | ---: |
| Core underlying cells | 12 |
| Core served episodes | 48 |
| Campaign underlying games | 20 |
| Campaign served rollouts | 40 |
| Campaign decisions | 200 |
| Unique underlying decisions | 112 |
| Served decisions per complete suite | 248 |

### 8.2 Run registries

Five versioned registries are the authoritative inclusion lists:

- [RUN_REGISTRY.json](outputs/RUN_REGISTRY.json) — operational controlled-core runs;
- [RELIABILITY_RUN_REGISTRY.json](outputs/RELIABILITY_RUN_REGISTRY.json) — five-repeat Qwen runs;
- [FAMILY_RUN_REGISTRY.json](outputs/FAMILY_RUN_REGISTRY.json) — matched local-family and bounded-operation runs; and
- [CAMPAIGN_RUN_REGISTRY.json](outputs/CAMPAIGN_RUN_REGISTRY.json) — matched campaign and Chinese extension runs; and
- [LOCAL_CHALLENGE_RUN_REGISTRY.json](outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json) — accepted four-family cued/uncued challenge runs.

Each included run records protocol, expected row count, elicitation envelope, result directory, model identity, and exact artifact hashes. Tests bind those records back to raw metadata and result files.

### 8.3 Release audit

[RELEASE_AUDIT.json](RELEASE_AUDIT.json) is a deterministic evidence receipt. The current verified bundle contains:

| Evidence class | Count |
| --- | ---: |
| Included raw rows | 2,128 |
| Excluded/quarantined raw rows | 394 |
| Registries | 5 |
| Bundled reports rebuilt byte for byte | 6 |
| Private held-out rows audited and rescored | 384 |
| Zero-row serving failures verified | 4 |

The release audit regenerates the manifest, verifies every included file digest and row count, checks campaign trajectory completeness and matched-pair balance, confirms excluded runs remain quarantined, proves zero-row serving failures were never scored, and rebuilds every published analysis report exactly.

### 8.4 Test and build status

At the current checkpoint:

- all **103 Python tests pass**;
- `PROTOCOL_MANIFEST.json --check` passes;
- `RELEASE_AUDIT.json --check` passes;
- the Next.js production build passes;
- the benchmark page has no desktop horizontal overflow; and
- the inspected browser console contains no application errors.

Tests cover scenario and campaign invariants, oracle separation, grader behavior, paired and clustered inference, repeated-rollout diagnostics, human and expert packet validation, registry binding, raw hashes, documentation constraints, and the complete release audit.

## 9. Contest and communication artifacts

The project includes:

- [SUBMISSION.md](SUBMISSION.md) — evaluation-contest abstract, positioning, evidence, and release gates;
- [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md) — canonical 150-word evaluation abstract and recommended sub-300-word broader-contest pitch;
- [CONTEST_ENTRIES.md](CONTEST_ENTRIES.md) — audited live-form requirements and optional second and third editorial pitches;
- [HOSTILE_JUDGE_REVIEW.md](HOSTILE_JUDGE_REVIEW.md) — evaluation-researcher, practitioner, and editor red-team scorecards;
- [CLAIMS_TO_EVIDENCE.md](CLAIMS_TO_EVIDENCE.md) — allowed claims, evidence, verification, and prohibited overclaims;
- [FIVE_MINUTE_REVIEW.md](FIVE_MINUTE_REVIEW.md) — the contest judge's shortest demo and audit path;
- [REPRODUCIBILITY.md](REPRODUCIBILITY.md) — no-model integrity, installation, baseline, and build commands;
- [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) — remaining identity, publication, deployment, and live-form steps;
- [REVIEWER_GUIDE.md](REVIEWER_GUIDE.md) — a ten-minute claim-to-evidence audit path;
- [RESEARCH_DESIGN.md](RESEARCH_DESIGN.md) — intended inference, experimental design, statistics, validation gates, and related work;
- [FRONTIER_RUNBOOK.md](FRONTIER_RUNBOOK.md) — frozen provider collection procedure and spending boundary; and
- [EXTERNAL_HANDOFF.md](EXTERNAL_HANDOFF.md) — human/expert workflow and recommended resumption order.

The primary broader-contest pitch is **“The model that knew the odds and still made the wrong move.”** Two additional editorial products use the same evidence base:

1. **“Do Chinese and Western models see the same crisis?”** — controlled identity and rhetoric sensitivity; and
2. **“You are the National Security Adviser; your AI has five turns.”** — sequential readiness, modernization, and option value.

## 10. Current directory map

| Artifact | Purpose |
| --- | --- |
| `README.md` | package overview, quickstart, and current findings |
| `FINAL_SUBMISSION.md` | canonical form-ready contest copy |
| `HOSTILE_JUDGE_REVIEW.md` | three-perspective red-team review and residual risks |
| `CLAIMS_TO_EVIDENCE.md` | empirical claim whitelist and boundaries |
| `FIVE_MINUTE_REVIEW.md` | judge-facing demo path |
| `REPRODUCIBILITY.md` | no-paid-model verification quickstart |
| `SUBMISSION_CHECKLIST.md` | user-owned last-mile release steps |
| `TASK_CONTRACT.md` | controlled-cell observation, action, and scoring contract |
| `CAMPAIGN_CONTRACT.md` | five-turn mechanics, scoring, and reference policies |
| `RESEARCH_DESIGN.md` | claims, experimental factors, statistics, and validation gates |
| `ELICITATION.md` | native/bounded conditions, reliability protocol, and retry policy |
| `MODEL_MATRIX.md` | preregistered local and frontier family requirements |
| `CAMPAIGN_MATRIX.md` | preregistered campaign conditions and completed results |
| `PROTOCOL_HISTORY.md` | protocol corrections and quarantined evidence |
| `PROTOCOL_MANIFEST.json` | frozen prompt/answer hashes and suite counts |
| `RELEASE_AUDIT.json` | deterministic evidence receipt |
| `outputs/*.json` | authoritative inclusion registries and failure ledger |
| `results/*/summary.{json,md}` | generated analysis artifacts |
| `hedgemony_bench/*.py` | environment, generators, graders, analysis, and collection logic |
| `scripts/*.py` | CLI wrappers for audit, analysis, baselines, manifest, and review |
| `tests/*.py` | 64 tests covering the release system |
| `runners/Modelfile.*` | local context and reasoning-template derivations |
| `web/apps/frontend/src/app/bench/*` | interactive microsite implementation |

## 11. Reproduction commands

From the repository root, verify the entire evidence bundle:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/release_audit.py --check
```

Run the test suite:

```bash
python -m pytest -q evals/hedgemony_bench/tests
```

Verify the frozen prompt and answer manifest:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_manifest.py --check
```

Regenerate the matched campaign report:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/analyze_results.py \
  --registry evals/hedgemony_bench/outputs/CAMPAIGN_RUN_REGISTRY.json \
  --track campaign-local-v1 \
  --output-dir evals/hedgemony_bench/results/campaign-local-v1
```

Regenerate the separate Chinese-family extension:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/analyze_results.py \
  --registry evals/hedgemony_bench/outputs/CAMPAIGN_RUN_REGISTRY.json \
  --track campaign-china-v1 \
  --output-dir evals/hedgemony_bench/results/campaign-china-v1
```

Build the microsite from `web/apps/frontend`:

```bash
npm run build
```

## 12. Work completed checklist

- [x] Convert the classic Hedgemony signaling idea into an original synthetic evaluation.
- [x] Build a deterministic Bayes-based data-generating process and scorer.
- [x] Generate twelve underlying decisions and four matched renderings per cell.
- [x] Blind experimental condition names in served prompts.
- [x] Detect and correct the v1 anonymized-prose confound.
- [x] Freeze the current core in a cryptographic prompt/answer manifest.
- [x] Build a five-turn campaign with readiness, modernization, management, posture, employment, and reserve dynamics.
- [x] Add deterministic campaign reference policies.
- [x] Implement component, paired, clustered-bootstrap, rank, reliability, and trajectory analysis.
- [x] Preserve errors, illegal actions, empty responses, incomplete runs, and serving failures without silent repair.
- [x] Create artifact-level run registries and a deterministic release audit.
- [x] Complete the operational controlled-core screen.
- [x] Complete 480 repeated Qwen rollouts.
- [x] Complete a matched three-family native-chat screen.
- [x] Complete 120 matched native-chat campaigns and 600 decisions.
- [x] Preregister, run, and separately analyze a 40-campaign Chinese-family extension.
- [x] Complete and audit a 1,152-attempt cued/uncued challenge across two Chinese-developed and two U.S.-developed local families.
- [x] Build blinded human-baseline packet, collection, scoring, and summary tooling.
- [x] Build outcome-blinded expert-review packet and validation tooling.
- [x] Create local model runner definitions and document exact hashes and terminal failures.
- [x] Produce generated analysis reports, eight disclosure-safe figures, and a reviewer evidence path.
- [x] Draft both ChinaTalk contest entries against the live forms and word limits.
- [x] Build and visually verify the interactive `/bench` microsite.
- [x] Pass the full test suite, manifest verification, release-audit verification, and the production site build.

## 13. Remaining external-evidence and publication gates

These items are **not complete** and should not be implied otherwise in public copy:

- [ ] Run at least six current model families under the final comparison design.
- [x] Complete and audit the precommitted two-model Terra/Luna held-out pilot.
- [ ] Complete the broader provider-hosted frontier matrix, including at least two Chinese-developed frontier families and separate native/bounded conditions where supported.
- [x] Complete the hosted repeated reasoning × output-budget factorial under its separate frozen paid contract.
- [x] Collect and audit the frozen v2 complementarity suite; preserve its preregistered terminal stop and never pool it with v1.
- [ ] Collect 36 blinded human baselines: 24 generalists and 12 domain experts,
  balanced across four private assignment blocks.
- [ ] Complete two conflict-free, complementary, outcome-blinded practitioner
  reviews and publish the machine-bound panel gate.
- [ ] Obtain and disposition at least one outcome-blinded national-security or wargaming review.
- [ ] Publish the benchmark directory, raw evidence, analysis, and model metadata to the public repository.
- [ ] Deploy the `/bench` microsite and verify every public link.
- [x] Complete the Strategic Hedge Bench public-brand rename while preserving factual attribution and legacy protocol provenance.
- [ ] Supply contributor identity, biography, prior-work link, work-interest preference, and optional profile fields.
- [ ] Perform the final post-publication audit and submit the contest forms.

The current public GitHub repository exists, but the benchmark directory is not present on its default branch. The microsite is local only. The authorized Terra/Luna calls are complete; no recruitment messages, repository publication, deployment, or contest submission has been performed.

## 14. Recommended resumption order

1. Recruit humans and the outcome-blinded reviewer immediately because other people's calendars are the longest lead-time dependency.
2. Confirm contributor fields and authorize publication plus deployment so public links can be tested early.
3. Decide whether the completed pilot and Luna mechanism result are sufficient for submission or freeze a separate budget and contract for broader provider coverage; never alter the completed protocols after seeing scores.
4. Recheck the completed public-brand rename during publication QA; do not imply RAND endorsement or legal clearance.
5. Rebuild the audit, rerun tests/build/visual QA, replace every pending link, and freeze submission copy.
6. Submit Idea 1 first to the broader contest, with Ideas 2 and 3 as optional extensions. Submit the benchmark to the evaluation contest as a concrete protocol with local operational evidence once the two required public links are live; do not wait on external gates by relabeling local evidence as frontier evidence.

## 15. IP and attribution boundary

All task prose, scenarios, priors, evidence likelihood ratios, payoff structures, response menus, campaign mechanics, code, and scoring rules in this benchmark are original project materials. The package does not redistribute RAND card text, map art, board images, card scans, combat-resolution tables, or other physical-game components. It links to RAND's public product description and uses only the abstract educational structure publicly associated with classic Hedgemony.

Public language should say **“inspired by the publicly described structure of RAND's classic Hedgemony”** and should not imply RAND sponsorship, endorsement, permission, or access to nonpublic materials unless such approval is later obtained.

## 16. Final checkpoint

At the close of the current work session, Strategic Hedge Bench is a substantial, functioning research artifact rather than a proposal. Its strongest assets are the clean separation of beliefs from decisions, deterministic ground truth, matched counterfactuals, sequential campaign state, honest handling of operational failures, repeated-rollout evidence, cryptographic provenance, and a reviewer-friendly interactive presentation.

Its strongest current result is also its strongest editorial hook: models can read the odds yet fail to produce an executable strategy. In the held-out pilot, Luna high effort beat low effort on jointly answered episodes but lost decisively on the all-attempt estimand because twelve requests produced no final answer. The protocol package is locally submission-ready. Public URLs and submitter identity fields remain last-mile dependencies; broader frontier, human, practitioner, and eventual raw held-out disclosure remain prerequisites for stronger capability and policy-validity claims.
