# Secret gate: block the push, not the post-mortem

Deleting a leaked API key in a later commit does not un-leak it — the key
stays readable in Git history. The only gate that prevents the leak is the
one that runs *before* the secret lands. This example wires that idea into
a Verdict PASS/BLOCK check you can run locally and in CI.

## The three fates of a leaked secret

1. **Blocked** — push protection rejects the push; the secret never enters
   the repository. This is the fate you want.
2. **Alerted** — secret scanning finds it in history after the fact. Useful,
   but the credential was already exposed.
3. **Handed back** — the issuing provider is notified and revokes it.
   Remediation, not prevention.

## Setup (five minutes)

1. Turn on secret scanning and push protection for the repository
   (Settings → Code security). Public repositories get scanning free;
   check your plan for private repositories.
2. Keep real credentials out of the tree: commit a `.env.example` with
   placeholder names only, and put `.env` in `.gitignore`.
3. Add a local scanner as a Verdict check so the gate also runs before
   you push, not only on the server:

```bash
# Install a scanner first, e.g. gitleaks: https://github.com/gitleaks/gitleaks
verdict run --task "Pre-push secret gate" \
  --check "gitleaks detect --source . --no-banner"
cat verdict.json   # PASS = clean tree, BLOCK = do not push
```

If the scanner is missing or finds a match, the check fails and Verdict
reports BLOCK — missing evidence never becomes a silent PASS.

## If a real key ever lands

Rotate first, clean history second. Revoke the credential and issue a new
one before touching the repository: copies may already exist outside your
control, and a rewritten history does not make a live key safe.
