import httpx

B = "http://localhost:8001/api"
CH = "neet-bio-12-human-reproduction"


def _cards():
    r = httpx.get(f"{B}/witcards/chapter/{CH}", timeout=60)
    assert r.status_code == 200
    return r.json()["cards"]


def test_live_count_and_figures():
    c = _cards()
    assert len(c) >= 130  # iteration_151: later Wit Cards releases add cards (was == 130). iteration 96: 9 root-flagged + 6 fact-level restatements of older cards retired as aliases
    new = [x for x in c if int(x["id"].split("-")[-1]) > 82]
    assert all(x.get("figure") and x["figure"].get("url") for x in new)


def test_retired_resolve_to_live_same_chapter():
    c = _cards()
    live = {x["id"] for x in c}
    retired = [al for x in c for al in x["aliases"]]
    assert len(retired) >= 40  # iteration_151: later dedups retire more (was == 40). 21 (pilot gate) + 15 (iteration-96 old-card dedup)
    assert not (set(retired) & live)
    r = httpx.post(f"{B}/witcards/resolve", json={"ids": retired}, timeout=30)
    assert r.status_code == 200
    m = r.json()
    m = m.get("map", m) if isinstance(m, dict) else m
    for rid in retired:
        assert m.get(rid) in live, rid


def test_health_content_ok():
    h = httpx.get(f"{B}/health/content", timeout=30)
    assert h.status_code == 200
    assert h.json().get("ok") is True or h.json().get("status") == "ok"
