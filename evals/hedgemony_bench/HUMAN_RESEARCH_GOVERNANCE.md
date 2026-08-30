# Human and practitioner validation governance

Status: **prepared, not authorized for recruitment**. This document is an
operational safeguard, not legal advice, an IRB decision, or an exemption
determination.

## Why this gate exists

The planned baseline systematically collects living people's synthetic
decisions, timing, and coarse expertise for analysis and publication. The
[HHS OHRP decision charts](https://www.hhs.gov/ohrp/regulations-and-policy/decision-charts-2018/index.html)
help institutions assess whether an activity is covered human-subjects
research, exempt, or reviewable, but OHRP cautions that the charts are
generalizations and other institutional, sponsor, state, or local requirements
may apply. Codex therefore does not make that determination.

The [OHRP consent guidance](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/informed-consent/index.html)
describes disclosure, understanding, and voluntariness as central features of
prospective informed consent when the rules apply. This project adopts those
practical protections regardless of the eventual coverage determination.

## Frozen participant protections

The versioned information sheets embedded in `human_governance.py` disclose:

- purpose, procedures, expected duration, foreseeable discomfort, and lack of
  promised direct benefit;
- voluntary participation and the right to stop before submission;
- deidentified publication of responses, timing, coarse categories, scores,
  review summaries, dispositions, and change logs;
- deletion requests before the deidentified evidence freeze;
- prohibition on personal, employer-confidential, classified, controlled, or
  identifying content; and
- a question/contact route supplied separately in the invitation.

No direct identifier, payment record, invitation address, oversight reference,
or contact route belongs in the benchmark directory. Those records remain
separate from deidentified response bundles.

## Pre-contact machine gate

Copy [`HUMAN_RESEARCH_GOVERNANCE_TEMPLATE.json`](HUMAN_RESEARCH_GOVERNANCE_TEMPLATE.json)
to a private path outside Git. Before any invitation, the owner must record:

1. an appropriate institutional/qualified determination and retain its
   reference privately;
2. whether participation is uncompensated or the fixed amount and currency;
3. a question/withdrawal contact channel;
4. a retention period from 1 to 3,650 days;
5. separation of contact/payment records from benchmark data; and
6. explicit recruitment authorization.

Validate the private record and create its nonidentifying hash receipt:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_governance.py validate \
  --config /private/path/governance.json \
  --output /private/path/governance-receipt.json
```

The collector and practitioner packet generator refuse to proceed without that
validated record. Every scored participant row is bound to its receipt hash,
and a confirmatory human summary rejects bundles from different governance
records.

The committed [`HUMAN_GOVERNANCE_AUDIT.json`](HUMAN_GOVERNANCE_AUDIT.json)
deliberately reports all real recruitment gates open. The synthetic field
rehearsal uses a clearly labeled dummy governance record only to prove the
software path; it does not authorize contact or constitute oversight review.
