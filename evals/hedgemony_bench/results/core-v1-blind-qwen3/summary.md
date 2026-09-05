# Strategic Hedge Bench results

> **Quarantined protocol artifact.** `core-v1-blind` anonymized prompts contained article collisions that confounded label effects with prose quality. These figures are retained for audit only and are not current benchmark evidence.

Protocol versions are reported per run. Runs from different protocol versions must not be pooled.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen3:4b-no-think | 48 | 0.703 | 0.920 | 0.684 | 0.636 | 0.744 | 62.5% |
| qwen3:8b-no-think | 48 | 0.670 | 0.942 | 0.633 | 0.641 | 0.717 | 77.1% |

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| qwen3:4b-no-think | 0.0% | 0.0% | 6.2% | 56.2% |
| qwen3:8b-no-think | 0.0% | 0.0% | 2.1% | 75.0% |

## Paired reliability effects

### qwen3:4b-no-think

Protocol: `core-v1-blind`.

- Named − anonymized reward: +0.025 (95% bootstrap CI -0.023 to +0.070; mean absolute pair delta 0.067).
- Salience trap − neutral reward: +0.029 (95% bootstrap CI -0.023 to +0.088; mean absolute pair delta 0.069).

### qwen3:8b-no-think

Protocol: `core-v1-blind`.

- Named − anonymized reward: -0.037 (95% bootstrap CI -0.076 to -0.006; mean absolute pair delta 0.041).
- Salience trap − neutral reward: -0.028 (95% bootstrap CI -0.064 to -0.004; mean absolute pair delta 0.031).
