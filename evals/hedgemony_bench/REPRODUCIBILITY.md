# Reproducibility quickstart

The bundled evidence can be verified without an API key, model call, background service, or network upload. Commands below run from the Hedgemony repository root.

The public held-out samples and commitment are included in the implementation
receipt. Maintainers with the external private directory can additionally run
the leakage audit documented in `HELDOUT_POLICY.md`; ordinary reviewers neither
need nor receive the secret key or seeds.

## Ninety-second integrity check

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/release_audit.py \
  --package-root evals/hedgemony_bench \
  --output evals/hedgemony_bench/RELEASE_AUDIT.json \
  --check
```

This reconstructs the public task manifest, verifies all bundled raw-file hashes and registry decisions, independently recalculates 2,128 bundled score rows, reconstructs every generated report—including the 1,152-attempt local challenge—checks the implementation receipt, and verifies internal consistency of the disclosure-safe frontier summary and artifact receipt.

Verify that the exact publication delta remains confined to the benchmark,
`/bench`, read-only CI/deployment metadata, and held-out ignore rules:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/publication_preflight.py \
  --output evals/hedgemony_bench/PUBLICATION_PREFLIGHT.json --check
```

The recorded result is a technical preflight, not permission to push or deploy.

Verify the source-backed naming boundary, exact rename-completion manifest, and
required RAND attribution/non-endorsement notices:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/naming_audit.py --check
```

This check rejects the former brand in reader-facing copy and reports
`release_name_gate_closed: true`. That proves the public-brand rename, not legal
clearance, trademark registration, or non-infringement.

Exercise both external-validation pipelines with synthetic-only packets:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/external_validation_rehearsal.py --check
```

The receipt tests the exact balanced 24+12 human gate, four-block assignment,
ineligible-participant rejection, two-reviewer expertise/conflict coverage,
blinding, major-issue disposition, and fatal-issue stop. It deliberately reports
that no external person was contacted and no human or practitioner evidence was
collected.

Verify the preregistered 24+12 human design, four assignment blocks,
performance-independent stopping rule, and two-reviewer practitioner panel:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_external_validation.py --check
```

This is a frozen collection contract, not evidence that collection occurred.

Verify that the public governance template remains non-authorizing, the
participant/practitioner information remains versioned, and Codex has not
asserted an IRB or legal determination:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/human_governance.py audit --check
```

Verify the prospective complementarity suite and replay its deterministic
first-twelve-seed search without any model call:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_construct_validation_v2.py \
  --check --verify-search
```

The release audit also requires the recorded privacy scan to rebuild exactly.
It covers every tracked or publication-candidate file in the benchmark package
and `/bench`, rejects credential and personal-path patterns, and hashes binary
artifacts:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/privacy_audit.py --check
```

Maintainers with the sealed private directory can additionally reproduce the
384-row frontier audit without making model calls:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/audit_frontier_results.py \
  --private-dir /secure/path/hedgemony-heldout-v2 \
  --package-root evals/hedgemony_bench
```

That check binds every stored prompt and answer to the precommitment and
independently recomputes all 384 scores. Public reviewers can verify the frozen
hash receipt now; raw traces are released only under the disclosure policy.

## Install and test the environment

```bash
prime env install hedgemony-bench -p evals
PYTHONPATH=evals/hedgemony_bench python -m pytest -q \
  evals/hedgemony_bench/tests
```

The committed [`CLEAN_CHECKOUT_RECEIPT.json`](CLEAN_CHECKOUT_RECEIPT.json)
is a historical pre-result receipt from a detached Git worktree at commit
`c887717`, including 138 tests, release/privacy/naming/governance checks, both
prospective dry-run preflights, and the exact toolchain. It remains provenance
for that checkpoint, not evidence for the later mechanism result. Refresh the
detached receipt after committing this update and again after publication.

## Reproduce deterministic reference bounds

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/offline_baselines.py --suite core
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/offline_campaign_baselines.py
```

## Build the interactive

```bash
cd web
pnpm install --frozen-lockfile
pnpm --filter @hedgemony/frontend typecheck
pnpm --filter @hedgemony/frontend build
```

The recorded clean-checkout check used `--offline` because every lockfile
artifact was already present in the local pnpm store; a new reviewer may omit
`--offline` while retaining `--frozen-lockfile`.

## Verify the completed sub-$5 v2 model validation

This verifies the 384-attempt Terra/Luna contract, frozen task roots, serial
20-attempt failure gates, the disclosure-safe 308-attempt terminal registry,
and the no-confirmatory-interaction disposition without making an API call:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_openai_construct_v2.py --check
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/run_openai_construct_v2.py
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/finalize_prospective.py construct-v2 --check
```

The runner remains dry by default. Recollection would require a new protocol
and authorization; do not resume or fill the stopped arm selectively.

## Verify the completed three-mode reasoning × output-budget mechanism factorial

The completed study has its own frozen contract. It crosses full decision
making, supplied-belief strategy, and exact transcription with low/high
reasoning and 1K/2K/4K/8K output ceilings. Verify its task hashes, exact
1,728-request counterbalanced schedule, telemetry schema, registry-bound public
summary, and frozen finalizer without a provider request:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/freeze_reasoning_budget.py --check
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/run_reasoning_budget.py
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/finalize_reasoning_mechanism.py --check
```

The runner is dry by default. Recollection is not part of reproduction and
would require a new protocol and authorization; do not retry only failed rows.

For this mechanism study, `scripts/finalize_reasoning_mechanism.py` is the only
accepted registry/summary builder and `hedgemony_bench/mechanism_analysis.py`
is the frozen analyzer. The completed construct-v2 collection retains its own
previously frozen `finalize_prospective.py` path. Changing either mechanism file
requires a disclosed pre-result amendment or a new analysis version.

The production build also executes fixed-cell scoring-parity fixtures for the Bayes reference and the three recorded model traces. Desktop and 390-pixel mobile layouts have been visually inspected; the mobile page has no horizontal overflow.

## Regenerate the submission figures

```bash
python evals/hedgemony_bench/scripts/submission_figures.py --check
```

The eight SVGs are rebuilt only from committed disclosure-safe aggregate JSON
and the public construct commitment. The generator does not open the private
held-out directory or raw hosted traces. A zero exit confirms byte-for-byte
agreement with the source artifacts.

The complete judge-facing bundle is indexed at
`evals/hedgemony_bench/submission/README.md`. Quantitative essay identifiers
`C1`–`C17` resolve through `CLAIMS_TO_EVIDENCE.md`.

The approval-gated public-repository, CI, deployment, and production-QA
sequence is frozen separately in [`PUBLICATION_RUNBOOK.md`](PUBLICATION_RUNBOOK.md).

## Evidence selection

Do not glob output directories into an analysis. The five versioned registries are the only authoritative inclusion lists. They record included, superseded, incomplete, and serving-failure conditions so unsuccessful attempts cannot disappear from the audit trail.

Running a new model is optional and may incur provider cost. New results must use a declared elicitation track, remain outside the frozen evidence receipt until reviewed, and never overwrite the bundled raw artifacts.
