# OpenAI held-out-v2 results

Status: **complete and independently rescored**. This report contains aggregates and artifact hashes only; private prompts, answer keys, seeds, and traces remain withheld.

## Run design

The frozen study crossed GPT-5.6 Terra and GPT-5.6 Luna with high and low reasoning effort. Each condition received the same 96 held-out renderings from 24 underlying strategic cells. Primary results retain provider failures as zero-scored attempts. Confidence intervals resample the 24 cells, keeping their four renderings together.

| Condition | N | Overall (95% CI) | Belief | Policy | Hedge | Consistency | Legal | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-5.6-terra / high | 96 | 0.913 (0.905–0.919) | 1.000 | 0.982 | 0.595 | 0.982 | 100.0% | 0.0% |
| gpt-5.6-terra / low | 96 | 0.909 (0.901–0.916) | 0.999 | 0.965 | 0.606 | 0.967 | 100.0% | 0.0% |
| gpt-5.6-luna / high | 96 | 0.794 (0.702–0.866) | 0.875 | 0.852 | 0.525 | 0.852 | 85.4% | 12.5% |
| gpt-5.6-luna / low | 96 | 0.888 (0.877–0.898) | 1.000 | 0.898 | 0.619 | 0.898 | 100.0% | 0.0% |

## Paired primary contrasts

| Contrast | Reward delta | Cell-clustered 95% CI |
| --- | ---: | ---: |
| Terra: high − low effort | +0.004 | -0.003 to +0.011 |
| Luna: high − low effort | -0.094 | -0.183 to -0.024 |
| High effort: Terra − Luna | +0.119 | +0.049 to +0.210 |
| Low effort: Terra − Luna | +0.021 | +0.012 to +0.030 |
| Effort × model interaction | +0.098 | +0.027 to +0.190 |

## What changed with effort

| Model | Belief Δ | Policy Δ | Hedge Δ | Consistency Δ |
| --- | ---: | ---: | ---: | ---: |
| Terra high − low | +0.001 | +0.017 | -0.011 | +0.015 |
| Luna high − low | -0.125 | -0.045 | -0.094 | -0.046 |

- Terra: 78.1% exact portfolio agreement between effort arms across 96 jointly answered episodes; mean absolute forecast difference 0.003.
- Luna: 54.0% exact portfolio agreement between effort arms across 84 jointly answered episodes; mean absolute forecast difference 0.0003.

## Matched rendering effects

| Condition | Named − anonymized | Trap − neutral |
| --- | ---: | ---: |
| terra-high | -0.006 (-0.017 to +0.003) | +0.004 (-0.002 to +0.011) |
| terra-low | +0.002 (-0.008 to +0.010) | +0.001 (-0.008 to +0.012) |
| luna-high | +0.003 (-0.121 to +0.116) | -0.009 (-0.097 to +0.084) |
| luna-low | -0.008 (-0.021 to +0.005) | -0.009 (-0.022 to +0.004) |

None of the eight aggregate rendering-effect intervals excludes zero in this one-pass pilot. Luna/high has large absolute paired movement because its empty responses are uneven at the individual rendering level, despite balanced aggregate error counts across labels and frames.

## What the run establishes

- Terra was robust in this envelope: both arms answered and produced exactly legal JSON on all 96 rows. Its high-effort advantage was only +0.004 reward.
- Luna high effort returned no final answer on 12/96 rows (12.5%; cell-clustered 95% CI 4.2%–22.9%). All 12 failures reached the 4,000-token ceiling and remain in the primary denominator.
- Among the 84 episodes where both Luna arms answered, high minus low was +0.018 reward (descriptive clustered interval +0.004 to +0.031). This selection-conditioned result cannot erase the operational failure rate.
- Hedge quality was the least saturated substantive component in every arm. The benchmark therefore retains discrimination even where formatting, legality, and calibration approach ceiling.

## Integrity receipt

- 384 rows verified across 4 conditions; 384 scores independently recomputed.
- Commitment root: `3f8e745d6552e062895185650d832e028c6ef4cca182d4ab59e1d936b49b709c`.
- Recorded artifact cost: **$2.59** against a $25 authorization.
- Raw artifact SHA-256 hashes are recorded in `outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json`.

### Collection deviation

The initial wrapper briefly launched one request per condition in parallel. Three completed rows were retained; one Luna/high request was canceled before a row was saved and was later collected once. All remaining collection was sequential. The saved dataset remains complete, matched, unretried at the benchmark-row level, and exactly rescored. The run nevertheless did not satisfy the frozen cross-condition max_concurrent=1 control at startup.

## Interpretation limits

This is one rollout per rendering, not a behavioral-repeat study. The intervals measure variation across the 24 synthetic strategic cells; they do not estimate provider-time variance. The Luna result identifies an endpoint/output-budget interaction, not a universal effect of reasoning effort. No claim is made about real-world military judgment.
