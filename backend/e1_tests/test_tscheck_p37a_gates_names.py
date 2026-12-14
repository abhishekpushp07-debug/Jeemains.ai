from p37a_helpers import *
def test_change_pin_401_and_name_filter():
    _, a = guest()
    assert c.post("/account/change-pin", headers=a, json={"current_pin": "1111", "pin": "2222", "pin2": "2222"}).status_code == 401
    rg = c.post("/rf/profile/name", headers=a, json={"name": "Chutiya"})
    h, _ = account()
    ra = c.post("/rf/profile/name", headers=h, json={"name": "Chutiya"})
    assert rg.status_code == 400 and ra.status_code == 400 and rg.json() == ra.json(), (rg.text, ra.text)
