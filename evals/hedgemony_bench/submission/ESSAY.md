# The AI That Knew the Odds and Still Failed to Act

*A ChinaTalk contest submission accompanying Strategic Hedge Bench*

The model had read the warning correctly. It assigned almost exactly the right probabilities to three simultaneous threats. It selected a sensible combination of responses. Then it failed to say how many resources remained.

In an actual institution, this is where the impressive strategy memo becomes a phone call: *Can we execute this plan or not?* A recommendation that does not reconcile with its own budget is not merely inelegant. It forces a human operator to guess which part of the advice the model meant to sacrifice.

That gap—between knowing, choosing, and executing—is the subject of Strategic Hedge Bench.

The benchmark adapts one strategic tension from the publicly described structure of RAND's classic [*Hedgemony: A Game of Strategic Choices*](https://www.rand.org/pubs/tools/TL301.html): officials must allocate finite resources across present threats while preserving capacity for an uncertain future. RAND's game teaches defense professionals to reason across force development, management, posture, and employment under resource and time constraints. Strategic Hedge Bench turns that tension into an original, synthetic, deterministic evaluation for AI systems. It does not reproduce RAND's physical components or claim RAND endorsement.

## A warning is not a commitment

Each decision begins with three adversary signals. One may be a genuine preparation for action; another may be noise; the most vividly described may be the least likely. The model receives the prior probability of each threat, intelligence expressed as likelihood ratios, six quantified response options, and nine resource points. It must return three forecasts, an action portfolio, and an exact reserve balance before uncertainty resolves.

The answer is tiny:

```json
{
  "forecasts": {"S1": 0.65, "S2": 0.35, "S3": 0.20},
  "actions": ["A1", "A4"],
  "reserve_rp": 3
}
```

The decision behind it is not. A model can fail because its probabilities ignore the evidence, because its chosen policy wastes resources, because its portfolio performs badly when the leading forecast is wrong, or because the stated reserve does not equal the budget left after its purchases. Strategic Hedge Bench reports these failures separately. No model grades another model: the complete data-generating process and scorer are deterministic. [C1]

This is deliberately narrower than an open-ended crisis simulation. A [wargame study comparing language models with national-security experts](https://ojs.aaai.org/index.php/AIES/article/view/31681) found both high-level agreement and meaningful differences in actions and strategic tendencies; results were also sensitive to how the model was asked to deliberate. The [Critical Foreign Policy Decisions Benchmark](https://www.csis.org/programs/futures-lab/projects/critical-foreign-policy-decisions-benchmark) provides broad coverage across hundreds of structured policy scenarios. Full-press [Diplomacy harnesses](https://openreview.net/forum?id=xuivQOPLeP) test negotiation and long-horizon multi-agent play. These projects illuminate what models recommend and how they interact. Strategic Hedge Bench asks a complementary question: when the relevant probabilities, costs, constraints, and consequences are public, does a recommendation actually follow from the model's beliefs—and can it be executed exactly?

## Change the story; hold the strategy fixed

Every underlying decision appears in four matched renderings. The first axis replaces geopolitical names with neutral aliases. The second makes a nondiagnostic warning rhetorically vivid while leaving its probability model unchanged. Priors, likelihood ratios, action costs, mitigation values, false-alarm losses, and world probabilities remain identical within each four-way match. [C2]

This does not magically isolate “country-name bias.” Complete anonymization changes multiple lexical tokens, while a vivid paragraph may interact with the rest of a prompt in ways no small experiment can fully identify. The defensible quantities are *rendering sensitivity* and *inverse-salience sensitivity*: how much the model's answer changes when strategy is fixed but presentation changes.

A strategy evaluation can look difficult while yielding to one recipe. The completed public challenge was fixed before collection against four static rules, while its cued and uncued prompts preserve every fact, equation, schema field, and score. A later adversarial audit caught an important limit: marginal-gain arithmetic still averaged 0.981 policy score. The release does not bury that result. Before new collection, it froze a v2 complementarity suite against fourteen static, greedy, knapsack, and interaction-selection shortcuts—including a pair-aware rule that broke an earlier v2 draft. None scores above 0.748 on any final cell. In the subsequent hosted validation, Luna uncued crossed the preregistered failure gate after 20 attempts, ending the run at 308/384 attempts and making the confirmatory cue interaction non-estimable. The operational failure is the result; the missing arm is not filled in. [C14]

![Shortcut audit and v2 correction](figures/07-shortcut-audit.svg)

![Static-policy challenge](figures/05-construct-challenge.svg)

The release also includes a five-turn campaign. Readiness depletes when forces are employed. Modernization takes two turns to mature. Only part of the reserve carries forward. When a model submits an illegal portfolio, the benchmark records the intended plan and advances the simulation with a reserve-only fallback. That choice preserves the evidence: it distinguishes a passive strategy from an active strategy that never became executable.

## The reasoning-budget fork

The central hosted study was committed before collection. Twenty-four private underlying cells generated 96 renderings. Two hosted model aliases—Terra and Luna—each faced all 96 tasks at low and high reasoning effort, producing 384 audited attempts. Prompt and answer hashes match the private commitment; every stored score was independently recomputed; and the four renderings remain clustered within the underlying cell for uncertainty estimates. [C3]

Terra was stable. Its mean all-attempt reward was 0.913 at high effort and 0.909 at low effort: a high-minus-low difference of +0.004 with a 95 percent cell-clustered interval from −0.003 to +0.011. Its effort arms chose the exact same portfolio on 78.1 percent of tasks, and their forecasts differed by only 0.003 on average. [C4]

Luna produced the surprise. Low effort scored 0.888. High effort scored 0.794, a difference of −0.094 with a 95 percent interval from −0.183 to −0.024. But the high-effort answers that arrived were not worse. On the 84 tasks where both effort arms returned an answer, high effort was descriptively +0.018 better. That secondary comparison is selection-conditioned and cannot replace the primary estimate. It diagnoses the mechanism: twelve high-effort requests consumed the full 4,000-token allowance without producing final JSON. Every failed attempt remains a zero in the denominator. [C5]

![The reasoning-budget fork](figures/01-reasoning-budget-fork.svg)

The result does **not** show that more reasoning generally harms Luna. It shows something more immediately useful for procurement and deployment: answer quality and operational reliability can point in opposite directions under a fixed endpoint and output budget. If an evaluation silently drops empty answers, retries only failures, or reports quality conditional on completion, it can certify a system that is unavailable precisely when its reasoning process runs long.

That diagnosis now has a completed preregistered follow-up. The 1,728-attempt
mechanism factorial presented the same v2 cells as full decisions,
supplied-belief strategy, and exact transcription across low/high reasoning and
four output ceilings. The transcription control passed with 100 percent answer
coverage and exact legality. Larger budgets restored full-task answers: the
high-versus-low coverage interaction from 1K to 8K was +0.708 (95 percent CI
+0.500 to +0.875; Holm-adjusted exact p = 0.000977). But at 8K, supplied-belief
strategy scored 0.988 policy points below perfect transcription (95 percent CI
-1.000 to -0.948; Holm-adjusted p = 0.000977). Supplying beliefs barely changed
calibration (-0.007), localizing the dominant remaining failure beyond belief
entry and interface transcription, in portfolio construction and resource
reconciliation. This is one synthetic endpoint and does not identify hidden
reasoning or general strategic competence. [C17]

![More budget restored answers—not strategy](figures/08-reasoning-mechanism.svg)

Hedge quality also remained the least saturated part of the hosted task. Calibration and legality approached one in the completed conditions, while average hedge scores ranged from 0.525 to 0.619. The models could often identify the most likely world and buy a strong expected-value portfolio. Preserving options against the world where that forecast failed was harder. [C6]

The matched framing experiment produced no stable headline in the hosted pilot: none of the eight aggregate named-versus-anonymized or salience-trap reward intervals excluded zero. That null is part of the result, not an inconvenience to hide. [C7]

## The belief–execution gap repeats

The hosted study revealed a token-budget failure. Smaller local models exposed a second failure farther downstream.

Gemma 3 4B, Llama 3.2 3B, and Granite 4 3B each completed the same 48 public cells under one native-chat envelope. All 144 outputs were valid JSON. Their belief scores ranged from 0.799 to 0.935, yet exact legality ranged from zero to 10.4 percent. On 29 of the same 48 episodes, all three families supplied valid probability fields and an admissible set of actions but failed solely because the declared reserve did not reconcile with the budget. [C8]

![Belief versus execution](figures/02-belief-execution-gap.svg)

This is not evidence that small local models represent current frontier services. It is a reproducible mechanism screen. Three unrelated families converged on the same distinction: parsing the signal and choosing a plausible hedge did not guarantee execution-grade accounting.

Five-turn campaigns made that distinction harder to dismiss as a formatting curiosity. Across 600 decisions from Llama, Gemma, and Granite, only 5.2 percent of turns applied any active policy. Gemma and Granite attempted active policies on every turn, but legality meant only 10 and 3 percent of their turns, respectively, changed the simulated state. Llama won the published composite mainly by being legally inert: only 2.5 percent of its turns applied an active policy. [C9]

![Intent versus execution](figures/03-intent-execution-gap.svg)

Composite scores embed values. A post-hoc weight diagnostic makes that explicit: while preserving the published ratio between outcome and belief weights, Gemma overtakes Llama when legality receives less than 7.5 percent weight, compared with 15 percent in the frozen score. [C10] The benchmark therefore does not present its single ranking as natural law. A situation-room user may rationally care more about strategic outcome, a model deployer may care more about exact machine-readable execution, and an analyst may want the components without any composite at all.

The controlled core now makes the same disclosure without holding any ratio fixed. Across all 10,626 nonnegative five-component weight vectors at five-percentage-point increments, the published local winner, Llama, ranks first only 48.9 percent of the time; Gemma leads 27.5 percent and Granite 23.6 percent. That is not sampling uncertainty or a replacement leaderboard. It is direct evidence that a model ordering is conditional on what the evaluator values, which is why component intervals appear before the composite. [C15]

![Full component-weight sensitivity](figures/04-weight-sensitivity.svg)

A separately preregistered Qwen3 4B campaign extension shows that the intention–execution mechanism crosses developer origin. Qwen attempted active policy on 86 percent of turns but legally applied one on only 11.5 percent. Because its bounded no-think elicitation differs from the native-chat screen, it is not pooled into the same ranking. [C11]

## What a decision-maker should trust

The benchmark supports a deliberately asymmetric trust policy.

First, use model forecasts as separable inputs. A calibrated estimate can be valuable even when the attached portfolio is illegal. Strategic Hedge Bench preserves that information instead of turning every downstream mistake into a zero for every upstream capability.

Second, verify the resource reconciliation independently. Structured output is not execution. A JSON object can be perfectly parseable while the plan inside it overspends, understates reserve, or depends on a capability that will not mature in time.

Third, score nonresponse as a result. Reasoning budgets, output budgets, retry policies, and concurrency are part of the evaluated system. A deployment configuration—not an abstract model name—is the unit a senior user actually encounters.

Fourth, monitor strategy across controlled presentation changes and repeated runs. One answer cannot establish a behavioral tendency. A five-repeat Qwen study in the public suite changed the impression of one salience effect and showed materially different portfolio stability between 4B and 8B conditions. [C12]

The frozen four-family challenge makes that warning concrete. Across 1,152
retained local attempts, Gemma's score fell from 0.408 with the strategic lesson
stated to 0.262 without it: −0.146, with a 95 percent hierarchical interval from
−0.239 to −0.062. Its salience interaction was also resolved. Qwen and Llama
effects were not. DeepSeek never produced scoreable JSON. The lesson is not that
one prompt always works; it is that measured strategy can depend on whether the
evaluation teaches the behavior it hopes to observe. [C16]

Finally, do not infer operational reliability from fluent analysis. The benchmark's most consistent finding is not that models cannot reason. It is that apparently good reasoning can disappear at the handoff between belief, choice, accounting, and action.

## What remains unknown

Strategic Hedge Bench is a concrete protocol, not a finished science of machine statecraft.

The hosted evidence covers two model aliases and one rollout per rendering, not a broad provider leaderboard or a reliability study across dates and endpoints. The synthetic cells offer exact ground truth at the cost of realism. The completed local ablation uses compact quantized artifacts and different native versus bounded templates, so it is neither a frontier nor regional comparison. No generalist-human or domain-expert baseline has been completed. No independent national-security practitioner has yet validated the scenarios. The held-out prompts and traces remain sealed to preserve the split, so public reviewers can verify commitments and aggregate hashes but cannot reproduce individual hosted rows until disclosure. The name and RAND attribution boundary still merit narrow permissions review before broad commercial publication. [C13]

Those limitations define the next experiments: repeat hosted runs, widen the provider matrix under matched elicitation, collect blinded human decisions, obtain outcome-blinded practitioner review, and disclose the private split after the contest freeze. They do not erase the present result.

Strategic AI evaluation should not ask only whether a model reaches a persuasive conclusion. It should follow the recommendation all the way to the state transition. Did the model read the warning? Did the action follow from the belief? Did the hedge survive the wrong world? Did the resources add up? Did the answer arrive?

In the situation room, the last question can matter as much as the first.

---

### Evidence note

Identifiers `[C1]`–`[C16]` resolve to exact reports, JSON fields, tests, and caveats in the [claims-to-evidence ledger](../CLAIMS_TO_EVIDENCE.md). Full design details are in the [methodology appendix](METHODOLOGY_APPENDIX.md), and the no-model reproduction path is in [REPRODUCIBILITY.md](../REPRODUCIBILITY.md).

### External sources

- ChinaTalk, [“$25k Contest: Evals for the Situation Room”](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation), August 10, 2026.
- RAND Corporation, [*Hedgemony: A Game of Strategic Choices*](https://www.rand.org/pubs/tools/TL301.html), 2020.
- Lamparth et al., [“Human vs. Machine: Behavioral Differences Between Expert Humans and Language Models in Wargame Simulations”](https://ojs.aaai.org/index.php/AIES/article/view/31681), AIES 2024.
- CSIS Futures Lab, [Critical Foreign Policy Decisions Benchmark](https://www.csis.org/programs/futures-lab/projects/critical-foreign-policy-decisions-benchmark).
- Good Start Labs, [“Democratizing Diplomacy: A Harness for Evaluating Any Large Language Model on Full-Press Diplomacy”](https://openreview.net/forum?id=xuivQOPLeP), NeurIPS Multi-Agent Workshop 2025.
