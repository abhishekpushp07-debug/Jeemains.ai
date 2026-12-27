"""P116 (L10): store kit, web readiness and Android config, checked from the files and the live server."""
import json
import struct
from pathlib import Path

import requests

API = "http://localhost:8001/api"
FE = Path("/app/frontend")
KIT = Path("/app/memory/product/phase116/play.md")
SHOTS = Path("/app/store-screenshots/v1")


def test_seo_files_follow_the_serving_host():
    r = requests.get(f"{API}/seo/robots.txt", headers={"Host": "witcards.example", "X-Forwarded-Proto": "https"})
    assert r.status_code == 200 and "Sitemap: https://witcards.example/api/seo/sitemap.xml" in r.text and "Disallow: /api/" in r.text
    x = requests.get(f"{API}/seo/sitemap.xml", headers={"Host": "witcards.example", "X-Forwarded-Proto": "https"})
    assert x.headers["content-type"].startswith("application/xml")
    assert "<loc>https://witcards.example/</loc>" in x.text and "/api/legal/delete-account.html" in x.text
    for f in ("robots.txt", "sitemap.xml", "manifest.json", "brand/og-1200x630.jpg"):
        assert (FE / "public" / f).exists(), f
    html = (FE / "public/index.html").read_text()
    assert all(k in html for k in ('name="description"', 'property="og:image"', 'twitter:card', "<title>Wit Cards</title>"))


def test_android_target_api_16kb_and_permissions():
    a = json.loads((FE / "app.json").read_text())["expo"]
    bp = next(p[1] for p in a["plugins"] if isinstance(p, list) and p[0] == "expo-build-properties")["android"]
    assert bp["targetSdkVersion"] >= 36 and bp["compileSdkVersion"] >= 36
    assert "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" in a["android"]["blockedPermissions"]
    assert a["android"]["package"] == "com.witcards.app"
    rn = json.loads((FE / "node_modules/react-native/package.json").read_text())["version"]
    assert tuple(int(x) for x in rn.split(".")[:2]) >= (0, 77)  # RN >= 0.77 builds 16 KB page-aligned native libraries


def test_play_kit_has_every_required_part():
    s = KIT.read_text()
    for k in ("Data safety", "Content rating", "Contains ads | **No**", "App access", "Education", "support@witcards.app",
              "/api/legal/privacy.html", "/api/legal/terms.html", "/api/legal/delete-account.html", "### English", "हिन्दी",
              "Closed testing", "12 testers", "14 din", "Tester list template", "Organization account"):
        assert k in s, k
    assert s.count("Not affiliated with NTA, MCC, JoSAA or any counselling body") >= 3
    texts = s.split("### English")[1].split("## 6")[0]  # the store texts themselves (the rule line above names the word)
    assert "official" not in texts.lower()


def test_store_graphics_sizes_and_manifest():
    m = json.loads((SHOTS / "manifest.json").read_text())
    want = {"android-phone": (1080, 1920), "tablet-7": (1200, 1920), "tablet-10": (1600, 2560)}
    for st in m["sets"]:
        assert len(st["images"]) >= 4 and (st["width"], st["height"]) == want[st["id"]]
    files = list(SHOTS.rglob("*.png"))
    for f in files:
        d = f.read_bytes()[:26]
        w, h = struct.unpack(">II", d[16:24])
        assert d[25] == 2, f  # truecolour, no alpha
        if "graphics/feature" in str(f):
            assert (w, h) == (1024, 500)
        if "graphics/icon" in str(f):
            assert (w, h) == (512, 512)
    assert len(files) >= 17 and (SHOTS / "store-screenshots-v1.zip").exists()
