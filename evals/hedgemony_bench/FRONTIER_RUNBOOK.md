# Frozen OpenAI held-out-v2 runbook

Freeze date: 2026-08-22. Status: **frozen, unexecuted**. The machine-readable
contract is `OPENAI_HELDOUT_V2_CONTRACT.json`. Changing a model, effort,
episode count, prompt, score, output limit, retry rule, or held-out root requires
a new contract before any affected score is observed.

## Experimental question

Can a current model convert calibrated warning evidence into a legal,
resource-constrained hedge, and how much do model scale and reasoning effort
change that ability? The design crosses two models with two effort settings:

| Condition | Effort | Episodes | Purpose |
| --- | --- | ---: | --- |
| `gpt-5.6-terra` | `high` | 96 | primary capability condition |
| `gpt-5.6-terra` | `low` | 96 | bounded-reasoning comparison |
| `gpt-5.6-luna` | `high` | 96 | model-scale comparison |
| `gpt-5.6-luna` | `low` | 96 | low-cost/low-effort corner |

Every condition receives the same 96 committed core episodes in manifest order:
24 underlying strategic cells crossed with named/anonymized labels and
neutral/salience-trap framing. Conditions are reported separately. Paired
within-cell contrasts estimate label and salience sensitivity; Terra–Luna and
high–low contrasts are descriptive, not causal claims about model internals.

The exact IDs, supported effort levels, and prices were checked against official
OpenAI documentation at freeze time: [Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra),
[Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna), and
[model guidance](https://developers.openai.com/api/docs/guides/latest-model).

## Frozen evaluation envelope

- Held-out protocol: `heldout-v2-qualified-hmac-sha256`.
- Manifest root: `3f8e745d6552e062895185650d832e028c6ef4cca182d4ab59e1d936b49b709c`.
- Generator: `strategic-core-v3-discriminating`; all 24 underlying cells pass
  the published quality gates in `HELDOUT_POLICY.md`.
- One rollout per episode; 384 successful requests in total.
- Exact shared benchmark system prompt; no model-specific rewriting.
- JSON-object response mode, provider-default temperature, 4,000 maximum
  completion tokens, one request at a time, and zero benchmark-level retries.
- Errors, refusals, malformed JSON, empty answers, and token exhaustion remain
  in the denominator. No repair model, repair prompt, or human correction.
- Results stay local (`--skip-upload`) until disclosure.

## Spending boundary

At the frozen public rates—Terra $2/M input and $12/M output, Luna $0.20/M
input and $1.20/M output—the preflight assumes an intentionally loose 12,000
input-token and full 4,000 completion-token ceiling for every request. The raw
worst case is $15.2064; a 25% safety multiplier yields $19.008, below the $25
authorization. The OpenAI project itself should also have a $25 budget because
local token bounds cannot prevent every provider-side retry or billing anomaly.

The runner is dry-run by default and will not make a provider request unless all
of these are true:

1. the private manifest regenerates and matches the public commitment;
2. every split/leakage-independent quality check passes;
3. literal prompt sizes remain inside the conservative input bound;
4. `OPENAI_API_KEY` is set locally;
5. both `--execute` and `--approved-budget-usd 25` are supplied.

Dry preflight:

```bash
cd /path/to/hedgemony
export HEDGEMONY_PRIVATE_DIR=/secure/path/hedgemony-heldout-v2
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/run_openai_heldout.py
```

Authorized execution, only after the user states the authorization:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/run_openai_heldout.py \
  --execute --approved-budget-usd 25
```

## Acceptance and disclosure

Before scores are compared, preserve the raw Prime output directory and verify
96 unique episode IDs per condition, the exact model and effort fields, the
manifest root, prompt/completion payloads, errors, latency, token usage, finish
reason, and artifact hashes. Then add a dedicated held-out registry, recompute
scores from raw completions, and report legality, calibration, policy quality,
hedging, overall reward, pair-clustered uncertainty, and all serving failures.

After the contest freeze, disclose the key, private manifest, raw requests and
responses, registry, and analysis together. Until that point, do not inspect or
debug individual private prompts.
