# Phase 33: JEELIVE Sync. Fixtures run against a SCRATCH database only (<DB_NAME>_sync_scratch, dropped after);
# the real dry-run reads the frozen 10 Dec snapshot folder and only reads our database.
import copy
import gzip
import hashlib
import inspect
import json
import os
import uuid
from pathlib import Path

import httpx
import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

from features.sync import sources
from features.sync.jeelive import Where, apply, plan, render
from features.sync.sources import GitHub, Local, SyncError, blob_sha, zip_of

load_dotenv("/app/backend/.env")
load_dotenv("/app/frontend/.env")
MAIN = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
SCRATCH_NAME = os.environ["DB_NAME"] + "_sync_scratch"
SNAPSHOT = Path("/app/" + "jee" + "live_reference")
A = "backend/rapidfire/cards/physics__alternating-current.json"
B = "backend/rapidfire/cards/chemistry__biomolecules.json"
C = "backend/rapidfire/cards/physics__fixture-new.json"
RANK = "backend/rank_data/comedk_2026.json"
NEW_RANK = "backend/rank_data/neet_2026.json"


def src_fields(d):
    return {k: v for k, v in d.items() if k not in ("wc", "_id")}


def write_tree(root: Path, files: dict):
    for rel, data in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False, indent=1).encode())


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("p33")
    stored = {f: list(MAIN.content_cards.find({"wc.source_file": f}, {"_id": 0})) for f in (A, B)}
    assert len(stored[A]) >= 20 and stored[B]
    client = MongoClient(os.environ["MONGO_URL"])
    client.drop_database(SCRATCH_NAME)
    db = client[SCRATCH_NAME]
    db.content_cards.insert_many(copy.deepcopy(stored[A] + stored[B]))
    rank_v1 = json.dumps({"exam": "COMEDK", "rows": [1, 2, 3]}).encode()
    v1 = {A: [src_fields(d) for d in stored[A]], B: [src_fields(d) for d in stored[B]], RANK: rank_v1}
    a = v1[A]
    edited = copy.deepcopy(a[2:])  # cards 0 and 1 removed
    edited[0]["explain"] = edited[0]["explain"] + " (owner fix)"
    edited[1]["prompt"] = "JEELIVE check: " + edited[1]["prompt"]  # old brand → "Wit Cards"
    edited[2]["answer"] = (edited[2]["answer"] + 1) % len(edited[2]["options"])
    added = []
    for i, base in enumerate(a[5:8]):
        n = copy.deepcopy(base)
        n.update(id=str(uuid.uuid4()), prompt=f"Fixture question {i}: " + base["prompt"])
        added.append(n)
    added[2]["review_status"] = "pilot_review_pending"
    known = copy.deepcopy(a[9]) | {"id": str(uuid.uuid4()), "prompt": "Fixture: a new-file card in a known chapter"}
    unknown = copy.deepcopy(a[9]) | {"id": str(uuid.uuid4()), "chapter": "Quantum Gravity", "topic": "Quantum Gravity", "prompt": "Fixture: unknown chapter"}
    v2 = {A: edited + added, B: v1[B], C: [known, unknown], RANK: json.dumps({"exam": "COMEDK", "rows": [1, 2, 3, 4]}).encode(),
          NEW_RANK: json.dumps({"exam": "NEET", "rows": []}).encode()}
    for name, files in (("v1", v1), ("v2", v2)):
        write_tree(tmp / name, files)
    where = Where(data=tmp / "data")
    (where.rank).mkdir(parents=True)
    (where.rank / "comedk_2026.json").write_bytes(rank_v1)
    w = {"db": db, "client": client, "tmp": tmp, "where": where, "v1": v1, "v2": v2,
         "expect": {"new": {c["id"] for c in added} | {known["id"], unknown["id"]}, "changed": {c["id"] for c in edited[:3]},
                    "removed": {a[0]["id"], a[1]["id"]}, "unknown": unknown["id"], "pending": added[2]["id"],
                    "brand": edited[1]["id"], "chapter": stored[A][0]["wc"]["chapter_id"]}}
    yield w
    client.drop_database(SCRATCH_NAME)


def test_baseline_v1_is_nothing_new_and_writes_state(world):
    db, where = world["db"], world["where"]
    p = plan(Local(str(world["tmp"] / "v1"), "dir"), db, where)
    assert (len(p["new"]), len(p["changed"]), len(p["removed"]), p["unchanged"]) == (0, 0, 0, len(world["v1"][A]) + len(world["v1"][B]))
    assert all(r["status"] == "unchanged" for r in p["rank"]) and p["calls"]["file"] == 2  # no state yet: every card file read
    n = db.content_cards.count_documents({})
    out = apply(p, Local(str(world["tmp"] / "v1"), "dir"), db, where)
    assert out["done"] == {} and out["bundle"] is None and db.content_cards.count_documents({}) == n
    assert json.loads((where.sync / "state.json").read_text())["files"][A] == blob_sha((world["tmp"] / "v1" / A).read_bytes())


def test_dry_run_v2_lists_exactly_the_fixture_changes(world):
    db, where, e = world["db"], world["where"], world["expect"]
    before = list(db.content_cards.find({}, {"_id": 0}))
    for src in (Local(str(world["tmp"] / "v2"), "dir"), zip_source(world)):
        p = plan(src, db, where)
        assert {n["id"] for n in p["new"]} == e["new"]
        assert {c["id"] for c in p["changed"]} == e["changed"]
        assert {r["id"] for r in p["removed"]} == e["removed"]
        assert [f["id"] for f in p["flagged"]] == [e["unknown"]] and "unknown chapter" in p["flagged"][0]["what"]
        assert p["unchanged"] == len(world["v1"][A]) - 5 + len(world["v1"][B])
        assert p["calls"]["file"] == 2, "B is unchanged, so it is not read"  # A and C only
        assert {r["file"]: r["status"] for r in p["rank"]} == {"comedk_2026.json": "changed", "neet_2026.json": "new (staged, not wired)"}
        assert "unknown chapter" in render(p)
    assert list(db.content_cards.find({}, {"_id": 0})) == before, "a dry run never writes"


def zip_source(world):
    files = {rel: (world["tmp"] / "v2" / rel).read_bytes() for rel in world["v2"]}
    z = world["tmp"] / "v2.zip"
    z.write_bytes(zip_of(files, root="Jeemains.ai-App/deep/"))  # any depth: the root is detected
    return Local(str(z), "zip")


def test_apply_v2_adds_updates_hides_and_stages(world):
    db, where, e = world["db"], world["where"], world["expect"]
    total = db.content_cards.count_documents({})
    src = Local(str(world["tmp"] / "v2"), "dir")
    out = apply(plan(src, db, where), src, db, where)
    assert out["done"]["added"] == 5 and out["done"]["updated"] == 3 and out["done"]["hidden"] == 2
    assert db.content_cards.count_documents({}) == total + 5, "nothing deleted"
    for cid in e["removed"]:
        d = db.content_cards.find_one({"id": cid})
        assert d["wc"]["served"] is False and d["wc"]["removed"] and d["wc"]["history"][-1]["event"].startswith("hidden")
    for cid in e["changed"]:
        h = db.content_cards.find_one({"id": cid})["wc"]["history"]
        assert h and h[-1]["event"] == "changed" and h[-1]["before"]
    assert db.content_cards.find_one({"id": e["brand"]})["prompt"].startswith("Wit Cards check: ")
    u = db.content_cards.find_one({"id": e["unknown"]})
    assert u["wc"]["served"] is False and u["wc"]["chapter_id"] is None and "unmapped chapter" in u["wc"]["held"]
    assert db.content_cards.find_one({"id": e["pending"]})["wc"]["served"] is True, "serve what the source serves: a pending status alone holds nothing"
    assert db.content_cards.count_documents({"id": {"$in": list(e["new"] - {e["unknown"]})}, "wc.served": True}) == 4
    # Rapid Fire still deals this chapter (the pool query of features/rapid/router.py)
    assert db.content_cards.count_documents({"wc.served": True, "wc.links": e["chapter"]}) >= 10
    assert (where.rank / "neet_2026.json").exists() and list((where.rank / "_previous").glob("comedk_2026.json.*"))
    assert json.loads((where.rank / "comedk_2026.json").read_text())["rows"] == [1, 2, 3, 4]
    m = json.loads((where.bundle / "manifest.json").read_text())["collections"]["content_cards"]
    raw = gzip.open(where.bundle / "content_cards.jsonl.gz", "rb").read()
    assert m["count"] == total + 5 == raw.count(b"\n") and m["sha256"] == hashlib.sha256(raw).hexdigest()
    line = json.loads((where.sync / "history.jsonl").read_text().splitlines()[-1])
    assert (line["new"], line["changed"], line["removed"], line["added"], line["hidden"]) == (5, 3, 2, 5, 2)
    assert set(world["client"][SCRATCH_NAME].list_collection_names()) == {"content_cards"}, "no player data touched"


def test_second_run_is_listings_only_and_nothing_new(world):
    p = plan(Local(str(world["tmp"] / "v2"), "dir"), world["db"], world["where"])
    assert (len(p["new"]), len(p["changed"]), len(p["removed"]), p["calls"]["file"], p["calls"]["listing"]) == (0, 0, 0, 0, 4)
    assert all(r["status"] == "unchanged" for r in p["rank"]) and "Nothing new" in render(p)


def test_hold_list_holds_and_releases(world):
    db, where, tmp = world["db"], world["where"], world["tmp"]
    x, y = [d["id"] for d in db.content_cards.find({"wc.source_file": B, "wc.served": True}, {"id": 1}).limit(2)]
    for name, ids in (("v3", [x, y, "ghost-card"]), ("v4", [y])):
        write_tree(tmp / name, {**world["v2"], "backend/wc_neet_held.json": {"cards": [{"id": i, "why": "answer key vs explanation"} for i in ids]}})
    src = Local(str(tmp / "v3"), "dir")
    p = plan(src, db, where)
    assert (p["hold"]["hold"], p["hold"]["unknown"]) == (sorted([x, y]), ["ghost-card"]) and p["flagged"][-1]["id"] == "ghost-card"
    out = apply(p, src, db, where)
    assert out["done"]["held"] == 2 and out["bundle"]
    assert all(not d["wc"]["served"] and "on the source hold list" in d["wc"]["held"] for d in db.content_cards.find({"id": {"$in": [x, y]}}))
    src = Local(str(tmp / "v4"), "dir")
    out = apply(plan(src, db, where), src, db, where)
    assert out["done"]["released"] == 1
    assert db.content_cards.find_one({"id": x})["wc"]["served"] is True and db.content_cards.find_one({"id": y})["wc"]["served"] is False
    assert plan(src, db, where)["hold"] is None, "an unchanged hold list is not read again"


def test_bootstrap_reapplies_synced_cards_once(world):
    """A database filled before the applies (the original copies) gets exactly the synced cards, then nothing more."""
    from features.content.bootstrap import resync
    old = world["client"][SCRATCH_NAME + "2"]
    world["client"].drop_database(old.name)
    old.content_cards.insert_many([copy.deepcopy(d) for f in (A, B) for d in MAIN.content_cards.find({"wc.source_file": f}, {"_id": 0})])
    path = world["where"].bundle / "content_cards.jsonl.gz"  # R1 fix: resync streams the file (sync pymongo, worker thread)
    m = json.loads((world["where"].bundle / "manifest.json").read_text())["collections"]["content_cards"]
    assert m["sync_mark"]
    try:
        first, second = resync(old.content_cards, path), resync(old.content_cards, path)
        synced = world["db"].content_cards.count_documents({"$or": [{"wc.synced": {"$exists": True}}, {"wc.removed": {"$exists": True}}]})
        assert first == synced and second == 0  # 5 new + 3 changed + 2 hidden + 3 hold-list changes; then idempotent
        for d in world["db"].content_cards.find({}, {"_id": 0}):
            assert old.content_cards.find_one({"id": d["id"]}, {"_id": 0}) == d
        assert old.list_collection_names() == ["content_cards"]
    finally:
        world["client"].drop_database(old.name)


def test_github_source_is_get_only_and_listing_only_when_nothing_changed(tmp_path, monkeypatch):
    """A fake GitHub (httpx MockTransport): branch + 3 tree listings, no file downloads when every SHA is known."""
    calls = []
    tree = {"backend/rapidfire/cards": [{"path": "x.json", "type": "blob", "sha": "a" * 40}], "neetlive/content/cards": [], "backend/rank_data": []}

    def handler(req):
        calls.append((req.method, req.url.host, req.url.path, req.headers.get("user-agent"), req.headers.get("x-github-api-version")))
        if req.url.path.endswith(f"/branches/{sources.BRANCH}"):
            return httpx.Response(200, json={"commit": {"sha": "c" * 40, "commit": {"committer": {"date": "2026-12-11T07:07:00Z"}}}})
        prefix = req.url.path.split(":", 1)[1]
        return httpx.Response(200, json={"tree": tree[prefix], "truncated": False})
    g = GitHub(cache=tmp_path)
    g.http = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(g, "_get_token", lambda fresh=False: "t")
    listing = {p: s for pre in sources.PREFIXES for p, s in g.listing(pre).items()}
    assert listing == {"backend/rapidfire/cards/x.json": "a" * 40} and g.commit()["sha"] == "c" * 40
    assert {c[0] for c in calls} == {"GET"} and {c[1] for c in calls} == {"api.github.com"} and all(c[3] and c[4] == "2022-11-28" for c in calls)
    assert len(calls) == 4 and g.calls["file"] == 0
    code = inspect.getsource(sources.GitHub)
    assert not any(f".{m}(" in code for m in ("put", "patch", "delete")) and code.count(".post(") == 1  # the one POST is the Emergent token call


def test_github_token_refusal_is_a_clear_error(monkeypatch):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(403, json={"code": "forbidden", "message": "use a personal universal key"}))
    with pytest.raises(SyncError, match="forbidden"):
        GitHub()._get_token()


@pytest.mark.skip(reason="P116 triage (stale): the frozen 10 Dec snapshot predates the root-approved P114/P115 verification releases, "
                         "which re-marked 828 of its cards verified; drift vs it is now expected. The dry-run logic is covered by the tests above")
def test_real_dry_run_on_the_snapshot_finds_no_drift(tmp_path):
    p = plan(Local(str(SNAPSHOT), "dir"), MAIN, Where(sync=tmp_path), deep=True)
    assert (len(p["new"]), len(p["changed"]), len(p["removed"]), len(p["flagged"])) == (0, 0, 0, 0)
    assert p["unchanged"] == 23761 and all(r["status"] == "unchanged" for r in p["rank"])


def test_rapid_fire_round_still_starts():
    base = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rf"
    r = requests.post(f"{base}/sessions", headers={"X-Guest-Id": f"tscheck-p33-{uuid.uuid4().hex[:12]}"}, timeout=30,
                      json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "count": 30,
                            "request_id": uuid.uuid4().hex, "mode": "fresh"})
    assert r.status_code == 200 and len(r.json()["cards"]) == 30
