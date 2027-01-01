from p144_helpers import client, signin, me_pid, guest


def test_report_then_duplicate_409_and_owner_list_404():
    with client() as c:
        h1 = signin(c, 1)
        g = guest()
        target = me_pid(c, g)  # fresh tscheck guest = a target test-1 never reported before
        r = c.post("/moderation/report", headers=h1, json={"pid": target, "reason": "Abusive name"})
        assert r.status_code == 200, r.text
        assert r.json().get("message") == "Report bhej di"
        r2 = c.post("/moderation/report", headers=h1, json={"pid": target, "reason": "Spam"})
        assert r2.status_code == 409, r2.text
        assert "already reported" in r2.json()["detail"]
        assert c.get("/moderation/reports").status_code == 404
        assert c.get("/moderation/reports", headers={"X-Owner-Token": "wrong"}).status_code == 404


def test_self_report_and_bad_reason_refused():
    with client() as c:
        h1 = signin(c, 1)
        pid = me_pid(c, h1)
        assert c.post("/moderation/report", headers=h1, json={"pid": pid, "reason": "Spam"}).status_code == 400
        assert c.post("/moderation/report", headers=h1, json={"pid": pid, "reason": "Nope"}).status_code == 422
