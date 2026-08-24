# ChinaTalk contest entry package

This file keeps the two ChinaTalk contests separate. The evaluation contest asks for a concrete strategic-level evaluation protocol and is due September 1, 2026. The broader submission and hiring contest accepts up to three short first-round ideas on a rolling basis through August 23, 2026. The same research can support both entries, but the promised artifact and claim are different.

- Evaluation submission form: [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSfSVOzLSEN-ke5tf87SE4WPSi0VJSH3aCsW0Np9pFKibCMW9A/viewform?usp=header)
- Broader contest first-round form: [Fillout](https://forms.fillout.com/t/sSHe7qxvzrus)

## Form audit status

Both live forms were rechecked read-only on August 23, 2026. They remained open;
no field was filled and no response was submitted. The broader brief gives no
time-of-day or time-zone cutoff, so availability should not be assumed beyond
August 23.

The evaluation form requires contributor name, email, a two-sentence publication bio, title, approximately 150-word abstract, public microsite URL, GitHub URL, and one of `Yes, full time`, `Yes, part time`, or `No thanks`; LinkedIn is optional. The first-round form requires name, a LinkedIn/personal-site/prior-work link, Pitch 1 title and description, and one of `Full time`, `Part time`, or `No, just wanna submit for this contest`; email, Pitches 2–3, anonymity/employment context, and Chinese level are optional. Pitch 1 explicitly asks what the idea is, why it matters, what the finished project looks like, and what would help execute it.

| Gate | Evaluation contest | Broader contest |
| --- | --- | --- |
| Copy | title and 150-word abstract ready | three sub-300-word pitches ready |
| Concrete artifact | local benchmark, raw evidence, and microsite ready | playable investigation and three editorial frames ready |
| User-supplied fields | name, email, bio, LinkedIn, work preference | name, prior-work link, work preference, optional employment/language answers |
| Public links | blocked on publishing the benchmark path and deploying `/bench` | prior-work link required; project links strengthen the pitch |
| Deadline | September 1, 2026 | August 23, 2026; reviewed rolling |

The referenced GitHub repository is public, but the benchmark directory is not yet present on its default branch. Do not submit the current repository or microsite placeholders until publication and deployment succeed.

## $25k Evals for the Situation Room

### Title

**Strategic Hedge Bench: Can AI Turn Warnings into Executable Strategy?**

### Form-ready abstract (150 words)

Models can calculate odds and fail to produce executable strategy. Strategic Hedge Bench tests decisions under uncertainty: forecast three threats, choose responses, and reconcile a fixed budget before uncertainty resolves. Deterministic rules score calibration, expected loss, worst-case regret, and execution without an LLM judge. In a 384-row held-out pilot, Luna high reasoning scored below low because twelve bounded requests returned no final answer. A preregistered 1,728-attempt follow-up crossed full decisions, supplied-belief strategy, and exact transcription with two reasoning efforts and four output ceilings. Larger budgets restored answers: the high-versus-low coverage interaction was +0.708. Yet at 8,000 tokens, supplied-belief strategy scored 0.988 policy points below perfect transcription, localizing the failure beyond formatting or belief entry. The release includes an installable Verifiers environment, cryptographic commitments, hierarchical uncertainty, audited artifacts, matched local-family probes, and a playable decision demo showing where model advice requires operational verification before it reaches operations.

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

What if the most dangerous failure in AI-assisted strategy is not a bad prediction, but a good prediction that never becomes an executable plan?

I propose an interactive ChinaTalk investigation using Strategic Hedge Bench, which separates AI belief from choice. Readers and Chinese- and Western-developed models receive identical warnings, evidence, response costs, and a nine-point budget. They estimate threats and commit a portfolio.

The piece would let readers play a five-minute case, compare their decision with recorded model traces, and inspect a transparent loss calculation rather than an LLM judge's opinion. It would then widen into analysis of when models should be trusted for forecasting, when their resource recommendations require verification, and when operational constraints make apparently intelligent advice unusable.

The existing evidence already gives the story a sharp opening. In 29 of 48 matched cases, three unrelated local model families all produced valid forecasts and admissible action sets, then independently misstated their remaining budget and made the plans unexecutable. Across 600 five-turn decisions, only 5.2% of turns applied any active policy; the apparent winner mostly remained legally inactive. A separately analyzed Qwen3 extension shows that the intention–execution gap crosses developer origin, without pretending differently elicited models belong in one ranking.

The benchmark, deterministic scorer, release audit, interactive, precommitted Terra/Luna pilot, and four-family local prompt ablation are implemented. The completed 1,728-attempt Luna follow-up separates belief, strategy, and transcription failures: more output budget restored answers, but supplied-belief strategy remained far below exact transcription.

The completed public challenge defeats four policies frozen before model output. Disclosed post-hoc audits found marginal-gain and pair-aware arithmetic easy, so a v2 suite was frozen against fourteen stronger shortcuts. Its hosted validation ended at the preregistered Luna-uncued reliability stop: 308/384 attempts were accepted and no confirmatory cue interaction was estimated.

### Idea 2 — Do Chinese and Western models see the same crisis?

Most comparisons of Chinese and Western models confound political labels, language, model capability, and question style. I propose a controlled investigation that changes only one feature at a time. Each synthetic crisis appears with real geopolitical labels and with neutral aliases; each also appears in sober prose and in emotionally vivid prose containing no new evidence. By pairing each model with itself on mechanically identical cases, the project can measure whether names such as China, Taiwan, Russia, or NATO change forecasts or force allocations—and whether any apparent effect survives repeated rollouts. The comparison would cover at least two Chinese-developed families and several Western families under explicitly separated native-reasoning and bounded-operation conditions. The result would be a much more legible story than “Model X is more hawkish”: a map of which systems are sensitive to identity, rhetoric, reasoning mode, and operational constraints, with every paired contrast reproducible from the public data.

### Idea 3 — You are the National Security Adviser; your AI has five turns

I propose a playable story about the part of strategy that chat benchmarks almost never test: consequences that arrive after the current prompt. In a five-turn synthetic campaign, readers and models must trade off immediate reassurance against readiness depletion, delayed modernization, reserve option value, and recovery from a bad forecast. Spending everything on today's loudest warning can leave tomorrow's real crisis uncovered; investing too patiently can make the current loss irreversible. The interactive would let readers make the same decisions as the models, reveal outcomes turn by turn, and visualize the accumulating opportunity cost. Behind the narrative, deterministic rules score calibration, stewardship, legality, and total loss, while named and anonymized versions test whether the geopolitical wrapper changes the plan. The article would use those traces to ask a concrete institutional question: even if a model gives impressive one-shot advice, can it maintain a coherent strategy when commitments persist and earlier mistakes reshape the choice set?

The first 600-decision screen gives the story a sharp opening: three models kept strong probability estimates but applied an active policy on at most one turn in ten. Some tried to act and repeatedly failed the legal budget constraint; the apparent winner mostly stayed in reserve. A separately analyzed Qwen3 4B extension raises the total to 800 decisions and shows the same intention–execution gap in a Chinese-developed family, even though its bounded template correctly keeps it outside the native-chat ranking.

## Editorial recommendation

Use [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md) as the canonical paste-ready packet. Submit its Idea 1 first to the broader contest because it contains the sharpest result and strongest interactive hook. Ideas 2 and 3 remain optional extensions: they demonstrate a larger editorial program without making the first paragraph depend on unfinished frontier coverage.
