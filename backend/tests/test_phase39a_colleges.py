# Phase 39a: college.v2 (engineering + medical), its checker and importer (REQ-918..940, Q-382..385).
# Importer / checker tests run in a scratch database with the Commons API, downloads and object storage faked at the
# pictures pipeline's edges (pictures._api / _download / storage.put), so the real licence check and WebP making run.
import asyncio
import copy
import gzip
import hashlib
import io
import json
import os
import time
import zipfile
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from PIL import Image

from core.config import MONGO_URL
from features.colleges import base as cb
from features.colleges import importer as im
from features.colleges import pictures as pp
from features.colleges import storage
from features.colleges import story_pictures as sp
from features.colleges import v2
from features.colleges.router import build_index, college_doc
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

load_dotenv('/app/frontend/.env')
API = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
HERE = Path(__file__).parent / "fixtures" / "colleges"
V2 = HERE / "v2"
SCRATCH = "witcards_p39a_scratch" + os.environ.get("PYTEST_XDIST_WORKER", "")  # P116: one scratch DB per xdist worker
CALLS = {"download": 0}


@pytest.fixture(autouse=True)
def fake_edges(monkeypatch):
    """Commons answers from the file name: '_NC_' files are CC BY-NC (not free), the rest CC BY-SA 4.0."""
    def api(**params):
        title = params["titles"]
        lic = "CC BY-NC-SA 4.0" if " NC " in title.replace("_", " ") else "CC BY-SA 4.0"
        meta = {"LicenseShortName": {"value": lic}, "License": {"value": lic.lower().replace(" ", "-")},
                "LicenseUrl": {"value": "https://creativecommons.org/licenses/by-sa/4.0"}, "Artist": {"value": "<a href='x'>Fixture Photographer</a>"}}
        return {"query": {"pages": [{"title": title, "imageinfo": [{"mime": "image/jpeg", "url": "https://upload.wikimedia.org/x/" + title, "thumburl": "https://upload.wikimedia.org/t/" + title,
                                                                    "descriptionurl": "https://commons.wikimedia.org/wiki/" + title, "extmetadata": meta}]}]}}

    def download(url):
        CALLS["download"] += 1
        h = hashlib.sha256(url.encode()).digest()
        buf = io.BytesIO()
        Image.new("RGB", (1300, 900), tuple(h[:3])).save(buf, "JPEG")
        return buf.getvalue()
    monkeypatch.setattr(pp, "_api", api)
    monkeypatch.setattr(pp, "_download", download)
    monkeypatch.setattr(storage, "put", lambda path, data, content_type="image/webp": path)


def run(fn):
    async def go():
        cl = AsyncIOMotorClient(MONGO_URL)
        db = cl[SCRATCH]
        for c in ("colleges", "college_sections", "college_imports", "college_stories", "college_story_images", "college_images", "college_drawings"):
            await db.drop_collection(c)
        await db["colleges"].insert_many([dict(r) for r in cb.load()])
        await im.ensure_indexes(db)
        try:
            return await fn(db)
        finally:
            cl.close()
    return asyncio.run(go())


def live_text(docs) -> str:
    return json.dumps(docs, ensure_ascii=False, default=str)


# ---------- REQ-918..932, 936, 939: both streams in one file ----------
@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_good_file_both_streams_publish_twelve_stories():
    async def go(db):
        rep = await im.import_text(db, (V2 / "good_two.md").read_text(), "good_two.md")
        nitt, aiims = rep["colleges"]
        assert (nitt["action"], nitt["college_id"]) == ("matched", "nit-trichy") and nitt["stream"] == "engineering"
        assert aiims["action"] == "created" and aiims["errors"] == []
        assert all(s["status"] == "published" for s in nitt["stories"].values()), nitt["stories"]
        assert nitt["stories"]["hostel_life"]["flags"] == ["needs pictures"] and nitt["stories"]["campus"]["pictures"]["kept"] == 4
        assert "aiims: " not in " ".join(aiims["flags"]) and "rankings: fewer than 3 rankings" in aiims["flags"]
        assert aiims["stories"]["hostel_life"]["note"].startswith("Hostel nahi")
        doc = await college_doc(db, "nit-trichy")
        assert [s["key"] for s in doc["stories"]] == v2.ORDER["engineering"] and doc["format"] == "college.v2"
        st = {s["key"]: s for s in doc["stories"]}
        assert st["fees"]["data"]["tuition_per_year_inr"] == 125000 and st["fees"]["data"]["one_time_inr"] == "Not available"
        assert st["placements"]["data"]["median_lpa"] == 14.5 and st["placements"]["data"]["news"][0]["date"] == "2025-06"
        assert st["rankings"]["data"]["items"][2] == {"type": "QS World", "rank": "Not ranked", "year": None, "source": "https://www.topuniversities.com/world-university-rankings"}
        assert st["admission"]["cutoffs_from"] == "rank_data" and doc["sections"]["cutoffs"]["from"] == "rank_data"  # Rank data still wins
        assert len(st["campus"]["pictures"]) == 4 and st["campus"]["needs_pictures"] is False
        p = st["campus"]["pictures"][0]
        assert p["credit"]["license"] == "CC BY-SA 4.0" and p["credit"]["author"] == "Fixture Photographer" and "preview" not in p and p["colour"].startswith("#")
        assert st["hostel_life"]["needs_pictures"] is True and len(st["hostel_life"]["pictures"]) == 2  # no fill pictures in scratch: 2 own
        assert st["updates"]["data"]["items"][1]["link"] == "https://www.nitt.edu/home/admissions/"  # the college's own domain counts as official
        med = await college_doc(db, aiims["college_id"])
        assert med["stream"] == "medical" and [s["key"] for s in med["stories"]] == v2.ORDER["medical"]
        ms = {s["key"]: s for s in med["stories"]}
        assert ms["hostel_life"]["status"] == "skipped" and ms["clinical"]["data"]["beds"] == 2478
        f = ms["fees"]["data"]
        assert f["by_quota"] == {"govt": 1628, "management": "Not available", "nri": "Not available"} and f["bond"] == "No bond" and f["stipend_per_month_inr"] == 26300
        assert ms["admission"]["data"]["rows"][0]["quota"] == "AIQ 15%" and ms["admission"]["data"]["rows"][0]["round"] == "Round 1"
        assert ms["opportunities"]["status"] == "coming soon" and ms["courses"]["data"]["programs"][0]["seats"] == {"total": 132, "aiq": 132}
        eng = {c["id"]: c for c in await build_index(db)}
        medi = {c["id"]: c for c in await build_index(db, "medical")}
        assert len(eng) == 379 and aiims["college_id"] not in eng and list(medi) == [aiims["college_id"]]
        assert eng["nit-trichy"]["nirf"] == 9 and eng["nit-trichy"]["has_content"] and medi[aiims["college_id"]]["nirf"] == 1
        assert "live ho gayi" in im.words(rep)
    run(go)


# ---------- Q-382: planted bad data, 0 published ----------
def test_planted_bad_data_is_never_published():
    async def go(db):
        rep = await im.import_text(db, (V2 / "bad_planted.md").read_text(), "bad_planted.md")
        iitm, jip, fake = rep["colleges"]
        assert fake["action"] == "skipped" and not await db["colleges"].find_one({"name": "Fake Medical College"})
        held = {k: s["reason"] for k, s in iitm["stories"].items() if s["status"] == "coming soon"}
        assert set(held) == {"about", "courses", "fees", "placements", "opportunities"}, held
        assert "source link nahi" in held["fees"] and "18-22" in held["placements"] and "AI ka likha" in held["about"] and "do baar" in held["courses"]
        drop = iitm["stories"]["campus"]["pictures"]["dropped"]
        assert {d["source"].rsplit("/", 1)[-1] for d in drop} == {"File:Fixture_NC_photo.jpg", "iitm-gate.jpg"} and any("free nahi" in d["reason"] for d in drop)
        assert iitm["stories"]["campus"]["pictures"]["kept"] == 2 and "campus: needs pictures" in iitm["flags"]
        assert [d["reason"] for d in iitm["stories"]["updates"]["dropped_items"]][-1].startswith("'shiksha-news.com' official domain nahi")
        jheld = {k for k, s in jip["stories"].items() if s["status"] == "coming soon"}
        assert jheld == {"rankings", "admission", "fees", "clinical", "placements"}
        live = [s async for s in db["college_stories"].find({"live": True}, {"_id": 0})]
        shown = [await college_doc(db, c["college_id"]) for c in (iitm, jip)]  # what the API publishes
        pics = [r async for r in db["college_story_images"].find({"live": True}, {"_id": 0, "preview": 0})]
        blob = live_text(shown) + live_text(pics)
        for planted in ("211000", "18-22", "tapestry", "Nestled", "Fixture_NC_photo", "iitm-gate", "example-blog", "shiksha-news", "Lorem",
                        "Super quota", "hostel_per_month", "about 2000"):
            assert planted not in blob, planted
        assert {(s["college_id"], s["story"]) for s in live} >= {("iit-madras", "campus"), ("iit-madras", "rankings"), ("iit-madras", "updates")}  # the rest went live
        assert not [s for s in live if s["story"] == "placements" and s["college_id"] != "iit-madras"]
    run(go)


# ---------- REQ-934/935: a ZIP or a folder, one batch report ----------
def test_zip_and_folder_give_one_batch_report(tmp_path):
    z = tmp_path / "batch1.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("batch1/01_good.md", (V2 / "good_two.md").read_text())
        f.writestr("batch1/02_bad.json", (V2 / "bad_planted.md").read_text())
        f.writestr("__MACOSX/batch1/._01_good.md", "junk")
        f.writestr("batch1/photo.png", b"\x89PNG")
        f.writestr("batch1/notes.txt", "Owner notes, no college here.")
    folder = tmp_path / "batch1"
    folder.mkdir()
    (folder / "01_good.md").write_text((V2 / "good_two.md").read_text())

    async def go(db):
        rep = await im.import_batch(db, str(z))
        assert [r["file"] for r in rep["files"]] == ["batch1/01_good.md", "batch1/02_bad.json", "batch1/notes.txt"]
        t = rep["totals"]
        assert (t["files"], t["colleges"], t["matched"], t["created"], t["skipped"]) == (3, 5, 2, 2, 1)
        assert t["stories_held"] == 10 and t["pictures_dropped"] == 2 and t["flags"] >= 3
        assert rep["files"][2]["problems"][0].startswith("Block 1: ye JSON padh nahi paaye")  # owner notes: reported, nothing imported
        assert await db["college_imports"].count_documents({"batch": "batch1.zip"}) == 1 and await db["college_imports"].count_documents({"file": {"$exists": True}}) == 0
        text = im.batch_words(rep)
        assert "BATCH KUL: 3 files, 5 college" in text and "photo chhodi" in text and "update hataya" in text and "⚑ needs pictures" in text
        n = await db["college_stories"].count_documents({})
        dry = await im.import_batch(db, str(folder), dry=True)
        assert dry["totals"]["colleges"] == 2 and await db["college_stories"].count_documents({}) == n  # check only: nothing changed
    run(go)


def test_zip_too_big_or_empty_is_refused(tmp_path):
    z = tmp_path / "huge.zip"
    with zipfile.ZipFile(z, "w") as f:
        for i in range(im.ZIP_FILES + 1):
            f.writestr(f"f{i}.json", "{}")
    files, problems = im.read_batch(str(z))
    assert files == [] and "bahut bada" in problems[0]
    e = tmp_path / "empty"
    e.mkdir()
    assert "koi .json" in im.read_batch(str(e))[1][0]


# ---------- REQ-938: versions kept, identical is "unchanged", pictures fetched once ----------
def test_reimport_keeps_versions_and_never_downloads_twice():
    async def go(db):
        txt = (V2 / "good_two.md").read_text()
        await im.import_text(db, txt, "a.md")
        before = CALLS["download"]
        again = await im.import_text(db, txt, "b.md")
        assert {s["status"] for s in again["colleges"][0]["stories"].values()} == {"unchanged"} and CALLS["download"] == before
        changed = await im.import_text(db, txt.replace("₹1,25,000", "₹1,30,000"), "c.md")
        assert changed["colleges"][0]["stories"]["fees"]["status"] == "published"
        vs = [(v["version"], v["live"], v["data"]["tuition_per_year_inr"]) async for v in db["college_stories"].find({"college_id": "nit-trichy", "story": "fees"}).sort("version", 1)]
        assert vs == [(1, False, 125000), (2, True, 130000)]
        worse = await im.import_text(db, txt.replace("₹1,25,000", "₹1-2 lakh"), "d.md")  # a worse file later: the good live one stays
        assert worse["colleges"][0]["stories"]["fees"]["status"] == "coming soon"
        st = {s["key"]: s for s in (await college_doc(db, "nit-trichy"))["stories"]}
        assert st["fees"]["data"]["tuition_per_year_inr"] == 130000 and st["fees"]["version"] == 2
        fewer = json.loads(txt.split("```json\n")[1].split("\n```")[0])
        fewer["stories"]["campus"]["pictures"] = fewer["stories"]["campus"]["pictures"][:2]
        rep = await im.import_text(db, "```json\n" + json.dumps(fewer) + "\n```", "e.md")
        assert rep["colleges"][0]["stories"]["campus"]["pictures"]["kept"] == 2 and CALLS["download"] == before  # reused, not fetched
        assert await db["college_story_images"].count_documents({"college_id": "nit-trichy", "story": "campus"}) == 6  # 4 old kept + 2 new live
        assert await db["college_story_images"].count_documents({"college_id": "nit-trichy", "story": "campus", "live": True}) == 2
    run(go)


# ---------- REQ-922: the real Commons licence check decides ----------
def test_commons_resolver_keeps_free_and_drops_non_free():
    ok = sp.commons({"source": "https://commons.wikimedia.org/wiki/File:Fixture_gate_1.jpg", "caption": "Gate"})
    assert ok["license"] == "CC BY-SA 4.0" and ok["author"] == "Fixture Photographer" and ok["bytes"][:2] == b"\xff\xd8"
    thumb = sp.commons({"source": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Fixture_NC_x.jpg/800px-Fixture_NC_x.jpg", "caption": "x"})
    assert thumb == {"drop": "licence 'CC BY-NC-SA 4.0' free nahi (sirf CC0 / PD / CC BY / CC BY-SA)."}
    assert v2.pictures([{"source": "https://site.in/a.jpg", "caption": "A"}], "campus.pictures", "campus")[0] == []  # no licence: can't be checked
    assert v2.pictures([{"source": "https://site.gov.in/a.jpg", "caption": "A", "license": "GODL-India"}], "campus.pictures", "campus")[0][0]["license"] == "GODL-India"


# ---------- REQ-933: v1 rules carry over, story by story ----------
@pytest.mark.parametrize("path,value,why", [
    (("fees", "tuition_per_year_inr"), "approx ₹2 lakh", "range / approx"),
    (("fees", "tuition_per_year_inr"), "$3000", "range / approx"),
    (("fees", "tuition_per_year_inr"), "₹1,00,000 per semester", "range / approx"),
    (("placements", "median_lpa"), 80, "highest se zyada"),
    (("campus", "summary"), "As of my knowledge cutoff, the campus is big.", "AI ka likha"),
    (("campus", "summary"), "TBD", "placeholder"),
    (("campus", "checked_on"), None, "\"year\" ya \"checked_on\""),
    (("contact", "pincode"), "62001", "6 ank"),
    (("contact", "map"), {"lat": 51.5, "lng": -0.1}, "India ke andar"),
    (("rankings", "items"), [{"type": "NIRF", "rank": 9, "year": 2025, "source": "https://www.nirfindia.org/"}], "nahi chalega"),
    (("placements", "news"), [{"headline": f"News {i}", "date": "2025-01-01", "source": "https://www.nitt.edu/"} for i in range(6)], "zyada se zyada 5"),
    (("about", "cards"), [{"title": "Quick facts", "facts": {"Fees": "₹1 lakh"}}], "paisa facts mein nahi"),
])
def test_each_bad_value_holds_only_its_story(path, value, why):
    c = json.loads((V2 / "good_two.md").read_text().split("```json\n")[1].split("\n```")[0])
    c["stories"][path[0]][path[1]] = value
    if value is None:
        del c["stories"][path[0]][path[1]]
    r = v2.check_v2(c)
    bad = {k: s.get("reason") for k, s in r["stories"].items() if not s["ok"]}
    assert list(bad) == [path[0]] and why in bad[path[0]], bad


def test_not_found_is_stored_as_not_available_and_all_not_found_is_coming_soon():
    c = json.loads((V2 / "good_two.md").read_text().split("```json\n")[2].split("\n```")[0])
    r = v2.check_v2(c)["stories"]
    assert r["contact"]["data"]["email"] == "Not available"
    c["stories"]["opportunities"] = {"summary": "Not found", "cards": [], "sources": [], "checked_on": "2026-11-20"}
    assert v2.check_v2(c)["stories"]["opportunities"]["ok"] is False


# Phase 44: colleges imported live in the preview (43b pilots + the engineering 1-25 batch) are new versions by design
IMPORTED = {"iit-bombay", "nit-trichy", "jamia-millia-islamia-new-delhi", "thapar-institute-of-engineering-and-technology", "amity-university-gautam-budh-nagar", "graphic-era-university-dehradun", "manipal-institute-of-technology-manipal",
            "sathyabama-institute-of-science-and-technology-chennai", "international-institute-of-information-technology-bangalore", "banasthali-vidyapith-banasthali",
            # Phase 47: settled singly (SKCET imported, then withdrawn for coverage)
            "christ-university-bengaluru", "jain-university-bangalore", "chitkara-university-rajpura", "sri-krishna-college-of-engineering-and-technology-coimbatore",
            "rajiv-gandhi-institute-of-petroleum-technology-amethi", "vel-tech-rangarajan-dr-sagunthala-r-and-d-institute-of-scien"} | {
    r["college"] for b in ("1-25", "26-50", "51-75", "76-100") for r in __import__("json").load(open(Path(__file__).resolve().parents[1] / f"data/colleges/drafts/batch_engineering_top200_{b}.json"))["rows"]
    if r["status"] == "done"}  # Phase 45: + the 26-50 batch

# ---------- REQ-937 / Q-383: v1 keeps working and is read as v2 ----------
@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_v1_files_still_import_and_read_as_stories():
    async def go(db):
        rep = await im.import_text(db, (HERE / "good_chatgpt_three.md").read_text(), "good_chatgpt_three.md")
        assert [c["action"] for c in rep["colleges"]] == ["matched", "created", "created"] and "sections" in rep["colleges"][0]
        doc = await college_doc(db, "nit-trichy")
        st = {s["key"]: s for s in doc["stories"]}
        assert doc["sections"]["fees"]["data"]["tuition_per_year_inr"] == 125000  # v1 shape untouched
        assert st["fees"]["from"] == "v1" and st["fees"]["data"]["tuition_per_year_inr"] == 125000
        assert st["rankings"]["data"]["items"][0] == {"type": "NIRF Engineering", "rank": 9, "year": 2025, "source": doc["sections"]["rankings"]["data"]["sources"][0]}
        assert st["campus"]["status"] == "coming soon" and st["updates"]["status"] == "coming soon"
        assert (await college_doc(db, "vit-vellore"))["stream"] == "engineering"
    run(go)


SAMPLES = ["iit-bombay", "nit-trichy", "r-v-college-of-engineering"]


def no_mid(v):
    if isinstance(v, dict):
        return {k: no_mid(x) for k, x in v.items() if k != "mid"}
    return [no_mid(x) for x in v] if isinstance(v, list) else v


def _nopic(x):
    if isinstance(x, dict):
        return {k: _nopic(v) for k, v in x.items() if k not in ("picture", "pictures", "hero", "preview", "hero_thumb")}
    return [_nopic(v) for v in x] if isinstance(x, list) else x


def test_live_api_lost_nothing():
    """Q-383: the live index (engineering default) and the 3 live sample colleges, against the snapshot taken before 39a."""
    snap = HERE / "v2" / "before"
    before = json.loads((snap / "index.json").read_text())
    now = requests.get(f"{API}/colleges/index", timeout=30).json()
    assert {c["id"] for c in before["colleges"]} <= {c["id"] for c in now["colleges"]} and now["count"] >= 379
    keep = {c["id"]: c for c in now["colleges"]}
    for c in before["colleges"]:
        assert {k: keep[c["id"]].get(k) for k in c if not (PHOTOS_OFF and k in ("preview", "hero_thumb"))} == {k: v for k, v in c.items() if not (PHOTOS_OFF and k in ("preview", "hero_thumb"))} or c["id"] in IMPORTED  # every field still there, same value (43b pilots + 44 batch: new versions)
    for cid in [x for x in SAMPLES if x not in IMPORTED]:  # Phase 43b: the pilot colleges are new versions by design (REQ-1065)
        b = json.loads((snap / f"{cid}.json").read_text())
        a = requests.get(f"{API}/colleges/{cid}", timeout=30).json()
        if PHOTOS_OFF:  # Phase 55: compare everything except picture fields
            a, b = _nopic(a), _nopic(b)
        assert {k: v for k, v in no_mid(a).items() if k in b} == b, cid  # 39b only adds the 720 px "mid" picture size
        st = {s["key"]: s for s in a["stories"]}
        for name, s in b["sections"].items():
            if s["status"] == "published" and name in ("about", "rankings", "courses", "fees", "campus_life"):
                assert st[name]["status"] == "published" and st[name]["from"] == "v1", (cid, name)
    assert requests.get(f"{API}/colleges/index?stream=medical", timeout=30).status_code == 200
    assert requests.get(f"{API}/colleges/index?stream=arts", timeout=30).status_code == 422


def test_medical_list_starts_empty_and_import_is_cli_only():
    assert cb.load_medical() == []
    paths = requests.get(f"{API}/openapi.json", timeout=30).json()["paths"]
    assert not [p for p, ops in paths.items() if p.startswith("/api/colleges") and ("import" in p or any(m in ops for m in ("post", "put", "patch", "delete")) and "dream" not in p)]


# ---------- Q-384: a 100-college batch ----------
def _batch_100(tmp_path) -> Path:
    good = (V2 / "good_two.md").read_text()
    eng = json.loads(good.split("```json\n")[1].split("\n```")[0])
    med = json.loads(good.split("```json\n")[2].split("\n```")[0])
    base = [c for c in cb.load() if c["city"] and c["type"] == "NIT"][:30] + [c for c in cb.load() if c["city"] and c["type"] == "IIIT"][:20]
    cols = []
    for b in base:
        e = copy.deepcopy(eng)
        e.update(name=b["name"], short_name=b["short"], city=b["city"], state=b["state"] or "Not found", type=b["type"])
        for s in e["stories"].values():
            s.pop("pictures", None)
        cols.append(e)
    for i in range(50):
        m = copy.deepcopy(med)
        m.update(name=f"Fixture Government Medical College {i + 1}", short_name=f"Fixture GMC {i + 1}", city=f"Fixturepur {i + 1}", type="Govt Medical")
        for s in m["stories"].values():
            s.pop("pictures", None) if isinstance(s, dict) else None
        cols.append(m)
    z = tmp_path / "batch100.zip"
    with zipfile.ZipFile(z, "w") as f:
        for n in range(10):
            f.writestr(f"file{n + 1:02d}.md", "".join("```json\n" + json.dumps(c, ensure_ascii=False) + "\n```\n" for c in cols[n * 10:(n + 1) * 10]))
    return z


def test_batch_of_100_colleges_is_fast(tmp_path):
    z = _batch_100(tmp_path)

    async def go(db):
        t0 = time.perf_counter()
        rep = await im.import_batch(db, str(z), pictures=False)
        took = time.perf_counter() - t0
        t = rep["totals"]
        print(f"\nQ-384: 100-college batch (check + import, pictures excluded): {took:.2f} s; {t}")
        assert (t["colleges"], t["skipped"]) == (100, 0) and t["matched"] == 50 and t["created"] == 50
        assert took <= 20
    run(go)


# ---------- Q-385: one 12-story college's JSON ----------
@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_payload_of_one_twelve_story_college_is_small():
    async def go(db):
        txt = (V2 / "good_two.md").read_text()
        eng = json.loads(txt.split("```json\n")[1].split("\n```")[0])
        for k in v2.PICTURE_LED:  # 4 photos on every picture-led story, 2 backdrops on the data stories
            if k in eng["stories"]:
                eng["stories"][k]["pictures"] = [{"source": f"https://commons.wikimedia.org/wiki/File:Pay_{k}_{i}.jpg", "caption": f"{k} photo {i}"} for i in range(4)]
        for k in set(v2.ORDER["engineering"]) - v2.PICTURE_LED:
            eng["stories"][k]["pictures"] = [{"source": f"https://commons.wikimedia.org/wiki/File:Pay_{k}_{i}.jpg", "caption": f"{k} backdrop {i}"} for i in range(2)]
        await im.import_text(db, "```json\n" + json.dumps(eng) + "\n```", "pay.md")
        doc = await college_doc(db, "nit-trichy")
        body = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
        gz = len(gzip.compress(body))
        n = sum(len(s["pictures"]) for s in doc["stories"])
        print(f"\nQ-385: one 12-story college with {n} pictures: {len(body) / 1024:.1f} KB raw, {gz / 1024:.1f} KB gzip")
        assert n == 7 * 4 - 4 + 6 * 2 and gz <= 20 * 1024  # 6 picture-led stories (no clinical) x 4 + 6 data stories x 2
    run(go)
