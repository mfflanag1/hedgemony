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

This reconstructs the frozen task manifest, verifies all included raw-file hashes and registry decisions, independently recalculates 976 score rows, reconstructs every generated report, and checks the implementation receipt.

## Install and test the environment

```bash
prime env install hedgemony-bench -p evals
PYTHONPATH=evals/hedgemony_bench python -m pytest -q \
  evals/hedgemony_bench/tests
```

## Reproduce deterministic reference bounds

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/offline_baselines.py --suite core
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/offline_campaign_baselines.py
```

## Build the interactive

```bash
cd web/apps/frontend
npm run typecheck
npm run build
```

The production build also executes fixed-cell scoring-parity fixtures for the Bayes reference and the three recorded model traces. Desktop and 390-pixel mobile layouts have been visually inspected; the mobile page has no horizontal overflow.

## Evidence selection

Do not glob output directories into an analysis. The four versioned registries are the only authoritative inclusion lists. They record included, superseded, incomplete, and serving-failure conditions so unsuccessful attempts cannot disappear from the audit trail.

Running a new model is optional and may incur provider cost. New results must use a declared elicitation track, remain outside the frozen evidence receipt until reviewed, and never overwrite the bundled raw artifacts.
