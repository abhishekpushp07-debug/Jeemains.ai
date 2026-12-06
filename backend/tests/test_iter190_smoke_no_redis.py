# T1 iteration 190: backend smoke (no REDIS_URL) for the public lists behind the shared-cache names rf/matched/shift/...
import os
import pytest
import requests


def _env(k):
    for line in open("/app/frontend/.env"):
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').rstrip("/")


BASE = (os.environ.get("EXPO_PUBLIC_BACKEND_URL") or _env("EXPO_PUBLIC_BACKEND_URL")).rstrip("/")
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36"}


@pytest.fixture(scope="module")
def s():
    x = requests.Session()
    x.headers.update(UA)
    return x


@pytest.mark.parametrize("path", ["/api/app/switches", "/api/app/classes", "/api/rf/catalog?exam=JEE",
                                  "/api/matched", "/api/shift/home", "/api/rank/meta"])
def test_public_get_200_json(s, path):
    r = s.get(BASE + path, timeout=30)
    assert r.status_code == 200, f"{path}: {r.status_code} {r.text[:200]}"
    body = r.json()
    assert body not in (None, {}, []), f"{path}: empty body"
    assert "_id" not in r.text, f"{path}: mongo _id leaked"


def test_rf_catalog_repeat_is_same(s):
    a = s.get(BASE + "/api/rf/catalog?exam=JEE", timeout=30).json()
    b = s.get(BASE + "/api/rf/catalog?exam=JEE", timeout=30).json()
    assert a == b


def test_matched_repeat_is_same(s):
    a = s.get(BASE + "/api/matched", timeout=30).json()
    b = s.get(BASE + "/api/matched", timeout=30).json()
    assert a == b


def test_high_chance_and_choice_banks(s):
    for p in ("/api/high-chance/bank", "/api/choice/bank"):
        r = s.get(BASE + p, timeout=30)
        assert r.status_code in (200, 401, 403), f"{p}: {r.status_code} {r.text[:200]}"
        print(p, r.status_code, r.text[:120])


def test_shared_cache_off_without_redis_url(monkeypatch):
    # 6 Dec 2026: the owner turned the shared copy on for the preview (REDIS_URL, test side), so it is no longer
    # absent here. What must hold: without the address the shared copy is off (and no .env line ever carries it).
    import sys
    sys.path.insert(0, "/app/backend")
    import shared_cache
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.setattr(shared_cache, "_client", None)
    monkeypatch.setattr(shared_cache, "_made", False)
    assert shared_cache._redis() is None
    assert "REDIS_URL" not in open("/app/backend/.env").read()
