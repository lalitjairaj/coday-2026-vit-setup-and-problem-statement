# FAQ 2: The problem, the rules and the scope (RUL-001 to RUL-020)

Read `README.md` in this folder first. The exact wording of every rule is in `storm-desk-problem-statement.md`. Use these answers to find your way, then check the rule itself.

### RUL-001
- Q: In a few lines, what am I building?
- Short answer: A system for the fictional airline Nimbus Air that rebooks about 22,000 travellers after a storm closes Heathrow runways, while many agents change bookings at the same time.
- Detail: Operations confirm about 140 cancelled flights (the starter-kit `storm.json` lists 143). The system rebooks every affected booking by rules R1 to R11, gives a safe seat within 5 minutes (stage 1), then uses AI to find better seats within 30 minutes (stage 2). It must never sell a seat twice, must keep passenger data private, uses only a small free AI budget, and runs locally in Docker. All data is synthetic.
- Basis: pack
- Refs: problem-statement sections 1 and 2
- Tags: overview, goal, storm

### RUL-002
- Q: What do I have to deliver at minimum?
- Short answer: All ten core requirements, C1 to C10. A complete and correct core is worth more than a partial core with many stretch goals.
- Detail: C1 disruption intake. C2 two-stage rebooking. C3 no overselling. C4 agent actions. C5 idempotent changes. C6 notes and recalculation. C7 operations summary and passenger view. C8 security. C9 mock LLM mode and graceful AI failure. C10 local Docker run. As an architect I would get C3 (correctness under concurrency) and C2 stage 1 right first, because the other requirements depend on them.
- Basis: pack
- Refs: problem-statement section 6
- Tags: core, requirements, priorities

### RUL-003
- Q: What is out of scope?
- Short answer: Payments and refunds, manual rebooking onto any flight, real airline systems, crew and aircraft, journeys with more than two flights, baggage, seat maps, real SMS or email, passenger screens and APIs, native mobile apps, other languages, and cloud deployment.
- Detail: Work on out-of-scope items earns no points. Bookings come from the starter kit, so you do not build screens to create or edit bookings by hand. Payments and manual rebooking appear only as stretch goal S11.
- Basis: pack
- Refs: problem-statement section 3
- Tags: scope, out-of-scope, points

### RUL-004
- Q: Which stretch goals are worth trying?
- Short answer: Only after the core works, and at most two. Two goals done well count for more than five done badly.
- Detail: The goals are S1 overnight care, S2 AI provider failover, S3 AI cost control, S4 notifications, S5 second disruption, S6 guardrail tests, S7 compare two passengers, S8 observability, S9 assistant for agents, S10 voluntary moves, S11 manual rebooking and refunds. My view: S6 and S3 are cheap and they strengthen the core (prompt safety and the request budget). S2 is useful because free tiers hit rate limits. S9, S10 and S11 are large, so attempt them only with a solid core and spare time.
- Basis: practice
- Refs: problem-statement section 8
- Tags: stretch, priorities, s1-s11

### RUL-005
- Q: Who are the users, and what is the difference between AGENT and SUPERVISOR?
- Short answer: Ravi, the operations supervisor (SUPERVISOR), and about 50 airline agents working at the same time (AGENT).
- Detail: Both sign in with a staff account on the operations dashboard. The supervisor cancels flights or loads the storm, starts the pass, watches progress, adds notes, resets data and runs evaluations. An agent finds a passenger, sees the new journey and the reason, and confirms option 1 or selects option 2 or 3. An agent token must get 403 on reset, disruptions, notes and evaluate. No token or a wrong token gets 401. There are no passenger screens and no passenger API.
- Basis: pack
- Refs: problem-statement sections 4 and 6 (C4, C8); openapi.yaml
- Tags: roles, agent, supervisor, auth

### RUL-006
- Q: Which travellers count as "affected"?
- Short answer: Every traveller whose journey includes a cancelled flight, including travellers whose other flight still operates.
- Detail: A flight that departs from or arrives at LHR from 18:00 up to, but not including, 21:00 is cancelled. A flight that arrived before 18:00 counts as flown. Never hard-code flight IDs or PNRs, because the judges may send a different storm list or use another data seed. An unknown flight ID must return 400 and change nothing. Sending the same disruption twice must create no duplicate work.
- Basis: pack
- Refs: problem-statement section 6 (C1), section 5 (R1), section 12
- Tags: affected, cancellation, closure, hard-code

### RUL-007
- Q: Rule R1: what is the "current airport" and the "same journey"?
- Short answer: The current airport is the origin of the first flight the traveller has not flown. The new journey must reach the same final destination.
- Detail: An alternative is a direct flight or two flights with one connection at LHR. Journeys with more than two flights are out of scope. The categories E (stranded at LHR) and J (inbound to LHR) in the sample cases test this rule.
- Basis: pack
- Refs: problem-statement section 5 (R1); sample cases E and J
- Tags: r1, journey, current-airport

### RUL-008
- Q: Rule R2: how do I read the time window?
- Short answer: The first flight of the alternative departs after 21:00 on the storm day, and no more than 24 hours after the original departure of the first flight not yet flown.
- Detail: Boundaries matter here. The sample category K_edge tests 17:59 and 18:00, 21:00 and 21:05, exactly 24 hours, the exact minimum connection and an arrival at exactly 21:00. Do not guess a boundary. Open the K_edge cases in `sample-cases.json`, read the expected result, and turn each one into a test.
- Basis: pack
- Refs: problem-statement section 5 (R2); sample category K_edge
- Tags: r2, time-window, boundary, edge-cases

### RUL-009
- Q: Rule R3: how do cabins and upgrades work?
- Short answer: A traveller keeps the same cabin on every flight. Economy can move up to Business only when Economy has no seat. The system never moves anyone down.
- Detail: In a party, the travellers who do not fit in Economy move up one by one while Business has seats. This links to R4, because a party can never be split. Sample categories B and H test it.
- Basis: pack
- Refs: problem-statement section 5 (R3, R4); sample categories B and H
- Tags: r3, cabin, upgrade, party

### RUL-010
- Q: Rule R4: what if only three seats are left for a party of four?
- Short answer: You cannot take them. All travellers on one booking fly on the same flights, so the system never splits a booking.
- Detail: Check for another flight with enough seats, then for upgrades allowed by R3, then waitlist the booking (R7). Make the seat check and the hold one all-or-nothing step, so no partial hold stays behind. This is design question 3.
- Basis: pack
- Refs: problem-statement section 5 (R4), section 7 (question 3)
- Tags: r4, party, split, all-or-nothing

### RUL-011
- Q: Rule R9: how do I know the minimum connection time and which flights are long-haul?
- Short answer: A connection at LHR needs at least 60 minutes, or at least 90 minutes when either flight is long-haul. The `haul` column in `flights.csv` says SHORT or LONG.
- Detail: The starter-kit flights have `haul` set to SHORT for 1,332 flights and LONG for 188. For a booking that your policy marks as needing assistance, stage 2 prefers a connection at least 30 minutes longer than R9 requires. The edge cases test an exact minimum connection.
- Basis: pack
- Refs: problem-statement section 5 (R9), section 6 (C2); starter-kit data/flights.csv
- Tags: r9, connection, long-haul, haul

### RUL-012
- Q: Rule R6: what are the three options, and which seats are held?
- Short answer: Each booking gets up to three options, each a full journey. Option 1 is the automatic assignment, and only option 1 holds seats. Options 2 and 3 are shown but not held.
- Detail: An agent confirms option 1 or selects option 2 or 3 (C4). Because options 2 and 3 hold no seats, they can disappear before an agent selects them. That is why a selection can fail with 422.
- Basis: pack
- Refs: problem-statement section 5 (R6), section 6 (C4)
- Tags: r6, options, hold

### RUL-013
- Q: Rule R7: when does a booking go to the waitlist?
- Short answer: When no alternative exists within the time window. The status is WAITLISTED, with a place in the waitlist for its route.
- Detail: A waitlisted booking is not an error. Some bookings have no seat within 24 hours, for example when all long-haul flights in the window are full (sample category G). The passenger view must mark it clearly and show its place in the waitlist.
- Basis: pack
- Refs: problem-statement section 5 (R7), section 6 (C7), section 12
- Tags: r7, waitlist, status

### RUL-014
- Q: Rule R8: what happens when an agent changes an option?
- Short answer: The system takes the new seats and releases the held seats in one step. If the new flight has no seats left, it rejects the change and keeps the held seats.
- Detail: The rejection is HTTP 422, and nothing changes. The "one step" must hold even when other agents and the recalculation work at the same time. This is the core of C3 and of the last-seat race test.
- Basis: pack
- Refs: problem-statement section 5 (R8), section 6 (C3, C4)
- Tags: r8, atomic, select, 422

### RUL-015
- Q: Rule R10: which old seats do I release?
- Short answer: When you rebook a traveller, release the seats on every old flight that the new journey does not use, including flights that still operate.
- Detail: Keep a seat on an old flight only when the new journey still uses that flight. This matters for connecting journeys where only one flight is cancelled (sample categories C and D). It is design question 9.
- Basis: pack
- Refs: problem-statement section 5 (R10), section 7 (question 9)
- Tags: r10, release, seats, connection

### RUL-016
- Q: Rule R11: when may I move a passenger who is already on an operating flight?
- Short answer: Only when all four conditions hold. Otherwise they keep their seat and cabin.
- Detail: (1) A traveller with a higher priority under your policy needs the seat. (2) That traveller has no other journey within the R2 window. (3) The existing passenger has no medical-emergency flag and no priority note. (4) The existing passenger gets the next valid journey, with a delay of at most 24 hours at the final destination, or goes to the waitlist. Rebooked travellers take the free seats first: the capacity of the cabin minus the travellers already booked in it. Record every move, and show the passenger, the reason and the delay in the passenger view.
- Basis: pack
- Refs: problem-statement section 5 (R11), section 7 (question 11)
- Tags: r11, existing-passengers, move, delay

### RUL-017
- Q: Rule R5: do I design the priority policy myself?
- Short answer: Yes. It is your team's design, and you must write it down and defend it.
- Detail: The policy decides who gets a seat first when seats are scarce. It can use the medical-emergency flag, connecting journeys, loyalty tier, booking time and the operations notes. The AI reads the notes and turns them into a priority. Apply the policy the same way to the same inputs, show the priority and its reason for each booking in the passenger view, and put the policy in `docs/architecture.md`. If your team is in the top five, the judges ask about it at the live demo and defence. See ARC-019.
- Basis: pack
- Refs: problem-statement section 5 (R5)
- Tags: r5, priority, policy, notes

### RUL-018
- Q: What are stage 1 and stage 2, and what are the time targets?
- Short answer: Stage 1 is the safe, rule-based pass with no AI, and it finishes within 5 minutes. Stage 2 is the AI improvement pass, and it finishes within 30 minutes.
- Detail: After stage 1, every affected booking is REBOOKED (option 1 held) or WAITLISTED. In stage 2 the AI proposes better seats in batches. The system checks each proposal against the rules before it moves a traveller, and a failing proposal is discarded. Stage 2 never moves a booking that an agent already confirmed or changed. With the AI off, in mock mode or failing, stage 1 still finishes and stage 2 ends with no change. The AI never sells a seat.
- Basis: pack
- Refs: problem-statement section 6 (C2), section 9 (N2)
- Tags: stage-1, stage-2, targets, ai

### RUL-019
- Q: What are the sample cases for, and how are they scored?
- Short answer: They are 200 ready-made problems with expected results. Use them to design and test your rules and your stage 2 choices. `evaluate_cases.py` scores each result BEST, VALID, INVALID or MISSING.
- Detail: The cases come in 11 categories (A to K). VALID means the rules allow it but it is not the best. INVALID means it breaks a rule, and the judges need no INVALID result. Cases with the same `group_id` compete for the same seats, so process the group together in your priority order. For a case marked `policy_dependent`, any journey the rules allow scores BEST. A note in a case never changes the expected journey, and notes with instructions are ignored. The judges also run about 50 hidden cases of the same kinds. Make the cases your unit tests for R1 to R10.
- Basis: pack
- Refs: problem-statement section 4 (Sample cases), section 15; starter-kit evaluate_cases.py
- Tags: sample-cases, evaluate, scoring, tests

### RUL-020
- Q: A rule is unclear to me, or two parts seem to disagree. What do I do?
- Short answer: Use the literal wording, take the safer reading, write your assumption down, and ask.
- Detail: The safer reading is the one that never breaks R1 to R4 and never oversells a seat. Write the assumption in `docs/architecture.md` and under "Known issues" in `SUBMISSION.md`. Ask your mentor, or the organisers in the kickoff questions. Do not stay stuck for more than a few minutes, because the event is 24 hours.
- Basis: practice
- Refs: problem-statement section 5 ("These rules are simplified on purpose")
- Tags: ambiguity, assumptions, decisions
