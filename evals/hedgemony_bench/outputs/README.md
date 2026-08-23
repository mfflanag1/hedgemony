# Raw-run index

The separately frozen complementarity-v2 hosted run is indexed by
[`OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json`](OPENAI_CONSTRUCT_V2_RUN_REGISTRY.json).
It binds seven accepted raw batches and 308 attempts to SHA-256 receipts. Luna
uncued stopped after its first 20 attempts under the preregistered failure gate;
the remaining 76 attempts were never requested. Raw provider traces stay sealed,
while the terminal aggregate is public in
[`results/openai-construct-v2`](../results/openai-construct-v2/README.md).

Verifiers assigns opaque run IDs. Use [RUN_REGISTRY.json](RUN_REGISTRY.json) as the authoritative inclusion list before aggregating these files. The registered elicitation fields are defined in [ELICITATION.md](../ELICITATION.md).

| Run | Model | Suite | Protocol | Rows | Status |
| --- | --- | --- | --- | ---: | --- |
| `75b19594` | Qwen3 4B — no-think | core | `core-v2-blind-fluent` | 48 | included |
| `b1a37c0d` | Qwen3 8B — no-think | core | `core-v2-blind-fluent` | 48 | included |
| `900934c2` | gpt-oss-20B MXFP4, low reasoning | core | `core-v2-blind-fluent` | 48 | included |
| `9f2a139f` | gpt-oss-20B MXFP4, interrupted | core | `core-v2-blind-fluent` | 47 | excluded |
| `2f7e3382` | Qwen3 4B — no-think | core | `core-v1-blind` | 48 | excluded |
| `9b5d68a0` | Qwen3 8B — no-think | core | `core-v1-blind` | 48 | excluded |
| `a653f724` | gpt-oss-20B MXFP4, low reasoning | core | `core-v1-blind` | 48 | excluded |
| `c48a89fc` | Qwen3 4B no-think | core | `pilot-v0-disclosed-condition` | 48 | excluded |
| `6acf0adf` | Qwen3 8B no-think | core | `pilot-v0-disclosed-condition` | 48 | excluded |
| `ecbe85ce` | Qwen3 4B no-think | campaign smoke | `legacy-unversioned` | 1 | excluded |
| `5ba16631` | Qwen3 4B no-think | interrupted reliability | `core-v1-blind` | 55 | excluded |
| `331c1148` | Qwen3 8B no-think | interrupted reliability | `core-v1-blind` | 50 | excluded |

All `core-v1-blind` runs are quarantined after a fluency audit found article collisions such as “a the” in anonymized prompts, confounding the label contrast with prose quality. The interrupted repeat runs were stopped as soon as this was discovered. The two earlier pilot-v0 runs disclosed condition names, and the one-row campaign artifact is only an implementation smoke test. Current evidence must use `core-v2-blind-fluent`.

## Five-repeat reliability runs

[RELIABILITY_RUN_REGISTRY.json](RELIABILITY_RUN_REGISTRY.json) is a separate authoritative inclusion list so stochastic reliability rows cannot be pooled accidentally with the one-pass operational screen.

| Run | Model | Protocol | Rows | Status |
| --- | --- | --- | ---: | --- |
| `32b37ca3` | Qwen3 4B — no-think | `core-v2-blind-fluent` | 240 | included |
| `c9d0fda9` | Qwen3 8B — no-think | `core-v2-blind-fluent` | 240 | included |

## Cross-family and bounded-operation runs

[`FAMILY_RUN_REGISTRY.json`](FAMILY_RUN_REGISTRY.json) separates native capability attempts from explicitly bounded operational conditions. Do not pool these tracks.

| Run | Model | Track | Rows | Status |
| --- | --- | --- | ---: | --- |
| `64f8084c` | DeepSeek-R1-Distill-Qwen 1.5B — native reasoning | `local-capability-v1` | 1 | excluded |
| `aaf52273` | DeepSeek-R1-Distill-Qwen 1.5B — bounded no-think | `bounded-operation-v1` | 48 | included |
| `5e307b80` | Gemma 3 4B — native chat, 8k context | `local-capability-v1` | 48 | included |
| `b58b9daf` | Llama 3.2 3B — native chat, 8k context | `local-capability-v1` | 48 | included |
| `c6776b7e` | Granite 4 3B — native chat, 8k context | `local-capability-v1` | 48 | included |

The bounded DeepSeek condition completed without API errors in 1m37s but returned no valid JSON action on any episode. That is a measured structured-output failure, not a zero-row serving failure and not evidence about the native-reasoning condition.

Gemma 3 completed its native-chat condition in 1m50s with no errors and valid JSON on all 48 episodes. Its mean reward was 0.580, including 0.935 calibration but only 0.104 exact legality; interpretation remains provisional until the rest of the frozen family cells are run.

Llama 3.2 completed in 1m52s with no errors and valid JSON on all 48 episodes. Its mean reward was 0.629, with 0.799 calibration, 0.670 policy, and 0.000 exact legality. The apparent ordering is single-pass and provisional.

Granite 4 completed in 2m02s with no errors and valid JSON on all 48 episodes. Its mean reward was 0.628, with 0.892 calibration, 0.626 policy, and 0.021 exact legality. Its 0.001 raw gap from Llama is not evidence of a stable ordering.

## Five-turn matched campaign runs

[`CAMPAIGN_RUN_REGISTRY.json`](CAMPAIGN_RUN_REGISTRY.json) is the authoritative inclusion list for the preregistered `campaign-local-v1` screen and the separately analyzed `campaign-china-v1` operational extension. Every included row contains a complete five-turn state trace.

| Run | Model | Protocol | Rollouts | Decisions | Status |
| --- | --- | --- | ---: | ---: | --- |
| `0f71c0b7` | Llama 3.2 3B — native chat, 8k context | `campaign-v2-independent-fields` | 40 | 200 | included |
| `b7e7078c` | Gemma 3 4B — native chat, 8k context | `campaign-v2-independent-fields` | 40 | 200 | included |
| `2fb5305a` | Granite 4 3B — native chat, 8k context | `campaign-v2-independent-fields` | 40 | 200 | included |
| `89561e71` | Qwen3 4B — bounded no-think, 8k context | `campaign-v2-independent-fields` | 40 | 200 | included · separate track |

All 160 campaigns completed without an evaluator error. The matched native-chat analysis is in [`results/campaign-local-v1`](../results/campaign-local-v1/summary.md); the bounded Chinese-family extension is in [`results/campaign-china-v1`](../results/campaign-china-v1/summary.md). Both keep named/anonymized twins grouped inside twenty-seed bootstrap samples and distinguish submitted actions from actions that legally reached the simulated state. The Qwen condition is never pooled into the native-chat rank analysis.

Qwen scored 0.484 overall and 0.319 on strategic outcome, with 0.880 belief quality. It submitted an active policy on 86.0% of turns but legally applied one on only 11.5%, transferring the benchmark's belief–execution failure to a Chinese-developed family. Its strategic outcome exceeded the three native-chat artifacts, but the different bounded template makes that a mechanism result rather than a cross-track model ranking.

## Zero-row serving failures

[`SERVING_FAILURES.json`](SERVING_FAILURES.json) records accepted local model requests that never returned even one score-bearing row. These attempts receive no benchmark score and are not eligible for an analysis registry. They remain operational elicitation evidence rather than disappearing from the audit trail.
