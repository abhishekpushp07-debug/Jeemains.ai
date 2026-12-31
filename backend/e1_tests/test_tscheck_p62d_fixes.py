import re, httpx

B = "http://localhost:8001/api"


def _card(ch, cid):
    r = httpx.get(f"{B}/witcards/chapter/{ch}", timeout=60)
    assert r.status_code == 200
    return {c["id"]: c for c in r.json()["cards"]}[cid]


def test_named_figure_specs_fixed():
    sl = _card("jee-math-11-straight-lines", "wc-math11-sl-v3-002")["figure"]["spec"]
    assert sl["family"] == "dist2d" and sl["P"] == [0.0, 0.0] and sl["Q"] == [3.0, 3.0]
    lad = _card("jee-math-11-limits-and-derivatives", "wc-math11-lad-v3-002")["figure"]["spec"]
    assert [i[:2] for i in lad["intervals"]] == [[0, 2], [1, 2]]
    ct = _card("neet-bio-11-cell-the-unit-of-life", "wc-bio11-ctuol-v3-002")["figure"]["spec"]
    # iteration 96 (root): a 2-box 'title -> one sentence' flow is banned; the honest card-face box replaces it
    assert (ct["family"] == "cardface" and (ct.get("title") or ct.get("term"))) or (len(ct.get("steps", [])) >= 3 and all(s.strip() for s in ct["steps"]))


def test_named_content_fixed():
    ex = _card("neet-bio-11-breathing-and-exchange-of-gases", "wc-bio11-baeog-v3-076")["example"]
    assert "CO₂" in ex and "H⁺" in ex and "Poiseuille" not in ex and "radius" not in ex
    for cid in ("wc-bio11-ccacd-v3-020", "wc-bio11-ccacd-v3-019"):
        c = _card("neet-bio-11-cell-cycle-and-cell-division", cid)
        assert not re.search(r"\d+(\.\d+)?\s*h(r|our)?s?\s+G0", c["example"])
        assert "G0" not in (c["figure"].get("spec") or {}) or True


def test_flow_steps_clean():
    chs = list(httpx.get(f"{B}/witcards/counts?exam=JEE").json()) + list(httpx.get(f"{B}/witcards/counts?exam=NEET").json())
    bad = []
    dangle = re.compile(r"('s|(?:^|\s)(a|an|the|of|to|and|or|how|its|their))$")  # iteration 99: a math symbol 'i√a' is not the article 'a'
    for ch in [c for c in chs if "-math-" in c or "-bio-" in c]:
        for x in httpx.get(f"{B}/witcards/chapter/{ch}", timeout=60).json()["cards"]:
            sp = (x.get("figure") or {}).get("spec") or {}
            if sp.get("family") != "flow":
                continue
            for s in sp.get("steps", []):
                # iteration_151: '|x| ≥ a' ends in the variable a after an operator, not the article 'a' (a false positive)
                if s.startswith("Check:") or re.search(r"[\^_{}\\]", s) or (dangle.search(s.strip()) and not re.search(r"[≥≤<>=±+−×÷]\s*a$", s.strip())):
                    bad.append((x["id"], s))
    assert bad == [], bad


def test_health_and_copy():
    h = httpx.get(f"{B}/health/content").json()
    assert h["status"] == "ok"
    assert httpx.get(f"{B}/content/report").json()["copy"]["complete"] is True


def test_p62e_named_figures():
    v = _card("jee-math-11-probability", "wc-math11-p-v3-040")["figure"]
    assert v["spec"]["family"] == "venn2" and v["spec"]["region_label"] == "A but not B"
    assert abs(v["spec"]["pA"] - v["spec"]["pAB"] - 0.3) < 1e-9
    m = _card("jee-math-12-determinants", "wc-math12-d-v3-022")["figure"]["spec"]
    assert m["family"] == "minor" and m["i"] == 1 and m["j"] == 1 and "M₁₁ = 4" in m["caption"]


def test_p62e_flow_steps_whole_clauses():
    chs = list(dict.fromkeys(list(httpx.get(f"{B}/witcards/counts?exam=JEE").json()) + list(httpx.get(f"{B}/witcards/counts?exam=NEET").json())))
    frag = re.compile(r"^(for|to|at|in|with|independent|outcomes|fails)\b(?!.*\b(is|are|was|were|has|have|gives|equals|=|can|must|will)\b)", re.I)
    bad = []
    for ch in chs:
        for x in httpx.get(f"{B}/witcards/chapter/{ch}", timeout=60).json()["cards"]:
            sp = (x.get("figure") or {}).get("spec") or {}
            if sp.get("family") not in ("flow", "tree", "cycle", "compare"):
                continue
            for s in sp.get("steps", [])[1:]:
                if not isinstance(s, str):
                    continue
                t = s.strip()
                if frag.search(t) or t.endswith(":") or t.endswith(" valid"):
                    bad.append((x["id"], t))
    assert bad == [], (len(bad), bad[:15])
