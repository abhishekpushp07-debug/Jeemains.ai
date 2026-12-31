# T1 (P134b close): NEET Match writer budget, release record, content sample, coverage, portal OFF, JEE untouched. Read-only.
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/mobile/.env")
load_dotenv("/app/backend/.env")
BASE_URL = os.environ.get("EXPO_PUBLIC_BACKEND_URL").rstrip("/")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120 Safari/537.36"}
W = Path("/app/memory/product/phase134b")
SHY = "\u00ad"
LEAD = re.compile(r"^(it|its|they|them|their|this|these|those|there|which|that|and|or|but|so|because|also|however|thus|hence|"
                  r"is|are|was|were|has|have|can|where|who|while|whereas|then|than|such)\b", re.I)


@pytest.fixture(scope="module")
def d():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


@pytest.fixture(scope="module")
def rel():
    return json.loads((W / "work/release.json").read_text())


def vis(s):
    return len(s.replace(SHY, ""))


def card_text(c):
    return "\n".join(str(c.get(k) or "") for k in ("title", "core", "gist", "shortcut", "insight", "formula", "example", "trap"))


# Budget: ledger <= $40, status.json agrees, no Anthropic spend
class TestBudget:
    def test_ledger_under_cap(self, d):
        # round 1 (Emergent) and round 2 (OpenAI, stopped 30 Dec) each have their own $40 bucket
        by = {b: sum(r["usd"] for r in d.p134b_spend.find({"bucket": b}, {"usd": 1})) for b in d.p134b_spend.distinct("bucket")}
        st = json.loads((W / "work/status.json").read_text())
        assert sorted(by) == ["neet-match-emergent", "neet-match-emergent-r3", "neet-match-openai"], by  # P136: round 3 has its own bucket
        assert all(v <= 40.0 for v in by.values()), by
        assert abs(st["round1_emergent_usd"] - by["neet-match-emergent"]) < 0.01 and abs(st["openai_usd"] - by["neet-match-openai"]) < 0.01
        assert abs(st["emergent_r3_usd"] - by["neet-match-emergent-r3"]) < 0.01
        assert st["state"] == "stopped" and st["anthropic_usd"] == 0.0 and st["cap"] == 40.0


# Release record after the close fix (close_fix.json): 275 unique published, 358 quarantined kept with why
class TestRelease:
    def test_published(self, d, rel):
        ids = set(rel["published"])
        assert len(ids) == 607 and all(i.startswith("mf-neetw-") for i in ids)
        assert d.match_v1_sets.count_documents({"set_id": {"$in": list(ids)}, "status": "published"}) == 607

    def test_quarantined_kept(self, d, rel):
        q = set(rel["quarantined"])
        assert len(q) == 897
        docs = list(d.match_v1_sets.find({"set_id": {"$in": list(q)}}, {"_id": 0, "status": 1, "quarantine": 1}))
        assert len(docs) == 897
        assert all(x["status"] == "quarantined" and (x.get("quarantine") or {}).get("why") for x in docs)

    def test_release_log_has_no_duplicate_ids(self, rel):
        # minor: release.json 'published' lists 283 entries for 282 unique ids
        assert len(rel["published"]) == len(set(rel["published"])), len(rel["published"])

    def test_no_overlap(self, rel):
        assert not set(rel["published"]) & set(rel["quarantined"])


# Content sample: 40 random live sets, grounding + form rules
class TestContentSample:
    def test_sample40(self, d, rel):
        random.seed(134)
        ids = random.sample(sorted(set(rel["published"])), 40)
        bad = []
        for s in d.match_v1_sets.find({"set_id": {"$in": ids}}, {"_id": 0}):
            ch, a = s["chapter_id"], s["anchor"]["text"]
            if vis(a) > 24:
                bad.append((s["set_id"], "anchor>24", a))
            fp = s["fact_pool"]
            if not 2 <= len(fp) <= 6:
                bad.append((s["set_id"], f"{len(fp)} tiles"))
            for f in fp:
                c = d.witcards.find_one({"id": f["source_card_id"]}, {"_id": 0})
                t = f["text"]
                if not c or "NEET" not in (c.get("exams") or []) or ch not in (c.get("links") or []) or c.get("hidden"):
                    bad.append((f["fact_id"], "card not NEET/linked"))
                elif f["source_quote"] not in card_text(c):
                    bad.append((f["fact_id"], "quote not verbatim"))
                if vis(t) > 28:
                    bad.append((f["fact_id"], "tile>28", t))
                if (t[:1].islower() and t[:1].isascii() and not re.match(r"^[a-z][₀-₉]", t)) or LEAD.match(t):
                    bad.append((f["fact_id"], "fragment lead", t))
        assert not bad, bad

    def test_all_live_grounded(self, d, rel):
        bad = []
        for s in d.match_v1_sets.find({"set_id": {"$in": list(set(rel["published"]))}}, {"_id": 0}):
            for f in s["fact_pool"]:
                c = d.witcards.find_one({"id": f["source_card_id"]}, {"_id": 0, "links": 1, "exams": 1, **{k: 1 for k in ("title", "core", "gist", "shortcut", "insight", "formula", "example", "trap")}})
                if not c or s["chapter_id"] not in c.get("links", []) or f["source_quote"] not in card_text(c):
                    bad.append(f["fact_id"])
                if vis(f["text"]) > 28 or LEAD.match(f["text"]):
                    bad.append((f["fact_id"], f["text"]))
            if vis(s["anchor"]["text"]) > 24 or not 2 <= len(s["fact_pool"]) <= 6:
                bad.append((s["set_id"], "shape"))
        assert not bad, bad[:20]


# Writer prompt asks 3-6 tiles; review asked 3-4. Report how many live P134b sets have only 2.
class TestTileCount:
    @pytest.mark.skip(reason="2-tile minimum is root's decision (JEE sets are mostly 2-tile too); reported, not enforced")
    def test_three_plus_tiles(self, d, rel):
        n2 = d.match_v1_sets.count_documents({"set_id": {"$in": list(set(rel["published"]))}, "fact_pool": {"$size": 2}})
        assert n2 == 0, f"{n2}/275 live P134b sets have only 2 tiles"


# Coverage: 82 chapters, 13 playable, 222 live NEET sets (P134 superseded, root 30 Dec)
class TestCoverage:
    def test_coverage_md(self, d):
        rows = [r.split("|") for r in (W / "coverage.md").read_text().splitlines() if r.startswith("| ") and "neet-" in r]
        assert len(rows) == 82
        play = [r for r in rows if r[8].strip() == "playable"]
        assert len(play) == 53
        assert all((int(r[3]) >= 9) == (r[8].strip() == "playable") for r in rows)
        assert sum(int(r[3]) for r in rows) == 607
        live = {r[2].strip(): int(r[3]) for r in rows}
        db_live = {x["_id"]: x["n"] for x in d.match_v1_sets.aggregate([
            {"$match": {"chapter_id": {"$regex": "^neet-"}, "status": "published"}}, {"$group": {"_id": "$chapter_id", "n": {"$sum": 1}}}])}
        assert sum(db_live.values()) == 607
        assert all(live[k] == db_live.get(k, 0) for k in live)


# Portal OFF via public API; JEE session still starts
class TestPortal:
    def test_catalog_and_jee_session(self):
        s = requests.Session()
        s.headers.update(UA)
        gid = f"tscheck-t1-p134b-{random.randint(1, 10**9)}"
        g = s.post(f"{BASE_URL}/api/guest", json={"guest_id": gid}, timeout=30)
        assert g.status_code == 200, g.text
        gid = g.json().get("guest_id") or gid
        h = {"X-Guest-Id": gid}
        c = s.get(f"{BASE_URL}/api/match/v1/catalog", headers=h, timeout=30)
        assert c.status_code == 200
        body = c.json()
        assert body["features"]["portal"] == {"JEE": True, "NEET": False}
        txt = json.dumps(body)
        assert '"neet-' not in txt and "mf-neet" not in txt
        ex = {e.get("exam") or e.get("id"): e for e in (body["exams"] if isinstance(body["exams"], list) else body["exams"].values())}
        assert ex["NEET"]["set_count"] == 0 and ex["JEE"]["set_count"] == 4088
        r = s.post(f"{BASE_URL}/api/match/v1/sessions", headers=h, json={"chapter_id": "jee-phy-11-laws-of-motion", "level": 20, "rules_version": "2.0.0"}, timeout=30)
        assert r.status_code in (200, 201), r.text[:300]
        st = json.dumps(r.json())
        assert '"neet-' not in st and "mf-neet" not in st  # JEE sets legitimately carry exams ["JEE","NEET"]


# JEE unchanged at DB level
class TestJee:
    def test_jee_count(self, d):
        assert d.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "status": "published"}) == 4088
        assert d.match_v1_sets.count_documents({"set_id": {"$regex": "^mf-neetw-"}, "chapter_id": {"$regex": "^jee-"}}) == 0
        m = json.loads(Path("/app/backend/data/match_release/manifest.json").read_text())
        assert m["release"] == "mr-7cbc29cbb2e4" and m["published_sets"] == 4088


# Chapter-wide two-fit: no identical tile text on two live NEET sets of one chapter
class TestTwoFit:
    def test_no_duplicate_tiles_in_chapter(self, d):
        from collections import defaultdict
        seen = defaultdict(set)
        for s in d.match_v1_sets.find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"chapter_id": 1, "set_id": 1, "fact_pool.text": 1}):
            for f in s["fact_pool"]:
                seen[(s["chapter_id"], re.sub(r"\W", "", f["text"].replace(SHY, "").lower()))].add(s["set_id"])
        dups = {k: v for k, v in seen.items() if len(v) > 1}
        assert not dups, dups
