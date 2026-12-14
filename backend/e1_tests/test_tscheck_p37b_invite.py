from p37a_helpers import c, guest


def test_put_get_roundtrip_and_newer_wins():
    gid, h = guest()
    r = c.put("/rf/invite", headers=h, json={"first": 1000, "last": 5000, "day": "2026-12-14", "count": 1, "lastClose": "soft", "streak": 0})
    assert r.status_code == 200, r.text
    r = c.put("/rf/invite", headers=h, json={"first": 1000, "last": 2000, "count": 1})
    assert r.json()["state"]["last"] == 5000
    g = c.get("/rf/invite", headers=h)
    assert g.status_code == 200 and g.json()["state"]["last"] == 5000


def test_unknown_field_422():
    gid, h = guest()
    r = c.put("/rf/invite", headers=h, json={"last": 1, "tracking": "x"})
    assert r.status_code == 422, r.text


def test_no_identity_401():
    assert c.get("/rf/invite").status_code == 401
