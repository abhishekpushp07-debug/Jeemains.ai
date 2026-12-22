"""JRN-9603/9612 API: share code, wrong code, shared RF friends, friend invite inbox -> join."""
import pytest
from p96_helpers import D, BASE, CH, c, guest, track, cleanup, befriend, pid_of


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_code_join_and_wrong_code():
    a, b = guest("ca"), guest("cb")
    with c() as x:
        r = x.post(D + "/invite", json={"chapter_ids": [CH], "level": 20}, headers=a)
        assert r.status_code == 201 and len(r.json()["code"]) == 6, r.text
        did = track(r.json()["duel_id"])
        bad = x.post(D + "/join", json={"code": "ZZZZZ9"}, headers=b)
        assert bad.status_code >= 400 and bad.json()["error"]["message"], bad.text
        j = x.post(D + "/join", json={"code": r.json()["code"]}, headers=b)
        assert j.status_code == 200 and j.json()["duel_id"] == did and j.json()["status"] == "live"
        x.post(f"{D}/{did}/forfeit", headers=b)


def test_rf_friend_can_be_invited_and_inbox_accept():
    a, b = guest("fa"), guest("fb")
    befriend(a, b)
    with c() as x:
        fl = x.get(BASE + "/rf/friends", headers=a).json()["items"]
        bpid = pid_of(b)
        assert any(f["pid"] == bpid for f in fl), fl
        r = x.post(D + "/invite", json={"chapter_ids": [CH], "level": 20, "friend_pid": bpid}, headers=a)
        assert r.status_code == 201, r.text
        did = track(r.json()["duel_id"])
        inv = x.get(D + "/inbox", headers=b).json()["invites"]
        mine = [i for i in inv if i["duel_id"] == did]
        assert mine and mine[0]["code"] == r.json()["code"], inv
        j = x.post(D + "/join", json={"code": mine[0]["code"]}, headers=b).json()
        assert j["duel_id"] == did and j["status"] == "live"
        assert x.get(f"{D}/{did}", headers=a).json()["status"] == "live"
        x.post(f"{D}/{did}/forfeit", headers=b)


def test_non_friend_invite_refused():
    a, b = guest("na"), guest("nb")
    with c() as x:
        r = x.post(D + "/invite", json={"chapter_ids": [CH], "level": 20, "friend_pid": pid_of(b)}, headers=a)
        assert r.status_code == 409, r.text
