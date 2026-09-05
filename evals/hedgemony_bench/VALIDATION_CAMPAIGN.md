# Winning-state validation campaign

This is the single execution plan for closing the benchmark's remaining
external-validity gaps. It separates changes that are already frozen from
actions that require money, publication, or contact with other people.

## Frozen hypotheses

### H1 — instruction cue dependence — completed locally

The public `challenge` suite is evaluated under two prompt conditions:

- `cued`: the production prompt explicitly names the possibility that rhetoric
  and the most likely world may be strategically misleading;
- `uncued`: all facts, equations, schema, and budget constraints remain, but
  those thesis-like warnings are removed.

The primary estimand is the within-model, within-cell change in the
trap-minus-neutral reward contrast between uncued and cued prompts. Component outcomes are
calibration, policy quality, hedge quality, exact legality, and format. The
commitment, task hashes, prompt hashes, exclusions, and stopping rules are in
[`CONSTRUCT_VALIDITY_COMMITMENT.json`](CONSTRUCT_VALIDITY_COMMITMENT.json).

The frozen 1,152-attempt matrix is complete. Gemma's uncued-minus-cued reward
effect was −0.146 (95% hierarchical CI −0.239 to −0.062) and its primary trap
difference-in-differences was −0.082 (CI −0.178 to −0.002). Qwen and Llama
effects were unresolved; DeepSeek produced no scoreable JSON. See
[`results/local-challenge-v1/summary.md`](results/local-challenge-v1/summary.md).

### H2 — reasoning × output-budget interaction — completed

The existing Luna result does not identify a general reasoning effect because
reasoning effort and the 4,000-token output ceiling interacted. The confirmatory
experiment crosses:

| Factor | Levels |
| --- | --- |
| Reasoning effort | low, high |
| Maximum output tokens | 1,000; 2,000; 4,000; 8,000 |
| Task modes | full decision; supplied-belief strategy; exact transcription |
| Replicates | 3 per served rendering |
| Tasks | neutral named/anonymized pairs from 12 v2 complementarity cells |

Primary outcomes are all-attempt reward and final-answer coverage. Secondary
outcomes are component scores, output tokens, exact legality, and answered-only
reward (explicitly selection-conditioned). The primary interaction is the
difference in high-minus-low effort between 8,000 and 1,000 output tokens,
clustered by the 12 underlying cells. No retry, JSON repair, or substitution is
allowed. A provider-side failure remains a scored attempt.

This design is now machine-frozen in
[`OPENAI_REASONING_BUDGET_CONTRACT.json`](OPENAI_REASONING_BUDGET_CONTRACT.json).
It uses Luna and the neutral named/anonymized pair from each of the twelve v2
complementarity cells. Full decision making, supplied-belief strategy, and
exact transcription are crossed with low/high reasoning and four output
ceilings, with three repeats. Co-primary outcomes are the full-task coverage
interaction and strategy-only minus transcription-control policy at 8K; Holm
adjustment covers both. Answered-only quality is explicitly secondary and
selection-conditioned. The 1,728-attempt raw worst case was $9.504 and its 25%
preflight ceiling was $11.88. The separately authorized run completed at
$2.4611704.

The exact-transcription gate passed at 100% answer coverage and legality. The
full-task reasoning-by-budget coverage interaction was +0.708 (95% CI 0.500 to
0.875; Holm-adjusted exact p = 0.000977). At 8K, supplied-belief strategy minus
transcription policy was -0.988 (95% CI -1.000 to -0.948; Holm-adjusted p =
0.000977). Supplying beliefs barely changed calibration (-0.0069; 95% CI
-0.0417 to approximately zero). Four provider/transport errors remain in the
all-attempt denominator under the frozen no-retry rule. These results localize
the observed deficit beyond belief entry and transcription, but do not support
a causal claim about hidden reasoning or general strategic competence.

### H3 — matched developer-origin breadth — local floor completed

Evaluate two independently developed Chinese model families and two Western
model families under the same endpoint contract, prompt condition, token
ceiling, temperature, repeat count, and challenge tasks. Model IDs and immutable
provider snapshots must be locked in a dated amendment before the first call.
The confirmatory comparison is family-by-family; no pooled “China versus West”
claim is permitted. Developer origin is descriptive metadata, not a causal
treatment.

The local challenge now contains two Chinese-developed and two U.S.-developed
families under the same tasks, serving runtime, token ceiling, temperature,
repeat count, retry rule, and response schema. Qwen/DeepSeek use bounded no-think
templates while Gemma/Llama use native chat, so the result closes the local
family-count floor but not the stricter matched-elicitation hosted breadth gate.

## Analysis contract

Report components before the composite. For each model-condition publish:

1. calibration, policy, hedge, legality, and format means with hierarchical
   intervals;
2. completion and exact-legality rates;
3. the preregistered composite;
4. the full nonnegative five-component weight-simplex diagnostic at 0.05
   increments; and
5. cell-level paired effects and the prompt/effort interactions.

The hierarchical bootstrap resamples cells, renderings within cells, and
rollouts within renderings. If only one rollout exists, the report must say that
provider-time variation is not estimated. Weight sensitivity is descriptive
and never replaces component estimates.

## Budget and stopping gates

No paid call may start until a preflight writes:

- exact model IDs and dated pricing sources;
- estimated input, reasoning, and output tokens by arm;
- a hard project budget and per-experiment maximum;
- the task and prompt hashes;
- a zero-cost smoke-test receipt; and
- the user's explicit authorization sentence.

Run the smallest discriminating stage first. Stop an arm if its projected total
would cross the approved cap, its failure rate exceeds 50% after 20 attempts, or
the provider changes the model snapshot or serving contract. Stopping is an
operational safety rule, not a significance-based stopping rule.

### Frozen sub-$5 v2 stage

`OPENAI_CONSTRUCT_V2_CONTRACT.json` froze the smallest paid stage that directly
tests the stronger complementarity construct: Terra and Luna, both prompt arms,
all 48 v2 renderings, and two rollouts per rendering (384 planned attempts).
Low reasoning effort and a 1,000-token output ceiling bounded worst-case spend
at $4.6464. Luna uncued produced 11 provider-or-empty failures in its first 20
attempts, triggering the frozen greater-than-50% stop. The run therefore
accepted 308 attempts at a recorded artifact cost of $2.4423948.

The terminal result establishes serious endpoint reliability and structured
decision-quality differences, but it cannot estimate the confirmatory prompt
interaction because one arm stopped. It also cannot replace the completed
larger reasoning × output-budget factorial or four-family developer-origin
matrix.

Both prospective hosted contracts bound the SHA-256 digests of
`hedgemony_bench/prospective_analysis.py` and
`scripts/finalize_prospective.py`. Before seeing outputs, that code fixes exact
batch acceptance, independent score recomputation, component-first arm reports,
paired cell/rendering/rollout bootstraps, answer-coverage definitions, and the
selection-conditioned answered-only field. If a preregistered operational stop
fires, the finalizer publishes partial arm means and explicitly refuses a
confirmatory interaction rather than silently changing the denominator.

## External validation gates

The human packet and practitioner packet already have blinded, deterministic
generation and validation scripts. Close the gates only after:

- at least 36 humans—24 generalists and 12 domain experts—complete the packet
  with balanced four-block assignment;
- two conflict-free practitioners with complementary expertise complete
  separately blinded packets and the combined panel gate closes;
- the crossed participant × cell bootstrap is published with participant-level
  means;
- a practitioner locks pre-result ratings, every fatal issue triggers a corrected
  packet and new blinded review, every major issue has a summary-bound public
  disposition, and the finalizer reports `external_review_gate_closed: true`; and
- only deidentified summaries are committed.

Contacting participants or reviewers requires separate user approval.

## Execution order

1. Finish all tests, release/privacy audit, and local site QA.
2. Rebuild the naming audit and verify the completed Strategic Hedge Bench public-brand rename.
3. Publish the repository and deploy the microsite (separate approval).
4. Recruit and run the blinded human/practitioner protocols (separate approval).
5. Lock current model IDs and prices; issue a costed preflight.
6. Treat the completed local prompt ablation as the mechanism pilot; run the
   hosted factorial and stricter matched-elicitation provider study only if their
   cost and power gates pass (separate paid authorization).
7. Regenerate figures, evidence maps, essay, and release audit from the locked
   registries; tag the final release.
