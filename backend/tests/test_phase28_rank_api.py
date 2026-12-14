# Phase 28 Rank tools API (COLLEGE WORLD, college sheet, CUT OFF, pickers, PDFs) via the public URL.
import os
import zlib
import re

import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api/rank'
JRN = {"rank": 15000, "category": "OBC-NCL", "female": True, "state": "Rajasthan"}  # JRN-330


def post(path, body):
    return requests.post(BASE + path, json=body, timeout=60)


def pdf_text(raw: bytes) -> str:
    """Info dictionary + every inflated content stream, enough to read brand words out of the PDF."""
    out = [raw.decode("latin-1")]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
        try:
            out.append(zlib.decompress(m.group(1)).decode("latin-1"))
        except zlib.error:
            pass
    return "\n".join(out)


def test_meta_keeps_phase22_keys_and_adds_college_world():
    d = requests.get(BASE + "/meta", timeout=30).json()
    for k in ("states", "categories", "chart", "note", "candidates", "sources", "branches", "y25_label", "missing"):
        assert k in d
    assert d["y25_label"] == "2025 R6" and "Computer Science" in d["branches"] and len(d["chart"]) == 50


def test_predict_college_sheet_and_cutoff_for_the_journey():
    r = post("/predict", {**JRN, "segment": "all", "page": 1})
    assert r.status_code == 200
    d = r.json()
    assert d["result"]["crl"] == [15000, 15000] and d["items"] and d["note"].startswith("2026 ke data par estimate")
    it = d["items"][0]
    s = post("/college", {**JRN, "inst": it["inst"], "prog": it["prog"], "quota": it["quota"], "gender": it["gender"], "seat": it["seat"]}).json()
    assert s["rows"] and any(r["prog"] == it["prog"] for r in s["rows"]) and len(s["rounds"]) in (6, 7)
    opts = requests.get(BASE + "/cutoff/options", timeout=30).json()["jee"]
    trichy = next(c for c in opts["colleges"] if "Tiruchirappalli" in c["find"])
    c = post("/cutoff", {"exam": "jee", "by": "college", "key": trichy["key"], **JRN}).json()
    assert c["title"] == trichy["title"] and c["you"]["counts"] and any("estimate" in n for n in c["notes"])
    b = post("/cutoff", {"exam": "jee", "by": "branch", "key": "Computer Science"}).json()
    assert b["you"] is None and len(b["rows"]) == 100 and b["limit"] == 100


def test_errors_and_other_exams_wait():
    # Phase 30 ported COMEDK / BITSAT: an unknown COMEDK college is now the reference's 404 (was 422 while JEE Main only).
    assert post("/cutoff", {"exam": "comedk", "by": "college", "key": "x"}).status_code == 404
    assert post("/cutoff", {"exam": "jee", "by": "college", "key": "99999"}).status_code == 404
    assert post("/college", {**JRN, "inst": 99999}).status_code == 404
    assert post("/predict", {"category": "GEN"}).status_code == 422


def test_colleges_list_is_jee_only():
    # Phase 30: the reference's three lists (JEE Main, COMEDK, BITSAT campuses); the JEE Main list is unchanged.
    d = requests.get(BASE + "/colleges", timeout=30).json()
    assert list(d) == ["jee", "comedk", "bitsat"] and len(d["jee"]) > 100 and len(d["comedk"]) > 50 and len(d["bitsat"]) == 3


def test_pdfs_are_wit_cards_and_estimates():
    first = post("/predict", JRN).json()["items"][0]
    saved = {"items": [{"exam": "jee", "id": f"jee-{first['prog']}", "prog": first["prog"], "quota": first["quota"], "gender": first["gender"], "path": first["path"]}],
             "tags": [first["tag"]]}
    for path, body in (("/pdf/jee", {**JRN, "segment": "all"}), ("/pdf/cutoff", {"exam": "jee", "by": "branch", "key": "Computer Science", **JRN}),
                       ("/pdf/saved", saved)):
        r = post(path, body)
        assert r.status_code == 200 and r.headers["content-type"] == "application/pdf", path
        assert "WitCards-" in r.headers["content-disposition"]
        text = pdf_text(r.content)
        assert ("jee" + "live") not in text.lower(), path
        assert "Wit Cards" in text and "estimate" in text
