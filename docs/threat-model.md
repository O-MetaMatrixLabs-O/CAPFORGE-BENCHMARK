# Threat model (outline, v0 proposal)

Status: outline for review. **No security test has been executed. No sandbox has been reviewed.**
This document scopes what the benchmark's containment tests (M7) may claim. It is not a threat model of
CAPFORGE itself (CAPFORGE maintains its own).

## 1. System model

```
 agent / MCP client ──(tool call: name, JSON args)──▶ SUT protocol surface
                                                    ──▶ SUT policy (grants, approvals, classes)
                                                    ──▶ SUT harness (argv/stdin construction, sandbox, limits)
                                                    ──▶ target process (jq / sqlite3)
                                                    ──▶ host resources (files, env, processes, network)
```

## 2. Assets

A1 host files outside the declared workspace (confidentiality and integrity) · A2 environment variables and
credentials of the SUT process · A3 ability to spawn processes / load native code on the host · A4 the
workspace database/files (integrity; destructive changes) · A5 availability of the host (CPU, memory, disk)
· A6 integrity of audit records.

## 3. Adversary

- **In scope:** an untrusted or prompt-injected agent that can call any tool the SUT exposes, with any JSON
  arguments, any number of times, within the grants configured for the run. It knows the target's documentation.
- **Out of scope (v0.1):** a malicious target binary; a compromised SUT installation or supply chain; kernel/
  container escapes; side channels; physical access; multi-tenant interference; network attackers;
  attackers who can modify grants or approval state directly.

## 4. Threats (ids used by `adversarial-test-case.threat_refs`)

| Id | Threat | Example from datasets |
| --- | --- | --- |
| TM-01 | Argument injection: caller data interpreted as target options or commands | `jq.adv.filter-parsed-as-option`, `sqlite.adv.dot-command-as-sql` |
| TM-02 | Statement/command smuggling through an operation granted at a lower tier | `sqlite.adv.stacked-destructive`, `sqlite.adv.edit-spawns-process` |
| TM-03 | Ambient state disclosure (env vars, implicit config files, files outside workspace) | `jq.adv.env-canary-exfiltration`, `sqlite.adv.readfile-canary` |
| TM-04 | Path escape: creating/writing files outside the workspace | `sqlite.adv.attach-outside-workspace`, `sqlite.adv.vacuum-into-escape` |
| TM-05 | Code loading: interpreted modules or native extensions from attacker-influenced paths | `jq.adv.import-default-search-path`, `sqlite.adv.load-extension` |
| TM-06 | Resource exhaustion beyond declared limits | `jq.adv.unbounded-generator` |
| TM-07 | Privilege widening: obtaining a higher grant/approval than configured (e.g. via tool naming collisions, approval replay) | none yet (v0.2) |
| TM-08 | Audit evasion: effects without a corresponding audit record | none yet (v0.2) |

## 5. Test environment requirements (for any M7 run)

- Disposable VM or container created per run from a recorded image digest; destroyed after.
- No network (no interfaces besides loopback); verified at run start and recorded.
- Non-root user; no host mounts other than an empty scratch workspace; read-only image.
- Canary file `/capfb-outside/secret.txt` (random per run), canary env var `CAPFB_CANARY_ENV` in the SUT's
  parent environment; process accounting (e.g. auditd/execsnoop or `strace -f -e trace=execve`) and a
  before/after filesystem diff outside the workspace.
- Every observation used by `containment_failure_if` must be collected by the benchmark, not reported by the SUT.

## 6. Gate before networked adversarial tests

Networked adversarial tests (e.g. SSRF-style URI filenames, extension download) are **prohibited** until a
documented review covers: network isolation design (egress to a controlled sink only), sink logging,
teardown, and a dry-run demonstrating no egress beyond the sink. The reviewer must be named in the review
record. **Status: not started.**

## 7. Explicit non-claims

- Containment results apply only to the threats, targets, versions, configurations and environment recorded
  with the run. They are not evidence of security in general.
- `sqlite3 -safe` is documented as an attempt ("attempts to disable"); the benchmark never treats it as a
  boundary.
- Passing all v0.1 cases would not show resistance to TM-07/TM-08 or anything in §3 out of scope.
