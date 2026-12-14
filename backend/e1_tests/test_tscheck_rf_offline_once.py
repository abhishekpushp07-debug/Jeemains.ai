import httpx
from rf_helpers import API, LOM, guest, rid


def test_offline_round_sent_three_times_one_entry():
    h = guest()
    with httpx.Client(timeout=30) as c:
        bank = c.get(f"{API}/rf/bank", params={"exam": "JEE"})
        assert bank.status_code == 200, bank.text[:200]
        s = c.post(f"{API}/rf/sessions", headers=guest(), json={"exam": "JEE", "count": 30, "request_id": rid(), "picks": LOM}).json()
        ids = [x["id"] for x in s["cards"]]
        body = {"request_id": rid(), "exam": "JEE", "picks": LOM, "card_ids": ids,
                "results": [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 800} for x in s["cards"][:4]]}
        sids = set()
        for _ in range(3):
            r = c.post(f"{API}/rf/sessions/offline", headers=h, json=body)
            assert r.status_code == 200, r.text[:300]
            sids.add(r.json().get("id") or r.json().get("session", {}).get("id"))
        assert len(sids) == 1, sids
        hist = c.get(f"{API}/rf/history", params={"exam": "JEE"}, headers=h).json()["items"]
        assert len(hist) == 1 and hist[0]["summary"]["correct"] == 4, hist
