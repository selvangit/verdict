# Example: verify a skill before you install it

Agent skills are code with instructions attached. Installing one from a
public registry means trusting its author with your tools, your files,
and your API budget. This is a five-minute gate to run **before** a
third-party skill touches your setup.

## 1. Pin the source

Clone the skill at a specific commit — never install from a moving
branch you have not read.

```bash
git clone <skill-repo> && cd <skill-repo>
git log -1 --oneline   # record the exact commit you are about to trust
```

## 2. Read the contract, not just the pitch

A verifiable skill declares what it may do in `skill.contract.json`:
inputs, outputs, **allowed tools**, **side effects**, and a cost
budget. The example contract in [`../skill-check`](../skill-check)
declares `allowed_tools: []` and
`side_effects: "none — read-only, no writes, no network"`.

Red flags at this step:
- No contract at all — nothing declared, nothing to verify. BLOCK.
- `allowed_tools` includes shell or network access the skill's job
  does not need.
- `side_effects` is vague ("may modify files") instead of specific.
- No cost budget, or a budget far above the task's value.

## 3. Run the gate

```bash
verdict skill check ./the-skill/
```

This checks the contract and runs the skill's golden tasks. Exit code
is `0` on PASS and `1` on BLOCK, so the same command works as a CI
gate for a team skill registry.

## 4. Decide on evidence, keep the bundle

- **PASS** — install the pinned commit, and keep the emitted
  `verdict.json` with it. If the skill updates, re-run the gate on the
  new commit; a PASS is for one version, not forever.
- **BLOCK** — do not install. The bundle names which check failed, so
  "no" comes with a reason you can send the author.

## What this does not prove

A contract check is not a malware scan. It proves the skill declares
its tools, side effects, and budget, and that its golden tasks behave
as declared. It does not prove the underlying code is benign — read
the code, or have it reviewed, before granting shell or network tools.
Missing evidence means BLOCK, never silent PASS.
