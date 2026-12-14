import time, uuid, httpx, pytest
BASE = "http://localhost:8001/api"


@pytest.fixture
def c():
    with httpx.Client(base_url=BASE, timeout=60) as cl:
        yield cl


def guest():
    return {"X-Guest-Id": "tscheck-p30-" + uuid.uuid4().hex[:10]}


def test_rank_other_exams(c):
    r = c.post("/rank/comedk", json={"marks": 150})
    assert r.status_code == 200 and r.json()["result"]["rank"][0] <= r.json()["result"]["mid"]
    for ex in ("adv", "wb"):
        assert c.get(f"/rank/x/{ex}/meta").status_code == 200
    assert c.post("/rank/comedk", json={"marks": 999}).status_code == 422


def test_cutoff_comedk_bitsat(c):
    b = c.post("/rank/bitsat", json={"score": 300}).json()
    assert b["items"] and all("cutoff" in i for i in b["items"])
    k = c.post("/rank/comedk", json={"rank": 5000, "area": "blr"}).json()
    assert k["items"] and all(i["blr"] for i in k["items"])


def test_compare_speed(c):
    k = c.post("/rank/comedk", json={"rank": 5000}).json()
    codes = list(dict.fromkeys(i["code"] for i in k["items"]))[:2]
    t = time.time(); r = c.post("/rank/compare/colleges", json={"items": [{"exam": "comedk", "id": x} for x in codes]})
    el = time.time() - t
    assert r.status_code == 200, r.text[:300]
    assert el < 1.2, el


@pytest.mark.parametrize("path,body", [
    ("/rank/pdf/comedk", {"marks": 150}),
    ("/rank/pdf/bitsat", {"score": 300}),
    ("/rank/pdf/target/bitsat", {"campus": "all"}),
])
def test_pdfs(c, path, body):
    r = c.post(path, json=body)
    assert r.status_code == 200, r.text[:200]
    assert r.content[:4] == b"%PDF" and b"JEELIVE" not in r.content


def test_details_comedk_bitsat(c):
    H = guest(); t = time.time() * 1000
    r = c.put("/profile/rank-details", headers=H, json={"at": t, "jee": {"marks": "200"}, "comedk": {"marks": "150", "rank": "900"}, "bitsat": {"score": "300"}})
    assert r.status_code == 200, r.text
    g = c.get("/profile/rank-details", headers=H).json()
    assert g["comedk"]["marks"] == "150" and g["bitsat"]["score"] == "300" and g["jee"]["marks"] == "200"
    assert c.put("/profile/rank-details", headers=H, json={"at": t + 1, "bitsat": {"score": "999"}}).status_code == 422
    assert c.put("/profile/rank-details", headers=H, json={"at": t + 2, "comedk": {"marks": "abc"}}).status_code == 422
    H2 = guest()
    assert c.put("/profile/rank-details", headers=H2, json={"at": t, "jee": {"marks": "180"}}).status_code == 200
    assert c.get("/profile/rank-details", headers=H2).json()["jee"]["marks"] == "180"


def test_dream_comedk_bitsat(c):
    H = guest(); t = time.time() * 1000
    d = lambda ex, need: {"id": f"{ex}-tscheck", "exam": ex, "college": f"tscheck {ex}", "branch": "CS", "need": need, "at": t}
    assert c.put("/rank/dream/dreams", headers=H, json={"dreams": [d("comedk", 170), d("bitsat", 380)], "base": []}).status_code == 200
    s = c.post("/rank/dream/score", headers=H, json={"marks": 178, "at": t + 1, "exam": "comedk"}).json()
    assert len(s["cheer"]) == 1
    assert c.post("/rank/dream/score", headers=H, json={"marks": 179, "at": t + 2, "exam": "comedk"}).json()["cheer"] == []
    s = c.post("/rank/dream/score", headers=H, json={"marks": 389, "at": t + 3, "exam": "bitsat"}).json()
    assert len(s["cheer"]) == 1
    bad = {"id": "adv-x", "exam": "adv", "college": "x", "branch": "x", "need": 1, "at": t}
    assert c.put("/rank/dream/dreams", headers=H, json={"dreams": [bad], "base": []}).status_code == 422
