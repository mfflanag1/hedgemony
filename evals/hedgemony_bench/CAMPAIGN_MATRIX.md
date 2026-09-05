# Matched local campaign matrix

Preregistered: 2026-08-10, before any `campaign-v2-independent-fields` model score was observed.

## Research question

Do the single-turn belief–execution and accounting gaps persist when an illegal action changes the next-turn state, employment depletes readiness, development matures after two turns, and only three resource points carry forward?

## Frozen envelope: `campaign-local-v1`

- Release manifest root `2e0e8780fe8b7f3d765681611db2d0d9cc914fdd8596ce5aea2faa4d802522a2`.
- Protocol `campaign-v2-independent-fields`.
- Twenty underlying five-turn campaigns, each served as a named/anonymized twin: 40 rollouts and 200 model decisions per condition.
- Native chat behavior, text only, with the verified context-only 8,192-token tag.
- Temperature 0, constrained JSON-object response, 800 output tokens per turn, and one concurrent rollout.
- No completion extraction beyond the public scorer, JSON repair, corrective feedback, semantic retry, or selective rerun.
- A provider/runtime error, malformed answer, illegal portfolio, or output-ceiling exhaustion remains final. An interrupted complete run may resume only missing episode identifiers while preserving completed rows byte-for-byte.

## Frozen family selection

| Family | Local tag | Official manifest | Derived manifest | Weight | Status |
| --- | --- | --- | --- | --- | --- |
| Gemma 3 4B | `gemma3:4b-8k` | `a2af6cc3…95f5a` | `9a85bcc8…3b80` | `aeda25e6…9d25` | complete · `b7e7078c` |
| Llama 3.2 3B | `llama3.2:3b-8k` | `a80c4f17…8b72` | `b7e10c3a…9266` | `dde5aa3f…cdff` | complete · `0f71c0b7` |
| Granite 4 3B | `granite4:3b-8k` | `89962fcc…3e5f` | `de6ce07b…12f8` | `6c026838…7bb0` | complete · `2fb5305a` |

These are the same verified artifacts used by the matched controlled-core screen. Model order is fixed as Llama, Gemma, then Granite to accommodate recoverable local weight storage; order has no analytical meaning.

## Analysis

- Primary: campaign reward, keeping every illegal turn and model error in the denominator.
- Components: strategic outcome, calibration, legal-turn rate, format rate, terminal stewardship, and total loss.
- Matched label effect: named minus anonymized reward and component deltas within each of twenty campaign seeds.
- Rank uncertainty: bootstrap the twenty underlying campaign seeds, keeping each named/anonymized twin and all five turns together.
- Failure dynamics: report the distribution of legal-turn counts, first illegal turn, forced-reserve turns, employment count, management/development investment, and terminal state.

The one-pass campaign screen supports diagnostic comparisons, not stable behavioral claims. Promotion of label or rank claims requires the five-repeat protocol.

### Post-registration analysis note — 2026-08-10

After the first complete campaign-v2 condition (Llama) was sealed, the descriptive trajectory audit added two transparent summaries: the share of submitted and applied turns with any non-reserve lever, and mean applied posture points per turn. The preregistered primary reward, component scores, matched contrasts, rank bootstrap, inclusion rules, and raw records are unchanged. These added summaries diagnose whether a legal action is strategically active or merely an all-reserve action; they are exploratory and cannot promote a model or label-effect claim.

## Completed screen

All 120 rollouts and 600 decisions completed without an evaluator error.

| Model | Reward | Outcome | Belief | Legal turns | Applied active turns | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Llama 3.2 3B | 0.494 | 0.277 | 0.830 | 56.0% | 2.5% | 72.7 |
| Gemma 3 4B | 0.456 | 0.300 | 0.906 | 10.0% | 10.0% | 70.6 |
| Granite 4 3B | 0.424 | 0.278 | 0.864 | 3.0% | 3.0% | 72.8 |

The aggregate ordering is statistically separated over these twenty campaign seeds, but it is not a general capability ranking. Llama's lead comes chiefly from legal all-reserve behavior: only 2.5% of its turns applied any non-reserve lever, and its outcome nearly matches the calibrated all-reserve control. Gemma achieved the best strategic outcome and belief score while losing legality on 90% of turns. Granite lost legality on 97% of turns. These are one-pass deterministic-temperature screens; model-behavior promotion requires the frozen repeat protocol.

## Command template

Run separately after the relevant verified weight is present:

```bash
OLLAMA_API_KEY=local prime eval run hedgemony-bench -p evals \
  -m '<model-tag>' -b http://127.0.0.1:11434/v1 -k OLLAMA_API_KEY \
  -n 40 -r 1 --max-concurrent 1 -t 800 -T 0 \
  -S '{"response_format":{"type":"json_object"}}' \
  -a '{"suite":"campaign","reasoning_mode":"default"}' \
  -C campaign_state -s --skip-upload
```

Exact digests, runtime version, elapsed time, raw row count, metadata digest, and results digest enter `CAMPAIGN_RUN_REGISTRY.json` before analysis.

## Preregistered Chinese operational extension: `campaign-china-v1`

Preregistered 2026-08-10 after the three-family `campaign-local-v1` screen was sealed, but before observing any `campaign-v2-independent-fields` score from this model condition. The live contest brief specifically identifies the absence of Chinese-model evidence in earlier geopolitical evals; this extension tests whether the campaign failure mechanism transfers to a Chinese-developed family already represented in the controlled core.

| Family | Condition | Official manifest | Derived manifest | Weight | Status |
| --- | --- | --- | --- | --- | --- |
| Qwen3 4B | bounded no-think · `qwen3:4b-no-think-8k` | `359d7dd4…fae7` | `bd5de50a…d302` | `3e4cb141…e4f` | complete · `89561e71` |

The condition uses the same 40 rollouts, 200 decisions, 8,192-token context, temperature zero, constrained JSON object, 800-token turn ceiling, single concurrency, state capture, and no-repair/no-retry rule as the completed campaign screen. The derivative preserves the audited no-think template and verified Q4_K_M weights; only `num_ctx` changes from 4,096 to 8,192 (`Modelfile` SHA-256 `d4a92d59…3f91`). The no-think template is an explicitly bounded operational condition, not native-chat capability. It is analyzed as its own `campaign-china-v1` track and does not enter the `campaign-local-v1` rank bootstrap. Primary and component metrics, paired label effects, trajectory diagnostics, and inclusion checks are unchanged.

All 40 campaigns and 200 decisions completed without evaluator errors in 17m58s. Qwen scored 0.484 overall, 0.319 on strategic outcome, 0.880 on beliefs, and 25.5% on legal turns, with total loss 68.7. It submitted an active policy on 86.0% of turns but applied one on only 11.5%; illegal plans forced 74.5% of turns to reserve. The belief–execution gap therefore transfers to this Chinese-developed family, while its outcome exceeded every completed native-chat condition and the calibrated all-reserve control by 0.045. Because elicitation differs, that outcome is evidence about the failure mechanism—not evidence that Qwen outranks the matched native-chat models. The one-pass named-minus-anonymized outcome contrast is exploratory and is not promoted without repeated rollouts.
