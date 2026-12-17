# Storm Desk: set-up guide for teams

Nice Kode 2026

This guide tells you how to prepare your laptop, your free accounts and your tools before the event. The problem itself is in `storm-desk-problem-statement.md`, which the organisers publish separately.

The prescribed set-up costs nothing. Use only free plans that do not ask for a payment card. A team may pay for a better model at its own cost; the organisers do not reimburse it.

Do every step in sections 1 to 6 before event day. Each team member does every step. Do section 7 on event day.

## 1. What you need on your laptop

| Tool | Why you need it |
|---|---|
| Git | To work in your team repository. |
| A code editor | Any editor. |
| Node.js 20 or later | FreeLLMAPI and Claude Code need it. |
| Python 3.9 or later | The starter-kit tools (data generator, mock LLM, case scorer) are Python scripts with no extra packages. |
| k6 | The load-test tool that the judges also use. It is free. Install it from https://k6.io. |
| Docker Desktop (Windows, macOS) or Docker Engine with the Compose plugin (Linux) | Required. Your application runs in Docker, and so do the judges' tests. Check that `docker --version` and `docker compose version` work. In Docker's settings, give it at least 4 CPU cores and 6 GB of RAM, as the judges do. |
| A GitHub account | You submit your code through GitHub. Send your username to the organisers. |

Install also the runtime and tools of the stack that your team chooses. The organisers do not recommend a stack.

## 2. The coding tool: Claude Code on FreeLLMAPI

Every team writes its code with Claude Code. Claude Code runs on FreeLLMAPI, so that you can use free AI models and spend nothing.

### What FreeLLMAPI is

FreeLLMAPI is an open-source router (MIT licence) that you run on your own laptop. It combines the free tiers of many AI providers behind one local endpoint. For each request it picks a model. When a provider returns a rate-limit error (HTTP 429) or a server error, it tries the next model. It counts your use of each key against the free-tier limits of that provider.

Know these facts before you start:

- FreeLLMAPI is local and single-user. Each team member runs an own copy on an own laptop.
- Claude Code shows Claude model names, but with FreeLLMAPI a free model from your pool writes the answer. Free models make more mistakes than paid models. Read and test every change that the tool makes.
- You are responsible for following the terms of each AI provider that you add.
- Project page: https://github.com/tashfeenahmed/freellmapi

### Install FreeLLMAPI

Use one of these two ways:

1. **Desktop app** for macOS or Windows, from the Releases page of the project on GitHub. The Windows build is not signed, so Windows may show a warning. The dashboard address is http://127.0.0.1:31415.
2. **One-line installer (needs Docker).** Read the script before you run it, because it downloads and starts software on your laptop. The dashboard address is http://localhost:3001.

   ```bash
   curl -fsSL https://freellmapi.co/install.sh | bash
   ```

In the steps below, `<dashboard>` means the dashboard address of the way that you used.

### Get your free provider keys

Plan about 45 minutes for this step. Each team member does it with their own email address and phone.

The table lists the providers that gave a free API with no payment card on 4 December 2026. Do them in this order. For each provider: sign up, create one API key, and copy the key into a private note on your laptop.

| Order | Provider | Where to get the key | What to know |
|---|---|---|---|
| 1 | NVIDIA NIM | https://build.nvidia.com, then Settings, then API Keys | Needs phone verification. For prototyping and testing, which includes a hackathon. About 40 requests a minute. No published daily limit. This provider gives the strongest free coding models. |
| 2 | Google AI Studio | https://aistudio.google.com/apikey | Some projects ask you to scan a QR code with a phone. A desktop or an emulator cannot do the scan. Free-tier prompts can be used to improve Google products. |
| 3 | OpenRouter | https://openrouter.ai/settings/keys | Only models whose name ends in `:free`. 20 requests a minute and 50 a day for all free models together. In **Settings, Privacy, Data Training**, turn on **Allow free endpoints that train on request data**, or some free models do not answer. |
| 4 | Z.ai | https://z.ai/manage-apikey/apikey-list | The GLM Flash models are free. Usually one request at a time. |
| 5 | Cloudflare Workers AI | https://dash.cloudflare.com, then My Profile, then API Tokens | Note your account ID too. 10,000 free "neurons" (Cloudflare's compute unit) a day. |
| 6 | Groq | https://console.groq.com/keys | Very fast and returns strict JSON, but the free plan allows only 8,000 tokens a minute. That is too small for Claude Code. Keep Groq for your application (section 3). |

Do not spend time on these providers. On 4 December 2026 they had no free API with no card, or FreeLLMAPI no longer supports them:

- Cerebras needs a card.
- Mistral's free mode has no API use.
- GitHub Models closed in July 2026.
- Hugging Face, Chutes and Together AI have no free API use.
- SambaNova: FreeLLMAPI dropped it in June 2026.
- Cohere gives only 1,000 calls a month.

**How much you get in total.** From the published limits, one person gets about 5 to 15 million tokens a day. A team of three gets about 15 to 45 million, plus NVIDIA. The FreeLLMAPI project quotes about 10 billion tokens a month across its 87 providers. For a team of three, that is about 1 billion tokens a day. You get that only if every provider works for you. Treat that number as a ceiling, not a promise.

**Rules for accounts.**
- Create one account for each person with each provider. Do not create extra accounts to get more free quota. That breaks the event rules and the terms of the providers.
- Keep one provider account aside for your application (section 3). Do not add that account's key to FreeLLMAPI.
- Free limits change often. The organisers check this guide again one day before the event.

### Add the keys to FreeLLMAPI

1. Open the dashboard at `<dashboard>`.
2. Open the **Keys** page. Add the key of each provider. For Cloudflare, enter the account ID and the token in their two fields.
3. Use the test button for each key. Remove a key that fails.
4. Do not add the key that you keep for your application.

### Set the coding models (copy this)

Claude Code works best with large models that can call tools and read long files. Make one ordered list of models, called a chain. FreeLLMAPI then tries the best free coding model first. When that model reaches its limit, FreeLLMAPI moves down the list.

Use this order. The model names are exact. All of them were free and supported tool calls on 4 December 2026.

| Order | Provider | Model | Why it is in the list |
|---|---|---|---|
| 1 | NVIDIA | `moonshotai/kimi-k3.1-pro` | Strong coding model, 1 million tokens of context. |
| 2 | NVIDIA | `minimaxai/minimax-m3.1-flash` | Strong coding model, long context. |
| 3 | NVIDIA | `z-ai/glm-5.3-flash` | Fast model with tool calls, 1 million tokens of context. |
| 4 | Google | `gemini-4-hydrogen` | Google's free model for coding and agent work. |
| 5 | NVIDIA | `nvidia/nemotron-3-ultra-550b-a55b` | Large model, 1 million tokens of context. |
| 6 | Google | `gemini-3.8-flash` | Second Google model. |
| 7 | OpenRouter | `particle-ai/particle-1:free` | Agentic coding model. Only 50 requests a day, so it is low in the list. |
| 8 | Z.ai | `glm-4.7-flash` | Free model. One request at a time. |
| 9 | Cloudflare | `@cf/zai-org/glm-4.7-flash` | Uses the fewest neurons of the Cloudflare models. |
| 10 | Google | `gemma-4-31b-it` | Safety net. Smaller model, but about 1,000 requests a day. |
| 11 | Google | `gemma-4-26b-a4b-it` | Safety net. Fast, about 1,000 requests a day. |
| 12 | Google | `gemini-3.5-flash-lite` | Safety net. About 500 requests a day. |
| 13 | Google | `gemini-3.1-flash-lite` | Last fallback. About 500 requests a day. |

If a model in the table is no longer in your dashboard, skip it and keep the order of the others.

Why the list has 13 models: NVIDIA (positions 1 to 5) gives most of your free requests, but NVIDIA publishes no limit. If NVIDIA blocks you, positions 4 and 6 to 9 give only about 200 requests for each person, which is about one hour of work. The four Google models at the end (positions 10 to 13) add about 6,000 requests during the event. They are weaker, so give them small tasks.

Steps in the dashboard:

1. Open **Models**, then **Chat**, then **Fallback chains**.
2. Type the name `coding`. Select **Start empty**, then **Create**.
3. Turn on the **Tools** filter, so that the list shows only models that can call tools.
4. Add all 13 models from the table to the chain, including the fallbacks at positions 10 to 13.
5. Select the **Manual** strategy. Drag the models into the order of the table. Save.
6. Check that the chain shows 13 models (fewer if a model was missing from your dashboard), with the four Google fallbacks at the bottom.
7. Select **Activate**.
8. Copy the **unified key** from the top of the **Keys** page.

### OpenRouter free models (reference)

OpenRouter listed these free models on 4 December 2026. Your 50 free requests a day are shared by all of them, so use OpenRouter as a fallback, not as your main provider. Speed and response time are a snapshot from that day and change hour by hour.

| Model | Good for | Context | Tool calls / JSON | Speed | Response time | Available last day |
|---|---|---|---|---|---|---|
| `particle-ai/particle-1:free` | Coding agent | 1M | Tool calls, JSON schema | 32 tokens/s | 6.0 s | 99.9 %, but only 52 % over 3 days |
| `recursive/flint-v1.1:free` | Coding agent (new on 2 December) | 262K | Tool calls, JSON | 26 tokens/s | 0.9 s | 100 % |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | Coding agent, large model | 1M | Tool calls | 35 tokens/s | 1.5 s | 96.1 % |
| `nvidia/nemotron-3.5-super-vl:free` | Coding agent and application JSON, reads images | 1M | Tool calls, JSON schema | 90 tokens/s | 1.4 s | 100 % |
| `baidu/ernie-5.5-flash-preview:free` | Application JSON (preview model) | 1M | Tool calls, JSON schema | 87 tokens/s | 2.0 s | 100 % |
| `nvidia/nemotron-3.5-lightning:free` | Fast application calls | 1M | Tool calls | 97 tokens/s | 0.6 s | 100 % |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | Small, fast tasks | 256K | Tool calls | 86 tokens/s | 0.6 s | 100 % |
| `google/gemma-4-26b-a4b-it:free` | General tasks | 262K | Tool calls, JSON | 40 tokens/s | 0.9 s | 100 % |
| `google/gemma-4-31b-it:free` | General tasks | 262K | Tool calls, JSON | 29 tokens/s | 1.3 s | 100 % |

"JSON schema" means the model can follow a JSON schema that you send. "JSON" means it returns valid JSON, but your code must check the fields.

Do not use these: `scaledown/toolcall:free` (available only 73 % of the last day, 6 s response time), `liquid/lfm-3-1.7b:free` (very small model, 8,192 tokens of output at most), the `google/lyria` models (they make music), and `openrouter/free` (it picks a free model at random, so your results change from call to call).

### Connect Claude Code to FreeLLMAPI

Install Claude Code with its official installation instructions. Check that `claude --version` works. Then run these commands. Replace `<unified-key>` and `<dashboard>`.

```bash
export FREELLMAPI_API_KEY=<unified-key>
```

Preview the change first. The command shows the change and writes nothing:

```bash
npx freellmapi setup-claude --url <dashboard> --model auto:coding --dry-run
```

Then apply it:

```bash
npx freellmapi setup-claude --url <dashboard> --model auto:coding
```

The command makes a backup of your Claude Code settings, then points Claude Code at your `coding` chain. Start Claude Code with `claude`.

As another option, start Claude Code through FreeLLMAPI each time. This writes no settings file:

```bash
npx freellmapi launch --url <dashboard> --model auto:coding
```

If a command does not accept `auto:coding`, use `--model auto`. `auto` uses the chain that you activated.

**Check that it works.** Send one short prompt in Claude Code. Then open **Analytics**, then **Recent calls**, in the dashboard. It shows which provider and model answered. If the answer came from a model that is not in your chain, check steps 6 and 7 above.

### Get the most out of the free models

- **Watch your limits.** The **Keys** page has a **Quota signals** tab with the remaining requests and the reset time for each key. Check it before a long task.
- **Give small tasks.** Ask for one change in named files at a time. Free models do better with short, clear tasks, and small tasks use fewer tokens.
- **Review and test.** Run your tests after every change that the tool makes.
- **Plan for limits.** When the tool stops on a rate limit, change to another task, or let a teammate continue on their own laptop.
- **Start large tasks early.** Most providers reset their daily limits at 00:00 UTC (05:30 IST). Google resets at midnight Pacific time (13:30 IST). The best models can reach their limits late in the day.
- **Optional:** in **Settings**, turn on **Prompt compression** in `lossless` mode. It makes requests smaller.
- **Clear often.** Claude Code resends the whole conversation each time. Use `/clear` between unrelated tasks and `/compact` when a long task must go on. Switching between the `auto:coding` entries in `/model` saves nothing, because they all use the same chain. Do not pick "Fable": it is Anthropic's paid model.
- **Do not paste screenshots.** Only a few free models read images. One pasted image stays in the conversation, and from then on every request goes only to those models and soon fails with `429 All vision-capable models are rate-limited`. Paste the error text instead. If it happens, run `/clear`. Test your screens with text checks (for example Playwright locators), not screenshots.
- **See what answered.** `auto:coding` is the name of your chain, not a model. **Analytics**, then **Recent calls**, shows which model answered each request.

### Optional: plugins

Open-source Claude Code plugins are allowed. The organisers vouch only for their own **nice-coday** plugin (in the participant kit) and for **Ponytail** (GitHub `DietrichGebert/ponytail`), which makes Claude write the smallest complete change and say what it skipped. In Claude Code run `/plugin marketplace add DietrichGebert/ponytail`, then `/plugin install ponytail@ponytail`, then `/ponytail` to turn it on. Turn off its ledger option, which writes to your home folder. You use any other plugin at your own risk. List every plugin in `SUBMISSION.md`.

## 3. The AI model inside your application

Your application also uses an AI model. Your team chooses the provider and the model. The rules are:

- A free tier or a model that you run at no cost is the default. A paid model is allowed at your own cost.
- Call it through an OpenAI-compatible chat completions API, with `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` in `.env`.
- It returns structured output, for example JSON.
- It is fast enough for the time targets in the problem statement: stage 2 within 30 minutes and one evaluation run within 15 minutes.
- Your rebooking pass uses at most 100 real AI requests for each storm replay. One evaluation run of about 250 sample cases uses at most 40 real AI requests.
- Free tiers have rate limits. Expect HTTP 429 and handle it.

These free models suit an application that sends batches and needs JSON back. They are options, not a requirement. You can choose any free model.

| Provider | Model | Strengths | Limits to plan for |
|---|---|---|---|
| Groq | `openai/gpt-oss-20b` | About 1,000 tokens a second. Strict JSON schema output. | 30 requests a minute, 1,000 a day, 8,000 tokens a minute, 200,000 tokens a day. |
| Groq | `openai/gpt-oss-120b` | Larger model, about 500 tokens a second. Strict JSON schema output. | Same limits as above. |
| Google | `gemini-3.5-flash-lite` | JSON schema output, 1 million tokens of context. Google says to check the values in the JSON. | Shown in Google AI Studio after sign-in. |
| NVIDIA | `nvidia/nemotron-3.5-lightning-30b-a3b` | NVIDIA's fastest model in this size, with structured output. It is a preview model. | About 40 requests a minute. Test JSON mode before you depend on it. |
| OpenRouter | `nvidia/nemotron-3.5-super-vl:free` | Structured output, 1 million tokens of context. | 50 requests a day. |

Do not point your application at FreeLLMAPI. It is a local, single-user tool for your coding. Give your application its own key from an account that is not in FreeLLMAPI. Keep that key in your own `.env`, and keep `.env` out of Git. The judges run your application with the mock LLM and need no key. If your team is in the top five, you show the real AI at the live demo, on your own laptop.

Use the mock LLM from the starter kit for development and load tests (see section 5). Keep your real AI requests for functional tests and the demo.

## 4. Running your application with Docker

This event has no public URL and no cloud host. The judges start your application on their own machine with Docker and run their tests against it. The full rule is requirement C10 in the problem statement.

What the judges do with your repository:

1. Clone it at the freeze commit.
2. Run `cp .env.example .env`.
3. Run `docker compose up --build`.
4. Run the judge scripts against `http://localhost:8080`, with `LLM_MODE=mock`.

What this means for you:

- Put everything in the Compose file: your application, its data store and the mock LLM. Do not rely on a database, runtime or tool that is installed on your laptop.
- The mock LLM from the starter kit has a `Dockerfile`. Run it as a Compose service, and point your application at it by service name, for example `http://mock-llm:8090/v1`. Pass the setting `MOCK_LLM_MODE` to that service, so that the judges can start it in faulty mode.
- Keep the first build under 10 minutes. Use small base images, and do not download large files during the build.
- Keep the whole stack within 4 CPU cores and 6 GB of RAM. Test with Docker set to those limits.
- Keep the starter-kit files in `data/` in your repository. The judges may replace them with files from another seed.
- Do not commit `.env`. List every setting in `.env.example`, with no secret values.
- Test your README on a clean clone before code freeze, on a laptop that has only Docker.

You do not need a hosting account. Do not create one for this event.

## 5. The starter kit

The organisers release the starter kit at kickoff. It holds data and tools, and no application code.

| Item | What it is |
|---|---|
| `data/` | Airports, flights, bookings, the storm event, 20 sample PNRs and 40 sample operations notes. |
| `generator/generate.py` | Builds the data from a seed. The judges can use another seed. |
| `openapi.yaml` | The judge API contract with the exact fields. |
| `mock-llm/` | A mock AI server. It costs nothing and needs no key. It has a faulty mode. |
| `load/storm-desk.js` | The k6 load-test script. |
| `sample-cases.json`, `sample-cases.csv` | 200 rebooking cases with expected results. |
| `evaluate_cases.py` | Scores your results for the sample cases. |

Commands that you will use:

```bash
python3 generator/generate.py --seed 2026 --out data/
```

```bash
python3 mock-llm/server.py
```

The mock LLM listens on `http://127.0.0.1:8090/v1`. It accepts any API key and the model name `mock-free:free`. `mock-llm/README.md` explains what it answers and how to simulate rate limits and errors. In Docker Compose, build `mock-llm/Dockerfile` as a service (see section 4).

```bash
python3 evaluate_cases.py sample-cases.json results.json
```

```bash
k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=... -e AGENT_PASS=... -e SCENARIO=mix load/storm-desk.js
```

## 6. Secrets and your repository

- Install a secret scanner before your first commit, for example gitleaks. The judges scan your full Git history. A key or a password anywhere in the history costs points.
- Keep every key and password in your `.env` file, which you do not commit, never in the code. Add `.env` to `.gitignore`.
- List the name of every setting, with no value, in `.env.example`.
- Make your team repository private. People often paste AI keys into code by mistake, and a private repository limits the damage. It does not replace the steps above: the judges still scan the history, and a key that you committed once is leaked. Revoke it and create a new one.

## 7. On event day, in the first hour

1. Test that Claude Code answers on the venue network, before the build starts.
2. Create the team repository. Name it `coday-2026-vit-stormdesk-<team-name>`. Make it **private**. Use `main` as the default branch.
3. Add your teammates and the organisers as collaborators. The organisers announce their GitHub usernames at kickoff.
4. Download the starter kit.
5. Start the mock LLM.
6. Make a "hello world" service with a health endpoint. Start it with `docker compose up` and open `http://localhost:8080`.

## Set-up checklist

- [ ] Git, an editor, Node.js 20, Python 3.9, k6 and Docker are installed, and `docker compose version` works.
- [ ] FreeLLMAPI runs, and its dashboard opens.
- [ ] At least four free providers from the table are added in FreeLLMAPI, and their keys pass the test.
- [ ] The `coding` chain exists, is active, and has the models in the order of the table.
- [ ] Claude Code answers through FreeLLMAPI, and **Recent calls** shows a model from your chain.
- [ ] Your team chose the AI model for its application and has one key for it, outside FreeLLMAPI.
- [ ] A small test project starts with `docker compose up` on every team laptop, with Docker set to 4 CPU cores and 6 GB of RAM.
- [ ] A secret scanner is installed.
- [ ] Your GitHub username is with the organisers.
