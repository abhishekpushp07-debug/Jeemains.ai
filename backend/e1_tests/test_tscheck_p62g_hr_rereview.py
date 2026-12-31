import re
import httpx

API = "http://localhost:8001/api"
CH = "neet-bio-12-human-reproduction"


def cards():
    r = httpx.get(f"{API}/witcards/chapter/{CH}", timeout=30)
    assert r.status_code == 200
    return {c["id"][-3:]: c for c in r.json()["cards"]}


def test_retired_resolve_to_live():
    cs = cards()
    assert len(cs) >= 130  # iteration_151: later releases add cards (was == 130). iteration 97: 160-162 retired (same structure, another facet)
    dead = ["wc-bio12-hr-v3-%03d" % n for n in (108, 147, 70, 111, 113, 118, 132, 143, 116, 106, 112, 136, 138, 139, 141, 170)]
    m = httpx.post(f"{API}/witcards/resolve", json={"ids": dead}, timeout=30).json()["map"]
    live = {c["id"] for c in cs.values()}
    assert all(m.get(d) in live for d in dead)


def test_no_remaining_duplicate_pairs():
    cs = cards()
    # pairs found by review: same idea taught twice
    pairs = [("008", "161"), ("009", "162"), ("007", "160")]
    still = [p for p in pairs if p[0] in cs and p[1] in cs]
    assert not still, f"duplicate live pairs: {still}"


def test_no_two_box_cardface():
    cs = cards()
    # iteration 97 (root): the card face is now ONE key-fact panel (term + chip + glyph); the old two-box face and 2-box title
    # flows must be gone
    def two_box(c):
        f = c.get("figure") or {}
        sp = f.get("spec") or {}
        if f.get("family") == "cardface":
            return bool(sp.get("line")) or not (sp.get("term") and sp.get("chip"))
        if f.get("family") == "flow":
            st = sp.get("steps") or []
            return len(st) <= 2
        return False
    cf = [k for k, c in cs.items() if two_box(c)]
    assert not cf, f"{len(cf)} two-box title/sentence figures: {cf[:10]}"


def test_hypothetical_examples_labelled():
    cs = cards()
    # iteration 97 (root): a number in an example must be NCERT's (the card's section text) or the example is labelled; Biology
    # hypotheticals were rewritten from NCERT or dropped instead of labelled
    from features.witcards.engine import numfix as F, numgate as N
    secs, whole = N.chapter_texts(CH)
    F.WHOLE[CH] = whole
    bad = [k for k, c in cs.items() if c.get("example") and not re.match(r"Illustrative( example| only)?\s*:", c["example"], re.I)
           and F._bad(dict(c, chapter_id=CH), N.ncert_nums(F._sec(c, secs) or whole)).get("example")]
    assert not bad, f"{len(bad)} numeric examples without the 'Illustrative example:' prefix: {bad[:15]}"


def test_asked_in_links():
    cs = cards()
    assert cs["015"]["asked_in"][0]["label"] == "AIPMT 2010 Prelims"
    assert cs["001"]["asked_in"] and all(re.match(r"(NEET|AIPMT) 20\d\d", a["label"]) for a in cs["001"]["asked_in"])  # iteration_151: the later PYQ relink (source-3) re-pointed 001 to NEET 2025 (was AIPMT 2011 Prelims)
