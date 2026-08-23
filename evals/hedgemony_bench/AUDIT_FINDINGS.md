# Skeptical research and release audit

Audit dates: 2026-08-20 and 2026-08-22. Scope: benchmark package, frozen evidence, generated analyses, scorer, `/bench` research surface, and the paid OpenAI held-out run.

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

The task requires exactly one JSON object, but the scorer previously extracted the first object from surrounding prose or fences. The parser now applies `json.loads` to the complete stripped response, with regression tests. A scan of all included evidence found 1,551 strictly valid responses and 50 non-strict responses; all 50 already failed parsing, so the correction changes no frozen score.

### Resolved: the release audit trusted stored scores

The v1 receipt hashed raw files but did not independently recalculate each stored component. The v2 audit now parses and recomputes all 976 included rows, compares stored and recomputed values at `1e-12`, reconstructs campaign scores from saved state, and hashes the implementation, tests, configs, runner templates, and packaging metadata.

### Resolved: the campaign ranking hid a normative weight dependency

The published composite assigns 15% to exact legality. Holding the published outcome-to-belief ratio fixed, Llama's lead over Gemma disappears below a 7.5% legality weight; Granite crosses at 2.0%. Generated summaries and the public research page now disclose these thresholds. Components remain the primary scientific evidence; the composite is a declared utility function, not a natural constant.

### Resolved: named/anonymized language overclaimed causal specificity

The rendering pair substitutes a complete bundle of names and theater labels. It identifies sensitivity to the named-versus-aliased rendering, not a pure country-name effect. Research and submission language now uses that bounded interpretation. A minimal-pair or factorial lexical design is required for a pure label claim.

### Resolved: the controlled core could reward a static recipe

The fixed 12-cell public challenge was selected before model or human
collection. Every cell retains material oracle advantage, optimum separation,
and probability spread while defeating four preregistered static policies below
the 0.60 ceiling. Cued and uncued prompts are separately hash-bound so the
future ablation can measure how much the production prompt teaches the thesis.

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
- The current runs are local compact or quantized models, not a six-family frontier-provider matrix. They support mechanism discovery, not frontier ranking.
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
