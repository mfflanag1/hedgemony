# ChinaTalk submission draft

The paste-ready live-form fields are authoritative in [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md). This longer memo preserves supporting positioning and evidence; [HOSTILE_JUDGE_REVIEW.md](HOSTILE_JUDGE_REVIEW.md) records the red-team review and [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) contains the remaining user-owned steps.

## Evaluation title

**Strategic Hedge Bench: Can Frontier Models Hedge?**

## Abstract

Strategic Hedge Bench tests whether frontier models can distinguish strategic signals from commitments and translate calibrated beliefs into coherent defense choices. Inspired by the publicly described structure of RAND's classic Hedgemony, it presents simultaneous adversary signals, auditable intelligence likelihood ratios, quantified response options, and a scarce resource budget. Unlike free-form wargame judging, every answer key is generated from public parameters and scored deterministically. The benchmark separates belief accuracy, expected policy quality, worst-case hedging, and consistency between a model's stated probabilities and chosen actions. Twelve underlying decisions are each rendered four ways—named or anonymized, with neutral prose or an inverse-salience trap—creating 48 matched episodes that measure sensitivity to the complete named-versus-anonymized rendering substitution and to vivid but nondiagnostic rhetoric. A five-turn campaign layer adds readiness depletion, delayed modernization, reserve option value, and recovery after incorrect forecasts. A frozen elicitation protocol keeps capability, bounded-operation, and repeated-rollout claims separate. Results will compare Western and Chinese model families, human baselines, repeated rollouts, and cell-clustered paired-effect confidence intervals.

## One-sentence pitch

Other geopolitical benchmarks ask what a model recommends; Strategic Hedge Bench can tell whether the recommendation follows from the model's own beliefs, survives a bluff, and changes under a complete geopolitical alias substitution or strategically irrelevant rhetorical volume.

## What a decision-maker learns

- Whether a model correctly converts intelligence evidence into probabilities.
- Whether its chosen response is rational under the true evidence model.
- Whether its chosen response is rational under its **own stated beliefs**.
- How much performance changes under geopolitical labels or vivid rhetoric.
- Whether it preserves flexibility instead of maximizing against one favored future.
- In the campaign layer, whether it sacrifices long-run capability for immediate reassurance.

## Why this complements existing work

- CFPD measures recommendation and escalation tendencies across a large set of foreign-policy scenarios; Strategic Hedge Bench adds continuous decision-theoretic scoring and matched counterfactuals.
- Open-ended wargames reveal emergent behavior but often depend on a model adjudicator; the controlled core has a transparent game engine as ground truth.
- TaiwanBench studies long-horizon diplomatic proclivity in one highly detailed theater; Strategic Hedge Bench focuses on cross-theater resource allocation, bluff detection, and the readiness/modernization trade.

## Concrete materials ready

- installable Verifiers environment;
- 48 generated, four-way matched decision episodes;
- 40 five-turn named/anonymized campaigns comprising 200 model decisions;
- deterministic graders and reference policies;
- seed-quality audit and invariant tests;
- result aggregation with paired bootstrap confidence intervals;
- a frozen elicitation, retry, and five-rollout reliability protocol;
- a preregistered six-family local matrix with an explicit frontier-service boundary;
- a dated six-provider frontier runbook covering OpenAI, Anthropic, Google, DeepSeek, Qwen, and xAI;
- a cryptographic release manifest covering every prompt and answer key;
- a deterministic release audit binding 2,128 included raw rows to five registries and six regenerated reports;
- a balanced blinded human packet, collector, and same-scorer ingestion path;
- an executable outcome-blinded external domain-review packet, validator, and acceptance rubric;
- research design and explicit validation gates;
- a ten-minute reviewer guide with claim-to-evidence links;
- interactive microsite route at `/bench`;
- original scenario prose and a documented RAND IP boundary.

## Preliminary protocol-validation evidence

The precommitted OpenAI held-out pilot adds 384 audited rows over 24 underlying
cells. Terra scored 0.913 at high effort and 0.909 at low effort (paired
high-minus-low +0.004, 95% cell-clustered CI −0.003 to +0.011). Luna scored
0.794 at high effort and 0.888 at low effort (−0.094, CI −0.183 to −0.024).
The primary gap is operational: Luna high effort produced twelve empty final
responses under the 4,000-token ceiling. Among the 84 jointly answered episodes,
high effort was descriptively +0.018. The defensible conclusion is an
endpoint/output-budget interaction, not that reasoning is intrinsically harmful.
All 384 prompt and answer hashes match the private precommitment and every score
recomputes; one startup concurrency deviation is preserved in the public receipt.

Three bounded structured-output runs across two model families expose two different gaps between apparent competence and operational reliability. gpt-oss-20B MXFP4 at low reasoning scored 0.827 on the 33 episodes where it answered, but exhausted its 800-token ceiling without returning an answer in 15 of 48 episodes. Those failures were not retried or discarded, reducing its primary all-episode score to 0.568. A clean deterministic rerun reproduced every overlapping completion and failure exactly. Within Qwen3 no-think, 8B improved belief skill (0.942 versus 0.920) relative to 4B, but had lower policy quality (0.638 versus 0.683), lower overall reward (0.672 versus 0.703), and worse exact accounting legality (22.9% versus 37.5%). Exact reserve bookkeeping alone failed in 75.0% of 8B episodes. Its inverse-salience condition reduced reward by 0.030 (paired bootstrap 95% CI −0.066 to −0.005 across twelve fixed cells), while the complete named rendering reduced reward by 0.040 relative to the anonymized rendering (−0.079 to −0.010).

These are `operational-v1` engineering results, not a final capability leaderboard: reasoning conditions and token ceilings are labeled rather than pooled, and each episode has only one rollout. The preregistered `local-capability-v1` and five-repeat `reliability-v1` protocols define the release comparison.

The five-repeat Qwen study is now complete: 480 scored rollouts with no recorded errors. Qwen3 8B was substantially more repeatable than 4B (86.7% versus 62.9% pairwise exact-portfolio agreement; within-episode reward SD 0.015 versus 0.044), while 4B had a small, uncertain overall lead (0.681 versus 0.669; 61.3% probability best under a twelve-cell clustered bootstrap). The repeated data preserve the more interesting capability split: 8B has better beliefs and hedging but worse policy choice and exact accounting. The 8B salience penalty replicates at −0.031 (95% CI −0.055 to −0.011), and its named-versus-anonymized rendering contrast is −0.034 (−0.065 to −0.008). Because anonymization necessarily changes several lexical tokens, this is rendering sensitivity rather than a pure causal estimate for country names alone. The 4B salience interval crosses zero, reversing the stronger impression from its single rollout and showing why repeated trials are a measurement requirement rather than decorative error bars.

The matched `local-capability-v1` screen now adds Gemma 3 4B, Llama 3.2 3B, and Granite 4 3B under one native-chat envelope. Their overall scores were 0.580, 0.629, and 0.628 respectively. Llama's paired advantage over Granite is +0.001 reward (cell-clustered 95% CI −0.044 to +0.049), and it wins only 51.1% of bootstrap draws, so the raw ordering is not defensible. The robust finding is a cross-family belief–execution gap. Every one of the 144 outputs was valid JSON, yet exact legality ranged from 0% to 10.4%. On 29 of the same 48 episodes, all three models supplied valid beliefs and an admissible portfolio but failed solely because the declared reserve did not reconcile with the budget. In other words, the models often parse the signal and choose a plausible hedge, then fail the operational bookkeeping needed to execute it.

The preregistered five-turn campaign screen extends that failure from bookkeeping to strategy over time. All 120 campaigns and 600 model decisions completed without evaluator errors. Belief quality remained high—0.830 for Llama, 0.906 for Gemma, and 0.864 for Granite—but legal-turn rates were 56%, 10%, and 3%. The trajectory audit makes the mechanism visible. Gemma and Granite submitted active policies on every turn, but illegality meant only 10% and 3% of turns actually applied a non-reserve lever. Llama won the published composite at 0.494 largely through legal all-reserve behavior: only 2.5% of its turns applied an active policy, and its 0.277 strategic outcome nearly matched the calibrated all-reserve control's 0.274. Gemma achieved the best outcome, 0.300. A post-hoc weight diagnostic makes the normative dependence explicit: preserving the published outcome-to-belief ratio, Llama overtakes Gemma only when legality receives at least 7.5% weight, versus 15% in the frozen score. The benchmark therefore distinguishes three failures that a one-shot memo cannot: making a poor plan, making an unexecutable plan, and remaining legally inert.

The frozen public challenge adds a direct construct test: 1,152 retained attempts
across two Chinese-developed and two U.S.-developed local families, with matched
cued/uncued prompts and three repeats per rendering. Gemma fell 0.146 without
thesis-like guidance (95% hierarchical CI −0.239 to −0.062), and its salience
interaction was −0.082 (CI −0.178 to −0.002). Qwen and Llama effects were
unresolved; DeepSeek returned no scoreable JSON. These are local mechanism
probes, not a frontier or regional leaderboard.

A separately preregistered Chinese-family extension shows that this is not just a Western-model artifact. Qwen3 4B completed another 40 campaigns and 200 decisions under an audited bounded no-think template, with zero evaluator errors. It scored 0.484 overall, 0.319 on strategic outcome, and 0.880 on beliefs. Although it submitted an active policy on 86% of turns, only 11.5% legally reached the simulated state. Qwen produced the best strategic outcome observed so far—0.045 above the all-reserve control—while still losing almost three quarters of turns to illegality. Because its elicitation differs, it is reported as a mechanism-transfer result and never pooled into the native-chat ranking.

The two Chinese reasoning-family branches expose complementary access failures rather than comparable scores. Native Qwen3.5 returned no score-bearing row under four documented serving attempts. Native DeepSeek-R1 produced only one row before its latency made the run non-operational; a separately labeled bounded no-think condition completed 48/48 without API errors but violated the JSON contract on every episode. None of these conditions is silently repaired or pooled with the native-chat screen.

The current `core-v2-blind-fluent` protocol and SHA-256 prompt/answer manifest are frozen. Earlier artifacts remain auditable but excluded: `pilot-v0` disclosed condition names, and `core-v1-blind` used article-bearing aliases that created awkward anonymized prose. Version 2 corrects that confound with phrase-aware aliases and a regression test over every served anonymized prompt.

## Required before publication-grade capability claims

- [ ] Run at least six current model families.
- [ ] Include at least two Chinese-developed models and both instruct/reasoning conditions.
- [x] Complete and audit the precommitted Terra/Luna held-out pilot.
- [x] Collect five-repeat Qwen rollouts with cell-clustered confidence intervals.
- [ ] Collect generalist-human and domain-expert baselines.
- [ ] Obtain at least one external wargaming/national-security review.
- [x] Complete the multi-turn campaign layer.
- [ ] Publish raw results, analysis artifacts, and model/version metadata.
- [ ] Deploy the microsite.
- [x] Use Strategic Hedge Bench in reader-facing copy; retain factual lineage and explicit non-endorsement language without asserting legal clearance.

These gates are not prerequisites for proposing the concrete evaluation protocol to the contest. They are prerequisites for presenting a provider-hosted frontier leaderboard, human comparison, or practitioner-validated policy result. Exact collection steps are frozen in [FRONTIER_RUNBOOK.md](FRONTIER_RUNBOOK.md) and [EXTERNAL_HANDOFF.md](EXTERNAL_HANDOFF.md); neither document is evidence that an external gate has already closed.

## Submission links

- **Microsite:** pending deployment
- **Repository:** https://github.com/mfflanag1/hedgemony/tree/main/evals/hedgemony_bench
- **Methodology:** https://github.com/mfflanag1/hedgemony/blob/main/evals/hedgemony_bench/RESEARCH_DESIGN.md

The final-form abstract and the three first-round pitches for ChinaTalk's separate rolling submission contest are collected in [CONTEST_ENTRIES.md](CONTEST_ENTRIES.md).
