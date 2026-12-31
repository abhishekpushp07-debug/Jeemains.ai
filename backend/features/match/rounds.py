"""Phase 94c (owner 21 Dec): rules 2.0.0 timed rounds - server-side deck rotation, round sessions, verified finish, per-player best.
Rotation is deterministic from (player, chapter, level, round_no) and the player's seen history: sets in the level window the
player has never seen first, then the least recently seen; a set of a failed round comes back 2 rounds later (within 3)."""
import asyncio
import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from fastapi.responses import JSONResponse

from features.match.engine.core import cap_for, content_ceiling, level_window
from features.match.engine.v1 import MatchError
from features.match.engine.v2 import RULES_TUNING, RULES_V2, make_round_config, replay_round
from core.db import get_db
from features.match import rewards
from features.match.store import SESSIONS

SEEN, BEST = "match_v2_seen", "match_v2_best"
SESSION_TTL = timedelta(hours=24)
FAIL_RETURN, WALL_SLACK_MS = 2, 2000


def max_entries(cfg: dict) -> int:
    """root 22 Dec (phase 95 resume bug): the legal maximum log length - every entry takes >= 80 ms and the clock cannot pass the base
    limit plus one 15 s extension per life (L100: (129 s + 5 x 15 s) / 80 ms = 2,550). No-op swipes are legal entries."""
    from features.match.engine.v2 import MIN_DELTA_MS, TIMEOUT_EXTEND_MS
    return (cfg["time_limit_s"] * 1000 + cfg["lives"] * TIMEOUT_EXTEND_MS) // MIN_DELTA_MS


def _err(status: int, code: str, msg: str):
    return JSONResponse({"error": {"code": code, "message": msg}}, status_code=status)


def _h(*parts) -> int:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def spare_ids(pool: list, window: list, level: int) -> list:
    """phase 99: the chapter's sets outside the window, nearest level first (only used when conflict pairs leave a deck short)"""
    w = set(window)
    return [x["set_id"] for x in sorted(pool, key=lambda x: (abs(x["level"] - level), x["set_id"])) if x["set_id"] not in w]


def rich_ids(pool: list, window: list, cap: int, chapter_ids: list):
    """root 30 Dec (P134b close): on NEET chapters the composer prefers sets with 3+ tiles when the window holds at least a full
    deck of them; 2-tile sets still rotate in after them (RULES_v2 allows 2-fact sets). JEE decks are unchanged (None)."""
    if not chapter_ids or not all(c.startswith("neet-") for c in chapter_ids):
        return None
    w = set(window)
    rich = {x["set_id"] for x in pool if x["set_id"] in w and len(x.get("fact_pool") or []) >= 3}
    return rich if len(rich) >= cap else None


def rotate(window_ids: list, cap: int, seen: dict, player: str, key: str, level: int, round_no: int, conflicts: dict | None = None, taken=(), spare=(), rich=None) -> list:
    """seen: set_id -> {"last_round", "failed_round"}. Deterministic: due failures (oldest first), unseen, least recently seen.
    phase 99 (W10): conflicts (features.match.conflicts) - a set that conflicts with one already picked (or with `taken`) is
    skipped and the next one in the same order tops the deck up; if the window runs out (a small window holding a pair),
    `spare` (the chapter's other sets, nearest level first) tops it up. Without conflicts the deck is exactly as before."""
    tie = lambda sid: _h(player, key, level, round_no, sid)  # noqa: E731
    due = sorted((sid for sid in window_ids if seen.get(sid, {}).get("failed_round") is not None and round_no >= seen[sid]["failed_round"] + FAIL_RETURN),
                 key=lambda sid: (seen[sid]["failed_round"], tie(sid)))
    thin = lambda sid: rich is not None and sid not in rich  # noqa: E731  (3+ tile sets first, when there are enough)
    unseen = sorted((sid for sid in window_ids if sid not in seen), key=lambda sid: (thin(sid), tie(sid)))
    old = sorted((sid for sid in window_ids if sid in seen and sid not in due), key=lambda sid: (seen[sid].get("last_round", -1), thin(sid), tie(sid)))
    if conflicts:
        from features.match.conflicts import compatible
        got = compatible(due + unseen + old, conflicts, taken)[:cap]
        if len(got) < cap:
            got += compatible([x for x in spare if x not in got], conflicts, list(taken) + got)[:cap - len(got)]
        return sorted(got)
    out = []
    for sid in due + unseen + old:
        if sid not in out:
            out.append(sid)
    return sorted(out[:cap])


async def start(who: dict, ids: list, chs: list, cfg1: dict, content: list, level: int, revise: bool = False, replay: dict | None = None):
    from features.match import learning
    db = get_db()
    key = ",".join(ids)
    pid = who["player_id"]
    round_no = await db[SESSIONS].count_documents({"player_id": pid, "chapter_key": key, "config.rules_version": {"$in": list(RULES_TUNING)}})
    cap = cap_for(level)
    pool = await learning.dealable(content, db)  # phase 98a: paused sets are never dealt (the pinned pack still replays the deck)
    window = sorted(x["set_id"] for x in level_window(pool, min(level, content_ceiling(pool)), cap)["sets"]) if pool else []
    seen = {d["set_id"]: d async for d in db[SEEN].find({"player_id": pid, "chapter_key": key}, {"_id": 0})}
    head = []
    if revise:  # phase 98a: due sets first (oldest due first), up to the level's deck size, topped up by the normal rotation
        head = await learning.due_ids(pid, ids, {x["set_id"] for x in pool}, db)
        if not head:
            return _err(409, "nothing_due", "Nothing to revise — nice!")
    from features.match.conflicts import compatible, conflict_map
    cmap = await conflict_map(window + head, db)  # phase 99 (W10): two anchors of one conflict pair never share a round
    head = compatible(head, cmap)[:cap]
    spare = spare_ids(pool, window, level) if cmap else []
    if spare:
        cmap = await conflict_map(window + head + spare, db)
    rich = rich_ids(pool, window, cap, ids)
    deck = sorted(head + rotate([w for w in window if w not in head], cap - len(head), seen, pid, key, level, round_no, cmap, head, spare, rich)) if len(head) < cap else sorted(head)
    seed, note, rules = _h(pid, key, level, round_no), None, RULES_V2
    if replay:  # phase 120b (REQ-12003/12007): the same deck and seed (= the same board); a set no longer live -> this chapter's current round
        old = replay["config"]
        if set(old["deck_set_ids"]) <= {x["set_id"] for x in pool}:
            deck, seed, round_no, rules = sorted(old["deck_set_ids"]), old["seed"], old["round_no"], old["rules_version"]  # phase 140: a replay keeps its rules (tv6 stays tv6)
            if replay.get("content_hashes") != {ch["chapter_id"]: ch["content_hash"] for ch in chs}:
                note = "Is chapter ka content update hua hai: wahi sets, naya version."
        else:
            note = "Is round ke kuch sets ab live nahi hain, isliye is chapter ka current round khel rahe ho."
    if not deck:
        return _err(404, "no_deck", "no dealable sets at this level")
    cfg = make_round_config(seed, level, ids[0], deck, round_no, content_hash=cfg1.get("content_hash"),
                            chapter_ids=cfg1.get("chapter_ids"), excluded_set_ids=cfg1.get("excluded_set_ids"), rules=rules)
    if revise:
        cfg["revise"] = True  # pinned: the finish compares the whole config (and duels' config_hash covers every key)
    now = datetime.now(timezone.utc)
    sid = "mr_" + uuid.uuid4().hex
    await db[SESSIONS].insert_one({"session_id": sid, "player_id": pid, "player_kind": who["kind"], "chapter_id": ids[0], "chapter_ids": ids, "chapter_key": key,
                                   "content_hashes": {ch["chapter_id"]: ch["content_hash"] for ch in chs}, "config": cfg, "status": "open",
                                   "created_at": now, "expires_at": now + SESSION_TTL, **({"revise": True} if revise else {}),
                                   **({"replay_of": replay["session_id"]} if replay else {})})
    best = await db[BEST].find_one({"player_id": pid, "chapter_key": key}, {"_id": 0, "score": 1, "stars": 1, "level": 1})
    by = {x["set_id"]: x for x in content}
    return JSONResponse({"session_id": sid, "seed": cfg["seed"], "config": cfg, "rules_version": cfg["rules_version"], "time_limit_s": cfg["time_limit_s"],
                         "deck_set_ids": cfg["deck_set_ids"], "round_no": round_no, "best": best, "revise": revise, "revise_set_ids": sorted(head),
                         **({"replay_of": replay["session_id"], "replay_note": note} if replay else {}), "sets": [by[i] for i in cfg["deck_set_ids"]],
                         "expires_at": (now + SESSION_TTL).isoformat()}, status_code=201)


def _verify(log: dict, content: list) -> dict:
    r, _, tos = replay_round(log, content, keep_events=False)
    return {"score": r["score"], "stars": r["stars"], "cleared": r["over"] == "cleared", "over": r["over"] or None, "time_bonus": r["timeBonus"],
            "timeouts": tos, "elapsed_ms": r["elapsedMs"], "limit_ms": r["limitMs"], "lives_left": r["session"]["lives"], "moves": r["session"]["moves"],
            "undo_used": r["undoLeft"] == 0, "hint_used": r["hintLeft"] == 0, "sets_completed": [c["set"] for c in r["session"]["completed"]],
            "state_sha256": hashlib.sha256(__import__("json").dumps(r, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()}


def range_problem(v: dict, cfg: dict) -> str | None:
    """Phase 113 (REQ-11310): the replayed result must sit inside what this round could produce - a second check on top of
    the server replay (an engine or pack fault never books a result that no real round can have)."""
    deck = set(cfg.get("deck_set_ids") or [])
    if not isinstance(v.get("score"), int) or v["score"] < 0:
        return "score below 0"
    if v.get("stars") not in (0, 1, 2, 3):
        return "stars outside 0-3"
    if not set(v.get("sets_completed") or []) <= deck:
        return "a completed set is not in this round's deck"
    if v.get("elapsed_ms", 0) < 0 or v.get("time_bonus", 0) < 0:
        return "negative time"
    if v.get("cleared") and v.get("over") != "cleared":
        return "cleared without a cleared board"
    if not 0 <= v.get("lives_left", 0) <= cfg.get("lives", 5):
        return "lives outside the round's range"
    return None


async def duplicate(doc: dict, log: dict, who: dict):
    """REQ-11310: the same log sent again (a retry after a lost reply, a double tap) gets the first answer back - no second
    booking, no error. A different log for a finished session stays 409 already_finished."""
    db = get_db()
    doc = await db[SESSIONS].find_one({"session_id": doc["session_id"]}, {"_id": 0}) or doc
    old = doc.get("log") or {}
    if doc.get("status") != "finished" or old.get("moves") != log.get("moves") or old.get("ms") != log.get("ms") or old.get("tail_ms") != log.get("tail_ms"):
        return _err(409, "already_finished", "this session was already finished")
    v = doc["verified"]
    best = await db[BEST].find_one({"player_id": doc["player_id"], "chapter_key": doc["chapter_key"]}, {"_id": 0, "score": 1, "stars": 1, "level": 1})
    prev = await db["rf_awards"].find_one({"uid": who["uid"], "ref": f"match:solo:{doc['session_id']}"}, {"_id": 0, "reward": 1})
    return {"session_id": doc["session_id"], "status": "finished", "verified": True, "score": v["score"], "stars": v["stars"], "cleared": v["cleared"],
            "next_level": doc.get("next_level"), "best": best, "time_bonus": v["time_bonus"], "timeouts": v["timeouts"], "elapsed_ms": v["elapsed_ms"], "result": v,
            "reward": (prev or {}).get("reward") or rewards.zero("already counted"), "duplicate": True}


async def finish(doc: dict, log: dict, who: dict):
    from features.match import multi
    from features.match.store import PACKS
    db = get_db()
    want = doc["config"]["rules_version"]  # phase 140: a round finishes under the rules it started with
    if log.get("rules_version") != want or (log.get("config") or {}).get("rules_version") != want:
        return _err(409, "rules_version_mismatch", f"log rules {log.get('rules_version')}, this session plays rules {want}")
    if log.get("config") != doc["config"]:
        return _err(422, "config_mismatch", "the log's config is not this round's (seed, level, deck are server-chosen)")
    if not isinstance(log.get("moves"), str):
        return _err(422, "bad_moves", "moves must be a string of entries (U D L R Z H)")
    if len(log["moves"]) > max_entries(doc["config"]):
        return _err(422, "log_too_long", f"{len(log['moves'])} entries; this round allows at most {max_entries(doc['config'])} (time limit + extensions ÷ 80 ms)")
    ms, tail = log.get("ms"), log.get("tail_ms")
    if not isinstance(ms, list) or not isinstance(tail, int) or any(not isinstance(m, int) for m in ms):
        return _err(422, "bad_timer", "ms must be a list of integer deltas and tail_ms an integer")
    created = doc["created_at"] if doc["created_at"].tzinfo else doc["created_at"].replace(tzinfo=timezone.utc)
    wall = (datetime.now(timezone.utc) - created).total_seconds() * 1000
    if wall < sum(ms) + tail - WALL_SLACK_MS:
        return _err(422, "bad_timer", f"the round's clock ({sum(ms) + tail} ms) is longer than the wall clock since the start ({int(wall)} ms)")
    packs = [{"chapter": c, "sets": (await db[PACKS].find_one({"content_hash": h}, {"_id": 0, "sets": 1}))["sets"]} for c, h in doc["content_hashes"].items()]
    content = multi.merged(packs, doc["config"].get("excluded_set_ids") or [])
    try:
        v = await asyncio.to_thread(_verify, log, content)
    except MatchError as e:  # phase 97a: an unverified log pays nothing (shown, not booked: a corrected log may still finish the round)
        return JSONResponse({"error": {"code": e.code, "message": str(e)}, "reward": rewards.zero("not verified")},
                            status_code=409 if e.code == "rules_version_mismatch" else 422)
    cfg, key, pid = doc["config"], doc["chapter_key"], doc["player_id"]
    bad = range_problem(v, cfg)
    if bad:
        return JSONResponse({"error": {"code": "out_of_range", "message": bad}, "reward": rewards.zero("not verified")}, status_code=422)
    lvl = cfg["level"]
    next_level = min(100, lvl + 1) if v["cleared"] else lvl
    res = await db[SESSIONS].update_one({"session_id": doc["session_id"], "status": "open"}, {"$set": {
        "status": "finished", "finished_at": datetime.now(timezone.utc), "verified": v, "next_level": next_level,
        "log": {"moves": log["moves"], "ms": ms, "tail_ms": tail, "timeouts": log.get("timeouts")}}})
    if not res.modified_count:
        return await duplicate(doc, log, who)  # a concurrent identical submit gets the first answer
    for sid in cfg["deck_set_ids"]:  # the rotation's history
        await db[SEEN].update_one({"player_id": pid, "chapter_key": key, "set_id": sid},
                                  {"$set": {"last_round": cfg["round_no"], "failed_round": None if v["cleared"] else cfg["round_no"]}, "$inc": {"seen": 1}}, upsert=True)
    from features.match import learning
    await learning.record_safe(who, f"solo:{doc['session_id']}", log, content, db)  # phase 98a: outcomes + Leitner, verified rounds only
    best = await db[BEST].find_one({"player_id": pid, "chapter_key": key}, {"_id": 0})
    replay = bool(doc.get("replay_of"))  # phase 120b (REQ-12008): a replay is practice - no new best, no phoenix diamonds
    if not replay and v["cleared"] and (not best or (v["score"], v["stars"]) > (best.get("score", 0), best.get("stars", 0)) or lvl > best.get("level", 0)):
        nb = {"score": max(v["score"], (best or {}).get("score", 0)), "stars": max(v["stars"], (best or {}).get("stars", 0)), "level": max(lvl, (best or {}).get("level", 0))}
        await db[BEST].update_one({"player_id": pid, "chapter_key": key}, {"$set": {**nb, "at": datetime.now(timezone.utc)}}, upsert=True)
        best = nb
    best = {k: best[k] for k in ("score", "stars", "level")} if best else None
    from features.match.store import CHAPTERS
    exam = (await db[CHAPTERS].find_one({"chapter_id": doc.get("chapter_id") or next(iter(doc["content_hashes"]))}, {"_id": 0, "exam": 1}) or {}).get("exam")
    reward = await rewards.award_match(db, who["uid"], f"match:solo:{doc['session_id']}", "solo", exam, v, level_key=f"{key}:L{lvl}",
                                   **({"gems": {}} if replay else {}))  # phase 97a: only this request finished it
    return {"session_id": doc["session_id"], "status": "finished", "verified": True, "score": v["score"], "stars": v["stars"], "cleared": v["cleared"],
            "next_level": next_level, "best": best, "time_bonus": v["time_bonus"], "timeouts": v["timeouts"], "elapsed_ms": v["elapsed_ms"], "result": v,
            "reward": reward}
