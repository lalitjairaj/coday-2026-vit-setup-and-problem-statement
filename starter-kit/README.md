# Storm Desk starter kit

This kit holds the data, the API contract and the test tools for the Storm Desk challenge. It holds no application code. All data is synthetic. All times are UTC.

## Contents

| Item | What it is |
|---|---|
| `data/airports.csv` | 61 airports, LHR included. |
| `data/flights.csv` | 1,520 flights on 23 and 24 December 2026, with capacity per cabin. |
| `data/bookings.csv` | 250,116 rows, one for each traveller on each flight (218,422 travellers in 127,614 PNRs). |
| `data/storm.json` | The confirmed list of 143 cancelled flights and the event time. |
| `data/sample-pnrs.txt` | 20 affected PNRs to try agent actions. |
| `data/sample-ops-notes.csv` | 40 operations notes to test the recalculation (C6). |
| `generator/generate.py` | Builds the data from a seed: `python3 generator/generate.py --seed 2026 --out data/`. The judges can use another seed, so never hard-code IDs. |
| `openapi.yaml` | The judge API contract with the exact fields. |
| `mock-llm/` | A mock LLM with seat proposals, note priorities and a faulty mode. See `mock-llm/README.md`. |
| `load/storm-desk.js` | The k6 script: an agent mix and a last-seat race. |
| `sample-cases.json`, `sample-cases.csv` | 200 rebooking cases with expected results. |
| `evaluate_cases.py` | Scores your evaluation results as BEST, VALID or INVALID. |

The problem statement (`storm-desk-problem-statement.md`) holds the rules (R1 to R11), the requirements and the judge tests.

## Start the mock LLM

Python 3.9 or later. No packages to install.

```bash
python3 mock-llm/server.py
```

Point your application at `http://127.0.0.1:8090/v1` with any API key and the model `mock-free:free`. In Docker Compose, build `mock-llm/Dockerfile` as a service and use `http://mock-llm:8090/v1`.

## Score the sample cases

Send `sample-cases.json` to your `POST /api/ops/evaluate`, save the response, then run:

```bash
python3 evaluate_cases.py sample-cases.json results.json
```

## Run the load test

Install k6 from https://k6.io (free). Reset your data and send the storm first, then run each scenario:

```bash
k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=agent -e AGENT_PASS=... -e SCENARIO=mix load/storm-desk.js
```

```bash
k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=agent -e AGENT_PASS=... -e SCENARIO=race load/storm-desk.js
```

The race changes bookings. Reset and send the storm again before you repeat it. Put the k6 summary in `docs/load-test.md`.
