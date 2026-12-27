# Phase 31: Colleges pipeline (REQ-800..805, Q-270..275). Base list, checker (>= 30 seeded bad-file kinds), importer
# (ChatGPT-style good files, versions kept, nothing deleted), cut offs = the Rank tools' answers (300 picks), read API.
# Importer / checker tests run in a scratch database; the read-API tests use the public URL.
import asyncio
import copy
import gzip
import hashlib
import json
import os
import random
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

from core.config import MONGO_URL
from features.colleges import base as cb
from features.colleges import importer as im
from features.colleges.check import SECTIONS, parse_text
from features.colleges.router import build_index, college_doc
from features.rank import comedk as ck
from features.rank import jee_seats as rp
from features.rank import x_seats as xs

load_dotenv('/app/frontend/.env')
API = 'http://localhost:8001/api'  # P116 triage (env): its bulk loop (hundreds of GETs) tripped the public edge's bot check / 429 in parallel runs; same server
HERE = Path(__file__).parent / "fixtures" / "colleges"
S = requests.Session()
SCRATCH = "witcards_p31_scratch" + os.environ.get("PYTEST_XDIST_WORKER", "")  # P116: one per xdist worker


def run(fn):
    """Runs fn(db) on a fresh scratch database holding the base list."""
    async def go():
        cl = AsyncIOMotorClient(MONGO_URL)
        db = cl[SCRATCH]
        for c in ("colleges", "college_sections", "college_imports"):
            await db.drop_collection(c)
        await db["colleges"].insert_many([dict(r) for r in cb.load()])
        await im.ensure_indexes(db)
        try:
            return await fn(db)
        finally:
            cl.close()
    return asyncio.run(go())


# ---------- REQ-800 / Q-270: the base list ----------
def test_base_list_one_row_per_institute():
    rows = cb.load()
    assert len({r["id"] for r in rows}) == len(rows) == 379
    per = {e: sum(e in r["exams"] for r in rows) for e in cb.EXAMS}
    assert per == {"jee": 115, "adv": 24, "wb": 87, "comedk": 151, "bitsat": 3}
    multi = [r for r in rows if len(r["exams"]) > 1]
    assert [(r["id"], r["exams"]) for r in multi] == [("gkciet-malda", ["jee", "wb"])]
    # no two rows could be the same institute: rows that share a match key never share... (they would have been merged)
    seen = {}
    for r in rows:
        for k in cb.match_keys(r["name"], r["short"], r["city"]):
            if k in seen and seen[k] != r["id"]:
                other = next(x for x in rows if x["id"] == seen[k])
                assert set(other["exams"]) & set(r["exams"]), (r["id"], other["id"])  # only twins inside one exam's own list
            seen.setdefault(k, r["id"])
    for r in rows:
        assert r["type"] in cb.TYPES and r["stream"] == "engineering" and r["state"] and (r["city"] or r["note"]) and r["sources"]
        assert sorted(r["exams"]) == sorted(r["rank_ids"])


def test_every_rank_link_resolves_and_types_follow_rank_data():
    adv = {str(c["id"]): c for c in xs.exam_of("adv").meta()["colleges"]}
    wb = {str(c["id"]): c for c in xs.exam_of("wb").meta()["colleges"]}
    for r in cb.load():
        for e, ref in r["rank_ids"].items():
            if e == "jee":
                src = rp.INST[int(ref)]
                assert cb.KIND[src["type"]] == r["type"] or len(r["exams"]) > 1
            elif e == "adv":
                assert cb.KIND[adv[ref]["kind"]] == r["type"]
            elif e == "wb":
                assert ref in wb
            elif e == "comedk":
                assert ref in ck.INFO and r["type"] == "Private"
            else:
                assert ref in ("Pilani", "Goa", "Hyderabad") and r["type"] == "BITS"
    by = {r["id"]: r for r in cb.load()}
    assert by["iisc-bengaluru"]["type"] == "Deemed" and by["nit-trichy"]["rank_ids"] == {"jee": "25"}
    assert by["iit-bombay"]["rank_ids"]["adv"] and by["bits-pilani"]["state"] == "Rajasthan"


def test_export_checksummed_stable_and_in_bundle():
    body = cb.OUT.read_bytes()
    assert hashlib.sha256(body).hexdigest() == (cb.OUT.parent / "base_v1.sha256").read_text().split()[0]
    assert cb.build() == cb.load()  # stable: rebuilding gives the same ids and rows
    bundle = cb.BACKEND / "data" / "bundle"
    m = json.loads((bundle / "manifest.json").read_text())["collections"]["colleges"]
    raw = gzip.open(bundle / m["file"]).read()
    assert hashlib.sha256(raw).hexdigest() == m["sha256"] and m["count"] == 379 and m["key"] == "id"
    assert json.loads((bundle / "files.json").read_text())["data/colleges/base_v1.json"] == hashlib.sha256(body).hexdigest()


# ---------- REQ-804 / Q-274: read API ----------
def test_index_tiny_etag_and_padded_to_500_is_light():
    r = S.get(f"{API}/colleges/index", timeout=30)
    assert r.status_code == 200 and r.headers["etag"]
    # the preview ingress rewrites Cache-Control on the public URL; the app's own header, straight from the server:
    assert "max-age=300" in requests.get("http://localhost:8001/api/colleges/index", timeout=30).headers["cache-control"]
    d = r.json()
    assert d["count"] == len(d["colleges"]) >= 379
    row = next(c for c in d["colleges"] if c["id"] == "gkciet-malda")
    assert row["exams"] == ["jee", "wb"] and set(row) == {"id", "name", "short", "city", "state", "type", "exams", "nirf", "has_content", "aliases"}
    assert S.get(f"{API}/colleges/index", headers={"If-None-Match": r.headers["etag"]}, timeout=30).status_code == 304
    pad = list(d["colleges"])
    while len(pad) < 500:
        x = dict(random.Random(len(pad)).choice(d["colleges"]))
        x["id"], x["name"] = f"{x['id']}-pad{len(pad)}", f"{x['name']} Extra Campus {len(pad)}"
        pad.append(x)
    size = len(gzip.compress(json.dumps({"v": 1, "count": 500, "colleges": pad}, separators=(",", ":")).encode()))
    print(f"Q-274: index for 500 colleges = {size / 1024:.1f} KB gzipped")
    assert size <= 60 * 1024


def test_detail_cutoffs_and_comedk_fees_from_rank_data():
    t = S.get(f"{API}/colleges/nit-trichy", timeout=60).json()
    assert t["sections"]["cutoffs"]["status"] == "published" and t["sections"]["cutoffs"]["from"] == "rank_data"
    assert set(t["sections"]) == set(SECTIONS)
    rv = S.get(f"{API}/colleges/r-v-college-of-engineering", timeout=60).json()
    fees = rv["sections"]["fees"]
    assert fees["status"] == "published" and fees["data"]["tuition_per_year_inr"] == 322000 and "comedk.org" in fees["data"]["sources"][0]
    for cid in ("iit-delhi", "bits-pilani"):  # colleges with no owner content yet (IIT Bombay is a Phase 31b sample)
        d = S.get(f"{API}/colleges/{cid}", timeout=60).json()
        assert d["sections"]["cutoffs"]["data"]["rows"] and d["sections"]["about"]["status"] == "coming soon"
    assert S.get(f"{API}/colleges/no-such-college", timeout=30).status_code == 404
    assert S.get(f"{API}/openapi.json", timeout=30).status_code == 200


# ---------- Q-273: 300 picks, cut offs == the Rank tools ----------
def _tool_rows(exam, ref, cat):
    key = lambda r: (r["branch"] + (f" ({r['degree']})" if r.get("degree") else ""), r["path"], r["final"]["label"], r["final"]["close"], r["rank_type"])
    if exam in ("jee", "comedk", "bitsat"):
        body = {"exam": exam, "by": "college", "key": ref, **({"category": cat} if exam == "jee" else {})}
        r = S.post(f"{API}/rank/cutoff", json=body, timeout=60)
        if exam == "comedk" and ref not in ck.BY_COLLEGE:
            assert r.status_code == 404  # no 2026 GM seat: Cut off has nothing either
            return []
    else:
        r = S.post(f"{API}/rank/x/{exam}/college", json={"id": int(ref), "category": cat}, timeout=60)
    assert r.status_code == 200, r.text[:200]
    return sorted(map(key, r.json()["rows"]))


def test_300_picks_cutoffs_equal_rank_tools():
    rng = random.Random(31)
    rows = [r for r in cb.load() if r["rank_ids"]]
    cats = {"jee": ["GEN", "EWS", "OBC-NCL", "SC", "ST"], "comedk": ["GM"], "bitsat": ["All"], "adv": xs.exam_of("adv").categories, "wb": xs.exam_of("wb").categories}
    picks, diffs, n_rows, cache = 0, [], 0, {}
    while picks < 300:
        c = rng.choice(rows)
        exam = rng.choice(list(c["rank_ids"]))
        cat = rng.choice(cats[exam])
        if c["id"] not in cache:
            cache[c["id"]] = S.get(f"{API}/colleges/{c['id']}", timeout=60).json()["sections"]["cutoffs"]["data"]["rows"]
        label = {"jee": "JEE Main", "adv": "JEE Advanced", "wb": "WBJEE", "comedk": "COMEDK", "bitsat": "BITSAT"}[exam]
        mine = sorted((r["branch"], r["path"], r["round"], r.get("closing_rank", r.get("closing_score")), r["rank_type"])
                      for r in cache[c["id"]] if r["exam"] == label and r["category"] == cat)
        want = _tool_rows(exam, c["rank_ids"][exam], cat)
        if mine != want:
            diffs.append((c["id"], exam, cat, len(mine), len(want)))
        n_rows += len(want)
        picks += 1
    print(f"Q-273: 300 picks, {n_rows} branch rows compared, {len(diffs)} differences")
    assert diffs == [] and n_rows > 1500


# ---------- REQ-801 / Q-272: good ChatGPT files import ----------
def test_good_chatgpt_file_imports_all_three():
    async def go(db):
        rep = await im.import_text(db, (HERE / "good_chatgpt_three.md").read_text(), "good_chatgpt_three.md")
        assert rep["problems"] == [] and [c["action"] for c in rep["colleges"]] == ["matched", "created", "created"]
        assert all(not c["errors"] for c in rep["colleges"])
        trichy = await college_doc(db, "nit-trichy")
        s = trichy["sections"]
        assert s["about"]["status"] == s["fees"]["status"] == s["placements"]["status"] == s["rankings"]["status"] == "published"
        assert s["fees"]["data"]["tuition_per_year_inr"] == 125000 and s["fees"]["data"]["hostel_mess_per_year_inr"] == 45000
        assert s["fees"]["data"]["one_time_admission_inr"] == "Not available"
        assert s["placements"]["data"]["median_lpa"] == 14.5 and s["placements"]["data"]["percent_placed"] == 88
        assert s["rankings"]["data"]["NIRF"] == {"rank": 9, "year": 2025} and s["rankings"]["data"]["QS World"]["rank"] == "Not available"
        assert s["cutoffs"]["from"] == "rank_data"  # Rank data wins over any owner rows
        vit = await college_doc(db, "vit-vellore")
        assert vit["type"] == "Deemed" and vit["sections"]["cutoffs"]["from"] == "owner"
        assert vit["sections"]["cutoffs"]["data"]["rows"][0]["closing_rank"] == 8000 and "“" not in vit["sections"]["about"]["data"]["summary"]
        srm = await college_doc(db, "srmist-kattankulathur")
        assert srm["sections"]["fees"]["data"]["tuition_per_year_inr"] == 250000 and srm["sections"]["placements"]["status"] == "coming soon"
        idx = {c["id"]: c for c in await build_index(db)}
        assert idx["nit-trichy"]["has_content"] and idx["nit-trichy"]["nirf"] == 9 and not idx["iit-bombay"]["has_content"]
        assert "live ho gaya" in im.words(rep)
    run(go)


def test_plain_json_array_with_chatgpt_habits():
    txt = '[{“format”: “college.v1”, “name”: “PSG College of Technology”, “short_name”: “PSG Tech”, “city”: “Coimbatore”, “state”: “Tamil Nadu”,' \
          ' “type”: “Private”, “updated”: “2026-12-01”, “sections”: {“scholarships”: {“points”: [“Merit scholarship”, “Need-based aid”, “Alumni scholarship”,],' \
          ' “sources”: [“https://www.psgtech.edu/”],},},},]'
    async def go(db):
        rep = await im.import_text(db, txt, "psg.json")
        assert rep["colleges"][0]["sections"]["scholarships"]["status"] == "published"
    run(go)


def test_rankings_not_ranked_is_kept_apart_from_not_found():
    """Phase 32 fix: an explicit "Not ranked" is stored as such; "Not found" stays "Not available" (shown as "—")."""
    from features.colleges.check import check_college
    c = {"format": "college.v1", "name": "PSG College of Technology", "short_name": "PSG Tech", "city": "Coimbatore", "state": "Tamil Nadu",
         "type": "Private", "updated": "2026-12-01", "sections": {"rankings": {"NIRF": {"rank": 63, "year": 2025}, "India Today": {"rank": "Not ranked", "year": "Not found"},
                                                                            "QS World": {"rank": "Not found", "year": "Not found"}, "sources": ["https://www.nirfindia.org/"]}}}
    r = check_college(c)["sections"]["rankings"]
    assert r["data"]["India Today"] == {"rank": "Not ranked", "year": None}
    assert r["data"]["QS World"] == {"rank": "Not available", "year": None}


# ---------- JRN-394: re-import keeps versions, never deletes ----------
def test_reimport_new_version_old_kept_nothing_deleted():
    async def go(db):
        txt = (HERE / "good_chatgpt_three.md").read_text()
        await im.import_text(db, txt, "v1.md")
        again = await im.import_text(db, txt, "v1-again.md")
        assert again["colleges"][0]["sections"]["fees"]["status"] == "unchanged"
        fixed = txt.replace("₹1,25,000", "₹1,30,000")
        rep = await im.import_text(db, fixed, "v2.md")
        assert rep["colleges"][0]["sections"]["fees"]["status"] == "published"
        vs = [v async for v in db["college_sections"].find({"college_id": "nit-trichy", "section": "fees"}).sort("version", 1)]
        assert [(v["version"], v["live"], v["data"]["tuition_per_year_inr"]) for v in vs] == [(1, False, 125000), (2, True, 130000)]
        n = await db["college_sections"].count_documents({})
        broken = fixed.replace("₹1,30,000", "1-2 lakh")  # a worse file later: the good live version stays
        await im.import_text(db, broken, "v3.md")
        assert (await college_doc(db, "nit-trichy"))["sections"]["fees"]["data"]["tuition_per_year_inr"] == 130000
        assert await db["college_sections"].count_documents({}) == n and await db["colleges"].count_documents({}) == 379 + 2
    run(go)


# ---------- REQ-802 / Q-271: >= 30 seeded bad-file kinds ----------
GOOD = {
    "format": "college.v1", "name": "Amrita Vishwa Vidyapeetham", "short_name": "Amrita Coimbatore", "city": "Coimbatore", "state": "Tamil Nadu",
    "type": "Deemed", "updated": "2026-12-01",
    "sections": {
        "about": {"summary": "A private deemed university with a large engineering school in Coimbatore.", "points": ["Engineering school since 1994", "Residential campus", "Admission through AEEE"],
                  "facts": {"Established": 1994, "Campus size": "400 acres"}, "sources": ["https://www.amrita.edu/about/"]},
        "rankings": {"NIRF": {"rank": 19, "year": 2025}, "India Today": {"rank": "Not found", "year": "Not found"}, "QS World": {"rank": "Not found", "year": "Not found"},
                     "sources": ["https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"]},
        "admission": {"summary": "B.Tech admission is through the AEEE entrance test.", "points": ["Register online", "Take AEEE", "Join counselling"], "exams": ["AEEE"], "sources": ["https://www.amrita.edu/admissions/"]},
        "fees": {"tuition_per_year_inr": "₹3,00,000", "hostel_mess_per_year_inr": "₹90,000", "one_time_admission_inr": "Not found", "year": 2025, "sources": ["https://www.amrita.edu/admissions/fees/"]},
        "cutoffs": {"summary": "AEEE closing ranks 2025.", "rows": [{"exam": "AEEE", "branch": "CSE", "category": "General", "closing_rank": 3500, "year": 2025}], "sources": ["https://www.amrita.edu/admissions/"]},
        "courses": {"summary": "B.Tech in about 15 branches.", "points": ["Computer Science", "Electronics", "Mechanical"], "sources": ["https://www.amrita.edu/programs/"]},
        "placements": {"median_lpa": "7 LPA", "highest_lpa": "40 LPA", "percent_placed": 85, "top_recruiters": ["TCS", "Infosys"], "year": 2025, "sources": ["https://www.amrita.edu/placements/"]},
        "campus_life": {"summary": "Busy campus with clubs and an annual fest.", "points": ["Hostels on campus", "Many clubs", "Annual fest Anokha"], "sources": ["https://www.amrita.edu/campus-life/"]},
        "scholarships": {"points": ["Merit scholarship", "Need-based aid", "Sports quota"], "sources": ["https://www.amrita.edu/scholarships/"]},
        "special": {"summary": "Known for research centres.", "points": ["Strong research labs", "Hospital on campus group", "Many international tie-ups"], "sources": ["https://www.amrita.edu/research/"]},
    },
}
LONG = "x" * 0 + "Very long text. " * 30


def _set(path, value):
    def f(c):
        d = c
        for k in path[:-1]:
            d = d[k]
        if value is _DEL:
            d.pop(path[-1], None)
        else:
            d[path[-1]] = value
    return f


_DEL = object()
S_ = ("sections",)
# (kind, change, where it must be caught: "file" | "college" | section name)
BAD = [
    ("wrong format", _set(("format",), "college.v2"), "college"),
    ("no name", _set(("name",), _DEL), "college"),
    ("no city", _set(("city",), ""), "college"),
    ("unknown type", _set(("type",), "University"), "college"),
    ("bad updated date", _set(("updated",), "10/12/2026"), "college"),
    ("future updated date", _set(("updated",), "2099-01-01"), "college"),
    ("sections not an object", _set(("sections",), ["about"]), "college"),
    ("type differs from our list", None, "college"),
    ("ambiguous college", None, "college"),
    ("broken JSON", None, "file"),
    ("unknown section", _set(S_ + ("hostel",), {"summary": "x", "sources": ["https://a.in/"]}), "hostel"),
    ("a 4th ranking", _set(S_ + ("rankings", "Times"), {"rank": 5, "year": 2025}), "rankings"),
    ("ranking without year", _set(S_ + ("rankings", "NIRF"), {"rank": 19}), "rankings"),
    ("ranking year too old", _set(S_ + ("rankings", "NIRF"), {"rank": 19, "year": 2009}), "rankings"),
    ("ranking zero", _set(S_ + ("rankings", "NIRF"), {"rank": 0, "year": 2025}), "rankings"),
    ("ranking 'approx'", _set(S_ + ("rankings", "NIRF"), {"rank": "approx 20", "year": 2025}), "rankings"),
    ("fee range", _set(S_ + ("fees", "tuition_per_year_inr"), "1-2 lakh"), "fees"),
    ("fee per semester", _set(S_ + ("fees", "tuition_per_year_inr"), "₹1,50,000 per semester"), "fees"),
    ("fee without year", _set(S_ + ("fees", "year"), _DEL), "fees"),
    ("fee without source", _set(S_ + ("fees", "sources"), []), "fees"),
    ("fee too big", _set(S_ + ("fees", "tuition_per_year_inr"), 90_000_000), "fees"),
    ("fee negative", _set(S_ + ("fees", "hostel_mess_per_year_inr"), "-5000"), "fees"),
    ("fee in dollars", _set(S_ + ("fees", "tuition_per_year_inr"), "$4000"), "fees"),
    ("median above highest", _set(S_ + ("placements", "median_lpa"), "50 LPA"), "placements"),
    ("percent placed 140", _set(S_ + ("placements", "percent_placed"), 140), "placements"),
    ("package range", _set(S_ + ("placements", "median_lpa"), "6-8 LPA"), "placements"),
    ("placements without year", _set(S_ + ("placements", "year"), "Not found"), "placements"),
    ("cut-off rank not a number", _set(S_ + ("cutoffs", "rows"), [{"exam": "AEEE", "branch": "CSE", "category": "General", "closing_rank": "top 5%", "year": 2025}]), "cutoffs"),
    ("cut-off without year", _set(S_ + ("cutoffs", "rows"), [{"exam": "AEEE", "branch": "CSE", "category": "General", "closing_rank": 3500}]), "cutoffs"),
    ("summary too long", _set(S_ + ("about", "summary"), LONG), "about"),
    ("too few points", _set(S_ + ("courses", "points"), ["Only one"]), "courses"),
    ("too many points", _set(S_ + ("courses", "points"), [f"Branch {i}" for i in range(10)]), "courses"),
    ("duplicate points", _set(S_ + ("campus_life", "points"), ["Hostels", "hostels", "Clubs"]), "campus_life"),
    ("empty point", _set(S_ + ("campus_life", "points"), ["Hostels", "", "Clubs"]), "campus_life"),
    ("lorem ipsum", _set(S_ + ("special", "summary"), "Lorem ipsum dolor sit amet."), "special"),
    ("AI disclaimer", _set(S_ + ("special", "summary"), "As an AI language model, I cannot verify this."), "special"),
    ("cannot browse", _set(S_ + ("admission", "summary"), "I cannot browse the internet, but admission is usually by exam."), "admission"),
    ("TBD", _set(S_ + ("admission", "points"), ["Register online", "TBD", "Join counselling"]), "admission"),
    ("link without http", _set(S_ + ("scholarships", "sources"), ["www.amrita.edu/scholarships"]), "scholarships"),
    ("ftp link", _set(S_ + ("scholarships", "sources"), ["ftp://amrita.edu/s.pdf"]), "scholarships"),
    ("example.com link", _set(S_ + ("courses", "sources"), ["https://example.com/courses"]), "courses"),
    ("section without any source", _set(S_ + ("about", "sources"), _DEL), "about"),
    ("established in the future", _set(S_ + ("about", "facts", "Established"), 2090), "about"),
    ("insert-here placeholder", _set(S_ + ("special", "points"), ["[Insert achievement]", "Labs", "Tie-ups"]), "special"),
]


def test_seeded_bad_files_are_all_caught():
    assert len(BAD) >= 30
    out = HERE / "bad"
    out.mkdir(exist_ok=True)

    async def go(db):
        caught, lines = 0, []
        for i, (kind, change, where) in enumerate(BAD, 1):
            c = copy.deepcopy(GOOD)
            if kind == "type differs from our list":
                c.update({"name": "National Institute of Technology, Tiruchirappalli", "short_name": "NIT Trichy", "city": "Tiruchirappalli", "type": "Private"})
            elif kind == "ambiguous college":
                await db["colleges"].insert_many([{**cb.load()[0], "id": f"twin-{n}", "name": "Twin Engineering College", "short": "Twin EC", "city": "Salem"} for n in (1, 2)])
                c.update({"name": "Twin Engineering College", "short_name": "Twin EC", "city": "Salem", "type": cb.load()[0]["type"]})
            elif change:
                change(c)
            text = "```json\n" + json.dumps(c, ensure_ascii=False, indent=1) + "\n```"
            if kind == "broken JSON":
                text = text.replace('"sections": {', '"sections": {{', 1)
            (out / f"{i:02d}_{kind.replace(' ', '_').replace('/', '_')}.md").write_text(text)
            rep = await im.import_text(db, text, f"bad_{i:02d}.md")
            if where == "file":
                ok = bool(rep["problems"]) and not rep["colleges"]
            elif where == "college":
                ok = rep["colleges"][0]["action"] == "skipped" and rep["colleges"][0]["errors"]
            else:
                secs = rep["colleges"][0]["sections"]
                ok = secs[where]["status"] == "coming soon" and secs[where]["reason"]
                ok = ok and all(s["status"] in ("published", "unchanged") for n, s in secs.items() if n != where)  # the good sections still publish
                cid = rep["colleges"][0]["college_id"]
                live = await db["college_sections"].find_one({"college_id": cid, "section": where, "live": True})
                ok = ok and (live is None or live["file"] != f"bad_{i:02d}.md")  # the bad value never went live
            caught += bool(ok)
            lines.append(f"{'CAUGHT' if ok else 'MISSED'} {kind}")
        print("Q-271:", f"{caught}/{len(BAD)} seeded bad kinds caught")
        assert caught == len(BAD), [l for l in lines if l.startswith("MISSED")]
    run(go)


def test_parse_several_blocks_and_objects():
    found, problems = parse_text("intro\n```json\n{\"a\": 1}\n{\"b\": 2}\n```\ntext\n```\n[{\"c\": 3},]\n```")
    assert found == [{"a": 1}, {"b": 2}, {"c": 3}] and problems == []
    assert parse_text("no json here at all")[1]


def test_cli_check_only_changes_nothing():
    import subprocess
    before = S.get(f"{API}/colleges/index", timeout=30).headers["etag"]
    p = subprocess.run(["python", "-m", "features.colleges.importer", "--check", str(HERE / "good_chatgpt_three.md")], cwd="/app/backend",
                       capture_output=True, text=True, timeout=120)
    assert p.returncode == 0 and "sirf check" in p.stdout and "theek hai" in p.stdout, p.stdout + p.stderr
    assert S.get(f"{API}/colleges/index", timeout=30).headers["etag"] == before
    assert "colleges/import" not in json.dumps(S.get(f"{API}/openapi.json", timeout=30).json()["paths"])  # never a public route
