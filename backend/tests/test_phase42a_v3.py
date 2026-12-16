# Phase 42a (REQ-1006..1014, Q-404/407/409): college.v3, the shared limits, the light cover + lazy sections, picture
# dedupe across colleges and the roll-back CLI (scratch database; Commons / storage faked by test_phase39a's fake_edges).
import copy
import gzip
import json
import subprocess
from pathlib import Path

import pytest

from features.colleges import importer as im, testdata as td, v3, v3_fixtures as fx
from features.colleges.router import college_doc, cover
from test_phase39a_colleges import CALLS, fake_edges, run  # noqa: F401  (fake_edges: autouse, no network / storage)
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

FRONT = Path(__file__).resolve().parents[2] / "frontend"
PICS = [{"source": f"https://commons.wikimedia.org/wiki/File:Test_campus_{i}.jpg"} for i in range(40)]


def text_of(*colleges) -> str:
    return "\n\n".join("```json\n" + json.dumps(c, ensure_ascii=False) + "\n```" for c in colleges)


def test_limits_are_one_file_for_checker_and_phone():
    """REQ-1007: the backend copy is byte-identical to the file tabs.ts reads, and the caps equal the fit guard's."""
    assert (Path(v3.__file__).with_name("limits.json")).read_bytes() == (FRONT / "src/colleges/viewer/limits.json").read_bytes()
    L = v3.LIMITS
    assert (L["fit_px"], L["band_px"], L["max_tabs"]) == (480, 340, 6)
    assert {k: L["per_tab"][k] for k in ("points", "band", "list", "links", "ranks", "tiles", "route")} == {"points": 4, "band": 3, "list": 5, "links": 5, "ranks": 4, "tiles": 6, "route": 6}
    assert {k: v3.ITEMS[k] for k in ("points", "band", "list", "links", "ranks", "tiles", "route")} == {k: L["per_tab"][k] for k in ("points", "band", "list", "links", "ranks", "tiles", "route")}
    assert (v3.CHARS["caption"], v3.CHARS["note"], v3.CHARS["point"]) == (60, 90, 90)
    assert 'from "./limits.json"' in (FRONT / "src/colleges/viewer/tabs.ts").read_text()


def test_fixture_passes_and_every_tab_fits_the_shared_estimate():
    res = v3.check_v3(fx.v3_college(PICS))
    assert not res["errors"] and all(s["ok"] for s in res["sections"].values()) and len(res["sections"]) == 12
    tabs = [t for s in res["sections"].values() for t in s["data"]["tabs"]]
    assert len(tabs) == 71 and {t["kind"] for t in tabs} == set(v3.KINDS) - {"photo"} | {"photo"}
    assert all(v3.tab_height(v3.display(t)) <= (v3.BAND_PX if t["kind"] == "band" else v3.FIT_PX) for t in tabs if t["kind"] != "photo")


def test_python_estimate_equals_the_phone_estimate():
    """The checker's tab_height(display(t)) and the phone's tabHeight(readV3(t)) agree on every fixture tab (640 tabs)."""
    tabs = [{"key": k, "tab": t} for c in [fx.v3_college(PICS)] + fx.fit_colleges(PICS) for k, s in v3.check_v3(c)["sections"].items() for t in s["data"]["tabs"]]
    out = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--import", "./scripts/ts-resolve.mjs", "scripts/v3_heights.ts"], cwd=FRONT,
                         input=json.dumps(tabs), capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-800:]
    phone = json.loads(out.stdout)
    mine = [v3.tab_height(v3.display(x["tab"])) for x in tabs]
    assert len(tabs) > 600 and phone == mine


BAD = [  # (change to one good tab, words the checker says)
    (lambda t: t.update(kind="video"), "nahi chalega"),
    (lambda t: t.update(kind="points", points=["a b c", "d e f", "g h i", "j k l", "m n o"]), "1 se 4"),
    (lambda t: t.update(kind="band", points=["a", "b", "c", "d"], picture=PICS[0]), "1 se 3"),
    (lambda t: t.update(kind="points", points=["x" * 91]), "zyada se zyada 90"),
    (lambda t: t.update(kind="points", points=["ok"], note="n" * 91), "zyada se zyada 90"),
    (lambda t: t.update(kind="photo", picture=PICS[0], caption="c" * 61), "zyada se zyada 60"),
    (lambda t: t.update(kind="tiles", facts=[{"label": "Fee", "value": "₹1-2 lakh"}]), "paisa text mein nahi"),
    (lambda t: t.update(kind="tiles", facts=[{"label": "Fee", "value": {"inr": "approx 120000"}}]), "range / approx"),
    (lambda t: t.update(kind="tiles", facts=[{"label": "Fee", "value": "$2000"}]), "paisa text mein nahi"),
    (lambda t: t.update(kind="text", text="Nestled in a vibrant hub of learning, the campus delights."), "AI ka likha"),
    (lambda t: t.update(kind="text", text="Details TBD"), "placeholder"),
    (lambda t: t.update(kind="points", points=["ok"], sources=[]), "source link nahi"),
    (lambda t: (t.update(kind="points", points=["ok"]), t.pop("checked_on")), "checked_on"),
    (lambda t: t.update(kind="photo", picture={"source": "https://example.com/a.jpg", "license": "All rights reserved"}, caption="Gate"), "free nahi"),
    (lambda t: t.update(kind="points", points=[f"{i} " + ("word " * 17).strip() for i in range(4)], title="t " * 29, note="n " * 44), "ek screen mein nahi"),
    (lambda t: t.update(kind="table", facts=[{"label": "Mess / month", "value": {"inr": 4000}}]), "mahine ka paisa"),
    (lambda t: t.update(kind="quota", quotas=["AIQ 15%", "Super Quota"], on=0, rows=[{"label": "General", "value": 47}]), "sirf AIQ 15%"),
]


@pytest.mark.parametrize("change,says", BAD)
def test_truth_and_size_rules_hold_per_tab(change, says):
    c = fx.v3_college(PICS)
    sec = next(s for s in c["sections"] if s["key"] == "about")
    t = {"title": "About", "sources": ["https://www.iitb.ac.in/about"], "checked_on": "2026-11-20"}
    change(t)
    sec["tabs"][1] = t
    r = v3.check_v3(c)["sections"]["about"]
    assert not r["ok"] and says in r["reason"], r
    assert v3.check_v3(c)["sections"]["fees"]["ok"]  # one bad tab holds only its section


def test_section_rules_and_updates_links_are_official():
    c = fx.v3_college(PICS)
    s = {x["key"]: x for x in c["sections"]}
    s["fees"]["tabs"].append(copy.deepcopy(s["fees"]["tabs"][0]))  # 7 tabs
    s["contact"]["tabs"].append(copy.deepcopy(s["contact"]["tabs"][2]))  # Contact: 6 (the end tab is its 6th)
    s["updates"]["tabs"][0]["links"][0]["url"] = "https://www.shiksha.com/news/x"
    r = v3.check_v3(c)["sections"]
    assert "1 se 6" in r["fees"]["reason"] and "1 se 5" in r["contact"]["reason"] and "official domain nahi" in r["updates"]["reason"]
    c["sections"].reverse()
    assert "plan ke order" in v3.check_v3(c)["errors"][0]


@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_v3_imports_lazy_sections_light_cover_and_dedupes_pictures():
    async def go(db):
        CALLS["download"] = 0
        rep = await im.import_text(db, text_of(fx.v3_college(PICS)), "v3.md")
        col = rep["colleges"][0]
        assert col["action"] == "created" and all(s["status"] == "published" for s in col["stories"].values()), col
        first = CALLS["download"]
        rep2 = await im.import_text(db, text_of({**fx.v3_college(PICS), "name": "TEST · Second V3", "short_name": "TEST Second"}), "v3b.md")
        assert rep2["colleges"][0]["action"] == "created" and CALLS["download"] == first, "the same files are not downloaded again for another college"
        a = {r["source"]: r["key_full"] async for r in db["college_story_images"].find({"college_id": "test-v3"})}
        b = {r["source"]: r["key_full"] async for r in db["college_story_images"].find({"college_id": "test-second"})}
        assert a == b and len(a) == first  # one stored copy per content
        doc = await college_doc(db, "test-v3")
        cv = cover(doc)
        size = len(gzip.compress(json.dumps(cv, ensure_ascii=False, separators=(",", ":")).encode()))
        assert size <= 8192 and "sections" not in cv and all((s.get("lazy") or s is cv["stories"][0]) and s["tabs"] == (5 if s["key"] == "contact" else 6) for s in cv["stories"])  # Phase 49: the first section comes whole
        camp = next(s for s in doc["stories"] if s["key"] == "campus")
        assert all(t["pic"]["mid"].endswith("-mid.webp") and t["pic"]["credit"]["license"] for t in camp["data"]["tabs"])
        assert cv["stories"][4]["data"]["items"] and cv["stories"][7]["data"]["tuition_per_year_inr"] == 5_000_000  # quick facts for the cover / Compare
    run(go)


def test_rollback_keeps_every_version():
    async def go(db):
        c = fx.v3_college(PICS)
        await im.import_text(db, text_of(c), "v1.md")
        c2 = copy.deepcopy(c)
        c2["sections"][3]["tabs"][2]["text"] = "Test about text, second version."
        await im.import_text(db, text_of(c2), "v2.md")
        live = lambda: db["college_stories"].find_one({"college_id": "test-v3", "story": "about", "live": True})
        assert (await live())["version"] == 2
        assert (await im.rollback(db, "test-v3"))["about"] == "v2 -> v1" and (await live())["version"] == 1
        assert (await im.rollback(db, "test-v3", 2))["about"] == "v1 -> v2" and (await live())["version"] == 2
        assert await db["college_stories"].count_documents({"college_id": "test-v3", "story": "about"}) == 2  # nothing deleted
        assert (await im.rollback(db, "test-v3", 9))["about"] == "v2 (no change)"
    run(go)


def test_v3_fixture_is_test_marked_and_removes_cleanly():
    async def go(db):
        orig = td._photos
        async def photos(db, n):
            return [{**p, "caption": "x"} for p in PICS[:n]]
        td._photos = photos
        try:
            await td.run_import_v3(db)
            await td.run_import_fit(db)
        finally:
            td._photos = orig
        cols = [c async for c in db["colleges"].find({"test_data": True})]
        ids = sorted(c["id"] for c in cols)
        assert ids[0].startswith("test-fit-") and "test-v3" in ids and len(ids) == 9
        assert all(c["name"].startswith("TEST · ") for c in cols)
        assert (await td.run_remove(db, "fit"))["colleges"] and await db["colleges"].count_documents({"test_data": True}) == 1
        assert (await td.run_remove(db, "test-v3"))["colleges"] == ["test-v3"] and await db["college_stories"].count_documents({}) == 0
    run(go)
