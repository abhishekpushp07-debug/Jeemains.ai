# P124 criterion 4 (give-aways) + 6 (stories): formula waits; hidden slides gone; 546 served, images 200
import random
import httpx
from tscheck_p124_helpers import API, DB, sq


def _card(prefix):
    d = DB.content_cards.find_one({"id": {"$regex": "^" + prefix}, "wc.served": True}, {"_id": 0, "id": 1, "subject": 1, "wc.exam": 1})
    assert d, prefix
    return d


def test_formula_after_for_two_fixed_items():
    for p in ("8a7d5bfe", "9dae9c50"):
        d = _card(p)
        exam = "NEET" if d["wc"]["exam"] == "NEET" else "JEE"
        r = httpx.get(API + "/rf/bank/part", params={"exam": exam, "subject": d["subject"]}, timeout=60)
        c = next(c for c in r.json()["cards"] if c["id"] == d["id"])
        assert c.get("formula_after") is True, p


def test_50_random_stems_no_verbatim_key():
    r = httpx.get(API + "/rf/bank/part", params={"exam": "NEET", "subject": "Physics"}, timeout=60).json()["cards"]
    r += httpx.get(API + "/rf/bank/part", params={"exam": "JEE", "subject": "Chemistry"}, timeout=60).json()["cards"]
    random.seed(5)
    bad = []
    for c in random.sample(r, 50):
        k = sq(c["options"][c["answer"]])
        if len(k) >= 6 and k in sq(c["prompt"]):
            bad.append((c["id"][:8], c["prompt"][:80], c["options"][c["answer"]]))
    assert not bad, bad


def test_stories_546_hidden_gone_images_load():
    rings = httpx.get(API + "/stories/rings", timeout=30).json()["rings"]
    assert len(rings) == 14 and sum(r["count"] for r in rings) == 556  # P124 bucket 3 (release p124-stories, faf6824c) served 556 (was 546)
    import json
    hide = set(json.load(open("/app/memory/product/phase124/work/stories_decisions.json"))["hide"])
    # P124 bucket 3 re-wrote the 10 hidden slides and served them again (546 -> 556), so the hide list is empty now (was 10)
    seen, imgs, n = set(), [], 0
    for r in rings:
        j = httpx.get(API + f"/stories/ring/{r['id']}", timeout=30).json()
        for s in j.get("slides", []):
            n += 1
            seen.add(f"{r['id']}:{s['id']}")
            imgs += [v["url"] for v in (s.get("svg") or {}).values()]
    assert n == 556  # P124 bucket 3 stories-copy: 556
    assert not seen & hide, seen & hide
    assert imgs
    with httpx.Client(timeout=30) as cl:
        for u in imgs:
            u = u if u.startswith("http") else "http://localhost:8001" + (u if u.startswith("/api") else "/api" + u)
            assert cl.get(u).status_code == 200, u
