# Phase 42c pockets 19, 20, 22: the QA sheet maker, the pocket runner (offline: the toolkit's answers are given), and the
# shared exam Updates feed (its rules, the endpoint, and that the plain college URL is unchanged by it).
import asyncio
import json
import os

import pytest
import requests

from features.colleges import pocket, qa, updates_feed as uf, v3
from features.colleges import importer as im
from test_phase39a_colleges import run

LOCAL = "http://localhost:8001"
NIRF_PDF = "https://www.nirfindia.org/nirfpdfcdn/2025/pdf/Engineering/IR-E-U-9999.pdf"
WD = "https://www.wikidata.org/wiki/Q1"
ENTRY = {"pos": 7, "name": "Indian Institute of Technology Testpur", "city": "Testpur", "state": "Test Pradesh", "rule": "nirf-2025-engineering-rank-7",
         "nirf_rank": 7, "nirf_band": None, "nirf_id": "IR-E-U-9999", "sources": ["https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"],
         "id": "iit-testpur", "match": "new", "list": "engineering_top200"}
GOT = {"nirf": {"status": "ok", "intake": [{"programme": f"UG [{n} Years Program(s)]", "year": "2023-24", "value": 100 * n, "source": NIRF_PDF} for n in (4, 5)],
                "median_salary": [{"programme": "UG [4 Years Program(s)]", "graduating_year": "2023-24", "inr": 1500000, "source": NIRF_PDF}],
                "phd": {"pursuing_full_time": {"value": 900, "year": "2023-24", "source": NIRF_PDF}}, "problems": []},
       "wikidata": {"status": "ok", "wikidata": WD, "established": {"value": 1961, "source": WD}, "website": {"value": "https://www.iittestpur.ac.in", "source": WD},
                    "coordinates": {"lat": 10.5, "lon": 76.2, "source": WD}},
       "rank": {"status": "no rank data", "note": "not in our Rank data"}, "commons": {"candidates": []}}


def _values(doc):
    return [v for s in doc["sections"] for t in s["tabs"] for v in t.get("facts", []) + t.get("rows", []) + t.get("links", [])]


def test_draft_only_cited_values_and_unknowns_left_out():
    doc, filled, unknown, problems, typ_from = pocket.draft(ENTRY, None, "engineering", GOT)
    assert doc["format"] == v3.FORMAT and doc["type"] == "IIT" and typ_from.startswith("the official name") and doc["short_name"] == "IIT Testpur"
    assert [s["key"] for s in doc["sections"]] == ["about", "rankings", "courses", "placements", "contact"]  # no photos, fees, updates, admission
    chk = v3.check_v3(doc)
    assert not chk["errors"] and all(r["ok"] for r in chk["sections"].values())
    audit = pocket.audit(doc)
    assert audit["without_source"] == 0 and audit["values"] == len(_values(doc)) == 8  # Q-405
    tabs = {s["key"]: s["tabs"] for s in doc["sections"]}
    assert tabs["about"][0]["facts"] == [{"label": "Established", "value": 1961}, {"label": "Ph.D. (full time)", "value": 900}]
    assert set(tabs["about"][0]["sources"]) == {WD, NIRF_PDF}
    assert tabs["placements"][0]["rows"][0]["value"] == {"inr": 1500000} and tabs["placements"][0]["sources"] == [NIRF_PDF]
    assert any(u.startswith("admission:") for u in unknown) and any(u.startswith("fees:") for u in unknown)
    # nothing that did not come from the toolkit: no text tabs, no photo tabs
    assert not [t for s in doc["sections"] for t in s["tabs"] if t["kind"] in ("text", "photo", "band", "points")]


def test_draft_unknown_type_and_missing_wikidata_stay_empty():
    e = {**ENTRY, "name": "Testpur College of Engineering", "nirf_id": None, "nirf_rank": None, "nirf_band": "151-200", "rule": "nirf-2025-engineering-band-151-200"}
    got = {**GOT, "nirf": {"status": "no data sheet"}, "wikidata": {"status": "not found"}}
    doc, filled, unknown, problems, typ_from = pocket.draft(e, None, "engineering", got)
    assert doc["type"] == "" and typ_from is None and "short_name" not in doc
    assert v3.check_v3(doc)["errors"]  # the head holds until a human gives the type
    assert [s["key"] for s in doc["sections"]] == ["rankings"] and doc["sections"][0]["tabs"][0]["rows"][0]["rank"] == "151-200"
    assert any("Established" in u for u in unknown) and any(u.startswith("contact:") for u in unknown)


def test_medical_mcc_rows_grouped_by_name_and_city(monkeypatch):
    rows = [{"institute": "AIIMS, Testpur,ADDRESS LINE, Test Pradesh, 123456", "quota": "Open Seat Quota", "category": c, "closing_rank": r, "seats_allotted": n}
            for c, r, n in (("Open", 50, 40), ("SC", 900, 9), ("OBC", 300, 20))]
    rows.append({**rows[0], "institute": "AIIMS, Testpur,ADDRESS Quota LINE, Test Pradesh, 123456", "quota": "Foreign Country", "closing_rank": 7000, "seats_allotted": 1})
    rows.append({"institute": "Other Medical College, Elsewhere,X, Y, 654321", "quota": "All India", "category": "Open", "closing_rank": 10, "seats_allotted": 2})
    monkeypatch.setattr(pocket.mcc, "read", lambda *a, **k: {"status": "ok", "fetched_on": "2026-12-14", "title": "Round 1", "closing_ranks": rows})
    e = {"name": "All India Institute of Medical Sciences, Testpur", "city": "Testpur", "state": "", "rule": "aiims-jipmer-by-year-established", "sources": [pocket.L.MCC_R1], "match": "new", "id": "aiims-testpur"}
    m = pocket._mcc_rows(e, "medical")
    assert m["status"] == "ok" and len(m["rows"]) == 4  # the wrapped "Quota" word does not split the institute
    doc, *_ = pocket.draft(e, None, "medical", {**GOT, "nirf": {"status": "no data sheet"}, "wikidata": {"status": "not found"}, "mcc": m})
    assert doc["type"] == "AIIMS" and doc["state"] == "Test Pradesh"  # the state from MCC's own address line
    adm = next(s for s in doc["sections"] if s["key"] == "admission")["tabs"]
    assert adm[0]["title"] == "MCC Open Seat Quota closing ranks" and [r["label"] for r in adm[0]["rows"]] == ["Open", "OBC", "SC"]
    assert adm[1]["title"] == "MCC Foreign Country quota closing ranks" and adm[1]["rows"][0]["sub"] == "Round 1 · 1 seat allotted"
    assert not v3.check_v3(doc)["errors"]


def _patch_run(monkeypatch, db, tmp_path, entry):
    monkeypatch.setattr(pocket, "DRAFTS", tmp_path)
    monkeypatch.setattr(pocket, "_entry", lambda l, n: entry)

    async def research(e, base, stream, timings):
        return GOT
    monkeypatch.setattr(pocket, "research", research)

    async def base(cid):
        return await db["colleges"].find_one({"id": cid}, {"_id": 0}) if cid else None
    monkeypatch.setattr(pocket, "_base", base)

    async def imp(text, file, dry, replace=frozenset()):
        return await im.import_text(db, text, file, dry=dry, pictures=False)
    monkeypatch.setattr(pocket, "_import", imp)


def test_pocket_dry_writes_nothing_then_imports(monkeypatch, tmp_path):
    async def go(db):
        _patch_run(monkeypatch, db, tmp_path, ENTRY)
        n = await db["colleges"].count_documents({})
        rep = await pocket.run("engineering_top200", 7, dry=True)
        assert rep["import"]["action"] == "created" and set(rep["import"]["stories"].values()) == {"ok (check only)"}
        assert await db["colleges"].count_documents({}) == n and await db["college_stories"].count_documents({}) == 0  # DRY: nothing written
        assert rep["q405"]["without_source"] == 0 and rep["timings_s"]["total"] < 120  # Q-405, Q-406
        assert {k: rep["ai"][k] for k in ("calls", "usd", "cap_usd")} == {"calls": 0, "usd": 0.0, "cap_usd": 0.5} and rep["ai"]["vision_cap_usd"] == 0.05 and (tmp_path / "cost_ledger.jsonl").read_text().count("\n") == 1
        assert json.loads((tmp_path / "engineering_top200_7_iit-testpur.json").read_text())["format"] == v3.FORMAT
        rep = await pocket.run("engineering_top200", 7, dry=False, qa=False)  # the preview import path (here: a scratch database)
        assert rep["import"]["action"] == "created" and set(rep["import"]["stories"].values()) == {"published"}
        assert await db["college_stories"].count_documents({"college_id": rep["college_id"], "live": True}) == 6  # Phase 43a: + Fees "Not available" + Official website
    run(go)


def test_pocket_holds_a_needs_match_entry(monkeypatch, tmp_path):
    async def go(db):
        _patch_run(monkeypatch, db, tmp_path, {**ENTRY, "match": "needs match", "id": None, "candidates": ["iit-bombay"]})
        rep = await pocket.run("engineering_top200", 7, dry=False, qa=False)
        assert "needs match" in rep["hold"] and await db["college_stories"].count_documents({}) == 0  # never a second copy
    run(go)


def test_qa_numbers_only():
    rows = [{"kind": "photo", "fails": [], "step": 0}, {"kind": "list", "fails": ["contrast 3.10: Fees", "cut: Hostel"], "step": 1}, {"kind": "end", "fails": [], "step": 2}]
    out = qa.numbers({"x_340_navy": {"tabs": 3, "failing": 1, "ended": True, "bad": [], "rows": rows}})
    v = out["x_340_navy"]
    assert v["fails_by_rule"] == {"contrast": 1, "cut text": 1} and v["kinds"] == {"photo": 1, "list": 1, "end": 1} and v["first_fails"] == ["1: contrast 3.10: Fees"]
    assert not hasattr(qa, "sheet")  # owner decision: no images


def test_campus_photos_auto_picked_and_credited():
    cands = [{"file_page": f"https://commons.wikimedia.org/wiki/File:Main_Building_IIT_Testpur_Jun23_A7C_0519{i}.jpg", "license": "CC BY-SA 4.0",
              "author": "This Photo was taken by A. Person.  Feel free to use it.", "caption_from_file_name": f"Main Building IIT Testpur Jun23 A7C 0519{i}"} for i in range(6)]
    doc, filled, *_ = pocket.draft(ENTRY, None, "engineering", {**GOT, "commons": {"candidates": cands}})
    campus = next(s for s in doc["sections"] if s["key"] == "campus")["tabs"]
    assert len(campus) == pocket.PHOTOS and campus[0]["caption"] == "Main Building IIT Testpur" and campus[0]["picture"]["credit"] == "This Photo was taken by A. Person"
    assert doc["sections"][0]["key"] == "campus" and v3.check_v3(doc)["sections"]["campus"]["ok"]
    contact = next(s for s in doc["sections"] if s["key"] == "contact")["tabs"][0]["links"]
    assert contact[0]["label"] == "Official website" and contact[0]["sub"] == "iittestpur.ac.in"


def test_feed_rules_official_links_only():
    raw = {"engineering": {"items": [
        {"icon": "bell", "label": "JoSAA Schedule", "chip": "JoSAA", "url": "https://josaa.nic.in/schedule/", "source": "https://josaa.nic.in/", "checked_on": "2026-12-14"},
        {"icon": "bell", "label": "A coaching blog", "chip": "Blog", "url": "https://someblog.com/josaa", "source": "https://josaa.nic.in/", "checked_on": "2026-12-14"},
        {"icon": "bell", "label": "No source", "chip": "NTA", "url": "https://nta.ac.in/x", "checked_on": "2026-12-14"},
        {"icon": "bell", "label": "No date of check", "chip": "NTA", "url": "https://nta.ac.in/y", "source": "https://nta.ac.in/"}]}}
    items, problems = uf.items_of(raw, "engineering")
    assert [i["label"] for i in items] == ["JoSAA Schedule"] and len(problems) == 3 and "official domain" in problems[0]
    assert items[0]["sub"] == "josaa.nic.in"


def test_feed_file_checks_and_splits_into_fitting_tabs():
    raw = json.loads(uf.FILE.read_text())
    for stream in ("engineering", "medical"):
        items, problems = uf.items_of(raw, stream)
        assert not problems and len(items) == len(raw[stream]["items"])
        f = uf.feed(stream)
        assert sum(len(t["links"]) for t in f["tabs"]) == len(items) and all(t["sources"] and t["checked_on"] for t in f["tabs"])
        assert f["tabs"][0]["title"] == "Exam updates"


def test_feed_endpoint_and_section_but_not_the_plain_page():
    s = requests.Session()
    f = s.get(f"{LOCAL}/api/colleges/updates", params={"stream": "medical"}).json()
    assert f["stream"] == "medical" and {i["chip"] for i in f["items"]} == {"NEET UG", "MCC"}
    sec = s.get(f"{LOCAL}/api/colleges/test-engineering/section/updates").json()
    assert sec["shared"]["stream"] == "engineering" and sec["data"]["items"]  # the college's own notices stay as they are
    assert "shared" not in s.get(f"{LOCAL}/api/colleges/test-engineering/section/rankings").json()
    page = s.get(f"{LOCAL}/api/colleges/test-engineering").json()
    assert all("shared" not in st for st in page["stories"])  # the plain URL (installed builds) is unchanged
    assert s.get(f"{LOCAL}/api/colleges/updates", params={"stream": "law"}).status_code == 422
    for method in ("post", "put", "delete"):
        assert getattr(s, method)(f"{LOCAL}/api/colleges/updates").status_code in (404, 405)  # read-only


def test_wikidata_two_items_in_the_city_only_the_institution_is_picked(monkeypatch):
    from features.colleges.research import wikidata as W

    def claim(p, *ids):
        return {p: [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"id": i}}}} for i in ids]}

    def ent(i, label, **claims):
        return {"id": i, "labels": {"en": {"value": label}}, "aliases": {}, "descriptions": {}, "claims": {k: v for c in claims.values() for k, v in c.items()}}
    ents = {"Q1": ent("Q1", "Testpur Institute", a=claim("P131", "Q9"), b=claim("P31", "Q50")),
            "Q2": ent("Q2", "Testpur Institute", a=claim("P131", "Q9"), b=claim("P31", "Q51")),
            "Q9": ent("Q9", "Testpur"), "Q50": ent("Q50", "public university"), "Q51": ent("Q51", "science park")}
    monkeypatch.setattr(W, "_api", lambda **p: {"search": [{"id": "Q1"}, {"id": "Q2"}]})
    monkeypatch.setattr(W, "_entities", lambda ids, props=None: {i: ents[i] for i in ids if i in ents})
    r = W.find("Testpur Institute", "Testpur")
    assert r["status"] == "ok" and r["wikidata"].endswith("Q1") and "educational" in r["picked"]
    ents["Q2"] = ent("Q2", "Testpur Institute", a=claim("P131", "Q9"), b=claim("P31", "Q50"))  # both institutions: still a human's pick
    assert W.find("Testpur Institute", "Testpur")["status"] == "needs match"
