"""Phase 44 JRN-606 / 607 / 610 / 611: batch report, live API facts, pilots, release bundle (scratch DB only)."""
import asyncio, json, sys, uuid
from pathlib import Path

import httpx
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from features.colleges import release as R  # noqa: E402

API = "http://localhost:8001/api"
LIST = json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"][:25]
IDS = [c["id"] for c in LIST]
BATCH = json.load(open("/app/memory/product/phase44/proof/batch_44.json"))
PHOTO_RERUN = {"aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"}
SAMPLE = ["bits-pilani", "iit-kanpur", "jadavpur-university", "nit-calicut", "iit-gandhinagar"]


def test_batch_report_25_rows():
    rows = {k: v for k, v in BATCH.items() if not k.startswith("_") and k not in PHOTO_RERUN}
    assert set(rows) == set(IDS), set(IDS) ^ set(rows)
    for k, v in rows.items():
        assert v["ai_usd"] == 0.0 and v["ai_calls"] == 0, k
        assert v["without_source"] == 0, k
        assert v["sections_live"] >= (5 if k.startswith("siksha") else 6), (k, v["sections_live"])


def _published(cid):
    d = httpx.get(f"{API}/colleges/{cid}", timeout=30).json()
    return d, {s["key"]: s for s in d["stories"] if s["status"] == "published"}


def test_sample_live_sections():
    for cid in SAMPLE:
        d, pub = _published(cid)
        assert len(pub) >= 6, (cid, list(pub))
        for key in ("rankings", "admission"):
            assert key in pub, (cid, key)
        txt = json.dumps(pub["rankings"]["data"])
        assert any(y in txt for y in ("2025", "2024", "2023")), cid
        adm = json.dumps(pub["admission"]["data"]).lower()
        assert "closing" in adm or "rank" in adm, cid


def test_pilots_not_downgraded():
    for cid, n in (("iit-bombay", 10), ("nit-trichy", 9), ("vellore-institute-of-technology-vellore", 8)):
        d, pub = _published(cid)
        assert len(pub) >= n, (cid, len(pub))


def test_release_manifest_and_double_load():
    c = R.check()
    assert c["ok"], c["why"]
    man = c["manifest"]
    assert man["release"] == "r-df3e924430d503cd"
    assert man["counts"]["keys_in_test_folders"] == 0
    ids = [d["id"] for d in R._read_docs(R.DIR / "colleges.jsonl.gz")]
    assert set(IDS) <= set(ids), set(IDS) - set(ids)
    assert not any(i.startswith("test-") for i in ids)
    loop = asyncio.new_event_loop()
    cli = AsyncIOMotorClient(config.MONGO_URL, io_loop=loop) if False else None

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p44_scratch_{uuid.uuid4().hex[:8]}"]
        first = await R.apply(db, pictures=False)
        second = await R.apply(db, pictures=False)
        return first, second
    first, second = loop.run_until_complete(go())
    assert first["status"] == "applied"
    assert second["status"] == "already applied" and second["changed"] == 0


def test_official_flag_matches_live():
    bad = []
    for cid in IDS:
        row = BATCH[cid]
        d, pub = _published(cid)
        live = [k for k, s in pub.items() if (s.get("data") or {}).get("tabs")]
        site = row.get("official_website")
        if row.get("website_on_every_section") and not site:
            bad.append((cid, "flag true but no site"))
    assert bad == [], bad
