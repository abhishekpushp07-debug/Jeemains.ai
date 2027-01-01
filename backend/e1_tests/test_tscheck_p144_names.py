import random
from p144_helpers import client, guest, signin

BAD = "Chutiya King"


def test_profile_name_blocklisted_refused_clean_ok():
    with client() as c:
        g = guest()
        r = c.post("/rf/profile/name", headers=g, json={"name": BAD})
        assert r.status_code in (400, 422), r.text
        ok = c.post("/rf/profile/name", headers=g, json={"name": "tscheck Ravi"})
        assert ok.status_code == 200, ok.text


def test_signup_blocklisted_name_refused():
    with client() as c:
        phone = f"60000002{random.randint(10, 99)}"
        r = c.post("/account/create", json={"phone": phone, "pin": "5172", "pin2": "5172", "name": BAD})
        assert r.status_code in (400, 422), r.text
