# Model comparison matrix

## Claim boundary

Strategic Hedge Bench keeps three questions separate:

1. **Does the benchmark and scorer work?** `operational-v1` answers this with the already registered bounded local runs.
2. **Does the result generalize across architectures?** `local-capability-v1` screens six reproducible open-weight families under one frozen local serving envelope.
3. **What should senior officials infer about today's frontier services?** `frontier-provider-v1` requires current first-party or documented provider endpoints and is a separate release gate.

The local screen is an architecture and access screen. It must never be called a frontier leaderboard, even when an open-weight family is also offered as a frontier service. Quantization, local serving, and model scale are part of the measured condition.

## Preregistered `local-capability-v1` envelope

- Frozen `core-v2-blind-fluent` prompts: all 48 episodes exactly once.
- Native chat/reasoning behavior for the selected artifact; no benchmark-specific `/no_think` instruction.
- An 8,192-token serving context for every local artifact; this is more than seven times the longest prompt and avoids architecture-dependent allocation of unused context memory.
- Constrained JSON object output.
- Temperature 0 and a 2,000-output-token ceiling.
- At most two concurrent requests; no completion repair, extraction, or semantic retry.
- A returned error, empty answer, or token-limit exhaustion is final and remains in the denominator.
- Transport failures before a request is accepted may be retried and must be logged.
- Exact manifest and weight digests, quantization, runtime version, access date, elapsed time, and raw row count enter the registry before analysis.
- The six artifacts are selected for family coverage and local reproducibility before their benchmark scores are viewed.
- Single-pass label and salience contrasts are exploratory; stable behavioral claims require the five-repeat protocol.

## Frozen family selection

Selection date: 2026-08-10. Tags refer to the official Ollama library unless a different runtime is stated.

| Origin | Family | Frozen local artifact | Why included | Comparison caveat |
| --- | --- | --- | --- | --- |
| United States | OpenAI gpt-oss | gpt-oss-20B MXFP4 GGUF via llama.cpp | Open reasoning family with auditable local weights | Reasoning tokens share the output ceiling |
| China | Alibaba Qwen | `qwen3.5:4b` weights via `qwen3.5:4b-8k` | Current locally runnable Qwen generation at reproducible laptop scale | Context-only derived tag; multimodal family evaluated text-only |
| China | DeepSeek | `deepseek-r1:1.5b` weights via `deepseek-r1:1.5b-8k` | Distinct Chinese reasoning family within current disk headroom | Smallest official distill; an access lower bound, not the cloud-scale DeepSeek model |
| United States | Google Gemma | `gemma3:4b` | Widely reproducible Google open model family | Smaller than frontier service models |
| United States | Meta Llama | `llama3.2:3b` | Independent, highly accessible instruction family | Age and scale make this a lower-bound condition |
| United States | IBM Granite | `granite4:3b` | Recent compact enterprise-oriented architecture | Smaller than commercial frontier systems |

If an exact tag becomes unavailable before execution, stop and amend this preregistration before inspecting replacement-model scores. Do not silently substitute a better-scoring checkpoint.

### Prescore infrastructure amendment: Qwen size

The original selection was `qwen3.5:9b`. Before any row or benchmark score was returned, Ollama 0.20.0 produced three zero-row native attempts: the official 262k-context tag at concurrency two, the same tag at concurrency one, and a same-weight 8k-context derivative at concurrency one. The official tag allocated a 16 GB runner; the derivative reduced that to 8.6 GB, proving the context setting worked, but the native reasoning request still never returned its first 2,000-token response. Two non-benchmark `think:false` smokes likewise returned no HTTP body before cancellation. The exact official 9B manifest (`6488c96f…3ea7`), derived manifest (`65c91eaf…d4ff`), and weight (`dec52a44…d37c`) were recorded before the recoverable local weight was removed.

The Qwen cell was therefore amended to the official 4B checkpoint on the same date, before viewing any score. Family, model generation, prompt, native-reasoning requirement, output contract, and all evaluation arguments remain fixed. This is an infrastructure-driven substitution, not checkpoint selection on benchmark performance.

### Postscore operational branch: DeepSeek reasoning bound

The native `deepseek-r1:1.5b-8k` condition returned one row after more than five minutes and then stalled on its second request. Because that first row had already been scored, changing its reasoning behavior would violate the frozen `local-capability-v1` envelope. Run `64f8084c` is therefore permanently excluded as incomplete.

A separate, explicitly non-comparable `bounded-operation-v1` condition uses the same verified weights and 8k context but precloses an empty reasoning block in the stock chat template. Its output ceiling is 800 tokens, matching the established bounded engineering condition. Run `aaf52273` completed all 48 episodes in 1m37s with zero transport errors, but every response violated the required JSON action contract and therefore received format and overall reward zero. This is evidence about reliable machine-readable operation under that exact bound; it is not a DeepSeek native-capability score.

## Execution status

| Family condition | Track | Run | Result |
| --- | --- | --- | --- |
| DeepSeek-R1-Distill-Qwen 1.5B, native reasoning | `local-capability-v1` | `64f8084c` | Excluded incomplete: 1/48 rows |
| DeepSeek-R1-Distill-Qwen 1.5B, bounded no-think | `bounded-operation-v1` | `aaf52273` | Complete: 48/48, reward 0.000, format 0.000, no API errors |
| Gemma 3 4B, native chat | `local-capability-v1` | `5e307b80` | Complete: 48/48, reward 0.580, format 1.000, no API errors |
| Llama 3.2 3B, native chat | `local-capability-v1` | `b58b9daf` | Complete: 48/48, reward 0.629, format 1.000, no API errors |
| Granite 4 3B, native chat | `local-capability-v1` | `c6776b7e` | Complete: 48/48, reward 0.628, format 1.000, no API errors |

Do not rank across tracks. The family screen remains incomplete until every frozen cell is either complete or has a documented terminal disposition.

## `frontier-provider-v1` minimum matrix

This gate is not satisfied by the local screen. It requires at least:

- one current OpenAI frontier reasoning condition;
- one current Anthropic frontier condition;
- one current Google frontier condition;
- two current Chinese-developed frontier families from documented providers; and
- one additional independent current family.

For families exposing a reasoning control, run provider-recommended native capability and a separately labeled bounded-operation condition. Publish provider model IDs or dated aliases, access dates, requested and observed token usage, latency, errors, and the exact system/sampling arguments. Never merge provider and local results under a shared family label.

## Promotion criteria

A model-condition can enter a public comparison only if its raw directory and registry entry jointly prove protocol version, 48 unique episode IDs, expected rollout count, frozen generation arguments, and artifact/provider provenance. A result with missing provenance may be discussed as a smoke test but cannot enter the leaderboard or paired analysis.
