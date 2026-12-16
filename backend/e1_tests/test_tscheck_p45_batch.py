"""Phase 45 JRN-613/614/616/617: batch report, live facts, release bundle (scratch DB), non-batch diff."""
import asyncio, gzip, json, sys, uuid

import httpx
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from features.colleges import release as R  # noqa: E402

API = "http://localhost:8001/api"
LIST = json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"][25:50]
SSN = "sri-sivasubramaniya-nadar-college-of-engineering-kalavakkam"
IDS = [c["id"] for c in LIST if c["id"] != SSN]
PUB = {c["id"]: c.get("public_id") or c["id"] for c in LIST}
BATCH = json.load(open("/app/memory/product/phase45/proof/batch_45.json"))
SAMPLE = ["amity-university-gautam-budh-nagar", "chandigarh-university-mohali", "dtu-delhi", "vnit-nagpur", "iit-mandi"]


def _pub(cid):
    r = httpx.get(f"{API}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    d = r.json()
    return d, {s["key"]: s for s in d["stories"] if s["status"] == "published"}


def test_batch_report_rows():
    rows = {k: v for k, v in BATCH.items() if not k.startswith("_")}
    assert len(LIST) == 25
    assert set(rows) == set(IDS), set(IDS) ^ set(rows)
    for k, v in rows.items():
        assert v["ai_usd"] == 0.0 and v["ai_calls"] == 0, k
        assert v["without_source"] == 0, k
        assert v["sections_with_facts"] >= 6, (k, v["sections_with_facts"])
        if v.get("website_on_every_section"):
            assert v.get("official_website") and v["sections_with_chip"] == v["sections_live"], k
    assert BATCH["_totals"]["no_website_chip"] == []


def test_ssn_held_not_live():
    r = httpx.get(f"{API}/colleges/{SSN}", timeout=30)
    if r.status_code == 200:
        assert not [s for s in r.json().get("stories", []) if s["status"] == "published"]
    assert "no longer accepting applications" in open("/app/memory/product/phase45/report.md").read()


def test_sample_live_sections():
    for cid in SAMPLE:
        d, pub = _pub(PUB[cid])
        assert len(pub) >= 6, (cid, list(pub))
        assert any(y in json.dumps(pub["rankings"]["data"]) for y in ("2025", "2024", "2023")), cid
    d, _ = _pub("amity-university-gautam-budh-nagar")
    assert "auup.amity.edu" in json.dumps(d)


def test_release_bundle_double_load():
    c = R.check()
    assert c["ok"], c["why"]
    man = c["manifest"]
    assert man["release"] == "r-9b78867b38f579ce"
    assert man["counts"]["keys_in_test_folders"] == 0
    ids = {d["id"] for d in R._read_docs(R.DIR / "colleges.jsonl.gz")}
    assert {PUB[i] for i in IDS} <= ids, {PUB[i] for i in IDS} - ids
    assert not any(i.startswith("test-") or i.startswith("tscheck") for i in ids)

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p45_scratch_{uuid.uuid4().hex[:8]}"]
        return await R.apply(db, pictures=False), await R.apply(db, pictures=False)
    first, second = asyncio.new_event_loop().run_until_complete(go())
    assert first["status"] == "applied"
    assert second["status"] == "already applied" and second["changed"] == 0


def test_non_batch_unchanged():
    batch = set(IDS) | set(PUB.values()) | {SSN}
    rerun = {"nit-trichy", "iit-bhu-varanasi", "bits-pilani", "nit-surathkal", "siksha-o-anusandhan-bhubaneswar"}
    changed, n = [], 0
    with httpx.Client(timeout=60) as c:
        for l in gzip.open("/app/memory/product/phase45/proof/before_45.jsonl.gz", "rt"):
            r = json.loads(l)
            if "id" not in r or r["id"] in batch:
                continue
            n += 1
            got = c.get(f"{API}/colleges/{r['id']}")
            assert got.status_code == 200, r["id"]
            if got.json() != r["body"] and r["id"] not in rerun:
                changed.append(r["id"])
    assert n > 300 and changed == [], (n, changed[:10])
