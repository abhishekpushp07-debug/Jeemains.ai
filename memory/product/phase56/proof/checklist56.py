"""Phase 56 Q-537 / Q-535 / Q-536 checklist over the live API: every tab of the 5 pilots is segment cards (icon, title,
1-4 chips, a source line), the Facilities grid, link rows or a cut-off list; no raw labels, placeholders or copied adjectives.
python3 checklist56.py"""
import json, re, sys, urllib.request
sys.path.insert(0, "/app/backend")
from features.colleges.research.site_facts import ADJECTIVES
API = "http://localhost:8001/api/colleges"
P = ["iit-bombay", "iit-delhi", "nit-trichy", "bits-pilani", "vellore-institute-of-technology-vellore"]
ICONS = {"college", "users", "pin", "star", "trophy", "medal", "target", "rocket", "formula", "check", "gem", "home", "food", "book", "flask", "dumbbell", "plus", "wifi", "bus", "bank", "bolt", "sparkle", "atom", "shield"}
RAW = re.compile(r"\[\d+ Years? Program|_[a-z]|\bNone\b|\bnull\b|\bundefined\b|\{|\}|TBD|lorem|Loading|Not available", re.I)
import requests
_S = requests.Session()  # one kept-alive connection (urllib opened a socket per call and ran out of ports)
get = lambda u: _S.get(API + u, timeout=60).json()
out, bad = {}, []
for cid in P:
    c = get(f"/{cid}?cover=1")
    secs, fac = 0, 0
    if len((c.get("eng") or {}).get("chips", [])) != 3 or not c["eng"].get("type_chip"):
        bad.append((cid, "hero", "needs a type chip + 3 stat chips"))
    for s in c["stories"]:
        if s["status"] != "published":
            continue
        d = get(f"/{cid}/section/{s['key']}")["data"]
        if not d.get("v2e"):
            bad.append((cid, s["key"], "not a v2 section"))
            continue
        secs += 1
        for i, t in enumerate(d["tabs"]):
            words = " ".join(str(x.get(k, "")) for x in (t.get("rows") or []) + (t.get("links") or []) for k in ("label", "sub", "value")) + " " + str(t.get("title") or "")
            if t["kind"] == "segments":
                for g in t["segments"]:
                    if g["icon"] not in ICONS or not g["title"] or not (1 <= len(g["chips"]) <= 4) or not g["sources"]:
                        bad.append((cid, s["key"], i, "segment needs icon/title/1-4 chips/source", g["title"]))
                    if g.get("claim") and g.get("claim_label") != "As stated by the college":
                        bad.append((cid, s["key"], i, "claim label"))
                    words_g = " ".join(g["chips"])
                    if ADJECTIVES.search(words_g) or RAW.search(words_g):
                        bad.append((cid, s["key"], i, "raw label / adjective", words_g[:80]))
                if s["key"] == "hostel_life":
                    fac += len(t["segments"])
            elif t["kind"] == "grid":
                if len(t["grid"]) != 10 or not all(x["icon"] in ICONS for x in t["grid"]):
                    bad.append((cid, s["key"], i, "grid needs 10 icon tiles"))
            elif t["kind"] == "list":
                if not t.get("rows") or (s["key"] == "admission" and not all(r.get("link") for r in t["rows"])):
                    bad.append((cid, s["key"], i, "list rows / links"))
            elif t["kind"] != "links":
                bad.append((cid, s["key"], i, f"kind {t['kind']} is not segmented"))
            if t["kind"] in ("list", "links") and (ADJECTIVES.search(words) or RAW.search(words)):
                bad.append((cid, s["key"], i, "raw label / adjective", words[:80]))
    out[cid] = {"sections": secs, "facility_segments": fac}
med = lambda xs: sorted(xs)[len(xs) // 2]
print(json.dumps({"per_college": out, "Q-536 sections median": med([v["sections"] for v in out.values()]),
                  "Q-535 facility segments median": med([v["facility_segments"] for v in out.values()]), "Q-537 failing": bad}, indent=1))
