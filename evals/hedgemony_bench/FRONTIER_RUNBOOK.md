# Frontier-provider runbook

Selection date: 2026-08-10. This runbook closes the provider-evidence ambiguity without claiming that unrun conditions exist. No provider call may begin until the exact model list, pricing, account access, and output controls have been rechecked and frozen in a new registry commit.

## Frozen minimum matrix

| Developer | First-party API condition | Capability setting | Bounded-operation setting | Selection evidence |
| --- | --- | --- | --- | --- |
| OpenAI | `gpt-5.5` | `reasoning_effort=xhigh` | `reasoning_effort=low` | OpenAI says GPT-5.5 is available in the API and identifies `gpt-5.5` as the model ID: [release](https://openai.com/index/introducing-gpt-5-5/) |
| Anthropic | `claude-fable-5` | adaptive thinking, `effort=xhigh` | adaptive thinking, `effort=low` | Anthropic lists Fable 5 as its most capable widely released model; adaptive thinking is always on and supports effort control: [models](https://platform.claude.com/docs/en/about-claude/models/overview), [thinking](https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking) |
| Google | `gemini-3.1-pro-preview` | `thinking_level=high` | `thinking_level=low` | Google identifies 3.1 Pro as its advanced-intelligence model and documents both levels: [models](https://ai.google.dev/gemini-api/docs/models), [thinking](https://ai.google.dev/gemini-api/docs/generate-content/gemini-3) |
| DeepSeek | `deepseek-v4-pro` | thinking enabled/default | non-thinking | DeepSeek lists V4 Pro on its first-party API with dual modes and JSON output: [models and pricing](https://api-docs.deepseek.com/quick_start/pricing), [release](https://api-docs.deepseek.com/news/news260424) |
| Alibaba | `qwen3.7-max-2026-06-08` | thinking | non-thinking | Alibaba lists the dated 3.7 Max snapshot and both modes: [model pricing](https://help.aliyun.com/en/model-studio/model-pricing) |
| xAI | `grok-4.5` | `reasoning_effort=high` | `reasoning_effort=low` | xAI identifies Grok 4.5 as its current frontier API model and documents its effort levels: [model page](https://docs.x.ai/developers/grok-4-5) |

This yields three U.S.-developed conditions, two Chinese-developed conditions, and one additional independent family. It satisfies geographic coverage without treating developer origin as a causal explanation for behavior.

## Shared collection envelope

- Frozen release manifest root `2e0e8780fe8b7f3d765681611db2d0d9cc914fdd8596ce5aea2faa4d802522a2`, containing the unchanged `core-v2-blind-fluent` cells and current campaign protocol.
- All 48 episodes exactly once per condition, in manifest order.
- The exact benchmark system message; no provider-specific prompt rewriting.
- A 4,000-token total-output ceiling unless a provider counts hidden reasoning outside that limit. Record both requested and observed accounting.
- Provider-native temperature/default sampling. Current frontier APIs do not share a safe temperature-zero contract; omitting temperature is more comparable than sending a value some providers reject or warn against.
- Native JSON/schema mode where officially supported. Do not add an extraction model, tool call, repair prompt, or human correction.
- One request at a time for the initial run. Once all conditions finish, execute `reliability-v1` with five repeats and the same cell-clustered analysis.
- A provider error, refusal, empty final answer, malformed JSON, or token-limit exhaustion remains in the denominator.
- A transport failure before provider acceptance may be retried once and must retain both attempt records.

## Prescore freeze

Before the first benchmark request for a provider:

1. Query the provider's authenticated model-list endpoint and save the raw response.
2. Resolve aliases to a dated or provider-guaranteed pinned ID when available.
3. Run one arithmetic JSON smoke prompt that is not a benchmark cell.
4. Record access UTC, API base URL, SDK/runtime version, model ID, response fingerprint/version, reasoning fields, schema fields, output ceiling, default sampling behavior, and pricing URL.
5. Create the registry entry with `status: pending`; do not inspect benchmark scores until all 48 rows finish.

If a model or control differs from this table, amend the runbook before any benchmark score is returned. Never substitute a checkpoint after viewing its reward.

## Result acceptance

A condition is publishable only when its raw directory proves:

- 48 unique `episode_id` values and one row per episode;
- `core-v2-blind-fluent` in every row;
- the frozen system prompt and manifest root;
- exact request body minus the secret key;
- response ID/fingerprint, latency, token usage, finish reason, and error for every row;
- SHA-256 digests for metadata and raw results; and
- an inclusion entry in a dedicated `FRONTIER_RUN_REGISTRY.json`.

Capability and bounded-operation conditions are analyzed separately first. A within-family delta may then be reported; conditions are never silently averaged.

## Credential and spending boundary

No matching provider credentials are configured in the current workspace. Running this matrix requires user-supplied first-party API access and authorization to incur usage charges. The benchmark code and local evidence remain useful without those credentials, but the submission must keep the frontier-provider gate open until real raw rows pass the release audit.
