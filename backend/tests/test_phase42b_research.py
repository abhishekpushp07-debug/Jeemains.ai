# Phase 42b (REQ-1015..1021): the research toolkit. Offline: the parsers on trimmed real pages / PDF text
# (tests/research_fixtures/, fetched 2026-12-14 from nirfindia.org, wikidata.org and MCC's CDN), the filters and the
# politeness rules. Live: a small smoke test per source, run only with RESEARCH_LIVE=1 (network, about 1 minute).
import copy
import json
import os
from pathlib import Path

import pytest

from features.colleges import v3
from features.colleges.research import commons, links, mcc, net, nirf, rankdata, wikidata

FX = Path(__file__).with_name("research_fixtures")
LIVE = pytest.mark.skipif(not os.environ.get("RESEARCH_LIVE"), reason="live smoke test: set RESEARCH_LIVE=1")
ENG = "https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"
PDF = "https://www.nirfindia.org/nirfpdfcdn/2025/pdf/Engineering/IR-E-U-0306.pdf"


def test_nirf_ranked_and_band_pages():
    got = nirf.parse_ranking((FX / "nirf_eng_top3.html").read_text(), ENG)
    assert not got["problems"] and [r["rank"] for r in got["rows"]] == [1, 2, 3]
    b = got["rows"][2]
    assert (b["nirf_id"], b["name"], b["city"], b["state"], b["score"]) == ("IR-E-U-0306", "Indian Institute of Technology Bombay", "Mumbai", "Maharashtra", 83.65)
    assert b["data_sheet"] == PDF and b["source"] == ENG
    med = nirf.parse_ranking((FX / "nirf_med_top2.html").read_text(), "https://www.nirfindia.org/Rankings/2025/MedicalRanking.html")
    assert [r["name"] for r in med["rows"]] == ["All India Institute of Medical Sciences, Delhi", "Post Graduate Institute of Medical Education and Research"]
    band = nirf.parse_ranking((FX / "nirf_band_101_150.html").read_text(), "u150", "101-150")
    assert not band["problems"] and len(band["rows"]) == 3 and all(r["band"] == "101-150" and r["rank"] is None for r in band["rows"])
    wrong = nirf.parse_ranking((FX / "nirf_band_101_150.html").read_text(), "u200", "151-200")
    assert "does not say Rank-band 151-200" in wrong["problems"][0]["problem"]  # a page that is not what we asked for is reported
    assert nirf.parse_ranking("<html>changed</html>", ENG)["problems"]  # an unparsable page is reported, nothing filled


def test_nirf_data_sheets_read_only_what_the_pdf_says():
    s = nirf.parse_sheet((FX / "nirf_sheet_iitb.txt").read_text(), PDF)
    assert (s["name"], s["nirf_id"]) == ("Indian Institute of Technology Bombay", "IR-E-U-0306") and not s["problems"]
    assert {i["programme"]: (i["year"], i["value"]) for i in s["intake"]} == {"UG [4 Years Program(s)]": ("2023-24", 1161), "UG [5 Years Program(s)]": ("2023-24", 80),
                                                                            "PG [2 Year Program(s)]": ("2023-24", 1406)}
    assert s["median_salary"][0] == {"programme": "UG [4 Years Program(s)]", "graduating_year": "2023-24", "inr": 1961000, "source": PDF}
    assert {k: v["value"] for k, v in s["phd"].items()} == {"pursuing_full_time": 3523, "pursuing_part_time": 466, "graduated_full_time": 451, "graduated_part_time": 40}
    assert all(x["source"] == PDF for x in s["intake"] + s["median_salary"] + list(s["phd"].values()))
    a = nirf.parse_sheet((FX / "nirf_sheet_aiims.txt").read_text(), "aiims.pdf")
    assert a["nirf_id"] == "IR-D-N-15" and {i["programme"]: i["value"] for i in a["intake"]}["UG [5 Years Program(s)]"] == 132
    assert "UG [5 Years Program(s)]" not in {m["programme"] for m in a["median_salary"]}  # no readable median: none, and it says so
    assert any("median salary not readable" in p for p in a["problems"])


def test_wikidata_match_by_name_and_city_and_never_pick_from_two(monkeypatch):
    rec = json.loads((FX / "wikidata_iitb.json").read_text())
    monkeypatch.setattr(wikidata, "_api", lambda **p: copy.deepcopy(rec[json.dumps(p, sort_keys=True)]))
    monkeypatch.setattr(wikidata, "same_place", lambda a, b, depth=2: False)  # Phase 47 city-alias fallback: not in this recorded fixture
    r = wikidata.find("Indian Institute of Technology Bombay", "Mumbai")
    src = "https://www.wikidata.org/wiki/Q1661242"
    assert r["status"] == "ok" and r["wikidata"] == src
    assert (r["established"]["value"], r["website"]["value"], r["city"]["value"], r["state"]["value"]) == (1958, "https://www.iitb.ac.in", "Mumbai", "Maharashtra")
    assert all(r[k]["source"] == src for k in ("established", "coordinates", "website", "city", "state", "instance_of"))
    assert wikidata.find("Indian Institute of Technology Bombay", "Chennai")["status"] == "not found"  # the city must match
    # two items with the name in the city: "needs match", both listed, none picked
    two = copy.deepcopy(rec)
    for k, v in two.items():
        if '"wbgetentities"' in k and "Q1661242" in v.get("entities", {}):
            twin = copy.deepcopy(v["entities"]["Q1661242"])
            twin["id"] = "Q99999999"
            v["entities"]["Q99999999"] = twin
    monkeypatch.setattr(wikidata, "_api", lambda **p: copy.deepcopy(two[json.dumps(p, sort_keys=True)]))
    r2 = wikidata.find("Indian Institute of Technology Bombay", "Mumbai")
    assert r2["status"] == "needs match" and len(r2["candidates"]) == 2 and "established" not in r2


def test_commons_research_rules_on_top_of_the_pipeline(monkeypatch):
    def cand(title, w=4000, h=3000, cats="Campus", lic="CC BY-SA 4.0"):
        return {"title": f"File:{title}.jpg", "score": 7.0, "url": "https://upload/x.jpg", "page": f"https://commons.wikimedia.org/wiki/File:{title}.jpg", "license": lic,
                "license_url": "https://creativecommons.org/licenses/by-sa/4.0", "author": "A. Person", "width": w, "height": h, "found_in": "category",
                "categories": cats, "caption": title}
    seen = {}
    def fake(c, reject, min_width=800):
        seen["min_width"] = min_width
        return [cand("Main building"), cand("Beer party at hostel"), cand("Scanned admission notice page 2"), cand("Tall tower", 1300, 2600), cand("Library", cats="Libraries in Mumbai")]
    monkeypatch.setattr(commons.pp, "_candidates", fake)
    r = commons.candidates({"name": "X College", "short": "X", "city": "Y"}, limit=5)
    assert seen["min_width"] == 1200
    # Phase 45 (CTO): a sharp tall campus photo (2600 px tall) is kept; only < 1080 px tall portraits are dropped
    assert [c["title"] for c in r["candidates"]] == ["File:Main building.jpg", "File:Tall tower.jpg", "File:Library.jpg"]
    assert r["dropped_by_research_rules"] == {"unsafe": 1, "scan": 1, "portrait_shape": 0, "panorama_or_low": 0, "event_people_animal": 0}  # Phase 44: two more reasons
    assert all(c["license"] and c["author"] and c["file_page"].startswith("https://commons.wikimedia.org/wiki/File:") for c in r["candidates"])


def test_pipeline_licence_rule_is_the_one_used():
    lic = commons.pp.licence
    assert lic({"LicenseShortName": {"value": "CC BY-SA 4.0"}})[0] == "CC BY-SA 4.0"
    assert lic({"LicenseShortName": {"value": "CC BY-NC 2.0"}}) is None and lic({"LicenseShortName": {"value": "All rights reserved"}}) is None


def test_rankdata_rows_become_checked_admission_tabs():
    long = "Artificial Intelligence and Data Science with Specialisation in Machine Learning"
    data = {"year": 2026, "sources": ["https://josaa.nic.in/"], "rows": [
        {"exam": "JEE Advanced", "branch": (long if i % 2 else f"Branch {i}"), "category": "GEN", "path": "Open · Gender-neutral", "round": "R5", "closing_rank": 100 + i}
        for i in range(13)] + [{"exam": "JEE Advanced", "branch": "Civil", "category": "OBC-NCL", "path": "Open · Gender-neutral", "round": "R5", "closing_rank": 900}]}
    tabs, problems = rankdata.tabs_of(data)
    assert not problems and sum(len(t["rows"]) for t in tabs) == 14
    assert all(len(t["rows"]) <= v3.ITEMS["list"] and v3.tab_height(v3.display(t)) <= v3.FIT_PX for t in tabs)
    gen = [r["value"] for t in tabs if t["title"].endswith("GEN") for r in t["rows"]]
    assert gen == sorted(gen) and all(t["sources"] == ["https://josaa.nic.in/"] and t["year"] == 2026 for t in tabs)


def test_link_checker_dead_and_non_official(monkeypatch):
    draft = {"contact": {"website": "https://www.mycollege.edu.in"}, "updates": {"items": [
        {"title": "a", "url": "https://www.mycollege.edu.in/notice1"}, {"title": "b", "url": "https://www.shiksha.com/news/1"}, {"title": "c", "url": "https://nta.ac.in/x"}],
        "sources": ["https://www.shiksha.com/fine-as-a-source-is-not-checked-for-domain"]},
        "fees": {"sources": ["https://www.mycollege.edu.in/fees.pdf", "https://gone.example.org/x"]}}
    answers = {"https://gone.example.org/x": {"url": "x", "status": 404}, "https://nta.ac.in/x": {"url": "x", "error": "robots.txt does not allow checking it"},
               "https://www.mycollege.edu.in/fees.pdf": {"url": "x", "status": 403}}
    monkeypatch.setattr(net, "status", lambda u: answers.get(u, {"url": u, "status": 200}))
    rep = links.check([("draft", draft)])
    assert [d["url"] for d in rep["non_official"]] == ["https://www.shiksha.com/news/1"]
    assert [d["url"] for d in rep["dead"]] == ["https://gone.example.org/x"] and rep["dead"][0]["status"] == 404
    assert [d["url"] for d in rep["not_checked"]] == ["https://nta.ac.in/x"] and rep["links"] == 7
    assert [d["url"] for d in rep["refused"]] == ["https://www.mycollege.edu.in/fees.pdf"]  # 403: check by hand, not "dead"
    v3doc = {"updates": {"format": "college.v3", "tabs": [{"kind": "links", "links": [{"icon": "bell", "label": "x", "url": "https://blog.example.com/a"}], "sources": ["https://nta.ac.in"]}]}}
    assert [d["url"] for d in links.check([("v3", v3doc)], net_on=False)["non_official"]] == ["https://blog.example.com/a"]


def test_mcc_reader_2025_round1_format_and_verification():
    text = (FX / "mcc_2025_r1_head.txt").read_text()
    r = mcc.parse(text, "https://cdnbbsr.s3waas.gov.in/x.pdf", course="MBBS")
    assert r["title"] == "NEET-UG Counselling Seats Allotment -2025 Round 1"
    aiims = {x["category"]: x for x in r["closing_ranks"] if x["institute"].startswith("AIIMS, New Delhi")}
    # Phase 43a (CTO): PwD candidates get their own row; the category's closing rank counts non-PwD candidates only
    assert aiims["Open-PwD"]["quota"] == "Open Seat Quota" and aiims["Open-PwD"]["closing_rank"] == 4801 and aiims["Open-PwD"]["pwd"]
    assert aiims["Open"]["closing_rank"] < 4801 and not aiims["Open"]["pwd"]
    assert aiims["Open"]["source"] == "https://cdnbbsr.s3waas.gov.in/x.pdf"
    assert "110029" in aiims["Open"]["institute"]  # the wrapped address lines join the name
    jip = [x for x in r["closing_ranks"] if x["institute"].startswith("JIPMER")]
    assert jip and jip[0]["closing_rank"] == 172  # "Open Seat Quota JIPMER ..." (one space) split at the PDF's own quota name
    assert not any(x["quota"].startswith("Deemed") for x in r["closing_ranks"])  # not AIQ; that unclean line is reported, not guessed
    assert any("Deemed/Paid Seats Kasturba" in p["line"] for p in r["problems"])
    # every closing rank stands in the PDF text: its rank, quota and institute name on one line
    lines = [" ".join(l.split()) for l in text.splitlines()]
    for x in r["closing_ranks"]:
        assert any(f" {x['closing_rank']} {x['quota']} " in f" {l} " and x["institute"].split(",")[0] in l for l in lines), x
    assert r["rows_verified"] == r["rows_read"]


def test_mcc_reader_2026_format_with_roll_numbers():
    r = mcc.parse((FX / "mcc_2026_r6_head.txt").read_text(), "s6", quota="any")
    assert r["title"].endswith("Round- 6") and r["rows_verified"] >= 10
    assert all(x["closing_rank"] > 0 and x["source"] == "s6" for x in r["closing_ranks"])


def test_polite_fetching_cache_and_robots(monkeypatch, tmp_path):
    monkeypatch.setattr(net, "CACHE", tmp_path)
    calls = []

    class R:
        def __init__(self, url, status=200, body=b"<html>ok</html>", text="", ctype="text/html"):
            self.url, self.status_code, self.content, self.text, self.headers = url, status, body, text, {"content-type": ctype}

    def get(url, timeout=0, **kw):
        calls.append(url)
        if url.endswith("/robots.txt"):
            return R(url, text="User-agent: *\nDisallow: /private/\n", ctype="text/plain")
        return R(url)
    monkeypatch.setattr(net.S, "get", get)
    monkeypatch.setattr(net, "_robots", {})
    times = []
    monkeypatch.setattr(net.time, "sleep", lambda s: times.append(s))
    body, meta = net.fetch("https://example.ac.in/page.html")
    assert body == b"<html>ok</html>" and meta["fetched_on"] == net.today() and (tmp_path / "example.ac.in").is_dir()
    net.fetch("https://example.ac.in/page.html")  # from the cache: no second request
    assert calls.count("https://example.ac.in/page.html") == 1
    with pytest.raises(net.Unreachable, match="robots"):
        net.fetch("https://example.ac.in/private/x.html")
    net.fetch("https://example.ac.in/other.html")
    assert times and max(times) <= net.GAP  # waited between two requests to one host
    assert "WitCardsResearch" in net.UA and "mailto:" in net.UA and "Chrome" not in net.UA and "Safari" not in net.UA  # honest, never a browser
    monkeypatch.setattr(net.S, "get", lambda url, timeout=0, **kw: R(url, status=403) if not url.endswith("robots.txt") else R(url, text="", ctype="text/plain"))
    with pytest.raises(net.Unreachable, match="refused"):
        net.fetch("https://refuses.example.in/a.html")
    f = tmp_path / "hand.pdf"
    f.write_bytes(b"%PDF-1.4 hand")
    assert net.add("https://refuses.example.in/r1.pdf", str(f))["manual"] and net.fetch("https://refuses.example.in/r1.pdf")[0] == b"%PDF-1.4 hand"


def test_every_tool_has_help(capsys):
    for mod in (nirf, wikidata, commons, rankdata, links, mcc):
        assert mod.main(["--help"]) == 0
        assert "python -m features.colleges.research." in capsys.readouterr().out


@LIVE
def test_live_nirf_and_wikidata():
    lst = nirf.rank_list("engineering")
    assert len([r for r in lst["rows"] if r["rank"]]) == 100 and not lst["problems"]
    assert wikidata.find("Indian Institute of Technology Bombay", "Mumbai")["status"] == "ok"


@LIVE
def test_live_mcc_round1_pdf():
    r = mcc.read("https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2025/08/20250813289226788.pdf", course="MBBS", college="AIIMS, New Delhi")
    assert r["status"] == "ok" and r["closing_ranks"]
