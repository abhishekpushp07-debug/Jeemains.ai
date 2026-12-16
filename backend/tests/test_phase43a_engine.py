# Phase 43a: the free-facts engine (offline: the toolkit's answers are given; scratch database only, never the live one).
import asyncio
import json

from features.colleges import engine, lists as L, pocket, v3
from features.colleges import importer as im
from features.colleges.research import commons as C, fees as F, mcc, nirf, wikidata as W
from test_phase39a_colleges import run
import pytest


@pytest.fixture(autouse=True)
def _older_rules_only(monkeypatch, request):
    """Phase 46: these picker tests use synthetic titles for the older rules; the POSITIVE rule (weak) has its own tests."""
    if "photo_picker" in request.node.name or "photo_search_hit" in request.node.name:
        monkeypatch.setattr(C, "weak", lambda *a, **k: None)

WD = "https://www.wikidata.org/wiki/Q1"
PDF = "https://www.nirfindia.org/nirfpdfcdn/2025/pdf/Engineering/IR-E-U-9999.pdf"
SITE = "https://www.iittestpur.ac.in"
ENTRY = {"pos": 7, "name": "Indian Institute of Technology Testpur", "city": "Testpur", "state": "Test Pradesh", "rule": "nirf-2025-engineering-rank-7",
         "nirf_rank": 7, "nirf_band": None, "nirf_id": "IR-E-U-9999", "sources": ["https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"],
         "id": "iit-testpur", "match": "new", "list": "engineering_top200"}
GOT = {"nirf": {"status": "ok", "intake": [{"programme": "UG [4 Years Program(s)]", "year": "2023-24", "value": 400, "source": PDF}],
                "median_salary": [{"programme": "UG [4 Years Program(s)]", "graduating_year": "2023-24", "inr": 1500000, "source": PDF}],
                "placed": [{"programme": "UG [4 Years Program(s)]", "graduating_year": "2023-24", "graduated": 990, "placed": 731, "percent": 74, "source": PDF}],
                "phd": {"pursuing_full_time": {"value": 900, "year": "2023-24", "source": PDF}},
                "research": {"sponsored_projects": {"value": 1572, "year": "2023-24", "source": PDF}, "sponsored_amount_inr": {"value": 5922600459, "year": "2023-24", "source": PDF}},
                "notes": ["patents: this data sheet has no patent table"], "problems": []},
       "history": {"rows": [{"type": "NIRF Engineering", "year": y, "rank": 7, "source": f"https://www.nirfindia.org/Rankings/{y}/EngineeringRanking.html"} for y in (2025, 2024, 2023)]
                   + [{"type": "NIRF Overall", "year": 2025, "rank": 12, "source": "https://www.nirfindia.org/Rankings/2025/OverallRanking.html"}]},
       "wikidata": {"status": "ok", "wikidata": WD, "established": {"value": 1961, "source": WD}, "website": {"value": SITE, "source": WD},
                    "coordinates": {"lat": 10.5, "lon": 76.2, "source": WD}},
       "extras": {"wikidata": WD, "founder": {"value": "A. Founder", "source": WD}, "motto": {"value": "Knowledge is the supreme goal", "language": "en", "source": WD},
                  "campus_area": {"value": 550, "unit": "acres", "source": WD}, "students": {"value": 12000, "year": 2023, "source": WD},
                  "description": {"value": "public technical university in Testpur", "source": WD},
                  "alumni": [{"name": f"Person {i}", "occupation": "engineer", "sitelinks": 30 - i, "source": f"https://www.wikidata.org/wiki/Q{100 + i}"} for i in range(6)],
                  "fests_clubs": [{"name": "Testfest", "kind": "festival", "source": "https://www.wikidata.org/wiki/Q9"}]},
       "rank": {"status": "no rank data", "note": "not in our Rank data"}, "commons": {"candidates": []}, "photos": {"picked": []}, "fee": None}


def test_engine_draft_every_value_sourced_and_no_text_of_our_own():
    doc, filled, unknown, problems, typ_from = engine.draft(ENTRY, None, "engineering", GOT)
    keys = [s["key"] for s in doc["sections"]]
    assert keys == ["campus_life", "about", "rankings", "courses", "fees", "placements", "opportunities", "contact"]
    chk = v3.check_v3(doc)
    assert not chk["errors"] and all(r["ok"] for r in chk["sections"].values()), chk
    assert pocket.audit(doc)["without_source"] == 0  # Q-410
    tabs = {s["key"]: s["tabs"] for s in doc["sections"]}
    assert [t["title"] for t in tabs["rankings"]] == ["NIRF 2025", "NIRF 2024", "NIRF 2023"] and len(tabs["rankings"][0]["rows"]) == 2  # REQ-1041
    alumni = [t for t in tabs["about"] if t["title"].startswith("Famous alumni")]
    assert sum(len(t["rows"]) for t in alumni) == 6 and all(len(t["sources"]) == 6 for t in alumni)  # REQ-1038
    assert tabs["fees"][0]["kind"] == "links" and tabs["fees"][0]["links"][0]["url"] == SITE  # REQ-1045
    assert tabs["placements"][0]["rows"][0]["value"] == {"percent": 74}  # REQ-1042
    assert {"label": "Research (₹ crore)", "value": 592.3} in tabs["opportunities"][0]["facts"]
    assert engine.fact_sections(doc) == [k for k in keys if k != "fees"] and any("patents" in u for u in unknown)
    # the only words are fetched values and fixed labels: the one text tab is Wikidata's own description
    assert [t["text"] for s in doc["sections"] for t in s["tabs"] if t["kind"] == "text"] == ["Public technical university in Testpur"]


def test_type_from_wikidata_instance_of_or_held():
    e = {**ENTRY, "name": "Testpur Institute of Technology"}
    got = {**GOT, "wikidata": {**GOT["wikidata"], "instance_of": {"value": ["deemed university", "university"], "source": WD}}}
    doc, *_, typ_from = engine.draft(e, None, "engineering", got)
    assert doc["type"] == "Deemed" and WD in typ_from  # REQ-1051
    got["wikidata"]["instance_of"]["value"] = ["deemed university", "private university"]  # two types named: not conclusive
    doc, unknown, *_ = engine.draft(e, None, "engineering", got)[0], engine.draft(e, None, "engineering", got)[2]
    assert doc["type"] == "" and any(u.startswith("type unknown") for u in unknown)  # REQ-1052


def test_settle_needs_match_on_evidence_only():
    names = {("jee", "25"): "National Institute of Technology, Tiruchirappalli", ("jee", "26"): "Indian Institute of Information Technology Tiruchirappalli",
             ("bitsat", "Pilani"): "BITS Pilani", ("jee", "9"): "Islamic University of Science and Technology Kashmir"}
    base = [{"id": "nit-trichy", "name": "National Institute of Technology, Tiruchirappalli", "short": "NIT Trichy", "city": "Tiruchirappalli", "state": "Tamil Nadu", "rank_ids": {"jee": "25"}},
            {"id": "iiit-trichy", "name": "IIIT Tiruchirappalli", "short": "IIIT Trichy", "city": "Tiruchirappalli", "state": "Tamil Nadu", "rank_ids": {"jee": "26"}},
            {"id": "bits-pilani", "name": "BITS Pilani", "short": "BITS Pilani", "city": "Pilani", "state": "Rajasthan", "rank_ids": {"bitsat": "Pilani"}},
            {"id": "iust-kashmir", "name": "Islamic University of Science and Technology Kashmir", "short": "IUST", "city": "Awantipora", "state": "Jammu and Kashmir", "rank_ids": {"jee": "9"}}]
    doc = {"colleges": [
        {"pos": 1, "name": "National Institute of Technology Tiruchirappalli", "city": "Tiruchirappalli", "state": "Tamil Nadu", "match": "needs match", "id": None, "candidates": ["nit-trichy", "iiit-trichy"]},
        {"pos": 2, "name": "Birla Institute of Technology & Science -Pilani", "city": "Pilani", "state": "Rajasthan", "match": "needs match", "id": None, "candidates": ["bits-pilani"]},
        {"pos": 3, "name": "Islamic University of Science & Technology, Pulwama", "city": "Pulwama", "state": "Jammu and Kashmir", "match": "needs match", "id": None, "candidates": ["iust-kashmir"]}]}
    out = L.settle(doc, base, names)
    a, b, c = doc["colleges"]
    assert a["match"] == "matched" and a["id"] == "nit-trichy" and a["evidence"]["keys"]  # not iiit-trichy
    assert b["match"] == "matched" and b["id"] == "bits-pilani"
    assert c["match"] == "needs match" and c["id"] is None and "not conclusive" in c["reason"]  # another city: never merged, never "new"
    assert out == {"matched": 2, "new": 0, "needs match": 1}
    assert not L.against_base(doc, base)


def test_mcc_pwd_rows_apart():
    text = "\n".join(["Quota Abbrevation", "  OS   Open Seat Quota", "Category Abbrevations", "SNo  Rank  Allotted Quota  Allotted Institute  Course  Allotted Category  Candidate Category  Remarks"] +
                     [f"{i}    {r}    Open Seat Quota    AIIMS, Testpur    MBBS    {cat}    {cc}    Allotted" for i, (r, cat, cc) in enumerate(
                         [(100, "OBC", "OBC"), (206, "OBC", "OBC"), (31622, "OBC", "OBC PwD"), (40, "Open", "Open"), (4801, "Open", "Open PwD")], 1)])
    rows = {r["category"]: r["closing_rank"] for r in mcc.parse(text, "u", quota="any")["closing_ranks"]}
    assert rows == {"OBC": 206, "OBC-PwD": 31622, "Open": 40, "Open-PwD": 4801}  # REQ-1053 / 1054


def test_nirf_sheet_placed_and_research():
    text = """Institute Name: Testpur [IR-E-U-9999]
UG [4 Years Program(s)]: Placement & higher studies for previous 3 years
2020-21                   1030                      1163                          2021-22                   32                    2023-24                  990                       731                         1961000(Nineteen        259
Ph.D Student Details
Sponsored Research Details
                         Financial Year                                                         2023-24                                                         2022-23
Total no. of Sponsored Projects                                     1572                                                             1363
Total Amount Received (Amount in Rupees)                            5922600459                                                       4698636372
Consultancy Project Details
"""
    o = nirf.parse_sheet(text, PDF)
    assert o["placed"][0] == {"programme": "UG [4 Years Program(s)]", "graduating_year": "2023-24", "graduated": 990, "placed": 731, "percent": 74, "source": PDF}
    assert o["research"]["sponsored_projects"]["value"] == 1572 and o["research"]["sponsored_amount_inr"]["value"] == 5922600459
    assert any("patents" in p for p in o["notes"])


def test_nirf_history_by_institute_id_across_categories(monkeypatch):
    def rows(year, page):
        if page.startswith("Overall") and page.endswith("Ranking.html"):
            return {"rows": [{"nirf_id": "IR-O-U-9999", "name": "Other name", "city": "Testpur", "rank": 12 + 2025 - year, "band": None}], "problems": [], "url": f"u/{year}/{page}"}
        return {"rows": [], "problems": [], "url": f"u/{year}/{page}"}
    monkeypatch.setattr(nirf, "category_rows", rows)
    h = nirf.history("engineering", "Testpur", "Testpur", "IR-E-U-9999")
    assert [(r["type"], r["year"], r["rank"]) for r in h["rows"]] == [("NIRF Overall", 2025, 12), ("NIRF Overall", 2024, 13), ("NIRF Overall", 2023, 14)]


def test_photo_picker_variety():
    base = {"license": "CC BY-SA 4.0", "found_in": "category", "score": 9}
    cands = [{**base, "file_page": f"p{i}", "title": f"File:ABlock IITM Research Park Chennai Jan22 R16 0549{i}.jpg", "author": "A", "in_category": "Category:IIT Madras Research Park"} for i in range(3)]
    cands += [{**base, "file_page": "m1", "title": "File:Main Building IIT Madras.jpg", "author": "B", "in_category": "Category:IIT Madras"},
              {**base, "file_page": "m2", "title": "File:Main Building IIT Madras (2).jpg", "author": "B", "in_category": "Category:IIT Madras"},
              {**base, "file_page": "s1", "title": "File:Gajendra Circle IIT Madras.jpg", "author": "C", "found_in": "search", "score": 99, "in_category": None},
              {**base, "file_page": "h1", "title": "File:Hostels East IIT Madras.jpg", "author": "D", "in_category": "Category:IIT Madras"}]
    p = C.pick(cands, {"name": "Indian Institute of Technology Madras", "short": "IIT Madras", "city": "Chennai"}, 4)
    pages = [x["file_page"] for x in p["picked"]]
    assert pages[:2] == ["m1", "h1"] and pages.count("p0") + pages.count("p1") + pages.count("p2") == 1 and "m2" not in pages  # REQ-1046 / 1047
    assert pages[-1] == "s1" and p["skipped"]["near_duplicate"] >= 1  # search hits after the own category


def test_photo_picker_hostels_are_one_sub_place_and_authors_vary():
    base = {"license": "CC BY-SA 4.0", "found_in": "category", "score": 14, "in_category": "Category:Indian Institute of Technology Madras"}
    cands = [{**base, "file_page": "h1", "title": "File:Hostels East IIT Madras Jun23.jpg", "author": "T"},
             {**base, "file_page": "h2", "title": "File:Mandakini Mahanadi Tamiraparani IITM Chennai.jpg", "author": "T", "score": 13.9},
             {**base, "file_page": "h3", "title": "File:Mandakini NE IITM Chennai.jpg", "author": "T", "score": 13.8, "in_category": "Category:Mandakini hostel, IIT Madras"},
             {**base, "file_page": "t1", "title": "File:Forest iitm.jpg", "author": "T", "score": 13},
             {**base, "file_page": "o1", "title": "File:Banyan Tree at IITMadras.jpg", "author": "R", "score": 13},
             {**base, "file_page": "o2", "title": "File:Gajendra Circle IITM.jpg", "author": "S", "score": 12}]
    p = C.pick(cands, {"name": "Indian Institute of Technology Madras", "short": "IIT Madras", "city": "Chennai"}, 5)
    pages = [x["file_page"] for x in p["picked"]]
    # Phase 45 (CTO): "Forest iitm" is a landscape, not the campus (no campus building named)
    # (river-named hostels without a building word are rejected too: strict by design)
    assert pages == ["h1", "o1", "o2"] and p["skipped"]["landscape_other_place"] >= 1



def test_group_fee_needs_the_quote_in_official_text(monkeypatch):
    monkeypatch.setattr(F.net, "fetch", lambda u: (b"Tuition fee for all IITs is Rs. 2,00,000 per year " * 10, {}))
    assert F.verify({"source": "https://www.iitsystem.ac.in/x.html", "quote": "Rs. 2,00,000 per year"})["ok"]
    assert not F.verify({"source": "https://www.iitsystem.ac.in/x.html", "quote": "Rs. 3,00,000"})["ok"]
    assert not F.verify({"source": "https://www.shiksha.com/x", "quote": "Rs. 2,00,000 per year"})["ok"]  # never an aggregator
    assert all(g["status"] == "not usable" and g["why"] for g in F.groups())  # today: none readable honestly (report)


def test_never_downgrade_then_rollback_to_the_earlier_content():
    async def go(db):
        cid = "iit-bombay"
        await db[im.SECTIONS_COLL].insert_one({"college_id": cid, "section": "fees", "version": 1, "live": True, "imported_at": "2026-01-01T00:00:00",
                                               "data": {"tuition_per_year_inr": 200000, "hostel_per_year_inr": 30000, "one_time_inr": 10000, "sources": ["https://www.iitb.ac.in/fees"]}})
        doc, *_ = engine.draft({**ENTRY, "name": "Indian Institute of Technology Bombay", "city": "Mumbai", "state": "Maharashtra"},
                               await db["colleges"].find_one({"id": cid}, {"_id": 0}), "engineering", GOT)
        n = await db["colleges"].count_documents({})
        rep = await im.import_text(db, json.dumps(doc), "t.json", pictures=False, keep_richer=True)
        st = rep["colleges"][0]["stories"]
        assert rep["colleges"][0]["action"] == "matched" and await db["colleges"].count_documents({}) == n  # never a second copy
        assert st["fees"]["status"] == "kept" and st["about"]["status"] == "published"  # REQ-1055: a "Not available" link (0 facts) < the live tuition (1)
        assert await db["college_stories"].count_documents({"college_id": cid, "story": "fees"}) == 0
        back = await im.rollback(db, cid, 0)
        assert back["about"] == "v1 -> v0 (the earlier content)" and await db["college_stories"].count_documents({"college_id": cid, "live": True}) == 0
        assert await db["college_stories"].count_documents({"college_id": cid}) == len([k for k, v in st.items() if v["status"] == "published"])  # all versions kept
    run(go)


def test_batch_resumes_and_records_failures(monkeypatch, tmp_path):
    monkeypatch.setattr(pocket, "DRAFTS", tmp_path)
    done = []

    async def fake(list_name, n, dry=True, qa=True):
        done.append(n)
        if n == 2:
            raise ValueError("boom")
        return {"pos": n, "college_id": f"c{n}", "import": {"stories": {"about": "ok (check only)"}}, "q405": {"tabs": 3, "values": 9, "without_source": 0},
                "photos": [], "ai": {"calls": 0, "usd": 0.0}, **({"hold": "type unknown"} if n == 3 else {}), "sections_with_facts": ["about"]}
    monkeypatch.setattr(pocket, "run", fake)
    path = pocket._state_path("engineering_top200", 1, 4, True)
    path.write_text(json.dumps({"list": "engineering_top200", "range": [1, 4], "dry": True, "rows": [{"pos": 1, "college": "c1", "status": "done", "ai_calls": 0, "usd": 0.0, "seconds": 1}]}))
    st = asyncio.run(pocket.batch("engineering_top200", 1, 4, True))
    assert done == [2, 3, 4]  # resumed at the first unfinished college (REQ-1060)
    assert [r["status"] for r in st["rows"]] == ["done", "failed", "held", "done"] and st["totals"]["usd"] == 0.0  # REQ-1061 / 1062


def test_batch_refuses_a_second_runner(monkeypatch, tmp_path):
    import os
    import pytest
    monkeypatch.setattr(pocket, "DRAFTS", tmp_path)
    pocket._state_path("engineering_top200", 1, 2, True).write_text(json.dumps({"rows": [], "pid": os.getppid(), "finished": None}))
    with pytest.raises(SystemExit):
        asyncio.run(pocket.batch("engineering_top200", 1, 2, True))


def test_photo_picker_skips_another_campus():
    base = {"license": "CC0", "found_in": "category", "score": 9, "in_category": "Category:Vellore Institute of Technology"}
    cands = [{**base, "file_page": "b", "title": "File:VIT_Bhopal_University_main_academic_block.jpg", "author": "A"},
             {**base, "file_page": "v", "title": "File:S-MH_and_T-MH_VIT,_Vellore_Campus.jpg", "author": "B"}]
    p = C.pick(cands, {"name": "Vellore Institute of Technology", "short": "VIT", "city": "Vellore"}, 4, {"bhopal", "vellore", "chennai"})
    assert [x["file_page"] for x in p["picked"]] == ["v"] and p["skipped"]["another_city"] == 1


def test_new_college_keeps_its_list_id():
    async def go(db):
        doc, *_ = engine.draft({**ENTRY, "id": "iit-testpur-list-id"}, None, "engineering", GOT)
        assert doc["id"] == "iit-testpur-list-id" and v3.check_v3(doc)["head"]["id"] == "iit-testpur-list-id"
        rep = await im.import_text(db, json.dumps(doc), "t.json", dry=True, pictures=False)
        assert rep["colleges"][0]["college_id"] == "iit-testpur-list-id" and await db["colleges"].count_documents({"id": "iit-testpur-list-id"}) == 0
    run(go)


def test_photo_credit_is_the_author_name():
    assert C._credit("This Photo was taken by Timothy A. Gonsalves.  Feel free to use my photos, but p") == "Timothy A. Gonsalves"
    assert C._credit("Jishnu12684") == "Jishnu12684"


def test_photo_search_hit_must_name_the_college():  # Phase 43b (Q-424): no nearby station passed off as the campus
    base = {"license": "CC BY-SA 4.0", "found_in": "search", "score": 9, "in_category": None}
    cands = [{**base, "file_page": "w", "title": "File:AIIMS -New Delhi's Ward Block.jpg", "author": "A"},
             {**base, "file_page": "s", "title": "File:Delhi Haat INA RAPIDX-RRTS station.jpg", "author": "B"},
             {**base, "file_page": "r", "title": "File:Rangoli1.jpg", "author": "C"}]
    p = C.pick(cands, {"name": "All India Institute of Medical Sciences, Delhi", "short": "AIIMS Delhi", "city": "New Delhi"}, 4)
    assert [x["file_page"] for x in p["picked"]] == ["w"] and p["skipped"]["search_not_named"] == 2
