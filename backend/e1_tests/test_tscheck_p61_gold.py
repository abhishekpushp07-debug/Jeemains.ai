import httpx, statistics

B = "http://localhost:8001/api/witcards"
CH = "jee-phy-11-laws-of-motion"


def _cards():
    r = httpx.get(f"{B}/chapter/{CH}", timeout=30)
    assert r.status_code == 200
    return r.json()["cards"]


def test_gold_deck_shape():
    c = _cards()
    assert len(c) >= 104  # phase 62 + iteration-99/100 main-fact dedups retired some (was >= 110)
    keys = [x["figure"]["key"] for x in c]
    assert len(set(keys)) == len(c)  # every figure unique
    assert all(x.get("ncert") for x in c)
    assert not any("Check:" in (x.get("example") or "") for x in c)  # root (iteration 98): no Check lines in examples
    assert statistics.median(len(x["core"].split()) for x in c) >= 60
    ids = {x["id"] for x in c}
    assert sum(1 for i in ids if "-v3-" not in i) >= 5  # iteration-99/100 dedups (root) retired 5 legacy gold cards as aliases (was == 10)
    al = [a for x in c for a in (x.get("aliases") or [])]
    assert len(al) == len(set(al)) and not (set(al) & ids)


def test_ncert_numbering_consistent():
    # All other cards cite NCERT XI chapter 4 (rationalised); mixed numbering is a content defect
    bad = [x["id"] for x in _cards() if not x["ncert"].split(", ")[1].startswith("4.")]
    assert bad == [], bad


def test_figures_serve_and_unique_appwide():
    c = _cards()
    for x in c[:20]:
        r = httpx.get("http://localhost:8001" + x["figure"]["url"], timeout=30)
        assert r.status_code == 200 and r.content[8:12] == b"WEBP"
    keys = set(x["figure"]["key"] for x in c)
    for ch in ["jee-chem-11-some-basic-concepts-of-chemistry", "jee-math-12-integrals", "neet-bio-11-cell-the-unit-of-life"]:
        r = httpx.get(f"{B}/chapter/{ch}", timeout=30)
        assert r.status_code == 200 and len(r.json()["cards"]) >= 60
        assert not keys & {(x.get("figure") or {}).get("key") for x in r.json()["cards"]}


def test_named_fixes_and_titlecase():
    c = {x["id"]: x for x in _cards()}
    import json
    blob = json.dumps(list(c.values()))
    assert "Newton'S" not in blob
    e = c["wc-phy11-lom-v3-061"]["example"]
    assert "50 N" in e and "53" in e
    for i in ("009", "010", "011"):
        assert c[f"wc-phy11-lom-v3-{i}"]["ncert"].split(", ")[1].startswith("4.")
