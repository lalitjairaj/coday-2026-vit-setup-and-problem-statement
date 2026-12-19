---
name: coday-secrets-guard
description: Check a Storm Desk team repository for secrets in the full Git history and in Docker images, check .env handling, and explain how to revoke a leaked key. Use before every push and before code freeze.
---

# Coday secrets guard

The judges scan the full Git history. One key in any commit fails the secrets test, even if a later commit removed it. Find problems before the judges do.

## Rules

- Never print a secret. Report only the file, the commit and the kind of secret, with the value redacted.
- Never rewrite Git history or force-push for the team. Removing a file in a new commit does not remove it from history: the fix for a leaked key is to revoke it.
- Ask before you change any file.

## Steps

1. **History scan:** `gitleaks detect --source . --redact --report-path gitleaks-report.json` (and `gitleaks detect --source . --redact --no-git` for files not yet committed). If gitleaks is missing, say how to install it and fall back to `git log -p --all` searched for these patterns: `nvapi-`, `sk-`, `sk-or-v1-`, `AIza`, `AQ.`, `gsk_`, `ghp_`, `PRIVATE KEY`. Delete `gitleaks-report.json` afterwards, or make sure it is in `.gitignore`.
2. **.env handling:** `.env` is in `.gitignore`; `git ls-files` shows no `.env` (only `.env.example`); `.env.example` lists every setting name with no real values; no key or password in `docker-compose.yml`, Dockerfiles, source code, tests, docs or `SUBMISSION.md`.
3. **Docker images (if built):** `docker history --no-trunc <image>` and the Dockerfiles show no `COPY .env`, no `ARG` or `ENV` holding a key. A `.dockerignore` excludes `.env` and `.git`.
4. **Staff accounts:** the supervisor and agent passwords are only in `.env` and the submission form, never in the repository.
5. **Repository:** it is private, and the organisers are collaborators.

## If a key leaked

1. Revoke the key now at the provider and create a new one. Treat it as leaked even though the repository is private.
2. Put the new key only in `.env`.
3. Tell the team that the old commit still holds the old key; that is acceptable only because the key no longer works. Do not rewrite history without asking the organisers.
4. Note it under "Known issues" in `SUBMISSION.md`.

## Optional: a local pre-commit check

Offer, and only with a yes, to add a Git pre-commit hook in `.git/hooks/pre-commit` that runs `gitleaks protect --staged --redact`. It stays on that laptop and is not committed.

## Report

Clean or not clean, each finding with file, commit and kind (redacted), and the fix.
