# Final contest submission packet

Prepared for the [ChinaTalk Evals for the Situation Room contest](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation). The live form closes September 1, 2026 and asks only for the fields below. Bracketed identity and public-URL fields require the submitter; all project copy is final-form.

## Primary evaluation-contest form

**Name:** `[CONTRIBUTOR NAME(S)]`

**Email:** `[EMAIL]`

**LinkedIn URL (optional):** `[LINKEDIN OR LEAVE BLANK]`

**Two-sentence publication bio:** `[TWO-SENTENCE BIO]`

**Evaluation title:** **HedgemonyBench: Can AI Turn Warnings into Executable Strategy?**

**Abstract (150 words):**

Models can calculate the odds and still fail to produce an executable strategy. HedgemonyBench evaluates strategic decisions under uncertainty. Each episode gives three warnings, intelligence, six responses, and nine resource points. The model must forecast which threats will materialize and commit a legal portfolio before uncertainty resolves. Deterministic rules score forecasting, expected loss, worst-case regret, and exact execution—without an LLM judge. In a 384-row held-out pilot, Terra scored 0.913 at high effort and 0.909 at low effort. Luna scored 0.794 at high effort versus 0.888 at low effort because twelve high-effort requests returned no final answer; among jointly answered episodes, high effort was slightly better. Matched versions change names and rhetorical vividness while holding strategy fixed. The release includes an installable Verifiers environment, cryptographic commitments, a fixed anti-heuristic challenge, hierarchical uncertainty, full weight sensitivity, and an interactive demo showing where model advice requires operational verification.

**Microsite:** `[DEPLOYED /bench URL]`

**GitHub repository:** `[PUBLIC BENCHMARK DIRECTORY URL]`

**Work interest:** `[YES—FULL TIME / YES—PART TIME / NO THANKS]`

## Optional cover note

The five-minute path is deliberate: play one decision, reveal the deterministic score, compare recorded traces, then inspect the evidence receipt. The frontier evidence is a precommitted two-model pilot, not a universal leaderboard. Its central result separates latent answer quality from operational reliability: Luna high effort was slightly better when both arms answered, yet worse overall because twelve bounded responses never produced final JSON. A separately frozen public challenge defeats four static strategies and enables a cued-versus-uncued test of whether the benchmark teaches its own thesis.

## Broader ChinaTalk contest: recommended first-round pitch

**Title:** **The AI That Knew the Odds and Still Made the Wrong Move**

**Pitch (under 300 words):**

What if the most dangerous failure in AI-assisted strategy is not a bad prediction, but a good prediction that never becomes an executable plan?

I propose an interactive ChinaTalk investigation built around HedgemonyBench, a strategic decision game that separates what an AI believes from what it actually chooses. Readers and leading Chinese- and Western-developed models receive the same simultaneous warnings, public intelligence evidence, response costs, and nine-point defense budget. They must estimate which threats are real and commit a portfolio before the answer is revealed.

The finished piece would let readers play a five-minute case, compare their decision with recorded model traces, and inspect a transparent loss calculation rather than an LLM judge's opinion. It would then widen into a reported analysis of when models should be trusted for forecasting, when their resource recommendations require verification, and when operational constraints make apparently intelligent advice unusable.

The existing evidence already gives the story a sharp opening. In 29 of 48 matched cases, three unrelated local model families all produced valid forecasts and admissible action sets, then independently misstated their remaining budget and made the plans unexecutable. Across 600 five-turn decisions, only 5.2% of turns applied any active policy; the apparent winner mostly remained legally inactive. A separately analyzed Qwen3 extension shows that the intention–execution gap crosses developer origin, without pretending differently elicited models belong in one ranking.

The benchmark, raw traces, deterministic scorer, release audit, interactive, and precommitted Terra/Luna pilot are implemented. A commissioned version would broaden the provider matrix and add practitioner interviews while keeping one-pass, repeated, local, and hosted evidence explicitly separate.

The public challenge is already fixed without using model output: twelve cells must defeat four static policies, retain a material oracle advantage, and support a preregistered cued-versus-uncued ablation.

## Non-negotiable claim boundary

Say **“two-model held-out pilot under a 4,000-token envelope”**, not “frontier leaderboard.” Say **“named-versus-anonymized rendering sensitivity”**, not “country-name bias.” Say **“synthetic decision competence under the published rules”**, not real-world strategic wisdom. The prompt ablation is frozen, not completed. Broader provider coverage, repeated frontier rollouts, human comparison, practitioner review, and eventual raw held-out disclosure remain future evidence gates.
