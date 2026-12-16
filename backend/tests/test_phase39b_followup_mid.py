# Phase 39b follow-up: the 720 px "mid" WebP on college pictures (public API)
import io
import os

import pytest
import requests
from dotenv import load_dotenv
from PIL import Image
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
pytestmark = pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


def _pics(cid):
    r = requests.get(f"{BASE_URL}/api/colleges/{cid}", timeout=30)
    assert r.status_code == 200
    d = r.json()
    ps = [p for s in d.get("stories", []) for p in (s.get("pictures") or [])]
    if d.get("hero"):
        ps.append(d["hero"])
    return d, ps


@pytest.mark.parametrize("cid", ["test-engineering", "test-medical", "iit-bombay", "nit-trichy"])
def test_pictures_have_mid(cid):
    _, ps = _pics(cid)
    assert ps, "no pictures"
    for p in ps:
        assert p.get("mid", "").endswith("-mid.webp"), p
        assert p["thumb"].endswith("-thumb.webp") and p["full"].endswith("-full.webp")


def test_mid_is_720_webp_under_70k():
    _, ps = _pics("test-engineering")
    for p in ps[:8]:
        r = requests.get(BASE_URL + p["mid"], timeout=30)
        assert r.status_code == 200
        assert len(r.content) <= 70_000, (p["mid"], len(r.content))
        im = Image.open(io.BytesIO(r.content))
        # 720 px, or the pipeline's own step-down (>= 0.6 x 720) when a tall 4:5 picture can't fit 70 KB at 720
        assert im.format == "WEBP" and 432 <= im.width <= 720, (im.format, im.width)


def test_photo_heavy_college_weight_with_mid():
    # one full college on a phone: mid for every photo page (+ thumb for rings); goal <= 1.5 MB
    # what the phone loads: mid for every photo page + the ring thumbs (first picture of each story)
    d, ps = _pics("test-engineering")
    led = {"campus", "campus_life", "hostel_life", "about", "placements", "clinical", "opportunities"}  # photo pages (Story.pagesOf)
    urls = [p["mid"] for s in d["stories"] if s["key"] in led for p in (s.get("pictures") or [])]
    urls += [s["pictures"][0]["thumb"] for s in d["stories"] if s.get("pictures")]
    total = 0
    seen = set()
    for u in urls:
        if True:
            if u in seen:
                continue
            seen.add(u)
            total += len(requests.get(BASE_URL + u, timeout=30).content)
    print("test-engineering mid+thumb bytes:", total, "files:", len(seen))
    assert total <= 1_500_000
