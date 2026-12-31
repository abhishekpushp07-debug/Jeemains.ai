import re, collections, httpx

B = "http://localhost:8001/api/witcards"
# superseded (iteration 94): drafted counts; duplicates retired under the Phase 61 rule (hidden, alias_of) are not served, so the
# test compares live = drafted - retired (Work, Energy and Power: 74 - 1 = 73)
WANT = {"motion-in-a-plane": 67, "work-energy-and-power": 74,
        "system-of-particles-and-rotational-motion": 79, "gravitation": 60,  # 68 + 3 section-6.4 top-up cards (17 Dec, coverage fix) + 8 root-approved 6.4 fill cards (iteration 98, jeefill98)
        "mechanical-properties-of-solids": 60}
# NCERT (rationalised) numbered sections, excluding x.1 Introduction
SECS = {"motion-in-a-plane": [f"3.{i}" for i in range(2, 11)],
        "work-energy-and-power": [f"5.{i}" for i in range(2, 12)],
        "system-of-particles-and-rotational-motion": [f"6.{i}" for i in range(2, 13)],
        "gravitation": [f"7.{i}" for i in range(2, 11)],
        "mechanical-properties-of-solids": [f"8.{i}" for i in range(2, 7)]}
TEX = re.compile(r"\$|\\[a-zA-Z]|_\{|\^\{|\\frac")
FIELDS = ["title", "gist", "core", "example", "shortcut", "insight", "trap"]


def _all_phy():
    counts = httpx.get(f"{B}/counts", params={"exam": "JEE"}, timeout=30).json()
    out = {}
    for ch in counts:
        if "-phy-" in ch:
            r = httpx.get(f"{B}/chapter/{ch}", params={"exam": "JEE"}, timeout=60)
            assert r.status_code == 200
            out[ch] = r.json()["cards"]
    return out


def test_counts_latex_keys():
    data = _all_phy()
    from pymongo import MongoClient
    from dotenv import dotenv_values
    e = dotenv_values("/app/backend/.env")
    W = MongoClient(e["MONGO_URL"])[e["DB_NAME"]]["witcards"]
    for k, n in WANT.items():
        retired = W.count_documents({"chapter_id": "jee-phy-11-" + k, "hidden": True, "alias_of": {"$exists": True}})
        assert len(data["jee-phy-11-" + k]) >= n - retired, (k, n, retired)  # iteration_151: later releases add cards
    leaks = [(c["id"], f) for cs in data.values() for c in cs for f in FIELDS if TEX.search(c.get(f) or "")]
    assert leaks == []
    keys = collections.Counter(c["figure"]["key"] for cs in data.values() for c in cs)
    assert [k for k, v in keys.items() if v > 1] == []


def test_every_ncert_section_covered():
    data = _all_phy()
    missing = []
    for k, secs in SECS.items():
        tags = [re.search(r"XI, (\d+\.\d+)", c["ncert"]).group(1) for c in data["jee-phy-11-" + k]]
        missing += [s for s in secs if s not in tags]
    assert missing == [], f"sections with 0 cards: {missing}"
