"""Phase 43b pilot: 5 live colleges, data facts over HTTP (read-only)."""
import gzip
import json
import httpx
import pytest

API = "http://localhost:8001/api"
PILOTS = {
    "iit-bombay": ("engineering", "iitb.ac.in", 7),
    "nit-trichy": ("engineering", "nitt.edu", 7),
    "vellore-institute-of-technology-vellore": ("engineering", "vit.ac.in", 6),
    "aiims-delhi-new-delhi": ("medical", "aiims.edu", 6),
    "madras-medical-college-and-government-general-hospital-chenn": ("medical", "mmc.tn.gov.in", 6),
}


def page(cid):
    r = httpx.get(f"{API}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


def sec(d, key):
    return next(s for s in d["stories"] if s["key"] == key)


@pytest.mark.parametrize("cid", list(PILOTS))
def test_sections_site_and_cover(cid):
    stream, site, need = PILOTS[cid]
    d = page(cid)
    live = [s for s in d["stories"] if s["status"] == "published"]
    assert len(live) >= need, (cid, len(live))
    assert site in json.dumps(d), (cid, site)
    r = httpx.get(f"{API}/colleges/{cid}?cover=1", headers={"Accept-Encoding": "gzip"}, timeout=30)
    assert r.status_code == 200
    kb = len(gzip.compress(r.content)) / 1024
    assert kb <= 8, (cid, kb)


@pytest.mark.parametrize("cid", list(PILOTS))
def test_every_v3_fact_tab_sourced(cid):
    d = page(cid)
    bad = []
    for s in d["stories"]:
        if s["status"] != "published" or not isinstance(s.get("data"), dict):
            continue
        if s["data"].get("format") != "college.v3":
            continue
        for i, t in enumerate(s["data"]["tabs"]):
            if t.get("kind") == "photo":
                cr = (t.get("pic") or {}).get("credit") or {}
                if not (cr.get("source_page") and cr.get("author") and cr.get("license")):
                    bad.append((s["key"], i, "photo-credit"))
                w = (t.get("pic") or {}).get("width", 0)
                if w < 720:
                    bad.append((s["key"], i, f"width {w}"))
                continue
            if not (t.get("sources") or s["data"].get("sources")):
                bad.append((s["key"], i, t.get("kind")))
    assert not bad, bad


def test_no_duplicate_photo_across_sections():
    for cid in PILOTS:
        d = page(cid)
        seen = {}
        for s in d["stories"]:
            if s["status"] != "published":
                continue
            for src in set(__import__("re").findall(r"commons\.wikimedia\.org/wiki/(File:[^\"]+)", json.dumps(s))):
                assert seen.get(src, s["key"]) == s["key"], (cid, src, seen[src], s["key"])
                seen[src] = s["key"]


def test_iitb_facts():
    d = page("iit-bombay")
    t = json.dumps(d)
    assert "1,958" not in t and '"1958"' in t
    pl = json.dumps(sec(d, "placements")["data"])
    assert "percent" in pl and "inr" in pl and "NIRF 2025" in pl
    rk = json.dumps(sec(d, "rankings")["data"])
    for y in ("2023", "2024", "2025"):
        assert y in rk
    assert "JoSAA" in json.dumps(sec(d, "admission")) or "josaa" in json.dumps(sec(d, "admission"))


def test_vit_deemed_ugc_and_index_nirf_2025():
    d = page("vellore-institute-of-technology-vellore")
    assert d["type"] == "Deemed" and "deemed.ugc.ac.in" in json.dumps(d)
    fees = json.dumps(sec(d, "fees")["data"])
    assert "vit.ac.in" in fees and "2026" in fees
    idx = httpx.get(f"{API}/colleges/index", timeout=30).json()["colleges"]
    row = next(r for r in idx if r["id"] == "vellore-institute-of-technology-vellore")
    assert row["nirf"] == 16


def test_aiims_admission_rows():
    d = page("aiims-delhi-new-delhi")
    rows = {r["label"]: r["value"] for t in sec(d, "admission")["data"]["tabs"][:2] for r in t["rows"]}
    assert rows["OBC"] == 206 and rows["OBC-PwD"] == 31622
    assert "MCC 2025 R1" in json.dumps(sec(d, "admission"))


def test_mmc_type_and_open_rank():
    d = page("madras-medical-college-and-government-general-hospital-chenn")
    assert d["type"] == "Govt Medical" and "tnhealth.org" in json.dumps(d)
    t0 = sec(d, "admission")["data"]["tabs"][0]
    rows = {r["label"]: r["value"] for r in t0["rows"]}
    assert rows["Open"] == 695


def test_nit_trichy_single_in_index():
    idx = httpx.get(f"{API}/colleges/index", timeout=30).json()["colleges"]
    hits = [r for r in idx if "Tiruchirappalli" in r["name"] and r["name"].startswith("National Institute of Technology")]
    assert [r["id"] for r in hits] == ["nit-trichy"], hits


def test_non_pilot_college_still_served():
    idx = httpx.get(f"{API}/colleges/index", timeout=30).json()["colleges"]
    other = next(r for r in idx if r["id"] not in PILOTS and r.get("has_content") and not r["id"].startswith("test-"))
    assert httpx.get(f"{API}/colleges/{other['id']}", timeout=30).status_code == 200
