# Verdict — the proof layer for AI agents

![Verdict](https://img.shields.io/badge/verdict-PASS-brightgreen) ![License: MIT](https://img.shields.io/badge/license-MIT-blue)

**Your agent said "done." Where's the proof?**

Verdict wraps an AI agent run and emits a signed evidence bundle — `verdict.json` — recording what the agent did, what it cost, which checks passed, and a single decision: **PASS**, **BLOCK**, or **REVIEW**. Missing evidence means BLOCK, never silent PASS.

Fewer agents, more skills — but verified skills. Verdict also checks agent skills against a contract (inputs, outputs, allowed tools, side effects, cost budget) and runs their golden-task evals in CI, so a skill that regresses fails the build before it fails your users.

## Install

```bash
pip install verdict-proof   # PyPI name to confirm at launch
# or from source
git clone https://github.com/selvangit/verdict && cd verdict && pip install -e .
```

## Quickstart — 60 seconds

```bash
# 1. Run your checks and emit a verdict bundle
verdict run --task "Fix failing checkout test" \
  --check "pytest -q" \
  --check "ruff check ." \
  --cost-usd 0.42 --model claude-sonnet-4-5

# 2. Read the decision
cat verdict.json
```

```json
{
  "verdict": "PASS",
  "task": "Fix failing checkout test",
  "checks": [
    {"name": "pytest -q", "status": "pass", "duration_ms": 4210},
    {"name": "ruff check .", "status": "pass", "duration_ms": 310}
  ],
  "cost": {"usd": 0.42, "model": "claude-sonnet-4-5", "cost_per_successful_task_usd": 0.42},
  "evidence_hash": "sha256:…"
}
```

Exit code is `0` on PASS, `1` on BLOCK — so CI fails closed.

## Verify a skill

```bash
verdict skill check ./my-skill/
```

Checks the skill contract (`skill.contract.json`: inputs, outputs, allowed tools, side effects, cost budget) and runs its golden tasks. A regressed or uncontracted skill is BLOCKED.

## GitHub Action

```yaml
- uses: selvangit/verdict@v1
  with:
    task: ${{ github.event.pull_request.title }}
    checks: |
      pytest -q
      ruff check .
```

Posts a PASS/BLOCK comment on the PR with the evidence bundle attached.

## Why

Agents fail silently. Cost per successful task goes unmeasured. Evals don't match production. Skills drift when models update. Verdict is the missing layer: deterministic gates, typed contracts, one evidence record — trace, cost, and evals together.

- **Deterministic core, probabilistic edges** — gates are code, never prompts.
- **Agent proposes, Verdict disposes** — bounded autonomy, every side effect gated.
- **Vendor-neutral** — Claude, GPT, open models; LangGraph, Claude Code, plain Python, CI.
- **Open format** — `verdict.json` aims to be for agent runs what SARIF is for security and JUnit is for tests.

## Examples

- [`examples/ci-coding-agent`](examples/ci-coding-agent) — coding agent in CI, PR verdict comment.
- [`examples/skill-check`](examples/skill-check) — skill contract + golden tasks.
- [`examples/verify-before-install`](examples/verify-before-install) — five-minute gate before installing a third-party skill.
- [`examples/secret-gate`](examples/secret-gate) — pre-push secret-scanning gate: PASS to push, BLOCK to stop.
- [`examples/custody-gate`](examples/custody-gate) — custody gate: credentials, retention, permissions, protocol version, evidence — PASS to ship, BLOCK to stop.

## Roadmap

- Hosted registry with skill badges and eval history
- Drift detection: production outcomes re-evaluated continuously, auto-quarantine
- Cost routing integration (TokenWise): route by task difficulty, report savings
- Signed bundles with verifiable provenance

## License

MIT © Selvan Subramanian. Use it, fork it, ship proof with your agents.
