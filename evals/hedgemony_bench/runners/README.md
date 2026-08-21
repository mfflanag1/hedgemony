# Local structured-output runners

The stock Ollama template bundled with the tested Qwen3 tags unconditionally opens a `<think>` block. On this machine, `/no_think`, `think: false`, and the OpenAI-compatible token limit did not reliably suppress or bound that hidden reasoning. These derived runners reuse the installed weights and pre-close the block before generation.

Create them locally:

```bash
ollama create qwen3:4b-no-think -f evals/hedgemony_bench/runners/Modelfile.qwen3-no-think
ollama create qwen3:8b-no-think -f evals/hedgemony_bench/runners/Modelfile.qwen3-8b-no-think
```

Evaluation requests must also set OpenAI-compatible constrained JSON:

```json
{"response_format":{"type":"json_object"},"max_tokens":300,"temperature":0}
```

The template change is a runner condition, not a benchmark prompt optimization. Report it as `bounded structured output` and do not pool its results with the stock reasoning condition. A trivial JSON smoke test should complete in fewer than 20 generated tokens before launching a benchmark sweep.

## Common local-screen context

The current Qwen3.5 artifact advertises a 262k context window. Ollama 0.20.0 allocated a 16 GB runner for `qwen3.5:9b` on this host and two zero-row capability attempts failed to return their first 2,000-token response, first at concurrency two and then at one. An 8k-context native attempt and two non-benchmark `think:false` smokes also failed to return. All failures occurred before any benchmark score.

The preregistered local screen therefore fixes serving context at 8,192 tokens for every family—more than seven times the longest benchmark prompt—and changes no model template, reasoning mode, or weights. Create the context-only Qwen tag:

```bash
ollama create qwen3.5:9b-8k -f evals/hedgemony_bench/runners/Modelfile.qwen3.5-9b-8k
ollama create qwen3.5:4b-8k -f evals/hedgemony_bench/runners/Modelfile.qwen3.5-4b-8k
```

Record both the official weight digest and the derived manifest digest. This tag is a serving configuration, not a different checkpoint.

The non-reasoning families use the same context-only pattern. For Gemma 3:

```bash
ollama create gemma3:4b-8k \
  -f evals/hedgemony_bench/runners/Modelfile.gemma3-4b-8k
ollama create llama3.2:3b-8k \
  -f evals/hedgemony_bench/runners/Modelfile.llama3.2-3b-8k
ollama create granite4:3b-8k \
  -f evals/hedgemony_bench/runners/Modelfile.granite4-3b-8k
```

Unlike the bounded reasoning runners, this changes no chat-template behavior.

## DeepSeek-R1 bounded runner

Ollama 0.20.0 ignored a top-level `think:false` field on the
OpenAI-compatible endpoint for `deepseek-r1:1.5b`: the returned message still
contained a full reasoning trace. The official template exposes the intended
no-think branch by pre-closing an empty `<think>` block. The bounded runner
makes only that branch unconditional and fixes the common 8k context:

```bash
ollama create deepseek-r1:1.5b-no-think-8k \
  -f evals/hedgemony_bench/runners/Modelfile.deepseek-r1-1.5b-no-think-8k
```

Report this as `bounded-operation-v1`; do not pool it with the interrupted
native-capability attempt.
