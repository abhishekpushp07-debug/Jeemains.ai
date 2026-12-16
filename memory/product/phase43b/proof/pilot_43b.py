"""Phase 43b pocket g (REQ-1075, Q-418/420/421/424, JRN-591): the pilot report, numbers only, over the LIVE preview data.
Per pilot college: sections live, sections with real facts, tabs, sourced facts (v3.sourced_facts), photos (+ served
size, credit, licence), fees found (an official fee document live) y/n, AI $ (cost ledger), seconds (the import run).
Q-418: published values without a source URL (every value of every live section: v3 tabs need http sources; v1 / v2
sections need http sources; a ranks row its own). Writes pilot_43b.json; prints the table.
    cd /app/backend && python3 /app/memory/product/phase43b/proof/pilot_43b.py"""
import json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges import v3  # noqa: E402

API = "http://localhost:8001/api/colleges/"
DRAFTS = Path("/app/backend/data/colleges/drafts")
PILOT = {"iit-bombay": "engineering_top200_3", "nit-trichy": "engineering_top200_9", "vellore-institute-of-technology-vellore": "engineering_top200_16",
         "aiims-delhi-new-delhi": "medical_top200_1", "madras-medical-college-and-government-general-hospital-chenn": "medical_top200_16"}
http = lambda xs: [x for x in (xs or []) if str(x).startswith("http")]


def values(t: dict) -> int:
    return sum(len(t.get(k) or []) for k in ("facts", "rows", "links", "points", "steps", "chips")) + (1 if t.get("text") else 0) + (1 if t.get("head") else 0)


def college(cid: str) -> dict:
    c = json.loads(urllib.request.urlopen(API + cid, timeout=60).read())
    live = [s for s in c["stories"] if s["status"] == "published"]
    r = {"sections_live": len(live), "tabs": 0, "values": 0, "without_source": 0, "where": [], "sourced_facts": 0, "photos": 0,
         "photo_problems": [], "fees_found": False, "website_on_every_section": True}
    site = next((s.get("data", {}).get("website") for s in c["stories"] if s["key"] == "contact"), None) or \
        next((l["url"] for s in live if s["key"] == "contact" for t in (s.get("data") or {}).get("tabs", []) for l in t.get("links", []) if l.get("icon") == "globe"), None)
    r["official_website"] = site
    fact_secs = 0
    for s in live:
        d = s.get("data") or {}
        n = v3.sourced_facts(d)
        r["sourced_facts"] += n
        if d.get("format") == v3.FORMAT:
            for t in d.get("tabs", []):
                r["tabs"] += 1
                k = values(t)
                r["values"] += k
                if k and not http(t.get("sources")):
                    r["without_source"] += k
                    r["where"].append(f"{s['key']}: {t.get('title')}")
                if t.get("kind") == "ranks":
                    bad = [x for x in t.get("rows", []) if not str(x.get("source", "")).startswith("http")]
                    r["without_source"] += len(bad)
            facts = not (s["key"] == "fees" and all(t.get("kind") == "links" for t in d.get("tabs", [])))
            if s["key"] == "fees" and facts:
                r["fees_found"] = True
        else:  # a v1 / v2 section kept live (never downgrade)
            r["tabs"] += 1
            k = max(n, 1)
            r["values"] += k
            if not http(d.get("sources")):
                r["without_source"] += k
                r["where"].append(f"{s['key']} (v1/v2)")
            facts = n > 0
            if s["key"] == "fees" and n > 0:
                r["fees_found"] = True
        fact_secs += 1 if facts else 0
        for p in s.get("pictures") or []:
            r["photos"] += 1
            if p.get("kind") == "real" and (not p.get("credit") or not p["credit"].get("author") or not p["credit"].get("license")):
                r["photo_problems"].append(f"{s['key']}: no credit")
            if p.get("kind") == "real" and int(p.get("width") or 0) < 720:
                r["photo_problems"].append(f"{s['key']}: {p.get('width')} px")
            if p.get("kind") == "real" and p.get("height") and int(p["height"]) > int(p["width"]) * 1.25:
                r["photo_problems"].append(f"{s['key']}: tall frame")
    r["sections_with_facts"] = fact_secs
    rep = json.loads((DRAFTS / f"{PILOT[cid]}_{cid}_report.json").read_text())
    secs = json.loads(Path(__file__).with_name("import_seconds_43b.json").read_text())  # the pocket c import runs (engine + qa)
    r["seconds"] = secs[cid]["total_s"]
    r["engine_seconds"] = secs[cid]["engine_s"]
    r["sub_places"] = [p["sub_place"] for p in rep.get("photos", [])]
    led = [json.loads(l) for l in (DRAFTS / "cost_ledger.jsonl").read_text().splitlines() if l.strip()]
    mine = [x for x in led if x.get("college") == cid]
    r["ai_usd"] = round(sum(x.get("usd", 0) for x in mine), 2)
    r["ai_calls"] = sum(x.get("ai_calls", 0) for x in mine)
    return r


def main():
    out = {cid: college(cid) for cid in PILOT}
    out["_totals"] = {"q418_without_source": sum(v["without_source"] for v in out.values()), "ai_usd": sum(v["ai_usd"] for v in out.values() if isinstance(v, dict) and "ai_usd" in v),
                      "photo_problems": sum(len(v["photo_problems"]) for k, v in out.items() if k != "_totals")}
    Path(__file__).with_name("pilot_43b.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print("college | live | with facts | tabs | sourced facts | photos | fees | AI $ | s | no source")
    for cid in PILOT:
        v = out[cid]
        print(f"{cid[:28]} | {v['sections_live']} | {v['sections_with_facts']} | {v['tabs']} | {v['sourced_facts']} | {v['photos']} | {'y' if v['fees_found'] else 'n'} | {v['ai_usd']:.2f} | {v['seconds']} | {v['without_source']} {v['where'][:3]}")
    print(json.dumps(out["_totals"]))


main()
