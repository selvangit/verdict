# Custody gate: custody is the product

An agent can have the best model, the best prompts, and the best evals —
and still be unshippable if nobody can answer five custody questions:
who holds the credentials, how long data is retained, which permissions
are actually separate, which protocol version is really spoken, and where
the evidence lives.

Custody failures are quiet. A compromised employee credential copies
code. A retention policy changes under a "zero-retention" contract. An
API permission turns out to share a switch with shell access. A server
advertises a new protocol version and speaks the old one. None of these
show up in a demo. All of them show up in an audit.

This example turns custody into a Verdict PASS/BLOCK gate you run before
an agent, skill, or integration touches real systems. Vendor-neutral:
any model, any framework, any host.

## The five custody checks

### 1. Credential custody — who can act as whom?

- [ ] Every credential has a named owner (person or service), not a team alias nobody monitors.
- [ ] No long-lived shared keys. Short-lived, scoped tokens; rotation is automated and tested.
- [ ] One compromised credential cannot copy code, data, *and* weights/models. Blast radius is written down.
- [ ] Break-glass access is logged, time-boxed, and reviewed after use.

**BLOCK if:** a single credential grants read access to source + data + model artifacts, or ownership is "someone on the team."

### 2. Retention — how long does data actually live?

- [ ] Retention period is stated per data class (prompts, outputs, logs, traces), not one vague number.
- [ ] "Zero retention" exceptions are listed explicitly — safety review, abuse monitoring, legal hold — with durations.
- [ ] Deletion is verifiable: a deletion receipt or API, not just a policy page.
- [ ] Policy changes require notice before they apply to existing workloads.

**BLOCK if:** retention can change silently, or zero-retention has unlisted exceptions.

### 3. Permission separation — are the switches really separate?

- [ ] API access, shell/command execution, file write, and network egress are independent permissions.
- [ ] Granting one does not implicitly grant another (test it, don't trust the settings page).
- [ ] Default is deny; each grant names the tool, scope, and expiry.
- [ ] A human approves side effects above a stated risk threshold.

**BLOCK if:** enabling an API integration also enables shell or unrestricted file access.

### 4. Protocol version — what is actually spoken?

- [ ] Negotiated protocol/tool version is logged per session, not assumed from the SDK version.
- [ ] Version mismatch fails closed (BLOCK), never silently downgrades.
- [ ] Deprecated versions have a published sunset date and a migration test.
- [ ] Contract tests run against the real server, not a mock of the spec.

**BLOCK if:** the client claims v2 while the server answers v1 and nothing notices.

### 5. Evidence bundle — can you prove it later?

- [ ] Every run emits a signed evidence bundle: task, checks, cost, permissions used, protocol version, retention class.
- [ ] Missing evidence means BLOCK, never silent PASS.
- [ ] Bundles are stored outside the agent's write reach (append-only or separate account).
- [ ] An auditor can replay the decision from the bundle alone, without asking the agent.

**BLOCK if:** the only record of what happened is the agent's own chat transcript.

## Run it as a gate

Turn each section into a check command — a script that exits non-zero
when a custody rule is violated — and let Verdict make the call:

```bash
verdict run --task "Custody gate: pre-launch review" \
  --check "python checks/credential_owners.py" \
  --check "python checks/retention_policy.py" \
  --check "python checks/permission_separation.py" \
  --check "python checks/protocol_version.py" \
  --check "python checks/evidence_bundle.py"
cat verdict.json   # PASS = custody proven, BLOCK = do not ship
```

Checks you cannot automate yet become manual attestations with a named
owner and an expiry date — recorded in the bundle, re-checked when they
expire. An expired attestation is BLOCK, not a warning.

## The rule

Features are rented; custody is owned. If you cannot name who holds the
keys, how long the data lives, which switches are separate, which
version is spoken, and where the proof is stored — you do not have a
product yet. You have a demo with liability.

Missing evidence means BLOCK. That is the whole gate.
