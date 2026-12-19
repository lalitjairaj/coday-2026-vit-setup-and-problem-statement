# FAQ 1: Set-up and tools (SET-001 to SET-024)

Read `README.md` in this folder first. It explains the entry format and the word "Basis".

### SET-001
- Q: Do I have to pay for anything?
- Short answer: No. The prescribed set-up is free. You may pay for a better model if you want, but that is your own cost, it is not reimbursed and it earns no extra points (SET-024).
- Detail: In the free set-up, use only free plans that do not ask for a payment card. A "limit" box that caps spending on a free key is not a charge. If a page asks for a card and you did not mean to pay, stop.
- Basis: pack
- Refs: setup-guide intro; problem-statement section 11 (Money), section 17
- Tags: money, card, free, spend

### SET-002
- Q: Which tools do I install on my laptop?
- Short answer: Git, an editor, Node.js 20 or later, Python 3.9 or later, k6, Docker, a GitHub account, and a secret scanner such as gitleaks.
- Detail: Node.js includes npm and npx. Docker means Docker Desktop on Windows or macOS, or Docker Engine with the Compose plugin on Linux, with at least 4 CPU cores and 6 GB of RAM given to Docker. Also install the runtime of the stack that your team chooses. Check each tool in a terminal: `git --version`, `node --version`, `python3 --version`, `docker compose version`, `k6 version`, `gitleaks version`. Prefer the current LTS version of Node.js.
- Basis: pack
- Refs: setup-guide sections 1 and 6
- Tags: install, node, python, docker, k6, gitleaks

### SET-003
- Q: What are npm and npx, and do I need them?
- Short answer: They come with Node.js. You need `npx` to run the FreeLLMAPI commands.
- Detail: `npx` runs a package without a permanent install. The FreeLLMAPI commands that connect Claude Code use it. If the terminal says `npx: command not found`, install Node.js (LTS) from nodejs.org, then open a new terminal window and check `npx --version`.
- Basis: trial
- Refs: setup-guide section 2
- Tags: npx, npm, node, install

### SET-004
- Q: What is FreeLLMAPI and why do we use it?
- Short answer: It is an open-source router that runs on your laptop. It puts the free tiers of many AI providers behind one local address, so Claude Code can run at no cost.
- Detail: For each request it picks a model. When a provider returns a rate-limit error (HTTP 429) or a server error, it tries the next model. It counts your use of each key. It is local and single-user, so each team member runs their own copy. Free models make more mistakes than paid ones, so read and test every change that the tool makes.
- Basis: pack
- Refs: setup-guide section 2
- Tags: freellmapi, router, claude-code

### SET-005
- Q: Should I use the desktop app or the one-line installer?
- Short answer: Either works. The desktop app is simpler, and it is the one the organisers tried.
- Detail: The desktop app for macOS and Windows comes from the Releases page of the project on GitHub. Its dashboard is at http://127.0.0.1:31415. The Windows build is not signed, so Windows may show a warning. The one-line installer needs Docker and its dashboard is at http://localhost:3001. Read the installer script before you run it, because it downloads and starts software. In the commands, replace `<dashboard>` with the address of the way you chose.
- Basis: pack
- Refs: setup-guide section 2 (Install FreeLLMAPI)
- Tags: install, dashboard, desktop-app, docker

### SET-006
- Q: In what order do I get the provider keys, and how long does it take?
- Short answer: NVIDIA, Google AI Studio, OpenRouter, Z.ai, then optionally Cloudflare. Plan about 45 minutes. Keep Groq for your application.
- Detail: Each team member does every step with their own email and phone. Create one API key per provider and keep it in a private note on your laptop, never in Git or in chat. The checklist needs at least four free providers added in FreeLLMAPI with keys that pass the test. In the organisers' trial, four providers worked: NVIDIA, Google, OpenRouter and Z.ai.
- Basis: pack
- Refs: setup-guide section 2 (Get your free provider keys), set-up checklist
- Tags: keys, providers, order, time

### SET-007
- Q: NVIDIA asks for my phone number. Is that normal?
- Short answer: Yes. NVIDIA needs phone verification for its free API.
- Detail: Create the key at build.nvidia.com, under Settings, then API Keys. The service is for prototyping and testing, which includes a hackathon. The published rate is about 40 requests a minute, with no published daily limit. NVIDIA gives the strongest free coding models in the chain, so it comes first. Do not share your phone number or the one-time code in chat or in the repository.
- Basis: pack
- Refs: setup-guide section 2, provider table, row 1
- Tags: nvidia, phone, verification

### SET-008
- Q: Google AI Studio asks me to scan a QR code with my phone. What do I do?
- Short answer: Scan it with a real phone. A desktop or an emulator cannot do the scan.
- Detail: Only some Google projects ask for the scan. Free-tier prompts to Google can be used to improve Google products, so never send private or work data. If the scan keeps failing, do not create extra accounts. Tell the organisers. You still need at least four providers, so do not skip both Google and Cloudflare.
- Basis: pack
- Refs: setup-guide section 2, provider table, row 2
- Tags: google, qr, phone

### SET-009
- Q: OpenRouter has a privacy setting and a spend question. What do I choose?
- Short answer: Turn on the free-endpoint setting. If a limit box asks for an amount, a small cap is fine, because it is a cap and not a payment.
- Detail: OpenRouter lists only models whose name ends in `:free`. The limits are 20 requests a minute and 50 a day for all free models together, so use it as a fallback. In Settings, Privacy, Data Training, turn on "Allow free endpoints that train on request data". Without it, some free models do not answer. In the organisers' trial, when OpenRouter asked about a spend limit on the key, they chose Custom and entered 1 USD. No card was added. If the page asks for a card, stop and ask.
- Basis: pack
- Refs: setup-guide section 2, provider table, row 3
- Tags: openrouter, privacy, limit, free-models

### SET-010
- Q: Cloudflare will not let me create an account. Can I skip it?
- Short answer: Yes. Cloudflare is optional. The chain works without it.
- Detail: In the organisers' trial the Cloudflare sign-up failed on 6 December, so they skipped it. It only supplies one chain position (position 9). If you still want it, the Workers AI page, then Use REST API, gives the account ID and a token. You get 10,000 free "neurons" a day. Do not create a second account to get around the problem.
- Basis: trial
- Refs: setup-guide section 2, provider table, row 5
- Tags: cloudflare, optional, skip

### SET-011
- Q: Why must I not add my Groq key to FreeLLMAPI?
- Short answer: Groq's free plan is too small for Claude Code, and the guide keeps one Groq account for your application.
- Detail: The free plan allows only 8,000 tokens a minute, and Claude Code sends large requests. Groq is fast and returns strict JSON, so it suits the AI inside your application (see AIX-001). The rule is: use different provider keys for the coding tool and for the application. Whether Groq can serve a Claude Code request at all is still an open test for the organisers.
- Basis: pack
- Refs: setup-guide sections 2 and 3; problem-statement section 17
- Tags: groq, separate-keys, application

### SET-012
- Q: Can I make several accounts to get more free quota?
- Short answer: No. It is one account per person per provider.
- Detail: Extra accounts break the event rules and the terms of the providers, and can disqualify your team. Use your teammates' own keys on their own laptops, the fallback chain, and the quota signals instead (SET-020).
- Basis: pack
- Refs: problem-statement section 17 (Money and accounts)
- Tags: accounts, rules, quota

### SET-013
- Q: Some models in the chain table are missing in my dashboard. What now?
- Short answer: Skip the missing models and keep the order of the rest.
- Detail: The guide says so directly. FreeLLMAPI's free install uses a monthly snapshot of the model catalogue, with a delay of about 30 days for new models. In the organisers' trial on 6 December, Kimi K3.1 Pro, Gemini 4 Hydrogen and Particle were missing, and the other models were present. Your chain will then have fewer than 13 models. That is acceptable.
- Basis: trial
- Refs: setup-guide section 2 (Set the coding models)
- Tags: models, missing, chain, catalog

### SET-014
- Q: I cannot find a model when I add it to the chain.
- Short answer: Turn off the Tools filter, add the model, then put it in the right place.
- Detail: The Tools filter shows only models that have the tool-call tag. In the trial it hid MiniMax M3.1 Flash and both Gemma 4 models. Some models have two providers (for example Nemotron). Enable the NVIDIA copy. Dragging does not work while a search or filter is on, or while the list is sorted by the On column. Clear them before you reorder.
- Basis: trial
- Refs: setup-guide section 2, "Steps in the dashboard"
- Tags: chain, tools-filter, drag, order

### SET-015
- Q: What does the chain do, and why the Manual strategy and that order?
- Short answer: The chain is an ordered list. FreeLLMAPI tries the first model, and when it hits a limit it moves down. Manual means it follows your order.
- Detail: NVIDIA is first because it gives most of your free requests, but it publishes no limit. The Google models at the end are safety nets, with about 6,000 requests during the event. They are weaker, so give them small tasks. After you build the chain, select Activate. Then check **Recent calls** to see that a model from your chain answered.
- Basis: pack
- Refs: setup-guide section 2, chain table and steps
- Tags: chain, manual, fallback, activate

### SET-016
- Q: Where is the unified key, and how do I keep it safe?
- Short answer: On the Keys page, in the "Unified API key" tab. Treat it like a password.
- Detail: In the trial, a model's detail page also showed the key. Do not screen-share or screenshot those pages. Never paste it in chat, in the repository or in a file that you commit. Put it in the environment of your terminal: `export FREELLMAPI_API_KEY=<unified-key>`. If it is exposed, regenerate it on the same page.
- Basis: trial
- Refs: setup-guide section 2 (Connect Claude Code)
- Tags: unified-key, secrets, security

### SET-017
- Q: How do I connect Claude Code without changing my normal Claude Code setup?
- Short answer: Use `npx freellmapi launch --url <dashboard> --model auto:coding`. It writes no settings file.
- Detail: `setup-claude` backs up your Claude Code settings and then points Claude Code at the chain, so it changes your normal setup. Run it with `--dry-run` first to see the change. If you want a fully separate profile, start Claude Code with its own `CLAUDE_CONFIG_DIR` folder and clear any `ANTHROPIC_*` variables first. If `auto:coding` is rejected, use `--model auto`, which uses the chain you activated.
- Basis: pack
- Refs: setup-guide section 2 (Connect Claude Code to FreeLLMAPI)
- Tags: claude-code, launch, setup-claude, config

### SET-018
- Q: How do I check which model answered, and what should `/model` show?
- Short answer: Open Analytics, then Recent calls. `/model` should list `auto:coding`. Do not pick the "Fable" entry.
- Detail: Recent calls shows the provider, the model, the status and the time of each call. `auto:coding` is the name of your chain, not a model. In the trial, `/model` showed a default of `auto:coding[1m]`, three slots (Opus, Sonnet, Haiku) all set to `auto:coding`, an entry "Fable" and three "From gateway" entries. Fable is Anthropic's own paid model, and choosing it breaks the spend rule. Leave the default selected. What `/status` shows has not been confirmed yet.
- Basis: trial
- Refs: setup-guide section 2 ("Check that it works")
- Tags: model, status, recent-calls, fable, auto-coding

### SET-019
- Q: My first request failed with "400 Bad Request", and then another model answered. Is something wrong?
- Short answer: Probably not. The chain did its job. Report it if one model fails every time.
- Detail: In the trial, Claude Code requests failed on MiniMax M3.1 Flash (400 after 0.3 s) and GLM 5.3 Flash (400 after about 53 s), and then Nemotron 3 Ultra answered in about 2 s. A plain "Say hello" in the FreeLLMAPI Playground worked on both models, so the keys were good. The cause is not proven. GLM 5.3 Flash was also slow, about 66 s for one line. If a model keeps failing, tell your mentor and the organisers. Tool use, such as creating a file, through the chain was not yet confirmed at the time of writing.
- Basis: trial
- Refs: setup-guide section 2
- Tags: 400, bad-request, fallback, glm, minimax, errors

### SET-020
- Q: Where do I see my consumption, and when do the limits reset?
- Short answer: In the dashboard, Analytics and the Keys page, Quota signals tab. Most providers reset at 00:00 UTC (05:30 IST). Google resets at midnight Pacific time (13:30 IST).
- Detail: Quota signals show the remaining requests and the reset time for each key. Check it before a long task. A dollar figure in a Claude Code status bar or plugin is Claude Code's own estimate and is almost certainly not a real charge on free providers. Check the provider dashboards if you are unsure.
- Basis: pack
- Refs: setup-guide section 2 ("Get the most out of the free models")
- Tags: quota, limits, reset, analytics, cost

### SET-021
- Q: How do I save tokens when I code with the free models?
- Short answer: Make fewer and smaller requests. Switching models does not save anything.
- Detail: Every `auto:coding` entry in `/model` goes to the same chain. Claude Code resends the whole conversation with each request, so long sessions cost more. Use `/clear` between unrelated tasks and `/compact` when a long session must continue. Name the file and the change in your prompt. Work in small steps, and run your tests after each change. In FreeLLMAPI Settings you can turn on Prompt compression in `lossless` mode. Start large tasks early in your day, because the best models can reach their limits late.
- Basis: practice
- Refs: setup-guide section 2 ("Get the most out of the free models")
- Tags: tokens, clear, compact, limits, small-tasks

### SET-022
- Q: Claude Code keeps failing with "429 All vision-capable models are rate-limited". What is wrong?
- Short answer: You pasted a screenshot or image into the conversation. Run `/clear` (or start a new session) and paste the error text instead.
- Detail: Only a few free models read images. Once an image is in the conversation, every later request carries it, so FreeLLMAPI sends each request only to those few models, and they soon hit their limits. Using Playwright or a new prompt does not help while the old image is still in the history. `/clear` removes it; your files stay. Test screens with text checks (SUB-023), not screenshots.
- Basis: trial
- Refs: setup-guide section 2 ("Get the most out of the free models")
- Tags: 429, vision, screenshot, image, clear

### SET-023
- Q: Can I use Claude Code plugins such as Ponytail?
- Short answer: Yes. Open-source Claude Code plugins are allowed. The organisers vouch only for their own nice-coday plugin and for Ponytail; any other plugin is at your own risk.
- Detail: Ponytail makes Claude write the smallest complete change and say what it skipped, which saves tokens and gives code you can explain. Install it in Claude Code with `/plugin marketplace add DietrichGebert/ponytail` and `/plugin install ponytail@ponytail`, then turn it on with `/ponytail`. Turn off its ledger option, which writes to your home folder. A plugin runs code in your session, so read what another plugin does before you install it. List every plugin in `SUBMISSION.md` under "AI tools used".
- Basis: pack
- Refs: problem-statement section 11 (Coding tool), section 17 (AI tools); setup-guide section 2 (Optional: plugins)
- Tags: plugins, ponytail, claude-code, open-source

### SET-024
- Q: Can we use a paid frontier model instead of the free ones?
- Short answer: Yes, at your own cost. The organisers do not reimburse it, and a paid model earns no extra points.
- Detail: This applies to the model behind Claude Code and to the AI inside your application. Claude Code stays the coding tool. Declare the model and whether it is paid in `SUBMISSION.md`. The judges score your solution and your understanding, not the strength of your tool. The request caps (100 per storm replay, 40 per evaluation run) still apply to your application, and the judges' tests still run in mock mode. Do not create extra accounts to get more free quota.
- Basis: pack
- Refs: problem-statement section 11 (Money, Coding tool), section 17
- Tags: paid, frontier-model, cost, reimbursement
