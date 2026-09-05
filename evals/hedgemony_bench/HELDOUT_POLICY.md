# Held-out split and disclosure policy

Strategic Hedge Bench uses a keyed, precommitted split for durable comparisons. The
active split is `heldout-v2-qualified-hmac-sha256`, committed on 2026-08-22
before any model evaluation. The public repository contains the generator,
verifier, deterministic quality rules, public samples, and hashes committing to
private material. It excludes the derivation key, private seeds, manifest,
answer keys, and evaluation traces.

## Why v2 supersedes v1

A pre-evaluation audit found that only 16 of the 24 v1 core cells met the later
quality criteria and a simple broad-response heuristic scored too well. No
frontier model saw v1. Its commitment is preserved at
`superseded/HELDOUT_COMMITMENT.v1.json` with status
`superseded-before-model-evaluation`; its private directory remains untouched.
The active split uses a new HMAC namespace and new secret key.

## Public strategic-quality gates

The v2 core scans deterministic keyed candidates and accepts the first 24 cells
that satisfy all four preregistered criteria:

- oracle policy improves at least 3.0 loss units over all-reserve;
- the best legal portfolio beats the runner-up by at least 0.25 loss units;
- execution probabilities span at least 0.20; and
- no preregistered static policy exceeds a 0.75 policy score.

The static adversaries are all-reserve, broad-first, probability-targeted, and
expected-harm-targeted. They do not search legal portfolios. The active private
receipt records 24/24 passes, minimum oracle gain 3.3564, minimum runner-up gap
0.3120, minimum probability spread 0.2588, and maximum static score 0.7489.
Oracle portfolios use every action ID across the split, which checks against a
single dominant response. These rules and observations are verified from the
private manifest without publishing its seeds.

## Threat model and initialization

A 32-byte secret key derives separate core-candidate and campaign namespaces
with HMAC-SHA256. The private manifest freezes accepted candidate positions,
seeds, every rendered prompt/answer hash, and the quality receipt. Audits reject
public/private seed overlap, structural duplicates, exact prompt overlap, and
tracked key or seed leakage.

This prevents exact-task memorization, post-score seed selection, and accidental
Git disclosure. It does not hide the public generator distribution or remove a
provider's data-retention risk.

For a future replacement split, choose a directory outside the repository and
initialize once:

```bash
export HEDGEMONY_PRIVATE_DIR=/secure/path/hedgemony-heldout-v2
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/heldout_split.py init \
  --private-dir "$HEDGEMONY_PRIVATE_DIR" \
  --package-root evals/hedgemony_bench
```

The initializer refuses to overwrite existing material. Commit only the public
commitment, samples, source, tests, and policy. Never commit
`heldout-key.hex` or `heldout-private-manifest.json`.

Verify the frozen split and scan tracked text:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/heldout_split.py audit-release \
  --private-dir "$HEDGEMONY_PRIVATE_DIR" \
  --package-root evals/hedgemony_bench \
  --repository-root .
```

Use the frozen runner in `FRONTIER_RUNBOOK.md` for OpenAI collection. Development
and debugging use public samples or public suites, never private cells.

## Disclosure and breach procedure

After the contest or leaderboard freezes, publish the derivation key, private
manifest, exact envelope, and unedited results together so third parties can
regenerate tasks and verify both public hashes.

If any private key, seed, prompt, answer, or trace leaks earlier, mark the split
invalid. Preserve its commitment and breach record, choose a new protocol
namespace and key, and publish the replacement commitment before evaluation.
