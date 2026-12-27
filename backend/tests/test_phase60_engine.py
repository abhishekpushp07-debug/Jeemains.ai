"""Phase 60: figure + content engine (no network or AI here: licence rule, WebP size, spend cap, figure route, payload URL)."""
import io

import httpx
import pytest

from features.witcards.engine import figures as F
from features.witcards.engine.core import CapReached, Run
from features.witcards.importer import check_figure

API = "http://localhost:8001/api"


def test_only_allowed_licences_pass():
    for ok in ("Public domain", "CC0", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-SA 2.5", "Public domain (NASA)"):
        assert F.allowed_licence(ok), ok
    for bad in ("CC BY-NC 4.0", "CC BY-ND 4.0", "CC BY-NC-SA 3.0", "GFDL", "All rights reserved", "", "Unknown"):
        assert not F.allowed_licence(bad), bad
    assert check_figure({"key": "lom/a.webp", "kind": "free", "credit": "x", "licence": "GFDL", "source_url": "https://commons.wikimedia.org/wiki/File:X.png"})
    assert check_figure({"key": "lom/a.webp", "kind": "ai", "credit": "AI", "labels": ["F", "mg", "N"]}) == []
    assert check_figure({"key": "lom/a.webp", "kind": "ai", "credit": "AI", "labels": ["a" * 13]})


def test_banned_sites_never_used():
    for u in ("https://www.pinterest.com/pin/1", "https://reddit.com/r/physics", "https://www.quora.com/x", "https://ncert.nic.in/textbook/pdf/keph104.pdf"):
        assert F.BANNED.search(u)


def test_webp_at_most_80kb_and_1080px():
    from PIL import Image
    im = Image.effect_noise((2400, 1800), 90).convert("RGB")  # worst case: noise does not compress
    buf = io.BytesIO()
    im.save(buf, "PNG")
    w = F.to_webp(buf.getvalue())
    out = Image.open(io.BytesIO(w))
    assert len(w) <= 80 * 1024 and max(out.size) <= 1080 and out.format == "WEBP"


def test_spend_cap_stops_before_the_call():
    r = Run("test-cap-chapter", 0.0)
    # P116 triage (stale): since P113 the preview paid-call guard (WC_CONTENT_LANES_PREVIEW) refuses even earlier - also before any call
    with pytest.raises((CapReached, SystemExit)):
        r.ai("text", "anthropic", "claude-haiku-5-5", "sys", "a prompt that is never sent", est=0.01)
    assert r.image("never drawn") is None  # owner (17 Dec): AI images are off unless every web source failed


def test_figure_route_rejects_bad_keys():
    for k in ("../etc/passwd.webp", "lom/x.png", "LOM/x.webp"):
        assert httpx.get(f"{API}/witcards/fig/{k}").status_code == 404


def test_openapi_reachable():
    assert httpx.get(f"{API}/openapi.json").status_code == 200
