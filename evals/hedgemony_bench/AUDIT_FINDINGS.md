# Skeptical research and release audit

Audit dates: 2026-08-20 through 2026-08-23. Scope: benchmark package, frozen evidence, generated analyses, scorer, `/bench` research surface, the paid OpenAI held-out run, and the no-cost local challenge matrix.

## 2026-08-23 local challenge addendum

The preregistered cued/uncued challenge completed 1,152 accepted attempts across
two Chinese-developed and two U.S.-developed local families. Every accepted
condition has 12 cells × four renderings × three repeats. The run registry binds
raw metadata and result hashes; the release audit independently recomputes every
score and regenerates the hierarchical analyses.

Collection exposed two operational failures without concealing them. An initial
matrix invocation produced 72 partial rows under unintended cross-condition
concurrency and was excluded before score inspection. A later DeepSeek run
stalled at 81 rows under hidden one-hour transport defaults and was excluded
before accepted DeepSeek collection. Both events are locked in
`LOCAL_CHALLENGE_V1_EXCLUSIONS.json`. The amended runner set a 600-second client
cap and zero transport/evaluator retries. Four accepted DeepSeek requests then
timed out and remain zero-scored; all other DeepSeek completions also failed the
exact JSON contract.

Gemma is the only family with a resolved reward cue effect (−0.146, 95% CI
−0.239 to −0.062) and resolved salience interaction (−0.082, CI −0.178 to
−0.002). Qwen and Llama intervals cross zero. This closes the frozen prompt-
ablation collection gate, but not hosted frontier breadth, human, practitioner,
or causal developer-origin validity.

## 2026-08-22 frontier addendum

The precommitted Terra/Luna matrix completed all 384 scored rows for a recorded
$2.5895132. Every condition contains the same 96 episode IDs; each saved prompt
and answer matches the private manifest receipt; and all component scores and
rewards independently recompute. Aggregate results and raw-artifact hashes are
published without disclosing prompts, answers, seeds, or traces.

The startup wrapper briefly allowed four cross-condition requests in flight.
Three completed rows were retained; one Luna/high request was canceled before a
row was saved and later collected once. The remaining collection was sequential.
This is a documented protocol deviation from `max_concurrent=1`, not silently
normalized away. It limits claims about perfect execution fidelity but does not
alter the matched saved dataset or score reconstruction.

## P0 / P1 findings

### Resolved: the response parser was looser than the published contract

The task requires exactly one JSON object, but the scorer previously extracted the first object from surrounding prose or fences. The parser now applies `json.loads` to the complete stripped response, with regression tests. The historical non-strict responses already failed parsing, so the correction changed no frozen score; the new challenge collection was scored only under the strict parser.

### Resolved: the release audit trusted stored scores

The v1 receipt hashed raw files but did not independently recalculate each stored component. The v2 audit now parses and recomputes all 2,128 included public rows, compares stored and recomputed values at `1e-12`, reconstructs campaign scores from saved state, and hashes the implementation, tests, configs, runner templates, and packaging metadata.

### Resolved: the campaign ranking hid a normative weight dependency

The published composite assigns 15% to exact legality. Holding the published outcome-to-belief ratio fixed, Llama's lead over Gemma disappears below a 7.5% legality weight; Granite crosses at 2.0%. Generated summaries and the public research page now disclose these thresholds. Components remain the primary scientific evidence; the composite is a declared utility function, not a natural constant.

### Resolved: named/anonymized language overclaimed causal specificity

The rendering pair substitutes a complete bundle of names and theater labels. It identifies sensitivity to the named-versus-aliased rendering, not a pure country-name effect. Research and submission language now uses that bounded interpretation. A minimal-pair or factorial lexical design is required for a pure label claim.

### Superseded after post-hoc audit: v1 could reward budget-aware arithmetic

The fixed 12-cell v1 challenge was selected before model or human collection.
Every cell defeats its four preregistered static policies, and the completed
ablation remains a valid test of its frozen cue contrast. A later adversarial
audit found that marginal-gain selection averaged 0.981 policy score and reached
the oracle in 11/12 cells. The earlier broad “anti-heuristic” interpretation was
therefore too strong.

Before any new collection, a separately versioned v2 suite was frozen with
disclosed cross-category complementarities. Its first twelve passing seeds hold
fourteen static, greedy, additive-knapsack, and interaction-ranking shortcuts
below 0.75 in every cell (observed maximum 0.7474). A pair-aware rule that
evaluates both disclosed interactions and then fills the budget invalidated an
earlier v2 draft before the final seed freeze. This resolves the design
weakness prospectively. The frozen hosted v2 run later ended at its
preregistered 308/384 operational stop, so partial model-arm means are public
but the confirmatory cue interaction is not estimable. Human collection remains
open.

### Resolved: core rank robustness was underreported

Every generated core summary now reports component-first hierarchical intervals
and enumerates all 10,626 nonnegative component-weight vectors on a 5% grid. In
the matched local screen, the published winner leads only 48.9% of the simplex.
This is explicitly labeled normative aggregate-means sensitivity, not sampling
probability.

### Resolved: privacy verification existed only as an informal scan

`PRIVACY_AUDIT.json` now deterministically scans publication-candidate benchmark
and `/bench` files for credentials, personal paths, email addresses, private-key
blocks, and oversized artifacts. Human/expert packet blinding remains covered by
dedicated tests. The release audit refuses a stale or failing privacy report.

### Protocol-bound: campaign uncertainty is incomplete

Each of 20 underlying campaigns has two renderings and one seeded outcome trajectory, with one rollout per model/rendering. The clustered bootstrap estimates variation across campaign seeds; it does not estimate behavioral repeatability or outcome-seed sensitivity. The final contest study should repeat model rollouts and outcome seeds within campaign.

### Resolved for future comparisons: a contamination-resistant split is frozen

The deterministic cells, generator, and scorer are intentionally public for reproducibility. They are suitable for research and engineering comparisons, but not a durable capability leaderboard once widely circulated. A final leaderboard needs held-out private seeds or a public-generator/private-manifest split.

Heldout-v2 now supplies that split: a new keyed namespace, external private
manifest, public commitment, leakage audit, and 24/24 quality-gated core cells.
The public-suite results remain engineering evidence; no held-out model result
exists yet. Heldout-v1 is preserved as superseded-before-evaluation after its
strategic-discrimination audit failed eight cells.

## P2 findings

- No human or domain-expert baseline has been collected. Tooling exists, but the site correctly marks both gates open.
- The new matched-origin floor contains two Chinese-developed and two U.S.-developed local families, but these compact quantized artifacts are not a six-family frontier-provider matrix. They support mechanism discovery, not frontier or regional ranking.
- The Terra/Luna high/low pilot is complete and audited. Its one-pass design supports bounded condition comparisons, not a stable universal model ranking.
- Two native local serving failures are preserved as engineering evidence only; they are not capability results.
- The campaign outcome component clips loss at 100. Raw total loss remains available, but saturated cases should be reported when interpreting tails.
- Direct dependencies are now declared with major-version bounds (`datasets>=4.4,<5`, `verifiers>=0.1.10,<0.2`) to reduce environment drift.
- No real-world policy effectiveness, military plausibility, or institutional validity claim is supported until external domain review is complete.

## Verification gates

- Strict response contract and scoring tests.
- Frozen manifest byte-for-byte check.
- Independent release receipt over raw evidence, regenerated summaries, and implementation.
- Editable install plus environment entry-point smoke test.
- Frontend typecheck/build and desktop/mobile interaction inspection.
- Scoped secret, private-path, and oversized-artifact scan before checkpoint.
