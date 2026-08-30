# Five-minute judge path

## 0:00–2:30 — Make one decision

Open the deployed `/bench#play` route. Read the three warning signals, set execution probabilities, select a response portfolio, and reconcile all nine resource points. Click **Score this decision**.

What to notice: belief, policy, hedge, and exact legality are scored separately. A wrong reserve does not magically turn a reasonable forecast into a bad forecast; it makes the intended plan unexecutable.

## 2:30–3:30 — Compare the same cell

Read the recorded Gemma, Granite, and Llama traces below the score. Gemma and Llama choose the same admissible hedge but misstate reserve. Granite reconciles its budget but selects a weaker policy. The comparison is the benchmark in miniature.

## 3:30–4:05 — Inspect held-out frontier behavior

Open the Terra/Luna held-out report. Terra's high-effort advantage was only
+0.004 (95% CI −0.003 to +0.011). Luna high effort lost 0.094 versus low effort
because 12/96 requests exhausted the bounded response without final JSON; on
jointly answered episodes, its descriptive difference was +0.018.

## 4:05–4:35 — Inspect the prompt ablation

Open the 1,152-attempt four-family challenge. Gemma fell from 0.408 cued to
0.262 uncued (Δ −0.146, 95% hierarchical CI −0.239 to −0.062), and its
preregistered trap interaction was −0.082 (CI −0.178 to −0.002). Qwen and Llama
effects were unresolved. DeepSeek produced no scoreable JSON. Notice the claim
boundary: these compact local artifacts probe mechanisms, not regional or
frontier capability.

## 4:35–4:50 — Inspect the adversarial self-correction

Open `CONSTRUCT_VALIDITY.md`. The original v1 challenge defeated its four
frozen static policies but a post-hoc marginal-gain shortcut averaged 0.981 and
hit the oracle in 11/12 cells. Verify that this is disclosed, then inspect the
separately frozen v2 suite: fourteen defined shortcuts remain below 0.75 in
every cell, with a 0.7474 observed maximum. One pair-aware rule broke an earlier
v2 draft before the final freeze. Then inspect its terminal hosted result: Luna
uncued crossed the frozen failure gate, leaving 308/384 accepted attempts and no
confirmatory cue interaction. The point is not that the authors never found a
weakness; it is that the weakness, correction, and operational stop are all
reproducible.

## Optional deepening — Inspect the completed mechanism study

Open `results/openai-reasoning-mechanism-v2/RESULTS.md`. Across 1,728
preregistered Luna attempts, the exact-transcription gate passed at 100%.
Increasing the ceiling restored full-task answers (+0.708 reasoning-by-budget
coverage interaction), yet supplied-belief strategy remained 0.988 policy
points below transcription at 8K. This localizes the failure beyond formatting
and belief entry without claiming general strategic incompetence.

Then inspect the matched-family and campaign findings:

- on 29 of 48 shared controlled episodes, all three local families failed only exact reserve reconciliation after valid beliefs and admissible actions;
- across 600 campaign turns, only 31 applied an active policy; and
- the apparent campaign winner mainly stayed legally inactive, with its rank depending on the chosen legality weight.

## 4:50–5:00 — Verify rather than trust

Open `CLAIMS_TO_EVIDENCE.md`, then run the command in `REPRODUCIBILITY.md`. The public receipt independently recalculates all 2,128 bundled raw-score rows, verifies the disclosure-safe mechanism registry and summary, reproduces the generated reports, and checks the frontier aggregate receipt. Maintainers can additionally re-audit the sealed raw hosted rows. Finish with the boundary: this is a narrow hosted pilot, one repeated Luna mechanism endpoint, and local mechanism probes—not a universal frontier leaderboard or real-world policy oracle.
