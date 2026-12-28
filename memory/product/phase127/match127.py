"""Phase 127 REQ-12711 + REQ-12712.
(1) College match: the WB and the new MH state-file colleges to our medical college ids (same rule as P126 match126.py: same state,
    a shared place word, >= 0.5 token overlap, private never takes a government id). The rest stay under the official name (listed).
    MH colleges matched in P111 keep their id / review note untouched.
(2) Hint flags: the owner's aggregator-built hint lines (sq2025_hints) vs our official closing ranks -> an INTERNAL flag when a hint's
    number is > 15 % away from every official closing rank of that college. Never served, never shown.
    cd /app/backend && python3 /app/memory/product/phase127/match127.py"""
import gzip
import json
import os
import re

from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
DATA = "/app/backend/data/rank/neet_state"
STOP = {"medical", "college", "hospital", "govt", "government", "institute", "of", "and", "the", "sciences", "science", "research", "centre", "dental",
        "mch", "ltd", "trust", "private", "self", "finance", "financing", "limited", "pvt"}
tok = lambda s: {t for t in re.findall(r"[a-z]+", s.lower()) if len(t) > 2}
gov = lambda t: bool(t & {"govt", "government", "gmc"})
# reviewed by hand (the official abbreviation vs our full name): same institute, same city
ALIAS = {"INSTITUTE OF PG MEDICAL EDUCATION AND RESEARCH, KOLKATA": "institute-of-post-graduate-medical-education-and-research-ko"}
# hint-flag reviews (by hand, P127)
_B = ("reviewed: the hint line lists three colleges (CNMC 15,419; Burdwan 20,946; Jalpaiguri 41,180) and this number belongs to {}, not Burdwan. "
      "Burdwan's own hint 20,946 is within 15 % of an official value. Official values kept; nothing shown.")
REVIEW = {("WB", 15419): _B.format("CNMC"), ("WB", 41180): _B.format("Jalpaiguri")}
out = {}
for st, name, fn, r1keep in (("WB", "West Bengal", "WB.json.gz", False), ("MH", "Maharashtra", "MH_p127.json.gz", True)):
    p = f"{DATA}/{fn}"
    d = json.loads(gzip.open(p, "rt", encoding="utf-8").read())
    ours = [c for c in db.colleges.find({"state": name}, {"_id": 0, "id": 1, "name": 1, "city": 1, "type": 1})
            if c.get("type") in ("Govt Medical", "AIIMS", "Deemed", "Private Medical", "Medical", "Dental")]
    r1 = {r[0] for r in d["rows"] if r[4] == "R1"} if r1keep else set()
    miss, new = [], {}
    for code, v in d["colleges"].items():
        if code in r1:
            continue  # P111's match (with its review notes) stays as it was
        a = tok(v["official"])
        best, score = None, 0.0
        for c in ours:
            b = tok(c["name"] + " " + (c.get("city") or ""))
            place = (a - STOP) & (b - STOP)
            ok = ("dental" in a) == ("dental" in b) and gov(a) == gov(b)
            A, B = a - STOP, b - STOP  # iteration-127 rule: the distinctive words must mostly agree both ways (a city alone never matches)
            sc = len(A & B) / max(len(A), len(B), 1) if place and ok else 0
            if sc > score:
                best, score = c, sc
        v["id"] = best["id"] if best and score >= 0.8 else ALIAS.get(v["official"])
        (new.__setitem__(code, v["id"]) if v["id"] else miss.append(v["official"]))
    with gzip.GzipFile(p, "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
    # hint flags (internal)
    closes = {}
    for r in d["rows"]:
        closes.setdefault(r[0], []).append(r[5])
    flags, checked = [], 0
    for h in db["sq2025_hints"].find({"state": st}, {"_id": 0, "line": 1}):
        low = h["line"].lower()
        for code, v in d["colleges"].items():
            words = [w for w in re.findall(r"[a-z]{5,}", v["official"].lower()) if w not in ("medical", "college", "hospital", "government", "institute", "sciences", "dental")]
            if words and all(w in low for w in words) and (("dental" in v["official"].lower()) == ("dental" in low)):
                nums = [int(x.replace(",", "")) for x in re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{4,7}\b", h["line"]) if not 2020 <= int(x.replace(",", "")) <= 2030]
                for n in nums:
                    checked += 1
                    if all(abs(n - c) / max(c, 1) > 0.15 for c in closes.get(code, [])):
                        flags.append({"college": v["official"], "hint": n, "hint_line": h["line"][:160], "review": REVIEW.get((st, n),
                                      "kept the official value: the hint is aggregator-built (internal only, never shown)")})
                break
    out[st] = {"matched_new": new, "unmatched_shown_under_official_name": miss, "our_medical_colleges_in_state": len(ours),
               "hints": {"hint_numbers_checked": checked, "flags_over_15pct": len(flags), "flags": flags[:40]}}
    print(st, "matched", len(new), "unmatched", len(miss), "| ours", len(ours), "| hints", checked, "flags", len(flags))
json.dump(out, open("/app/memory/product/phase127/match_and_flags.json", "w"), indent=1, ensure_ascii=False)
