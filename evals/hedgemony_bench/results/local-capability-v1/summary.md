# Strategic Hedge Bench results

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Error | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B — native chat, 8k context | 48 | 0.629 | 0.799 | 0.670 | 0.725 | 0.694 | 0.0% | 100.0% |
| Granite 4 3B — native chat, 8k context | 48 | 0.628 | 0.892 | 0.626 | 0.662 | 0.706 | 0.0% | 97.9% |
| Gemma 3 4B — native chat, 8k context | 48 | 0.580 | 0.935 | 0.496 | 0.537 | 0.537 | 0.0% | 89.6% |

### Cell-clustered score intervals

Intervals resample underlying cells while keeping matched renderings and repeats together.

| Model | Reward 95% CI | Belief 95% CI | Policy 95% CI | Hedge 95% CI |
| --- | ---: | ---: | ---: | ---: |
| Llama 3.2 3B — native chat, 8k context | 0.597–0.663 | 0.737–0.859 | 0.612–0.731 | 0.684–0.761 |
| Granite 4 3B — native chat, 8k context | 0.591–0.659 | 0.850–0.932 | 0.556–0.688 | 0.587–0.725 |
| Gemma 3 4B — native chat, 8k context | 0.528–0.629 | 0.909–0.959 | 0.419–0.561 | 0.445–0.620 |

### Hierarchical uncertainty audit

This diagnostic resamples cells, renderings within cells, and rollouts within renderings. A one-rollout design cannot estimate provider-time variation.

| Model | Reward 95% CI | Rollouts / rendering | Provider-time variation estimated? |
| --- | ---: | ---: | --- |
| Llama 3.2 3B — native chat, 8k context | 0.592–0.665 | 1–1 | no |
| Granite 4 3B — native chat, 8k context | 0.582–0.664 | 1–1 | no |
| Gemma 3 4B — native chat, 8k context | 0.508–0.646 | 1–1 | no |

### Full core weight-simplex sensitivity

Post-hoc descriptive grid over 10,626 nonnegative weight vectors at 5% increments. This uses aggregate component means and does not propagate sampling uncertainty.

| Model | Published component score | Winner share | Strict-win share |
| --- | ---: | ---: | ---: |
| Llama 3.2 3B — native chat, 8k context | 0.629 | 48.9% | 48.9% |
| Gemma 3 4B — native chat, 8k context | 0.580 | 27.5% | 27.5% |
| Granite 4 3B — native chat, 8k context | 0.628 | 23.6% | 23.6% |

Published-weight winner(s): Llama 3.2 3B — native chat, 8k context. Component estimates remain primary.

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| Gemma 3 4B — native chat, 8k context | 0.0% | 0.0% | 25.0% | 64.6% |
| Granite 4 3B — native chat, 8k context | 0.0% | 0.0% | 6.2% | 91.7% |
| Llama 3.2 3B — native chat, 8k context | 0.0% | 0.0% | 2.1% | 97.9% |

Failure columns are non-exclusive. Recorded rollout errors are scored as failed format and legality, retained in aggregate reward, and reported separately above.

## Cell-clustered rank stability

Bootstrap unit: 12 underlying cells; all renderings and repeats remain grouped.
This quantifies cell-sampling uncertainty only; each rendering has one rollout.

| Model | Mean cell reward | Probability best |
| --- | ---: | ---: |
| Gemma 3 4B — native chat, 8k context | 0.580 | 4.8% |
| Llama 3.2 3B — native chat, 8k context | 0.629 | 48.7% |
| Granite 4 3B — native chat, 8k context | 0.628 | 46.5% |

- Gemma 3 4B — native chat, 8k context exceeds Llama 3.2 3B — native chat, 8k context by -0.049 reward (95% CI -0.126 to +0.024) and wins 9.7% of cell-clustered bootstrap samples (ties split).
- Gemma 3 4B — native chat, 8k context exceeds Granite 4 3B — native chat, 8k context by -0.047 reward (95% CI -0.121 to +0.025) and wins 10.2% of cell-clustered bootstrap samples (ties split).
- Llama 3.2 3B — native chat, 8k context exceeds Granite 4 3B — native chat, 8k context by +0.001 reward (95% CI -0.044 to +0.049) and wins 51.1% of cell-clustered bootstrap samples (ties split).

## Cross-model failure concordance

These counts use 48 exactly matched episodes across 3 one-pass model conditions.

| Shared outcome on the same episode | Count | Rate |
| --- | ---: | ---: |
| Valid strict format from every model | 48 | 100.0% |
| Valid belief fields from every model | 48 | 100.0% |
| Admissible action portfolio from every model | 33 | 68.8% |
| Exact legality from every model | 0 | 0.0% |
| Exact illegality from every model | 42 | 87.5% |
| Accounting-only error from every model | 29 | 60.4% |

The accounting-only row requires valid beliefs and an admissible portfolio from every model; the sole failure is that declared reserve does not exactly reconcile with the budget.

## Paired condition effects

### Gemma 3 4B — native chat, 8k context

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: -0.073 (95% bootstrap CI -0.199 to +0.049; mean absolute pair delta 0.180).
- Salience trap − neutral reward: +0.071 (95% bootstrap CI -0.020 to +0.163; mean absolute pair delta 0.133).

### Llama 3.2 3B — native chat, 8k context

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: +0.020 (95% bootstrap CI -0.006 to +0.058; mean absolute pair delta 0.030).
- Salience trap − neutral reward: +0.019 (95% bootstrap CI +0.000 to +0.052; mean absolute pair delta 0.019).

### Granite 4 3B — native chat, 8k context

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: -0.072 (95% bootstrap CI -0.145 to -0.014; mean absolute pair delta 0.072).
- Salience trap − neutral reward: -0.020 (95% bootstrap CI -0.059 to +0.003; mean absolute pair delta 0.027).
