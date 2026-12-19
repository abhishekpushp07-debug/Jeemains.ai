"""Phase 62 batches 3+4 + chemistry gold: coverage, mix, text hygiene, figure keys (read-only)."""
import re, collections, httpx

B = "http://localhost:8001/api/witcards"
SECS = {"jee-phy-11-mechanical-properties-of-fluids": ("9", 2, 6, 25),
        "jee-phy-11-thermal-properties-of-matter": ("10", 2, 10, 25),
        "jee-phy-11-thermodynamics": ("11", 2, 11, 15),
        "jee-phy-11-kinetic-theory": ("12", 2, 7, 25),
        "jee-phy-11-oscillations": ("13", 2, 8, 15),
        "jee-phy-11-waves": ("14", 2, 7, 15),
        "jee-phy-12-electric-charges-and-fields": ("1", 2, 14, 15),
        "jee-phy-12-electrostatic-potential-and-capacitance": ("2", 2, 15, 15),
        "jee-phy-12-moving-charges-and-magnetism": ("4", 2, 10, 15),
        "jee-phy-12-magnetism-and-matter": ("5", 2, 5, 25),
        "jee-chem-11-some-basic-concepts-of-chemistry": ("1", 1, 10, 25)}
TEXT = {"flow", "compare", "tree", "timeline"}
FIELDS = ["title", "gist", "core", "example", "shortcut", "insight", "trap"]
LEAK = re.compile(r"no change needed|ᵁ|ᴿᴸ|ⁱ[⁰-⁹]|ḽ|\$|\\[a-zA-Z]|_\{|\^\{", re.I)


def _all():
    counts = httpx.get(f"{B}/counts", params={"exam": "JEE"}, timeout=30).json()
    return {ch: httpx.get(f"{B}/chapter/{ch}", params={"exam": "JEE"}, timeout=60).json()["cards"] for ch in counts}


D = _all()


def test_every_section_covered_and_keys_unique():
    missing = []
    for ch, (n, a, b, _) in SECS.items():
        tags = {m.group(1) for c in D[ch] for m in [re.search(r"(\d+\.\d+)", c["ncert"])] if m}
        missing += [f"{ch}:{n}.{i}" for i in range(a, b + 1) if f"{n}.{i}" not in tags]
    assert missing == []
    keys = collections.Counter(c["figure"]["key"] for cs in D.values() for c in cs if c.get("figure"))
    assert [k for k, v in keys.items() if v > 1] == []


def test_no_text_leaks_app_wide():
    leaks = [(c["id"], f) for cs in D.values() for c in cs for f in FIELDS if LEAK.search(c.get(f) or "")]
    assert leaks == [], leaks


def test_text_family_share_under_caps():
    # superseded (iteration 94): the per-chapter 15 / 25 % caps of the Phase 62 batch 3+4 plan (4th tuple value, kept for the
    # record) were retired by root's iteration-93 decisions - an unmatched or non-visual idea is an honest text box and no card
    # is ever left without a figure. Current intended values: no chapter above 45 % text boxes, every card has a figure.
    TXT = TEXT | {"cycle", "venn", "cardface"}
    over = {}
    for ch in SECS:
        cs = D[ch]
        assert all(c.get("figure") for c in cs), ch
        share = round(100 * sum(c["figure"].get("family") in TXT for c in cs) / len(cs))
        if share > 45:
            over[ch] = share
    assert over == {}, over
