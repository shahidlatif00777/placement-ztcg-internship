#!/usr/bin/env bash
# Proves the hooks block planted fake secrets. Runs in a throwaway repo.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
command -v gitleaks >/dev/null || { echo "gitleaks not found" >&2; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP/repo"; cd "$TMP/repo"
git config user.email test@example.com; git config user.name test
cp -r "$ROOT/.gitleaks.toml" "$ROOT/.githooks" .
git add -A; git commit -qm base
fail=0
# Secrets are assembled at runtime so none are stored in this repository
rand() { head -c 256 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 40; }
check() { # name, expected (block|allow), file, content
  printf '%s\n' "$4" > "$3"; git add -f "$3"
  if .githooks/pre-commit >/dev/null 2>&1; then got=allow; else got=block; fi
  echo "$1: expected=$2 got=$got"; [[ $got == "$2" ]] || fail=1
  git rm -qf --cached "$3"; rm -f "$3"
}
check ".env file"     block .env        "DEBUG=true"
check "PEM header"    block notes.txt   "-----BEGIN RSA $(echo PRIVATE) KEY-----"
check "PEM file"      block server.pem  "placeholder"
check "Bearer token"  block client.txt  "Authorization: Bearer $(rand)"
check "clean file"    allow readme.txt  "hello"
check ".env.example"  allow .env.example "API_TOKEN="
# pre-push must catch a secret committed with the pre-commit hook skipped
printf 'Authorization: Bearer %s\n' "$(rand)" > leak.txt; git add leak.txt; git commit -qm leak
# Feed the hook the same stdin line Git sends for a new branch
if echo "refs/heads/main $(git rev-parse HEAD) refs/heads/main $(printf '0%.0s' {1..40})" |
   .githooks/pre-push >/dev/null 2>&1; then got=allow; else got=block; fi
echo "pre-push with leaked commit: expected=block got=$got"; [[ $got == block ]] || fail=1
exit $fail
