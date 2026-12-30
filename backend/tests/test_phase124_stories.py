# Phase 124 bucket 3 (stories-copy): code checks pass on every served slide; the reviewed failing slides are hidden via a new ring version
import json
import os
import urllib.request

from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
API = "http://127.0.0.1:8001/api"
DEC = json.load(open("/app/memory/product/phase124/work/stories_decisions.json"))


def _ring(rid):
    return json.loads(urllib.request.urlopen(f"{API}/stories/ring/{rid}", timeout=60).read())


def test_hidden_slides_are_gone_and_kept_ones_stay():
    for k in DEC["hide"]:
        rid, sid = k.split(":")
        assert sid not in {s["id"] for s in _ring(rid)["slides"]}, k
    for k in DEC["keep"]:
        rid, sid = k.split(":")
        assert sid in {s["id"] for s in _ring(rid)["slides"]}, k


def test_code_checks_clean_and_counts():
    from content_build.stories124 import code
    r = code()
    assert r["bad"] == [] and r["rings"] == 14 and r["slides"] == 556 - len(DEC["hide"])


def test_older_versions_kept_and_budget():
    from content_build.quality import db
    from features.witcards.engine import core
    rel = json.load(open("/app/memory/product/phase110/releases/p124-stories.json"))
    for x in rel["rings"]:
        assert db()["story_rings"].count_documents({"id": x["ring"]}) >= x["to_version"]  # never deleted
    assert core.Run.spent_bucket("launch-copy") <= core.LAUNCH_BUCKETS["launch-copy"]


def test_ring_rebuild_respects_the_persistent_hide_list():
    """root (29 Dec): a rebuild re-hides a hidden slide unless its source text changed AND the new text was cleared by a fact check"""
    from features.stories import hidelist
    e = {"card_id": "wc-x", "why": "wrong", "cleared_hash": None}
    h1, h2 = hidelist.text_hash("T", "old text", None), hidelist.text_hash("T", "new text", None)
    assert hidelist.keep_out(e, h1) and hidelist.keep_out(e, h2)            # hidden, never cleared: out whatever the text
    assert not hidelist.keep_out(dict(e, cleared_hash=h2), h2)               # cleared for this exact text: shown
    assert hidelist.keep_out(dict(e, cleared_hash=h2), h1)                   # text changed again after the check: out again
    assert not hidelist.keep_out(None, h1)                                   # never hidden: shown
    src = open("/app/backend/features/stories/build66.py").read()
    # the build (and so the postgate lane) filters the pool BEFORE picking, so the next card of that chapter fills the gap
    assert 'hidelist.keep_out(hidden.get(x["card"]["id"])' in src and src.index("hidelist.blocked(db, rid)") < src.index("picked, rnd = [], 0")
    from content_build.quality import db as _db
    docs = list(_db()["story_hide"].find({}, {"_id": 0}))
    assert len(docs) >= 10 and all(x.get("why") for x in docs)
    for x in docs:  # every hide decision is either still out of its ring, or in it with exactly its cleared text
        ring = _ring(x["ring"])
        s = next((s for s in ring["slides"] if s["id"] == x["card_id"]), None)
        if s is not None:
            assert x.get("cleared_hash") == hidelist.text_hash(s["title"], s["text"], s.get("latex")), x
