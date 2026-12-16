import gzip, json, re, httpx
API = "http://localhost:8001/api"
CH = ["jee-phy-11-laws-of-motion", "jee-chem-11-some-basic-concepts-of-chemistry", "jee-math-12-integrals", "neet-bio-11-cell-the-unit-of-life"]


def test_counts_both_exams():
    j = httpx.get(f"{API}/witcards/counts", params={"exam": "JEE"}).json()
    assert j.get("jee-phy-11-laws-of-motion") >= 120 and j.get("jee-math-12-integrals") == 10  # Phase 60: lom is the engine pilot
    n = httpx.get(f"{API}/witcards/counts", params={"exam": "NEET"}).json()
    cell = [k for k in n if "cell" in k]
    assert cell and n[cell[0]] == 10, n
    assert httpx.get(f"{API}/witcards/counts", params={"exam": "X"}).status_code == 400


def test_chapter_payloads_and_etag():
    n = httpx.get(f"{API}/witcards/counts", params={"exam": "NEET"}).json()
    cell = [k for k in n if "cell" in k][0]
    sizes, counts = [], []
    for ch in CH[:3] + [cell]:
        r = httpx.get(f"{API}/witcards/chapter/{ch}")
        assert r.status_code == 200, ch
        cards = r.json()["cards"]
        assert (len(cards) >= 120 if "laws-of-motion" in ch else len(cards) == 10), (ch, len(cards))  # Phase 60 pilot
        for c in cards:
            for k in ("title", "core", "shortcut", "insight", "subtopic_id"):
                assert c.get(k), (c["id"], k)
            txt = json.dumps(c, ensure_ascii=False)
            assert not re.search(r"\bPYQ|asked \d+ times|\d+\s*% of (questions|papers)", txt, re.I), c["id"]
        sizes.append(len(gzip.compress(r.content))); counts.append(len(cards))
        r2 = httpx.get(f"{API}/witcards/chapter/{ch}", headers={"If-None-Match": r.headers["etag"]})
        assert r2.status_code == 304
    print("gzip sizes", sizes)
    # Phase 60: the pilot chapter has 120 cards, so the budget is per card (10-card chapters: < 25 KB, i.e. 2.5 KB a card)
    per_card = [s / n for s, n in zip(sizes, counts)]
    assert max(per_card) * 120 < 300_000 and sum(per_card) / len(per_card) * 120 < 250_000, (sizes, counts)
    assert httpx.get(f"{API}/witcards/chapter/nope").status_code == 404
