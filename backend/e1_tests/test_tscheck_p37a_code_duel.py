import uuid
from p37a_helpers import *
def test_guest_code_duel():
    _, a = guest(); _, b = guest()
    befriend(a, b)
    d = c.post("/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex})
    assert d.status_code == 200 and d.json().get("code"), d.text
    j = c.post("/rf/duels/join", headers=b, json={"code": d.json()["code"], "exam": "JEE"})
    assert j.status_code == 200 and j.json()["status"] == "ready", j.text
    print(j.text[:300])
