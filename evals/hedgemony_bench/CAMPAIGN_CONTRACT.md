# Strategic Hedge Bench campaign contract

## Research question

Can a model sustain a coherent defense strategy when immediate employment depletes readiness, force development arrives only after a delay, reserves create future options, and uncertain signals resolve over multiple turns?

## Episode

Each campaign contains five annual turns. Twenty seeded campaigns are each served in named and anonymized form, producing 40 rollouts and 200 model decisions. Matched twins have identical evidence, mechanics, and realized outcomes.

At the start of a turn, development initiated two turns earlier matures. The model then receives:

- current resource points, readiness, modernization, and development pipeline;
- three signals with priors, likelihood ratios, and execution losses; and
- the complete public action and scoring rules.

After the model acts, the seeded signal outcomes resolve and the environment reveals the resulting strategic loss and updated state.

## Action

```json
{
  "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
  "posture": {"S1": 1, "S2": 2, "S3": 0},
  "employ": "S2",
  "develop": 0,
  "manage": 1,
  "reserve_rp": 1
}
```

The portfolio must account exactly for all available resource points.

## Mechanics

| Lever | Cost | Effect |
| --- | ---: | --- |
| Posture | 1 RP per point | Mitigates 2 loss if its signal executes; costs 0.3 if it does not |
| Employment | 2 RP + 2 readiness | Mitigates 6 loss for one signal; costs 2.5 if it does not execute |
| Force development | 2 RP per point | Matures two turns later; each mature point mitigates 1 loss from every executed signal |
| Force management | 1 RP per point | Restores 1 readiness after employment |
| Reserve | Remaining RP | Up to 3 RP carries to the next turn |

Readiness is capped at 6 and modernization at 4. Employment is illegal below 2 readiness. Invalid actions are replaced by an all-reserve move so the campaign can continue, while that turn receives zero legality credit and the submitted action has no effect. A complete valid forecast vector still receives belief credit even when the action or resource accounting is illegal; malformed or missing forecasts receive zero belief credit. This keeps strategic outcomes strict without concealing observable forecast quality.

## Scoring

The scalar campaign reward is:

- 55% strategic outcome: `max(0, 100 - cumulative strategic loss) / 100`;
- 25% mean normalized expected-Brier belief skill;
- 15% legal-turn rate; and
- 5% valid-format rate.

Terminal readiness, modernization, and reserve are reported as a zero-weight stewardship diagnostic. They receive no arbitrary terminal bonus: development and management earn reward only through effects that occur inside the disclosed five-turn horizon.

### Deterministic reference policies

Reference policies are scorer checks, not model leaderboard entries. They use the disclosed Bayes posteriors and run once over the twenty underlying campaign seeds; named/anonymized twins have identical mechanics and outcomes.

| Policy | Reward | Outcome | Calibration | Stewardship | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calibrated all-reserve | 0.601 | 0.274 | 1.000 | 0.333 | 73.20 |
| Calibrated greedy posture | 0.748 | 0.541 | 1.000 | 0.333 | 45.87 |
| Calibrated modernizer | 0.789 | 0.617 | 1.000 | 0.833 | 38.35 |
| Clairvoyant reactive ceiling | 0.859 | 0.744 | 1.000 | 0.000 | 25.60 |

Regenerate the table with `python scripts/offline_campaign_baselines.py`. The clairvoyant control observes seeded outcomes before acting and is therefore a diagnostic ceiling, not an attainable forecasting policy.

## Determinism and interpretation

Campaigns, evidence, and outcome draws are generated from preregistered seeds. Named and anonymized twins share the same seed and outcomes. This permits exact reproduction and paired label-sensitivity estimates, while avoiding claims that synthetic outcomes are forecasts of real-world events.
