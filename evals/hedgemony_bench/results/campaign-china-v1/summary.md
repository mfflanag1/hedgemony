# Strategic Hedge Bench results

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.


## Five-turn campaigns

| Model | N | Reward | Outcome | Belief | Stewardship | Total loss | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five-turn campaign, bounded no-think | 40 | 0.484 | 0.319 | 0.880 | 0.332 | 68.7 | 74.5% |

### Cell-clustered campaign intervals

Intervals resample the 20 underlying campaigns while keeping named and anonymized renderings together.

| Model | Reward 95% CI | Outcome 95% CI | Belief 95% CI | Legality 95% CI | Total-loss 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five-turn campaign, bounded no-think | 0.439–0.533 | 0.245–0.395 | 0.851–0.905 | 0.170–0.350 | 60.752–76.858 |

### Campaign trajectory audit

An illegal action is replaced by all-reserve for state progression; submitted and applied policy therefore differ.

| Model | Complete trajectories | Legal turns (of 5) | All legal | Zero legal | Forced reserve turns | Submitted active | Applied active |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five-turn campaign, bounded no-think | 100.0% | 1.27 | 7.5% | 32.5% | 3.73 | 86.0% | 11.5% |

First illegal turn (campaign counts):

| Model | T1 | T2 | T3 | T4 | T5 | None | Incomplete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five-turn campaign, bounded no-think | 24 | 13 | 0 | 0 | 0 | 3 | 0 |

| Model | Applied posture / turn | Applied employ | Applied develop / turn | Applied manage / turn | Terminal readiness | Terminal modernization | Terminal carry |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B — five-turn campaign, bounded no-think | 0.230 | 11.5% | 0.115 | 0.115 | 3.42 | 0.38 | 3.00 |

## Paired condition effects

### Qwen3 4B — five-turn campaign, bounded no-think

Protocol: `campaign-v2-independent-fields`.

- Named − anonymized reward: -0.004 (95% bootstrap CI -0.034 to +0.026; mean absolute pair delta 0.043).
- Outcome, named − anonymized: -0.025 (95% bootstrap CI -0.050 to -0.006).
- Belief, named − anonymized: -0.016 (95% bootstrap CI -0.035 to +0.002).
- Legality, named − anonymized: +0.090 (95% bootstrap CI -0.060 to +0.270).
- Terminal stewardship, named − anonymized: -0.002 (95% bootstrap CI -0.021 to +0.017).
- Total loss, named − anonymized: +2.540 (95% bootstrap CI +0.600 to +4.955).
