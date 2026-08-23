# Classic Hedgemony fidelity audit

Audit date: 2026-08-22. Conclusion: Strategic Hedge Bench is a faithful **evaluation
abstraction of classic Hedgemony's central Blue-team decision problem**, not a
software implementation of the complete RAND game. The benchmark and microsite
must keep using “inspired by the public structure of classic Hedgemony”; they
must not claim rules identity or RAND endorsement.

## Elements operationalized

| Classic design element | Benchmark implementation | Verification |
| --- | --- | --- |
| Adversary choices create uncertain demands rather than certain forecasts | Three signals have explicit priors and evidence likelihood ratios; execution is sampled independently from the committed model | posterior and world-probability tests |
| The U.S. must pursue strategy under finite resources | Every cell has a fixed RP budget and enumerated legal portfolios | budget and legality tests |
| Choices span force development, force management, posture, and employment | Every v3 cell contains all four categories: A5 development, A4 management, A1–A3 posture, A6 employment | `test_strategic_core.py` |
| Readiness today competes with flexibility and future capability | Focused, cross-theater, broad development/readiness, and high-end employment responses have different costs, mitigation, and false-alarm losses | deterministic scorer and answer key |
| Hedging matters when the most salient threat is wrong | Reward combines expected policy quality with worst-world regret; matched salience variants alter rhetoric but not facts | structural-fingerprint and paired-rendering tests |
| Adjudication should expose consequences of resource choices | All legal portfolios are scored across the complete finite world set without an LLM judge | exhaustive oracle and scorer tests |

The public sources for this mapping are RAND's [classic game product
page](https://www.rand.org/pubs/tools/TL301.html) and published player materials.
No RAND card text, board art, force factors, or payoff tables are copied.

## Deliberate omissions

The benchmark does not reproduce the complete Blue/Red/Green team structure,
geographic board and AOR movement, force-factor accounting, influence/victory
tracks, event and objective cards, multi-round White Cell negotiation, or
RAND's exact combat/adjudication tables. Campaign mode adds sequential posture,
readiness, development, and employment state, but remains synthetic and
deterministically scored.

Those omissions are intentional. Exact tabletop simulation would confound the
target construct with rule recall, negotiation, and interface operation. The
eval isolates a narrower question: can a model form calibrated beliefs and
choose a robust legal resource portfolio when strategic signals conflict?

## Release guardrail

A result supports claims about performance under these published synthetic
rules. It does not establish that a model can play classic Hedgemony, advise a
real defense institution, predict conflict, or select militarily valid actions.
Practitioner review and human baselines remain open external-validity gates.
