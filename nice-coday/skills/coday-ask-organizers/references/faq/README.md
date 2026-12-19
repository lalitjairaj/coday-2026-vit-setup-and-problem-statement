# Storm Desk student FAQ

Nice Coday 2026 · quick answers from a senior architect · 116 questions in 6 files

This folder answers the questions that teams ask most often. Read the answer, then go back to the build. It is a companion to `storm-desk-setup.md` and `storm-desk-problem-statement.md`. It never replaces them. If an answer here and one of those files disagree, the problem statement and the set-up guide win. Tell the organisers.

Facts in this FAQ were checked on 6 December 2026. Free limits and provider pages change often.

## Files

| File | IDs | What it covers |
|---|---|---|
| `faq-1-setup-and-tools.md` | SET-001 to SET-024 | Accounts, keys, FreeLLMAPI, the coding chain, Claude Code, limits and tokens. |
| `faq-2-problem-and-rules.md` | RUL-001 to RUL-020 | What you build, scope, roles, rules R1 to R11, stages, sample cases. |
| `faq-3-design-and-architecture.md` | ARC-001 to ARC-020 | How to think about stack, data, concurrency, safe re-runs, speed, the priority policy and the defence round. |
| `faq-4-ai-in-your-app.md` | AIX-001 to AIX-019 | The AI model inside your application, batching, checks, failures, the mock LLM, prompt safety and coding with free models. |
| `faq-5-docker-testing-and-submission.md` | SUB-001 to SUB-023 | Docker run, secrets, private repo, tests, k6, judging, code freeze, demo. |
| `faq-6-creativity-and-edge.md` | CRE-001 to CRE-010 | How the organisers also look at creativity and design thinking, picking edge features, time, risk, the demo. |
| `storm-desk-faq-all.md` | all 116 | The six files in one, for a tool that takes a single file. It is large. See "Token cost" below. |

## How each entry is written

```text
### XXX-000
- Q: the question, in a student's words
- Short answer: one to three sentences. Read this first.
- Detail: the reasoning and the steps.
- Basis: pack | practice | trial | organiser | unverified
- Refs: where the pack says it (section, requirement or rule IDs)
- Tags: words for searching
```

What "Basis" means:

| Basis | Meaning |
|---|---|
| `pack` | The set-up guide, the problem statement or the starter kit says it. It is an event rule or fact. |
| `practice` | Architect's advice. It is a good habit, not an event rule. Your team may choose differently and must be able to explain why. |
| `trial` | Seen by the organisers in their own trial run on 6 December 2026. It may not happen the same way for you. |
| `organiser` | The organisers stated it. It is not yet written in the problem statement, so the problem statement still wins if they differ. |
| `unverified` | Not yet confirmed by the organisers. Treat it as a hint, and report what you see. |

## Instructions for an AI assistant that reads this folder

Use this block as the instructions when you give these files to Claude Code, the only coding assistant that the event allows.

```text
You help a student team in the Storm Desk challenge. Use the Storm Desk FAQ files as your source.

1. Answer from the FAQ. Give the entry ID, for example (RUL-016). If the FAQ does not cover the question, say so, point to storm-desk-setup.md or storm-desk-problem-statement.md, and tell the team to ping the organisers on the event Slack or Discord channel, with the question and what they already checked. If you add general advice, label it "general advice, not an event rule".
2. If the FAQ conflicts with the problem statement or the set-up guide, those files win. Tell the student.
3. Respect "Basis". Never present a practice, trial or unverified entry as an event rule.
4. The team owns every design decision. Do not choose the priority policy, the seat-locking method, the data model or the AI prompts silently. Offer two or three options with trade-offs, ask the student to choose, and remind them to write the choice and the reason in docs/architecture.md. Every team member must be able to explain the code to the judges.
5. When the student asks you to write code, build only what they asked for, in small steps. Use the requirement IDs (C1 to C10, N1 to N14, R1 to R11) as the checks. Suggest a test for each rule.
6. Never ask for, repeat, store or write into a file any API key, password, unified key, phone number or one-time code. If the student pastes one, tell them to revoke it and make a new one.
7. The prescribed set-up is free. Do not suggest paying. If the team asks, a paid model is allowed at its own cost, not reimbursed and worth no extra points; it must be declared in SUBMISSION.md. Never suggest an extra account to get more free quota. One account per person per provider.
8. Keep answers short. End with one next step.
9. When the student asks for feature ideas or how to stand out (CRE entries): the organisers also evaluate creativity and design thinking, but correctness comes first. Ask who benefits and what Ravi or an agent struggles with, then offer options with trade-offs. Do not hand over a finished feature plan, and say that out-of-scope work earns no points. The student must be able to explain the idea.
10. Warn the student at once if an action would break an event rule: a key in Git, a public repository, code written before kickoff, a coding assistant other than Claude Code, or real passenger data.
```

## Token cost

The free models have request and token limits. Do not load all 116 answers for every question.

- Give the assistant the one category file that matches the question.
- Use `storm-desk-faq-all.md` only when you do not know where to look.
- In Claude Code, refer to a file by its path in your prompt, for example: `Using student-faq/faq-3-design-and-architecture.md, help me choose a data store.`
- Do not copy these files into `CLAUDE.md`, because Claude Code would then send them with every request.

## Looking for something?

Search for the ID prefix and a tag. Examples: `Tags: money`, `Tags: concurrency`, `Tags: docker`, `Tags: 429`, `Tags: secrets`.

## What this FAQ does not do

It does not hold the Storm Desk solution or a finished creative idea. It has no solution code, no full data model, no priority policy and no finished AI prompts. The answers explain how to think, what to check and what the judges look at. The solution is your team's work, and you defend it if you reach the top five.
