# Recommended protection for `main`

Settings → Rules → Rulesets (these are recommendations; they are not applied by cloning):

- Require a pull request before merging. With collaborators, require 1 approval and dismiss stale approvals. A solo maintainer should set approvals to 0, since you cannot approve your own PR.
- Require the `ci` status checks `secret-scan` and `tests`, with the branch up to date.
- Block force pushes and branch deletion.
- Require linear history and, if you have signing set up, signed commits.
- Keep the bypass list empty.

Settings → Security (Advanced Security):

- Enable secret scanning and **push protection**.
- Enable private vulnerability reporting (required by `SECURITY.md`).
- Enable Dependabot alerts.

Local hooks can be skipped with `--no-verify`, so CI and push protection are the server-side backstop. CI runs after a push, so anything it finds must be treated as exposed.
