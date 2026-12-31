import httpx
from acc_helpers import c, make, drop, H

B = "http://localhost:8001/api/witcards"
FORBID = {"image_url", "raw_url", "src_url", "fetched_at", "fetch_date", "rubric", "scores", "rubric_scores", "lane", "lanes", "original_url"}


def _counts():
    return httpx.get(f"{B}/counts", params={"exam": "JEE"}, timeout=30).json()


def _cards(ch):
    r = httpx.get(f"{B}/chapter/{ch}", timeout=60)
    assert r.status_code == 200, (ch, r.status_code)
    return r.json()["cards"]


def test_owned_credit_cards():
    want = {"wc-chem11-sbc-v3-061": "jee-chem-11-some-basic-concepts-of-chemistry"}
    soa = "jee-chem-11-structure-of-atom"
    cards = {x["id"]: x for x in _cards(want["wc-chem11-sbc-v3-061"]) + _cards(soa)}
    for i in ["wc-chem11-sbc-v3-061", "wc-chem11-soa-v3-064", "wc-chem11-soa-v3-079"]:
        f = cards[i]["figure"]
        assert f and f.get("url") and f.get("credit", "").startswith("Image:"), (i, f)
        assert httpx.get("http://localhost:8001" + f["url"], timeout=30).status_code == 200


def test_payload_clean_no_null_figures():
    bad, nulls = [], []
    for ch in _counts():
        if not (ch.startswith("jee-phy") or ch.startswith("jee-chem")):
            continue
        for x in _cards(ch):
            if not x.get("figure"):
                nulls.append(x["id"]); continue
            leak = (set(x) | set(x["figure"])) & FORBID
            if leak:
                bad.append((x["id"], leak))
    assert not nulls, nulls[:10]
    assert not bad, bad[:10]


def test_lom_117_and_retired_aliases():
    cs = _cards("jee-phy-11-laws-of-motion")
    assert len(cs) >= 104  # iteration_151: the iteration-99/100 main-fact dedups (root) retired 13 as aliases (was 117)
    ids = {x["id"] for x in cs}
    al = {a for x in cs for a in (x.get("aliases") or [])}
    for r in ["wc-phy11-lom-s01-02", "wc-phy11-lom-s03-01", "wc-phy11-lom-s03-07"]:
        assert r not in ids and r in al, r


def test_renamed_maths_star_dedup():
    cl = c()
    p, d = make(cl)
    tok = cl.post("/account/signin", json={"phone": p, "pin": "1234"}).json()["token"]
    r = cl.put("/me/favourites", json={"cards": ["wc-phy11-p-v3-001", "wc-math11-p-v3-001"], "chapters": []}, headers=H(tok))
    assert r.status_code == 200, r.text
    fav = cl.get("/me/witcards", headers=H(tok)).json()["fav_cards"]
    drop(cl, tok, "1234")
    assert fav.count("wc-math11-p-v3-001") == 1 and "wc-phy11-p-v3-001" not in fav, fav


def test_kit10_figures_webp():
    for ch in ["jee-phy-12-ray-optics-and-optical-instruments", "jee-phy-12-electromagnetic-induction", "jee-phy-12-atoms", "jee-phy-12-nuclei"]:
        kit = [x for x in _cards(ch) if x["figure"].get("kind") not in ("owned", "text", "textbox")][:3]
        assert kit, ch
        for x in kit:
            r = httpx.get("http://localhost:8001" + x["figure"]["url"], timeout=30)
            assert r.status_code == 200 and r.content[8:12] == b"WEBP", (x["id"], r.status_code)
