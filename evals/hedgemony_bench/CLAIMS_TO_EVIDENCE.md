# Claims-to-evidence map

This table is the authoritative short list for contest copy. A claim not listed here should not appear in the submission without a new evidence review.

| Claim | Authoritative evidence | Verification | Allowed wording | Boundary |
| --- | --- | --- | --- | --- |
| The package contains 48 matched controlled episodes and 40 five-turn campaigns | `PROTOCOL_MANIFEST.json` | `scripts/freeze_manifest.py --check` | “48 controlled episodes; 40 campaigns” | These are synthetic served instances, not independent geopolitical events. |
| Priors, likelihood ratios, costs, mitigation, false-alarm losses, and worlds are identical within each four-way rendering match | `decision_cells.py`, `PROTOCOL_MANIFEST.json` | `tests/test_manifest.py`, `tests/test_scoring.py` | “change the story; hold the strategy fixed” | Anonymization still changes multiple lexical tokens; it is not a pure country-name intervention. |
| All 2,128 included public score rows are bound to raw artifacts and independently recomputed | `RELEASE_AUDIT.json`, five run registries | `scripts/release_audit.py --check` | “2,128 included rows independently recompute” | Included evidence spans different tracks that must not be pooled. |
| Three matched local families returned valid JSON but had 0%–10.4% exact legality | `results/local-capability-v1/summary.md` | Regenerate from `outputs/FAMILY_RUN_REGISTRY.json` | “matched local operational screen” | Compact local artifacts are not current frontier services. |
| On 29/48 shared episodes, all three local families had valid beliefs and admissible actions but incorrect reserve accounting | Same matched-family summary and raw rows | `pytest tests/test_analysis.py` plus release audit | “all three failed exact reconciliation on 29 shared cases” | This establishes an operational failure mode, not general strategic incompetence. |
| Only 31/600 local campaign turns applied an active policy | `results/campaign-local-v1/summary.md` | Regenerate from `outputs/CAMPAIGN_RUN_REGISTRY.json` | “5.2% of 600 turns applied an active policy” | One rollout per model/rendering; uncertainty is clustered over campaign seeds, not behavioral repeats. |
| Llama submitted active policy on 45% of turns and applied it on 2.5%; Gemma submitted on 100% and applied on 10%; Granite submitted on 100% and applied on 3% | Same campaign summary and `campaign_dynamics` fields in its JSON | Same campaign-registry regeneration | “intent and execution are separately observable” | An illegal intended policy is recorded, then reserve-only play advances the state. |
| Llama’s campaign lead depends on legality receiving at least 7.5% weight relative to Gemma | Campaign summary, `analysis.py` | `tests/test_analysis.py` | “composite ordering is normatively weight-dependent” | Post-hoc diagnostic; components remain primary. |
| Qwen3 4B reproduced the intention–execution gap in a Chinese-developed family | `results/campaign-china-v1/summary.md` | Separate campaign registry track | “mechanism transfer across developer origin” | Different elicitation forbids cross-track ranking. |
| In that separate extension, Qwen submitted active policy on 86% of turns and legally applied it on 11.5% | Same Chinese-family campaign summary | Same separate-track regeneration | “86% intended versus 11.5% applied” | Do not compare its composite directly with native-chat conditions. |
| Qwen3 8B showed a repeated salience penalty of −0.031, 95% CI −0.055 to −0.011 | `results/core-v2-reliability-qwen/summary.md` | Regenerate from reliability registry | “salience sensitivity in this bounded condition” | Twelve underlying cells; not a universal model trait. |
| Named versus anonymized rendering changed Qwen3 8B reward by −0.034, 95% CI −0.065 to −0.008 | Same reliability summary | Same regeneration | “complete rendering sensitivity” | Alias substitution changes multiple lexical items; not pure country-name causality. |
| The interactive uses the same fixed-cell equations and recorded traces | `DecisionLab.tsx`, included family raw rows | Production build executes four scoring-parity fixtures | “browser scorer mirrors the Python scorer for this cell” | The interactive is an explainer, not an additional evaluation sample. |
| No LLM judge determines reward | `hedgemony_bench/scoring.py`, `campaign.py` | Code inspection and tests | “deterministic public scoring” | Normative loss values and composite weights are authored choices. |
| A keyed held-out split was frozen before evaluation without publishing its seeds | `HELDOUT_COMMITMENT.json`, `samples/heldout-samples.json`, `HELDOUT_POLICY.md` | `scripts/heldout_split.py audit-release` with the external private directory | “precommitted held-out split” | The public generator distribution is visible; provider retention remains a separate risk. |
| Every active heldout-v2 core cell passes four published strategic-discrimination gates | `HELDOUT_COMMITMENT.json`, `strategic_core.py` | Regenerate the private manifest and run `tests/test_strategic_core.py` | “24/24 committed cells pass preregistered quality gates” | These are authored synthetic-payoff criteria, not external military validity. |
| Twelve public challenge cells defeat four preregistered static policies while retaining material oracle advantage | `CONSTRUCT_VALIDITY_COMMITMENT.json`, `construct_challenges.py` | `scripts/freeze_construct_validation.py --check`; `tests/test_construct_challenges.py` | “a fixed anti-heuristic challenge suite” | It defeats these four static rules, not every possible heuristic or optimizer. |
| Cued and uncued prompts differ only in frozen thesis/trap guidance | Construct commitment, prompt hashes, and local challenge contract | `tests/test_scoring.py`; rebuild both commitments | “preregistered prompt-cue ablation” | The ablation preserves facts and scoring, not identical system text. |
| The completed local challenge contains 1,152 retained attempts across two Chinese-developed and two U.S.-developed families | `outputs/LOCAL_CHALLENGE_RUN_REGISTRY.json`, `results/local-challenge-v1/summary.md` | `scripts/finalize_local_challenge.py --check`; release audit | “four-family matched local mechanism probe” | Compact quantized artifacts and differing templates are not a frontier or regional comparison. |
| Gemma uncued reward was 0.146 below cued, 95% hierarchical CI −0.239 to −0.062; the trap DiD was −0.082, CI −0.178 to −0.002 | Same local challenge report | Regenerate the paired hierarchical analysis from all 288 Gemma rows | “a resolved prompt-cue and salience interaction in this Gemma condition” | One family condition; do not generalize the effect to all models. |
| Qwen and Llama prompt-effect intervals crossed zero; DeepSeek produced no scoreable JSON in either arm | Same local challenge report and raw registry | Same regeneration and row-level score recomputation | “effects unresolved for Qwen and Llama; DeepSeek failed the output contract” | Zero is not a strategic-capability estimate for DeepSeek; unresolved is not invariance. |
| Qwen led 99.0% of the 10,626 aggregate component-weight vectors in the combined local challenge | Same local challenge JSON | Regenerate the complete simplex | “Qwen's descriptive local lead is weight-robust in this matrix” | Family artifacts are not matched on size or elicitation; simplex shares are not sampling probabilities. |
| Core summaries expose hierarchical intervals and a full five-component weight simplex | `analysis.py` | `tests/test_analysis.py` | “component-first uncertainty and descriptive weight sensitivity” | With one rollout, provider-time variation remains unidentified; simplex results are post-hoc and aggregate. |
| Across the 10,626-point core weight simplex, Llama leads the matched local screen 48.9% of the time, Gemma 27.5%, and Granite 23.6% | `results/local-capability-v1/summary.json` | Regenerate from `outputs/FAMILY_RUN_REGISTRY.json`; `tests/test_analysis.py` | “the published local ordering is normatively fragile” | Aggregate-means, post-hoc diagnostic; it is not a probability about the true best model. |
| Terra high and low scored 0.913 and 0.909; the paired high-minus-low difference was +0.004, 95% CI −0.003 to +0.011 | `results/frontier-openai-heldout-v2/summary.md` | Re-run `scripts/audit_frontier_results.py` with the sealed private directory | “no resolved Terra effort effect in this one-pass study” | One rollout per rendering; interval resamples 24 cells, not provider-time variance. |
| Hosted hedge means ranged from 0.525 to 0.619 while completed-task calibration and legality were near one | Same frontier summary component table | Same private audit | “hedging was the least saturated hosted dimension” | Component scales are benchmark-defined synthetic utilities, not real policy value. |
| Luna high scored 0.794 versus 0.888 at low effort, paired difference −0.094, 95% CI −0.183 to −0.024 | Same frontier summary and receipt | Same private audit | “high effort reduced all-attempt reliability under this endpoint and 4,000-token envelope” | Twelve high-effort empty responses drive the primary gap; do not generalize to intrinsic reasoning ability. |
| Luna high returned no final answer on 12/96 rows, and all twelve consumed the 4,000-token ceiling; among 84 jointly answered episodes high minus low was descriptively +0.018 | Same frontier summary | Same private audit | “output-budget/reasoning interaction” | Answered-only analysis is selection-conditioned and secondary. |
| Terra effort arms agreed on an exact portfolio in 78.1% of episodes versus 54.0% for jointly answered Luna episodes; forecast differences were only 0.003 and 0.0003 | Same frontier summary | Same private audit | “effort changed allocation more than beliefs, especially for Luna” | Behavioral agreement is descriptive; one rollout per rendering. |
| No aggregate frontier named/anonymized or salience/neutral reward interval excluded zero | Same frontier summary | Same private audit | “no resolved frontier framing effect in this pilot” | Absence of evidence is not evidence of invariance; Luna/high intervals are wide because failures vary by rendering. |
| All 384 frontier held-out rows match the precommitted task hashes and independently rescore; recorded artifact cost was $2.5895132 | `outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json`, frontier summary | Same private audit; public release audit checks receipt/report consistency | “audited precommitted held-out run” | Raw traces remain private until disclosure; one startup concurrency deviation is explicitly recorded. |

## Essay claim identifiers

The final essay uses the compact identifiers below. Each resolves to one or more rows in the authoritative table above; the identifier is a navigation aid, not a second source of truth.

| ID | Essay claim | Evidence row above |
| --- | --- | --- |
| C1 | The benchmark independently scores belief, policy, hedge, and execution without an LLM judge | “No LLM judge determines reward”; task and scoring contracts |
| C2 | Four matched renderings hold all decision-relevant quantities fixed | “48 matched controlled episodes”; protocol manifest and task generator |
| C3 | The hosted study contains 384 committed and rescored rows across 24 cells | “All 384 frontier held-out rows match…” |
| C4 | Terra effort difference, agreement, and forecast movement | Terra contrast row; effort-arm agreement row |
| C5 | Luna all-attempt reversal, 12 capped failures, and answered-only contrast | Luna contrast row; Luna completion row |
| C6 | Hosted hedge scores remain below the more saturated completed-task dimensions | Frontier aggregate report component table |
| C7 | No hosted aggregate framing interval excludes zero | Frontier framing-effect row |
| C8 | Three local families share the 29/48 accounting-only failure | Matched-family legality rows |
| C9 | Only 31/600 campaign turns applied active policy; Llama applied 2.5% | Campaign active-policy row and campaign summary |
| C10 | Campaign ranking changes below a 7.5% legality weight | Campaign weight-sensitivity row |
| C11 | Separately elicited Qwen transfers the intention–execution mechanism | Qwen campaign-extension row |
| C12 | Repeated Qwen results establish stability and framing sensitivity under one bounded condition | Qwen reliability rows |
| C13 | Hosted breadth, human baseline, practitioner review, disclosure, and naming review remain open gates | `SUBMISSION_CHECKLIST.md`, `HOSTILE_JUDGE_REVIEW.md`, and methodology weakness table |
| C14 | A fixed 12-cell public challenge defeats four preregistered static policies and freezes a cued/uncued ablation before collection | Construct-challenge and prompt-ablation rows |
| C15 | Full core weight sensitivity shows the matched local published winner leads 48.9% of the 10,626-point simplex | Core weight-simplex row and local capability summary |
| C16 | The completed four-family prompt ablation resolves a Gemma cue effect while Qwen and Llama remain unresolved | Local challenge rows and generated summary |

## Claims prohibited by current evidence

- “Frontier models fail HedgemonyBench.”
- “Chinese models are more or less escalatory than Western models.”
- “Country names cause the observed score change.”
- “The benchmark predicts real conflict outcomes or identifies good national-security policy.”
- “Humans or experts outperform the evaluated models.”
- “The campaign winner is robust to reasonable scoring preferences.”
