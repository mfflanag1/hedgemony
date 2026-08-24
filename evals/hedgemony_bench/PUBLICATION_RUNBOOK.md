# Public repository and microsite runbook

Status: **prepared, not executed**. Pushing, changing repository visibility,
deploying, and writing contest-form URLs remain explicit approval gates.

The exact committed delta must first rebuild the read-only
`PUBLICATION_PREFLIGHT.json` receipt. This receipt proves the observed public
`main` base, allowed path classes, zero deletions, privacy/release integrity, and
that no push, PR, publication, or deployment occurred during preflight:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/publication_preflight.py \
  --output evals/hedgemony_bench/PUBLICATION_PREFLIGHT.json --check
```

The receipt verifies a committed revision rather than the mutable working tree.
Uncommitted homepage or local artifact changes cannot enter publication without
a new commit and a different manifest root.

## Publication unit

Publish the benchmark package, the `/bench` route, `web/vercel.json`, and the
Strategic Hedge Bench verification workflow together. Do not publish the sealed
held-out directory, API keys, participant identities, reviewer contact details,
or ignored local output folders.

The committed workflow has read-only repository permissions and no secrets. It
rebuilds frozen commitments, external-validation rehearsal and governance,
naming/privacy/release receipts, eight figures, the full Python suite, TypeScript
check, and production frontend on every relevant PR
and `main` push. It never runs a provider model or uploads results.

## Approval-gated publication sequence

From a clean clone of the intended public repository:

```bash
git status --short
git log -1 --oneline

PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/naming_audit.py --check
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/privacy_audit.py --check
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/release_audit.py \
  --package-root evals/hedgemony_bench \
  --output evals/hedgemony_bench/RELEASE_AUDIT.json \
  --check
```

Only after publication approval, push the reviewed branch and require both
`Deterministic benchmark verification` and `Production microsite build` to pass
before merging.

## Approval-gated deployment sequence

Configure a Vercel project with repository root `web`. The committed
`web/vercel.json` installs the frozen pnpm lockfile and builds only the frontend
workspace. No engine, database, authentication, or paid API credential is
required for `/bench`.

After deployment approval:

```bash
cd web
pnpm install --frozen-lockfile
pnpm --filter @hedgemony/frontend typecheck
pnpm --filter @hedgemony/frontend build
npx vercel --prod
```

Record the immutable deployment URL as well as any friendly alias. Do not treat
a preview URL as the final submission destination.

## Production acceptance checks

Verify the following on both a 1280-pixel desktop viewport and a 390-pixel
mobile viewport:

1. `/bench` returns HTTP 200 over HTTPS and renders the five-minute path.
2. The playable cell accepts a legal portfolio and reveals the same score as
   the fixed Python parity fixture.
3. The model-trace table, seven-figure archive, claims ledger, and methodology
   links resolve without authentication.
4. There are no console errors, failed first-party requests, horizontal
   overflow nodes, or mixed-content requests.
5. The public repository is readable without login and its default-branch CI
   run is green at the deployed commit.
6. A fresh clone at that commit passes every command in `REPRODUCIBILITY.md`.

Write the verified repository URL, production `/bench` URL, deployed commit,
CI run URL, UTC verification time, viewport results, and parity result into a
release receipt. Only then replace the bracketed destinations in
`FINAL_SUBMISSION.md`.

## Go/no-go

Do not publish a success claim when either URL is private, a required CI job is
red, the deployed commit differs from the audited commit, or the privacy/release
receipts are stale. Publication and deployment do not close the separate human,
practitioner or paid-factorial gates. The naming gate is closed only by the
completed public-brand rename, not by a legal-clearance conclusion.
