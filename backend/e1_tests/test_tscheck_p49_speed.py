"""Phase 49 JRN-644/649/650/651: cover + first section, lean image sizes, no content change, Fast mode endpoint."""
import json, re, sys

import httpx

sys.path.insert(0, "/app/backend")
API = "http://localhost:8001/api"
FIVE = ["aiims-delhi-new-delhi", "iit-delhi", "iit-bombay", "nit-trichy", "jipmer-puducherry"]
BUDGET = {"thumb": 8 * 1024, "mid": 40 * 1024, "full": 90 * 1024}
PHASE49_START = "2026-12-15T11:00"


def p95(xs):
    xs = sorted(xs)
    return xs[max(0, int(len(xs) * 0.95) - 1)] if xs else 0


def test_cover_first_section_whole_and_matches_full():
    for cid in FIVE:
        c = httpx.get(f"{API}/colleges/{cid}", params={"cover": 1}, timeout=30).json()
        full = httpx.get(f"{API}/colleges/{cid}", timeout=30).json()
        pub = [s for s in c["stories"] if s["status"] == "published"]
        assert pub and not pub[0].get("lazy"), (cid, pub[0].keys())
        fs = {s["key"]: s for s in full["stories"]}[pub[0]["key"]]
        assert pub[0]["data"] == fs["data"], cid
        assert all(s.get("lazy") for s in pub[1:]), cid


def test_image_variants_within_budget():
    sizes = {k: [] for k in BUDGET}
    with httpx.Client(timeout=30) as cx:
        for cid in FIVE:
            s = cx.get(f"{API}/colleges/{cid}").text
            for u in set(re.findall(r"/api/colleges/img/[^\"']+?-(?:thumb|mid|full)\.webp", s)):
                kind = re.search(r"-(thumb|mid|full)\.webp$", u).group(1)
                r = cx.get("http://localhost:8001" + u)
                assert r.status_code == 200, u
                sizes[kind].append(len(r.content))
    res = {k: (len(v), p95(v)) for k, v in sizes.items()}
    print(res)
    for k, (n, p) in res.items():
        assert n > 0 and p <= BUDGET[k], (k, n, p)


def test_no_college_content_edited_during_phase49():
    idx = httpx.get(f"{API}/colleges/index", timeout=30).json()
    ids = [c["id"] for c in idx.get("colleges", []) if not c["id"].startswith(("test-", "tscheck"))]
    assert len(ids) >= 100
    latest = ""
    with httpx.Client(timeout=30) as cx:
        for cid in ids:
            d = cx.get(f"{API}/colleges/{cid}").json()
            for s in d.get("stories", []):
                latest = max(latest, s.get("updated") or "")
    print("latest section update", latest)
    assert latest < PHASE49_START, latest


def test_fast_manifest_and_bundle():
    r = httpx.get(f"{API}/fast", headers={"expo-platform": "android", "accept": "application/expo+json"}, timeout=30)
    assert r.status_code == 200
    m = json.loads(r.text) if r.text.startswith("{") else json.loads(re.search(r"\{.*\}", r.text, re.S).group(0))
    url = m["launchAsset"]["url"]
    assert "dev=false" in url and "minify=true" in url and "dev=true" not in url, url
    path = url.split(".com", 1)[1]
    b = httpx.get("http://localhost:3001" + path, timeout=240)
    assert b.status_code == 200 and len(b.content) > 1_000_000, (b.status_code, len(b.content))


def test_release_double_load_scratch_zero_changes():
    import asyncio, uuid
    from motor.motor_asyncio import AsyncIOMotorClient
    from core import config
    from features.colleges import release as R
    c = R.check()
    assert c["ok"], c["why"]

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p49_scratch_{uuid.uuid4().hex[:8]}"]
        return await R.apply(db, pictures=True), await R.apply(db, pictures=True)
    first, second = asyncio.new_event_loop().run_until_complete(go())
    assert first["status"] == "applied"
    assert second["status"] == "already applied" and second["changed"] == 0, second
