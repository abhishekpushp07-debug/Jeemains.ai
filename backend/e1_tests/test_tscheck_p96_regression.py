"""JRN-9613 API: portal flag unchanged; Rapid Fire duel + friends + gangs + badla still answer."""
import uuid
from p96_helpers import BASE, c, guest


def test_catalog_portal_off():
    with c() as x:
        f = x.get(BASE + "/match/v1/catalog").json()["features"]["portal"]
        assert f == {"JEE": False, "NEET": False}, f


def test_rapid_fire_still_works():
    a = guest("rf")
    with c() as x:
        r = x.post(BASE + "/rf/duels", json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}],
                                             "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}, headers=a)
        assert r.status_code in (200, 201), r.text
        did = r.json().get("id") or r.json().get("duel", {}).get("id")
        assert x.get(BASE + "/rf/gangs", headers=a).status_code == 200
        assert x.get(BASE + "/rf/friends", headers=a).status_code == 200
        assert x.get(BASE + "/rf/badla", headers=a).status_code == 200
        if did:
            x.post(f"{BASE}/rf/duels/{did}/cancel", headers=a)
