# GPT-5.6 Luna reasoning × output-budget mechanism study

## Result in one sentence

More output budget largely restored final-answer production, but it did not restore strategic execution: at an 8,000-token ceiling, supplied-belief strategy scored **0.988 policy points below** exact transcription, even though the transcription interface control passed perfectly.

## Completion and provenance

- Model endpoint: `gpt-5.6-luna`
- Accepted attempts: **1,728 / 1,728**
- Design: three task modes × two reasoning efforts × four output ceilings × 24 renderings × three repeats
- Contract root: `3950530d930d197aee49400be4864822502b26a3599e49483e1d5668b87a755d`
- Recorded token-derived cost: **$2.4611704** under a hard **$15** authorization
- Collection policy: serial requests, no retries, no repairs, and all errors retained in the denominator
- Raw-result SHA-256: `eefa14688f3f29bfb7909cf19c5bb5bb03a8c1a597777faaa4b5aab7b3e9b955`

The frozen finalizer hash remained unchanged after collection. The generated `summary.json` is authoritative; this document is a post-run reader's guide to that machine-readable artifact.

## Co-primary results

| Estimand | Estimate | 95% cell-bootstrap CI | Exact cell sign-flip p | Holm-adjusted p |
| --- | ---: | ---: | ---: | ---: |
| Full-task answer-coverage reasoning × budget interaction, 1k to 8k | **+0.708** | [0.500, 0.875] | 0.000488 | **0.000977** |
| Supplied-belief strategy minus transcription policy at 8k | **−0.988** | [−1.000, −0.948] | 0.000488 | **0.000977** |

The first result confirms an operational mechanism: high reasoning used the 1,000-token allowance without producing a final answer, while a larger allowance mostly removed that failure. The second result shows that answer production was not the main strategic bottleneck. At 8k, the same endpoint could transcribe the exact portfolio and ledger but almost never construct an admissible high-quality portfolio itself.

## Interface and belief checks

- Transcription-control answer coverage: **100%** across all 576 control attempts.
- Transcription-control exact legality: **100%** across all 576 control attempts.
- Frozen interface gate: **passed** against its 95% threshold.
- Full-task minus supplied-belief calibration at 8k: **−0.007**, 95% CI [−0.042, approximately 0].

The control establishes that the response format, parser, and ledger interface were usable by the model. Supplying authoritative calibrated forecasts barely changed calibration at 8k, while policy performance remained near zero. Together, these checks localize the dominant observed failure to strategic portfolio construction rather than probability transcription or JSON production.

## Arm-level view

| Task and effort | Answer 1k | Answer 2k | Answer 4k | Answer 8k | Policy at 8k | Exact legality at 8k |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full · low | 72.2% | 100% | 100% | 100% | 0.031 | 6.9% |
| Full · high | 0% | 33.3% | 91.7% | 98.6% | 0.042 | 4.2% |
| Strategy only · low | 50.0% | 100% | 100% | 100% | 0.010 | 2.8% |
| Strategy only · high | 1.4% | 25.0% | 68.1% | 100% | 0.014 | 1.4% |
| Transcription · low | 100% | 100% | 100% | 100% | 1.000 | 100% |
| Transcription · high | 100% | 100% | 100% | 100% | 1.000 | 100% |

Each displayed arm contains 72 attempts. Answered-only quantities are deliberately not used for the co-primary output-budget result because conditioning on a returned answer would remove the operational failure being measured.

## Failure accounting

| Frozen category | Attempts |
| --- | ---: |
| Oracle legal success | 585 |
| Portfolio inadmissible | 788 |
| Output limit without final answer | 327 |
| Legal but strategically suboptimal | 23 |
| Provider or transport error | 4 |
| Reserve mismatch | 1 |

The four provider/transport errors were retained and zero-scored under the frozen no-retry policy. Their presence does not trigger the five-consecutive-failure operational stop.

## Interpretation boundary

This is one endpoint under one synthetic strategic-choice environment. It is evidence about the evaluated system's observable behavior, not direct evidence about hidden reasoning, all strategic competence, or every deployment interface. The transcription arm is intentionally easier than strategy: it is an interface-validity control, not a competing capability task. The strategy-minus-control contrast is therefore interpreted as a localized execution gap only because the preregistered interface gate passed.

See `summary.json` for all 24 arm aggregates, telemetry availability, paired intervals, exact tests, and adjustment details. See `OPENAI_REASONING_BUDGET_RUN_REGISTRY.json` for the terminal ledger and raw-artifact hash.
