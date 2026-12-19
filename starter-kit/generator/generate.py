"""Generate the Storm Desk starter-kit dataset (organisers only).

Writes, into --out:
  airports.csv          about 60 airports
  flights.csv           about 1,400 flights over two days (23 and 24 December 2026), capacity per cabin
  bookings.csv          one row for each traveller on each flight, with random vacant seats
  storm.json            the confirmed list of cancelled flights (LHR closed 18:00 to 21:00 UTC on 23 Dec)
  sample-pnrs.txt       20 PNRs to try the agent actions
  sample-ops-notes.csv  40 operations notes that teams can use to test the priority recalculation

Run:  python3 generate_dataset.py --seed 2026 --out ./data
The same seed always gives the same data. A different seed gives a different dataset.
"""
import argparse, csv, json, os, random
from datetime import datetime, timedelta

DAY0 = datetime(2026, 12, 23)
CLOSE_START, CLOSE_END = 18 * 60, 21 * 60
MCT_SHORT, MCT_LONG = 60, 90
PNR_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

# code: (city, country, block minutes from LHR, daily frequency each way)
AIRPORTS = {
    "EDI": ("Edinburgh", "GB", 85, 14), "GLA": ("Glasgow", "GB", 85, 12), "MAN": ("Manchester", "GB", 60, 12),
    "ABZ": ("Aberdeen", "GB", 95, 8), "BHD": ("Belfast", "GB", 80, 8), "NCL": ("Newcastle", "GB", 70, 7),
    "JER": ("Jersey", "JE", 60, 5), "INV": ("Inverness", "GB", 95, 5), "DUB": ("Dublin", "IE", 80, 14),
    "AMS": ("Amsterdam", "NL", 70, 14), "CDG": ("Paris", "FR", 75, 14), "FRA": ("Frankfurt", "DE", 95, 13),
    "MAD": ("Madrid", "ES", 140, 11), "FCO": ("Rome", "IT", 150, 10), "ZRH": ("Zurich", "CH", 100, 11),
    "MUC": ("Munich", "DE", 110, 11), "BCN": ("Barcelona", "ES", 130, 11), "LIS": ("Lisbon", "PT", 160, 8),
    "CPH": ("Copenhagen", "DK", 110, 8), "ARN": ("Stockholm", "SE", 155, 7), "OSL": ("Oslo", "NO", 130, 7),
    "VIE": ("Vienna", "AT", 130, 8), "BRU": ("Brussels", "BE", 65, 9), "GVA": ("Geneva", "CH", 100, 10),
    "MXP": ("Milan", "IT", 115, 9), "ATH": ("Athens", "GR", 225, 5), "PRG": ("Prague", "CZ", 115, 6),
    "WAW": ("Warsaw", "PL", 150, 6), "BUD": ("Budapest", "HU", 145, 5), "HEL": ("Helsinki", "FI", 175, 5),
    "NCE": ("Nice", "FR", 115, 6), "DUS": ("Dusseldorf", "DE", 85, 7), "HAM": ("Hamburg", "DE", 95, 6),
    "BER": ("Berlin", "DE", 110, 8), "LYS": ("Lyon", "FR", 95, 5), "AGP": ("Malaga", "ES", 165, 5),
    "OPO": ("Porto", "PT", 135, 4), "SVQ": ("Seville", "ES", 155, 3), "VCE": ("Venice", "IT", 125, 4),
    "BLQ": ("Bologna", "IT", 125, 3), "STR": ("Stuttgart", "DE", 100, 4), "IST": ("Istanbul", "TR", 235, 5),
    "JFK": ("New York", "US", 470, 6), "BOS": ("Boston", "US", 430, 3), "ORD": ("Chicago", "US", 530, 3),
    "IAD": ("Washington", "US", 490, 3), "MIA": ("Miami", "US", 590, 2), "LAX": ("Los Angeles", "US", 660, 3),
    "SFO": ("San Francisco", "US", 655, 2), "YYZ": ("Toronto", "CA", 470, 3), "DXB": ("Dubai", "AE", 420, 4),
    "DOH": ("Doha", "QA", 400, 3), "DEL": ("Delhi", "IN", 520, 3), "BOM": ("Mumbai", "IN", 560, 3),
    "BLR": ("Bengaluru", "IN", 610, 2), "SIN": ("Singapore", "SG", 780, 2), "HKG": ("Hong Kong", "HK", 760, 2),
    "NRT": ("Tokyo", "JP", 750, 1), "JNB": ("Johannesburg", "ZA", 660, 1), "GRU": ("Sao Paulo", "BR", 700, 1),
}
LONG = {c for c, v in AIRPORTS.items() if v[2] >= 400}
FIRST = ["Aarav", "Ananya", "Rohan", "Isha", "Vikram", "Meera", "Kabir", "Diya", "Arjun", "Priya", "Oliver", "Amelia",
         "George", "Isla", "Harry", "Ava", "Jack", "Mia", "Noah", "Sophie", "Liam", "Emma", "Lucas", "Chloe", "Mateo",
         "Lucia", "Hugo", "Elena", "Luca", "Giulia", "Finn", "Freya", "Omar", "Layla", "Yusuf", "Sara", "Chen", "Mei",
         "Hiroshi", "Yuki", "Kwame", "Amara", "Diego", "Valentina", "Aisha", "Tariq", "Nadia", "Ivan", "Grace", "Ethan"]
LAST = ["Sharma", "Iyer", "Nair", "Mehta", "Rao", "Kapoor", "Singh", "Patel", "Reddy", "Menon", "Smith", "Jones",
        "Taylor", "Brown", "Williams", "Wilson", "Evans", "Thomas", "Murphy", "Kelly", "Byrne", "Walsh", "Garcia",
        "Martin", "Bernard", "Dubois", "Rossi", "Bianchi", "Muller", "Schmidt", "Jansen", "de Vries", "Nielsen",
        "Larsen", "Kowalski", "Novak", "Haddad", "Khan", "Rahman", "Chen", "Wang", "Tanaka", "Sato", "Mensah",
        "Okafor", "Silva", "Costa", "Ivanova", "Fischer", "Moreau"]
NOTES_GOOD = [
    ("Travelling to attend a funeral on 24 December", "compassionate"),
    ("Travelling for a scheduled medical procedure on 24 December", "medical"),
    ("Needs insulin; supply runs out in 24 hours", "medical"),
    ("Wheelchair user, needs assistance at LHR", "mobility"),
    ("Pregnant, 32 weeks", "medical"),
    ("Travelling with a 4-month-old infant", "family"),
    ("Unaccompanied minor, 12 years old", "minor"),
    ("Passenger is 88 years old and travelling alone", "age"),
    ("Organ transplant patient, must reach hospital", "medical"),
    ("Going to see a parent in intensive care", "compassionate"),
    ("Needs oxygen on board; doctor's letter on file", "medical"),
    ("Has a connecting cruise departing on 24 December", "time-critical"),
    ("Visiting family for Christmas", "standard"),
    ("Business meeting, can travel any time on 24 December", "standard"),
]


def iso(m):
    return (DAY0 + timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:00+00:00")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="./data")
    a = ap.parse_args()
    r = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)

    # ---------- flights ----------
    flights, fno = [], {}
    fid = 0
    for day in (0, 1):
        for code, (city, cc, block, freq) in AIRPORTS.items():
            for direction in ("out", "in"):
                for k in range(freq):
                    span = 16 * 60
                    t = 6 * 60 + int(k * span / max(freq, 1)) + r.randint(0, max(5, span // max(freq, 1) // 3))
                    t -= t % 5
                    dep = day * 1440 + t
                    a_, b_ = ("LHR", code) if direction == "out" else (code, "LHR")
                    key = (a_, b_, t)
                    if key not in fno:
                        fno[key] = f"NM {100 + len(fno)}"
                    fid += 1
                    long_ = code in LONG
                    flights.append({"flight_id": f"F{fid:05d}", "flight_no": fno[key], "origin": a_, "destination": b_,
                                    "haul": "LONG" if long_ else "SHORT", "dep": dep, "arr": dep + block,
                                    "eco_seats": 220 if long_ else 168, "bus_seats": 40 if long_ else 12})
    flights.sort(key=lambda f: f["dep"])
    for f in flights:
        lf = r.uniform(0.86, 0.99) if 16 * 60 <= f["dep"] % 1440 <= 21 * 60 else r.uniform(0.72, 0.97)
        f["eco_free"] = f["eco_seats"] - int(round(f["eco_seats"] * lf))
        f["bus_free"] = f["bus_seats"] - int(round(f["bus_seats"] * min(1.0, lf + r.uniform(-0.1, 0.05))))
        f["bus_free"] = max(0, min(f["bus_seats"], f["bus_free"]))

    # ---------- bookings ----------
    pnrs, rows, tid = set(), [], 0

    def new_pnr():
        while True:
            p = "".join(r.choice(PNR_CHARS) for _ in range(6))
            if p not in pnrs:
                pnrs.add(p)
                return p

    def party_size():
        return r.choices([1, 2, 3, 4], weights=[55, 25, 12, 8])[0]

    def take(f, cabin, n):
        key = "eco_free" if cabin == "ECONOMY" else "bus_free"
        cap = f["eco_seats"] if cabin == "ECONOMY" else f["bus_seats"]
        used_left = f.get("_" + key, cap - f[key])        # seats to sell = capacity - free seats
        if used_left < n:
            return False
        f["_" + key] = used_left - n
        return True

    def add_pnr(legs, cabin, n):
        nonlocal tid
        p = new_pnr()
        last = r.choice(LAST)
        tier = r.choices(["NONE", "SILVER", "GOLD", "PLATINUM"], weights=[74, 15, 8, 3])[0]
        booked = iso(-r.randint(3 * 1440, 150 * 1440) + r.randint(0, 1439))
        connecting = "Y" if len(legs) == 2 else "N"
        travellers = []
        for i in range(n):
            tid += 1
            travellers.append((f"T{tid:06d}", r.choice(FIRST), last if i == 0 or r.random() < 0.8 else r.choice(LAST),
                               tier if i == 0 else r.choices(["NONE", tier], weights=[60, 40])[0],
                               "Y" if r.random() < 0.004 else "N"))
        for leg_no, f in enumerate(legs, 1):
            for t_id, fn, ln, tr, med in travellers:
                rows.append([p, t_id, leg_no, fn, ln, f["flight_id"], cabin, tr, med, connecting, booked])

    by_route_day = {}
    for f in flights:
        by_route_day.setdefault((f["origin"], f["destination"], f["dep"] // 1440), []).append(f)

    # connecting journeys first: inbound to LHR, then outbound from LHR 1 to 5 hours later
    outbound = [f for f in flights if f["origin"] == "LHR"]
    for f in [f for f in flights if f["destination"] == "LHR"]:
        all_cands = [g for g in outbound if g["destination"] != f["origin"]
                     and f["arr"] + (MCT_LONG if "LONG" in (f["haul"], g["haul"]) else MCT_SHORT) <= g["dep"] <= f["arr"] + 300]
        for cabin in ("ECONOMY", "BUSINESS"):
            cap = f["eco_seats"] if cabin == "ECONOMY" else f["bus_seats"]
            free = f["eco_free"] if cabin == "ECONOMY" else f["bus_free"]
            target = int((cap - free) * r.uniform(0.25, 0.45))
            tries = 0
            while target > 0 and tries < 60:
                tries += 1
                n = min(party_size(), target)
                cands = all_cands
                if not cands:
                    break
                g = r.choice(cands)
                if take(f, cabin, n):
                    if take(g, cabin, n):
                        add_pnr([f, g], cabin, n)
                        target -= n
                    else:
                        key = "_eco_free" if cabin == "ECONOMY" else "_bus_free"
                        f[key] += n

    # point-to-point fills the rest of each flight
    for f in flights:
        for cabin in ("ECONOMY", "BUSINESS"):
            key = "_eco_free" if cabin == "ECONOMY" else "_bus_free"
            cap = f["eco_seats"] if cabin == "ECONOMY" else f["bus_seats"]
            free = f["eco_free"] if cabin == "ECONOMY" else f["bus_free"]
            left = f.get(key, cap - free)
            while left > 0:
                n = min(party_size(), left)
                take(f, cabin, n)
                add_pnr([f], cabin, n)
                left -= n

    # ---------- storm ----------
    def cancelled(f):
        t = f["dep"] if f["origin"] == "LHR" else f["arr"]
        return f["dep"] < 1440 and CLOSE_START <= t < CLOSE_END
    storm = [f["flight_id"] for f in flights if cancelled(f)]
    storm_set = set(storm)
    affected = sorted({row[0] for row in rows if row[5] in storm_set})

    # ---------- write ----------
    with open(os.path.join(a.out, "airports.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["iata", "city", "country", "haul_from_lhr"])
        w.writerow(["LHR", "London Heathrow", "GB", "HUB"])
        for c, (city, cc, block, freq) in AIRPORTS.items():
            w.writerow([c, city, cc, "LONG" if c in LONG else "SHORT"])
    with open(os.path.join(a.out, "flights.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["flight_id", "flight_no", "origin", "destination", "haul", "dep_time", "arr_time", "eco_seats", "bus_seats"])
        for f in flights:
            w.writerow([f["flight_id"], f["flight_no"], f["origin"], f["destination"], f["haul"], iso(f["dep"]), iso(f["arr"]), f["eco_seats"], f["bus_seats"]])
    with open(os.path.join(a.out, "bookings.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pnr", "traveller_id", "leg", "first_name", "last_name", "flight_id", "cabin", "loyalty_tier", "medical_emergency", "connecting", "booked_at"])
        w.writerows(rows)
    with open(os.path.join(a.out, "storm.json"), "w", encoding="utf-8") as fh:
        json.dump({"event_id": "STORM-01", "event_time": iso(CLOSE_START + 5), "flight_ids": storm}, fh, indent=1)
    with open(os.path.join(a.out, "sample-pnrs.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(r.sample(affected, 20)) + "\n")
    picks = r.sample(affected, 100)
    with open(os.path.join(a.out, "sample-ops-notes.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["pnr", "note"])
        for p in picks[:40]:
            w.writerow([p, r.choice(NOTES_GOOD)[0]])

    # ---------- summary ----------
    travellers = len({row[1] for row in rows})
    seats = sum(f["eco_seats"] + f["bus_seats"] for f in flights)
    affected_trav = len({row[1] for row in rows if row[0] in set(affected)})
    print(f"flights: {len(flights)} ({len(flights) // 2} a day), booking rows: {len(rows)}, travellers: {travellers}, PNRs: {len(pnrs)}")
    print(f"load factor: {len(rows) / seats:.1%}, vacant seats: {seats - len(rows)}")
    print(f"connecting PNRs: {sum(1 for row in rows if row[9] == 'Y' and row[2] == 1)} traveller-journeys, medical flags: {sum(1 for row in rows if row[8] == 'Y')}")
    print(f"storm: {len(storm)} cancelled flights, {len(affected)} affected PNRs, {affected_trav} affected travellers")


if __name__ == "__main__":
    main()
