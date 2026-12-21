import re
from p92_helpers import phy_chapters, pack

SHY = "\u00ad"

def _texts(o, out):
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, dict):
        for v in o.values(): _texts(v, out)
    elif isinstance(o, list):
        for v in o: _texts(v, out)

def test_physics_soft_hyphen_sparse():
    chs = phy_chapters()
    assert len(chs) >= 25
    total = with_shy = 0; multi = []
    for c in chs:
        cid = c.get("id") or c.get("chapter_id")
        p = pack(cid)
        for s in p.get("sets", []):
            ts = []
            _texts({k: v for k, v in s.items() if k not in ("id", "set_id")}, ts)
            for t in ts:
                total += 1
                if SHY in t:
                    with_shy += 1
                    for w in re.split(r"\s+", t):
                        if w.count(SHY) > 1: multi.append(w)
    ratio = with_shy / max(total, 1)
    print("texts", total, "shy", with_shy, ratio, multi[:5])
    assert ratio <= 0.065, ratio
    assert not multi, multi[:10]
