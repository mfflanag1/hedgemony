# Protocol history and exclusion log

Strategic Hedge Bench treats prompt defects as protocol changes, not as harmless implementation details. Raw outputs remain available for audit, but only runs whose exact protocol is marked current in the run registry may enter current analysis.

| Version | Status | Change or defect | Treatment |
| --- | --- | --- | --- |
| `pilot-v0-disclosed-condition` | excluded | Served questions named the experimental rendering condition. | Runs `c48a89fc` and `6acf0adf` are retained only as an engineering audit trail. |
| `core-v1-blind` | excluded | Removed condition disclosure, but article-bearing aliases produced phrases such as “a the” in some anonymized prompts. This confounded geopolitical-label effects with prose fluency. | Complete runs `2f7e3382`, `9b5d68a0`, and `a653f724`, plus interrupted repeat runs `5ba16631` and `331c1148`, are quarantined and never pooled with current evidence. |
| `core-v2-blind-fluent` | current | Uses phrase-aware neutral aliases, retains condition blinding, and adds a regression test over every anonymized served prompt. | Only v2 runs may enter the current controlled-core tables. |
| `campaign-v1` | excluded before evaluation | The scorer and contract independently preserved valid forecast and format credit when an action was illegal, but the served system prompt incorrectly said all three credits would be zero. | The only earlier one-row artifact remains a legacy smoke. No campaign-v1 model result is eligible for analysis. |
| `campaign-v2-independent-fields` | current | Corrects the served scoring disclosure: format, forecast quality, and action legality are independent; an illegal action is replaced only for campaign state progression. Mechanics, seeds, outcomes, and metric implementation are unchanged. | All publishable campaign runs must use v2 metadata and the current manifest root. |

The current core and campaign prompt/answer root is recorded in [PROTOCOL_MANIFEST.json](PROTOCOL_MANIFEST.json). Every included raw run must repeat its current protocol identifier in all row metadata; the registries and their tests enforce that binding.

## External-validation packet history

No human or practitioner response had been collected when these packet-only
changes were made.

| Version | Status | Change | Treatment |
| --- | --- | --- | --- |
| `hedgemony-human-v1` | superseded before collection | Accepted free-form expertise, arbitrary cohort labels, and lacked an explicit 3+2 completion gate. | Do not recruit or publish v1 packets. |
| `hedgemony-human-v3` | superseded before collection | Added governance-bound consent but retained a 3+2 floor too small for confirmatory human claims. | Use only as historical synthetic-rehearsal provenance. |
| `hedgemony-human-v4` | current, uncollected | Adds four coordinator-controlled assignment blocks, a 24-generalist/12-domain-expert confirmatory floor, exact block-balance enforcement, and a separately labeled non-confirmatory 3+2 pilot gate. | Use for all human recruitment after the governance gate closes. |
| `hedgemony-expert-review-v1` | superseded before collection | Did not require completed cross-cutting answers or a machine-bound major-issue disposition. | Do not send v1 packets. |
| `hedgemony-expert-review-v3` | superseded before collection | Added governance-bound consent but allowed one reviewer to close the practitioner gate. | Use only as historical synthetic-rehearsal provenance. |
| `hedgemony-expert-review-v4` | current, uncollected | Requires two unique, conflict-free, complementary practitioners, separately blinded packets, governance-bound consent, complete deidentified substance, summary-bound dispositions, and a machine-closed panel gate. Fatal issues require a new blinded review. | Use for all practitioner recruitment after the governance gate closes. |

## Why v1 scores are not “adjusted”

The defect changed text seen by the model, so no statistical correction can reconstruct the counterfactual response to fluent prose. Rescoring the old completions would preserve the confound. The only valid remedy is regeneration under a new frozen protocol.

## Future changes

Any modification to served system text, scenario prose, response schema, decision-relevant parameters, scoring rules, or condition blinding requires a new protocol identifier and manifest root. Pure analysis changes may increment the analysis schema without changing the task protocol, provided raw scores are recomputed transparently.
