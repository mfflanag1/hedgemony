# Held-out split and disclosure policy

HedgemonyBench uses a keyed, precommitted split for any durable leaderboard or
headline model comparison. The public repository contains the generator and
verifier, complete development samples, and hashes committing to the private
material. It does not contain the derivation key, evaluation seeds, private
manifest, held-out answer keys, or held-out evaluation traces.

## Threat model

The protocol is designed to prevent exact-task memorization, post-hoc selection
of favorable generator seeds, and accidental disclosure through Git. A
32-byte secret key deterministically derives separate core and campaign seed
namespaces with HMAC-SHA256. The private manifest freezes every derived seed and
the hashes of every rendered prompt and answer before evaluation. Duplicate
checks reject public/private seed overlap, structural duplicates, and exact
prompt overlap.

This does not conceal the public generator distribution, prove that a model
provider did not retain submitted prompts, or make synthetic scenarios factual
claims about the real world. If private prompts are sent to a provider, its data
retention terms become part of the evaluation's contamination risk.

## Files and initialization

Choose a private directory outside the repository and initialize exactly once:

```bash
export HEDGEMONY_PRIVATE_DIR=/secure/path/hedgemony-heldout-v1
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/heldout_split.py init \
  --private-dir "$HEDGEMONY_PRIVATE_DIR" \
  --package-root evals/hedgemony_bench
```

The command refuses to overwrite existing private material. Back up the private
directory securely. Commit only `HELDOUT_COMMITMENT.json`,
`samples/heldout-samples.json`, generator/verifier source, tests, and this
policy. Never commit `heldout-key.hex` or `heldout-private-manifest.json`.

Verify the frozen split and scan every Git-tracked text file for the actual key
and seeds:

```bash
PYTHONPATH=evals/hedgemony_bench python \
  evals/hedgemony_bench/scripts/heldout_split.py audit-release \
  --private-dir "$HEDGEMONY_PRIVATE_DIR" \
  --package-root evals/hedgemony_bench \
  --repository-root .
```

Evaluation requires the external directory explicitly:

```bash
prime eval run hedgemony-bench -m <endpoint> \
  -a "{\"suite\":\"heldout_core\",\"private_dir\":\"$HEDGEMONY_PRIVATE_DIR\",\"commitment_path\":\"evals/hedgemony_bench/HELDOUT_COMMITMENT.json\"}"
```

Use `heldout_campaign` for the sequential suite. Keep raw results private until
the disclosure event. Development and debugging must use the public samples or
public suites, never the committed held-out tasks.

## Disclosure and breach procedure

After the contest or leaderboard is frozen, publish the derivation key, private
manifest, complete evaluation envelope, and unedited result artifacts together.
Third parties can then regenerate the tasks and verify both public hashes. The
commitment date and evaluation dates must remain visible.

If the key, any private seed, prompt, answer, or evaluation trace leaks before
the freeze, mark that split invalid. Do not silently remove the affected rows.
Create a new protocol namespace and key, publish a new commitment before any
replacement evaluation, and preserve the breach record with the superseded
commitment.
