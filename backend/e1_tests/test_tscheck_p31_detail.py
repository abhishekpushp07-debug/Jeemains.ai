import httpx, pytest
from p31_helpers import API
S = httpx.Client(timeout=60)
def mine(cid, label, cat):
    d = S.get(f"{API}/colleges/{cid}").json()
    return d, sorted((r["branch"], r["path"], r["round"], r.get("closing_rank", r.get("closing_score")), r["rank_type"]) for r in d["sections"]["cutoffs"]["data"]["rows"] if r["exam"] == label and r["category"] == cat)
def key(r): return (r["branch"] + (f" ({r['degree']})" if r.get("degree") else ""), r["path"], r["final"]["label"], r["final"]["close"], r["rank_type"])
@pytest.mark.parametrize("cid,exam,label,cat", [("nit-trichy","jee","JEE Main","GEN"),("nit-trichy","jee","JEE Main","OBC-NCL"),("iit-bombay","adv","JEE Advanced","GEN"),("r-v-college-of-engineering","comedk","COMEDK","GM"),("bits-pilani","bitsat","BITSAT","All")])
def test_cutoffs_match_rank_tools(cid, exam, label, cat):
    d, rows = mine(cid, label, cat)
    ref = d["rank_ids"][exam]
    if exam == "adv":
        r = S.post(f"{API}/rank/x/adv/college", json={"id": int(ref), "category": cat})
    else:
        r = S.post(f"{API}/rank/cutoff", json={"exam": exam, "by": "college", "key": ref, **({"category": cat} if exam == "jee" else {})})
    assert r.status_code == 200, r.text[:200]
    want = sorted(map(key, r.json()["rows"]))
    assert rows and rows == want
    soon = [k for k, v in d["sections"].items() if v["status"] == "coming soon"]
    assert "about" in soon and len(d["sections"]) == 10
def test_rvce_fee():
    d = S.get(f"{API}/colleges/r-v-college-of-engineering").json()
    assert d["sections"]["fees"]["data"]["tuition_per_year_inr"] == 322000
    assert S.get(f"{API}/colleges/no-such-college").status_code == 404
