"""Phase 37b: the invitation counters' server mirror (REQ-893/894). The device is the source of truth; the mirror keeps
the copy that has seen more, is private to its player, and is carried through the guest → account merge exactly once."""
import os
import sys
import uuid

import requests

sys.path.insert(0, os.path.dirname(__file__))
from test_phase37a import DB, create_account, guest  # noqa: E402

B = "http://localhost:8001/api"


def state(last: float, streak: int = 0, close: str = "soft") -> dict:
    return {"first": 1.0, "last": last, "day": "2026-12-01", "count": 1, "lastClose": close, "noDay": None, "streak": streak}


def test_mirror_keeps_the_copy_that_has_seen_more_and_is_private():
    _, a = guest()
    _, b = guest()
    assert requests.get(f"{B}/rf/invite", headers=a).json() == {"state": None}
    assert requests.put(f"{B}/rf/invite", headers=a, json=state(200.0, 1, "abhi")).json()["state"]["last"] == 200.0
    assert requests.put(f"{B}/rf/invite", headers=a, json=state(100.0)).json()["state"]["last"] == 200.0  # an older copy never wins
    assert requests.get(f"{B}/rf/invite", headers=b).json() == {"state": None}  # one guest never sees another's
    assert requests.put(f"{B}/rf/invite", headers=a, json={**state(1.0), "tracking": "x"}).status_code == 422  # nothing else is stored


def test_mirror_merges_into_the_account_once():
    gid, g = guest()
    requests.put(f"{B}/rf/invite", headers=g, json=state(500.0, 2, "abhi"))
    h, aid = create_account(gid)
    got = DB["invite_state"].find_one({"uid": f"a:{aid}"})
    assert got and got["state"]["last"] == 500.0 and got["state"]["streak"] == 2
    assert not DB["invite_state"].find_one({"uid": f"g:{gid}"})
    again = requests.post(f"{B}/account/merge", headers=h, json={"guest_id": gid, "exam": "JEE"}).json()
    assert again["merged"] is False
    assert DB["invite_state"].find_one({"uid": f"a:{aid}"})["state"] == got["state"]


def test_signed_in_player_can_read_its_mirror():
    h, aid = create_account("p37b" + uuid.uuid4().hex[:10])
    assert requests.get(f"{B}/rf/invite", headers=h).status_code == 200
