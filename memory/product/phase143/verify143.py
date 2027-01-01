"""Phase 143 Q-14301..14303: every JEE + NEET chapter through the live API vs Mongo + the reviewed files."""
import json, re, sys, statistics, urllib.request
from pathlib import Path
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
from features.content.service import chapter_index  # noqa: E402
db = MongoClient("mongodb://localhost:27017")["test_database"]
D = Path("/app/backend/data/formula")
WEAK = set(json.loads((D / "weak_formulas.json").read_text())["cards"])
TOP = json.loads((D / "top_facts.json").read_text())["chapters"]
HAND = json.loads(Path("/app/memory/product/phase143/hand_top.json").read_text()).get("uncovered", {})
ND = {tuple(x) for x in json.loads(Path("/app/memory/product/phase143/not_dup.json").read_text())}
get = lambda p: json.loads(urllib.request.urlopen("http://localhost:8001/api" + p, timeout=30).read())  # noqa: E731
toks = lambda t: {w for w in re.sub(r"[^a-z0-9 ]", " ", t.lower()).split() if len(w) > 2}  # noqa: E731
THUMB = json.loads((D / "thumbs.json").read_text())
APPROVED = {k: set(v) for k, v in THUMB["approved"].items()}
import hashlib, urllib.request as _u
from concurrent.futures import ThreadPoolExecutor
SHA = {}
r = {"thumbs": 0, "thumbs_fact_led": 0, "bad_thumbs": 0, "dup_images_in_chapter": 0, "chapters": 0, "weak_shown_bio": 0, "weak_shown_all": 0, "dup_facts": 0, "coverage_gaps": 0, "over_cap": 0, "text_mismatch": 0, "must_know_wrong": 0}
tops, zar, kinds = [], [], {}
for ch in chapter_index().values():
    if ch["exam"] not in ("JEE", "NEET"):
        continue
    p = get(f"/formula/chapter/{ch['id']}")
    r["chapters"] += 1
    kinds[ch["id"]] = p["kind"]
    shown = [x for t in p["topics"] for x in t["items"]]
    w = sum(1 for x in shown if x["id"] in WEAK)
    r["weak_shown_all"] += w
    r["weak_shown_bio"] += w if "-bio-" in ch["id"] else 0
    cards = {c["id"]: c for c in db.witcards.find({"id": {"$in": [x["id"] for x in shown + p["facts"]]}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "figure": 1})}
    r["text_mismatch"] += sum(1 for x in shown + p["facts"] if x["title"] != cards[x["id"]].get("title") or x["gist"] != (cards[x["id"]].get("gist") or ""))
    f = p["facts"]
    urls = []
    for x in f:  # iteration_156: only hand-approved thumbnails; never a weak card; one picture at most once per chapter
        if x.get("figure"):
            r["thumbs"] += 1
            r["thumbs_fact_led"] += p["kind"] == "fact"
            r["bad_thumbs"] += x["id"] in WEAK or x["id"] not in APPROVED.get(ch["id"], set())
            urls.append(x["figure"]["url"])
    def _h(u):
        import time
        for t in range(5):
            if u in SHA:
                break
            try:
                SHA[u] = hashlib.sha1(_u.urlopen("http://localhost:8001" + u, timeout=60).read()).hexdigest()
            except Exception:
                time.sleep(1 + t)
        return SHA.get(u, "missing:" + u)
    with ThreadPoolExecutor(4) as ex:
        hs = list(ex.map(_h, urls))
    r["dup_images_in_chapter"] += len(hs) - len(set(hs))
    (tops if p["kind"] == "fact" else zar).append(len(f))
    r["over_cap"] += len(f) > (50 if p["kind"] == "fact" else 30)
    for i, a in enumerate(f):
        for b in f[i + 1:]:
            ta, tb = toks(a["title"] + " " + a["gist"]), toks(b["title"] + " " + b["gist"])
            if (a["title"].strip().lower() == b["title"].strip().lower() or len(ta & tb) / max(1, len(ta | tb)) >= 0.42) and (a["id"], b["id"]) not in ND and (b["id"], a["id"]) not in ND:
                r["dup_facts"] += 1
    cur = TOP.get(ch["id"], {})
    unc = len(HAND.get(ch["id"], {}))  # hand-reviewed topics with no in-scope fact card (hand_top.json)
    if cur and len({x["sec"] for x in f}) < min(cur.get("topics_with_facts", 0) - unc, len(f)):
        r["coverage_gaps"] += 1
    mk = [x["id"] for x in f if x.get("must_know")]
    if p["kind"] == "fact" and (len(mk) > 10 or set(mk) - set(cur.get("must_know", []))):
        r["must_know_wrong"] += 1
s = lambda n: [min(n), statistics.median(n), max(n)] if n else None  # noqa: E731
r["top_facts_min_med_max"] = s(tops)
r["zaroori_min_med_max"] = s(zar)
r["fact_led"] = sorted(k for k, v in kinds.items() if v == "fact")
print(json.dumps(r, indent=0))
