"""Phase 44 (Q-434..439): the batch report (medical 51-75 (Phase 52)), numbers only, over the LIVE preview data.
Per pilot college: sections live, sections with real facts, tabs, sourced facts (v3.sourced_facts), photos (+ served
size, credit, licence), fees found (an official fee document live) y/n, AI $ (cost ledger), seconds (the import run).
Q-418: published values without a source URL (every value of every live section: v3 tabs need http sources; v1 / v2
sections need http sources; a ranks row its own). Writes q434_all_54.json; prints the table.
    cd /app/backend && python3 /app/memory/product/phase43b/proof/pilot_43b.py"""
import json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges import v3  # noqa: E402

API = "http://localhost:8001/api/colleges/"
DRAFTS = Path("/app/backend/data/colleges/drafts")
BATCH = {"rows": []}  # Phase 53: every position ran singly (62 and 67 are duplicates of live #34 and #45)
HELD_NOW = set(json.loads(Path("/app/backend/data/colleges/held_official.json").read_text())["colleges"])  # withdrawn after the batch
PILOT = {r["college"]: f"medical_top200_{r['pos']}" for r in BATCH["rows"] if r["status"] == "done" and r["college"] not in HELD_NOW}
# Phase 45: two new colleges whose names are > 60 letters failed the import in the batch run (short_name too long; the
# batch then said "done": fixed to "failed") and were imported singly after the fix; their public id is the short name's
# Phase 52: the 17 held positions re-run singly after their NMC seat-matrix types were read in (types_official.json)
_L = json.loads(Path("/app/backend/data/colleges/lists/medical_top200.json").read_text())["colleges"]
_LIVE = {r["id"] for r in (lambda d: d if isinstance(d, list) else d.get("colleges") or d.get("rows"))(json.load(open("/tmp/med_idx.json"))) if r.get("has_content")}
SINGLY = {str(p): _L[p - 1]["id"] for p in range(1, 101) if _L[p - 1]["id"] in _LIVE}  # Phase 54: every live medical college in 1-100
PILOT.update({v: f"medical_top200_{k}" for k, v in ((int(k), v) for k, v in SINGLY.items())})
PUBLIC = {e["id"]: e["public_id"] for e in json.loads(Path("/app/backend/data/colleges/lists/medical_top200.json").read_text())["colleges"] if e.get("public_id")}  # list id -> public id
SECS = {r["college"]: r.get("seconds") for r in BATCH["rows"]}
http = lambda xs: [x for x in (xs or []) if str(x).startswith("http")]


def values(t: dict) -> int:
    return sum(len(t.get(k) or []) for k in ("facts", "rows", "links", "points", "steps", "chips")) + (1 if t.get("text") else 0) + (1 if t.get("head") else 0)


def college(cid: str) -> dict:
    c = json.loads(urllib.request.urlopen(API + PUBLIC.get(cid, cid), timeout=60).read())
    live = [s for s in c["stories"] if s["status"] == "published"]
    r = {"sections_live": len(live), "tabs": 0, "values": 0, "without_source": 0, "where": [], "sourced_facts": 0, "photos": 0,
         "photo_problems": [], "fees_found": False}
    site = next((s.get("data", {}).get("website") for s in c["stories"] if s["key"] == "contact"), None) or \
        next((l["url"] for s in live if s["key"] == "contact" for t in (s.get("data") or {}).get("tabs", []) for l in t.get("links", []) if l.get("icon") == "globe"), None)
    r["official_website"] = site
    # Phase 44 (CTO bug 1): computed from the live data - the viewer (tabs.ts toSections / officialSite) puts the chip on every tab
    # of every published section exactly when the live Contact names the website; no website = no chip anywhere
    r["website_on_every_section"] = bool(site)
    r["sections_with_chip"] = len(live) if site else 0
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
            if p.get("kind") == "real" and p.get("height") and int(p["width"]) > 2 * int(p["height"]):
                r["photo_problems"].append(f"{s['key']}: panorama {p.get('width')}x{p.get('height')}")
            if p.get("kind") == "real" and p.get("height") and int(p["height"]) > int(p["width"]) * 1.25:
                r["photo_problems"].append(f"{s['key']}: tall frame")
    r["sections_with_facts"] = fact_secs
    rep = json.loads(max(DRAFTS.glob(f"{PILOT[cid]}_*_report.json"), key=lambda f: f.stat().st_mtime).read_text())  # Phase 48: the newest report
    r["seconds"] = SECS.get(cid)
    r["qa_failing"] = sum(int(x.split("failing ")[1].split()[0]) for x in (rep.get("qa") or {}).get("tail", []) if "failing " in x and " end " not in x)
    r["qa_variants"] = sum(1 for x in (rep.get("qa") or {}).get("tail", []) if "failing " in x and " end " not in x)
    r["sub_places"] = [p["sub_place"] for p in rep.get("photos", [])]
    led = [json.loads(l) for l in (DRAFTS / "cost_ledger.jsonl").read_text().splitlines() if l.strip()]
    mine = [x for x in led if x.get("college") == cid and x.get("kind") == "vision"]  # Phase 48: the vision calls (the per-run lines repeat their sum)
    r["ai_usd"] = round(sum(x.get("usd", 0) for x in mine), 5)
    r["ai_calls"] = sum(x.get("ai_calls", 0) for x in mine)
    return r


def main():
    out = {cid: college(cid) for cid in PILOT}
    out["_totals"] = {"no_website_chip": sorted(k for k, v in out.items() if not v["website_on_every_section"]), "q418_without_source": sum(v["without_source"] for v in out.values()), "vision_usd_max_college": max(v["ai_usd"] for v in out.values() if isinstance(v, dict) and "ai_usd" in v), "ai_usd": sum(v["ai_usd"] for v in out.values() if isinstance(v, dict) and "ai_usd" in v),
                      "photo_problems": sum(len(v["photo_problems"]) for k, v in out.items() if k != "_totals")}
    Path(__file__).with_name("q434_all_54.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print("college | live | with facts | tabs | sourced facts | photos | fees | AI $ | s | no source | qa failing/variants")
    for cid in PILOT:
        v = out[cid]
        print(f"{cid[:28]} | {v['sections_live']} | {v['sections_with_facts']} | {v['tabs']} | {v['sourced_facts']} | {v['photos']} | {'y' if v['fees_found'] else 'n'} | {v['ai_usd']:.4f} | {v['seconds']} | {v['without_source']} {v['where'][:3]} | {v['qa_failing']}/{v['qa_variants']}")
    print(json.dumps(out["_totals"]))


main()
