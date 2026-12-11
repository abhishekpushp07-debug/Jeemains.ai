import httpx
from rf_helpers import API, guest, sprint, finish


def test_history_newest_first_and_opens_review():
    h = guest()
    with httpx.Client(timeout=30) as c:
        a = sprint(c, h); finish(c, h, a, 3)
        b = sprint(c, h); finish(c, h, b, 7)
        items = c.get(f"{API}/rf/history", params={"exam": "JEE"}, headers=h).json()["items"]
        assert [x["id"] for x in items] == [b["id"], a["id"]]
        assert items[0]["label"] == "Laws of Motion" and items[0]["summary"]["total"] == 30
        r = c.get(f"{API}/rf/sessions/{b['id']}", headers=h)
        assert r.status_code == 200 and len(r.json().get("results", [])) == 30, r.text[:200]
        # another player can't open it
        assert c.get(f"{API}/rf/sessions/{b['id']}", headers=guest()).status_code == 404
