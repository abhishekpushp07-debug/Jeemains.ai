"""Phase 62 retest (iteration 101): splits/brackets, chips, figures, dedup, lab/NEET-plus, health."""
import re, httpx, pytest
B = "http://localhost:8001/api/witcards"
IV = re.compile(r"[\[\(][^\[\]\(\)]*,[^\[\]\(\)]*[\)\]]")
NUM = re.compile(r"(?:(?:^|\s)\d\)\s(?=[A-Z])|(?<=[a-z0-9)][.:] )\d\)\s)")  # numbered list


@pytest.fixture(scope="module")
def cards():
    chs = set()
    for e in ("JEE", "NEET"):
        chs |= set(httpx.get(f"{B}/counts?exam={e}").json())
    out = {}
    for c in chs:
        for x in httpx.get(f"{B}/chapter/{c}", timeout=60).json()["cards"]:
            out[x["id"]] = x
    return out


def _unbal(s):
    t = NUM.sub(" ", IV.sub("", s)).replace("[ as", "").replace("( as", "")
    return any(t.count(o) != t.count(c) for o, c in ("()", "[]"))


def test_no_split_decimals_or_unbalanced(cards):
    split = re.compile(r"[A-Za-z]\d*\. (\d{2,4})(?= (?:mol|cm|rad|is|always|\+|m =|A,))")
    sp = [(i, f) for i, x in cards.items() for f in ("example", "core", "trap") if split.search(x.get(f) or "")]
    ub = [(i, f) for i, x in cards.items() for f in ("example", "core", "trap") if _unbal(x.get(f) or "")]
    ex = {"wc-phy12-es-v3-024": "3.620 cm", "wc-chem12-prtpc-v3-009": "0.0003 mol"}
    for i, s in ex.items():
        assert s in cards[i]["example"]
    assert not sp and not ub, {"split": sp[:10], "unbalanced": ub[:20]}


def test_chips_whole(cards):
    bad = {}
    for i in ["wc-math12-itf-v3-027", "wc-math12-itf-v3-010", "wc-math12-itf-v3-044"]:
        ch = cards[i]["figure"]["spec"].get("chip", "")
        if re.search(r"\b(like|as|of|in|to|due|towards|the|if)\s*$", ch) or re.match(r"As x increases", ch):
            bad[i] = ch
    assert not bad, bad


def test_named_figures(cards):
    assert cards["wc-math11-tf-v3-012"]["figure"]["spec"]["family"] == "unitcircle"
    assert "40° 20′" in cards["wc-math11-tf-v3-012"]["figure"]["spec"]["caption"]
    assert "k(AB) = (kA)B = A(kB)" in str(cards["wc-math12-m-v3-032"]["figure"]["spec"])
    assert "P(E ∩ F)" in str(cards["wc-math12-p-v3-015"]["figure"]["spec"])
    labels = [v["label"] for v in cards["wc-phy12-es-v3-026"]["figure"]["spec"]["vectors"]]
    assert "L" in labels and "h′" not in labels


def test_dedup_resolve(cards):
    m = httpx.post(f"{B}/resolve", json={"ids": ["wc-phy11-lom-02", "wc-phy11-lom-v3-026", "wc-bio12-srifp-v3-094", "wc-phy12-ew-v3-030"]}).json()["map"]
    assert m == {"wc-phy11-lom-02": "wc-phy11-lom-v3-027", "wc-phy11-lom-v3-026": "wc-phy11-lom-v3-027",
                 "wc-bio12-srifp-v3-094": "wc-bio12-srifp-v3-072", "wc-phy12-ew-v3-030": "wc-phy12-ew-v3-025"}
    assert all(v in cards for v in m.values())


def test_lab_neet_plus(cards):
    ex = cards["wc-chem12-prtpc-v3-065"]["example"]
    assert "114.1 J/K" in ex and "W = -" not in ex
    assert "NCERT sets the limit" in cards["wc-bio12-rh-v3-016"]["core"]
    m = httpx.post(f"{B}/resolve", json={"ids": ["wc-bio11-soia-v3-141", "wc-bio11-soia-v3-118", "wc-bio11-soia-v3-135"]}).json()["map"]
    assert len(m) == 3 and all(v in cards for v in m.values()), m


def test_health():
    r = httpx.get("http://localhost:8001/api/health/content", timeout=30).json()
    assert r["status"] == "ok" and r["files_ok"] is True
