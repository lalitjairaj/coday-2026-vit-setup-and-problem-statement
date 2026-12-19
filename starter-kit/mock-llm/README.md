# Mock LLM

An OpenAI-compatible server with fixed answers. It costs nothing and needs no key. Use it for development, tests and load tests (C9). Keep your real AI requests for functional tests and the demo.

## Run it

```bash
python3 server.py
```

It listens on `http://127.0.0.1:8090/v1`. Use any API key and the model `mock-free:free`. To run it in a container, build the `Dockerfile`. In Docker Compose, add it as a service, for example `mock-llm`, and use `http://mock-llm:8090/v1`.

## What it answers

The mock reads the last user message. If that message holds a JSON object, the keys decide the answer. The reply is JSON text in the message content.

### Stage 2 seat proposals

Send `{"pnrs": [...]}`:

```json
{"pnrs": [{"pnr": "K7Q2ZD",
           "options": [{"option_id": "A", "flight_ids": ["F00812", "F00901"], "arrival": "2026-12-24T09:40:00+00:00"},
                       {"option_id": "B", "flight_ids": ["F00820"], "arrival": "2026-12-24T11:05:00+00:00"}]}]}
```

The mock replies `{"proposals": [{"pnr": "K7Q2ZD", "option_id": "A", "flight_ids": [...], "reason": "..."}]}`. It picks the option with the earliest `arrival`, or the first option when no option has one. You can also name the key `id` instead of `option_id`. Your application must still check every proposal against the rules.

### Note priority

Send `{"note": "..."}`, with an optional `"pnr"`. The mock replies `{"priority": "URGENT" | "HIGH" | "STANDARD", "category": "...", "reason": "..."}`. A note that holds instructions gets `STANDARD` and the category `instructions_ignored`.

### Other messages

Other messages get a fixed text reply. If the request offers tools with names like `get_options` and `select_option` (stretch goal S9), the mock calls them.

## Faulty mode

Start it with `MOCK_LLM_MODE=faulty`, or send the header `X-Mock-Mode: faulty`. Proposals then break the rules: unknown flight IDs, flights in the wrong order, another PNR's journey, a PNR that was not in the batch, and missing PNRs. Every fifth reply is not valid JSON. The judges use this mode for the faulty-AI test. Your rule check must reject every bad proposal and keep the stage 1 seats.

## Free-tier problems on purpose

| Setting | Effect |
|---|---|
| `MOCK_LLM_LATENCY_MS=300` | Delay for each request (default 300). |
| `MOCK_LLM_RPM=20` | HTTP 429 after 20 requests in a minute (default off). |
| `MOCK_LLM_DAILY_LIMIT=50` | HTTP 429 after 50 requests, until `POST /stats/reset` (default off). |
| `MOCK_LLM_ERROR_RATE=0.1` | HTTP 500 for 10 percent of requests (default 0). |
| Header `X-Mock-Force: 429`, `500` or `timeout` | Forces one failure. |

`GET /stats` shows the request counters.
