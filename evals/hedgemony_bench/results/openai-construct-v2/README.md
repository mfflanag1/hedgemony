# Construct-v2 hosted validation: terminal results note

## Disposition

**Confirmatory status: not estimable after the preregistered operational stop.**

The frozen design planned 384 attempts. Luna uncued produced 11
provider-or-empty failures in its first 20 attempts, exceeding the contract's
50% gate. Its remaining 76 attempts were never requested. The accepted dataset
therefore contains 308 attempts. No missing rows are imputed, no failed request
is retried, and no confirmatory cued-versus-uncued interaction is estimated.

## All-attempt descriptive results

Failures remain zero-scored in every mean.

| Model | Prompt | Attempts | Answer coverage | Reward | Calibration | Policy | Hedge | Consistency | Format | Exact legality |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.6 Terra | cued | 96 | 0.771 | 0.725 | 0.771 | 0.720 | 0.631 | 0.720 | 0.771 | 0.771 |
| GPT-5.6 Terra | uncued | 96 | 0.615 | 0.580 | 0.615 | 0.577 | 0.507 | 0.577 | 0.615 | 0.615 |
| GPT-5.6 Luna | cued | 96 | 0.635 | 0.203 | 0.635 | 0.015 | 0.018 | 0.015 | 0.635 | 0.021 |
| GPT-5.6 Luna | uncued, stopped | 20 | 0.450 | 0.135 | 0.450 | 0.000 | 0.000 | 0.000 | 0.450 | 0.000 |

## Selection-conditioned diagnostic

This table describes returned answers only. It is useful for failure
decomposition but is not a substitute for the all-attempt estimand.

| Model | Prompt | Returned answers | Mean reward | Policy | Hedge | Exact legality |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.6 Terra | cued | 74 | 0.940 | 0.933 | 0.819 | 1.000 |
| GPT-5.6 Terra | uncued | 59 | 0.944 | 0.940 | 0.824 | 1.000 |
| GPT-5.6 Luna | cued | 61 | 0.319 | 0.024 | 0.028 | 0.033 |
| GPT-5.6 Luna | uncued, stopped | 9 | 0.300 | 0.000 | 0.000 | 0.000 |

The decomposition is sharper than the composite alone. When Terra returned an
answer, all 133 observed answers were exactly executable and answered-only
reward was about 0.94. Luna returned content on 70 observed attempts but only
two were exactly legal; its failure was not merely silence.

## Reliability and cost

- 105/308 accepted attempts had a provider error or empty final response.
- The sealed raw artifacts contain 104 `EmptyModelResponseError` rows and one
  output-limit `ModelError`; all remain in the denominator.
- Token-derived artifact cost is **$2.4423948**, below the authorized $5 cap.
  Provider invoice rounding may differ slightly.
- Raw provider traces remain sealed. The public
  [`OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json`](../../outputs/OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json)
  binds every accepted batch to metadata and result SHA-256 digests.

## Verification

The frozen finalizer independently rescored all accepted rows before producing
the authoritative [`summary.json`](summary.json) and terminal
[`summary.md`](summary.md). With access to the sealed traces:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/finalize_prospective.py construct-v2 --check
```

The public release audit verifies the contract root, accepted batch sequence,
row and coverage reconciliation, stop disposition, cost ceiling, raw hashes,
and terminal-summary hashes. It does not claim public row-level reproduction
while the raw traces are withheld.
