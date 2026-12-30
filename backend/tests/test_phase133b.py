# Phase 133b: cache policy on GETs, beacon per-screen breakdown, owner page token gate, service-worker + smooth-mode wiring.
import json
import os
import re
from pathlib import Path

import requests

API = "http://localhost:8001/api"
FE = Path("/app/frontend")


def test_public_get_is_public_with_edge_directives_and_etag_304():
    r = requests.get(f"{API}/stories/rings", params={"exam": "JEE"}, timeout=20)
    assert r.status_code == 200
    cc = r.headers["cache-control"]
    assert cc.startswith("public") and "s-maxage=" in cc and "stale-while-revalidate=" in cc
    tag = r.headers["etag"]
    r2 = requests.get(f"{API}/stories/rings", params={"exam": "JEE"}, headers={"If-None-Match": tag}, timeout=20)
    assert r2.status_code == 304 and r2.content == b""
    r3 = requests.get(f"{API}/stories/rings", params={"exam": "JEE"}, headers={"If-None-Match": "W/" + tag}, timeout=20)
    assert r3.status_code == 304  # the preview / CDN edge weakens the tag


def test_route_own_public_policy_is_kept_and_extended():
    r = requests.get(f"{API}/app/home", timeout=20)
    assert r.headers["cache-control"].startswith("public, max-age=30") and "s-maxage=" in r.headers["cache-control"]


def test_personal_get_is_private_no_store_and_has_no_etag():
    r = requests.get(f"{API}/rf/profile", headers={"X-Guest-Id": "p133b-test-guest-cache"}, timeout=20)
    assert r.status_code == 200
    assert r.headers["cache-control"] == "private, no-store" and "etag" not in {k.lower() for k in r.headers}


def test_immutable_images_untouched():
    from core.cache_policy import _with_edge
    assert _with_edge(b"public, max-age=31536000, immutable") == b"public, max-age=31536000, immutable"
    assert _with_edge(b"no-cache") == b"no-cache"
    assert _with_edge(b"public, max-age=30") == b"public, max-age=30, s-maxage=60, stale-while-revalidate=600"


def test_beacon_keeps_only_bounded_screen_rows():
    from features.perf import clean, screen_table
    doc = clean({"session": "s133b", "screens": [{"s": "/subject", "ms": 420, "net": 210, "kb": 3.5, "name": "Ravi"},
                                                {"s": "javascript:alert(1)", "ms": 5}, {"s": "/x y", "ms": 3}, {"s": "/chapter", "ms": "x"}]})
    assert doc["screens"] == [{"s": "/subject", "ms": 420.0, "net": 210.0, "kb": 3.5}]
    t = screen_table([doc, {"screens": [{"s": "/subject", "ms": 600.0, "net": 100.0, "kb": 1.0}]}])
    assert t[0]["screen"] == "/subject" and t[0]["opens"] == 2 and t[0]["render_ms"] is not None


def test_beacon_accepted_and_owner_page_needs_token():
    assert requests.post(f"{API}/perf/v1/beacon", data=json.dumps({"session": "p133b-t", "screens": [{"s": "/home", "ms": 300, "net": 0, "kb": 0}]}), timeout=20).status_code == 204
    assert requests.get(f"{API}/perf/v1/owner/sessions", timeout=20).status_code == 404
    tok = os.environ.get("OWNER_ADMIN_TOKEN")
    if tok:
        r = requests.get(f"{API}/perf/v1/owner/sessions", headers={"X-Owner-Token": tok}, timeout=20)
        assert r.status_code == 200 and "screens" in r.json()


def test_service_worker_is_versioned_and_never_reloads_by_itself():
    sw = (FE / "public/sw.js").read_text()
    assert 'searchParams.get("v")' in sw and '"wc-shell-" + V' in sw and "caches.delete(k)" in sw
    assert "location.reload" not in sw and "update-ready" in sw
    assert "authorization" in sw and "x-guest-id" in sw  # personal requests are never stored
    reg = (FE / "src/boot/sw.web.ts").read_text()
    assert "/sw.js?v=" in reg
    stab = (FE / "src/boot/Stability.tsx").read_text()
    assert "Naya version aa gaya" in stab and re.search(r"onPress=\{\(\) => \{ if \(typeof location", stab)


def test_one_look_no_toggle_no_loops_and_native_config_untouched():
    """owner (REQ-13336..13340): one static look, no Settings toggle, functional motion <= 150 ms, native config untouched"""
    m = (FE / "src/motion/MotionProvider.tsx").read_text()
    assert "blur: false" in m and "decor: false" in m and "export const LOOPS = false" in m and "probeFps" not in m
    assert "smooth" not in (FE / "app/settings.tsx").read_text().lower().replace("smoothly", "")
    assert "return true;" in (FE / "src/jl/motion.tsx").read_text()  # Rapid Fire's loops always rest
    lay = (FE / "app/_layout.tsx").read_text()
    assert "animationDuration: 150" in lay and "slide_from" not in lay and "fade_from_bottom" not in lay
    assert "withSpring" not in (FE / "src/glass/liquid/Droplet.tsx").read_text()
    app = json.loads((FE / "app.json").read_text())
    assert "chunking" not in json.dumps(app.get("expo", {}).get("experiments", {}))


def test_bootstrap_bundles_home_config_catalog_exactly():
    b = requests.get(f"{API}/app/bootstrap", timeout=20)
    assert b.status_code == 200 and b.headers["cache-control"].startswith("public") and "etag" in {k.lower() for k in b.headers}
    j = b.json()
    assert j["home"] == requests.get(f"{API}/app/home", timeout=20).json()
    assert j["config"] == requests.get(f"{API}/app/config", timeout=20).json()
    assert j["catalog"] == requests.get(f"{API}/match/v1/catalog", timeout=20).json()


def test_p133c_granular_stays_dropped():
    """P133c: granular chunks + shims lost the same-hour A/B even with the SW (56 vs 61); app.json and the web layout stay as they were."""
    import json
    cfg = json.loads((FE / "app.json").read_text())["expo"]
    router = next(x[1] for x in cfg["plugins"] if isinstance(x, list) and x[0] == "expo-router")
    assert router == {"asyncRoutes": {"default": False, "web": "production"}}, router
    assert "chunk" not in json.dumps(cfg.get("web", {})).lower() and "chunk" not in json.dumps(cfg.get("experiments", {})).lower()
    assert not (FE / "app/_layout.web.tsx").exists() and not (FE / "src/boot/roots.web.tsx").exists()


def test_p133c_sw_precache_is_guarded():
    """REQ-13342: the SW precaches only hashed same-origin chunks the entry lists, after the first idle, never on 2g/Data Saver."""
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2] / "frontend"
    sw = (root / "public" / "sw.js").read_text()
    assert 'e.data?.type !== "precache"' in sw and "HASHED.test(new URL(e.data.entry, location.origin).pathname)" in sw
    assert "if (!HASHED.test(p)) continue;" in sw and "setTimeout(t, 1200)" in sw  # hashed only, one chunk per 1.2 s
    assert "only the current build's page may prune" in sw and "!want.has(p) && !own.has(p)" in sw  # old builds' chunks only
    boot = (root / "src" / "boot" / "sw.web.ts").read_text()
    assert "saveData" in boot and "2g" in boot and 'type: "precache"' in boot


def test_p133c_progressive_render_keeps_the_fold():
    """REQ-13343: Quiz and Settings paint the fold first; the rest waits one frame on a fixed-height placeholder."""
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2] / "frontend"
    lobby = (root / "src" / "jl" / "rapid" / "LobbyTab.tsx").read_text()
    assert lobby.index('testID="rf-start-button"') < lobby.index("<AfterPaint fallback=") < lobby.index("<WeakSprintStrip")
    st = (root / "app" / "settings.tsx").read_text()
    assert st.index('testID="settings-exam-switch"') < st.index("<AfterPaint fallback=") < st.index('testID="settings-match-haptics"')
