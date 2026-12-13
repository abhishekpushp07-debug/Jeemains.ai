import httpx, random, uuid, json
from conftest import B
SET = "TEST_NEET_FIXTURE_MOCK_1"
BAD = ("answer", "solution", "correct", "owner", "phone", "session", "explanation", "key")

def fresh(owner):
    c = httpx.Client(base_url=B, timeout=20)
    for _ in range(5):
        ph = "60000" + str(random.randint(10000, 99999))
        r = c.post("/api/auth/phone/signup", json={"phone": ph, "pin": "4821", "confirm_pin": "4821"})
        if r.status_code == 200: break
    assert r.status_code == 200, r.text[:200]
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    me = c.get("/api/auth/me").json()
    sid = (me.get("data") or me).get("id") or (me.get("data") or me).get("user", {}).get("id")
    rr = owner.post(f"/api/admin/students/{sid}/test-account")
    assert rr.status_code == 200, rr.text[:200]
    return c

def start(c, pack=True):
    h = {"X-NL-Pack": "1"} if pack else {}
    return c.post(f"/api/sets/{SET}/start", headers=h,
                  json={"start_key": "tscheck-p93-" + uuid.uuid4().hex[:10], "device_checked": True})

def keys(o, acc):
    if isinstance(o, dict):
        for k, v in o.items(): acc.add(k.lower()); keys(v, acc)
    elif isinstance(o, list):
        for v in o: keys(v, acc)
    return acc

def test_pack_shared_safe_304_and_limit(owner):
    a, b = fresh(owner), fresh(owner)
    ra, rb = start(a), start(b)
    assert ra.status_code == 200 and rb.status_code == 200, (ra.text[:200], rb.text[:200])
    da, db = ra.json()["data"], rb.json()["data"]
    assert "pack" in da and not da.get("questions"), list(da)[:20]
    assert da["pack"]["id"] == db["pack"]["id"] and da["pack"]["count"] == 180
    pid = da["pack"]["id"]
    anon = httpx.Client(base_url=B, timeout=20)
    p1, p2 = a.get(f"/api/packs/{pid}"), anon.get(f"/api/packs/{pid}")
    assert p1.status_code == 200 and p1.content == p2.content
    et = p1.headers["etag"]; assert not et.startswith("W/") and et == p2.headers["etag"]
    ks = keys(p1.json(), set())
    leaked = [k for k in ks if any(x in k for x in BAD) and k not in ("answer_type", "solution_kind")]
    assert not leaked, leaked
    assert anon.get(f"/api/packs/{pid}", headers={"If-None-Match": et}).status_code == 304
    # no-header path still full questions
    c = fresh(owner); rn = start(c, pack=False)
    assert rn.status_code == 200 and len(rn.json()["data"]["questions"]) == 180 and "pack" not in rn.json()["data"]
    # start limit: fresh student, up to 11 starts
    codes = []
    for i in range(11):
        r = start(c); codes.append(r.status_code)
        if r.status_code == 429: break
    assert codes[-1] == 429, codes
    assert "Thoda ruko" in r.text and r.headers.get("retry-after"), r.text[:200]
    assert start(b).status_code == 200  # other student unaffected
