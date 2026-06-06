# Security

## Reporting a vulnerability

Please report security issues privately via GitHub's **"Report a vulnerability"**
(Security → Advisories) rather than opening a public issue.

## Scope & expectations

`netfox-rollback-lab` is a research/benchmark tool, not a production service.

- **No secrets in the repo.** Do not commit `.env`, API keys, or credentials.
  Excluded by `.gitignore`. The benchmark needs no credentials.
- **Deterministic simulation only.** The harness runs a pure-Python netcode
  simulation (no real networking, no code execution of inputs). The dashboard
  runs an equivalent simulation in the browser. No network access in grading.
