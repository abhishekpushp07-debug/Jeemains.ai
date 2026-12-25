import httpx

B = "http://localhost:8001/api"
FORMULA = "71a44e0b59d3f11e8c3a91532c11a096bb383605da1dd809829859087d4fb811.jpeg"


def test_catalog_portal_jee_on_neet_off():
    r = httpx.get(f"{B}/match/v1/catalog", timeout=20)
    assert r.status_code == 200
    assert r.json()["features"]["portal"] == {"JEE": True, "NEET": False}


def test_story_rings_jee6_neet8():
    for exam, n in (("JEE", 6), ("NEET", 8)):
        r = httpx.get(f"{B}/stories/rings", params={"exam": exam}, timeout=20)
        assert r.status_code == 200
        rings = [x for x in r.json()["rings"] if x["exam"] == exam and x["count"] > 0]
        assert len(rings) == n, (exam, [x["id"] for x in rings])


def test_art_webp_or_redirect_and_bad_file_fallback():
    r = httpx.get(f"{B}/art/v1/pf/384/{FORMULA}", timeout=30)
    if r.status_code == 200:
        assert r.headers["content-type"] == "image/webp"
    else:
        assert r.status_code == 307 and r.headers["location"].endswith(FORMULA)
    # second call should be served from cache as webp
    r2 = httpx.get(f"{B}/art/v1/pf/384/{FORMULA}", timeout=30)
    assert r2.status_code == 200 and r2.headers["content-type"] == "image/webp"
    bad = httpx.get(f"{B}/art/v1/pf/384/tscheckbadfile_0000.jpeg", timeout=30)
    assert bad.status_code in (307, 404), bad.status_code
    if bad.status_code == 307:
        assert bad.headers["location"].endswith("tscheckbadfile_0000.jpeg")
