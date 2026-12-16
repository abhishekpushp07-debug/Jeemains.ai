"""Phase 57 (REQ-1232..1235): the engineering v2 rollout, positions 1-50, in 2 batches (1-25, 26-50).

    python -m features.colleges.eng_v2_batch prep              # data/colleges/eng_v2/_batch57.json: site, Wikipedia title, who
    python -m features.colleges.eng_v2_batch run <1|2>         # one clean run per college (site_facts, own answer cache each)
    python -m features.colleges.eng_v2_batch report <1|2>      # one row per college -> phase57/batch<n>.json + .md
Then `python -m features.colleges.eng_v2 apply <ids>` (the ids are added to `rollout` in the template file first).
Sources: the college's own website (from its live Contact section) and the English Wikipedia article named by its
Wikidata item's sitelink (read from the item's HTML page, which robots.txt allows). No item / no sitelink: no Wikipedia,
recorded. Nothing is guessed.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import requests

from features.colleges.research import net

DATA = Path(__file__).resolve().parents[2] / "data" / "colleges"
OUT = DATA / "eng_v2"
PHASE = int(os.environ.get("ENG_V2_PHASE", "57"))  # 57: positions 1-50; 58: positions 51-100 (batches 3 = 51-75, 4 = 76-100)
RANGE = {57: (1, 50, 25), 58: (51, 100, 75)}[PHASE]
BATCH = OUT / f"_batch{PHASE}.json"
REPORT = Path(f"/app/memory/product/phase{PHASE}")
API = "http://localhost:8001/api/colleges"


def prep() -> dict:
    S = requests.Session()
    idx = sorted([r for r in S.get(f"{API}/index?stream=engineering", timeout=60).json()["colleges"]
                  if r.get("has_content") and not r["id"].startswith("test-") and r.get("list_pos") and RANGE[0] <= r["list_pos"] <= RANGE[1]], key=lambda r: r["list_pos"])
    from features.colleges import eng_v2
    pil = set(eng_v2.pilots())
    out = {}
    for r in idx:
        if r["id"] in pil:
            continue
        c = S.get(f"{API}/{r['id']}", timeout=60).json()
        st = {s["key"]: (s.get("data") or {}) for s in c["stories"]}
        site = next((l["url"] for t in st.get("contact", {}).get("tabs", []) for l in t.get("links", []) if l.get("icon") == "globe"), None) or st.get("contact", {}).get("website")
        about_src = json.dumps(st.get("about", {}).get("tabs", [{}])[0].get("sources", [])) if st.get("about", {}).get("tabs") else ""
        qids = re.findall(r"wikidata.org/wiki/(Q\d+)", about_src) or re.findall(r"wikidata.org/wiki/(Q\d+)", json.dumps(st.get("about", {})))
        if not qids:  # the item the college's own sections cite most (its Wikidata facts), never a search
            import collections
            qids = [q for q, _ in collections.Counter(re.findall(r"wikidata.org/wiki/(Q\d+)", json.dumps(c))).most_common(1)]
        qid, title, why = (qids[0] if qids else None), None, None
        if qid:
            try:
                html = net.fetch(f"https://www.wikidata.org/wiki/{qid}")[0].decode("utf-8", "replace")
                m = re.search(r'href="https://en\.wikipedia\.org/wiki/([^"#?]+)"', html)
                title = m.group(1) if m else None
                why = None if title else "Wikidata item has no English Wikipedia article"
            except net.Unreachable as x:
                why = f"Wikidata: {x}"
        else:
            why = "no Wikidata item on the About section"
        place = ", ".join(x for x in (c.get("city"), c.get("state")) if x)
        out[r["id"]] = {"pos": r["list_pos"], "batch": (1 if r["list_pos"] <= RANGE[2] else 2) + (2 if PHASE == 58 else 0), "name": c["name"], "site": site, "wikidata": qid, "title": title,
                        "about": f"{c['name']} ({c.get('short')}), {place}; this campus only, skip facts about its other campuses or other institutes", "notes": [why] if why else []}
    BATCH.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def run(batch: int, par: int = 4) -> None:
    ids = [k for k, v in json.loads(BATCH.read_text()).items() if v["batch"] == batch]
    (OUT / "_cache").mkdir(exist_ok=True)
    import concurrent.futures

    def one(cid):  # one process per college (net.py keeps 1 request / s per host inside it), its own answer cache
        env = {**os.environ, "SITE_FACTS_CACHE": str(OUT / "_cache" / f"{cid}.json")}
        with open(f"/tmp/b57_{cid}.log", "w") as log:
            return subprocess.run([sys.executable, "-m", "features.colleges.research.site_facts", "run", cid], env=env, stdout=log, stderr=subprocess.STDOUT,
                                  cwd=str(Path(__file__).resolve().parents[2]), timeout=1800).returncode
    with concurrent.futures.ThreadPoolExecutor(par) as ex:
        print(dict(zip(ids, ex.map(one, ids))))


SEG = None


def report(batch: int) -> list:
    from features.colleges import eng_v2
    b = json.loads(BATCH.read_text())
    K = eng_v2.C()["facility_keys"]
    rows = []
    S = requests.Session()
    for cid, v in b.items():
        if v["batch"] != batch:
            continue
        f = OUT / f"{cid}.json"
        rec = json.loads(f.read_text()) if f.exists() else {"facts": [], "dropped": [], "problems": [{"problem": "no run"}], "cost": {"usd": 0, "calls": 0}, "official_pages": 0}
        F = eng_v2.clean(rec["facts"])
        fac = [k for k, keys in K.items() if any(F.get(x) for x in keys)]
        facility_facts = sum(len(F.get(x, [])) for keys in K.values() for x in keys)
        c = S.get(f"{API}/{cid}?cover=1", timeout=60).json()
        refusals = [f"{p.get('url', '')[:70]}: {p['problem'][:90]}" for p in rec["problems"] if p.get("problem")] + v["notes"]
        if facility_facts < 3:
            refusals.append(f"fewer than 3 verified facility facts ({facility_facts}): only the sections with facts are v2")
        usd = sum(json.loads(l)["usd"] for l in open(DATA / "drafts" / "cost_ledger.jsonl") if '"kind": "extract"' in l and json.loads(l).get("college") == cid)
        rec["cost"]["usd"], rec["cost"]["calls"] = round(usd, 5), sum(1 for l in open(DATA / "drafts" / "cost_ledger.jsonl") if '"kind": "extract"' in l and json.loads(l).get("college") == cid and json.loads(l).get("ai_calls"))
        rows.append({"pos": v["pos"], "college": cid, "sections": len([s for s in c["stories"] if s["status"] == "published"]), "facility_segments": len(fac),
                     "facts": len(rec["facts"]), "dropped": len(rec["dropped"]), "official_pages": rec.get("official_pages"), "usd": rec["cost"]["usd"],
                     "calls": rec["cost"]["calls"], "refusals": refusals})
    rows.sort(key=lambda r: r["pos"])
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / f"batch{batch}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    md = [f"# Phase {PHASE} batch {batch} (positions {({1: '1-25', 2: '26-50', 3: '51-75', 4: '76-100'})[batch]})", "",
          "| # | college | sections | facility segs | facts | dropped | pages | $ | refusals / notes |", "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['pos']} | {r['college']} | {r['sections']} | {r['facility_segments']} | {r['facts']} | {r['dropped']} | {r['official_pages']} | {r['usd']:.4f} | {'; '.join(r['refusals']) or '-'} |" for r in rows]
    md += ["", f"Total AI $: {sum(r['usd'] for r in rows):.4f} over {len(rows)} colleges"]
    (REPORT / f"batch{batch}.md").write_text("\n".join(md) + "\n")
    return rows


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    cmd = sys.argv[1]
    if cmd == "prep":
        r = prep()
        print(json.dumps({k: (v["site"], v["title"], v["notes"]) for k, v in r.items()}, indent=0)[:6000])
    elif cmd == "run":
        run(int(sys.argv[2]))
    elif cmd == "report":
        for r in report(int(sys.argv[2])):
            print(json.dumps(r)[:300])
