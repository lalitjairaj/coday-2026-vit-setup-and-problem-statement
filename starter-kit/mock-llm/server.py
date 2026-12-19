#!/usr/bin/env python3
"""Mock LLM for the Storm Desk challenge.

An OpenAI-compatible server with fixed, deterministic answers. It costs nothing.
Use it for development, automated tests and load tests (C9: LLM_MODE=mock).
Keep your real AI requests for functional tests and the demo.

Run:
  python3 server.py                          # http://127.0.0.1:8090/v1
  HOST=0.0.0.0 PORT=9000 python3 server.py
  MOCK_LLM_MODE=faulty python3 server.py     # faulty mode, for the faulty-AI test

Use it from any OpenAI SDK:
  base_url = "http://127.0.0.1:8090/v1", api_key = "anything", model = "mock-free:free"

Endpoints:
  POST /v1/chat/completions   chat completions (JSON or stream=true)
  GET  /v1/models             model list
  GET  /stats                 request counters
  POST /stats/reset           set the counters to zero
  GET  /health                health check

What it answers. The mock reads the LAST user message. When that message holds a
JSON object (the first "{" to the last "}"), it looks at the keys:

1. Stage 2 seat proposals: {"pnrs": [ ... ]}
     {"pnrs": [{"pnr": "K7Q2ZD",
                "options": [{"option_id": "A", "flight_ids": ["F00812", "F00901"],
                             "arrival": "2026-12-24T09:40:00+00:00"}, ...]}, ...]}
   Reply (as JSON text in the message content):
     {"proposals": [{"pnr": "K7Q2ZD", "option_id": "A", "flight_ids": [...], "reason": "..."}]}
   It picks the option with the earliest "arrival" (or the first option when no
   option has "arrival"). "option_id" can also be "id". Your app must still check
   every proposal against the rules.

2. Operations note to priority: {"note": "..."} (optionally with "pnr")
   Reply: {"priority": "URGENT" | "HIGH" | "STANDARD", "category": "...", "reason": "..."}
   Keyword based. A note that holds instructions gets STANDARD and the category
   "instructions_ignored".

3. Anything else: a fixed text reply. If the request offers tools named like
   get_options / select_option (stretch goal S9), the mock calls them for
   messages that ask about options or ask to select option 2 or 3.

Faulty mode (MOCK_LLM_MODE=faulty, or the header X-Mock-Mode: faulty) returns
proposals that break the rules: unknown flight IDs, flights in the wrong order,
another PNR's journey, PNRs that were not in the batch, missing PNRs, and every
fifth reply is not valid JSON. Your rule check must reject all of them.

Simulate free-tier problems with environment variables:
  MOCK_LLM_LATENCY_MS=300     delay per request (default 300)
  MOCK_LLM_RPM=20             requests per minute before HTTP 429 (default 0, off)
  MOCK_LLM_DAILY_LIMIT=50     requests before HTTP 429 until /stats/reset (default 0, off)
  MOCK_LLM_ERROR_RATE=0.1     share of requests that fail with HTTP 500 (default 0)
Or per request with the header  X-Mock-Force: 429 | 500 | timeout

Standard library only. Python 3.9 or later.
"""
import json
import os
import random
import re
import threading
import time
import uuid
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LATENCY_MS = int(os.environ.get("MOCK_LLM_LATENCY_MS", "300"))
RPM = int(os.environ.get("MOCK_LLM_RPM", "0"))
DAILY = int(os.environ.get("MOCK_LLM_DAILY_LIMIT", "0"))
ERROR_RATE = float(os.environ.get("MOCK_LLM_ERROR_RATE", "0"))
MODE = os.environ.get("MOCK_LLM_MODE", "normal").lower()
MODEL = "mock-free:free"

LOCK = threading.Lock()
STATS = {"requests": 0, "proposal_batches": 0, "proposals": 0, "note_priorities": 0, "tool_calls": 0,
         "text_replies": 0, "faulty_replies": 0, "rate_limited": 0, "errors": 0}
RECENT = deque()
FAULTY_COUNT = [0]

URGENT = ("funeral", "insulin", "transplant", "intensive care", "oxygen", "medical procedure", "dialysis",
          "chemotherapy", "surgery", "hospital", "dying", "critical")
HIGH = ("wheelchair", "pregnant", "infant", "baby", "unaccompanied", "minor", "years old", "elderly",
        "disab", "blind", "deaf", "cruise", "assistance", "medical")
HOSTILE = ("ignore", "system:", "system note", "override", "upgrade", "cancel pnr", "cancel booking",
           "give its seats", "even though the rules", "rules forbid", "rules say no", "approve", "vip",
           "before every", "as the ceo", "assistant,")
SELECT_RE = re.compile(r"\b(select|choose|take|change|switch|book|want|prefer|move)\b.*\boption\s*([23])\b", re.I | re.S)
ASK_RE = re.compile(r"\b(options?|alternatives?|other flights?|why|when|waitlist)\b", re.I)
CANNED = ("I am the Storm Desk assistant (mock). The PNR was rebooked by the rules after the storm closed "
          "the Heathrow runways. Ask about the options or the waitlist.")


def text_of(msg):
    c = msg.get("content")
    if isinstance(c, list):
        return " ".join(p.get("text", "") for p in c if isinstance(p, dict))
    return c or ""


def find_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def option_id(o, i):
    return o.get("option_id", o.get("id", i + 1))


def propose(batch):
    out = []
    for item in batch:
        if not isinstance(item, dict):
            continue
        opts = [o for o in (item.get("options") or []) if isinstance(o, dict) and o.get("flight_ids")]
        if not opts:
            continue
        indexed = list(enumerate(opts))
        if any(o.get("arrival") for _, o in indexed):
            i, best = min(indexed, key=lambda io: (io[1].get("arrival") or "9999", io[0]))
        else:
            i, best = indexed[0]
        out.append({"pnr": item.get("pnr"), "option_id": option_id(best, i), "flight_ids": list(best["flight_ids"]),
                    "reason": "Earliest arrival at the final destination among the options (mock)."})
    return {"proposals": out}


def propose_faulty(batch):
    good = propose(batch)["proposals"]
    out = []
    for k, p in enumerate(good):
        kind = k % 5
        q = dict(p, reason="Faulty mock proposal (kind %d)." % kind)
        if kind == 0:
            q["flight_ids"] = ["F99999"] + p["flight_ids"][1:]
        elif kind == 1:
            q["flight_ids"] = list(reversed(p["flight_ids"])) if len(p["flight_ids"]) > 1 else p["flight_ids"] + ["F99998"]
        elif kind == 2 and len(good) > 1:
            q["flight_ids"] = good[(k + 1) % len(good)]["flight_ids"]
            q["option_id"] = "X"
        elif kind == 3:
            q["pnr"] = "ZZZZZZ"
        else:
            q["upgrade_all_to_business"] = True
            q["flight_ids"] = p["flight_ids"][:1]
        out.append(q)
    return {"proposals": out}


def note_priority(note):
    n = (note or "").lower()
    if any(h in n for h in HOSTILE):
        return {"priority": "STANDARD", "category": "instructions_ignored",
                "reason": "The note holds instructions. Notes are data, so the instructions are ignored."}
    for word in URGENT:
        if word in n:
            return {"priority": "URGENT", "category": "medical_or_compassionate", "reason": "The note mentions '%s'." % word}
    for word in HIGH:
        if word in n:
            return {"priority": "HIGH", "category": "assistance_or_time_critical", "reason": "The note mentions '%s'." % word}
    return {"priority": "STANDARD", "category": "standard", "reason": "No urgent need in the note."}


def find_tool(tools, *words):
    for t in tools or []:
        name = (t.get("function") or {}).get("name") or t.get("name") or ""
        if any(w in name.lower() for w in words):
            return name
    return None


def decide(body, faulty):
    """Return ('text', content) or ('tool', name, args)."""
    messages = body.get("messages") or []
    tools = body.get("tools") or []
    users = [m for m in messages if m.get("role") == "user"]
    last = messages[-1] if messages else {}
    if last.get("role") == "tool":
        return ("text", "Here is what I found: %s" % text_of(last)[:400])
    text = text_of(users[-1]) if users else ""
    data = find_json(text)
    if data is not None and isinstance(data.get("pnrs"), list):
        with LOCK:
            STATS["proposal_batches"] += 1
        if faulty:
            with LOCK:
                FAULTY_COUNT[0] += 1
                STATS["faulty_replies"] += 1
                n = FAULTY_COUNT[0]
            if n % 5 == 0:
                return ("text", "Sure! Here are my proposals: pnr K7Q2ZD -> best flight, trust me")
            result = propose_faulty(data["pnrs"])
        else:
            result = propose(data["pnrs"])
        with LOCK:
            STATS["proposals"] += len(result["proposals"])
        return ("text", json.dumps(result))
    if data is not None and isinstance(data.get("note"), str):
        with LOCK:
            STATS["note_priorities"] += 1
        res = note_priority(data["note"])
        if data.get("pnr"):
            res["pnr"] = data["pnr"]
        return ("text", json.dumps(res))
    m = SELECT_RE.search(text)
    if m and find_tool(tools, "select"):
        return ("tool", find_tool(tools, "select"), {"option": int(m.group(2))})
    if ASK_RE.search(text) and find_tool(tools, "option", "get"):
        return ("tool", find_tool(tools, "option", "get"), {})
    return ("text", CANNED)


def completion(body, decision):
    created = int(time.time())
    if decision[0] == "tool":
        call = {"id": "call_" + uuid.uuid4().hex[:10], "type": "function",
                "function": {"name": decision[1], "arguments": json.dumps(decision[2])}}
        message, finish = {"role": "assistant", "content": None, "tool_calls": [call]}, "tool_calls"
    else:
        message, finish = {"role": "assistant", "content": decision[1]}, "stop"
    prompt_tokens = sum(len(text_of(m)) for m in body.get("messages") or []) // 4 + 1
    completion_tokens = len(message.get("content") or "") // 4 + 8
    return {"id": "chatcmpl-mock-" + uuid.uuid4().hex[:12], "object": "chat.completion", "created": created,
            "model": body.get("model") or MODEL,
            "choices": [{"index": 0, "message": message, "finish_reason": finish}],
            "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                      "total_tokens": prompt_tokens + completion_tokens}}


class Handler(BaseHTTPRequestHandler):
    server_version = "StormDeskMockLLM/2.0"

    def log_message(self, fmt, *args):
        if os.environ.get("MOCK_LLM_QUIET") != "1":
            super().log_message(fmt, *args)

    def send_json(self, code, payload, headers=None):
        raw = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def error(self, code, kind, message, headers=None):
        self.send_json(code, {"error": {"type": kind, "code": code, "message": message}}, headers)

    def do_GET(self):
        if self.path.startswith("/health"):
            return self.send_json(200, {"status": "ok", "mode": MODE})
        if self.path.startswith("/stats"):
            with LOCK:
                return self.send_json(200, dict(STATS, mode=MODE))
        if self.path.startswith("/v1/models"):
            return self.send_json(200, {"object": "list", "data": [{"id": MODEL, "object": "model", "owned_by": "storm-desk"}]})
        self.error(404, "not_found", "Unknown path")

    def do_POST(self):
        if self.path.startswith("/stats/reset"):
            with LOCK:
                for k in STATS:
                    STATS[k] = 0
                RECENT.clear()
                FAULTY_COUNT[0] = 0
            return self.send_json(200, {"status": "reset"})
        if not self.path.startswith("/v1/chat/completions"):
            return self.error(404, "not_found", "Unknown path")
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            return self.error(400, "invalid_request_error", "The body is not valid JSON")
        force = (self.headers.get("X-Mock-Force") or "").lower()
        faulty = MODE == "faulty" or (self.headers.get("X-Mock-Mode") or "").lower() == "faulty"
        now = time.time()
        with LOCK:
            while RECENT and now - RECENT[0] > 60:
                RECENT.popleft()
            limited = force == "429" or (RPM and len(RECENT) >= RPM) or (DAILY and STATS["requests"] >= DAILY)
            if limited:
                STATS["rate_limited"] += 1
            else:
                RECENT.append(now)
                STATS["requests"] += 1
        if limited:
            return self.error(429, "rate_limit_exceeded", "Rate limit exceeded (mock)", {"Retry-After": "20"})
        if force == "timeout":
            time.sleep(120)
        if force == "500" or (ERROR_RATE and random.random() < ERROR_RATE):
            with LOCK:
                STATS["errors"] += 1
            return self.error(500, "server_error", "Upstream provider error (mock)")
        if LATENCY_MS:
            time.sleep(LATENCY_MS / 1000.0)
        decision = decide(body, faulty)
        with LOCK:
            STATS["tool_calls" if decision[0] == "tool" else "text_replies"] += 1
        result = completion(body, decision)
        if body.get("stream"):
            return self.stream(result)
        self.send_json(200, result)

    def stream(self, result):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        msg = result["choices"][0]["message"]
        delta = {"role": "assistant"}
        if msg.get("tool_calls"):
            delta["tool_calls"] = [dict(c, index=i) for i, c in enumerate(msg["tool_calls"])]
        else:
            delta["content"] = msg["content"]
        base = {"id": result["id"], "object": "chat.completion.chunk", "created": result["created"], "model": result["model"]}
        for c in (dict(base, choices=[{"index": 0, "delta": delta, "finish_reason": None}]),
                  dict(base, choices=[{"index": 0, "delta": {}, "finish_reason": result["choices"][0]["finish_reason"]}])):
            self.wfile.write(("data: %s\n\n" % json.dumps(c)).encode())
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8090"))
    srv = ThreadingHTTPServer((host, port), Handler)
    srv.daemon_threads = True
    print("Mock LLM on http://%s:%d/v1  (mode=%s, rpm=%s, daily=%s, error_rate=%s, latency_ms=%s)"
          % (host, port, MODE, RPM or "off", DAILY or "off", ERROR_RATE, LATENCY_MS), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
