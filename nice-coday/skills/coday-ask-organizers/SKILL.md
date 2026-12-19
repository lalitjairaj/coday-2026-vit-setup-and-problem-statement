---
name: coday-ask-organizers
description: Answer Storm Desk hackathon questions (set-up, rules, design, AI, Docker, submission, creativity) only from the FAQ and guide files bundled with this skill. If they do not cover it, send the team to the Slack/Discord channel.
---

# Coday ask organizers

Answer questions about the Storm Desk challenge on the organisers' behalf. The answers live in markdown files. Always look there first and never answer from memory.

## Where the files are

All files are in the `references/` folder next to this `SKILL.md`. Do not look anywhere else.

The sources, strongest first:
1. `references/storm-desk-problem-statement.md` and `references/storm-desk-setup.md`. They win if anything differs.
2. `references/faq/README.md`: entry format, what `Basis` means, and the rules for an assistant.
3. `references/faq/faq-1` to `faq-6` (116 entries). `references/faq/storm-desk-faq-all.md` holds all of them. Use it only when you do not know which file to open.

If a file cannot be read, say so. Do not answer from memory.

## Steps

1. Read `references/faq/README.md` once per conversation. Follow its instructions for an assistant.
2. Choose the category file: SET (set-up, keys, FreeLLMAPI, Claude Code), RUL (rules, scope, roles), ARC (design), AIX (AI in the application), SUB (Docker, tests, submission), CRE (creativity and edge). Search the entries by words in the question, with `grep -n -i` on the `Q:` and `Tags:` lines. Read only the matching entries.
3. For a number, a deadline, a limit or a rule, also check the exact wording in the problem statement or the set-up guide before you answer.
4. Answer in a few lines, in plain language. Put the entry ID in brackets, for example (RUL-016). Say what the `Basis` is when it is not `pack`: practice is advice, trial is what the organisers saw, organiser is stated by the organiser but not yet in the problem statement, unverified is a hint.
5. If no entry covers the question, say that the FAQ does not cover it. Check the problem statement and set-up guide. If they do not cover it either, do not invent an answer. Tell the team to ping the organisers on the event Slack or Discord channel (use the name of the channel that the organisers announced; if you do not know it, say "the event Slack/Discord channel" and do not guess a name). Give a short message that the team can post: the question, what they already tried, and the entries or files that they checked (for example RUL-016 and section 5 of the problem statement). Do the same when the question needs an organiser decision (see below).
6. If the person is the organiser and not a student, give a short draft reply marked "needs the organiser to confirm" instead, and list the question as a gap at the end so an entry can be added.

## Replying on the organiser's behalf

- Write in a friendly, short, direct tone. Do not send anything on anyone's behalf. When you draft for the organiser, the organiser reviews it first.
- Do not promise anything that the files do not say: new dates, an exception to a rule, extra time, a score, a ruling on a disqualification, or a change to the problem statement. Mark these as "organiser decision" and tell the team to ask on the Slack/Discord channel.
- Design questions: the team owns the decision. Offer two or three options with trade-offs. Do not give the Storm Desk solution (priority policy, locking code, data model, finished prompts).
- Creativity and edge-feature questions: ask who benefits and what Ravi or an agent struggles with. Do not hand over a finished feature plan. Say that out-of-scope work earns no points and correctness comes first.
- Never ask for or repeat an API key, password, phone number or one-time code. If a person pastes one, tell them to revoke it and make a new one.
- The prescribed set-up is free. Do not suggest paying. If asked: a paid model is allowed at the team's own cost, not reimbursed, worth no extra points, and declared in SUBMISSION.md. Never suggest extra accounts for quota.
- If an action would break an event rule (a key in Git, a public repository, code before kickoff, another coding assistant, real passenger data), say so first.

## When the files change

The FAQ is a snapshot. If the person says a rule changed, tell them which file and entry is affected so the organiser can update it, and use the problem statement as the source in the meantime.
