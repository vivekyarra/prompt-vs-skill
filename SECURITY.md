# Security Policy

## Supported versions

Security fixes are applied to the `main` branch.

## Reporting a vulnerability

Please report security problems privately. Do not open a public issue.

1. Go to the repository's **Security** tab.
2. Select **Report a vulnerability**.
3. Describe the problem, the steps to reproduce it and the possible effect.

You will get a reply within 7 days. If the report is confirmed, a fix is released as soon as possible and you are credited, unless you prefer not to be.

## How Handoff protects credentials

- **No secrets in the repository.** Keys are read from environment variables and GitHub Actions secrets. `.env.example` lists the names only.
- **Secret scanning in CI.** Every push runs a secret scan of the working tree (`scripts/secret_scan.py`).
- **The grader needs no Flagsmith credentials.** It answers the Flagsmith API locally and gives the app under test grader-issued keys. The caller's own `FLAGSMITH_*` and `FS_*` variables are removed from the app's environment.
- **Server keys stay on the server.** Grader check C7 reports any server-side key that appears in content loaded by the browser.
- **Separate environments.** Experiment trials and development runs use separate Flagsmith environments and separate keys.
- **Ops scripts print no secret values.** Scripts under `ops/` register every key they read and redact it from their output.

## Scope

In scope: the runner, the grader, the analysis scripts and the GitHub Actions workflows in this repository.

Out of scope: Flagsmith itself (report to Flagsmith), third-party model providers and the sample apps under `apps/`, which are test subjects.
