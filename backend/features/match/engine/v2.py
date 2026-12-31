"""Phase 94c (owner 21 Dec): Match rules 2.0.0 - timed rounds (port of src/match/engine/v2.ts; same names in snake_case)."""
import math

from .core import move, new_game
from .v1 import MatchError

RULES_V2 = "3.0.0"  # Phase 140: 300 s rounds + the wall at 40 % (tuning 7) for new rounds
TUNING_V2 = 7
RULES_TUNING = {"2.0.0": 6, "3.0.0": 7}  # an older round (a replay, a duel started before) plays its own rules


def time_limit_s(rules: str, level) -> int:
    return 29 + _lvl(level) if rules == "2.0.0" else 300
TIMEOUT_EXTEND_MS, MIN_DELTA_MS, HINT_COST, TIME_BONUS_PER_S = 15000, 80, 10, 2
L2D = {"U": "up", "D": "down", "L": "left", "R": "right"}


def _lvl(level) -> int:
    return max(1, min(100, int(math.floor(level + 0.5))))


def time_limit_ms(level, rules: str = RULES_V2) -> int:
    return time_limit_s(rules, level) * 1000


def make_round_config(seed: int, level: int, chapter_id: str, deck_set_ids: list, round_no: int, content_hash: str | None = None,
                      chapter_ids: list | None = None, excluded_set_ids: list | None = None, rules: str = RULES_V2) -> dict:
    lv = _lvl(level)
    c = {"rules_version": rules, "tuning": RULES_TUNING[rules], "rows": 5, "cols": 5, "lives": 5, "seed": seed & 0xFFFFFFFF, "level": lv, "chapter_id": chapter_id}
    if content_hash:
        c["content_hash"] = content_hash
    if chapter_ids and len(chapter_ids) > 1:
        c["chapter_ids"], c["excluded_set_ids"] = sorted(chapter_ids), sorted(excluded_set_ids or [])
    c.update(deck_set_ids=sorted(deck_set_ids), round_no=round_no, time_limit_s=time_limit_s(rules, lv))
    return c


def _check(c: dict) -> None:
    if c.get("rules_version") not in RULES_TUNING:
        raise MatchError("rules_version_mismatch", f"log rules {c.get('rules_version')}, rounds play {RULES_V2}")
    if c.get("tuning") != RULES_TUNING[c["rules_version"]] or c.get("time_limit_s") != time_limit_s(c["rules_version"], c.get("level", 0)) or not isinstance(c.get("deck_set_ids"), list) or not c["deck_set_ids"]:
        raise MatchError("bad_config", "bad 2.0.0 config")
    if not (3 <= c["rows"] <= 8 and 3 <= c["cols"] <= 8 and 1 <= c["lives"] <= 9 and 1 <= c["level"] <= 100):
        raise MatchError("bad_config", "config out of range")


def deck_content(c: dict, content: list) -> list:
    by = {x["set_id"]: x for x in content}
    return [by[i] for i in c["deck_set_ids"] if i in by]


def _tiles(s):
    total = sum(len(f) for f in s["facts"].values())
    done = sum(len(s["facts"].get(c["set"], [])) for c in s["completed"]) + sum(len(t.get("absorbed") or []) for t in s["board"] if t and t["kind"] == "anchor")
    return total, total - done


def _settle(r: dict) -> dict:
    tot, left = _tiles(r["session"])
    out = dict(r, tilesTotal=tot, tilesLeft=left)
    s = r["session"]
    if not out["over"] and s["over"] == "cleared":
        out["over"] = "cleared"
    if not out["over"] and (s["over"] == "full" or s["lives"] <= 0):
        out["over"] = "lives"
    bonus = stars = 0
    if out["over"] == "cleared":
        left_ms = max(0, out["limitMs"] - out["elapsedMs"])
        bonus = TIME_BONUS_PER_S * (left_ms // 1000)
        if s.get("tv", 0) >= 7:  # REQ-14010: rules 3.0.0 caps the time bonus at the round's pair points (0 when they are <= 0)
            pair = sum(c["points"] for c in s["completed"])
            out["pairPoints"], out["timeBonusCapped"] = pair, bonus > max(0, pair)
            bonus = min(bonus, max(0, pair))
        lost = out["lives0"] - s["lives"]
        stars = 3 if lost == 0 and left_ms * 2 >= out["baseMs"] else 2 if lost <= 1 else 1
    out["timeBonus"], out["stars"] = bonus, stars
    out["score"] = max(0, s["score"] - (0 if r["hintLeft"] else HINT_COST)) + bonus
    return out


def start_round(config: dict, content: list):
    _check(config)
    s, ev = new_game(deck_content(config, content), config["level"], config["seed"], rows=config["rows"], cols=config["cols"], tuning=RULES_TUNING[config["rules_version"]], lives=config["lives"])
    base = config["time_limit_s"] * 1000
    r = _settle({"session": s, "prev": None, "undoable": False, "elapsedMs": 0, "baseMs": base, "limitMs": base, "timeouts": 0, "lives0": config["lives"],
                 "undoLeft": 1, "hintLeft": 1, "tilesTotal": 0, "tilesLeft": 0, "over": False, "stars": 0, "timeBonus": 0, "score": 0})
    return r, ev + ([{"t": "round", "over": r["over"]}] if r["over"] else [])


def _clock(r0: dict, ms: int, events: list) -> dict:
    r = dict(r0, elapsedMs=r0["elapsedMs"] + ms)
    while not r["over"] and r["elapsedMs"] >= r["limitMs"]:
        s = dict(r["session"], lives=r["session"]["lives"] - 1)
        r = dict(r, session=s, limitMs=r["limitMs"] + TIMEOUT_EXTEND_MS, timeouts=r["timeouts"] + 1, undoable=False, prev=None)
        events.append({"t": "timeout", "lives": s["lives"], "limitMs": r["limitMs"]})
        if s["lives"] <= 0:
            r = _settle(dict(r, over="lives"))
            events.append({"t": "round", "over": "lives"})
    return r


def tick(r: dict, ms: int):
    if r["over"]:
        return r, []
    ev = []
    return _settle(_clock(r, ms, ev)), ev


def _hint_pair(s):
    anchors = {}
    for t in s["board"]:
        if t and t["kind"] == "anchor":
            anchors[t["set"]] = t["id"]
    for t in s["board"]:
        if t and t["kind"] == "fact" and not t.get("frost") and t["set"] in anchors:
            return t["id"], anchors[t["set"]]
    return None


def step(r0: dict, entry: str, ms: int, content: list):
    if r0["over"]:
        raise MatchError("bad_moves", "entry after the round ended")
    ev = []
    r = _clock(r0, ms, ev)
    if r["over"]:
        return r, ev
    if entry == "Z":
        ok = r["undoLeft"] == 1 and r["undoable"] and r["prev"] is not None
        ev.append({"t": "undo", "ok": ok})
        if ok:
            r = dict(r, session=r["prev"], prev=None, undoable=False, undoLeft=0)
    elif entry == "H":
        hit = _hint_pair(r["session"]) if r["hintLeft"] else None
        ev.append({"t": "hint", "ok": True, "fact": hit[0], "anchor": hit[1]} if hit else {"t": "hint", "ok": False})
        if hit:
            r = dict(r, hintLeft=0)
    else:
        d = L2D.get(entry)
        if not d:
            raise MatchError("bad_moves", f"bad entry {entry}")
        s, e = move(r["session"], d, content)
        ev += e
        if s is not r["session"]:
            risky = any(x["t"] in ("trap", "rescue") for x in e) or s["lives"] < r["session"]["lives"]
            r = dict(r, prev=None if risky else r["session"], undoable=not risky, session=s)
    out = _settle(r)
    if out["over"] and not r0["over"]:
        ev.append({"t": "round", "over": out["over"]})
    return out, ev


def finish_round(r: dict, tail_ms: int):
    return tick(r, tail_ms)


def replay_round(log: dict, content: list, keep_events: bool = True):
    """Exact replay; the log's time-out indices must equal the recomputed crossings (bad_timer). -> (round, events, timeouts)."""
    if log.get("rules_version") not in RULES_TUNING or (log.get("config") or {}).get("rules_version") != log.get("rules_version"):
        raise MatchError("rules_version_mismatch", f"log rules {log.get('rules_version')}, rounds play {RULES_V2}")
    moves, ms, tail = log.get("moves"), log.get("ms"), log.get("tail_ms")
    if not isinstance(moves, str) or not isinstance(ms, list) or len(ms) != len(moves):
        raise MatchError("bad_moves", "one ms delta per entry")
    if any(not isinstance(m, int) or isinstance(m, bool) or m < MIN_DELTA_MS for m in ms) or not isinstance(tail, int) or tail < 0:
        raise MatchError("bad_timer", f"deltas must be integers >= {MIN_DELTA_MS} ms")
    c = deck_content(log["config"], content)
    r, ev = start_round(log["config"], content)
    allev, tos = [ev], []
    for i, ch in enumerate(moves):
        r, e = step(r, ch, ms[i], c)
        tos += [i for x in e if x["t"] == "timeout"]
        if keep_events:
            allev.append(e)
    r, e = finish_round(r, tail)
    tos += [len(moves) for x in e if x["t"] == "timeout"]
    if keep_events:
        allev.append(e)
    if r["elapsedMs"] > r["limitMs"]:
        raise MatchError("bad_timer", "elapsed beyond the limit and its extensions")
    if tos != list(log.get("timeouts") or []):
        raise MatchError("bad_timer", f"time-outs {log.get('timeouts')} != crossings {tos}")
    return r, allev, tos
