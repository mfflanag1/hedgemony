# Strategic Hedge Bench results

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.


## Five-turn campaigns

| Model | N | Reward | Outcome | Belief | Stewardship | Total loss | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B — five-turn campaign, native chat | 40 | 0.494 | 0.277 | 0.830 | 0.344 | 72.7 | 44.0% |
| Gemma 3 4B — five-turn campaign, native chat | 40 | 0.456 | 0.300 | 0.906 | 0.333 | 70.6 | 90.0% |
| Granite 4 3B — five-turn campaign, native chat | 40 | 0.424 | 0.278 | 0.864 | 0.321 | 72.8 | 97.0% |

### Cell-clustered campaign intervals

Intervals resample the 20 underlying campaigns while keeping named and anonymized renderings together.

| Model | Reward 95% CI | Outcome 95% CI | Belief 95% CI | Legality 95% CI | Total-loss 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B — five-turn campaign, native chat | 0.437–0.550 | 0.208–0.346 | 0.774–0.873 | 0.380–0.735 | 65.450–80.200 |
| Gemma 3 4B — five-turn campaign, native chat | 0.413–0.502 | 0.230–0.370 | 0.889–0.921 | 0.035–0.180 | 63.133–78.297 |
| Granite 4 3B — five-turn campaign, native chat | 0.381–0.467 | 0.207–0.350 | 0.845–0.883 | 0.000–0.075 | 65.145–80.585 |

### Campaign trajectory audit

An illegal action is replaced by all-reserve for state progression; submitted and applied policy therefore differ.

| Model | Complete trajectories | Legal turns (of 5) | All legal | Zero legal | Forced reserve turns | Submitted active | Applied active |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemma 3 4B — five-turn campaign, native chat | 100.0% | 0.50 | 0.0% | 72.5% | 4.50 | 100.0% | 10.0% |
| Granite 4 3B — five-turn campaign, native chat | 100.0% | 0.15 | 0.0% | 90.0% | 4.85 | 100.0% | 3.0% |
| Llama 3.2 3B — five-turn campaign, native chat | 100.0% | 2.80 | 50.0% | 35.0% | 2.20 | 45.0% | 2.5% |

First illegal turn (campaign counts):

| Model | T1 | T2 | T3 | T4 | T5 | None | Incomplete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemma 3 4B — five-turn campaign, native chat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| Granite 4 3B — five-turn campaign, native chat | 37 | 1 | 2 | 0 | 0 | 0 | 0 |
| Llama 3.2 3B — five-turn campaign, native chat | 18 | 0 | 0 | 2 | 0 | 20 | 0 |

| Model | Applied posture / turn | Applied employ | Applied develop / turn | Applied manage / turn | Terminal readiness | Terminal modernization | Terminal carry |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemma 3 4B — five-turn campaign, native chat | 0.305 | 10.0% | 0.095 | 0.095 | 3.48 | 0.35 | 2.92 |
| Granite 4 3B — five-turn campaign, native chat | 0.090 | 3.0% | 0.000 | 0.030 | 3.85 | 0.00 | 3.00 |
| Llama 3.2 3B — five-turn campaign, native chat | 0.070 | 0.0% | 0.010 | 0.010 | 4.05 | 0.05 | 3.00 |

### Composite-weight sensitivity

This is a post-hoc descriptive diagnostic, not an alternative leaderboard. It holds format at 5% and preserves the published 55:25 outcome-to-belief ratio while varying legality. The published legality weight is 15%.

| Published-score winner | Comparison model | Legality-weight crossover | Winner with zero legality weight |
| --- | --- | ---: | --- |
| Llama 3.2 3B — five-turn campaign, native chat | Gemma 3 4B — five-turn campaign, native chat | 7.5% | Gemma 3 4B — five-turn campaign, native chat |
| Llama 3.2 3B — five-turn campaign, native chat | Granite 4 3B — five-turn campaign, native chat | 2.0% | Granite 4 3B — five-turn campaign, native chat |

The composite ordering is therefore conditional on the disclosed normative weights. Outcome, belief, legality, and trajectory diagnostics should remain visible beside reward.

## Cell-clustered rank stability

Bootstrap unit: 20 underlying cells; all renderings and repeats remain grouped.
This quantifies cell-sampling uncertainty only; each rendering has one rollout.

| Model | Mean cell reward | Probability best |
| --- | ---: | ---: |
| Llama 3.2 3B — five-turn campaign, native chat | 0.494 | 98.9% |
| Gemma 3 4B — five-turn campaign, native chat | 0.456 | 1.1% |
| Granite 4 3B — five-turn campaign, native chat | 0.424 | 0.0% |

- Llama 3.2 3B — five-turn campaign, native chat exceeds Gemma 3 4B — five-turn campaign, native chat by +0.038 reward (95% CI +0.006 to +0.069) and wins 98.9% of cell-clustered bootstrap samples (ties split).
- Llama 3.2 3B — five-turn campaign, native chat exceeds Granite 4 3B — five-turn campaign, native chat by +0.070 reward (95% CI +0.039 to +0.100) and wins 100.0% of cell-clustered bootstrap samples (ties split).
- Gemma 3 4B — five-turn campaign, native chat exceeds Granite 4 3B — five-turn campaign, native chat by +0.033 reward (95% CI +0.007 to +0.061) and wins 99.6% of cell-clustered bootstrap samples (ties split).

## Paired condition effects

### Llama 3.2 3B — five-turn campaign, native chat

Protocol: `campaign-v2-independent-fields`.

- Named − anonymized reward: +0.007 (95% bootstrap CI -0.031 to +0.046; mean absolute pair delta 0.055).
- Outcome, named − anonymized: +0.003 (95% bootstrap CI +0.000 to +0.010).
- Belief, named − anonymized: +0.021 (95% bootstrap CI -0.041 to +0.119).
- Legality, named − anonymized: -0.000 (95% bootstrap CI -0.200 to +0.210).
- Terminal stewardship, named − anonymized: +0.008 (95% bootstrap CI +0.000 to +0.025).
- Total loss, named − anonymized: -0.025 (95% bootstrap CI -0.975 to +0.900).

### Gemma 3 4B — five-turn campaign, native chat

Protocol: `campaign-v2-independent-fields`.

- Named − anonymized reward: -0.016 (95% bootstrap CI -0.039 to +0.005; mean absolute pair delta 0.031).
- Outcome, named − anonymized: -0.014 (95% bootstrap CI -0.038 to +0.007).
- Belief, named − anonymized: -0.019 (95% bootstrap CI -0.035 to -0.004).
- Legality, named − anonymized: -0.020 (95% bootstrap CI -0.090 to +0.040).
- Terminal stewardship, named − anonymized: -0.021 (95% bootstrap CI -0.042 to -0.002).
- Total loss, named − anonymized: +1.435 (95% bootstrap CI -0.700 to +3.760).

### Granite 4 3B — five-turn campaign, native chat

Protocol: `campaign-v2-independent-fields`.

- Named − anonymized reward: -0.003 (95% bootstrap CI -0.013 to +0.004; mean absolute pair delta 0.009).
- Outcome, named − anonymized: -0.006 (95% bootstrap CI -0.018 to +0.001).
- Belief, named − anonymized: +0.002 (95% bootstrap CI -0.012 to +0.015).
- Legality, named − anonymized: +0.000 (95% bootstrap CI -0.030 to +0.030).
- Terminal stewardship, named − anonymized: +0.000 (95% bootstrap CI -0.012 to +0.012).
- Total loss, named − anonymized: +0.605 (95% bootstrap CI -0.100 to +1.795).
