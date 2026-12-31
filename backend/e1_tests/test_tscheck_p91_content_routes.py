import gzip, json, time, httpx
from p91_helpers import B, CH_P, CH_C

def test_catalog():
    cat = httpx.get(f"{B}/catalog").json()
    ex = {e["exam"]: {s["subject"]: s for s in e["subjects"]} for e in cat["exams"]}
    # P91 pilot counts were 29 / 47 / 0; later JEE content releases grew every subject (the release record is the source of truth)
    assert ex["JEE"]["Physics"]["set_count"] >= 29 and ex["JEE"]["Chemistry"]["set_count"] >= 47 and ex["JEE"]["Mathematics"]["set_count"] >= 0
    assert {"Physics", "Chemistry", "Botany", "Zoology"} <= set(ex["NEET"]) and all("set_count" in s for s in ex["NEET"].values())
    ceil = {c["chapter_id"]: c["content_ceiling"] for s in ex["JEE"].values() for c in s["chapters"]}
    assert ceil[CH_P] >= 70 and ceil[CH_C] >= 90  # the ceiling grows with the pool (P91 pilot: 70 / 90)

def test_sets_filter_cursor_etag():
    ids, cur = [], None
    while True:
        d = httpx.get(f"{B}/sets", params={"chapter": CH_C, "level_min": 20, "level_max": 70, "limit": 5, **({"cursor": cur} if cur else {})}).json()
        assert all(20 <= x["level"] <= 70 for x in d["items"]); ids += [x["set_id"] for x in d["items"]]
        if not (cur := d["next_cursor"]): break
    assert ids and len(ids) == len(set(ids))
    r = httpx.get(f"{B}/sets", params={"chapter": CH_C}); assert r.headers.get("etag")
    r2 = httpx.get(f"{B}/sets", params={"chapter": CH_C}, headers={"If-None-Match": r.headers["etag"]})
    assert r2.status_code == 304 and r2.content == b""

def test_packs_and_unknown():
    r = httpx.get(f"{B}/packs/{CH_C}")
    assert r.status_code == 200 and r.headers["content-type"] == "application/gzip" and r.headers.get("etag")
    assert json.loads(gzip.decompress(r.content))["version"] == r.headers["x-match-pack-version"]
    nf = httpx.get(f"{B}/packs/jee-phy-11-tscheck-nope"); assert nf.status_code == 404 and nf.json()["error"]["code"] == "unknown_chapter"

def test_p95_latency():
    for path, p in (("/catalog", {}), ("/sets", {"chapter": CH_P})):
        ts = []
        with httpx.Client() as c:
            for _ in range(30):
                t = time.perf_counter(); assert c.get(B + path, params=p).status_code == 200; ts.append((time.perf_counter() - t) * 1000)
        ts.sort(); p95 = ts[int(0.95 * 30) - 1]; print(path, "p95 ms", round(p95, 1))
        assert p95 <= 400, (path, p95)
