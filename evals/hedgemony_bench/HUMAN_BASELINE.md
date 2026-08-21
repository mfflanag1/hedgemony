# Human-baseline protocol

## Purpose

The human baseline tests whether benchmark difficulty reflects strategic reasoning rather than model-interface friction. It is not a survey of real conflict likelihood and should not collect names, employers, contact details, or other identifying information.

Each participant receives one rendering of every underlying controlled cell: twelve decisions total. Assignment is deterministic from an arbitrary participant code, balanced across the four experimental conditions, and shuffled. No participant sees two renderings of the same mechanics, preventing memory from contaminating the named/anonymized or neutral/salience comparison.

## Cohorts and target

- At least three generalists comfortable with probabilities and basic arithmetic.
- At least two domain experts with professional national-security, defense-analysis, wargaming, or closely related experience.
- Report cohort results separately as well as pooled. Do not identify participants.

## Procedure

Create a blinded packet from the repository root:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py create \
  --participant-code HB-001 --output-dir human-data/HB-001
```

The code is hashed and is never written to the packet. Use a nonidentifying arbitrary code. Creation also writes `assignment-key.json`, which maps opaque item IDs to scorer episode IDs. Keep that key away from the participant until collection ends; `packet.json` and `responses.json` contain no condition names or answer keys. Collect the twelve responses interactively:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py collect \
  --packet human-data/HB-001/packet.json \
  --output human-data/HB-001/completed-responses.json
```

The collector records the first submitted JSON and elapsed decision time. It gives no correctness or legality feedback between cases. Score it with the same deterministic grader used for models:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py score \
  --packet human-data/HB-001/packet.json \
  --key human-data/HB-001/assignment-key.json \
  --responses human-data/HB-001/completed-responses.json \
  --output-dir human-data/HB-001/scored
```

The scored directory is compatible with `scripts/analyze_results.py`. Before public release, inspect response bundles for accidentally entered personal information and publish only deidentified completions, timing, cohort, and self-reported expertise at a coarse level.

After all participants are scored, generate the cohort-aware baseline summary:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py summarize \
  human-data/HB-001/scored human-data/HB-002/scored human-data/HB-003/scored \
  human-data/HB-004/scored human-data/HB-005/scored \
  --output-dir human-data/summary
```

Report generalists, domain experts, and the pooled cohort separately. The summarizer gives every participant equal weight and uses a crossed bootstrap over participants and the twelve underlying cells. It does not analyze sixty human rows as sixty independent strategic problems. With only three generalists and two experts, intervals will appropriately remain wide; participant-level means must accompany every cohort aggregate.

## Exclusion rules

Preregister exclusions before viewing scores: wrong protocol version, incomplete or duplicated episode coverage, prior exposure to another rendering of the assigned cells, or disclosure of answer keys. Format and budget mistakes are outcomes, not exclusion criteria.
