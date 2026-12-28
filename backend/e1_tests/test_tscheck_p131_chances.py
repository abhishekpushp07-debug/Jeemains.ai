import httpx
B = "http://localhost:8001/api/rank/neet"
AIR = 20000


def band(it, r):
    if it["kind"] == "official":
        c = it["close"]
        return "Safe" if r <= .9 * c else "Possible" if r <= 1.1 * c else "Reach" if r <= 1.3 * c else None
    lo, hi = it.get("low"), it.get("high")
    if it.get("single"):
        return "Possible" if r <= 1.1 * hi else "Reach" if r <= 1.3 * hi else None
    return "Safe" if r < lo else "Possible" if r <= hi else "Reach" if r <= 1.3 * hi else None


def get(state, **kw):
    r = httpx.get(f"{B}/chances", params={"state": state, **kw}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()


def test_up_one_list_aiq_and_state_andaza():
    d = get("UP", category="Open")
    tags = {i["tag"] for i in d["items"]}
    assert tags == {"AIQ", "State"}
    st = [i for i in d["items"] if i["tag"] == "State"]
    assert st and all(i["kind"] == "andaza" for i in st)
    assert all("Andaza" in (i.get("chip") or "") for i in st)
    aiq = [i for i in d["items"] if i["tag"] == "AIQ"]
    assert all(i["rt"] == "AIR" for i in aiq)


def test_official_values_have_rounds_and_rank_types_consistent():
    for s in ["BR", "KL", "TN"]:
        d = get(s, category="Open")
        for it in d["items"]:
            if it["kind"] == "official":
                assert isinstance(it["close"], int) and it["close"] > 0
                assert it.get("rounds"), (s, it["name"])
        rts = {i["rt"] for i in d["items"] if i["tag"] == "State"}
        assert rts <= {"AIR", "KEAM", "TN_MERIT", "STATE_MERIT"}, (s, rts)
    assert {i["rt"] for i in get("KL")["items"] if i["tag"] == "State"} == {"KEAM"}


def test_band_rule_examples_from_api():
    d = get("BR", category="Open")
    got = [band(i, AIR) for i in d["items"]]
    assert sum(1 for g in got if g) > 30


def test_sources_domicile_br_gj():
    br = get("BR")
    assert br["sources"]["official"] and all(x["url"].startswith("http") and x.get("dated") for x in br["sources"]["official"])
    assert "BCECEB" in br["sources"]["official"][0]["title"]
    assert br["domicile"]["text"] and br["domicile"]["source"].startswith("http")
    gj = get("GJ")
    assert gj["sources"]["official"] == [] and gj["sources"]["andaza_sites"] and gj["sources"]["link"].startswith("https://")
    assert gj["domicile"]["source"].startswith("http")


def test_names_only_college_page_patna():
    r = httpx.get(f"{B}/state/catalog/sq-br-b022", timeout=30)
    assert r.status_code == 200
    j = r.json()
    assert j["kind"] == "names_only" and j["logo"] is None and j["photo"] is None
    assert j["states"][0]["state"] == "BR" and len(j["states"][0]["rows"]) > 5


def test_bad_state_rejected():
    r = httpx.get(f"{B}/chances", params={"state": "ZZ"}, timeout=30)
    assert r.status_code in (400, 404, 422) or r.json().get("status") != "ok"
