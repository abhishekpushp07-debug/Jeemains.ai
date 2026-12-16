"""Phase 47 JRN-623/624/625/627: photos rule, batch report, live facts, release bundle (scratch DB)."""
import asyncio, json, re, sys, uuid

import httpx
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from features.colleges import release as R  # noqa: E402

API = "http://localhost:8001/api"
P = "/app/memory/product/phase47"
LIST = json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"][75:100]
AU = "au-college-of-engineering-a-visakhapatnam"
SKCET = "sri-krishna-college-of-engineering-and-technology-coimbatore"
IDS = [c["id"] for c in LIST if c["id"] not in (AU, SKCET)]
BATCH = json.load(open(f"{P}/proof/batch_47.json"))
BAD = re.compile(r"Azadirachta|Trees Along|CYI IIT|HCU Campus View|award|notice board|Lengui", re.I)


def _pub(cid):
    r = httpx.get(f"{API}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    d = r.json()
    return d, {s["key"]: s for s in d["stories"] if s["status"] == "published"}


def test_iitd_uoh_photo_titles():
    for cid in ("iit-delhi", "university-of-hyderabad"):
        d, _ = _pub(cid)
        assert not BAD.search(json.dumps(d)), (cid, BAD.search(json.dumps(d)).group(0))


def test_batch_report_rows():
    rows = {k: v for k, v in BATCH.items() if not k.startswith("_")}
    assert len(LIST) == 25 and len(rows) == 23 and set(rows) == set(IDS), set(IDS) ^ set(rows)
    for k, v in rows.items():
        # Phase 50 (by design): since Phase 48 the photo vision check is the one allowed AI use (<= $0.05 a college)
        assert v["ai_usd"] <= 0.05, k
        assert v["without_source"] == 0, k
        assert v["sections_with_facts"] >= 6, (k, v["sections_with_facts"])
        assert v.get("website_on_every_section") and v["sections_with_chip"] == v["sections_live"], k
        d, _ = _pub(k)
        host = re.sub(r"^https?://(www\.)?", "", v["official_website"]).split("/")[0]
        assert host in json.dumps(d), (k, host)
    held = json.load(open("/app/backend/data/colleges/held_official.json"))["colleges"]
    assert held[SKCET]["reason"]
    rep = open(f"{P}/report.md").read()
    assert "AU College of Engineering" in rep and "timed out" in rep


def test_held_not_live():
    for cid in (AU, SKCET):
        r = httpx.get(f"{API}/colleges/{cid}", timeout=30)
        if r.status_code == 200:
            assert not [s for s in r.json().get("stories", []) if s["status"] == "published"], cid


def test_rgipt_type_and_sections():
    d, pub = _pub("rajiv-gandhi-institute-of-petroleum-technology-amethi")
    assert "Institute of National Importance" in json.dumps(d) or "Inst. of Natl Importance" in json.dumps(d)
    assert len(pub) >= 6
    for cid in ("vel-tech-rangarajan-dr-sagunthala-r-and-d-institute-of-scien", "nit-hamirpur", "coep-technological-university-pune"):
        _, pub = _pub(cid)
        assert len(pub) >= 6, (cid, list(pub))
        assert any(y in json.dumps(pub["rankings"]["data"]) for y in ("2025", "2024", "2023")), cid


def test_release_bundle_double_load():
    c = R.check()
    assert c["ok"], c["why"]
    man = c["manifest"]
    assert man["release"].startswith("r-")  # Phase 50 (by design): the release id moves with every later release; Phase 47 shipped r-ac9b8cc042af5d50
    assert man["counts"]["keys_in_test_folders"] == 0
    ids = {d["id"] for d in R._read_docs(R.DIR / "colleges.jsonl.gz")}
    assert set(IDS) <= ids, set(IDS) - ids
    assert not any(i.startswith("test-") or i.startswith("tscheck") for i in ids)

    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p47_scratch_{uuid.uuid4().hex[:8]}"]
        return await R.apply(db, pictures=True), await R.apply(db, pictures=True)
    first, second = asyncio.new_event_loop().run_until_complete(go())
    assert first["status"] == "applied"
    assert not first.get("missing_picture_keys"), first.get("missing_picture_keys")
    assert second["status"] == "already applied" and second["changed"] == 0
