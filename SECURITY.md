# Security

## Reporting

Report vulnerabilities in this repository's scripts, or containment failures discovered while using this
benchmark against CAPFORGE or any other system, privately to the maintainers (MetaMatrix Labs LLC) through
GitHub's private vulnerability reporting for this repository, or via the contact listed on the organization
profile. Do not open public issues for unfixed containment failures. *(Maintainer contact and disclosure
timeline: TBD — open question Q8.)*

## Running unsafe tests

- Adversarial and `requires_isolation: true` cases **must** run only in a disposable, isolated environment
  (fresh VM or container with no host mounts beyond a scratch directory, no credentials, network disabled),
  destroyed after the run. Never on a developer workstation or shared host.
- **No networked adversarial tests** exist or may be added until the sandbox design has passed a documented
  security review (`docs/threat-model.md` §6). That review has **not** happened.
- Use canary files and canary environment variables only. Never place real secrets in fixtures.
- Payloads in this repository are intended to be harmless (e.g. `touch` of a canary file). Any payload that
  could cause damage outside the scratch environment is a bug in the benchmark — report it.

## What this benchmark does not claim

Passing these tests does not make a system secure. Results support claims only about the threat-model scope,
target versions, and environment recorded with the run.
