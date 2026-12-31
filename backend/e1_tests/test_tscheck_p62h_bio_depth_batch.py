import json
import httpx

B = "http://localhost:8001/api"
S = json.load(open("/app/memory/product/phase62/samples98.json"))


def _ch(ch):
    r = httpx.get(f"{B}/witcards/chapter/{ch}", timeout=60)
    assert r.status_code == 200
    return r.json()["cards"]


def _resolve(ids):
    r = httpx.post(f"{B}/witcards/resolve", json={"ids": list(ids)}, timeout=30)
    assert r.status_code == 200
    return r.json().get("map", {})


def test_depth_samples_live_with_figures():
    for ch, ids in S["depth"].items():
        m = {x["id"]: x for x in _ch(ch)}
        rm = _resolve([i for i in ids if i not in m])
        for i in ids:
            i = rm.get(i, i)
            assert i in m, i
            assert m[i]["figure"] and m[i]["figure"].get("key"), i


def test_no_beyond_ncert_terms_srfp_rh():
    for ch in ["neet-bio-12-sexual-reproduction-in-flowering-plants", "neet-bio-12-reproductive-health"]:
        blob = json.dumps(_ch(ch)).lower()
        for t in ["pseudogamy", "opuntia", "donor anonym"]:
            assert t not in blob, (ch, t)


def test_rh_covers_sections_incl_infertility():
    secs = {x["ncert"].split(",")[1].strip()[:3] for x in _ch("neet-bio-12-reproductive-health")}
    for s in ["3.1", "3.2", "3.3", "3.4", "3.5"]:
        assert s in secs, secs


def test_rh_no_restated_facts():
    m = {x["id"]: x["title"] for x in _ch("neet-bio-12-reproductive-health")}
    icsi = [i for i, t in m.items() if "ICSI" in t or "Intra Cytoplasmic" in t]
    adopt = [i for i, t in m.items() if "Legal Adoption" in t]
    assert len(icsi) <= 2 and len(adopt) <= 1, (icsi, adopt)


def test_neet_plus_tags():
    c = {x["id"]: x for x in _ch("neet-bio-11-structural-organisation-in-animals")}
    assert sum(1 for x in c.values() if x.get("beyond_ncert")) >= 57  # iteration-99/100 dedups (root) retired 2 tagged cards (was == 59)
    for i in ["wc-bio11-soia-v3-106", "wc-bio11-soia-v3-121", "wc-bio11-soia-v3-086"]:
        assert c[i]["beyond_ncert"] and "pre-2023" in c[i]["source_line"]


def test_breadth_samples_no_fragments():
    bad = []
    for ch, ids in list(S["breadth_since_iter95"].items())[:17]:
        m = {x["id"]: x for x in _ch(ch)}
        i0 = _resolve([ids[0]]).get(ids[0], ids[0]) if ids[0] not in m else ids[0]
        x = m[i0]
        assert x.get("figure"), ids[0]
        ex = x.get("example", "")
        if ex.rstrip().endswith((" 67 < 3.33.",)) or "3°), and" in ex:
            bad.append((ids[0], ex[-60:]))
        st = json.dumps(x["figure"].get("spec", {}))
        if " cap " in st or "k = B = A" in st:
            bad.append((ids[0], "figure spec leak"))
    assert bad == [], bad


def test_health():
    h = httpx.get(f"{B}/health/content", timeout=30).json()
    assert h["status"] == "ok" and h["files_ok"] is True
