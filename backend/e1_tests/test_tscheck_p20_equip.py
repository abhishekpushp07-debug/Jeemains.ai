"""JRN-220: equip owned items; unowned rejected with exact copy; look visible to others."""
from p20_helpers import B, C, buy, equip, grant, guest, me, shop


def test_equip_and_reject():
    h, uid = guest()
    r = equip(h, "frame_gold")
    assert r.status_code == 409 and r.json()["detail"] == "Buy this item first."
    r = equip(h, "av_nova")
    assert r.status_code == 409 and r.json()["detail"] == "Buy this avatar first."
    grant(uid, coins=700)
    assert buy(h, "frame_gold").status_code == 200 and buy(h, "av_photon").status_code == 200
    assert equip(h, "frame_gold").status_code == 200 and equip(h, "av_photon").status_code == 200
    look = shop(h)["look"]
    assert look["avatar"] == "av_photon" and look["frame"] == "frame_gold"
    pid = me(h)["pid"]
    other, _ = guest()
    p = C.get(f"{B}/rf/players/{pid}", headers=other).json()
    assert p.get("avatar") == "av_photon" and p.get("frame") == "frame_gold", p
