import httpx
from rf_helpers import API, guest, rid


def test_empty_scope_message():
    with httpx.Client(timeout=30) as c:
        r = c.post(f"{API}/rf/sessions", headers=guest(), json={"exam": "JEE", "count": 30, "request_id": rid(),
                   "picks": [{"subject": "Physics", "chapter": "tscheck-no-such-chapter"}]})
        assert r.status_code == 404, r.text[:200]
        assert "Is chapter mein abhi cards nahi hain" in r.text
