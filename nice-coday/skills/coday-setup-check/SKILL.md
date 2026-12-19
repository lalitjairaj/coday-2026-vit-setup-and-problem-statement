---
name: coday-setup-check
description: Check a Storm Desk participant's laptop against the set-up guide (Node, Docker and its memory, k6, gitleaks, Git, FreeLLMAPI, Claude Code on the coding chain) and list what is missing. Use before the set-up check and in the first hour.
---

# Coday set-up check

Check this laptop against `storm-desk-setup.md` and report a short checklist: OK, missing, or to fix, with the one command or step that fixes each item. The guide is bundled at `${CLAUDE_PLUGIN_ROOT}/skills/coday-ask-organizers/references/storm-desk-setup.md`; read its sections 1, 2 and the set-up checklist first, and follow it where this skill differs.

## Rules

- Never read, print, store or ask for an API key, the FreeLLMAPI unified key, a password, a phone number or a one-time code. Do not open the FreeLLMAPI Keys page, a model page, `.env` files or Claude Code settings that hold keys. If the person pastes a key, tell them to revoke it and make a new one.
- Only check. Do not install, upgrade or change anything without asking first, and never change the person's normal Claude Code settings.
- Use commands that work on the person's system (macOS, Linux, or Windows PowerShell). If a check fails because the command is missing, that is the finding.

## Checks

1. **Tools:** `git --version`, `node --version` (LTS, 20 is end of life), `npm --version`, `npx --version`, `python3 --version` (or `python --version` on Windows, 3.9 or later), `docker --version`, `docker compose version`, `k6 version`, `gitleaks version`, `claude --version`.
2. **Docker:** `docker info` answers, and its CPUs and memory are at least 4 cores and 6 GB (`docker info --format "{{.NCPU}} {{.MemTotal}}"`). Port 8080 is free.
3. **FreeLLMAPI:** the dashboard answers at `http://127.0.0.1:31415` (desktop app) or `http://localhost:3001` (installer), with a plain request that sends no key. Then ask the person to confirm on the dashboard, by looking themselves: at least four providers show a healthy key on the Keys page, the `coding` chain exists with the Manual strategy and is active, and Recent calls shows a successful answer. Do not ask them to read out keys.
4. **Claude Code on the chain:** ask the person to run `/model` in their Storm Desk Claude Code session and confirm that it shows `auto:coding`, and to leave "Fable" unselected (it is a paid Anthropic model). Remind them that their application's AI key must be different from the keys in FreeLLMAPI.
5. **Repository (only if inside one):** `git remote -v` points to a private GitHub repository (ask them to confirm "Private" on GitHub), `.env` is listed in `.gitignore`.
6. **Plugins:** this plugin is installed; Ponytail is optional.

## Report

A table: item, status, fix. Then the first thing to fix, and a reminder to run the check again after fixing. Keep it short.
