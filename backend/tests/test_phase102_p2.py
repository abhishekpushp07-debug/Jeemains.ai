# Phase 102 part 2: art fallback redirect, formula Mongo tier + 503, threaded gzip, rank need table, syllabus cache,
# RF bank parts built off the loop (byte-identical), stories rings counted in Mongo (same reply).
import asyncio
import gzip
import os
import sys

import pytest
import requests
from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from fastapi.testclient import TestClient

sys.path.insert(0, "/app/backend")
LOCAL = "http://localhost:8001"


def test_art_cold_build_redirects_to_the_original(monkeypatch):
    from features.art import router as art

    async def slow(host, w, file):
        await asyncio.sleep(1.0)
        return b"never"

    monkeypatch.setattr(art, "_get", slow)
    monkeypatch.setattr(art, "FAST_S", 0.05)
    app = FastAPI()
    app.include_router(art.router, prefix="/api")
    c = TestClient(app)
    r = c.get("/api/art/v1/ca/384/abcdefgh_test_file.webp", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == art.HOSTS["ca"] + "abcdefgh_test_file.webp"
    assert r.headers["cache-control"] == "no-store"


def test_art_failure_redirects_and_404_stays_404(monkeypatch):
    from fastapi import HTTPException
    from features.art import router as art

    async def broken(host, w, file):
        raise RuntimeError("mongo down")

    async def missing(host, w, file):
        raise HTTPException(404, "art not found")

    app = FastAPI()
    app.include_router(art.router, prefix="/api")
    c = TestClient(app)
    monkeypatch.setattr(art, "_get", broken)
    assert c.get("/api/art/v1/ca/384/abcdefgh_test_two.webp", follow_redirects=False).status_code == 307
    monkeypatch.setattr(art, "_get", missing)
    assert c.get("/api/art/v1/ca/384/abcdefgh_test_three.webp", follow_redirects=False).status_code == 404


def test_art_cached_copy_keeps_the_immutable_header():
    r = requests.get(LOCAL + "/api/art/v1/ca/1024/b74c7f3c5f700157_IMG-20261223-WA0312.webp", timeout=60)
    assert r.status_code == 200 and r.headers["cache-control"] == "public, max-age=31536000, immutable"


def test_threaded_gzip_same_bytes_and_skips_images():
    from core.gzip_mw import ThreadedGZipMiddleware
    app = FastAPI()
    app.add_middleware(ThreadedGZipMiddleware, minimum_size=1024, compresslevel=5)
    big = {"x": "a" * 50000}
    small_text = {"x": "b" * 2000}

    @app.get("/big")
    async def b():
        return JSONResponse(big)

    @app.get("/mid")
    async def m():
        return JSONResponse(small_text)

    @app.get("/tiny")
    async def t():
        return {"ok": 1}

    @app.get("/img")
    async def i():
        return Response(b"\x00" * 5000, media_type="image/webp")

    @app.get("/pre")
    async def p():
        return Response(gzip.compress(b"z" * 5000), media_type="application/json", headers={"Content-Encoding": "gzip"})

    c = TestClient(app)
    for path, obj in (("/big", big), ("/mid", small_text)):
        r = c.get(path, headers={"Accept-Encoding": "gzip"})
        assert r.headers["content-encoding"] == "gzip" and r.json() == obj and "Accept-Encoding" in r.headers["vary"]
    assert "content-encoding" not in c.get("/tiny", headers={"Accept-Encoding": "gzip"}).headers
    assert "content-encoding" not in c.get("/img", headers={"Accept-Encoding": "gzip"}).headers
    assert "content-encoding" not in c.get("/big", headers={"Accept-Encoding": "identity"}).headers
    r = c.get("/pre", headers={"Accept-Encoding": "gzip"})
    assert r.content == b"z" * 5000  # decoded once by the client: not gzipped twice


def test_rank_need_table_matches_the_old_scan():
    from features.rank import x_seats as X
    x = X.Wb()
    S = type("S", (), {"kind": "W"})()
    old = lambda close: next((m for m in range(0, x.max_marks + 1) if x.mid_rank(m) <= close), x.max_marks)
    for close in (1, 3, 10, 99, 500, 2500, 9000, 30000, 80000, 10 ** 7):
        assert x.need(None, S, close) == old(close)


def test_syllabus_chapters_cache_is_identical_and_fresh_copies():
    from features.match import store
    a = store._syllabus_chapters()
    b = store.syllabus_chapters()
    assert a == b
    b[next(iter(b))]["title"] = "mutated"
    assert store.syllabus_chapters() == a


def test_rf_bank_parts_and_pool_byte_identical():
    import hashlib
    import json

    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    from core.db import get_db
    from features.rapid import router as R

    async def run():
        out = {}
        for exam in ("JEE", "NEET"):
            chs = R.chapters_for(exam)
            by = {}
            async for c in get_db()["content_cards"].find({"wc.served": True, "wc.links": {"$in": list(chs)}}, {"_id": 0}).batch_size(4000):
                link = next(x for x in c["wc"]["links"] if x in chs)
                card = R.public_card(c, link, chs)
                if c.get("verified") == 1:
                    card["v"] = 1  # P114 (REQ-11405): the bank marks verified cards
                    if c["wc"].get("exam") == "NEET" and exam == "NEET":
                        card["o"] = 1  # P124: ... and NEET-own ones in the NEET bank
                by.setdefault(card["subject"], []).append(card)
            old = {}
            for subject, cards in by.items():
                cards.sort(key=lambda x: x["id"])
                old[subject] = hashlib.sha256(json.dumps({"subject": subject, "cards": cards}, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()[:24]
            R._parts.pop(exam, None)
            out[exam] = (old, {k: v["hash"] for k, v in (await R.parts(exam)).items()})
        return out

    for exam, (old, new) in asyncio.run(run()).items():
        assert old == new, exam


def test_stories_rings_counts():
    r = requests.get(LOCAL + "/api/stories/rings?exam=JEE", timeout=30)
    assert r.status_code == 200
    rings = r.json()["rings"]
    assert rings and all(set(x) == {"id", "exam", "subject", "class", "count", "version"} for x in rings)
    assert [x["id"] for x in rings] == sorted(x["id"] for x in rings)
    one = requests.get(LOCAL + f"/api/stories/ring/{rings[0]['id']}", timeout=30).json()
    assert len(one["slides"]) == rings[0]["count"]


def test_formula_served_and_kept_in_mongo():
    rid = requests.get(LOCAL + "/api/stories/rings?exam=JEE", timeout=30).json()["rings"][0]["id"]
    slides = requests.get(LOCAL + f"/api/stories/ring/{rid}", timeout=30).json()["slides"]
    url = next(s["svg"]["light"]["url"] for s in slides if s.get("svg"))
    r = requests.get(LOCAL + url, timeout=30)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    name = url.rsplit("/", 1)[1]
    from features.stories import router as sr
    if name not in sr._svg_cache:  # served from the process cache of an earlier run: Mongo tier written on first fetch only
        assert db.story_svg_cache.find_one({"_id": name}) is not None


def test_formula_storage_failure_is_a_quick_503(monkeypatch):
    from features.stories import router as sr
    from features.stories import svg

    def boom(name):
        raise TimeoutError("storage slow")

    async def ring_has(*a, **k):
        return {"_id": 1}

    class FakeColl:  # story_svg_cache
        async def find_one(self, *a, **k):
            return None

    class FakeDb:
        story_svg_cache = FakeColl()

        class story_rings:
            find_one = staticmethod(ring_has)

    monkeypatch.setattr(svg, "get", boom)
    monkeypatch.setattr(sr, "get_db", lambda: FakeDb())
    sr._svg_cache.pop("0123456789abcdef01234567.svg", None)
    app = FastAPI()
    app.include_router(sr.router, prefix="/api")
    r = TestClient(app).get("/api/stories/svg/0123456789abcdef01234567.svg")
    assert r.status_code == 503 and r.headers["retry-after"] == "2" and r.headers["cache-control"] == "no-store"
