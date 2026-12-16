"""Phase 53: the photo city rule (gazetteer), shared-name photos, medical multi-word search, NMC seats, batch 51-75."""
import json
import os
import re
import subprocess
from pathlib import Path

import requests

from features.colleges.research import gazetteer as g, medical_photos as mp

API = "http://localhost:8001/api/colleges"
DATA = Path(__file__).resolve().parents[1] / "data" / "colleges"
W = lambda n, c, s="": {"name": n, "city": c, "short": s}  # noqa: E731


def test_gazetteer_variants_and_states():
    assert g.same("Ahmadabad", "Ahmedabad") and g.same("Mangalore", "Mangaluru") and g.same("Bangalore", "Bengaluru")
    assert not g.same("Chandigarh", "Kollam")
    assert g.places_in("AIIMS Bhubaneswar, Odisha") == {"bhubaneswar"}  # a state is not another city


def test_city_rule_rejects_other_city_and_shared_names():
    assert mp.city_rule(W("Government Medical College and Hospital", "Chandigarh", "GMCH"), "File:Govt. Medical College Hospital Parippally, Kollam.jpg", "", False)
    assert mp.city_rule(W("B.J. Medical College", "Ahmadabad"), "File:B J Medical College, Pune.jpg", "", False)
    assert mp.city_rule(W("Jawaharlal Nehru Medical College", "Belagavi"), "File:Jawaharlal Nehru Medical College, Ajmer.jpg", "", False)
    assert mp.city_rule(W("Aligarh Muslim University", "Aligarh", "AMU"), "File:AMU City School.jpg", "", False)
    # a shared name needs its own city (or its own Commons category)
    assert mp.city_rule(W("B.J. Medical College", "Ahmadabad"), "File:BJ Medical College main.jpg", "", False)
    assert mp.city_rule(W("B.J. Medical College", "Ahmadabad"), "File:BJ Medical College Ahmedabad main.jpg", "", False) is None
    assert mp.city_rule(W("B.J. Medical College", "Ahmadabad"), "File:BJ Medical College main.jpg", "", True) is None
    assert mp.generic(W("All India Institute of Medical Sciences, Patna", "Patna", "AIIMS Patna"))


def test_no_live_medical_photo_names_another_city():
    rows = requests.get(f"{API}/index", params={"stream": "medical"}, timeout=60).json()
    rows = rows if isinstance(rows, list) else rows.get("colleges") or rows.get("rows")
    for c in rows:
        if not c.get("has_content") or c["id"].startswith("test-"):
            continue
        r = requests.get(f"{API}/{c['id']}/section/campus", timeout=60)
        if r.status_code != 200 or not (r.json().get("data") or {}).get("lead"):
            continue
        for t in r.json()["data"]["lead"]:
            cap = " ".join(str(t.get(k) or "") for k in ("title", "headline", "caption"))
            other = g.places_in(cap) - set(g.own_names(c["city"])) - g.places_in(f"{c['name']} {c['short']}")
            assert not other, (c["id"], cap, other)


def test_medical_search_short_name_and_city():
    idx = requests.get(f"{API}/index", params={"stream": "medical"}, timeout=60).json()
    f = Path("/tmp/med53_idx.json")
    f.write_text(json.dumps(idx))
    js = """import fs from "fs"; const { rank } = await import("/app/frontend/src/colleges/search.ts");
const d = JSON.parse(fs.readFileSync("/tmp/med53_idx.json")); const rows = Array.isArray(d) ? d : d.colleges || d.rows;
console.log(JSON.stringify(Object.fromEntries(["GMCH Chandigarh", "BJ Ahmedabad", "KMC Mangalore"].map((q) => [q, rank(rows, q).map((c) => c.id)]))));"""
    out = subprocess.run(["node", "--experimental-strip-types", "--input-type=module", "-e", js], capture_output=True, text=True, timeout=60, env={**os.environ})
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert got["GMCH Chandigarh"][:1] == ["govt-medical-college-and-hospital-chandigarh"]
    assert got["BJ Ahmedabad"][:1] == ["b-j-medical-college-ahmadabad"]
    assert got["KMC Mangalore"][:1] == ["kasturba-medical-college-mangalore-mangaluru"]


def test_nmc_seats_quotes_and_courses():
    d = json.loads((DATA / "neet" / "nmc_seats.json").read_text())["colleges"]
    assert len(d) >= 10
    for cid, e in d.items():
        assert re.search(rf"{re.escape(e['code'])} .+ {e['seats']}$", e["quote"]), cid
        s = requests.get(f"{API}/{cid}/section/courses", timeout=60).json()
        if s.get("from") != "official":  # the college has its own Courses section (NIRF): the NMC Seats section is only a fallback
            continue
        assert f"{e['seats']:,} MBBS seats" in s["data"]["lead"][0]["headline"]


def test_batch_51_75_imported():
    rows = requests.get(f"{API}/index", params={"stream": "medical"}, timeout=60).json()
    rows = rows if isinstance(rows, list) else rows.get("colleges") or rows.get("rows")
    assert len([c for c in rows if 51 <= (c.get("list_pos") or 0) <= 75 and c.get("has_content")]) >= 18
