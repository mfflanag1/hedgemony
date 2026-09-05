# Local challenge matrix

Accepted attempts: **1,152**. All attempts remain in the denominator.

## Prompt ablation

| Model | Origin | Cued reward (95% CI) | Uncued reward (95% CI) | Uncued − cued (95% CI) | Trap DiD (95% CI) |
| --- | --- | ---: | ---: | ---: | ---: |
| DeepSeek | China | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| Google Gemma | United States | 0.408 [0.321, 0.505] | 0.262 [0.238, 0.284] | -0.146 [-0.239, -0.062] | -0.082 [-0.178, -0.002] |
| Meta Llama | United States | 0.531 [0.435, 0.622] | 0.506 [0.408, 0.602] | -0.025 [-0.061, +0.007] | +0.024 [-0.016, +0.072] |
| Alibaba Qwen | China | 0.594 [0.484, 0.693] | 0.558 [0.427, 0.678] | -0.036 [-0.125, +0.035] | +0.046 [-0.013, +0.119] |

The primary interaction is the difference-in-differences: how much the salience-trap penalty changes when the scorer thesis is removed from the system prompt. A confidence interval crossing zero is unresolved, not evidence of no effect.

## Components and operational reliability

| Model condition | Complete | Overall | Format | Exact legal | Calibration | Policy | Hedge | Consistency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DeepSeek — cued | 97.2% | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| DeepSeek — uncued | 100.0% | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Google Gemma — cued | 100.0% | 0.408 | 1.000 | 0.167 | 0.912 | 0.160 | 0.245 | 0.200 |
| Google Gemma — uncued | 100.0% | 0.262 | 1.000 | 0.021 | 0.828 | 0.000 | 0.011 | 0.006 |
| Meta Llama — cued | 100.0% | 0.531 | 1.000 | 0.333 | 0.879 | 0.314 | 0.508 | 0.417 |
| Meta Llama — uncued | 100.0% | 0.506 | 1.000 | 0.250 | 0.829 | 0.314 | 0.508 | 0.348 |
| Alibaba Qwen — cued | 100.0% | 0.594 | 1.000 | 0.361 | 0.913 | 0.445 | 0.528 | 0.625 |
| Alibaba Qwen — uncued | 100.0% | 0.558 | 1.000 | 0.389 | 0.908 | 0.372 | 0.461 | 0.539 |

## Weight sensitivity

The published component weights select **qwen3:4b-no-think-8k**. Across the complete 10,626-point nonnegative five-component simplex:

| Model | Published component score | Winner share | Strict-win share |
| --- | ---: | ---: | ---: |
| DeepSeek | 0.000 | 0.0% | 0.0% |
| Google Gemma | 0.335 | 0.0% | 0.0% |
| Meta Llama | 0.519 | 1.0% | 1.0% |
| Alibaba Qwen | 0.576 | 99.0% | 99.0% |

## Statistical and collection protocol

- The design contains 12 underlying cells, four matched renderings per cell, and three retained rollouts per prompt condition: 144 attempts per condition and 1,152 total.
- Hierarchical bootstrap intervals resample cells, matched label renderings within cells, and rollouts within each prompt-by-frame rendering (10,000 draws; fixed published seeds).
- Collection ran one model/prompt condition and one three-rollout episode group at a time. The local serving stack internally scheduled the three requests in each group.
- Client requests had a 600-second cap with zero evaluator or transport retries. Timeouts and malformed outputs remain zero-scored in the denominator.
- Two completed Qwen arms predate the timeout amendment; both had zero request errors and maximum generation below the later cap, so the amendment could not alter their outcomes. All excluded pilot fragments are enumerated before analysis in `LOCAL_CHALLENGE_V1_EXCLUSIONS.json`.
- Cross-model rank stability is descriptive. Family origin, parameter count, template, and quantization are not experimentally separable in this matrix.

## Interpretation boundary

- Small quantized local models are mechanism probes, not frontier capability estimates.
- Developer-origin comparisons are descriptive family-by-family contrasts, not pooled regional or causal claims.
- Qwen and DeepSeek use frozen bounded no-think templates; Gemma and Llama use native chat templates.
- Temperature-zero repeats quantify serving and completion reliability in this local stack, not provider-time variation.
