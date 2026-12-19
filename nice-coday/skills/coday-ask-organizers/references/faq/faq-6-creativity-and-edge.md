# FAQ 6: Creativity, thinking and the edge over other teams (CRE-001 to CRE-010)

Read `README.md` in this folder first. "Design thinking and defence of decisions" and "Creativity and edge" are judging topics in section 16 of the problem statement. The advice in these entries is the organisers' (Basis `organiser`); the problem statement and set-up guide win where they differ.

### CRE-001
- Q: Do the judges score creativity and design thinking, or only whether the tests pass?
- Short answer: Both. The tests show that it works. The organisers also look at how creatively and how clearly the team thought about the design, and at the extra features that give a solution an edge.
- Detail: This sits on top of the four judging questions (understand the problem, the solution, the decisions, and defend the choices). A team with a correct core and a clear, original line of thinking beats a team with the same core and no visible thinking. A feature that the team cannot explain does not help. Correctness comes first: an oversold cabin or a failed start-up cannot be repaired by creativity.
- Basis: organiser
- Refs: problem-statement section 16 (judging topics 19 and 20)
- Tags: creativity, judging, edge, design-thinking

### CRE-002
- Q: How do I show my design thinking to the judges?
- Short answer: Write down the decisions, the options you considered and why you rejected them, and let every team member explain them.
- Detail: Use `docs/architecture.md`: the diagram, the data model, the stack reasons, the priority policy, the eleven design questions and what you would change with one more week. Add a short list of the real alternatives for each big choice (data store, seat step, AI role) and the reason you did not take them. Keep notes as you decide, in a few lines each, because it is hard to remember reasons at 19:00. In the document and the video, and at the demo if you are in the top five, say "we considered X, we chose Y because Z".
- Basis: organiser
- Refs: problem-statement section 14 (item 3), section 16
- Tags: thinking, architecture-doc, decisions, alternatives

### CRE-003
- Q: What counts as a good "edge" feature?
- Short answer: A feature that solves a real pain of Ravi or the agents during the storm, that you can explain, and that does not weaken the core.
- Detail: Test an idea with four questions. Who benefits, and when in the storm? What does the supervisor or agent do today without it? Can I show it working in a minute? What breaks if it fails? Good edges usually make the system more trustworthy, faster to act on, or easier to understand under pressure. A feature with no clear user is decoration. The stretch goals S1 to S11 are the organisers' own list; an in-scope extra of your own design counts the same way, if you describe it in `SUBMISSION.md` (CRE-006).
- Basis: organiser
- Refs: problem-statement section 4 (users), section 8 (stretch goals)
- Tags: edge, features, users, value

### CRE-004
- Q: How do I find an idea that other teams will not have?
- Short answer: Start from the people, not the technology. Walk through the storm night as Ravi and as an agent, and list where each of them gets stuck.
- Detail: Ask: what does the supervisor need to know in the first minute, what would an agent want to see before confirming, what could go wrong that nobody asked for, what would a nervous operations manager ask in the demo? Ideas that come from a real pain point are harder for another team to copy, because they depend on how you read the problem. The same thinking also gives you the answers to the judges' "why did you build that?". I will not hand you a finished idea, because the thinking is what is evaluated.
- Basis: organiser
- Refs: problem-statement section 1, section 4
- Tags: ideas, originality, users, empathy

### CRE-005
- Q: When should I start on extra features, and how many?
- Short answer: Only after the core is working and tested. At most two, done well.
- Detail: Aim to have C1 to C10 working in Docker by checkpoint 3, so that time remains before freeze. Time-box each extra, for example 60 to 90 minutes, and decide beforehand what you will drop if it runs over. Two goals done well count for more than five done badly (RUL-004). Write each extra into `SUBMISSION.md` under "Stretch goals and own extras": what it does, who it helps, and how to see it in under a minute. Keep a tiny test for it.
- Basis: organiser
- Refs: problem-statement section 8, section 13 (checkpoints)
- Tags: time, priorities, stretch, scope

### CRE-006
- Q: Do our own feature ideas count, or only the listed stretch goals?
- Short answer: Your own in-scope extras count like stretch goals, at most two in total with the listed ones, after the core works. Out-of-scope work earns no points. An extra counts only if `SUBMISSION.md` says what it does, which user it helps and how a judge can see it work in under a minute.
- Detail: Out of scope includes payments, refunds, manual rebooking (except stretch goal S11), real airline systems, baggage, seat maps, real SMS or email, passenger screens and APIs, mobile apps and cloud deployment. A creative idea may still fit inside scope, for example a better way to explain a decision to an agent. If you are not sure whether an idea is in scope, check section 3, and ask on the event channel before you build it, so you do not lose hours on something that earns nothing.
- Basis: pack
- Refs: problem-statement section 3 (Scope), section 8, section 19 (SUBMISSION.md)
- Tags: scope, out-of-scope, own-extras, stretch, points

### CRE-007
- Q: How do I balance creativity against the risk of breaking the core?
- Short answer: Protect the core with tests, and add extras behind a switch you can turn off.
- Detail: Your seat step, your rule check and your idempotency must not depend on the extra feature. Put each extra in its own module, with its own setting in `.env`, so you can disable it if it misbehaves before the demo. Run the sample cases and the race test after every extra. If an extra makes the 5-minute stage 1 slower or adds a failure mode, drop it. The judges prefer a smaller solution that you understand to a larger one that you cannot defend.
- Basis: organiser
- Refs: problem-statement section 16 (last paragraph), section 9 (N2, N3)
- Tags: risk, tests, feature-flag, core

### CRE-008
- Q: Can I use the AI in a creative way that still follows the rules?
- Short answer: Yes, if the AI advises and your rule engine decides. Count every AI request against the budget, and never send more personal data than needed.
- Detail: Think of where a language model is better than code: reading messy operations notes, explaining a choice in plain words, spotting an unusual pattern. Then ask: what is the worst thing it can do if it is wrong or fooled by a note, and what stops that? A creative use with a strong guard is a good sign of thinking. Remember the caps: at most 100 real AI requests per storm replay and 40 per evaluation run, and everything must work when the AI is off (AIX-003, AIX-009, AIX-013).
- Basis: organiser
- Refs: problem-statement section 6 (C2, C6, C9), section 9 (N9)
- Tags: ai, creativity, guardrails, budget

### CRE-009
- Q: How do I use the 5-minute live demo and the 3-minute video to show my edge?
- Short answer: Tell one story: the storm, the problem Ravi faces, how your system solves it, and the one thing you did that others did not.
- Detail: Only the top five give a live demo, so your video and documents must show your edge on their own. Spend most of the time on the core flow (storm in, stage 1, stage 2, agent action, passenger view). Show the real AI request count and the stage 2 time (SUB-019). Then show your edge in under a minute, with a real case. Say in one sentence why you chose it. Let different team members speak, because every member can be asked. Practise the demo twice with a timer. A calm demo of fewer things beats a rushed demo of many.
- Basis: organiser
- Refs: problem-statement section 14 (items 5 and 8), section 16
- Tags: demo, video, story, time

### CRE-010
- Q: My coding assistant offers me feature ideas. How should I use them?
- Short answer: Use them as a prompt for your own thinking. Pick, change or reject them, and write down why.
- Detail: The assistant should ask about your users and your time before it suggests anything, and should offer options with trade-offs, not a finished plan. The idea and the reasons must be yours, because every member answers the judges' questions on them. Copying another team's code disqualifies both teams. Ideas from tutorials or open-source projects need a comment that names the source. Ask yourself: could I explain this feature, its limits and its failure case without the assistant?
- Basis: organiser
- Refs: problem-statement section 17 (Originality, AI tools), section 16
- Tags: assistant, originality, ownership, ideas
