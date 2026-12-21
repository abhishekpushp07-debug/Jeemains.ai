import json
from p92_helpers import catalog, phy_chapters, pack
from features.match.engine.core import new_game


def test_catalog_physics_29():
    d = catalog()
    assert d["features"].get("multi_chapter") is True
    chs = phy_chapters()
    assert len(chs) == 29, len(chs)
    for c in chs:
        assert c["set_count"] > 0 and c.get("content_ceiling"), c


def test_deal_fills_anchor_cap():
    res, short50 = {}, []
    ok20 = ok50 = 0
    for c in phy_chapters():
        sets = pack(c["chapter_id"])["sets"]
        r = {}
        for L in (20, 50):
            s, _ = new_game(sets, L, 7)
            anchors = sum(1 for t in s["board"] if t and t["kind"] == "anchor")
            r[L] = (s["cap"], anchors)
        res[c["chapter_id"]] = r
        ok20 += r[20][1] >= 3
        if r[50][1] >= 4:
            ok50 += 1
        else:
            short50.append((c["chapter_id"], r[50]))
    print(json.dumps({"ok20": ok20, "ok50": ok50, "short50": short50}))
    assert ok20 == 29, res
    assert ok50 >= 24, short50
