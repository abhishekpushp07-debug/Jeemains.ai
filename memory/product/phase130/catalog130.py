"""Phase 130 REQ-13015..13019: a names-only medical college page for every college in the served state rows.
Joins, in order (never automatic beyond an exact normalised name in the same state):
  1. the state file's own link (colleges[code].id, set in its phase) -> that existing college page
  2. exact table: normalised official name == an existing medical page's name (same state) -> that page
  3. reviewed fuzzy: catalog_review130.json (hand-reviewed decisions); candidates are only proposed here, never applied unreviewed
  4. otherwise: its own names-only page "sq-<state>-<code>" (official name as printed, state, city where printed, govt/private as printed)
MCC names enrich a page only by an exact normalised name in the same state (the MCC address then gives the city as printed).
Two state names are never merged into one page unless the review table says so (REQ-13018). Output: data/rank/neet_state/catalog_p130.json.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase130/catalog130.py [candidates]"""
import gzip
import json
import os
import re
import sys

from pymongo import MongoClient

D = "/app/backend/data/rank/neet_state/"
FILES = {"MH": "MH_p127", "BR": "BR_p126", "KL": "KL", "WB": "WB", "TN": "TN", "MP": "MP", "PB": "PB", "DL": "DL_p130", "RJ": "RJ_p130b"}
NAME = {"MH": "Maharashtra", "BR": "Bihar", "KL": "Kerala", "WB": "West Bengal", "TN": "Tamil Nadu", "MP": "Madhya Pradesh", "PB": "Punjab", "DL": "Delhi", "RJ": "Rajasthan"}
AB = {"govt": "government", "goverment": "government", "gmc": "government medical college", "mc": "medical college", "instt": "institute", "inst": "institute",
      "med": "medical", "col": "college", "dc": "dental college", "ims": "institute of medical sciences", "sci": "sciences"}
STOP = {"and", "the", "of", "hospital", "hospitals", "research", "centre", "center", "&"}
REVIEW = "/app/memory/product/phase130/catalog_review130.json"


def norm(s: str) -> str:
    w = []
    for t in re.findall(r"[a-z0-9]+", s.lower().replace("&", " and ")):
        w += AB.get(t, t).split()
    return " ".join(t for t in w if t not in STOP)


def toks(s):
    return set(norm(s).split()) - {"medical", "college", "government", "institute", "sciences", "dental"}


db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
pages = list(db["colleges"].find({"stream": "medical"}, {"_id": 0, "id": 1, "name": 1, "city": 1, "state": 1}))
mcc = json.load(open("/app/backend/data/colleges/neet/mcc_2025.json"))["institutes"]
review = json.load(open(REVIEW)) if os.path.exists(REVIEW) else {"accept": {}, "reject": {}}
exact_page = {}
for p in pages:
    exact_page.setdefault((p["state"], norm(p["name"])), []).append(p)
    if p.get("city"):
        exact_page.setdefault((p["state"], norm(f"{p['name']} {p['city']}")), []).append(p)
exact_mcc = {}
for m in mcc:
    exact_mcc.setdefault((m.get("state"), norm(m["name"])), []).append(m)

out, cands, stats = {}, [], {"state_link": 0, "exact_page": 0, "reviewed_fuzzy": 0, "own_page": 0, "mcc_exact": 0}
for st, f in FILES.items():
    d = json.loads(gzip.open(D + f + ".json.gz", "rt", encoding="utf-8").read())
    quotas = {}
    for r in d["rows"]:
        quotas.setdefault(r[0], set()).add(r[2])
    for code, v in d["colleges"].items():
        key = f"{st}|{code}"
        name = v["official"]
        ep = exact_page.get((NAME[st], norm(name)), [])
        m = exact_mcc.get((NAME[st], norm(name)), []) or ([x for x in mcc if x["id"] == v.get("mcc")] if v.get("mcc") else [])
        q = " ".join(sorted(quotas.get(code, [])))
        typ = ("Government" if re.search(r"\bgovt\b|government|\bG\.?M\.?C\b", q + " " + name, re.I) else
               "Private" if re.search(r"private|self.financ|management|\bpvt\b", q, re.I) else None)
        city = None
        if len(m) == 1 and m[0].get("full"):
            city = m[0]["name"].rsplit(",", 1)[-1].strip() if "," in m[0]["name"] else None
        if not city and "," in name:
            tail = name.rsplit(",", 1)[-1].strip(" .")
            city = tail.title() if 2 < len(tail) < 30 and not re.search(r"\d", tail) else None
        page = {"name": name, "state": NAME[st], "state_code": st, "codes": [code], "city": city, "type": typ, "type_from": q or None,
                "mcc_name": m[0]["name"] if len(m) == 1 else None}
        stats["mcc_exact"] += len(m) == 1
        if v.get("id"):
            page.update(kind="existing", page=v["id"], how="state file link")
            stats["state_link"] += 1
        elif len(ep) == 1:
            page.update(kind="existing", page=ep[0]["id"], how="exact name table")
            stats["exact_page"] += 1
        elif key in review["accept"]:
            page.update(kind="existing", page=review["accept"][key], how="reviewed fuzzy match")
            stats["reviewed_fuzzy"] += 1
        else:
            page.update(kind="names_only", page=f"sq-{st.lower()}-{code.lower()}", how="own names-only page (no existing page has this name)")
            stats["own_page"] += 1
            t = toks(name)
            for p in pages:
                if p["state"] == NAME[st] and key not in review["reject"]:
                    pt = toks(f"{p['name']} {p.get('city') or ''}")
                    sc = len(t & pt) / max(1, len(t | pt))
                    if sc >= 0.34 and (not p.get("city") or p["city"].lower() in name.lower()):
                        cands.append([key, name, p["id"], p["name"], p.get("city"), round(sc, 2)])
        out[key] = page
if sys.argv[1:] == ["candidates"]:
    for c in cands:
        print(c)
    sys.exit()
by_page = {}
for k, p in out.items():
    if p["kind"] == "existing":
        by_page.setdefault(p["page"], []).append(k)
merged = {pg: ks for pg, ks in by_page.items() if len(ks) > 1 and not all(k in review.get("join_ok", {}).get(pg, []) for k in ks)}
assert not merged, f"two state names on one page without a reviewed join: {merged}"
unmatched = [k for k, p in out.items() if not p.get("page")]
assert not unmatched
doc = {"format": "neet-med-catalog.v1", "rule": __doc__.split("\n")[0], "stats": stats, "colleges": out, "open_candidates": cands,
       "coverage": {"served_colleges": len(out), "with_page": sum(1 for p in out.values() if p.get("page")), "silent_unmatched": 0}}
json.dump(doc, open(D + "catalog_p130.json", "w"), ensure_ascii=False, indent=0)
print(stats, doc["coverage"], "open fuzzy candidates", len(cands))
