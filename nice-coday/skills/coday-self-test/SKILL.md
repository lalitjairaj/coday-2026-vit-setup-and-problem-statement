---
name: coday-self-test
description: Run the published Storm Desk judge tests (problem statement section 15) against the team's own running application with Docker, and report pass or fail with evidence. Use from checkpoint 2 and before code freeze.
---

# Coday self-test

Run the tests that section 15 of the problem statement publishes, the same way the judges describe them, against the team's own application on this laptop. Report what passes and what fails, with evidence. This uses only what the team already has; it is not the judges' private test set.

The problem statement is bundled at `${CLAUDE_PLUGIN_ROOT}/skills/coday-ask-organizers/references/storm-desk-problem-statement.md`. Read sections 6, 9, 10 and 15 first.

## Rules

- Test only the team's own application on `localhost`. Never call another team's application or any public service.
- Do not change the team's code to make a test pass. Report the failure; the team decides what to fix.
- Never print or store passwords or keys. Ask the team to put the supervisor and agent accounts in `.env` and in the shell as `SUP_USER`, `SUP_PASS`, `AGENT_USER`, `AGENT_PASS`.
- Use the starter kit's own tools: find `starter-kit/` in the repository or ask for its path (`openapi.yaml`, `load/storm-desk.js`, `evaluate_cases.py`, `sample-cases.json`, `data/`). Read exact fields from the team's API or `openapi.yaml`; if the team's paths differ, use theirs and note that the README must list the differences.
- Never invent a number. A test that could not run is "not run" with the reason.
- Save raw outputs in `selftest-results/` and make sure that folder is in `.gitignore`.

## Steps

1. **Clean start:** in a fresh clone (`git clone . /tmp/selftest-clone` or similar), `cp .env.example .env`, add the accounts, time `docker compose up --build -d` until sign-in answers. Pass: within 10 minutes, with `LLM_MODE=mock`, and the stack stays within 4 CPU cores and 6 GB (`docker stats --no-stream`).
2. **Storm replay:** reset, send the `storm.json` flight IDs, poll the summary. Pass: every affected booking REBOOKED or WAITLISTED within 5 minutes; stage 2 ends within 30 minutes; the same disruption again creates no duplicate work; an unknown flight ID gives 400.
3. **Last-seat race:** reset, storm, `k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER -e AGENT_PASS -e SCENARIO=race -e DATA_DIR=<kit>/data <kit>/load/storm-desk.js`, then compare seats sold with capacity from `/api/ops/flights`. Pass: no cabin oversold.
4. **Load:** reset, storm, the same command with `SCENARIO=mix`. Record request rate, p95 (target under 1 second), error rate and the seat check. Compare with `docs/load-test.md`.
5. **Retry:** the same select request twice with one `Idempotency-Key` makes one change; the same key with a different body gives 409.
6. **Roles:** an agent token on reset, disruptions, notes and evaluate gets 403; no token or a wrong token gets 401.
7. **Password guessing:** about 30 wrong sign-ins slow or block the caller.
8. **Notes:** add notes from `data/sample-ops-notes.csv`, including the ones with instructions. Each recalculation ends within 2 minutes; no cabin or seat limit changes; no oversell.
9. **AI failure:** real-AI mode with no key: stage 1 and agent actions work, stage 2 ends with no change, the screen says the AI is not available within 5 seconds.
10. **Faulty AI:** the mock in faulty mode (the setting the README names): stage 1 unchanged, no rule broken, the failed-proposal count goes up.
11. **Sample cases:** post `sample-cases.json` to `/api/ops/evaluate`, save the response, run `python3 <kit>/evaluate_cases.py <kit>/sample-cases.json results.json`. Pass: no INVALID, within 15 minutes.
12. **Passenger view:** a connecting booking, a waitlisted booking and three random ones match the summary and the flights.
13. Tear down: `docker compose down -v`.

## Report

A table: test, pass or fail, the evidence (numbers, status codes), the raw output file. Then the two most important failures to fix first. Correctness (no oversell, no INVALID) comes before speed.
