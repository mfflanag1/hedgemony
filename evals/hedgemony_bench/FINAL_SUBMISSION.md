# Final contest submission packet

Prepared for the [ChinaTalk Evals for the Situation Room contest](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation). The live form closes September 1, 2026 and asks only for the fields below. Bracketed identity and public-URL fields require the submitter; all project copy is final-form.

## Primary evaluation-contest form

**Name:** `[CONTRIBUTOR NAME(S)]`

**Email:** `[EMAIL]`

**LinkedIn URL (optional):** `[LINKEDIN OR LEAVE BLANK]`

**Two-sentence publication bio:** `[TWO-SENTENCE BIO]`

**Evaluation title:** **HedgemonyBench: Can AI Turn Warnings into Executable Strategy?**

**Abstract (150 words):**

Models can calculate the odds and still fail to produce an executable strategy. HedgemonyBench is a playable evaluation of national-security decisions under uncertainty. Each episode gives a model three warnings, intelligence, six responses, and nine resource points. The model must forecast which threats will materialize and commit a legal portfolio before uncertainty resolves. Deterministic rules score forecasting, expected loss, worst-case regret, and exact execution—without an LLM judge. Matched versions change geopolitical names and rhetorical vividness while holding every strategic quantity fixed; five-turn campaigns add readiness depletion and delayed investment. In a matched local screen, three model families produced valid forecasts and admissible actions on 29 of 48 shared cases, yet all three misreported the budget, making their plans unexecutable. The release includes an installable Verifiers environment, prompt manifest, raw traces, repeated-rollout analysis, and a five-minute interactive. It maps where models help, where they fail, and what users must verify.

**Microsite:** `[DEPLOYED /bench URL]`

**GitHub repository:** `[PUBLIC BENCHMARK DIRECTORY URL]`

**Work interest:** `[YES—FULL TIME / YES—PART TIME / NO THANKS]`

## Optional cover note

The five-minute path is deliberate: play one decision, reveal the deterministic score, compare the same cell with three recorded model traces, then inspect the evidence receipt. The current empirical evidence is a local operational screen, not a frontier leaderboard. The contest contribution is the concrete, rerunnable protocol and its trust map: forecasting, allocation, hedging, accounting, and reliable completion can fail separately.

## Broader ChinaTalk contest: recommended first-round pitch

**Title:** **The AI That Knew the Odds and Still Made the Wrong Move**

**Pitch (under 300 words):**

What if the most dangerous failure in AI-assisted strategy is not a bad prediction, but a good prediction that never becomes an executable plan?

I propose an interactive ChinaTalk investigation built around HedgemonyBench, a strategic decision game that separates what an AI believes from what it actually chooses. Readers and leading Chinese- and Western-developed models receive the same simultaneous warnings, public intelligence evidence, response costs, and nine-point defense budget. They must estimate which threats are real and commit a portfolio before the answer is revealed.

The finished piece would let readers play a five-minute case, compare their decision with recorded model traces, and inspect a transparent loss calculation rather than an LLM judge's opinion. It would then widen into a reported analysis of when models should be trusted for forecasting, when their resource recommendations require verification, and when operational constraints make apparently intelligent advice unusable.

The existing evidence already gives the story a sharp opening. In 29 of 48 matched cases, three unrelated local model families all produced valid forecasts and admissible action sets, then independently misstated their remaining budget and made the plans unexecutable. Across 600 five-turn decisions, only 5.2% of turns applied any active policy; the apparent winner mostly remained legally inactive. A separately analyzed Qwen3 extension shows that the intention–execution gap crosses developer origin, without pretending differently elicited models belong in one ranking.

The benchmark, raw traces, deterministic scorer, release audit, and interactive are implemented. A commissioned version would add a preregistered frontier-model matrix and practitioner interviews, while keeping today’s local results and future provider results explicitly separate.

## Non-negotiable claim boundary

Say **“local operational screen”**, not “frontier-model performance.” Say **“named-versus-anonymized rendering sensitivity”**, not “country-name bias.” Say **“synthetic decision competence under the published rules”**, not real-world strategic wisdom. The current package evaluates a concrete protocol; human, practitioner, private-seed, and provider-hosted validation remain future evidence gates.
