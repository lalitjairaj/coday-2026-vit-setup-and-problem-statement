# FAQ 3: Design and architecture (ARC-001 to ARC-020)

Read `README.md` in this folder first. These answers coach. They name the options, the trade-offs and the checks. They do not choose for you. In the top five, the judges ask every team member why the team chose what it chose, and which alternatives it rejected.

### ARC-001
- Q: Where do I start in the first hour?
- Short answer: Get a small thing running end to end before you design anything large.
- Detail: Create the private repository and add the organisers. Make a hello-world service with a health endpoint that starts with `docker compose up` (checkpoint 1). Load the starter-kit data. Then write down the main entities and the booking states. Only then build stage 1. Walking skeleton first, features later.
- Basis: practice
- Refs: problem-statement section 13 (checkpoints); setup-guide section 7
- Tags: start, skeleton, first-hour, checkpoint

### ARC-002
- Q: How should I choose my stack?
- Short answer: Choose the stack your team can debug fastest, not the one that looks best on a slide.
- Detail: You have 24 hours and free AI that makes mistakes, so familiarity matters more than novelty. Check four things before you commit: it has a good library for your data store, it handles concurrent requests safely, it builds fast in Docker, and at least two teammates can read the code. Write down the stack, the reason and the alternatives you rejected. The judges ask for exactly that.
- Basis: practice
- Refs: problem-statement section 11, section 16 (question 3)
- Tags: stack, decision, trade-offs

### ARC-003
- Q: Should I build microservices or one application?
- Short answer: One application, with clear internal modules. Split later only if you can explain why.
- Detail: Every extra service adds networking, configuration, a build and more failure modes inside a 24-hour window and a 6 GB limit on the judge's machine. A modular monolith lets you keep the rule engine, the seat store, the AI client and the API as separate code areas. Describe in `docs/architecture.md` where you would cut it apart with one more week.
- Basis: practice
- Refs: problem-statement section 14 (architecture.md), section 16
- Tags: monolith, microservices, modules

### ARC-004
- Q: Which data store should I use?
- Short answer: The one whose transaction and locking behaviour you understand. The "no overselling" requirement should drive the choice.
- Detail: Your hard requirement is that concurrent changes never give out the same seat (C3). So ask of any store: can I check the free seats and take them as one atomic step? What happens with 50 concurrent writers? Does it need a separate process in Docker? A relational database makes atomic updates and constraints easy. A single-file database is simple but can serialise your writers. An in-memory structure is fast but you must handle restarts and the reset endpoint yourself. Decide and test it with the k6 race early.
- Basis: practice
- Refs: problem-statement section 6 (C3), section 7 (question 1)
- Tags: database, transactions, concurrency, choice

### ARC-005
- Q: How do I load about 250,000 booking rows quickly?
- Short answer: Use a bulk load, not row-by-row inserts, and measure it.
- Detail: `bookings.csv` has 250,116 rows (one per traveller per leg) for 218,422 travellers in 127,614 PNRs. `flights.csv` has 1,520 flights. The reset endpoint must reload all of this each time the judges start a test, and the application must answer sign-in within 10 minutes of `docker compose up` including the build. Time your load early. If it is slow, check for per-row commits, missing indexes during the load, and parsing cost.
- Basis: practice
- Refs: starter-kit README; problem-statement section 6 (C10), section 10 (reset)
- Tags: data-load, performance, reset, csv

### ARC-006
- Q: How should I model flights, seats, bookings and holds?
- Short answer: Model the scarce thing, the seats left per flight and cabin, and make every change to it go through one place.
- Detail: Think in entities: airports, flights with capacity per cabin, bookings (PNR) with travellers and legs, assignments (options and which one is held), disruptions, notes, and a history of every change with the actor. Give each booking one current status from the list in the OpenAPI file (`NOT_AFFECTED`, `PENDING`, `REBOOKED`, `CONFIRMED`, `CHANGED`, `WAITLISTED`), so no booking counts twice (C7). Keep seats sold derivable and consistent with the assignments. Draw this in your architecture diagram before you code the tables.
- Basis: practice
- Refs: openapi.yaml (PnrStatus); problem-statement section 6 (C7), section 14
- Tags: data-model, entities, status, history

### ARC-007
- Q: Design question 1: how do I stop two requests taking the last seat?
- Short answer: Make the check and the take one atomic operation, and prove it with the race test.
- Detail: Common options: a conditional update that only succeeds if seats are free; a row lock on the flight and cabin; one writer per flight, with a queue. Compare them on correctness, speed under 50 agents, and how easy they are to explain. Beware of a check-then-write sequence, which looks right but fails under concurrency. Whatever you choose, run the k6 race scenario against it and check that no cabin ends with more travellers than seats.
- Basis: practice
- Refs: problem-statement section 7 (question 1), section 6 (C3), section 15 (last-seat race)
- Tags: concurrency, locking, atomic, race, c3

### ARC-008
- Q: Design question 2: what if my rebooking pass stops halfway? Can I run it again?
- Short answer: Design every step so that running it twice gives the same result as running it once.
- Detail: Ask: what is the smallest unit of work (one booking)? What marks it as done? If the process dies after taking seats but before recording the status, what repairs it? Options include a status per booking that moves forward only, a unique key per assignment, and recording the work and the seat change in the same transaction. The acceptance check is: a second run after a stop does not assign any seat twice (C2).
- Basis: practice
- Refs: problem-statement section 7 (question 2), section 6 (C1, C2)
- Tags: restart, idempotent, resume, pass

### ARC-009
- Q: Design question 3: how do I keep a family of four together when only three seats are left?
- Short answer: Treat a booking as one all-or-nothing request.
- Detail: Count the travellers in the PNR, check the free seats for the whole party before you hold any of them, and hold all of them in one step. If Economy cannot fit everyone, R3 lets travellers move up one by one while Business has seats. If nothing fits, look at the next candidate, then the waitlist. Write a test with a party of four and three seats left.
- Basis: practice
- Refs: problem-statement section 5 (R3, R4), section 7 (question 3)
- Tags: party, r4, all-or-nothing

### ARC-010
- Q: How do stage 1, stage 2 and the agents work on the same data without clashing?
- Short answer: Give every change a clear owner and a rule: later work must never overwrite an agent's decision.
- Detail: Stage 2 never moves a booking that an agent confirmed or changed. A stage 2 move takes new seats and releases the stage 1 seats in one step, like R8. So every writer, whether stage 1, stage 2, the note recalculation or an agent, should go through the same seat-changing code and the same rule check. Think about what each writer reads before it writes and how it detects that something changed in the meantime.
- Basis: practice
- Refs: problem-statement section 6 (C2, C4, C6), section 7 (question 11)
- Tags: concurrency, stage-2, agents, consistency

### ARC-011
- Q: How do I rebook 22,000 travellers within 5 minutes?
- Short answer: Do the thinking in memory, write in bulk, and measure early.
- Detail: Typical costs are many small database queries per traveller, a repeated search for flights, and one commit per booking. Ideas to compare: index the flights by origin, destination and departure time once; process bookings in your priority order in batches; keep the running seat counts in a structure that you update atomically. Time stage 1 with a real storm replay in your first half, not in the last hour. The target is 5 minutes for about 22,000 travellers.
- Basis: practice
- Refs: problem-statement section 9 (N2)
- Tags: performance, batching, stage-1, indexes

### ARC-012
- Q: Design question 8: what slows down first if the passenger count grows ten times?
- Short answer: Measure, then answer with evidence. Do not guess.
- Detail: Candidates for the first bottleneck: the search for candidate journeys, contention on popular flights, the database writes, the number of AI batches against the rate limits, and the passenger-view queries. Run the storm replay at the normal size, note which part dominates the time, and reason from that. Put one honest paragraph in `docs/architecture.md`. The judges prefer a real measurement to a confident claim.
- Basis: practice
- Refs: problem-statement section 7 (question 8), section 16 (Performance)
- Tags: scaling, bottleneck, measurement

### ARC-013
- Q: How do I find candidate journeys efficiently?
- Short answer: Build the search from the rules, and shrink the search space before you check the details.
- Detail: Every flight starts or ends at LHR, and a journey is at most two flights with one connection at LHR. So for a traveller you only need flights from the current airport (direct to the destination, or to LHR then LHR to the destination). Filter by the R2 window and the connection time (R9) first, then check seats and cabin. Keep the candidate list per route, so bookings on the same route reuse it. The sample cases show what a correct list looks like (`valid_options`).
- Basis: practice
- Refs: problem-statement section 5 (R1, R2, R9); sample-cases.json
- Tags: candidates, routes, connections, search

### ARC-014
- Q: How do I implement idempotency keys (C5)?
- Short answer: Store the key with the booking, a fingerprint of the request body, and the response you returned.
- Detail: The contract: the same key and the same body return the same response and make one change. The same key with a different body returns 409. Keys are scoped per booking. Think about what happens when two requests with the same key arrive at the same moment, and where you save the key relative to the change, so you never make the change without recording the key. Also remember that `/api/ops/reset` must clear the keys.
- Basis: pack
- Refs: problem-statement section 6 (C5), section 10; openapi.yaml
- Tags: idempotency, c5, 409, retry

### ARC-015
- Q: Design question 6: how do I handle roles and record who changed each booking?
- Short answer: Check the role in one shared place for every protected route, and write the actor into the history on every change.
- Detail: Sign-in returns a token with the role AGENT or SUPERVISOR. A shared check on each route means you cannot forget one. Test the contract: an agent token gets 403 on reset, disruptions, notes and evaluate, and no token or a wrong token gets 401 everywhere except sign-in. Keep the history append-only, with the actor's name, the time and what changed. Do not log more personal data than you need (C8, N8).
- Basis: practice
- Refs: problem-statement section 6 (C4, C8), section 7 (question 6)
- Tags: roles, auth, audit, history

### ARC-016
- Q: How do I run the pass in the background and show progress?
- Short answer: Accept the request, return 202 with an ID, do the work in the background, and let the screen poll for progress.
- Detail: The disruptions endpoint returns 202 and a disruption ID, so the request must not wait for the pass. Keep a small job state: the stage that is running, counts so far, and times. The operations screen must update its counts at least every 5 seconds while the pass runs. Think about what the job does if the container restarts (see ARC-008).
- Basis: practice
- Refs: problem-statement section 6 (C1, C7); openapi.yaml
- Tags: background-job, progress, 202, polling

### ARC-017
- Q: Design question 9: the first flight is cancelled but the onward flight still operates. Keep it or release it?
- Short answer: Compare complete journeys, and keep the onward seat only if the best new journey still uses it.
- Detail: The decision is between journeys, not seats. A new first flight that arrives in time for the old onward flight (with the connection time from R9) keeps that seat. Otherwise R10 says release it. In stage 2, keeping more original flights is one of the preference rules. Sample categories C and D show both outcomes, so use them to test your reasoning.
- Basis: practice
- Refs: problem-statement section 5 (R9, R10), section 7 (question 9); sample categories C and D
- Tags: connection, onward-flight, r10, r9

### ARC-018
- Q: How do I think about moving passengers who are already booked (R11) without breaking correctness?
- Short answer: First compute the real free seats. Then treat a move as a rare, fully checked exception.
- Detail: The free seats of a cabin are its capacity minus the travellers already booked in it. Rebooked travellers use those first. Only when the four R11 conditions all hold may you displace someone, and the displaced passenger must get a valid next journey within a 24-hour delay or go to the waitlist. Record every move, with the reason and the delay. Think about what happens if an agent is changing that same booking at that moment.
- Basis: practice
- Refs: problem-statement section 5 (R11), section 7 (question 11)
- Tags: r11, displacement, free-seats, history

### ARC-019
- Q: How should I design my priority policy (R5)?
- Short answer: Make it deterministic, explainable and written down. Then test it.
- Detail: Principles that hold up in a defence round: the same inputs always give the same order; every tie has a rule that breaks it; each booking can show its priority and the reason; the AI can raise a priority but never change a rule, a cabin or a seat limit. Decide what each input is worth (medical-emergency flag, connecting, loyalty tier, booking time, notes) and why. Be ready to say what is unfair about your policy and what you would change. The sample cases include a reference policy, but yours does not have to match it.
- Basis: practice
- Refs: problem-statement section 5 (R5), section 6 (C6); sample-cases.json notes
- Tags: priority, policy, fairness, defence

### ARC-020
- Q: What goes into `docs/architecture.md`, and how do I prepare for the defence round?
- Short answer: One to two pages with the diagram, data model, stack reasons, priority policy and answers to the eleven design questions. Then rehearse the four judging questions.
- Detail: Include what you would change with one more week. The judges ask: do you understand the problem, the solution you built, the decisions you took, and can you defend your choices. They probe four trade-off areas: cost of ownership, efficiency, future maintenance and performance. Every team member must be able to answer, and a smaller solution that the team can defend counts for more than a larger one it cannot. Let each person explain a part they did not write.
- Basis: pack
- Refs: problem-statement section 14 (item 3), section 16
- Tags: architecture-doc, defence, judging, documentation
