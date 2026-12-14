"""Phase 37c (REQ-900/901): sprints played offline reach the guest record exactly once — a replayed or doubled batch never
adds coins, xp or streak twice — and a sign-up after offline use carries all of it over once."""
import os
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor

import requests

sys.path.insert(0, os.path.dirname(__file__))
from test_phase37a import DB, create_account, guest  # noqa: E402

B = "http://localhost:8001/api"


def batch() -> dict:
    """One sprint as the phone keeps it while offline (src/rapid/rounds.ts): its own request id, cards and answers."""
    cards = list(DB["content_cards"].find({"wc.served": True, "wc.links": {"$regex": "^jee-"}}, {"_id": 0, "id": 1, "answer": 1}).limit(6))
    res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 4000} for c in cards[:5]]
    res.append({"card_id": cards[5]["id"], "outcome": "incorrect", "choice": (cards[5]["answer"] + 1) % 4, "ms": 5000})
    return {"request_id": "off" + uuid.uuid4().hex[:20], "exam": "JEE", "card_ids": [c["id"] for c in cards], "results": res,
            "played_at": "2026-12-20T10:00:00+05:30"}


def gains(uid: str) -> tuple:
    p = DB["rf_profiles"].find_one({"uid": uid}) or {}
    st = (p.get("exam_stats") or {}).get("JEE") or {}
    return p.get("coins", 0), st.get("xp", 0), p.get("streak"), DB["rf_sessions"].count_documents({"user_id": uid, "status": "completed"})


def send(h: dict, b: dict) -> requests.Response:
    return requests.post(f"{B}/rf/sessions/offline", headers=h, json=b)


def test_a_replayed_offline_batch_never_counts_twice():
    gid, g = guest()
    b1, b2 = batch(), batch()
    first = send(g, b1)
    assert first.status_code == 200, first.text
    once = gains(f"g:{gid}")
    assert once[3] == 1 and (once[0] > 0 or once[1] > 0)
    assert send(g, b1).json() == first.json()  # the same batch again answers as it did, nothing more
    with ThreadPoolExecutor(4) as pool:  # a flaky line sending the same batch several times at once
        codes = [r.status_code for r in pool.map(lambda _: send(g, b1), range(4))]
    assert codes == [200] * 4
    assert gains(f"g:{gid}") == once
    assert send(g, b2).status_code == 200  # a different sprint does count
    assert gains(f"g:{gid}")[3] == 2


def test_sign_up_after_offline_use_carries_everything_once():
    gid, g = guest()
    kept = [batch(), batch()]
    for b in kept:
        assert send(g, b).status_code == 200
    guest_coins, guest_xp, _, _ = gains(f"g:{gid}")
    h, aid = create_account(gid)
    a = f"a:{aid}"
    after = gains(a)
    assert after[3] == 2 and after[0] >= guest_coins and after[1] >= guest_xp
    for b in kept:  # the phone's queue flushing again after sign-up, and a merge retry, add nothing
        assert send(h, b).status_code == 200
    assert requests.post(f"{B}/account/merge", headers=h, json={"guest_id": gid, "exam": "JEE"}).json()["merged"] is False
    assert gains(a) == after
