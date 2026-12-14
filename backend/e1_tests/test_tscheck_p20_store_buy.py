"""JRN-215..219, 221: catalog prices, buying with coins/diamonds, once-only charging, freezes."""
import concurrent.futures as cf
import uuid

import httpx

from p20_helpers import B, buy, grant, guest, shop

AV = {"av_topper": 0, "av_scholar": 0, "av_robo": 0, "av_owl": 0, "av_photon": 300, "av_atom": 300, "av_ninja": 400, "av_rocket": 400,
      "av_thunder": 700, "av_crystal": 700, "av_samurai": 800, "av_ice": 800, "av_phoenix": 1500, "av_dragon": 1500, "av_galaxy": 2000, "av_nova": 2000}


def test_avatar_catalog():
    h, _ = guest()
    items = shop(h)["items"]
    av = {i["id"]: i for i in items if i["slot"] == "avatar"}
    assert len(av) == 18
    for k, p in AV.items():
        assert av[k]["price"] == p, (k, av[k])
    assert av["av_ruby"]["gems"] == {"red": 8, "blue": 2} and av["av_emperor"]["gems"] == {"emerald": 2, "gold": 1}
    titles = " ".join(i["title"] for i in av.values()).lower()
    assert "panda" not in titles and "Owl Scholar" in [i["title"] for i in av.values()]
    r = httpx.get(f"{B}/rf/art/avatar/av_owl.webp", timeout=30)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image")


def test_buy_coins_once_rebuy_short():
    h, uid = guest()
    r = buy(h, "frame_gold")
    assert r.status_code == 409 and r.json()["detail"] == "Not enough coins — you need 250. Earn more in sprints and duels."
    grant(uid, coins=300)
    assert buy(h, "frame_gold").status_code == 200
    assert shop(h)["coins"] == 50
    r = buy(h, "frame_gold")
    assert r.status_code == 409 and r.json()["detail"] == "You already own this."
    assert shop(h)["coins"] == 50
    r = buy(h, "av_topper")
    assert r.json()["detail"] == "You already own this. It is free for everyone."


def test_diamonds_once_and_short():
    h, uid = guest()
    r = buy(h, "frame_ruby")
    assert r.status_code == 409 and r.json()["detail"].startswith("Not enough diamonds. You need 6 Red") and r.json()["detail"].endswith("Win them with Phoenix streaks."), r.json()
    grant(uid, **{"diamonds.red": 7})
    assert buy(h, "frame_ruby").status_code == 200
    assert buy(h, "frame_ruby").status_code == 409
    assert shop(h)["diamonds"]["red"] == 1


def test_parallel_and_freezes():
    h, uid = guest()
    grant(uid, coins=1000)
    with cf.ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda _: httpx.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_neon"}, timeout=30), range(5)))
    assert shop(h)["coins"] == 600
    rid = uuid.uuid4().hex[:12]
    with cf.ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda _: httpx.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": rid}, timeout=30), range(5)))
    s = shop(h)
    assert s["coins"] == 480 and s["freezes"] == 1
    assert buy(h, "streak_freeze").status_code == 200
    s = shop(h)
    assert s["coins"] == 360 and s["freezes"] == 2
