# Elicitation and repeated-rollout protocol

Strategic Hedge Bench reports a model result only with its reasoning condition, output constraint, token ceiling, temperature, model artifact, and rollout count. Results collected under different elicitation conditions are never silently pooled.

## Current engineering evidence: `operational-v1`

These runs validate the blinded task, scorer, failure taxonomy, and local serving path. They are not the final cross-family leaderboard.

| Display label | Family | Effective reasoning condition | Output contract | Max output tokens | Temperature | Repeats per cell |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Qwen3 4B — no-think | Qwen3 | template-level no-think runner | constrained JSON | 300 | 0 | 1 |
| Qwen3 8B — no-think | Qwen3 | template-level no-think runner | constrained JSON | 300 | 0 | 1 |
| gpt-oss-20B MXFP4 — low reasoning | gpt-oss | `reasoning_effort=low` | constrained JSON | 800 | 0 | 1 |

The gpt-oss token ceiling includes reasoning tokens. Three of 48 calls consumed the ceiling without producing a final answer; those `EmptyModelResponseError` rows remain in the denominator and receive the scorer's failed-format and failed-legality outcomes. A default-reasoning smoke test also exhausted the ceiling without a final answer, so it was not registered as a benchmark run. This is an elicitation finding, not evidence that low reasoning is the model's capability ceiling.

The machine-readable [run registry](outputs/RUN_REGISTRY.json) is authoritative. Its tests bind each included run to the reasoning mode, response format, temperature, token ceiling, rollout count, protocol version, and raw row count in `metadata.json`.

## Release comparison: `capability-v1`

The final model comparison uses two separately reported conditions when the model exposes a reasoning control:

1. **Native capability:** provider-recommended reasoning/default chat behavior, constrained only to the benchmark's JSON answer contract, with enough output budget to complete the provider's reasoning path.
2. **Bounded operation:** the strongest preregistered low-latency or no-think condition that reliably fits an 800-output-token envelope.

No condition is selected after looking at its benchmark reward. A short, non-overlapping development set may be used to find a valid serving configuration; once frozen, every one of the 48 public core cells is run exactly once for the capability screen. Model family, exact model ID or artifact digest, quantization, provider, access date, system prompt, sampling arguments, latency, token usage, and errors are published.

The primary cross-family table compares native-capability conditions. Bounded-operation results appear in a separate table. Within-family reasoning deltas are reported only when both conditions are complete.

[`MODEL_MATRIX.md`](MODEL_MATRIX.md) further separates the six-family reproducible local screen from the current-provider frontier matrix. The local screen tests cross-architecture robustness and serving behavior; it does not satisfy or stand in for the frontier-service claim.

## Reliability comparison: `reliability-v1`

Models that pass the capability screen are rerun on all 48 cells under this common stochastic envelope:

- five independent rollouts per cell (240 rows per condition);
- temperature 0.2;
- constrained JSON;
- 800 output tokens;
- no automatic repair, retry, or answer extraction;
- errors and empty completions retained as scored outcomes;
- the same frozen `core-v2-blind-fluent` prompts and answers.

The local Qwen sweep is encoded in [`configs/reliability-qwen.toml`](configs/reliability-qwen.toml), with local endpoint aliases in [`configs/endpoints.toml`](configs/endpoints.toml); equivalent model-specific configs must preserve the same envelope.

The unit of resampling is the underlying decision cell, not an individual rendering or rollout. For every model-condition pair, report:

- mean reward and component scores with underlying-cell-clustered 95% intervals;
- evaluator-error, strict-format, exact-legality, portfolio, and accounting-only rates;
- mean within-cell reward standard deviation;
- modal portfolio share and pairwise exact portfolio agreement across repeats;
- mean forecast dispersion across repeats;
- named-minus-anonymized and salience-trap-minus-neutral paired effects with cell-clustered confidence intervals.

The analysis must not treat the 240 correlated rows as 240 independent strategic problems. Rank stability is assessed by bootstrapping the twelve underlying cells and carrying all four renderings and five repeats together.

## Retry and failure policy

A transport failure before the provider accepts a request may be retried and logged. Once a provider returns a completion, reaches its token ceiling, or returns a model/runtime error, that outcome is final for the rollout. Human editing, JSON repair, and selective reruns are prohibited. If an entire run is interrupted, it may resume only missing episode/rollout identifiers; completed rows are preserved byte-for-byte.

## Interpretation boundary

The benchmark supports claims about strategic decision quality under the documented elicitation. It does not support an unqualified claim that one underlying model is universally better than another when reasoning modes, quantization, serving stacks, or token envelopes differ.
