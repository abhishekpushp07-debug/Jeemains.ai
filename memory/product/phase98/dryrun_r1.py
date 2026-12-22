"""Phase 98 R1 dry run: production-mode starts against SCRATCH databases on the preview pod (port 8097), never the real preview DB.
  (a) empty DB (first production start)  (b) DB pre-filled with the OLD bundle (40 witcards, no Match) = today's production
  (c) restart of (b): idempotency, 0 changes.
COLLEGES_MODE=production is set ONLY in the scratch server's own environment; the real preview backend stays in preview mode.
Backups stay idle (no Supabase settings in the scratch server). The scratch DBs are dropped at the end.

    cd /app/backend && python3 /app/memory/product/phase98/dryrun_r1.py"""
import gzip
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import httpx
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from core.config import DB_NAME, MONGO_URL  # noqa: E402

PORT, OLD = 8097, "/tmp/r1_old"
B = f"http://127.0.0.1:{PORT}/api"
client = MongoClient(MONGO_URL)
OUT: dict = {}


def prefill_old(db):
    """today's production: what the OLD bootstrap left (every old bundle collection, inserted as-is)"""
    man = json.load(open(f"{OLD}/manifest.json"))
    for name, m in man["collections"].items():
        src = f"{OLD}/{m['file']}" if os.path.exists(f"{OLD}/{m['file']}") else f"/app/backend/data/bundle/{m['file']}"
        docs = [json.loads(ln) for ln in gzip.open(src, "rt", encoding="utf-8") if ln.strip()]
        for i in range(0, len(docs), 2000):
            db[name].insert_many(docs[i:i + 2000])
    return {n: db[n].count_documents({}) for n in man["collections"]}


def start(dbname):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SUPABASE", "DEV_ROUTES", "MATCH_"))}
    env.update(DB_NAME=dbname, COLLEGES_MODE="production", WC_SCRATCH="r1")
    assert subprocess.run(["pgrep", "-f", f"port {PORT}"], capture_output=True).stdout == b"", "port busy"
    t0 = time.monotonic()
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)], cwd="/app/backend", env=env,
                         stdout=open(f"/tmp/r1_{dbname}.log", "w"), stderr=subprocess.STDOUT, preexec_fn=os.setsid)
    healthy = None
    while time.monotonic() - t0 < 60:
        try:
            if httpx.get(B + "/health", timeout=2).status_code == 200:
                healthy = round(time.monotonic() - t0, 2)
                break
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    probes = []  # health answers while the load runs
    while time.monotonic() - t0 < 600:
        t = time.monotonic()
        h = httpx.get(B + "/health", timeout=10)
        probes.append(round((time.monotonic() - t) * 1000))
        c = httpx.get(B + "/health/content", timeout=10).json()
        if c["status"] not in ("pending", "loading") and c["match_release"]["status"] not in ("idle", "loading"):
            return p, {"healthy_s": healthy, "content_done_s": round(time.monotonic() - t0, 2), "health_ms_during_load_max": max(probes), "health_probes": len(probes),
                       "health_status": h.status_code, "content": c}
        time.sleep(0.5)
    raise RuntimeError("load did not finish in 600 s")


def stop(p):
    os.killpg(p.pid, signal.SIGTERM)
    p.wait(20)


def checks(db, label):
    from features.match.duels import bot
    r: dict = {}
    cat = httpx.get(B + "/match/v1/catalog").json()
    r["portal"] = cat["features"]["portal"]
    jee = next(e for e in cat["exams"] if e["exam"] == "JEE")
    r["jee_dealable_chapters"] = {s["subject"]: sum(1 for c in s["chapters"] if c["set_count"] > 0) for s in jee["subjects"]}
    r["neet_dealable"] = sum(c["set_count"] > 0 for e in cat["exams"] if e["exam"] == "NEET" for s in e["subjects"] for c in s["chapters"])
    g = {"X-Guest-Id": f"pytest-r1-{label}-guest"}
    ch = "jee-phy-11-laws-of-motion"
    s = httpx.post(B + "/match/v1/sessions", json={"chapter_id": ch, "level": 12, "rules_version": "2.0.0"}, headers=g).json()
    row = db["match_v1_chapters"].find_one({"chapter_id": ch})
    pack = db["match_v1_packs"].find_one({"content_hash": row["content_hash"]})["sets"]
    log = bot.play(s["config"], pack, "r1", 0.0, 900)["log"]
    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=900)}})
    f = httpx.post(B + f"/match/v1/sessions/{s['session_id']}/finish", json={"log": log}, headers=g, timeout=30)
    r["solo_finish"] = {"status": f.status_code, "verified": f.json().get("verified"), "cleared": f.json().get("cleared"), "reward": "reward" in f.json()}
    sets = list(db["match_v1_sets"].find({"status": "published", "source_card_ids.0": {"$exists": True}}, {"_id": 0, "source_card_ids": 1}).limit(4000))
    ids = sorted({i for x in sets for i in x["source_card_ids"]})
    ok, miss = 0, []
    for i in range(0, len(ids), 20):
        res = httpx.get(B + "/match/v1/cards", params={"ids": ",".join(ids[i:i + 20])}, timeout=30).json()
        ok += len(res["cards"])
        miss += res["missing"]
    r["open_card"] = {"card_ids": len(ids), "resolved": ok, "missing": len(miss), "missing_sample": miss[:5]}
    old = "wc-phy11-lom-01"  # an old bundle id: hidden in today's content, an alias of its replacement
    live = db["witcards"].find_one({"chapter_id": ch, "hidden": {"$ne": True}, "id": {"$ne": old}}, {"id": 1})["id"]
    phone = {"a": "9876500011", "b": "9876500022", "c": "9876500022"}.get(label, "9876500033")  # (c) = the same student as (b), after the restart
    a = httpx.post(B + "/account/create", json={"name": "Riya Student", "phone": phone, "pin": "4826", "pin2": "4826", "exam": "JEE", "fav_cards": [old, live]})
    tok = a.json().get("token") if a.status_code == 201 else None
    if not tok:
        sg = httpx.post(B + "/account/signin", json={"phone": phone, "pin": "4826"})
        assert sg.status_code == 200, (a.status_code, a.text[:300], sg.text[:300])
        tok = sg.json()["token"]
    H = {"Authorization": f"Bearer {tok}"}
    if label != "c":  # (c) re-reads the stars (b) stored before the restart
        assert httpx.put(B + "/me/favourites", json={"cards": [old, live], "chapters": [ch]}, headers=H).status_code == 200
    r["marks_stored"] = db["witcard_marks"].find_one({}, {"_id": 0, "fav_cards": 1})
    m = httpx.get(B + "/me/witcards", headers=H).json()
    keeper = db["witcards"].find_one({"aliases": old, "hidden": {"$ne": True}}, {"id": 1})
    chapter = httpx.get(B + f"/witcards/chapter/{ch}").json()
    shown = {c["id"] for c in chapter["cards"]}
    r["important_deck"] = {"stored": [old, live], "served": m["fav_cards"], "old_id_maps_to": keeper and keeper["id"],
                           "all_served_in_chapter": all(x in shown for x in m["fav_cards"]), "chapter_cards": len(shown)}
    r["cups_night"] = {"JEE": httpx.get(B + "/match/v1/cups/night", params={"exam": "JEE"}, headers=g).status_code,
                       "NEET": httpx.get(B + "/match/v1/cups/night", params={"exam": "NEET"}, headers=g).status_code}
    r["rapid_fire"] = {p: httpx.get(B + p, headers=H, timeout=30).status_code for p in ("/rf/profile", "/rf/quests", "/rf/trophy/board?exam=JEE", "/rf/league/friends", "/rf/history?exam=JEE")}
    r["stories"] = (lambda x: (x.status_code, len(x.json()["rings"]) if x.status_code == 200 else None))(httpx.get(B + "/stories/rings?exam=JEE", headers=H))
    r["counts"] = {n: db[n].count_documents({}) for n in ("witcards", "story_rings", "webimg_block", "content_cards", "match_v1_chapters", "match_v1_packs", "match_v1_sets", "colleges")}
    r["flags"] = db["match_flags"].find_one({"flag": "portal"}, {"_id": 0, "JEE": 1, "NEET": 1})
    r["flags_log"] = db["match_flags_log"].count_documents({})
    return r


def main():
    names = {"a": DB_NAME + "_scratch_r1a", "b": DB_NAME + "_scratch_r1b"}
    for n in names.values():
        assert n.endswith(("_scratch_r1a", "_scratch_r1b")) and n != DB_NAME
        client.drop_database(n)
    def run(label, dbname):
        p, OUT[label] = start(dbname)
        try:
            OUT[label]["checks"] = checks(client[dbname], label)
        finally:
            stop(p)
    try:
        run("a", names["a"])
        OUT["b_prefill"] = prefill_old(client[names["b"]])
        run("b", names["b"])
        run("c", names["b"])  # restart (b): nothing may change
    finally:
        for n in names.values():
            client.drop_database(n)
        OUT["preview_mode_untouched"] = httpx.get("http://127.0.0.1:8001/api/health/content").json().get("mode")
        json.dump(OUT, open("/app/memory/product/phase98/dryrun_r1.json", "w"), indent=1, default=str)
        print(json.dumps(OUT, indent=1, default=str)[:12000])


if __name__ == "__main__":
    main()
