"""Phase 141 briefing: NEET Physics+Chemistry Match playable + content quality sample (read-only, over HTTP)."""
import re
import uuid
from collections import defaultdict

import httpx

API = "http://localhost:8001/api/match/v1"
WANT = {"Physics": 29, "Chemistry": 21, "Botany": 17, "Zoology": 15}


def _neet():
    r = httpx.get(f"{API}/catalog", timeout=30)
    assert r.status_code == 200
    return next(e for e in r.json()["exams"] if e["exam"] == "NEET")


def test_neet_catalog_all_playable():
    subs = {s["subject"]: s["chapters"] for s in _neet()["subjects"]}
    for sub, n in WANT.items():
        chs = subs[sub]
        assert len(chs) == n, (sub, len(chs))
        assert all(c["set_count"] > 0 for c in chs), (sub, [c["chapter_id"] for c in chs if not c["set_count"]])


def test_neet_sessions_201_full_deck():
    for ch in ("neet-phy-11-laws-of-motion", "neet-chem-12-haloalkanes-and-haloarenes"):
        r = httpx.post(f"{API}/sessions", headers={"x-guest-id": f"tscheck-p141-{uuid.uuid4().hex[:8]}"},
                       json={"chapter_id": ch, "level": 20, "rules_version": "3.0.0"}, timeout=30)
        assert r.status_code == 201, (ch, r.text[:200])
        d = r.json()
        assert d["time_limit_s"] == 300
        assert len(d["deck_set_ids"]) >= 3 and len(d["sets"]) == len(d["deck_set_ids"]), (ch, d["deck_set_ids"])


def _sets(ch):
    out, cur = [], None
    while True:
        p = {"chapter": ch, "limit": 100, **({"cursor": cur} if cur else {})}
        d = httpx.get(f"{API}/sets", params=p, timeout=60).json()
        out += d["items"]
        cur = d.get("next_cursor")
        if not cur:
            return out


def _chapters():
    subs = {s["subject"]: s["chapters"] for s in _neet()["subjects"]}
    return [c["chapter_id"] for s in ("Physics", "Chemistry") for c in subs[s]]


def test_no_repeat_anchor_or_tile_within_chapter():
    bad = []
    for ch in _chapters():
        anchors, tiles = defaultdict(list), defaultdict(list)
        for s in _sets(ch):
            anchors[s["anchor"]["text"].strip().lower()].append(s["set_id"])
            for f in s["fact_pool"]:
                tiles[f["text"].strip().lower()].append(s["set_id"])
        bad += [(ch, "anchor", k, v) for k, v in anchors.items() if len(set(v)) > 1]
        bad += [(ch, "tile", k, v) for k, v in tiles.items() if len(set(v)) > 1]
    assert bad == [], f"{len(bad)} repeats, e.g. {bad[:12]}"


def test_beyond_ncert_source_names_ncert_or_nmc():
    bad = []
    for ch in _chapters():
        for s in _sets(ch):
            b = s.get("beyond_ncert")
            if b is None:
                continue
            src = (b.get("source") or "").strip()
            if not src or not re.search(r"NCERT|NMC", src) or re.search(r"JEE syllabus", src, re.I):
                bad.append((s["set_id"], src))
    assert bad == [], f"{len(bad)} bad sources, e.g. {bad[:15]}"
