import uuid, httpx

B = "http://localhost:8001/api/match/v1"


def gid():
    return "tscheck-p95-" + uuid.uuid4().hex[:12]


def ev(**kw):
    d = {"kind": "round_end", "chapter_ids": ["jee-phy-11-laws-of-motion"], "level": 3, "cleared": True, "stars": 2,
         "time_used_ms": 20000, "traps_hit": 0, "sets_completed": [], "sets_unfinished": [], "offline": True}
    d.update(kw)
    return d


def test_history_new_guest_empty():
    r = httpx.get(B + "/history", headers={"X-Guest-Id": gid()})
    assert r.status_code == 200 and r.json() == {"rounds": [], "best": []}


def test_events_extra_field_422_and_valid_202():
    h = {"X-Guest-Id": gid()}
    r = httpx.post(B + "/events", json=ev(email="a@b.c"), headers=h)
    assert r.status_code == 422, r.text
    r = httpx.post(B + "/events", json=ev(), headers=h)
    assert r.status_code == 202 and r.json()["accepted"] is True


def test_events_rate_limit_61st_429():
    h = {"X-Guest-Id": gid()}
    with httpx.Client() as c:
        codes = [c.post(B + "/events", json=ev(), headers=h).status_code for _ in range(61)]
    assert codes[:60] == [202] * 60, codes
    assert codes[60] == 429


def test_no_flag_write_endpoint():
    spec = httpx.get("http://localhost:8001/api/openapi.json").json()
    for p, v in spec["paths"].items():
        if "flag" in p or "portal" in p:
            assert set(v) <= {"get"}, (p, list(v))
    for m in ("post", "put", "patch"):
        r = httpx.request(m.upper(), B + "/catalog", json={"features": {"portal": {"JEE": True}}})
        assert r.status_code in (404, 405), (m, r.status_code)
    assert httpx.get(B + "/catalog").json()["features"]["portal"] == {"JEE": False, "NEET": False}


def test_cards_resolve_live_and_retired_alias():
    r = httpx.get(B + "/cards", params={"ids": "wc-phy11-lom-03,wc-phy11-lom-01,wc-phy11-lom-s04-03"})
    assert r.status_code == 200, r.text
    cards = {c["requested_card_id"]: c for c in r.json()["cards"]}
    assert cards["wc-phy11-lom-03"]["card_id"] == "wc-phy11-lom-03"
    assert cards["wc-phy11-lom-03"]["route"]["pathname"] == "/chapter-stories/[id]"
    assert cards["wc-phy11-lom-01"]["card_id"] != "wc-phy11-lom-01"  # retired -> live
    assert cards["wc-phy11-lom-s04-03"]["card_id"] == "wc-phy11-lom-03"
