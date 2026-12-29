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
