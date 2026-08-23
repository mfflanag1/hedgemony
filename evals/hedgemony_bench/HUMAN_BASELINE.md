# Human-baseline protocol

## Purpose

The human baseline tests whether benchmark difficulty reflects strategic reasoning rather than model-interface friction. It is not a survey of real conflict likelihood and must not collect names, employers, contact details, free-form biographies, classified material, employer-confidential material, or other identifying information.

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
  --governance /private/path/governance.json \
  --output human-data/HB-001/completed-responses.json
```

The collector first validates the private governance record, shows the
versioned participant information, and records explicit consent to participate
and publish deidentified data. Before the first item it then records only the
preregistered cohort, one coarse expertise category, and five boolean
eligibility/consent attestations: adult and voluntary participation, no prior
rendering or answer-key exposure, no personal or confidential information, and
first-submission-only collection. It does not
accept free-form expertise text. The collector records the first submitted JSON
and elapsed decision time. It gives no correctness or legality feedback between
cases. Score it with the same deterministic grader used for models:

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

Report generalists, domain experts, and the pooled cohort separately. The summarizer gives every participant equal weight and uses a crossed bootstrap over participants and the twelve underlying cells. It does not analyze sixty human rows as sixty independent strategic problems. With only three generalists and two experts, intervals will appropriately remain wide; participant-level means must accompany every cohort aggregate. The summary carries a machine-readable confirmatory gate that remains open until at least three eligible generalists and two eligible domain experts are present. Ineligible participants remain scoreable audit data but are rejected from the confirmatory summary.

## Exclusion rules

Preregister exclusions before viewing scores: wrong protocol version, incomplete or duplicated episode coverage, prior exposure to another rendering of the assigned cells, disclosure of answer keys, nonvoluntary or minor participation, or a response bundle that may contain personal/confidential information. These are recorded from protocol checks and pre-task attestations rather than inferred from performance. Format and budget mistakes are outcomes, not exclusion criteria.

## Synthetic field rehearsal

Before recruitment, verify the complete packet, scoring, cohort-summary, and
exclusion flow without creating human evidence:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/external_validation_rehearsal.py --check
```

The committed receipt exercises three synthetic generalists, two synthetic
domain experts, and one deliberately ineligible bundle. It proves the 3+2
machinery can close and that the ineligible bundle is rejected. Every datum is
generated by code: the receipt is operational QA, never a human baseline.

Do not recruit or collect until every gate in
[`HUMAN_RESEARCH_GOVERNANCE.md`](HUMAN_RESEARCH_GOVERNANCE.md) is satisfied.
