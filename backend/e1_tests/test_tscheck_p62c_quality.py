import re, random, httpx

B = "http://localhost:8001/api/witcards"
NAMED = {
    "neet-bio-11-excretory-products-and-their-elimination": ["wc-bio11-epate-v3-009", "wc-bio11-epate-v3-018", "wc-bio11-epate-v3-001"],
    "neet-bio-11-cell-the-unit-of-life": ["wc-bio11-ctuol-v3-008", "wc-bio11-ctuol-v3-001", "wc-bio11-ctuol-v3-002"],
    "neet-bio-12-biotechnology-principles-and-processes": ["wc-bio12-bpap-v3-001", "wc-bio12-bpap-v3-006", "wc-bio12-bpap-v3-002"],
    "jee-math-11-straight-lines": ["wc-math11-sl-v3-002", "wc-math11-sl-v3-009", "wc-math11-sl-v3-001"],
    "jee-math-11-limits-and-derivatives": ["wc-math11-lad-v3-002", "wc-math11-lad-v3-055", "wc-math11-lad-v3-001"],
}
SAMPLE = ["neet-bio-11-cell-cycle-and-cell-division", "neet-bio-12-human-reproduction",
          "neet-bio-11-neural-control-and-coordination", "neet-bio-11-breathing-and-exchange-of-gases",
          "neet-bio-11-photosynthesis-in-higher-plants", "jee-chem-12-amines", "jee-chem-12-coordination-compounds",
          "jee-math-11-conic-sections", "jee-math-12-three-dimensional-geometry"]
LX = re.compile(r"\\(frac|sqrt|text|mathrm|left|right|cdot|times|alpha|beta|theta|pi)\b|\$|\\\(|\\\[|\*\*")
TXT = ("title", "core", "example", "gist", "insight")


def _cards(ch):
    r = httpx.get(f"{B}/chapter/{ch}", timeout=60)
    assert r.status_code == 200, (ch, r.status_code)
    return r.json()["cards"]


from pymongo import MongoClient as _MC
LIVE_DB = _MC()["test_database"]


def test_named_cards_have_loading_figures():
    for ch, ids in NAMED.items():
        cs = {x["id"]: x for x in _cards(ch)}
        for i in ids:
            if i not in cs:  # iteration-99 dedup (root) retired it as an alias: check the live card that replaced it
                i = (LIVE_DB.witcards.find_one({"id": i}, {"alias_of": 1}) or {}).get("alias_of") or i
            f = cs[i]["figure"]
            assert f and f.get("url") and f.get("credit"), (i, f)
            r = httpx.get("http://localhost:8001" + f["url"], timeout=30)
            assert r.status_code == 200 and len(r.content) > 1000, i


def test_sample_chapters_no_null_no_dup_no_latex():
    allc = []
    for ch in SAMPLE:
        cs = _cards(ch)
        keys = [x["figure"]["key"] for x in cs if x.get("figure")]
        assert len(keys) == len(cs), (ch, "null figure")
        assert len(keys) == len(set(keys)), (ch, "reused figure")
        leaks = [x["id"] for x in cs if LX.search(" ".join(str(x.get(k, "")) for k in TXT))]
        assert not leaks, (ch, leaks[:5])
        allc += cs
    s = random.Random(62).sample(allc, 20)
    for x in s:
        assert x["figure"]["credit"].strip(), x["id"]


def test_resolve_retired_ids():
    r = httpx.post(f"{B}/resolve", json={"ids": ["wc-bio11-cell-01", "wc-phy11-p-v3-001"]}, timeout=30)
    assert r.status_code == 200, r.text
    m = r.json()["map"]
    assert m["wc-phy11-p-v3-001"] == "wc-math11-p-v3-001"
    live = {x["id"] for x in _cards("neet-bio-11-cell-the-unit-of-life")}
    assert m["wc-bio11-cell-01"] in live, m
