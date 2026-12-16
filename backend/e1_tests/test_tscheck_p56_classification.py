import re
import httpx

API = "http://localhost:8001/api"


def segs(cid):
    d = httpx.get(f"{API}/colleges/{cid}", timeout=30).json()
    out = []
    for s in d["stories"]:
        for t in (s.get("data") or {}).get("tabs") or []:
            for g in t.get("segments") or []:
                out.append((s.get("key"), g.get("label") or g.get("title"), g.get("chips") or []))
    return out


def test_iitb_yoga_under_health():
    s = segs("iit-bombay")
    labels = [lab for _, lab, ch in s if any("Yoga" in c for c in ch)]
    assert labels and all(l == "Health" for l in labels), labels


def test_nitt_cecase_under_labs():
    s = segs("nit-trichy")
    labels = [lab for _, lab, ch in s if "CECASE" in ch]
    assert "Labs & centres" in labels and "Departments" not in labels, labels


def test_vit_departments_no_acronyms():
    s = segs("vellore-institute-of-technology-vellore")
    bad = [c for _, lab, ch in s if lab == "Departments" for c in ch if re.fullmatch(r"[A-Z]{2,4}", c)]
    assert not bad, bad


def test_chips_do_not_repeat_label():
    bad = []
    for cid in ["iit-bombay", "iit-delhi", "nit-trichy", "bits-pilani", "vellore-institute-of-technology-vellore"]:
        for _, lab, ch in segs(cid):
            bad += [f"{cid}:{lab}" for c in ch if lab and c.strip().lower() == lab.strip().lower()]
    assert not bad, bad
