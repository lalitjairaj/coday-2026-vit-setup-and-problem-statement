# FAQ 5: Docker, testing and submission (SUB-001 to SUB-023)

Read `README.md` in this folder first. The exact wording is in `storm-desk-problem-statement.md` (sections 14 to 20) and `storm-desk-setup.md`. If an answer here and those files differ, those files win.

### SUB-001
- Q: There is no public URL. What does "run locally" mean for the judges?
- Short answer: The judges clone your private repository on their own machine and start it with Docker. Your application never needs a cloud host.
- Detail: Their steps are `cp .env.example .env`, then `docker compose up --build`. Then they run their scripts against `http://localhost:8080`. You do not deploy anywhere, and you do not pay for hosting. Because they run your code on their machine, your README must work on a clean clone, with nothing installed except Docker.
- Basis: pack
- Refs: problem-statement section 6 (C10), section 15, section 18
- Tags: local, docker, no-deploy, c10

### SUB-002
- Q: What must my `docker-compose.yml` start?
- Short answer: The application, its data store and the mock LLM, all from one command.
- Detail: If your data store is a separate service, it starts here too. The mock LLM from the starter kit must be in the same Compose file. There must be no manual step before or after the command. Test it exactly as the judges do: clone your repository into a new folder, then run the two commands.
- Basis: pack
- Refs: problem-statement section 6 (C10), section 11 (Your stack)
- Tags: compose, services, mock-llm, clean-clone

### SUB-003
- Q: What port, start-up time and resources must I meet?
- Short answer: Port 8080, a working sign-in within 10 minutes of the command (the build included), and the whole stack inside 4 CPU cores and 6 GB of RAM.
- Detail: Check the memory with `docker stats` while the stack runs under the k6 load. A data store and a language runtime that use a lot of memory can break the 6 GB limit on their own. The organisers publish the Docker version and the machine settings one day before the event.
- Basis: pack
- Refs: problem-statement section 6 (C10), section 9 (N5), section 13
- Tags: port-8080, startup, resources, memory

### SUB-004
- Q: How do I keep the Docker build fast and small?
- Short answer: Use layer caching, a small base image and a `.dockerignore` file. Download nothing at start-up that you could include at build time.
- Detail: Copy the dependency files and install the dependencies before you copy the source, so the cache works. Keep `node_modules`, build output and the `.git` folder out of the image with `.dockerignore`. A multi-stage build keeps compilers out of the final image. Never copy `.env` into an image (N7). The judges build from scratch, so the cold build is the one that counts for the 10 minutes.
- Basis: practice
- Refs: problem-statement section 9 (N5, N7)
- Tags: build, dockerfile, cache, image-size

### SUB-005
- Q: How does the data get into my application?
- Short answer: The application reads the starter-kit files from the `data/` folder at start and on `POST /api/ops/reset`.
- Detail: The judges may replace the files in `data/` with files from another seed before they start, so do not hard-code any values from the sample files. Make sure the folder is available inside the container (copy it in the image or mount it as a volume) and that reset reloads from it. Reset must give the same clean state each time, and clear idempotency keys, notes and the like.
- Basis: pack
- Refs: problem-statement section 6 (C10), section 10, section 12
- Tags: data, reset, seed, volume

### SUB-006
- Q: How do the mock LLM and the real AI switch?
- Short answer: One setting, for example `LLM_MODE=mock`, switches the application to the mock LLM. `.env.example` sets it to mock.
- Detail: Your own `.env` holds `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` for the real AI and can set another mode. The README says how to switch. The judges use `.env.example` as it is, so they need no AI key. The README must name the setting that starts the mock in faulty mode. With the real mode and no key or a wrong key, the AI failure test expects stage 1 and the agent actions to work, stage 2 to end with no change and the screen to say that the AI is not available.
- Basis: pack
- Refs: problem-statement section 6 (C9, C10), section 15
- Tags: llm-mode, env, mock, real-ai

### SUB-007
- Q: What goes into `.env.example` and what into `.env`?
- Short answer: `.env.example` has every setting name, safe defaults and no secrets. `.env` is your private copy and is never committed.
- Detail: Add `.env` to `.gitignore` from the very first commit. All configuration comes from environment variables (N11). The supervisor and agent accounts for the judges are not in the repository: the README names the settings that create them, you send the values in the submission form, and the judges put them in their own `.env`. Never bake any secret into an image.
- Basis: pack
- Refs: problem-statement section 9 (N7, N11), section 14 (item 7), section 18
- Tags: env, secrets, gitignore, accounts

### SUB-008
- Q: Why must the repository be private, and what if I commit a key by mistake?
- Short answer: Teams often paste AI keys into code. A private repository is a second guard, not a permission to commit a key. If a key was ever committed, treat it as leaked.
- Detail: Revoke the key at the provider and create a new one. Deleting the file or the line does not remove the key from the Git history, and the judges scan the full history. GitHub Free allows private repositories with collaborators. Do not make the repository public before the results.
- Basis: pack
- Refs: problem-statement section 17 (Secrets), section 18
- Tags: private, keys, leak, history

### SUB-009
- Q: How do I add the organisers to my private repository?
- Short answer: Settings, then Collaborators, then Add people, and add each organiser username. Do it in the first hour.
- Detail: The organisers announce the usernames and the submission form link at kickoff. Check that each invitation shows as sent. The organisers must accept each one before code freeze, and they never push to your repository. In a GitHub organisation, give them the Read role. Checkpoint 1 (H+1) checks that the repository exists and the organisers are collaborators. The exact steps on a new student account have not been tried end to end by the organisers yet.
- Basis: pack
- Refs: problem-statement section 18, section 13 (checkpoint 1)
- Tags: collaborators, invitation, github

### SUB-010
- Q: How do I scan for secrets before I submit?
- Short answer: Run a scanner such as gitleaks over the full Git history, and fix every finding before code freeze.
- Detail: Scan history, not only the working folder, for example with `gitleaks detect` in the repository. Run it before each push once the application has a `.env`. A finding means revoke and replace the key (SUB-008). Because the judges scan the full history, one old commit with a key fails the secrets test.
- Basis: pack
- Refs: problem-statement section 15 (Secrets scan); setup-guide section 6
- Tags: gitleaks, scan, history, secrets

### SUB-011
- Q: What is the k6 load test, and what must I deliver?
- Short answer: The starter kit has a k6 script. You run it against your own application and put one result in `docs/load-test.md`.
- Detail: Record the request rate, p95 latency, error rate and the seat check after the run. The target is p95 under 1 second at 50 concurrent agents (N1). The script has two scenarios, a mixed agent workload and a last-seat race. The command has the form `k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=... -e AGENT_PASS=... -e SCENARIO=mix load/storm-desk.js`, and `SCENARIO=race` runs the race. Read `starter-kit/README.md` and the comments in `load/storm-desk.js` for the exact settings, because they may change. Run it against the Docker stack, not a development server.
- Basis: pack
- Refs: problem-statement section 9 (N1), section 14 (item 4); starter-kit README, load/storm-desk.js
- Tags: k6, load-test, p95, docs

### SUB-012
- Q: Which automated tests do the judges run?
- Short answer: Eleven: storm replay, last-seat race, retry, roles, password guessing, priority notes, AI failure, faulty AI, passenger view, sample cases and a secrets scan.
- Detail: They run them on one machine, with Docker given 4 CPU cores and 6 GB of RAM, in mock mode. The tests are published so you can design for them from the first hour. The table in section 15 has what each test does and what passes. A team whose application does not start with the C10 command cannot pass any of them. A cabin oversold in the race fails the correctness check.
- Basis: pack
- Refs: problem-statement section 15
- Tags: judge-tests, section-15, mock

### SUB-013
- Q: How do I prepare for the last-seat race?
- Short answer: Run the race scenario yourself, early and often, and check the seat counts after every run.
- Detail: Many agents select the same nearly full flight for different bookings at once. Pass means no cabin has more travellers than seats, and rejected changes keep the held seats. Run it against your Docker stack and compare the seats sold with the capacity from `/api/ops/flights`. If you see an oversold cabin once, treat it as a design bug in your seat step (ARC-007), not as bad luck.
- Basis: pack
- Refs: problem-statement section 15 (Last-seat race), section 6 (C3)
- Tags: race, k6, oversell, c3

### SUB-014
- Q: How do I prepare for the retry, role and password-guessing tests?
- Short answer: Write each one as an automated test of your own before the judges do.
- Detail: Retry: send the same select request twice with one idempotency key and expect one change. Roles: call reset, disruptions and evaluate with an agent token, and call endpoints with no token, and expect refusals (403 and 401). Password guessing: send many wrong passwords and expect sign-in to slow or block the caller. Also check that your response bodies and logs never show a password or a token.
- Basis: pack
- Refs: problem-statement section 15; section 6 (C5, C8)
- Tags: idempotency, roles, rate-limit, security-tests

### SUB-015
- Q: What must the `tests/` folder contain?
- Short answer: Automated tests for rules R1 to R11, no overselling under concurrency, and idempotency.
- Detail: Use the 200 sample cases as the base of your rule tests, grouped by rule. Add the boundary cases from the K_edge category. Add a concurrency test that fires parallel selects at one nearly full flight. Add a test for the faulty mock (AIX-011). The judges check the folder (N13), and the tests are your evidence in the defence round. Say in the README how to run them.
- Basis: pack
- Refs: problem-statement section 9 (N13), section 18 (layout)
- Tags: tests, n13, coverage

### SUB-016
- Q: How do I use `evaluate_cases.py` and the evaluate endpoint?
- Short answer: Send the cases to `POST /api/ops/evaluate`, then give the result file to the scoring script.
- Detail: The endpoint takes cases in the `sample-cases.json` format and returns a status and flight IDs for each. It uses the same rule check and AI as the rebooking pass, and changes no bookings. The script scores each case as BEST, VALID, INVALID or MISSING. The judges require no INVALID result, within 40 real AI requests and 15 minutes for about 250 cases. See the starter-kit README for the file format and the command.
- Basis: pack
- Refs: problem-statement section 10, section 15; starter-kit README, evaluate_cases.py
- Tags: evaluate, scoring, sample-cases

### SUB-017
- Q: What must be in the repository?
- Short answer: README.md, SUBMISSION.md, LICENSE, docker-compose.yml, data/, .env.example, docs/architecture.md with a diagram, docs/load-test.md, tests/ and your source code.
- Detail: Name the repository `coday-2026-vit-stormdesk-<team-name>`, with `main` as the default branch. The README gives the Docker run steps and the demo video link. `SUBMISSION.md` follows the template in section 19: team, video, core status, stretch goals, load test summary, AI model (with both measured times), AI tools used, third-party components and licences, known issues. Use an OSI-approved licence for every dependency. MIT is recommended for your own `LICENSE`. Section 20 is the checklist, so tick it on a clean clone.
- Basis: pack
- Refs: problem-statement section 14, section 18, section 19, section 20
- Tags: layout, readme, submission-md, license

### SUB-018
- Q: What are the code freeze rules?
- Short answer: Freeze is at H+24, which is 09:15 on day 2. The judges use the last commit on `main` made at or before freeze. Do not push after it.
- Detail: They ignore a commit that you push more than 15 minutes after freeze, even if its commit time is earlier. Do not rewrite the history of the default branch after freeze, because that can disqualify the team. Keep the repository unchanged until the results. Plan the last hour: stop adding features, test the README on a clean clone, run the secrets scan, and run the real-AI storm replay and one evaluation run for the numbers in `SUBMISSION.md`.
- Basis: pack
- Refs: problem-statement section 18 (Code freeze), section 13
- Tags: code-freeze, h10, commits

### SUB-019
- Q: What do I show in the video and the live demo?
- Short answer: A video of at most 3 minutes, linked in `SUBMISSION.md`, from every team. Only the top five also give a 5-minute live demo, on their own laptop with their own AI key.
- Detail: If your team is in the top five, show at the demo on the operations screen the number of real AI requests and the time of stage 2 from your own real-AI run, and run one note recalculation (C6) with the real AI. Every team puts these numbers in `SUBMISSION.md`. The scripted tests use the mock, so the demo is where the judges check the real AI of the top five against their provider accounts. The organisers announce the time of the demos.
- Basis: pack
- Refs: problem-statement section 14 (items 5 and 8), section 15 (Real AI), section 13
- Tags: demo, video, real-ai, numbers

### SUB-020
- Q: How are results decided, and what can get a team disqualified?
- Short answer: Tests first, then four questions to the whole team. Breaking the event rules can cost points or disqualify a team.
- Detail: The four questions are about understanding the problem, the solution, the decisions and your defence of the trade-offs (cost of ownership, efficiency, maintenance, performance). Every member must be able to answer, and a smaller solution that the team can defend counts for more than a larger one it cannot. Ties: no oversell and fewer security failures first, then the earlier final commit. Rule breaches in section 17 include: copying another team's code (disqualifies both), writing application code before kickoff, a paid tool or model, extra accounts for quota, real personal data, attacking another team's application, and a key in the Git history. Judging has three rounds: automated tests pick the top ten; harder tests, code, documents and the video pick the top five; only the top five give a live demo and defence. The organisers' decision is final.
- Basis: pack
- Refs: problem-statement section 16, section 17
- Tags: judging, disqualification, rules, defence

### SUB-021
- Q: Our API paths or fields differ a little from `openapi.yaml`. Do we lose points?
- Short answer: No. List each difference in the "Judge API" section of your README. The judges map it and run the same tests.
- Detail: Follow the contract as closely as you can, because it saves the judges time. An endpoint that does not exist at all cannot be tested, so the tests that need it fail. Behaviour still counts in full: status codes, roles, idempotency and the seat checks.
- Basis: pack
- Refs: problem-statement section 10, section 19 (README template)
- Tags: openapi, contract, api, differences

### SUB-022
- Q: What topics do the judges evaluate?
- Short answer: Twenty topics, listed by name in section 16 of the problem statement. The weights and the details stay with the judges.
- Detail: The topics run from the clean start, secrets and rule correctness, through no overselling, security, the AI design and performance, to architecture, code and test quality, design thinking and creativity. Use the list as a checklist, and keep evidence for each topic in your repository and docs.
- Basis: pack
- Refs: problem-statement section 16
- Tags: judging, topics, rubric, evaluation

### SUB-023
- Q: How do we test that the screens render correctly without using an AI that reads screenshots?
- Short answer: Use text checks, for example Playwright locators and assertions on roles, text and visibility, and trust the test output.
- Detail: Check that the operations screen shows the counts, refreshes during a pass, and that the passenger view shows the right journeys, using `getByRole`, `toBeVisible` and `toHaveText`. These checks run on any model and in any test run. Do not paste screenshots into Claude Code (SET-022).
- Basis: practice
- Refs: problem-statement section 9 (N12, N13)
- Tags: ui, playwright, testing, screenshots
