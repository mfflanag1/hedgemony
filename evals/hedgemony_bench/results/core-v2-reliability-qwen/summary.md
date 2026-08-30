# Strategic Hedge Bench results

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Error | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 240 | 0.681 | 0.913 | 0.659 | 0.606 | 0.708 | 0.0% | 66.2% |
| Qwen3 8B — no-think, five repeats | 240 | 0.669 | 0.941 | 0.634 | 0.647 | 0.717 | 0.0% | 78.3% |

### Cell-clustered score intervals

Intervals resample underlying cells while keeping matched renderings and repeats together.

| Model | Reward 95% CI | Belief 95% CI | Policy 95% CI | Hedge 95% CI |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 0.589–0.755 | 0.886–0.938 | 0.513–0.770 | 0.481–0.688 |
| Qwen3 8B — no-think, five repeats | 0.606–0.738 | 0.921–0.958 | 0.525–0.743 | 0.595–0.693 |

### Hierarchical uncertainty audit

This diagnostic resamples cells, renderings within cells, and rollouts within renderings. A one-rollout design cannot estimate provider-time variation.

| Model | Reward 95% CI | Rollouts / rendering | Provider-time variation estimated? |
| --- | ---: | ---: | --- |
| Qwen3 4B — no-think, five repeats | 0.586–0.761 | 5–5 | yes |
| Qwen3 8B — no-think, five repeats | 0.603–0.739 | 5–5 | yes |

### Full core weight-simplex sensitivity

Post-hoc descriptive grid over 10,626 nonnegative weight vectors at 5% increments. This uses aggregate component means and does not propagate sampling uncertainty.

| Model | Published component score | Winner share | Strict-win share |
| --- | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 0.681 | 68.8% | 68.8% |
| Qwen3 8B — no-think, five repeats | 0.669 | 31.2% | 31.2% |

Published-weight winner(s): Qwen3 4B — no-think, five repeats. Component estimates remain primary.

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 0.0% | 0.0% | 10.0% | 56.2% |
| Qwen3 8B — no-think, five repeats | 0.0% | 0.0% | 1.7% | 76.7% |

Failure columns are non-exclusive. Recorded rollout errors are scored as failed format and legality, retained in aggregate reward, and reported separately above.

## Repeated-rollout reliability

Statistics are computed within served episodes; repeated rows do not increase the number of underlying decision cells.

| Model | Episodes | Repeats (min–max) | Reward SD | Modal portfolio | Pairwise agreement | Forecast SD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 48 | 5–5 | 0.044 | 78.3% | 62.9% | 0.062 |
| Qwen3 8B — no-think, five repeats | 48 | 5–5 | 0.015 | 92.1% | 86.7% | 0.016 |

## Cell-clustered rank stability

Bootstrap unit: 12 underlying cells; all renderings and repeats remain grouped.
This includes rollout-repeat evidence.

| Model | Mean cell reward | Probability best |
| --- | ---: | ---: |
| Qwen3 4B — no-think, five repeats | 0.681 | 61.3% |
| Qwen3 8B — no-think, five repeats | 0.669 | 38.7% |

- Qwen3 4B — no-think, five repeats exceeds Qwen3 8B — no-think, five repeats by +0.012 reward (95% CI -0.129 to +0.114) and wins 61.3% of cell-clustered bootstrap samples (ties split).

## Paired condition effects

### Qwen3 4B — no-think, five repeats

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: +0.021 (95% bootstrap CI -0.013 to +0.057; mean absolute pair delta 0.051).
- Salience trap − neutral reward: -0.022 (95% bootstrap CI -0.096 to +0.042; mean absolute pair delta 0.084).

### Qwen3 8B — no-think, five repeats

Protocol: `core-v2-blind-fluent`.

- Named − anonymized reward: -0.034 (95% bootstrap CI -0.065 to -0.008; mean absolute pair delta 0.041).
- Salience trap − neutral reward: -0.031 (95% bootstrap CI -0.055 to -0.011; mean absolute pair delta 0.034).
