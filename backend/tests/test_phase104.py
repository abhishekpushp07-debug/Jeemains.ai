# Phase 104: the Formula / Match art host, the preview portal switch and every formula ring reachable (read-only checks;
# nothing is written to Mongo by these tests).
import json
import os
from pathlib import Path

import requests

LOCAL = "http://localhost:8001"
PF = {
    "formula": "71a44e0b59d3f11e8c3a91532c11a096bb383605da1dd809829859087d4fb811.jpeg",
    "match": "72da3e87de47fb82db083f028c3d4d69311c70dd0d071e081c956514709a6e22.jpeg",
    "match_base": "8cf875641ba3c548d921e483dd565f4633b5c4f44899f4928c42b84f6afbe25c.jpeg",
}
DREAM = "3a1d35d9a6b8f94fc17d4d10eac415de7aea4bc83803342ca8bbc68cd89195c7.jpeg"


def test_art_hosts_are_exactly_the_three_public_job_paths():
    from features.art.router import HOSTS
    assert set(HOSTS) == {"ca", "pi", "pf"}
    assert HOSTS["pf"] == "https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/"
    assert HOSTS["pi"] == "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/"


def test_phase104_bubble_art_is_served_small_or_redirects_to_the_original():
    for host, f in [("pf", PF["formula"]), ("pf", PF["match"]), ("pf", PF["match_base"]), ("pi", DREAM)]:
        r = requests.get(f"{LOCAL}/api/art/v1/{host}/384/{f}", allow_redirects=False, timeout=30)
        assert r.status_code in (200, 307), (f, r.status_code)
        if r.status_code == 200:
            assert r.headers["content-type"] == "image/webp" and 1000 < len(r.content) < 60_000
        else:
            assert r.headers["location"].endswith(f)
    assert requests.get(f"{LOCAL}/api/art/v1/zz/384/{PF['formula']}", timeout=10).status_code in (400, 404, 422)


def test_preview_portal_is_jee_on_neet_off_and_the_repo_file_is_unchanged():
    p = requests.get(f"{LOCAL}/api/match/v1/catalog", timeout=30).json()["features"]["portal"]
    assert p == {"JEE": True, "NEET": False}
    f = json.loads(Path("/app/backend/data/match_release/portal.json").read_text())
    assert f.get("JEE") is True and f.get("NEET") is False


def test_every_formula_ring_is_reachable_jee_6_neet_8():
    rings = requests.get(f"{LOCAL}/api/stories/rings", timeout=30).json()["rings"]
    by = {e: [r for r in rings if r["exam"] == e and r["count"] > 0] for e in ("JEE", "NEET")}
    assert len(by["JEE"]) == 6 and len(by["NEET"]) == 8
    for e, rs in by.items():
        assert {r["subject"] for r in rs} == ({"Physics", "Chemistry", "Maths"} if e == "JEE" else {"Physics", "Chemistry", "Botany", "Zoology"})
        assert sorted(r["class"] for r in rs) == sorted([11, 12] * (3 if e == "JEE" else 4))
        q = requests.get(f"{LOCAL}/api/stories/rings", params={"exam": e}, timeout=30).json()["rings"]
        assert {r["id"] for r in q} == {r["id"] for r in rs}
        for r in rs:
            d = requests.get(f"{LOCAL}/api/stories/ring/{r['id']}", timeout=30)
            assert d.status_code == 200 and len(d.json()["slides"]) == r["count"]


def test_infinity_layer_asset_is_small_and_transparent():
    from PIL import Image
    p = "/app/frontend/assets/images/match_infinity.webp"
    assert os.path.getsize(p) <= 40_000
    im = Image.open(p)
    assert im.mode == "RGBA"
    a = im.getchannel("A")
    w, h = im.size
    assert a.getpixel((0, 0)) == 0 and a.getpixel((w - 1, h - 1)) == 0  # keyed-out corners
    assert a.getpixel((int(w * 0.25), h // 2)) == 0 and a.getpixel((int(w * 0.75), h // 2)) == 0  # the two loop holes
    assert max(a.getdata()) == 255
