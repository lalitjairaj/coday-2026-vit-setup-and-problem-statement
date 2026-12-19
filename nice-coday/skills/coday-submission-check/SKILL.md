---
name: coday-submission-check
description: Check a Storm Desk team repository against the submission rules (layout, SUBMISSION.md, README, declarations, own extras, API differences, licence, freeze) before code freeze, and list what to fix. Use in the last hour.
---

# Coday submission check

Check the repository against sections 14, 17, 18, 19 and 20 of the problem statement, bundled at `${CLAUDE_PLUGIN_ROOT}/skills/coday-ask-organizers/references/storm-desk-problem-statement.md`. Report what is missing or inconsistent, most serious first. Do not write the team's answers for them; point to what is missing.

## Checks

1. **Layout (section 18):** `README.md`, `SUBMISSION.md`, `LICENSE`, `docker-compose.yml`, `data/`, `.env.example`, `docs/architecture.md` with a diagram, `docs/load-test.md`, `tests/`, the source. Repository named `coday-2026-vit-stormdesk-<team-name>`, default branch `main`, private.
2. **SUBMISSION.md (section 19 template):** every section filled; no "TBD" or placeholder left; demo video link present; core status for C1 to C10; AI model with both measured times (N14) and real AI request counts (N9).
3. **Claims against evidence:** each "Done" or number in `SUBMISSION.md` has evidence in the repository: a test, `docs/load-test.md` figures, or a result file. List each claim with no evidence. A claim the judges cannot confirm costs more than an honest "Partial".
4. **Declarations:** AI tools used, the model behind Claude Code, any paid model (at the team's own cost), every plugin and its version, third-party components and licences (OSI-approved).
5. **Stretch goals and own extras (section 8):** at most two in total; each own extra says what it does, which user it helps, how to see it work in under a minute, its test and how to switch it off. An extra not described is not judged.
6. **README:** Docker run steps that work on a clean clone; the settings that create the supervisor and agent accounts; the setting that starts the mock in faulty mode; how to switch to real AI (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`); the test command; the "Judge API" section lists every difference from `openapi.yaml`, or says none.
7. **.env.example:** every setting name, no real values. No secret in the history (suggest `/nice-coday:coday-secrets-guard`).
8. **Docs:** `docs/architecture.md` has the diagram, data model, stack reasons with rejected alternatives, the priority policy, answers to the eleven design questions and the one-more-week changes. `docs/load-test.md` has real k6 figures.
9. **Freeze (section 18):** the last commit is before code freeze; no push more than 15 minutes after; no history rewrite on `main`. Remind the team to keep the repository unchanged until the results.
10. **Checklist (section 20):** go through each line and mark it.

## Report

A short list: must fix before freeze, should fix, fine. Give the file and line where it helps.
