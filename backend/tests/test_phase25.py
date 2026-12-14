"""Phase 25 (pocket C) read-only additions: GET /rf/feed, GET /rf/players/{pid} arena fields with head_to_head.last
(REQ-622) and GET /rf/players/{pid}/h2h. Each test makes its own players and match."""
import time
import uuid

import requests

from tests.test_phase20 import B
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from phones import free_phone  # noqa: E402

CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def account(name: str) -> dict:
    g = {"X-Guest-Id": "zz" + uuid.uuid4().hex[:12]}
    for _ in range(5):
        r = requests.post(f"{B}/account/create", headers=g, json={"name": name, "phone": free_phone(), "pin": "5172", "pin2": "5172"})
        if r.status_code != 409:
            break
    assert r.status_code in (200, 201), r.text
    h = {"Authorization": "Bearer " + r.json()["token"]}
    requests.put(f"{B}/me/exam", headers=h, json={"exam": "JEE"})
    return h


def befriend(a: dict, b: dict) -> None:
    code = requests.get(f"{B}/rf/friends/code", headers=b).json()["code"]
    assert requests.post(f"{B}/rf/friends", headers=a, json={"code": code}).status_code == 200


def pid_of(h: dict) -> str:
    return requests.get(f"{B}/rf/players/me", headers=h).json()["pid"]


def duel_won_by(winner: dict, loser: dict) -> str:
    """A 1 v 1 by duel code; the loser skips every card, the winner answers each (0 right in 30 is a 1-in-5000 chance)."""
    d = requests.post(f"{B}/rf/duels", headers=loser, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = requests.post(f"{B}/rf/duels/join", headers=winner, json={"code": d["code"], "exam": "JEE"}).json()
    time.sleep(max(0, j["start_at"] - j["server_now"]) + 0.4)
    did = j["id"]
    for i in range(30):
        requests.post(f"{B}/rf/duels/{did}/answer", headers=loser, json={"index": i, "outcome": "skipped"})
        requests.post(f"{B}/rf/duels/{did}/answer", headers=winner, json={"index": i, "outcome": "answer", "choice": 0})  # about 1 in 4 right
    assert requests.get(f"{B}/rf/duels/{did}", headers=winner).json()["status"] == "finished"
    return did


def test_profile_h2h_last_and_feed():
    a, b = account("Tqf Asha"), account("Tqf Bela")
    befriend(a, b)
    did = duel_won_by(b, a)
    pb = pid_of(b)
    p = requests.get(f"{B}/rf/players/{pb}", headers=a).json()
    assert p["is_me"] is False and p["relation"]["friend"] is True and p["relation"]["blocked"] is False
    h = p["head_to_head"]
    assert h["played"] == 1 and h["them"] + h["you"] <= 1 and h["last"]["id"] == did and h["last"]["picks"]
    assert "friend_code" not in p and "phone" not in str(p).lower()
    rows = requests.get(f"{B}/rf/players/{pb}/h2h", headers=a).json()["items"]
    assert rows[0]["id"] == did and rows[0]["you"] <= rows[0]["them"]
    assert requests.get(f"{B}/rf/players/{pid_of(a)}/h2h", headers=a).status_code == 404  # never with yourself
    me = requests.get(f"{B}/rf/players/me", headers=a).json()
    assert me["is_me"] is True and me["friend_code"] and me["friend_count"] == 1 and "relation" not in me
    feed = requests.get(f"{B}/rf/feed", headers=a).json()["items"]
    assert any(e["kind"] == "win" and e["id"] == did + ":win" and e["data"]["vs"] == "Tqf Asha" for e in feed)  # a friend beat a real player
    assert all(set(e) >= {"id", "kind", "data", "ts", "from"} and e["from"]["pid"] == pb for e in feed)  # only friends' news


def test_feed_needs_account_and_blocks_hide():
    assert requests.get(f"{B}/rf/feed", headers={"X-Guest-Id": "zz" + uuid.uuid4().hex[:12]}).status_code == 200  # Phase 37a: guests have a feed
    a, b = account("Tqf Chir"), account("Tqf Devi")
    befriend(a, b)
    duel_won_by(b, a)
    assert requests.post(f"{B}/rf/blocks", headers=a, json={"pid": pid_of(b)}).status_code == 200
    assert requests.get(f"{B}/rf/feed", headers=a).json()["items"] == []
    assert requests.get(f"{B}/rf/players/{pid_of(b)}/h2h", headers=a).status_code == 404
