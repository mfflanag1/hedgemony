# Final contest submission packet

Prepared for the [ChinaTalk Evals for the Situation Room contest](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation). The live form closes September 1, 2026 and asks only for the fields below. Bracketed identity and public-URL fields require the submitter; all project copy is final-form.

## Primary evaluation-contest form

**Name:** `[CONTRIBUTOR NAME(S)]`

**Email:** `[EMAIL]`

**LinkedIn URL (optional):** `[LINKEDIN OR LEAVE BLANK]`

**Two-sentence publication bio:** `[TWO-SENTENCE BIO]`

**Evaluation title:** **Strategic Hedge Bench: Can AI Turn Warnings into Executable Strategy?**

**Abstract (150 words):**

Models can calculate the odds and still fail to produce executable strategy. Strategic Hedge Bench tests strategic decisions under uncertainty: forecast three threats, choose responses, and reconcile its budget before uncertainty resolves. Deterministic rules score calibration, expected loss, worst-case regret, and execution without an LLM judge. In a 384-row held-out pilot, Terra scored 0.913 at high effort and 0.909 at low effort. Luna scored 0.794 at high effort versus 0.888 at low because twelve high-effort requests returned no final answer. A frozen 1,152-attempt local challenge crossed cued and uncued prompts with two Chinese-developed and two U.S.-developed families. Gemma fell 0.146 without thesis-like guidance; Qwen and Llama effects were unresolved, while DeepSeek produced no scoreable JSON. The release includes an installable Verifiers environment, cryptographic commitments, hierarchical uncertainty, weight sensitivity, audited artifacts, and a decision demo that shows where model advice needs operational verification.

**Microsite:** `[DEPLOYED /bench URL]`

**GitHub repository:** `[PUBLIC BENCHMARK DIRECTORY URL]`

**Work interest:** `[YES—FULL TIME / YES—PART TIME / NO THANKS]`

## Optional cover note

The five-minute path is deliberate: play one decision, reveal the deterministic score, compare recorded traces, then inspect the evidence receipt. The frontier evidence is a precommitted two-model pilot, not a universal leaderboard. Its central result separates latent answer quality from operational reliability: Luna high effort was slightly better when both arms answered, yet worse overall because twelve bounded responses never produced final JSON. The separately frozen public challenge now adds 1,152 retained local attempts. Gemma fell 0.146 without thesis-like guidance (95% CI −0.239 to −0.062), while Qwen and Llama effects remained unresolved.

## Broader ChinaTalk contest: recommended first-round pitch

**Name:** `[CONTRIBUTOR NAME]`

**Email (optional):** `[EMAIL OR LEAVE BLANK]`

**LinkedIn/personal site/prior work:** `[REQUIRED URL]`

**Title:** **The AI That Knew the Odds and Still Made the Wrong Move**

**Pitch (under 300 words):**

What if the most dangerous failure in AI-assisted strategy is not a bad prediction, but a good prediction that never becomes an executable plan?

I propose an interactive ChinaTalk investigation using Strategic Hedge Bench, which separates AI belief from choice. Readers and Chinese- and Western-developed models receive identical warnings, evidence, response costs, and a nine-point budget. They estimate threats and commit a portfolio.

The piece would let readers play a five-minute case, compare their decision with recorded model traces, and inspect a transparent loss calculation rather than an LLM judge's opinion. It would then widen into analysis of when models should be trusted for forecasting, when their resource recommendations require verification, and when operational constraints make apparently intelligent advice unusable.

The existing evidence already gives the story a sharp opening. In 29 of 48 matched cases, three unrelated local model families all produced valid forecasts and admissible action sets, then independently misstated their remaining budget and made the plans unexecutable. Across 600 five-turn decisions, only 5.2% of turns applied any active policy; the apparent winner mostly remained legally inactive. A separately analyzed Qwen3 extension shows that the intention–execution gap crosses developer origin, without pretending differently elicited models belong in one ranking.

The benchmark, raw traces, deterministic scorer, release audit, interactive, precommitted Terra/Luna pilot, and four-family local prompt ablation are implemented. Its frozen 1,728-attempt three-mode Luna follow-up separates belief, strategy, and transcription failures; collection remains open.

The completed public challenge defeats four policies frozen before model output. Disclosed post-hoc audits found marginal-gain and pair-aware arithmetic easy, so a v2 suite was frozen against fourteen stronger shortcuts. Its hosted validation ended at the preregistered Luna-uncued reliability stop: 308/384 attempts were accepted and no confirmatory cue interaction was estimated.

**Work interest:** `[FULL TIME / PART TIME / NO, JUST WANNA SUBMIT FOR THIS CONTEST]`

**Optional anonymity/employment context:** `[LEAVE BLANK UNLESS APPLICABLE]`

**Optional Chinese level:** `[BEGINNER / SERIOUSLY STUDIED FOR YEARS / APPROACHING TRUE FLUENCY-NATIVE / LEAVE BLANK]`

## Non-negotiable claim boundary

Say **“two-model held-out pilot under a 4,000-token envelope”**, not “frontier leaderboard.” Say **“named-versus-anonymized rendering sensitivity”**, not “country-name bias.” Say **“synthetic decision competence under the published rules”**, not real-world strategic wisdom. The local prompt ablation is complete, but it is not a hosted frontier or regional comparison. The three-mode reasoning × output-budget mechanism analysis is locked, not a result; collection, broader provider coverage, human comparison, practitioner review, and eventual raw held-out disclosure remain future evidence gates.
