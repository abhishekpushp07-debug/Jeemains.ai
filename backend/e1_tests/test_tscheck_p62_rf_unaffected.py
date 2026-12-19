import httpx
from rf_helpers import API, guest, rid


def _sprint(c, exam):
    r = c.post(f"{API}/rf/sessions", headers=guest(), json={"exam": exam, "count": 30, "request_id": rid(), "picks": [{"subject": s, "chapter": None} for s in (["Physics", "Chemistry", "Mathematics"] if exam == "JEE" else ["Physics", "Chemistry", "Biology"])]})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_jee_neet_30_and_picture_credit():
    pics = []
    with httpx.Client(timeout=60) as c:
        for exam in ["JEE", "NEET"]:
            s = _sprint(c, exam)
            cards = s.get("cards") or []
            assert len(cards) == 30, (exam, len(cards))
        for _ in range(40):
            for x in _sprint(c, "JEE")["cards"]:
                if x.get("picture"):
                    pics.append(x)
            if pics:
                break
    assert pics, "no picture question in 40 JEE sprints"
    for p in pics:
        assert p["picture"].get("credit"), p["id"]
        assert httpx.get("http://localhost:8001" + p["picture"]["url"] if p["picture"]["url"].startswith("/") else p["picture"]["url"], timeout=30).status_code == 200
