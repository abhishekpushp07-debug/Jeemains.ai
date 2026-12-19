"""Phase 62 retest (iteration 100): RH dedup, app dedup, markup, lab units, Evolution/ITF."""
import re
import httpx

B = "http://localhost:8001/api/witcards"
SPLIT = re.compile(r"(?:^|[.!?]\s)0?\d{2,4} (?:mol|cm|rad|is|always|m =|A,|\+)")  # e.g. '. 0003 mol', '. 620 cm is'


def _ch(c):
    r = httpx.get(f"{B}/chapter/{c}", timeout=60)
    assert r.status_code == 200
    return {x["id"]: x for x in r.json()["cards"]}


def _split_fragments(ex):
    # a sentence that starts with the tail of a decimal, e.g. "...3.620 cm. 620 cm is positive"
    return [m.group(0) for m in re.finditer(r"\. (\d{2,4})(?= (?:mol|cm|rad|is|always|\+|m =|A,))", ex or "")]


def test_rh_no_restated_facts():
    c = _ch("neet-bio-12-reproductive-health")
    assert len(c) == 101  # iteration 101: the strict main-fact passes retired 3 more RH duplicates
    blob = " ".join((x["title"] + x["gist"] + x["core"]).lower() for x in c.values())
    assert "surroga" not in blob
    assert "into the vagina" in c["wc-bio12-rh-v3-028"]["core"] and "into the uterus" in c["wc-bio12-rh-v3-028"]["core"]
    ret = ["wc-bio12-rh-v3-0" + s for s in "24 41 49 17 50 68 25 61 42 21 46 54 51".split()]
    m = httpx.post(f"{B}/resolve", json={"ids": ret}).json()["map"]
    assert set(m) == set(ret) and all(v in c for v in m.values()), m
    zift_threshold = [i for i, x in c.items() if "8 blastomere" in (x["title"] + x["gist"]).lower() or "≤ 8 blastomeres" in x["gist"]]
    # rh-030 is the ZIFT-vs-IUT contrast card (distinct fact); one stand-alone threshold card allowed
    assert len([i for i in zift_threshold if " vs " not in c[i]["title"]]) <= 1, zift_threshold


def test_app_dedup_and_lom02():
    srfp = _ch("neet-bio-12-sexual-reproduction-in-flowering-plants")
    dup = {"wc-bio12-srifp-v3-072", "wc-bio12-srifp-v3-094"} <= set(srfp)
    ew = _ch("neet-phy-12-electromagnetic-waves")
    dup2 = {"wc-phy12-ew-v3-025", "wc-phy12-ew-v3-030"} <= set(ew)
    lom = _ch("jee-phy-11-laws-of-motion")
    # root (iteration 100): lom-02 is retired into lom-v3-027, which teaches variable mass (F = m dv/dt + v dm/dt)
    m = httpx.post(f"{B}/resolve", json={"ids": ["wc-phy11-lom-02"]}).json()["map"]
    l2_ok = "wc-phy11-lom-02" not in lom and m.get("wc-phy11-lom-02") == "wc-phy11-lom-v3-027" and "dm/dt" in lom["wc-phy11-lom-v3-027"]["core"]
    assert not dup and not dup2 and l2_ok, {"srfp_072_094_both_live": dup, "ew_025_030_both_live": dup2, "lom02_resolves_to_variable_mass_card": l2_ok}


def test_markup_named_cards():
    s = _ch("jee-math-11-statistics")["wc-math11-s-v3-026"]
    assert "2.67 < 3.33" in s["example"]
    bad = {}
    tf = _ch("jee-math-11-trigonometric-functions")["wc-math11-tf-v3-012"]
    if "40" not in str(tf["figure"].get("spec")):
        bad["tf-012"] = tf["figure"]["spec"]
    m = _ch("jee-math-12-matrices")["wc-math12-m-v3-032"]
    if "k(AB)" not in str(m["figure"].get("spec")) + m["gist"]:
        bad["m-032"] = m["figure"]["spec"]
    p = _ch("jee-math-12-probability")["wc-math12-p-v3-015"]
    if "P(E ∩ F)" not in str(p["figure"].get("spec")) + p["gist"] + p["example"]:
        bad["p-015"] = p["figure"]["spec"]
    assert bad == {}, bad


def test_neet_plus_no_invented_numbers():
    c = _ch("neet-bio-11-structural-organisation-in-animals")
    # 63 drafted (incl. the iteration-103 second pass); soia-135, -141, -118 retired (beyond old 7.1) and -144/-146/-147 fact-level
    # duplicates; the iteration-100 grounding retirements were restored (iteration 102). Source-3 PYQ cards are counted separately.
    assert sum(1 for x in c.values() if x.get("beyond_ncert") and "-pyq-" not in x["id"]) == 57  # source-3 PYQ cards counted separately
    for i in ["wc-bio11-soia-v3-121", "wc-bio11-soia-v3-086"]:
        x = c[i]
        assert not re.search(r"\d", (x.get("example") or "") + x["gist"]), i
        assert "pre-2023" in x["source_line"]


def test_lab_units_source_and_fragments():
    pc = _ch("jee-chem-12-principles-related-to-practical-chemistry")
    es = _ch("jee-phy-12-experimental-skills")
    src = re.compile(r"NCERT (Chemistry|Physics) Lab Manual.*Class X?I+.*(Exp|Activity) ")
    for d in (pc, es):
        for x in d.values():
            assert src.search(x.get("source_line") or ""), x["id"]
    m = httpx.post(f"{B}/resolve", json={"ids": ["wc-chem12-prtpc-v3-054"]}).json()["map"]
    assert m.get("wc-chem12-prtpc-v3-054") == "wc-chem12-prtpc-v3-055"
    bad = {}
    for d in (pc, es):
        for i, x in d.items():
            ex = x.get("example") or ""
            if _split_fragments(ex) or re.search(r"\(Ksp ≈ 10⁻\d+ (still|remains)", ex):
                bad[i] = ex[-90:]
    assert bad == {}, bad


def test_evolution_itf_fragments_and_chips():
    bad = {}
    for c in ["neet-bio-12-evolution", "jee-math-12-inverse-trigonometric-functions"]:
        for i, x in _ch(c).items():
            ex = x.get("example") or ""
            if re.search(r"\. \d{2,4}(?= (rad|always|\+))", ex) or ex.rstrip().endswith((" rad.", " always.")) and re.search(r"\. \d{3,4} ", ex):
                bad[i] = ex[-70:]
            chip = ((x.get("figure") or {}).get("spec") or {}).get("chip", "")
            if chip and (chip.endswith(("[0", " open", " the")) or chip.count("[") != chip.count("]")):
                bad[i + ":chip"] = chip
    assert bad == {}, bad


def test_health():
    h = httpx.get("http://localhost:8001/api/health/content", timeout=30).json()
    assert h["status"] == "ok" and h["files_ok"] is True
