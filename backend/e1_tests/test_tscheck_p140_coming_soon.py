import uuid, httpx
API = "http://localhost:8001/api/match/v1"

def _h(): return {"X-Guest-Id": f"tscheck-p140-cs-{uuid.uuid4().hex[:8]}"}

def _neet(c, h):
    cat = c.get("/catalog", headers=h).json()
    return [ch for e in cat["exams"] if e["exam"] == "NEET" for s in e["subjects"] for ch in s["chapters"]]

def test_coming_soon_refused_409():
    h = _h()
    with httpx.Client(base_url=API, timeout=30) as c:
        neet = _neet(c, h)
        soon = [x["chapter_id"] for x in neet if x.get("coming_soon")]
        ok = [x["chapter_id"] for x in neet if not x.get("coming_soon")]
        # iteration_150 + Round 4: p-Block and every partly-filled chapter reached 9+ live sets, so the soon list can be empty
        assert "neet-chem-12-p-block-elements" in ok and len(ok) >= 51, (len(soon), len(ok))
        if not soon:
            return
        for cid in soon:
            r = c.post("/sessions", headers=h, json={"chapter_id": cid, "level": 10, "rules_version": "3.0.0"})
            assert r.status_code == 409 and r.json()["error"]["code"] == "chapter_coming_soon", r.text
            assert "Coming soon" in r.json()["error"]["message"]
        r = c.post("/sessions", headers=h, json={"chapter_ids": [ok[0], soon[0]], "level": 10, "rules_version": "3.0.0"})
        assert r.status_code == 409 and r.json()["error"]["code"] == "chapter_coming_soon", r.text
        r = c.post("/sessions", headers=h, json={"chapter_id": soon[0], "level": 10})  # legacy 1.0.x
        assert r.status_code == 409, r.text
