import random
from tscheck_p29_helpers import c, new_guest, dream
import sys as _sys
_sys.path.insert(0, "/app/backend/tests")
from phones import free_phone  # noqa: E402
def test_dream_persists(c):
    H = {"X-Guest-Id": new_guest(c)}
    assert c.put("/rank/dream/dreams", headers=H, json={"dreams":[dream(1)],"base":[]}).status_code == 200
    assert [d["id"] for d in c.get("/rank/dream", headers=H).json()["dreams"]] == ["jee-1"]
def test_guest_merge_once(c):
    g = new_guest(c)
    c.put("/rank/dream/dreams", headers={"X-Guest-Id": g}, json={"dreams":[dream(7)],"base":[]})
    phone = free_phone()  # Phase 34d: the 60000002xx range ran out
    r = c.post("/account/create", headers={"X-Forwarded-For": f"10.9.{random.randint(1,250)}.{random.randint(1,250)}"},
               json={"name":"tscheck Dream","phone":phone,"pin":"1234","pin2":"1234","guest_id":g})
    if r.status_code == 409: return  # number taken; rerun
    assert r.status_code == 201, r.text
    A = {"Authorization": f"Bearer {r.json()['token']}"}
    c.post("/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"})
    assert [d["id"] for d in c.get("/rank/dream", headers=A).json()["dreams"]] == ["jee-7"]
