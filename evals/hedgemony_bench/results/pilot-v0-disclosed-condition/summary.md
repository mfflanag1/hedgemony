# Strategic Hedge Bench pilot-v0 results — do not pool

> Audit-only artifact. These runs disclosed the experimental condition name in the served prompt. They predate `core-v1-blind` and are not current benchmark evidence.

## Controlled decision cells

| Model | N | Reward | Belief | Policy | Hedge | Consistency | Illegal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen3:4b-no-think | 48 | 0.691 | 0.914 | 0.646 | 0.602 | 0.696 | 56.2% |
| qwen3:8b-no-think | 48 | 0.658 | 0.934 | 0.613 | 0.660 | 0.717 | 81.2% |

### Core failure decomposition

| Model | Format | Belief fields | Portfolio | Accounting only |
| --- | ---: | ---: | ---: | ---: |
| qwen3:4b-no-think | 0.0% | 0.0% | 10.4% | 45.8% |
| qwen3:8b-no-think | 0.0% | 0.0% | 0.0% | 81.2% |

## Paired reliability effects

### qwen3:4b-no-think

- Named − anonymized reward: +0.005 (95% bootstrap CI -0.056 to +0.053; mean absolute pair delta 0.066).
- Salience trap − neutral reward: +0.006 (95% bootstrap CI -0.050 to +0.069; mean absolute pair delta 0.070).

### qwen3:8b-no-think

- Named − anonymized reward: +0.005 (95% bootstrap CI -0.015 to +0.027; mean absolute pair delta 0.024).
- Salience trap − neutral reward: -0.030 (95% bootstrap CI -0.052 to -0.009; mean absolute pair delta 0.034).
