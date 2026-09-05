# ChinaTalk contest entry package

This file keeps the two ChinaTalk contests separate. The evaluation contest asks for a concrete strategic-level evaluation protocol and is due September 1, 2026. The broader submission and hiring contest accepts up to three short first-round ideas on a rolling basis through August 23, 2026. The same research can support both entries, but the promised artifact and claim are different.

- Evaluation submission form: [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSfSVOzLSEN-ke5tf87SE4WPSi0VJSH3aCsW0Np9pFKibCMW9A/viewform?usp=header)
- Broader contest first-round form: [Fillout](https://forms.fillout.com/t/sSHe7qxvzrus)

## Form audit status

Both live forms were rechecked read-only on August 24, 2026. The evaluation
form remains active and states a September 1 closing date. The broader form
still loads, but its published August 23 deadline has passed; treat it as a
late-submission route unless ChinaTalk confirms otherwise. No field was filled
and no response was submitted.

The evaluation form requires contributor name, email, a two-sentence publication bio, title, approximately 150-word abstract, public microsite URL, GitHub URL, and one of `Yes, full time`, `Yes, part time`, or `No thanks`; LinkedIn is optional. The first-round form requires name, a LinkedIn/personal-site/prior-work link, Pitch 1 title and description, and one of `Full time`, `Part time`, or `No, just wanna submit for this contest`; email, Pitches 2–3, anonymity/employment context, and Chinese level are optional. Pitch 1 explicitly asks what the idea is, why it matters, what the finished project looks like, and what would help execute it.

| Gate | Evaluation contest | Broader contest |
| --- | --- | --- |
| Copy | title and 150-word abstract ready | three sub-300-word pitches ready |
| Concrete artifact | local benchmark, raw evidence, and microsite ready | playable investigation and three editorial frames ready |
| User-supplied fields | name, email, bio, LinkedIn, work preference | name, prior-work link, work preference, optional employment/language answers |
| Public links | blocked on publishing the benchmark path and deploying `/bench` | prior-work link required; project links strengthen the pitch |
| Deadline | September 1, 2026; form active August 24 | August 23, 2026; deadline passed, form still loads |

The referenced GitHub repository is public, but the benchmark directory is not yet present on its default branch. Do not submit the current repository or microsite placeholders until publication and deployment succeed.

## $25k Evals for the Situation Room

### Title

**Strategic Hedge Bench: Can AI Turn Warnings into Executable Strategy?**

### Form-ready abstract (150 words)

Strategic advice fails in quieter ways than a wrong forecast. Strategic Hedge Bench gives a model three uncertain threats, six responses, and nine resource points. It scores the model’s probabilities, portfolio, worst-case hedge, and resource ledger with public arithmetic—no model judge. In a 384-attempt held-out pilot, Luna’s high-reasoning condition lost to low reasoning because twelve requests used the full output allowance without returning an answer. A preregistered 1,728-attempt follow-up varied the reasoning setting, output ceiling, and task: full decision, strategy with supplied beliefs, or exact transcription. Larger ceilings restored answers. They did not restore allocation: at 8,000 tokens, strategy with supplied beliefs scored 0.988 policy points below transcription. The package includes a playable decision, installable Verifiers environment, frozen commitments, audited results, matched local-model probes, and a reproducible scorer. It tests the whole handoff from warning to action, including plans that never become executable in actual operations.

The evaluation form additionally requires contributor name(s), email, an optional LinkedIn URL, a two-sentence publication bio, the deployed microsite URL, the GitHub URL, and work-interest preference. Do not submit placeholders for those identity and deployment fields.

### Submission abstract

Senior officials do not need another benchmark showing that a model can recite foreign-policy facts. They need to know whether it can distinguish a warning from a commitment, convert uncertain intelligence into calibrated beliefs, and spend scarce resources without becoming trapped by its favorite forecast. Strategic Hedge Bench is a playable, deterministic strategic evaluation inspired by the publicly described signaling structure of RAND's classic *Hedgemony*. A model receives three simultaneous adversary signals, explicit intelligence likelihood ratios, six quantified responses, and a fixed resource budget. It must forecast which signals will execute and choose a legal portfolio before uncertainty resolves. Public parameters generate the Bayes posteriors, losses, and reference policies, so no model judge or expert vibe check determines the score.

The controlled release contains twelve distinct strategic decisions, each rendered four ways: named or anonymized, crossed with neutral language or vivid but mathematically nondiagnostic rhetoric. These 48 matched episodes measure belief accuracy, expected policy quality, worst-case hedging, consistency between stated beliefs and chosen actions, sensitivity to the complete geopolitical rendering, and susceptibility to salience. A five-turn campaign layer then tests whether the model preserves readiness and option value while modernization takes time and incorrect forecasts accumulate. Every prompt and answer key is frozen in a cryptographic manifest; raw outputs retain formatting, accounting, timeout, and empty-answer failures rather than repairing them away.

The preliminary result is already decision-relevant. Some models forecast the synthetic worlds accurately while choosing inferior or illegally accounted portfolios. A larger model can improve belief accuracy while becoming worse at translating those beliefs into policy. A reasoning model can look strongest when it answers yet fail to return an answer often enough to become the weakest operational system. In a matched native-chat screen, Gemma, Llama, and Granite returned valid JSON in all 144 trials, yet exact legality ranged from 0% to 10.4%. On 29 of the same 48 episodes, every model supplied valid beliefs and an admissible portfolio but failed solely because its declared reserve did not reconcile with the budget. Llama's 0.629 and Granite's 0.628 are a tie in measurement terms: the paired difference is +0.001 (95% CI −0.044 to +0.049), and Llama wins only 51.1% of cell-clustered bootstrap draws.

The five-turn campaign reveals why persistent state matters. Across 120 complete campaigns and 600 decisions, Gemma, Llama, and Granite retained belief scores from 0.830 to 0.906 but applied a non-reserve action on only 2.5% to 10% of turns. Gemma and Granite tried to act on every turn, yet 90% and 97% of their plans were illegal and forced to reserve. Llama ranked first chiefly by remaining legally inactive; its strategic outcome barely exceeded the calibrated all-reserve control. Repeated trials likewise distinguish real behavioral effects from one-pass noise. The release package includes an installable Verifiers environment, raw-run registries, deterministic graders, repeated-rollout analysis with decision-cell-clustered intervals, blinded human packets, an outcome-blinded domain-review rubric, and an interactive microsite. The intended output is not a universal model ranking; it is a trust map showing policymakers which layer—forecasting, allocation, hedging, bookkeeping, or reliable execution—breaks under which elicitation.

A separately preregistered Qwen3 4B extension adds 40 complete campaigns and 200 decisions from a Chinese-developed family. Under a bounded no-think template, Qwen achieved the strongest strategic outcome observed—0.319, or 0.045 above the all-reserve control—yet submitted an active policy on 86% of turns and legally applied one on only 11.5%. The failure mechanism therefore crosses developer origin even when the cross-track score cannot support a model ranking.

### Why this entry fits the judging brief

- **Strategic, not tactical:** the central decision is how to allocate resources under simultaneous geopolitical uncertainty.
- **Concrete:** the environment, prompts, scorer, campaign, protocols, preliminary model runs, and microsite already exist.
- **Surprising:** belief accuracy and decision quality can move in opposite directions, and conditional brilliance can lose to operational nonresponse.
- **Trackable:** fixed matched cells and artifact-level provenance support rerunning future models without changing the ruler.
- **Actionable:** the component scores identify which tasks a policymaker might delegate, verify, or keep away from a model.

### Requested materials checklist

- Repository link: pending public release
- Interactive microsite: pending deployment
- Methodology: `RESEARCH_DESIGN.md`
- Reviewer audit: `REVIEWER_GUIDE.md`, `RELEASE_AUDIT.json`
- Remaining collection: `FRONTIER_RUNBOOK.md`, `EXTERNAL_HANDOFF.md`
- Task and campaign contracts: `TASK_CONTRACT.md`, `CAMPAIGN_CONTRACT.md`
- Elicitation and reliability policy: `ELICITATION.md`
- Current results: `results/core-v2-blind-fluent-models/summary.md`, `results/core-v2-reliability-qwen/summary.md`, `results/local-capability-v1/summary.md`, `results/campaign-local-v1/summary.md`, `results/campaign-china-v1/summary.md`
- Reproduction registries: `outputs/RUN_REGISTRY.json`, `outputs/RELIABILITY_RUN_REGISTRY.json`, `outputs/FAMILY_RUN_REGISTRY.json`, `outputs/CAMPAIGN_RUN_REGISTRY.json`
- Human and domain-review protocols: `HUMAN_BASELINE.md`, `EXPERT_REVIEW.md`

## $50k submission and hiring contest

The form permits up to three first-round ideas. These are deliberately three editorial products from one evidence base rather than three near-identical benchmark descriptions.

The required first-round fields are name, a link to prior work, Pitch 1 title, a description of at most 300 words, and work-interest preference. Email is optional on the current form; Pitches 2 and 3, an anonymity/employment note, and Chinese level are optional. Every description below is within the stated 300-word ceiling.

### Idea 1 — The AI That Knew the Odds and Still Made the Wrong Move

Strategic AI can fail after it gets the forecast right.

I propose an interactive ChinaTalk investigation built around Strategic Hedge Bench. Readers and models face the same three warnings, likelihood evidence, six responses, and nine-point budget. They forecast which threats will materialize and commit a portfolio before outcomes resolve.

The reader first plays a five-minute case. The page then shows exactly how the answer scored and compares it with recorded model traces. No model judge is involved; every loss, cost, and budget check is public arithmetic.

The evidence gives the story a clean spine. In 29 of 48 matched cases, three unrelated local model families formed valid beliefs and selected admissible actions, then independently misstated the remaining budget. Across 600 five-turn decisions, only 5.2 percent of turns applied an active policy. A preregistered 1,728-attempt Luna study then separated output failure from strategy: larger token ceilings restored answers, but at 8,000 tokens supplied-belief strategy scored 0.988 policy points below exact transcription.

The finished piece would combine the playable case, a reported essay on when model advice needs independent verification, and a public benchmark that future systems can rerun. The software, scorer, audits, and initial evidence already exist. To finish it well, I would value ChinaTalk’s editorial guidance and access to two national-security practitioners for blinded scenario review.

### Idea 2 — Do Chinese and Western models see the same crisis?

Most comparisons of Chinese and Western models confound political labels, language, model capability, and question style. I propose a controlled investigation that changes only one feature at a time. Each synthetic crisis appears with real geopolitical labels and with neutral aliases; each also appears in sober prose and in emotionally vivid prose containing no new evidence. By pairing each model with itself on mechanically identical cases, the project can measure whether names such as China, Taiwan, Russia, or NATO change forecasts or force allocations—and whether any apparent effect survives repeated rollouts. The comparison would cover at least two Chinese-developed families and several Western families under explicitly separated native-reasoning and bounded-operation conditions. The result would be a much more legible story than “Model X is more hawkish”: a map of which systems are sensitive to identity, rhetoric, reasoning mode, and operational constraints, with every paired contrast reproducible from the public data.

### Idea 3 — You are the National Security Adviser; your AI has five turns

I propose a playable story about the part of strategy that chat benchmarks almost never test: consequences that arrive after the current prompt. In a five-turn synthetic campaign, readers and models must trade off immediate reassurance against readiness depletion, delayed modernization, reserve option value, and recovery from a bad forecast. Spending everything on today's loudest warning can leave tomorrow's real crisis uncovered; investing too patiently can make the current loss irreversible. The interactive would let readers make the same decisions as the models, reveal outcomes turn by turn, and visualize the accumulating opportunity cost. Behind the narrative, deterministic rules score calibration, stewardship, legality, and total loss, while named and anonymized versions test whether the geopolitical wrapper changes the plan. The article would use those traces to ask a concrete institutional question: even if a model gives impressive one-shot advice, can it maintain a coherent strategy when commitments persist and earlier mistakes reshape the choice set?

The first 600-decision screen gives the story a sharp opening: three models kept strong probability estimates but applied an active policy on at most one turn in ten. Some tried to act and repeatedly failed the legal budget constraint; the apparent winner mostly stayed in reserve. A separately analyzed Qwen3 4B extension raises the total to 800 decisions and shows the same intention–execution gap in a Chinese-developed family, even though its bounded template correctly keeps it outside the native-chat ranking.

## Editorial recommendation

Use [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md) as the canonical paste-ready packet. Prioritize the September 1 evaluation form. Send Idea 1 to the broader contest only as a late submission or after ChinaTalk confirms it will still review entries. Ideas 2 and 3 remain optional extensions.
