# Human-baseline protocol

## Purpose

The human baseline tests whether benchmark difficulty reflects strategic reasoning rather than model-interface friction. It is not a survey of real conflict likelihood and must not collect names, employers, contact details, free-form biographies, classified material, employer-confidential material, or other identifying information.

Each participant receives one rendering of every underlying controlled cell: twelve decisions total. Assignment is deterministic from an arbitrary participant code, balanced across the four experimental conditions, and shuffled. No participant sees two renderings of the same mechanics, preventing memory from contaminating the named/anonymized or neutral/salience comparison.

## Cohorts and preregistered target

- At least 24 generalists comfortable with probabilities and basic arithmetic.
- At least 12 domain experts with professional national-security,
  defense-analysis, wargaming, or closely related experience.
- Within each cohort, allocate participants evenly across four private assignment
  blocks: six generalists and three domain experts per block at the minimum.
- Report cohort results separately as well as pooled. Do not identify participants.

The earlier 3+2 floor is retained only as an operational pilot: it can verify
recruitment and collection machinery but cannot enter confirmatory claims. The
36-person floor yields six generalist and three expert observations for every
cell-rendering combination. It is a precision-oriented minimum, not a claim of
power for small cohort differences. Report crossed-bootstrap intervals and call
any contrast whose interval crosses zero unresolved. Do not stop recruitment
because scores look favorable.

## Procedure

Freeze the complete confirmatory assignment batch before recruitment. This
writes 36 participant-facing packet directories separately from 36 private key
directories and records the exact block allocation:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py create-batch \
  --participant-prefix SHB-HB \
  --output-dir /private/path/human-confirmatory
```

Keep `private-assignment-manifest.json` and `private-keys/` outside Git and away
from participants. The manifest explicitly reports that no responses were
collected and that packet generation is not confirmatory evidence. For an
individually issued pilot or replacement packet, create one blinded packet with
an explicit coordinator-controlled block:

```bash
PYTHONPATH=evals/hedgemony_bench python evals/hedgemony_bench/scripts/human_baseline.py create \
  --participant-code HB-001 --assignment-block 0 \
  --output-dir human-data/HB-001
```

The code is hashed and is never written to the packet. Use a nonidentifying arbitrary code. Single-packet creation also writes `assignment-key.json`, which maps opaque item IDs to scorer episode IDs. Keep that key away from the participant until collection ends; `packet.json` and `responses.json` contain no condition names or answer keys. Collect the twelve responses interactively:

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
  human-data/HB-*/scored \
  --output-dir human-data/summary
```

Report generalists, domain experts, and the pooled cohort separately. The
summarizer gives every participant equal weight and uses a crossed bootstrap
over participants and the twelve underlying cells. It does not analyze 432
human rows as 432 independent strategic problems. Participant-level means must
accompany every cohort aggregate. The machine-readable confirmatory gate remains
open until at least 24 eligible generalists and 12 eligible domain experts are
present, every block meets its cohort minimum, and block counts differ by at
most one participant within each cohort. Ineligible participants remain scoreable audit data
but are rejected from the confirmatory summary.

## Exclusion rules

Preregister exclusions before viewing scores: wrong protocol version, incomplete or duplicated episode coverage, prior exposure to another rendering of the assigned cells, disclosure of answer keys, nonvoluntary or minor participation, or a response bundle that may contain personal/confidential information. These are recorded from protocol checks and pre-task attestations rather than inferred from performance. Format and budget mistakes are outcomes, not exclusion criteria.

## Synthetic field rehearsal

Before recruitment, verify the complete packet, scoring, cohort-summary, and
exclusion flow without creating human evidence:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/external_validation_rehearsal.py --check
```

The committed receipt exercises 24 synthetic generalists, 12 synthetic domain
experts, two complementary synthetic practitioner reviews, and one deliberately
ineligible human bundle. It proves the balanced confirmatory machinery can close
and that the ineligible bundle is rejected. Every datum is generated by code:
the receipt is operational QA, never human or practitioner evidence.

Do not recruit or collect until every gate in
[`HUMAN_RESEARCH_GOVERNANCE.md`](HUMAN_RESEARCH_GOVERNANCE.md) is satisfied.
The exact confirmatory floor, balance rule, inference boundary, and no-optional-
stopping rule are frozen in
[`EXTERNAL_VALIDATION_CONTRACT.json`](EXTERNAL_VALIDATION_CONTRACT.json).
