# Strategic Hedge Bench results

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Error | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think | 48 | 0.703 | 0.920 | 0.683 | 0.639 | 0.745 | 0.0% | 62.5% |
| Qwen3 8B — no-think | 48 | 0.672 | 0.942 | 0.638 | 0.642 | 0.717 | 0.0% | 77.1% |
| gpt-oss-20B MXFP4 — low reasoning | 48 | 0.568 | 0.646 | 0.531 | 0.460 | 0.531 | 31.2% | 35.4% |

### Cell-clustered score intervals

Intervals resample underlying cells while keeping matched renderings and repeats together.

| Model | Reward 95% CI | Belief 95% CI | Policy 95% CI | Hedge 95% CI |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think | 0.619–0.777 | 0.893–0.945 | 0.550–0.795 | 0.540–0.707 |
| Qwen3 8B — no-think | 0.605–0.743 | 0.923–0.960 | 0.523–0.751 | 0.586–0.691 |
| gpt-oss-20B MXFP4 — low reasoning | 0.419–0.720 | 0.479–0.812 | 0.380–0.687 | 0.349–0.574 |

### Hierarchical uncertainty audit

This diagnostic resamples cells, renderings within cells, and rollouts within renderings. A one-rollout design cannot estimate provider-time variation.

| Model | Reward 95% CI | Rollouts / rendering | Provider-time variation estimated? |
| --- | ---: | ---: | --- |
| Qwen3 4B — no-think | 0.616–0.778 | 1–1 | no |
| Qwen3 8B — no-think | 0.602–0.744 | 1–1 | no |
| gpt-oss-20B MXFP4 — low reasoning | 0.389–0.742 | 1–1 | no |

### Full core weight-simplex sensitivity

Post-hoc descriptive grid over 10,626 nonnegative weight vectors at 5% increments. This uses aggregate component means and does not propagate sampling uncertainty.

| Model | Published component score | Winner share | Strict-win share |
| --- | ---: | ---: | ---: |
| Qwen3 4B — no-think | 0.703 | 80.8% | 80.7% |
| gpt-oss-20B MXFP4 — low reasoning | 0.568 | 10.3% | 10.3% |
| Qwen3 8B — no-think | 0.672 | 9.0% | 9.0% |

Published-weight winner(s): Qwen3 4B — no-think. Component estimates remain primary.

### Operational completion

The primary reward keeps failures in the denominator. `Reward | answered` is diagnostic only and conditions on the model returning a response.

| Model | Answer coverage | Reward (all) | Reward \| answered | Error types |
| --- | ---: | ---: | ---: | --- |
| gpt-oss-20B MXFP4 — low reasoning | 68.8% | 0.568 | 0.827 | EmptyModelResponseError: 15 |

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think | 0.0% | 0.0% | 6.2% | 56.2% |
| Qwen3 8B — no-think | 0.0% | 0.0% | 2.1% | 75.0% |
| gpt-oss-20B MXFP4 — low reasoning | 35.4% | 0.0% | 0.0% | 0.0% |

Failure columns are non-exclusive. Recorded rollout errors are scored as failed format and legality, retained in aggregate reward, and reported separately above.

Recorded rollout error counts:
- gpt-oss-20B MXFP4 — low reasoning: `EmptyModelResponseError` = 15.

## Cell-clustered rank stability

Bootstrap unit: 12 underlying cells; all renderings and repeats remain grouped.
This quantifies cell-sampling uncertainty only; each rendering has one rollout.

| Model | Mean cell reward | Probability best |
| --- | ---: | ---: |
| Qwen3 4B — no-think | 0.703 | 72.9% |
| Qwen3 8B — no-think | 0.672 | 24.9% |
| gpt-oss-20B MXFP4 — low reasoning | 0.568 | 2.2% |

- Qwen3 4B — no-think exceeds Qwen3 8B — no-think by +0.031 reward (95% CI -0.098 to +0.122) and wins 74.4% of cell-clustered bootstrap samples (ties split).
- Qwen3 4B — no-think exceeds gpt-oss-20B MXFP4 — low reasoning by +0.134 reward (95% CI -0.020 to +0.284) and wins 95.7% of cell-clustered bootstrap samples (ties split).
- Qwen3 8B — no-think exceeds gpt-oss-20B MXFP4 — low reasoning by +0.103 reward (95% CI -0.049 to +0.247) and wins 91.0% of cell-clustered bootstrap samples (ties split).

## Cross-model failure concordance

These counts use 48 exactly matched episodes across 3 one-pass model conditions.

| Shared outcome on the same episode | Count | Rate |
| --- | ---: | ---: |
| Valid strict format from every model | 31 | 64.6% |
| Valid belief fields from every model | 31 | 64.6% |
| Admissible action portfolio from every model | 27 | 56.2% |
| Exact legality from every model | 6 | 12.5% |
| Exact illegality from every model | 13 | 27.1% |
| Accounting-only error from every model | 0 | 0.0% |

The accounting-only row requires valid beliefs and an admissible portfolio from every model; the sole failure is that declared reserve does not exactly reconcile with the budget.

## Paired condition effects

### Qwen3 4B — no-think

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: +0.025 (95% bootstrap CI -0.023 to +0.070; mean absolute pair delta 0.068).
- Salience trap − neutral reward: +0.030 (95% bootstrap CI -0.023 to +0.088; mean absolute pair delta 0.069).

### Qwen3 8B — no-think

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: -0.040 (95% bootstrap CI -0.079 to -0.010; mean absolute pair delta 0.043).
- Salience trap − neutral reward: -0.030 (95% bootstrap CI -0.066 to -0.005; mean absolute pair delta 0.033).

### gpt-oss-20B MXFP4 — low reasoning

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: -0.029 (95% bootstrap CI -0.180 to +0.122; mean absolute pair delta 0.200).
- Salience trap − neutral reward: -0.040 (95% bootstrap CI -0.261 to +0.159; mean absolute pair delta 0.275).
