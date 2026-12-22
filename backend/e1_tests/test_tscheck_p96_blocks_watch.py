"""JRN-9609/9610 API: block stops pairing and invites; a friend sees the live duel and can watch."""
import uuid, pytest
from p96_helpers import D, BASE, CH, c, guest, track, cleanup, befriend, pid_of, pair_code


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_block_no_pair_no_invite():
    a, b = guest("ba"), guest("bb")
    befriend(a, b)
    lvl = 20 + (uuid.uuid4().int % 40)
    with c() as x:
        r = x.post(BASE + "/rf/blocks", json={"pid": pid_of(b)}, headers=a)
        assert r.status_code == 200, r.text
        qa = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl}, headers=a).json()
        track(qa["duel_id"])
        qb = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": lvl}, headers=b).json()
        track(qb["duel_id"])
        assert qa["duel_id"] != qb["duel_id"]
        for h, other in ((a, b), (b, a)):
            i = x.post(D + "/invite", json={"chapter_ids": [CH], "level": 20, "friend_pid": pid_of(other)}, headers=h)
            assert i.status_code == 409 and i.json()["error"]["code"] == "cannot_invite", i.text
        for d, h in ((qa, a), (qb, b)):
            x.post(f"{D}/{d['duel_id']}/forfeit", headers=h)


def test_friend_sees_live_and_watches():
    a, b, f = guest("wa"), guest("wb"), guest("wf")
    befriend(a, f)
    v = pair_code(a, b)
    did = v["duel_id"]
    with c() as x:
        live = x.get(D + "/live", headers=f).json()["duels"]
        assert any(d.get("duel_id") == did for d in live), live
        x.post(f"{D}/{did}/progress", json={"score": 30, "tiles_left": 22, "lives": 5, "moves": 2, "elapsed_ms": 900}, headers=a)
        w = x.get(f"{D}/{did}/watch", headers=f)
        assert w.status_code == 200 and w.json()["you_seat"] is None and "config" not in w.json()
        assert any((s["progress"] or {}).get("score") == 30 for s in w.json()["seats"])
        x.post(f"{D}/{did}/forfeit", headers=b)
        w = x.get(f"{D}/{did}/watch", headers=f).json()
        assert w["status"] == "settled" and w["result"]["winner_seat"] == 0
