"""Phase 43a meter (Q-410, Q-413, Q-414): 10 DRY runs of the free-facts engine -> proof/pocket_meter_43a.json (numbers only).
    cd /app/backend && python3 /app/memory/product/phase43a/proof/meter_43a.py"""
import asyncio
import collections
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.colleges import pocket  # noqa: E402

RUNS = [("engineering_top200", 3, "pilot"), ("engineering_top200", 9, "pilot"), ("engineering_top200", 16, "pilot"), ("medical_top200", 1, "pilot"),
        ("medical_top200", 16, "pilot"), ("engineering_top200", 1, "other: IIT Madras"), ("engineering_top200", 160, "other: 151-200 band"),
        ("medical_top200", 2, "other: medical #2"), ("medical_top200", 70, "other: MCC tier (pos 66+)"), ("medical_top200", 55, "other: AIIMS campus tier")]
OUT = Path(__file__).with_name("pocket_meter_43a.json")


async def main():
    rows = []
    for lst, n, why in RUNS:
        t = time.time()
        rep = await pocket.run(lst, n, dry=True, qa=False)
        doc = json.loads(Path(rep["draft"]).read_text())
        tabs = {s["key"]: s["tabs"] for s in doc["sections"]}
        places = collections.Counter(p["sub_place"] for p in rep.get("photos", []) if p["sub_place"] != "main campus")
        adm = [r for t in tabs.get("admission", []) for r in t.get("rows", [])]
        first_quota = [r for t in tabs.get("admission", []) if t.get("title", "").startswith(tabs["admission"][0]["title"].replace(" (contd.)", "")) for r in t["rows"]] if tabs.get("admission") else []
        rows.append({"list": lst, "pos": n, "why": why, "college": rep["college_id"], "type": rep.get("type"), "type_from": rep.get("type_from"), "hold": rep.get("hold"),
                     "sections_with_facts": len(rep["sections_with_facts"]), "sections": rep["sections_with_facts"], "tabs": rep["q405"]["tabs"],
                     "values": rep["q405"]["values"], "without_source": rep["q405"]["without_source"],
                     "nirf_rows": sum(len(t["rows"]) for t in tabs.get("rankings", [])), "nirf_years": [t["title"] for t in tabs.get("rankings", [])],
                     "alumni": sum(len(t["rows"]) for t in tabs.get("about", []) if t.get("title", "").startswith("Famous alumni")),
                     "fees": "Not available + Official website" if any(t["kind"] == "links" for t in tabs.get("fees", [])) else ("group fee" if "fees" in tabs else "hidden"),
                     "official_site": next((l["url"] for t in tabs.get("contact", []) for l in t.get("links", []) if l["icon"] == "globe"), None),
                     "admission_rows": ({"tab": tabs["admission"][0]["title"], **{r["label"]: r["value"] for r in first_quota}} if first_quota else {}) if lst.startswith("medical") else len(adm),
                     "photos": len(rep.get("photos", [])), "photo_sub_places": dict(places), "max_per_sub_place": max(places.values(), default=0),
                     "near_duplicates_skipped": (rep.get("photo_skipped") or {}).get("near_duplicate"), "photo_found_in": [p["found_in"] for p in rep.get("photos", [])],
                     "not_available": rep["unknown"], "ai_calls": rep["ai"]["calls"], "usd": rep["ai"]["usd"], "seconds": round(time.time() - t, 1)})
        print(n, rep["college_id"], len(rep["sections_with_facts"]), rep["q405"]["without_source"], rep.get("hold") or "", flush=True)
    pilots = [r for r in rows if r["why"] == "pilot"]
    summary = {"runs": len(rows), "values": sum(r["values"] for r in rows), "q410_without_source": sum(r["without_source"] for r in rows),
               "q411_max_usd": max(r["usd"] for r in rows), "ai_calls": sum(r["ai_calls"] for r in rows),
               "q413_pilot_sections_with_facts": {r["college"]: r["sections_with_facts"] for r in pilots},
               "q414_max_per_sub_place": {r["college"]: r["max_per_sub_place"] for r in rows if r["pos"] in (1, 3, 9, 16) and r["list"].startswith("eng")},
               "slowest_s": max(r["seconds"] for r in rows)}
    OUT.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary))


asyncio.run(main())
