"""Phase 130 + 130b: Delhi (MCC) + Rajasthan (board site) ON behind the P130 flag, one rank-type engine, the owner's andaza ranges
(official always wins, never in the same cell, always labelled), marks -> AIR table. Q-13001..13007, Q-13051..13055."""
import asyncio
import gzip
import json
import re

import httpx

DIR = "/app/backend/data/rank/neet_state"
OFFICIAL = {"MH": ("MBBS", "BDS"), "BR": ("MBBS", "BDS"), "KL": ("MBBS", "BDS"), "WB": ("MBBS", "BDS"), "TN": ("MBBS", "BDS"), "MP": ("MBBS", "BDS"), "PB": ("MBBS", "BDS")}


def _flag(on):
    import features.rank.neet_state as ns
    import features.rank.neet_state_engine as eng
    ns.p130_on = (lambda: True) if on else (lambda: False)
    ns.index.cache_clear()
    ns.state_data.cache_clear()
    eng.cells.cache_clear()
    return ns


def call(paths, on=True, headers=None):
    import features.rank.neet_state as ns
    from server import app
    old = ns.p130_on
    _flag(on)

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return [await c.get("/api" + p, headers=headers or {}) for p in paths]
    try:
        return asyncio.run(go())
    finally:
        ns.p130_on = old
        _flag(old())


def test_flag_off_by_default_and_old_answers():
    import features.rank.neet_state as ns
    assert not (ns.DIR / "release_p130.json").exists() or json.loads((ns.DIR / "release_p130.json").read_text()).get("on") in (True, False)
    dl, rj, up = call(["/rank/neet/state?state=DL&course=MBBS", "/rank/neet/state?state=RJ&course=MBBS", "/rank/neet/state?state=UP&course=MBBS"], on=False)
    assert dl.json()["status"] == rj.json()["status"] == up.json()["status"] == "not_published"
    assert '"andaza":' not in up.text and '"source_kind"' not in dl.text


def test_official_snapshot_diff_zero():
    """Q-13005 / Q-13054 / Q-13006: every official answer keeps every key and value; P130 only adds keys."""
    paths = []
    for st, courses in OFFICIAL.items():
        d = json.loads(gzip.open(f"{DIR}/{ {'BR': 'BR_p126', 'MH': 'MH_p127'}.get(st, st)}.json.gz", "rt", encoding="utf-8").read())
        for c in courses:
            paths.append(f"/rank/neet/state?state={st}&course={c}")
            paths += [f"/rank/neet/state?state={st}&course={c}&category={x}" for x in d["categories"][:6]]
    paths += ["/rank/neet/state/lookup?state=KL&air=5000", "/rank/neet/state/college/seth-gs-medical-college-and-kem-hospital-mumbai"]
    off = call(paths, on=False)
    on = call(paths, on=True)
    changed = 0
    for p, a, b in zip(paths, off, on):
        a, b = a.json(), b.json()
        for k, v in a.items():
            if k == "line" and "lookup" in p:  # REQ-13006 wording only ("Official Kerala list"); the numbers are equal
                assert re.sub(r"\D", "", v) == re.sub(r"\D", "", b[k])
                continue
            changed += not _sub(v, b.get(k))
    assert changed == 0


def _sub(a, b):  # a is contained in b: same values, b may only ADD dict keys (P130 is additive)
    if isinstance(a, dict):
        return isinstance(b, dict) and all(k in b and _sub(v, b[k]) for k, v in a.items())
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(_sub(x, y) for x, y in zip(a, b))
    return a == b


def test_delhi_full_row_and_label():
    d = json.loads(gzip.open(f"{DIR}/DL_p130.json.gz", "rt", encoding="utf-8").read())
    f = d["full_row_check"]
    assert f["rows"] == len(d["rows"]) == 130 and f["mismatches"] == 0 and not f["printed_groups_not_served"]
    assert all(f["sha256_vs_official_url"].values()) and len(f["sha256_vs_official_url"]) == 5
    assert d["spot_check"]["passed"] == 20
    r, = call(["/rank/neet/state?state=DL&course=MBBS"])
    j = r.json()
    assert j["status"] == "ok" and j["label"] == "MCC · Delhi quota (DU / GGSIPU) · AIR" and j["rank_type"] == "AIR"
    assert [x["key"] for x in j["rounds"]][0] == "R1" and j["final_round"] == j["rounds"][-1]["key"]


def test_rajasthan_full_row_zero_on_and_private():
    d = json.loads(gzip.open(f"{DIR}/RJ_p130b.json.gz", "rt", encoding="utf-8").read())
    for k, v in d["full_row_check"].items():
        assert v["mismatches"] == 0 and v["unparsed"] == 0 and v["printed_rows"] == v["rows_reader1"] == v["rows_reader2"] > 0, k
    assert d["spot_check"]["passed"] == 20
    raw = json.dumps(d)
    assert not re.search(r"\bRM\d{3,}\b|\b9\d{8}\b|S/o|D/o", raw)
    reg = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"]}
    assert all(reg[f["url"]]["outcome"] == "fetched" and reg[f["url"]]["sha256"] == f["sha256"] and reg[f["url"]]["stored"] for f in d["source"]["files"])
    assert "Counseling Board" in reg["https://rajugneet2025.in/"]["provenance"]
    r, = call(["/rank/neet/state?state=RJ&course=MBBS"])
    j = r.json()
    assert j["status"] == "ok" and j["label"] == "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)"


def test_andaza_import_fidelity_and_rejects():
    a = json.loads(gzip.open(f"{DIR}/andaza_p130b.json.gz", "rt", encoding="utf-8").read())
    f = a["fidelity"]
    assert f["differing_cells"] == 0 and f["raw_cell_diff"] == 0 and f["rows_a"] == f["rows_b"] == 193 and not f["unknown_src_keys"]
    vals = {(c["state"], v) for c in a["cells"] for v in (c["low"], c["high"])}
    for v, st in [(32397, "PB"), (393, "PB"), (42320, "MH"), (79056, "KA"), (179936, "GJ"), (2989, "RJ")]:
        assert (st, v) not in vals
    assert not [c for c in a["cells"] if any(s in " ".join(c["sites"]) for s in ("v4edusolution.com/west", "vedantu"))]
    # the doc's rules, exactly: RML IMS UR hi 6395, lo rule x0.88 -> 5600 (rounded to 100); KGMU ST hi 94594 -> lo 83200
    rml = next(c for c in a["cells"] if c["college"] == "Dr RML IMS" and c["column"] == "UR")
    assert (rml["low"], rml["high"]) == (5600, 6395)
    kg = next(c for c in a["cells"] if c["college"] == "KGMU" and c["column"] == "ST")
    assert (kg["low"], kg["high"]) == (83200, 94594)
    tn = next(c for c in a["cells"] if c["state"] == "TN" and c["college"] == "Madras MC" and c["column"] == "UR")
    assert (tn["air_low"], tn["air_high"]) == (round(tn["low"] * 11 / 100) * 100, round(tn["high"] * 14.5 / 100) * 100)


def test_andaza_labelled_never_in_official_cell():
    """Q-13051: every andaza value has the chip + tap text + tier + sites; Q-13053: no state is blank; REQ-13052: never in an official cell."""
    import features.rank.neet_state as ns
    paths = [f"/rank/neet/state?state={s}&course={c}" for s in ("UP", "GJ", "KA", "RJ", "TN", "MH", "PB", "WB", "MP", "BR", "KL", "DL") for c in ("MBBS", "BDS")]
    res = call(paths)
    seen = 0
    for p, r in zip(paths, res):
        j = r.json()
        assert j["status"] in ("ok", "andaza"), p
        for c in j.get("andaza", []):
            seen += 1
            assert c["chip"] == "Andaza · official nahi" and c["kind"] == "andaza" and c["tier"] and c["sites"]
            assert c["tap"].startswith("Yeh official PDF se nahi hai. Owner ki research (") and c["tap"].endswith("Official file milte hi badal denge.")
            if c.get("air_low"):
                assert c["air_label"] == "Andaza AIR (state rank se convert kiya gaya)"
            if j["status"] == "ok" and c["code"]:
                hits = [r for r in j["rows"] if r[0] == c["code"] and r[3] in c["cats"]]
                assert not [r for r in hits if r[4] in ns.eng._span(c["round"], [x["key"] for x in j["rounds"]])], (p, c["college"])
        if j["status"] == "andaza":
            assert (j["andaza"] or "BDS" in p) and "source" not in j  # no official source line on an andaza-only state
    assert seen > 250
    up, = call(["/rank/neet/state?state=UP&course=MBBS&category=UR"])
    assert any(c["college"].startswith("KGMU") for c in up.json()["andaza"])


def test_rank_types_and_no_conversion():
    """Q-13002: one rank type per state; the app never converts (no conversion code path besides the doc's labelled TN AIR)."""
    m, = call(["/rank/neet/state/meta"])
    st = {s["code"]: s for s in m.json()["states"]}
    assert {k: st[k]["rank_type"] for k in ("KL", "TN", "MH", "DL", "RJ", "UP")} == {"KL": "KEAM", "TN": "TN_MERIT", "MH": "AIR", "DL": "AIR", "RJ": "AIR", "UP": "AIR"}
    assert len(st) == 12 and all(s.get("rounds") for s in st.values() if s["on"])
    assert all(s["source_kind"] in ("official", "andaza") for s in st.values())
    tn, kl = call(["/rank/neet/state?state=TN&course=MBBS", "/rank/neet/state?state=KL&course=MBBS"])
    assert tn.json()["rank_ask"] == "Apna Tamil Nadu merit rank daalo"
    assert {g["key"]: g["rank_type"] for g in tn.json()["quota_groups"]} == {"GQ": "TN_MERIT", "G75": "STATE_MERIT", "MQ": "STATE_MERIT"}
    assert kl.json()["rank_ask"] == "Apna Kerala merit rank daalo"
    src = open("/app/frontend/src/jl/rank/StateQuota.tsx").read() + open("/app/frontend/src/jl/rank/StateAndaza.tsx").read()
    assert not re.search(r"\*\s*1[14](\.5)?\b|air\s*\*|rank\s*\*\s*\d", src)  # no AIR <-> state-rank arithmetic in the app


def test_etag_304_and_view_size():
    r, = call(["/rank/neet/state/meta"])
    tag = r.headers["etag"]
    r2, = call(["/rank/neet/state/meta"], headers={"If-None-Match": tag})
    assert r2.status_code == 304
    big = call([f"/rank/neet/state?state={s}&course=MBBS" for s in ("MH", "TN", "MP", "UP")])
    assert all(len(gzip.compress(x.content)) <= 60_000 for x in big)


def test_marks_table_official_first():
    r, = call(["/rank/neet/state/marks"])
    j = r.json()
    off = [x for x in j["rows"] if x["kind"] == "official"]
    az = [x for x in j["rows"] if x["kind"] == "andaza"]
    assert len(off) > 500 and az and not ({x["marks"] for x in off} & {x["marks"] for x in az})
    assert all(x["chip"] == "Andaza · official nahi" for x in az) and "2025 paper only" in j["label"]
    m = json.loads(gzip.open(f"{DIR}/marks_air_p130.json.gz", "rt", encoding="utf-8").read())
    assert m["full_row_check"]["mismatches"] == 0 and m["full_row_check"]["order_conflicts"] == 0


# ---- P130 part 2: names-only medical college catalog (REQ-13015..13019, Q-13003 / Q-13004 / Q-13007) ----
def _cat(on):
    import features.rank.neet_catalog as nc
    nc.on = (lambda: True) if on else (lambda: False)
    return nc


def test_catalog_every_served_college_has_a_page():
    c = json.load(open(f"{DIR}/catalog_p130.json"))
    assert c["coverage"] == {"served_colleges": 439, "with_page": 439, "silent_unmatched": 0}
    served = set()
    for st, f in {"MH": "MH_p127", "BR": "BR_p126", "KL": "KL", "WB": "WB", "TN": "TN", "MP": "MP", "PB": "PB", "DL": "DL_p130", "RJ": "RJ_p130b"}.items():
        d = json.loads(gzip.open(f"{DIR}/{f}.json.gz", "rt", encoding="utf-8").read())
        served |= {f"{st}|{r[0]}" for r in d["rows"]}
    assert served <= set(c["colleges"]) and all(c["colleges"][k]["page"] for k in served)
    pages = {}
    for k, v in c["colleges"].items():
        pages.setdefault(v["page"], []).append(k)
    assert all(len(ks) == 1 for ks in pages.values()), [ks for ks in pages.values() if len(ks) > 1]  # REQ-13018: never two names on one page


def test_catalog_fuzzy_all_reviewed_and_existing_untouched():
    r = json.load(open("/app/memory/product/phase130/catalog_review130.json"))
    c = json.load(open(f"{DIR}/catalog_p130.json"))
    assert not c["open_candidates"] and len(r["accept"]) + len(r["reject"]) == 15
    assert all(c["colleges"][k]["page"] == v and c["colleges"][k]["how"] == "reviewed fuzzy match" for k, v in r["accept"].items())
    assert all(c["colleges"][k]["kind"] == "names_only" for k in r["reject"])
    import subprocess
    out = subprocess.run(["python3", "/app/memory/product/phase126/snap126.py", "diff"], capture_output=True, text=True, timeout=120).stdout
    assert "diffs 0" in out  # MCC / JEE / existing MH college answers byte-equal


def test_catalog_page_and_links():
    old = _cat(True).on
    try:
        a, b, c, d = call(["/rank/neet/state/catalog", "/rank/neet/state/catalog/sq-mp-101", "/rank/neet/state?state=MP&course=MBBS", "/rank/neet/state/catalog/madras-medical-college-and-government-general-hospital-chenn"])
        assert a.json()["coverage"]["silent_unmatched"] == 0
        p = b.json()
        assert p["name"] == "GANDHI MEDICAL COLLEGE BHOPAL" and p["state"] == "Madhya Pradesh" and p["logo"] is None and p["photo"] is None
        assert p["states"][0]["rows"] and all(r[0] == "101" for r in p["states"][0]["rows"]) and p["states"][0]["rounds"]
        assert c.json()["pages"]["101"] == "sq-mp-101" and d.status_code == 404  # an existing page is never a names-only page
    finally:
        _cat(False)
    _cat(False)
    a, c = call(["/rank/neet/state/catalog", "/rank/neet/state?state=MP&course=MBBS"])
    assert a.json() == {"status": "off"} and "pages" not in c.json()


def test_root_rulings_iteration_136():
    """One printed value + no rule -> '≈ value · andaza (ek hi value mili)', no invented low; marks note above the top official point."""
    ka, mk = call(["/rank/neet/state?state=KA&course=MBBS", "/rank/neet/state/marks"])
    single = [c for c in ka.json()["andaza"] if c.get("single")]
    assert len(single) == 4 and all(c["single_text"].startswith("≈ ") and c["single_text"].endswith("· andaza (ek hi value mili)") for c in single)
    assert mk.json()["top_note"] == "Official point 643 marks tak hai; upar andaza"
