"""Phase 125 (REQ-12501..12508, Q-12501/12502, JRN-12501..12505): register integrity, stored originals, privacy, no aggregator source."""
import hashlib
import json
import os
import random
import re

import pytest
import requests

D = "/app/memory/product/phase125"
REG = json.load(open(f"{D}/register.json"))["files"] if os.path.exists(f"{D}/register.json") else []
AGG = [u.strip() for u in open(f"{D}/aggregator_urls_hint_only.txt") if u.strip().startswith("http")] if os.path.exists(f"{D}/aggregator_urls_hint_only.txt") else []
pytestmark = pytest.mark.skipif(not REG, reason="phase125 register not built")


def test_every_official_url_has_a_definitive_outcome():  # Q-12501 58/58
    urls = [u.strip() for u in open(f"{D}/official_urls.txt") if u.strip().startswith("http")]
    by = {f["url"]: f for f in REG}
    assert len(urls) == 58 and all(u in by for u in urls)
    for u in urls:
        f = by[u]
        assert f["outcome"] in ("fetched", "failed", "rejected", "needs_ocr", "duplicate")
        if f["outcome"] == "fetched":
            assert f["sha256"] and f["bytes"] > 0 and f["via"] in ("pod", "wayback", "owner_upload") and f["stored"] and f["object"].startswith(f"state-quota-2025/{f['state']}/")
            assert f["cycle"] == "2025" or not f["pdf"]
        else:
            assert f["reason"]
        if f["outcome"] == "failed":
            assert {"pod", "crawl", "wayback"} <= set(f["tries"])  # all three ways were tried


def test_no_aggregator_is_a_source():  # REQ-12504, JRN-12504
    hosts = {re.sub(r"^www\.", "", u.split("/")[2]) for u in AGG}
    for f in REG:
        h = re.sub(r"^www\.", "", f["url"].split("/")[2])
        if f["outcome"] == "fetched":  # P127: a file on a host an aggregator also cites counts only when an official portal page links it
            assert f["official"] and (h not in hosts or str(f.get("linked_from", "")).startswith("https://medicalug2025.mahacet.org/")
                                      or (f.get("phase") == "p130b" and "Counseling Board" in f.get("provenance", ""))), f["url"]  # P130b REQ-13062: the RJ board site


def test_rejected_years_are_not_2025():
    for f in REG:
        if f["outcome"] == "rejected" and f.get("official"):
            assert "2025" not in (f["reason"] or "") or "not 2025" in f["reason"]


def test_stored_originals_hash_back():  # JRN-12502: 5 random fetched PDFs come back byte-identical
    from features.storage import supa
    if not supa.configured():
        pytest.skip("object storage not configured")
    pdfs = [f for f in REG if f["outcome"] == "fetched" and f.get("pdf") and f["bytes"] < 6_000_000]
    for f in random.Random(125).sample(pdfs, min(5, len(pdfs))):
        b = supa.get("research-cache", f["object"], timeout=90)
        assert b and hashlib.sha256(b).hexdigest() == f["sha256"]


def test_privacy_no_names_or_roll_numbers_in_derivatives():  # Q-12502
    for p in ("register.json", "register.md"):
        t = open(f"{D}/{p}").read()
        shas = {f["sha256"][:12] for f in REG if f.get("sha256")}  # an all-digit sha256 prefix is a file hash, not an id (P127)
        assert not [m for m in re.finditer(r"\broll\s*(no|number)\s*[:\-]?\s*\d{5,}|(?<![/\-\w])\d{9,12}(?![\w.])", t) if m.group(0) not in shas]
        assert not re.search(r"candidate'?s? name\s*[:\-]\s*[A-Z][a-z]+", t)


def test_hints_are_internal_only():  # REQ-12506: no API serves them
    from pymongo import MongoClient
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    assert db["sq2025_hints"].count_documents({}) > 0 and db["sq2025_hints"].count_documents({"served": {"$ne": False}}) == 0
    src = open("/app/backend/features/rank/neet_state.py").read()
    assert "sq2025_hints" not in src


def test_neet_state_unchanged():  # REQ-12508, JRN-12505
    r = requests.get("http://localhost:8001/api/rank/neet/state/meta", timeout=20).json()
    on = sorted(s["code"] for s in r["states"] if s["on"])
    assert on == ["BR", "DL", "KL", "MH", "MP", "PB", "RJ", "TN", "WB"]  # P130 added DL + RJ  # P129 added MP + PB  # P128 added Tamil Nadu  # P127 added West Bengal  # P126 added Kerala after 20/20 (P125 itself changed nothing)
