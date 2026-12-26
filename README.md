# placement-ztcg-internship

Isolated security lab: secret-scanning guardrails, a disclosure policy and a synthetic SIEM log generator. No real data or credentials.

## Setup
Needs Git, Bash, Python 3.10+ and [gitleaks](https://github.com/gitleaks/gitleaks/releases) 8.25+ (tested with 8.28.0).

```bash
git config core.hooksPath .githooks   # run once per clone
```

## Verify
```bash
./scripts/verify_secret_scan.sh                       # planted fake secrets are blocked
python3 -m unittest discover -s tests -v              # generator tests
gitleaks git --redact --config .gitleaks.toml .       # scan history
```

## Generate logs
```bash
python3 scripts/generate_logs.py --seed 42 --baseline 500 --out data/sample_auth_api.jsonl
```
The same arguments produce the same output.

| Label | Behaviour | Detection idea |
|---|---|---|
| `benign` | Users access their own account; some mistyped passwords and 404s | Baseline |
| `brute_force` | 40 rapid logins on one account (401, then 429) | Failures per user and IP per minute |
| `password_spray` | One IP tries 20 accounts once each | Distinct failed users per IP |
| `idor_setup`, `idor_probe` | A valid login, then other account IDs; two return 200 | Account ID not owned by the user |

`label` is ground truth for scoring detections; do not use it as a detection input.

**Limits:** one hour of traffic, fixed attack timing windows, uniform baseline arrivals, one IP per user.

## Governance
See [SECURITY.md](SECURITY.md) and [branch protection](docs/branch-protection.md).

## Secret scanning

Run `./scripts/verify_secret_scan.sh` to check the secret scanning setup. It requires gitleaks.
