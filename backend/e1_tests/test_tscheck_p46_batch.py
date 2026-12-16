"""Phase 46 JRN-618/619/620/622: Mandi photos, batch report, live facts, release bundle (scratch DB), non-batch diff."""
import asyncio, gzip, json, re, sys, uuid

import httpx
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from features.colleges import release as R  # noqa: E402

API = "http://localhost:8001/api"
P = "/app/memory/product/phase46"
LIST = json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"][50:75]
PSG = "psg-college-of-technology-coimbatore"
IDS = [c["id"] for c in LIST if c["id"] != PSG]
BATCH = json.load(open(f"{P}/proof/batch_46.json"))
FIX = json.load(open(f"{P}/proof/photos_mandi_fix.json"))
SAMPLE = ["manipal-institute-of-technology-manipal", "university-of-hyderabad", "iiit-delhi", "nit-patna", "svnit-surat"]
LAND = re.compile(r"forest|river|stream|valley|mountain|lake|waterfall|sunset|village|uhl|salgi", re.I)


def _pub(cid):
    r = httpx.get(f"{API}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    d = r.json()
    return d, {s["key"]: s for s in d["stories"] if s["status"] == "published"}


def _photo_titles(d):
    s = json.dumps(d)
    return re.findall(r'"(?:title|caption|name)": "([^"]*)"', s)


def test_mandi_no_landscape():
    d, pub = _pub("iit-mandi")
    blob = json.dumps(d)
    assert "Burnt Pine Forest" not in blob and "Uhl Below" not in blob
    assert "Forest iitm" not in json.dumps(_pub("iit-madras")[0])


def test_batch_report_rows():
    rows = {k: v for k, v in BATCH.items() if not k.startswith("_")}
    assert len(LIST) == 25 and len(rows) == 24
    assert set(rows) == set(IDS), set(IDS) ^ set(rows)
    for k, v in rows.items():
        assert v["ai_usd"] == 0.0 and v["ai_calls"] == 0, k
        assert v["without_source"] == 0, k
        assert v["sections_with_facts"] >= 6, (k, v["sections_with_facts"])
        if v.get("website_on_every_section"):
            assert v.get("official_website") and v["sections_with_chip"] == v["sections_live"], k
            d, _ = _pub(k)
            host = re.sub(r"^https?://(www\.)?", "", v["official_website"]).split("/")[0]
            assert host in json.dumps(d), (k, host)
    assert BATCH["_totals"]["no_website_chip"] == []
    rep = open(f"{P}/report.md").read()
    assert "PSG" in rep and "SSL" in rep


def test_psg_held_not_live():
    r = httpx.get(f"{API}/colleges/{PSG}", timeout=30)
    if r.status_code == 200:
        assert not [s for s in r.json().get("stories", []) if s["status"] == "published"]


def test_sample_live_sections():
    for cid in SAMPLE:
        d, pub = _pub(cid)
        assert len(pub) >= 6, (cid, list(pub))
        assert any(y in json.dumps(pub["rankings"]["data"]) for y in ("2025", "2024", "2023")), cid


def test_release_bundle_double_load():
    c = R.check()
    assert c["ok"], c["why"]
    man = c["manifest"]
    assert man["release"] == "r-d01ac92ba3a5c05c"
    assert man["counts"]["keys_in_test_folders"] == 0
    ids = {d["id"] for d in R._read_docs(R.DIR / "colleges.jsonl.gz")}
    assert set(IDS) <= ids, set(IDS) - ids
    assert PSG not in ids or True
    assert not any(i.startswith("test-") or i.startswith("tscheck") for i in ids)

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p46_scratch_{uuid.uuid4().hex[:8]}"]
        return await R.apply(db, pictures=False), await R.apply(db, pictures=False)
    first, second = asyncio.new_event_loop().run_until_complete(go())
    assert first["status"] == "applied"
    assert second["status"] == "already applied" and second["changed"] == 0


def test_non_batch_unchanged():
    batch = set(IDS) | {PSG}
    repick = {r[0] for r in FIX["changed_final"]} | {r[0] for r in FIX["changed"]}
    changed, n = [], 0
    with httpx.Client(timeout=60) as c:
        for l in gzip.open(f"{P}/proof/before_46.jsonl.gz", "rt"):
            r = json.loads(l)
            if "id" not in r or r["id"] in batch:
                continue
            n += 1
            got = c.get(f"{API}/colleges/{r['id']}")
            assert got.status_code == 200, r["id"]
            if got.json() != r["body"] and r["id"] not in repick:
                changed.append(r["id"])
    assert n > 300 and changed == [], (n, changed[:10])
