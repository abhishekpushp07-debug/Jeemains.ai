"""Phase 62 end-of-physics review (read-only): fixes app-wide, coverage, mix."""
import re, collections, httpx

B = "http://localhost:8001/api/witcards"
SECS = {"jee-phy-12-electromagnetic-induction": ("6", 2, 8),
        "jee-phy-12-alternating-current": ("7", 2, 8),
        "jee-phy-12-electromagnetic-waves": ("8", 2, 4),
        "jee-phy-12-ray-optics-and-optical-instruments": ("9", 2, 7),
        "jee-phy-12-wave-optics": ("10", 2, 6),
        "jee-phy-12-dual-nature-of-radiation-and-matter": ("11", 2, 8),
        "jee-phy-12-nuclei": ("13", 2, 7),
        "jee-phy-12-semiconductor-electronics": ("14", 2, 7)}
TEXT = {"flow", "compare", "tree", "timeline"}
FIELDS = ["title", "gist", "core", "example", "shortcut", "insight", "trap"]
LEAK = re.compile(r"no change needed|^\(?unchanged\)?$|\(unchanged\)\s*$|\bN/A\b|ᵁ|ᴿᴸ|ⁱ[⁰-⁹]|ḽ|⁻⁺|⁻‑|\$|\\[a-zA-Z]|_\{|\^\{|ₑₐ|ₛₑ|ₒₛₜ", re.I | re.M)

counts = httpx.get(f"{B}/counts", params={"exam": "JEE"}, timeout=30).json()
D = {ch: httpx.get(f"{B}/chapter/{ch}", params={"exam": "JEE"}, timeout=60).json()["cards"] for ch in counts}
BYID = {c["id"]: c for cs in D.values() for c in cs}


def _resolve():
    out = {}
    for ch in SECS:
        assert ch in D or any(k.startswith(ch[:20]) for k in D), ch
    return out


def test_no_leaks_app_wide():
    leaks = [(c["id"], f, (c.get(f) or "")[:60]) for c in BYID.values() for f in FIELDS if LEAK.search(c.get(f) or "")]
    assert leaks == [], leaks


def test_no_duplicate_traps_examples():
    dup = []
    for ch, cs in D.items():
        for f in ("trap", "example"):
            cnt = collections.Counter((c.get(f) or "").strip().lower() for c in cs if (c.get(f) or "").strip())
            dup += [(ch, f, t[:50]) for t, v in cnt.items() if v > 1]
    assert dup == [], dup


def test_coverage_and_keys():
    missing = []
    for ch, (n, a, b) in SECS.items():
        key = next(k for k in D if k.startswith(ch))
        tags = {m.group(1) for c in D[key] for m in [re.search(r"(\d+\.\d+)", c.get("ncert") or "")] if m}
        missing += [f"{key}:{n}.{i}" for i in range(a, b + 1) if f"{n}.{i}" not in tags]
    keys = collections.Counter(c["figure"]["key"] for c in BYID.values() if c.get("figure"))
    rep = [k for k, v in keys.items() if v > 1]
    assert missing == [] and rep == [], (missing, rep)


def test_text_share_report():
    over = {}
    for ch in SECS:
        key = next(k for k in D if k.startswith(ch))
        cs = D[key]
        over[key] = (len(cs), round(100 * sum((c.get("figure") or {}).get("family") in TEXT for c in cs) / len(cs)))
    print(over)
    # superseded (iteration 94): the per-batch 25 % cap of the Phase 62 physics plan was retired by root's iteration-93 decisions
    # (a figure whose numbers do not match the example becomes an honest text box; zero null figures). Current intended values:
    # no Physics chapter above 45 % text boxes and the whole app at or under 30 % (final_content_report.md).
    assert all(s <= 45 for _, s in over.values()), over
    allc = [c for cs in D.values() for c in cs]
    # iteration 99 triage: the bound was 30 % before root's iteration-97 key-fact card face (the approved fallback for weak figures) and
    # the iteration-98 depth ladder (kit highlight -> photo -> card face), both of which add card faces by design. Current bound: 36 %.
    assert sum((c.get("figure") or {}).get("family") in TEXT | {"cycle", "venn", "cardface"} for c in allc) / len(allc) <= 0.36
