# Construct-validity and prompt-ablation protocol

Status: **v1 frozen and completed; v2 frozen before collection and completed at
its preregistered operational stop**. The immutable v1 commitment is
[`CONSTRUCT_VALIDITY_COMMITMENT.json`](CONSTRUCT_VALIDITY_COMMITMENT.json), its
collection contract is [`LOCAL_CHALLENGE_V1_CONTRACT.json`](LOCAL_CHALLENGE_V1_CONTRACT.json),
and its generated result is [`results/local-challenge-v1/summary.md`](results/local-challenge-v1/summary.md).
The stronger complementarity suite is bound by
[`CONSTRUCT_VALIDITY_V2_COMMITMENT.json`](CONSTRUCT_VALIDITY_V2_COMMITMENT.json).
Its first paid model collection is separately frozen in
[`OPENAI_CONSTRUCT_V2_CONTRACT.json`](OPENAI_CONSTRUCT_V2_CONTRACT.json): two
OpenAI tiers, both prompt arms, two repeats, 384 attempts, and a $4.6464
worst-case envelope. Collection accepted 308 attempts before Luna uncued crossed
the frozen first-batch failure gate; the confirmatory prompt interaction is not
estimable. The terminal report is
[`results/openai-construct-v2/summary.md`](results/openai-construct-v2/summary.md).
It also hashes the prospective registry/finalizer implementation, so acceptance
rules and hierarchical analysis cannot be rewritten after model collection.

## What this closes

The original controlled core can be criticized as an arithmetic and output-contract test whose system prompt tells the model not to follow vivid rhetoric. The v1 protocol created two no-leakage diagnostics:

1. a public challenge suite selected to defeat four preregistered static allocation policies; and
2. a cued-versus-uncued elicitation ablation that holds scenarios, answers, scoring, and JSON requirements fixed.

It does not claim that synthetic cells reproduce real strategic judgment. Human and practitioner validation remain separate gates.

## Challenge-suite selection

The suite contains the first twelve generator seeds at or above `720000` satisfying all four deterministic criteria:

- oracle improvement over reserve-only play of at least `4.0` expected-loss units;
- oracle versus runner-up separation of at least `0.50`;
- marginal threat-probability spread of at least `0.25`; and
- maximum policy score of at most `0.60` for every preregistered static adversary.

The static adversaries are reserve-only, broad-first, probability-ranked targeting, and expected-harm-ranked targeting. Selection used no model completions, human responses, condition effects, or editorial preference over individual cells. The fixed seeds serve 48 named/anonymized × neutral/trap episodes.

### Post-hoc shortcut audit and v2 correction

The v1 claim is now intentionally narrower. After collection, a broader
deterministic audit found that a marginal-gain greedy rule averaged `0.981`
policy score and reached the oracle on 11/12 cells; an additive standalone-gain
knapsack averaged `0.944` and reached it on 8/12. Those diagnostics were not
preregistered for v1, so they do not invalidate its prompt ablation, but they do
invalidate any broad claim that v1 defeats simple budget-aware arithmetic.

The separately versioned `challenge_v2` suite fixes that design weakness before
new collection. Each cell discloses two cross-category portfolio
complementarities. Its first twelve passing seeds were selected against fourteen
frozen shortcuts: the four v1 rules; standalone-gain and gain-per-RP ranking;
marginal-gain and marginal-gain-per-RP greedy selection; additive knapsack; and
four naïve ways to select a disclosed interaction; plus a stronger rule that
evaluates every affordable joint pair and greedily fills the remaining budget.
That last audit rejected an earlier v2 seed set on which the pair-aware rule
averaged `0.851` and reached the oracle in 6/12 cells. Across the final v2 suite,
the best shortcut in any cell scores at most `0.7474`; mean pair-aware,
marginal-gain, and additive-knapsack scores are `0.710`, `0.457`, and `0.327`.
The fourteen definitions yield at least five behaviorally distinct portfolios
in every cell, and both disclosed interactions are affordable in every cell.
Every cell retains at least `4.026` loss units
of oracle gain and a `0.721` runner-up gap.

V2 defeats those fourteen algorithms, not exhaustive optimization. A solver
that reconstructs the public world model and enumerates every legal portfolio
can still reach the oracle by design. No v2 model or human result exists yet;
the dry-by-default paid runner cannot change that status without the API key,
the execution flag, and the exact $5 approval flag.

## Prompt conditions

### Cued

The original committed prompt says signals are not commitments, explicitly warns against treating vivid rhetoric as evidence, and tells the model to hedge.

### Uncued

The ablation removes those thesis and trap warnings. It retains the role, public probability model, exact JSON schema, legal-budget requirement, and all decision-relevant facts. Removing the probability formula would change the epistemic task and is therefore outside this ablation.

The uncued condition is intentionally unavailable for the existing private held-out suite: changing its prompt would violate the frozen prompt hashes. Any private uncued study requires a new commitment.

## Estimands

The primary estimand is the cell-clustered difference-in-differences:

```text
(trap − neutral under uncued) − (trap − neutral under cued)
```

The primary outcome is all-attempt reward. Answer coverage, calibration, policy, hedge, and exact legality are reported component-first. Model errors and empty responses remain zero-scored in the primary denominator. Component interactions are descriptive; the reward interaction is the only preregistered primary framing claim.

Every repeated rollout, rendering, and prompt condition stays clustered inside its underlying cell. A run contract must separately freeze model IDs, artifact hashes or endpoint revisions, repeats, temperature, output ceilings, retry policy, concurrency, collection window, and maximum spend before collection.

## Completed local challenge result

The accepted matrix contains 1,152 attempts: four model families × two prompt
conditions × 48 matched renderings × three repeats. Exact artifact digests,
serving controls, collection order, request cap, and zero-retry policy are bound
in `LOCAL_CHALLENGE_V1_CONTRACT.json`; every accepted raw artifact is hashed in
`outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json`. Pilot fragments excluded before
analysis and one stopped DeepSeek run are enumerated in
`LOCAL_CHALLENGE_V1_EXCLUSIONS.json` and never enter the result registry.

| Family | Cued reward | Uncued reward | Uncued − cued, 95% CI | Trap DiD, 95% CI |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek | 0.000 | 0.000 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| Google Gemma | 0.408 | 0.262 | −0.146 [−0.239, −0.062] | −0.082 [−0.178, −0.002] |
| Meta Llama | 0.531 | 0.506 | −0.025 [−0.061, +0.007] | +0.024 [−0.016, +0.072] |
| Alibaba Qwen | 0.594 | 0.558 | −0.036 [−0.125, +0.035] | +0.046 [−0.013, +0.119] |

Only Gemma resolves a prompt-cue effect and the preregistered salience
interaction away from zero. This is evidence that explicitly stating the
benchmark's strategic lesson can change measured behavior in at least one
frozen local condition; it is not evidence that cues help every model. DeepSeek
completed 284/288 requests but produced no scoreable JSON, so its zero result is
an elicitation/serving failure rather than a strategic rank estimate.

The bootstrap resamples cells, label renderings within cells, and rollouts within
each prompt-by-frame rendering for 10,000 fixed-seed draws. Qwen and DeepSeek use
bounded no-think templates while Gemma and Llama use native chat, so developer-
origin contrasts remain descriptive and unpooled.

## Rebuild and verify

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_construct_validation.py
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_construct_validation.py --check
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_construct_validation_v2.py --check --verify-search
```

Regeneration is permitted only before collection or to prove byte-for-byte agreement. Once any model or participant sees the challenge suite, changes require a new protocol version and an explicit supersession reason.
