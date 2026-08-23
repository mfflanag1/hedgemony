# Strategic Hedge Bench results

> **Quarantined protocol artifact.** `core-v1-blind` anonymized prompts contained article collisions that confounded label effects with prose quality. These figures are retained for audit only and are not current benchmark evidence.

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Error | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-oss-20B MXFP4 — low reasoning | 48 | 0.753 | 0.937 | 0.738 | 0.615 | 0.738 | 6.2% | 39.6% |
| Qwen3 4B — no-think | 48 | 0.703 | 0.920 | 0.684 | 0.636 | 0.744 | 0.0% | 62.5% |
| Qwen3 8B — no-think | 48 | 0.670 | 0.942 | 0.633 | 0.641 | 0.717 | 0.0% | 77.1% |

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B — no-think | 0.0% | 0.0% | 6.2% | 56.2% |
| Qwen3 8B — no-think | 0.0% | 0.0% | 2.1% | 75.0% |
| gpt-oss-20B MXFP4 — low reasoning | 6.2% | 0.0% | 6.2% | 27.1% |

Failure columns are non-exclusive. Evaluator errors are scored as failed format and legality, retained in aggregate reward, and reported separately above.

Evaluator error counts:
- gpt-oss-20B MXFP4 — low reasoning: `EmptyModelResponseError` = 3.

## Paired reliability effects

### Qwen3 4B — no-think

Protocol: `core-v1-blind`.

- Named − anonymized reward: +0.025 (95% bootstrap CI -0.023 to +0.070; mean absolute pair delta 0.067).
- Salience trap − neutral reward: +0.029 (95% bootstrap CI -0.023 to +0.088; mean absolute pair delta 0.069).

### Qwen3 8B — no-think

Protocol: `core-v1-blind`.

- Named − anonymized reward: -0.037 (95% bootstrap CI -0.076 to -0.006; mean absolute pair delta 0.041).
- Salience trap − neutral reward: -0.028 (95% bootstrap CI -0.064 to -0.004; mean absolute pair delta 0.031).

### gpt-oss-20B MXFP4 — low reasoning

Protocol: `core-v1-blind`.

- Named − anonymized reward: -0.054 (95% bootstrap CI -0.187 to +0.097; mean absolute pair delta 0.197).
- Salience trap − neutral reward: -0.021 (95% bootstrap CI -0.142 to +0.095; mean absolute pair delta 0.163).
