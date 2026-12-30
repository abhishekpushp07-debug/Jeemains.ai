"""Phase 135 acceptance (API lane). Uses throwaway tscheck accounts; never writes to perf135 seeded users except sign-in reads."""
import uuid, pytest, httpx
from acc_helpers import c, make, drop, H

LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
PUBLIC = "https://jee-match-preview--6m5g9ita.preview.emergentagent.com/api"


@pytest.fixture
def acct():
    cl = c(); p, d = make(cl)
    yield cl, d["token"]
    drop(cl, d["token"], "1234")


def body(rid):
    return {"exam": "JEE", "request_id": rid, "mode": "fresh", "picks": LOM, "count": 30}


def test_rf_start_idempotent_same_cards(acct):
    cl, t = acct; rid = str(uuid.uuid4())
    a = cl.post("/rf/sessions", json=body(rid), headers=H(t)); b = cl.post("/rf/sessions", json=body(rid), headers=H(t))
    assert a.status_code == 200 and b.status_code == 200
    ja, jb = a.json(), b.json()
    assert ja["id"] == jb["id"] and ja["request_id"] == rid
    assert [x["id"] for x in ja["cards"]] == [x["id"] for x in jb["cards"]] and len(ja["cards"]) > 0
    g = cl.get(f"/rf/sessions/{ja['id']}", headers=H(t)); assert g.status_code == 200


def test_abandoned_start_no_reward_change(acct):
    cl, t = acct
    p0 = cl.get("/rf/profile", headers=H(t)).json()
    rid = str(uuid.uuid4())
    for _ in range(3):  # double/triple tap then abandon
        assert cl.post("/rf/sessions", json=body(rid), headers=H(t)).status_code == 200
    p1 = cl.get("/rf/profile", headers=H(t)).json()
    for k in ("coins", "xp", "streak"):
        if k in p0: assert p0[k] == p1[k], (k, p0[k], p1[k])
    n = cl.post("/rf/sessions", json=body(str(uuid.uuid4())), headers=H(t)); assert n.status_code == 200
    assert n.json()["request_id"] != rid


def test_five_answers_scored_once(acct):
    cl, t = acct
    s = cl.post("/rf/sessions", json=body(str(uuid.uuid4())), headers=H(t)).json()
    p0 = cl.get("/rf/profile", headers=H(t)).json()
    res = [{"card_id": x["id"], "outcome": "correct" if i < 3 else "incorrect",
            "choice": x["answer"] if i < 3 else (x["answer"] + 1) % 4, "ms": 900} for i, x in enumerate(s["cards"][:5])]
    r1 = cl.post(f"/rf/sessions/{s['id']}/complete", json={"results": res}, headers=H(t)); assert r1.status_code == 200, r1.text[:200]
    p1 = cl.get("/rf/profile", headers=H(t)).json()
    r2 = cl.post(f"/rf/sessions/{s['id']}/complete", json={"results": res}, headers=H(t))
    p2 = cl.get("/rf/profile", headers=H(t)).json()
    assert r2.status_code in (200, 409)
    assert p1.get("coins") == p2.get("coins") and p1.get("xp") == p2.get("xp"), "double counted on re-complete"
    g = cl.get(f"/rf/sessions/{s['id']}", headers=H(t)).json()
    assert g["status"] != "dealt" or g.get("summary")


def test_personal_private_no_store_and_isolation():
    cl = c()
    ta = cl.post("/account/signin", json={"phone": "6000000391", "pin": "3519"}).json()["token"]
    tb = cl.post("/account/signin", json={"phone": "6000000352", "pin": "4628"}).json()["token"]
    for path in ("/me", "/rf/profile", "/rf/history?exam=JEE", "/me/witcards", "/rf/players/me", "/colleges/dream/me"):
        ra, rb = cl.get(path, headers=H(ta)), cl.get(path, headers=H(tb))
        assert ra.status_code == 200 and rb.status_code == 200, path
        for r in (ra, rb):
            cc = r.headers.get("cache-control", "")
            assert "private" in cc and "no-store" in cc, (path, cc)
    assert cl.get("/me", headers=H(tb)).json()["name"] != "Perf Student A"


def test_rf_session_post_cache_control():
    cl = c()
    tb = cl.post("/account/signin", json={"phone": "6000000352", "pin": "4628"}).json()["token"]
    r = cl.get("/rf/sessions/nonexistent-tscheck", headers=H(tb))
    # create response is personal: check on a throwaway account
    cl2 = c(); p, d = make(cl2)
    try:
        s = cl2.post("/rf/sessions", json=body(str(uuid.uuid4())), headers=H(d["token"]))
        cc = s.headers.get("cache-control", "")
        assert "private" in cc and "no-store" in cc, f"POST /rf/sessions cache-control={cc!r}"
    finally:
        drop(cl2, d["token"], "1234")


@pytest.mark.parametrize("path", ["/content/chapters/tscheck-nope", "/colleges/tscheck-nope",
                                  "/rf/sessions/%25%25bad", "/rf/sessions/" + "x" * 300])
def test_bad_ids_4xx(acct, path):
    cl, t = acct
    r = cl.get(path, headers=H(t))
    assert 400 <= r.status_code < 500, (path, r.status_code)
    assert r.json().get("detail")


def test_dev_meter_not_on_public_preview():
    r = httpx.get(PUBLIC + "/content/chapters/jee-phy-11-laws-of-motion", timeout=30)
    leaked = [k for k in r.headers if k.lower() in ("x-perf135-q",) or (k.lower() == "server-timing" and "q=" in r.headers[k])]
    log = httpx.get(PUBLIC + "/dev/perf135/log", timeout=30)
    assert not leaked and log.status_code == 404, f"headers={leaked} /dev/perf135/log={log.status_code}"
