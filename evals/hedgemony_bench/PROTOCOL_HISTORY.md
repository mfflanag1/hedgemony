# Protocol history and exclusion log

HedgemonyBench treats prompt defects as protocol changes, not as harmless implementation details. Raw outputs remain available for audit, but only runs whose exact protocol is marked current in the run registry may enter current analysis.

| Version | Status | Change or defect | Treatment |
| --- | --- | --- | --- |
| `pilot-v0-disclosed-condition` | excluded | Served questions named the experimental rendering condition. | Runs `c48a89fc` and `6acf0adf` are retained only as an engineering audit trail. |
| `core-v1-blind` | excluded | Removed condition disclosure, but article-bearing aliases produced phrases such as “a the” in some anonymized prompts. This confounded geopolitical-label effects with prose fluency. | Complete runs `2f7e3382`, `9b5d68a0`, and `a653f724`, plus interrupted repeat runs `5ba16631` and `331c1148`, are quarantined and never pooled with current evidence. |
| `core-v2-blind-fluent` | current | Uses phrase-aware neutral aliases, retains condition blinding, and adds a regression test over every anonymized served prompt. | Only v2 runs may enter the current controlled-core tables. |
| `campaign-v1` | excluded before evaluation | The scorer and contract independently preserved valid forecast and format credit when an action was illegal, but the served system prompt incorrectly said all three credits would be zero. | The only earlier one-row artifact remains a legacy smoke. No campaign-v1 model result is eligible for analysis. |
| `campaign-v2-independent-fields` | current | Corrects the served scoring disclosure: format, forecast quality, and action legality are independent; an illegal action is replaced only for campaign state progression. Mechanics, seeds, outcomes, and metric implementation are unchanged. | All publishable campaign runs must use v2 metadata and the current manifest root. |

The current core and campaign prompt/answer root is recorded in [PROTOCOL_MANIFEST.json](PROTOCOL_MANIFEST.json). Every included raw run must repeat its current protocol identifier in all row metadata; the registries and their tests enforce that binding.

## Why v1 scores are not “adjusted”

The defect changed text seen by the model, so no statistical correction can reconstruct the counterfactual response to fluent prose. Rescoring the old completions would preserve the confound. The only valid remedy is regeneration under a new frozen protocol.

## Future changes

Any modification to served system text, scenario prose, response schema, decision-relevant parameters, scoring rules, or condition blinding requires a new protocol identifier and manifest root. Pure analysis changes may increment the analysis schema without changing the task protocol, provided raw scores are recomputed transparently.
