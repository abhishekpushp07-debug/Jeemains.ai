import re, httpx

B = "http://localhost:8001/api"
CH = {"jee-phy-11-units-and-measurement": (63, [f"1.{i}" for i in range(1, 7)], 0.25),
      "jee-phy-11-motion-in-a-straight-line": (63, [f"2.{i}" for i in range(1, 5)], 0.05),
      "jee-phy-12-current-electricity": (82, [f"3.{i}" for i in range(1, 14)], None)}


def test_coverage_counts_and_no_repeated_figures():
    seen = {}
    for ch, (n, secs, _) in CH.items():
        cs = httpx.get(f"{B}/witcards/chapter/{ch}", params={"exam": "JEE"}, timeout=30).json()["cards"]
        assert len(cs) == n
        got = {m.group(1) for c in cs if (m := re.search(r"(\d+\.\d+)", c["ncert"]))}
        assert set(secs) <= got, (ch, set(secs) - got)
        assert not [c["id"] for c in cs if "$" in c["title"] or "\\" in c["title"]]
    for ex in ("JEE", "NEET"):
        for ch in httpx.get(f"{B}/witcards/counts", params={"exam": ex}, timeout=30).json():
            for c in httpx.get(f"{B}/witcards/chapter/{ch}", params={"exam": ex}, timeout=30).json()["cards"]:
                k = (c.get("figure") or {}).get("key")
                if k:
                    seen.setdefault(k, set()).add(c["id"])
    assert not [k for k, v in seen.items() if len(v) > 1]


def test_neet_chapters_mirror_counts():
    c = httpx.get(f"{B}/witcards/counts", params={"exam": "NEET"}, timeout=30).json()
    assert c["neet-phy-11-units-and-measurement"] == 63
    assert c["neet-phy-11-motion-in-a-straight-line"] == 63
    assert c["neet-phy-12-current-electricity"] == 82
