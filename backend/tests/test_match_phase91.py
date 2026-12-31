"""Phase 91 (Match W2): engine v1 + schema v1 + API v1. Every write goes to the <DB_NAME>_pytest database (the live DB is only read,
to copy the pilot sets and the few source cards / questions they cite)."""
import ast
import gzip
import json
import os
import pathlib
import re
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.match import api_v1, identity, importer, parity
from features.match.engine import MatchError, make_config, replay, start
from features.match.engine.core import DIRS, move, rng_next, seed_state
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS, SESSIONS, SETS

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match91"  # its own DB: the fixture drops collections, so it must never share the suite-wide pytest DB
CH_P, CH_C = "jee-phy-11-laws-of-motion", "jee-chem-11-chemical-bonding-and-molecular-structure"
G1, G2 = {"X-Guest-Id": "pytest-guest-91-one"}, {"X-Guest-Id": "pytest-guest-91-two"}


@pytest.fixture(scope="module")
def pydb():
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in ("match_sets", SETS, CHAPTERS, PACKS, SESSIONS, "match_import_log", "match_migrations", "witcards", "content_cards"):
        db[c].drop()
    v0 = list(live["match_sets"].find({"status": "pilot"}, {"_id": 0}))
    db["match_sets"].insert_many(v0)
    cards = sorted({c for x in v0 for c in x.get("source_card_ids") or []})
    qs = sorted({q for x in v0 for q in x.get("source_question_ids") or []})
    db["witcards"].insert_many(list(live["witcards"].find({"id": {"$in": cards}}, {"_id": 0, "id": 1, "hidden": 1, "chapter_id": 1})))
    db["content_cards"].insert_many(list(live["content_cards"].find({"id": {"$in": qs}}, {"_id": 0, "id": 1, "wc": 1, "verified": 1})))
    rep = importer.migrate(db=db, report_path=None)
    yield db, rep
    MongoClient(MONGO_URL).drop_database(PYDB)


@pytest_asyncio.fixture
async def api(pydb, monkeypatch):
    mdb = AsyncIOMotorClient(MONGO_URL)[PYDB]
    monkeypatch.setattr(api_v1, "get_db", lambda: mdb)
    monkeypatch.setattr(identity, "get_db", lambda: mdb)
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1") as c:
        yield c, pydb[0]


# ---------------------------------------------------------------- engine
def test_goldens_python_port_matches_every_ts_vector():
    out, fails, bad = parity.goldens()
    assert fails == 0, bad
    assert int(out["golden_rules_v1.json"].split("/")[1].split()[0]) >= 100 and int(out["golden_rules_v1_0_1.json"].split("/")[1].split()[0]) >= 100


def test_replay_refuses_other_rules_version_and_keeps_1_0_0():
    v = json.load(open(f"{parity.T}/golden_rules_v1.json"))[0]
    assert v["log"]["rules_version"] == "1.0.0"
    replay(v["log"], parity.CONTENT[v["content"]])  # 1.0.0 still replays
    bad = dict(v["log"], rules_version="0.9.0", config=dict(v["log"]["config"], rules_version="0.9.0"))
    with pytest.raises(MatchError) as e:
        replay(bad, parity.CONTENT[v["content"]])
    assert e.value.code == "rules_version_mismatch"


def test_rules_1_0_1_no_trap_below_31():
    traps = 0
    for g in range(60):
        s, _ = start(make_config(7000 + g, 30, CH_C), parity.CONTENT["chem"])
        rs = seed_state(40 + g)
        for _ in range(400):
            r, rs = rng_next(rs)
            s, ev = move(s, DIRS[int(r * 4)], parity.CONTENT["chem"])
            traps += sum(e["t"] == "trap" for e in ev)
    assert traps == 0


# ---------------------------------------------------------------- content
def test_migration_reconciles(pydb):
    _, rep = pydb
    # W3 (root 21 Dec): the standard-state ᶿ is repaired to "°" by the $0 notation pass, so cbams-027 "ΔₐHᶿ" migrates as "ΔₐH°"
    # W3 (root 21 Dec): the v0 files predate the question_blank and soft-hyphen fit gates; the live regate repaired those sets from
    # their Rapid Fire stems / soft hyphens, so re-migrating the raw v0 data may refuse a few - only for those newer gates.
    assert rep["reconciles"] and rep["empty_why"] == 0
    assert all(all(g.startswith(("tile_fit", "lint: ['question_blank']")) for g in r["reasons"]) for r in rep["rejected"]), rep["rejected"]
    for ch, n in ((CH_P, 29), (CH_C, 47)):
        assert rep["per_chapter"][ch]["v0_sets"] == n and rep["per_chapter"][ch]["migrated"] + rep["per_chapter"][ch]["rejected"] == n
    assert {c["chapter_id"]: c["content_ceiling"] for c in rep["chapters"]} == {CH_P: 70, CH_C: 90}


def test_schema_validates_every_live_v1_set(pydb):
    db, rep = pydb
    sets = list(db[SETS].find({"status": "published"}, {"_id": 0}))
    assert len(sets) == 76 - len(rep["rejected"]) and all(not list(importer._VALIDATOR.iter_errors(x)) for x in sets)


def _clone(db, sid, new_suffix):
    x = db[SETS].find_one({"set_id": sid}, {"_id": 0, "imported_at": 0, "batch_id": 0})
    pre, _ = x["set_id"].split("-", 1)
    x["set_id"] = f"{pre}-{new_suffix}"
    x["anchor"] = dict(x["anchor"], text=x["anchor"]["text"] + f" ({new_suffix})")
    x["fact_pool"] = [dict(f, fact_id=f"{f['fact_id'].split('-', 1)[0]}-{new_suffix}.{f['fact_id'].rsplit('.', 1)[1]}") for f in x["fact_pool"]]
    return x


def test_importer_rejects_each_bad_set_with_its_reason_and_imports_the_good(pydb):
    db, _ = pydb
    base = db[SETS].find_one({"chapter_id": CH_P, "set_id": {"$regex": "^md-"}, "kind": {"$ne": "question"}}, {"_id": 0})["set_id"]
    good1, good2 = _clone(db, base, "t91-good-a"), _clone(db, base, "t91-good-b")
    broken = _clone(db, base, "t91-tile")
    broken["fact_pool"][0]["text"] = "This fact is far too long to fit on one small tile of a five by five board at twelve pixels " * 2
    unverified = _clone(db, base, "t91-unver")
    unverified["fact_pool"][0]["verify"] = {"ok": False, "by": "none"}
    foreign = _clone(db, base, "t91-foreign")
    foreign["set_id"], foreign["owner"] = foreign["set_id"].replace("md-", "m3-", 1), "m3"
    dead = _clone(db, base, "t91-dead")
    dead["source_card_ids"] = ["wc-does-not-exist-91"]
    rep = importer.import_batch([good1, good2, broken, unverified, foreign, dead], "md", db=db)
    why = {r["set_id"]: " ".join(r["reasons"]) for r in rep["rejected"]}
    assert rep["imported"] == 2 and len(why) == 4
    assert "tile_fit" in why[broken["set_id"]] and "verified_only" in why[unverified["set_id"]]
    assert "id_ownership" in why[foreign["set_id"]] and "live_source" in why[dead["set_id"]]
    assert db[SETS].count_documents({"set_id": {"$in": [good1["set_id"], good2["set_id"]]}, "status": "published"}) == 2


def test_countgate_stops_a_big_cut_without_a_reason(pydb):
    db, _ = pydb
    before = db[SETS].count_documents({"chapter_id": CH_C, "status": "published"})
    half = list(db[SETS].find({"chapter_id": CH_C, "status": "published"}, {"_id": 0, "imported_at": 0, "batch_id": 0}).limit(before // 2))
    with pytest.raises(importer.CountgateAlert):
        importer.import_batch(half, "*", db=db, replace=True)
    assert db[SETS].count_documents({"chapter_id": CH_C, "status": "published"}) == before
    assert db["match_import_log"].count_documents({"kind": "countgate_alert"}) >= 1


# ---------------------------------------------------------------- API
@pytest.mark.asyncio
async def test_catalog_sets_cursor_etag_packs_schema_rules(api):
    c, _ = api
    cat = (await c.get("/catalog")).json()
    jee = next(e for e in cat["exams"] if e["exam"] == "JEE")
    ceil = {ch["chapter_id"]: ch["content_ceiling"] for s in jee["subjects"] for ch in s["chapters"]}
    assert ceil[CH_P] == 70 and ceil[CH_C] == 90 and any(s["subject"] == "Mathematics" for s in jee["subjects"])
    ids, cur = [], None
    while True:
        d = (await c.get("/sets", params={"chapter": CH_P, "level_min": 30, "level_max": 60, "limit": 4, **({"cursor": cur} if cur else {})})).json()
        assert all(30 <= x["level"] <= 60 for x in d["items"])
        ids += [x["set_id"] for x in d["items"]]
        if not (cur := d["next_cursor"]):
            break
    assert ids and len(ids) == len(set(ids))
    r = await c.get("/sets", params={"chapter": CH_P, "level_min": 30, "level_max": 60})
    r2 = await c.get("/sets", params={"chapter": CH_P, "level_min": 30, "level_max": 60}, headers={"If-None-Match": r.headers["etag"]})
    assert r2.status_code == 304 and r2.content == b""
    p1, p2 = await c.get(f"/packs/{CH_C}"), await c.get(f"/packs/{CH_C}")
    body = json.loads(gzip.decompress(p1.content))
    assert p1.headers["content-type"] == "application/gzip" and body["version"] == p1.headers["x-match-pack-version"] == p2.headers["x-match-pack-version"]
    assert len(body["sets"]) >= 40  # Chemistry pilot after the W3 gates (47 v0 sets, a few refused by the newer gates)
    nf = await c.get("/packs/jee-phy-11-nope")
    assert nf.status_code == 404 and nf.json()["error"]["code"] == "unknown_chapter"
    assert (await c.get("/sets", params={"chapter": "nope"})).json()["error"]["code"] == "unknown_chapter"
    assert (await c.get("/schema")).json()["schema"]["title"].startswith("Match set v1")
    ru = (await c.get("/rules")).json()
    assert ru["rules_version"] == "1.0.1" and ru["supported"] == {"1.0.0": 4, "1.0.1": 5} and "L31" in ru["text"]


def _play(cfg, sets, seed=5):
    s, _ = start(cfg, sets)
    rs, mv = seed_state(seed), []
    while not s["over"] and len(mv) < 3000:
        r, rs = rng_next(rs)
        mv.append(DIRS[int(r * 4)])
        s, _ = move(s, mv[-1], sets)
    return s, {"rules_version": cfg["rules_version"], "config": cfg, "moves": "".join(d[0].upper() for d in mv), "n": len(mv)}


@pytest.mark.asyncio
async def test_sessions_replay_tamper_and_errors_with_no_side_effects(api):
    c, db = api
    counts = {n: db[n].count_documents({}) for n in db.list_collection_names() if n != SESSIONS}
    st = await c.post("/sessions", json={"chapter_id": CH_P, "level": 40}, headers=G1)
    assert st.status_code == 201
    d = st.json()
    assert d["config"]["rules_version"] == "1.0.1" and d["seed"] == d["config"]["seed"] and d["dealt_set_ids"]
    sets = db[PACKS].find_one({"content_hash": d["config"]["content_hash"]})["sets"]
    s, log = _play(d["config"], sets)
    f = (await c.post(f"/sessions/{d['session_id']}/finish", json={"log": log, "summary": {"score": s["score"] + 999}}, headers=G1)).json()
    assert f["verified"]["score"] == s["score"] and "client_mismatch" in f["flags"] and f["mismatch_fields"] == ["score"]
    assert db[SESSIONS].find_one({"session_id": d["session_id"]})["verified"]["score"] == s["score"]
    again = await c.post(f"/sessions/{d['session_id']}/finish", json={"log": log}, headers=G1)
    assert again.status_code == 409 and again.json()["error"]["code"] == "already_finished"
    d2 = (await c.post("/sessions", json={"chapter_id": CH_P, "level": 40}, headers=G1)).json()
    other = await c.post(f"/sessions/{d2['session_id']}/finish", json={"log": log}, headers=G2)
    assert other.status_code == 403 and other.json()["error"]["code"] == "forbidden"
    bad = dict(log, rules_version="1.0.0", config=dict(d2["config"], rules_version="1.0.0", tuning=4))
    mm = await c.post(f"/sessions/{d2['session_id']}/finish", json={"log": bad}, headers=G1)
    assert mm.status_code == 409 and mm.json()["error"]["code"] == "rules_version_mismatch" and db[SESSIONS].find_one({"session_id": d2["session_id"]})["status"] == "open"
    tam = await c.post(f"/sessions/{d2['session_id']}/finish", json={"log": log}, headers=G1)  # d's seed, not d2's
    assert tam.status_code == 422 and tam.json()["error"]["code"] == "config_mismatch"
    db[SESSIONS].update_one({"session_id": d2["session_id"]}, {"$set": {"expires_at": datetime.now(timezone.utc) - timedelta(minutes=1)}})
    _, log2 = _play(d2["config"], sets)
    ex = await c.post(f"/sessions/{d2['session_id']}/finish", json={"log": log2}, headers=G1)
    assert ex.status_code == 410 and ex.json()["error"]["code"] == "expired"
    assert (await c.post("/sessions", json={"chapter_id": CH_P, "level": 40})).json()["error"]["code"] == "unauthorized"
    # REQ-9121: no rewards / XP / rank / streak - every other collection is untouched
    assert {n: db[n].count_documents({}) for n in db.list_collection_names() if n != SESSIONS} == counts


# ---------------------------------------------------------------- docs + boundary
def test_openapi_documents_every_v1_route_under_match_v1():
    from server import app
    spec = app.openapi()
    v1 = {p: ops for p, ops in spec["paths"].items() if p.startswith("/api/match/v1/") and "/pilot/" not in p}
    assert set(v1) >= {"/api/match/v1/catalog", "/api/match/v1/sets", "/api/match/v1/packs/{chapter}", "/api/match/v1/schema", "/api/match/v1/rules",
                       "/api/match/v1/sessions", "/api/match/v1/sessions/{session_id}/finish"}
    for p, ops in v1.items():
        for op in ops.values():
            assert op["tags"] == ([next(t for pre, t in (("/api/match/v1/duels", "match-v1-duels"), ("/api/match/v1/rooms", "match-v1-rooms"),
                                                          ("/api/match/v1/gangwars", "match-v1-gangwar"), ("/api/match/v1/cups", "match-v1-cups"),
                                                          ("/api/match/v1/boards", "match-v1-boards"), ("/api/match/v1/learning", "match-v1-learning"),
                                                          ("/api/match/v1/stats", "match-v1-stats")) if p.startswith(pre))]
                                  if p.startswith(("/api/match/v1/duels", "/api/match/v1/rooms", "/api/match/v1/gangwars", "/api/match/v1/cups", "/api/match/v1/boards",
                                                   "/api/match/v1/learning", "/api/match/v1/stats")) else ["match-v1"]), p
            assert "example" in json.dumps(op) or "examples" in json.dumps(spec["components"]), p


def test_module_boundary():
    root = pathlib.Path("/app/backend")
    # The W1 paid pilot builders are offline tools (closed buckets) that read the witcards generation engine; the runtime
    # (router, api_v1, store, importer, engine, identity, ...) may never import them, and only identity.py crosses to the app.
    builders = {"pilot.py", "pilot2.py", "pilot3.py", "factory.py", "factory2.py", "regate.py", "repair2.py", "w10.py", "w12.py", "neet134.py", "neet134b.py"}  # neet134.py: P134 offline NEET Match builder  # w12.py: P113 offline audit tool, like w10  # w10.py: 99 offline QA/audit tool; factory.py, regate.py: W3 offline content builders (lane-run); factory2.py, repair2.py: W4
    bad = []
    for f in (root / "features/match").rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            mods += [f"{node.module}.{a.name}" for a in node.names] if isinstance(node, ast.ImportFrom) and node.module == "features.match" else []
            for m in mods:
                if f.name not in builders and m.startswith("features.match.pilot"):
                    bad.append(f"{f.name}: runtime imports builder {m}")
                if m.startswith("features.") and not m.startswith("features.match") and f.name not in builders and not (f.name == "identity.py" and m in ("features.accounts.router", "features.duels.social", "features.duels.duels")) \
                    and m not in {"rewards.py": ("features.rewards.service", "features.trophy.trophy", "features.daily.daily", "features.colleges"),  # pre-deploy: mode.dev_routes()
                                  "api.py": ("features.colleges",),  # 97a/c: RF award helpers + the test-player rule
                                  "economy.py": ("features.rewards.service",),
                                  "boards.py": ("features.daily", "features.daily.daily", "features.trophy.trophy"),  # 97c: dclock, is_test, week_of
                                  "cups.py": ("features.cups.clock", "features.cups.cups", "features.colleges"),  # 97c: RF cup clock/bracket/gem helpers (pure)
                                  "learning.py": ("features.daily",),
                                  "period.py": ("features.daily",),  # phase 140: the Boards + Cups period start on the dclock (as boards.py)
                                  "release.py": ("features.colleges",),
                                  "portal.py": ("features.colleges",)}.get(f.name, ()):  # 97c: RF cup clock/bracket/gem helpers (pure)  # 96a social adapter; 97a reuses RF award helpers
                    bad.append(f"{f.name}: {m}")
    outside = [str(f) for f in root.rglob("*.py") if ".venv" not in str(f) and "features/match" not in str(f) and not f.name.startswith("test_")
               and not ({"tests", "e1_tests"} & set(f.parts))  # test helpers may drive Match
               and "features.match" in f.read_text(errors="ignore")]
    assert bad == [] and outside == [str(root / "server.py")], (bad, outside)
    assert open(root / "server.py").read().count("include_router(match_router") == 1
    eng = pathlib.Path("/app/frontend/src/match/engine")
    ui = re.compile(r"""from\s+["'](react|react-native|expo[\w/-]*|@expo/[\w/-]+)["']""")
    assert not [f for f in eng.rglob("*.ts") if ui.search(f.read_text())]
    assert os.path.exists(root / "features/match/RULES_v1.md")
