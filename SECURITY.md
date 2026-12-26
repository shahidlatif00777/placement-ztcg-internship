# Security Policy

## Supported versions
Only the latest commit on `main`.

## Scope
**In scope:** code, scripts, hooks, CI workflows and configuration in this repository.

**Out of scope:** GitHub's own platform, third-party tools (report to their maintainers), and any system, network or account not contained in this repository. Also out of scope: denial of service, social engineering and physical attacks. The synthetic logs are fake by design and are not a data leak.

## Reporting a vulnerability
Use **Security → Report a vulnerability** on this repository (GitHub private vulnerability reporting). Do not open a public issue, pull request or discussion.

Include the affected file and commit, reproduction steps, impact, and a suggested fix if you have one. Never include real secrets or personal data.

## Response targets
This is a one-person learning lab, so these are best-effort targets.

| Severity | Example | Acknowledge | Triage | Fix or mitigation |
|---|---|---|---|---|
| Critical | Live credential exposed | 2 days | 3 days | 7 days |
| High | Secret scan can be bypassed | 3 days | 7 days | 14 days |
| Medium / Low | Hardening gap | 5 days | 10 days | 30–90 days |

Days are calendar days.

## Coordinated disclosure
Please keep details private until a fix is released or 90 days have passed, whichever comes first. We will agree the publication date with you and credit you unless you prefer otherwise.

## Safe harbour
Good-faith research that stays within scope, uses your own fork and test data, and avoids harming others is welcome, and the maintainer will not pursue action over it. This cannot authorise testing of third-party systems.

## If a secret is committed
1. Revoke or rotate it first. Deleting the commit is not enough.
2. Check provider logs for misuse.
3. Remove it from history (`git filter-repo`) and record what happened.
