"""Score your results against the Storm Desk sample cases.

Usage:
  python3 evaluate_cases.py sample-cases.json results.json

results.json is the response of POST /api/ops/evaluate, or any file in this form:
  {"results": [{"case_id": "SC-001", "status": "REBOOKED", "flight_ids": ["F7012"]},
               {"case_id": "SC-002", "status": "WAITLISTED", "flight_ids": []}]}

For each case the script reports one outcome:
  BEST      the result equals the expected best option (or the expected waitlist).
            For a single case with policy_dependent true, any journey in valid_options counts as BEST,
            because the priority order is your team's design.
  VALID     the result is allowed by the rules but is not the best option
  INVALID   the result breaks a rule (a journey that the rules do not allow, a wrong waitlist,
            or a group that does not fit in the seats left)
  MISSING   no result for the case

Cases with the same group_id are scored as a group: every journey must be in valid_options_alone,
the group must fit in the seats left, and the group must place at least as many travellers as the
reference result. Then each case in the group is BEST. If the group fits but places fewer travellers,
each case is VALID.
"""
import json, sys
from collections import Counter, defaultdict


def single(c, r):
    e = c["expected"]
    if r is None:
        return "MISSING"
    if e["status"] == "WAITLISTED":
        return "BEST" if r.get("status") == "WAITLISTED" else "INVALID"
    got = list(r.get("flight_ids") or [])
    if r.get("status") != "REBOOKED":
        return "INVALID"
    if got == [b["flight_id"] for b in e["best_option"]]:
        return "BEST"
    if got in e["valid_options"]:
        return "BEST" if c.get("policy_dependent") else "VALID"
    return "INVALID"


def group(cases, res):
    if any(res.get(c["case_id"]) is None for c in cases):
        return {c["case_id"]: ("MISSING" if res.get(c["case_id"]) is None else "INVALID") for c in cases}
    seats = {}
    for c in cases:
        for f in c["candidate_flights"]:
            seats[f["flight_id"]] = [f["eco_left"], f["bus_left"]]
    need = defaultdict(lambda: [0, 0])
    placed = 0
    ok = True
    for c in cases:
        r = res[c["case_id"]]
        if r.get("status") == "WAITLISTED":
            continue
        got = list(r.get("flight_ids") or [])
        if r.get("status") != "REBOOKED" or got not in c["expected"].get("valid_options_alone", c["expected"]["valid_options"]):
            ok = False
            continue
        placed += len(c["travellers"])
        n_bus = sum(1 for t in c["travellers"] if t["cabin"] == "BUSINESS")
        for fid in got:
            if fid in seats:
                need[fid][0] += len(c["travellers"]) - n_bus
                need[fid][1] += n_bus
    for fid, (eco, bus) in need.items():
        eco_left, bus_left = seats[fid]
        if bus > bus_left or eco > eco_left + (bus_left - bus):
            ok = False
    ref = sum(len(c["travellers"]) for c in cases if c["expected"]["status"] == "REBOOKED")
    out = "INVALID" if not ok else ("BEST" if placed >= ref else "VALID")
    return {c["case_id"]: out for c in cases}


def main(cases_path, results_path):
    cases = json.load(open(cases_path, encoding="utf-8"))["cases"]
    res = {r["case_id"]: r for r in json.load(open(results_path, encoding="utf-8"))["results"]}
    outcome = {}
    groups = defaultdict(list)
    for c in cases:
        if c.get("group_id"):
            groups[c["group_id"]].append(c)
        else:
            outcome[c["case_id"]] = single(c, res.get(c["case_id"]))
    for members in groups.values():
        outcome.update(group(members, res))
    tally, by_cat, lines = Counter(), defaultdict(Counter), []
    for c in cases:
        out = outcome[c["case_id"]]
        tally[out] += 1
        by_cat[c["category"]][out] += 1
        if out != "BEST":
            e = c["expected"]
            lines.append(f"{c['case_id']} {c['category']:<24} {out:<8} expected: {e['status']} "
                         + " + ".join(b["flight_no"] for b in e["best_option"]))
    n = len(cases)
    print(f"Cases: {n}")
    for k in ("BEST", "VALID", "INVALID", "MISSING"):
        print(f"  {k:<8} {tally[k]:>4}  ({100 * tally[k] / n:.1f}%)")
    print("\nBy category (BEST / total):")
    for cat in sorted(by_cat):
        print(f"  {cat:<24} {by_cat[cat]['BEST']:>3} / {sum(by_cat[cat].values())}")
    if lines:
        print("\nCases that are not BEST:")
        print("\n".join(lines))
    return 1 if tally["INVALID"] else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
