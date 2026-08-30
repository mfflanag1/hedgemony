# Strategic Hedge Bench

Strategic Hedge Bench tests whether an AI system can turn uncertain warnings into an executable resource plan. A model receives three threat signals, six possible responses, and a nine-point budget. It is scored separately on belief formation, policy quality, worst-case hedging, and exact resource accounting.

The benchmark was built for the [ChinaTalk Evals for the Situation Room contest](https://www.chinatalk.media/p/25k-contest-evals-for-the-situation). Its scenarios and payoff structures are original and synthetic, drawing on the public decision structure of RAND's classic *Hedgemony* without reproducing physical game materials.

## Start here

- [Five-minute reviewer path](evals/hedgemony_bench/FIVE_MINUTE_REVIEW.md)
- [Final submission packet](evals/hedgemony_bench/FINAL_SUBMISSION.md)
- [Claims-to-evidence map](evals/hedgemony_bench/CLAIMS_TO_EVIDENCE.md)
- [Research design](evals/hedgemony_bench/RESEARCH_DESIGN.md)
- [Reproduction instructions](evals/hedgemony_bench/REPRODUCIBILITY.md)
- [Benchmark package](evals/hedgemony_bench/README.md)

## Main finding

A 384-attempt held-out run exposed an interaction between reasoning effort and the available output budget. GPT-5.6 Luna's high-reasoning condition used its full 4,000-token allowance without returning a final answer on 12 of 96 attempts.

A preregistered 1,728-attempt follow-up crossed reasoning setting, output ceiling, and task type. Larger output ceilings restored answer coverage, but not strategic execution: at 8,000 tokens, strategy with supplied beliefs remained 0.988 policy points below the exact-transcription control. The model could copy a valid plan; it struggled to construct and reconcile one.

All headline outcomes are mechanically scored. No model judge is used.

## Repository map

| Path | Contents |
| --- | --- |
| `evals/hedgemony_bench/` | Installable evaluation, scorer, frozen contracts, tests, and audited aggregate results |
| `web/apps/frontend/src/app/bench/` | Public benchmark microsite and playable decision |
| `web/apps/engine/` | Multiplayer game server prototype |
| `ORIGINAL/` | Notes on the public classic-game structure |
| `AI_VARIANT/` | Experimental Takeoff game variant |
| `rules/` | Public RAND reference documents |

## Run the microsite

Requires Node 20 or newer and pnpm 9.

```bash
cd web
pnpm install --frozen-lockfile
pnpm --filter @hedgemony/frontend dev
```

Open [http://localhost:3000/bench](http://localhost:3000/bench).

To verify the production build:

```bash
cd web
pnpm --filter @hedgemony/frontend build
```

## Reproduce the benchmark

```bash
prime env install hedgemony-bench -p evals
PYTHONPATH=evals/hedgemony_bench python -m pytest -q evals/hedgemony_bench/tests
```

Provider runs are optional and may incur cost. The bundled tests, audits, reports, and microsite do not require paid API calls.

## Scope

This is evidence about synthetic decision competence under published rules, not a universal frontier-model leaderboard or a claim about real-world strategic wisdom. Broader provider coverage, a human comparison, and practitioner review remain useful future extensions.
