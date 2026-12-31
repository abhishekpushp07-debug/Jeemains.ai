"""Phase 91 (REQ-9106): the Match engine, ported 1:1 from frontend/src/match/engine/{rng,engine,v1}.ts (rules v1.0.0 = tuning 4;
tunings 0-3 kept for the frozen replays). Pure and deterministic: no I/O, no clock. Tiles, events and sessions are plain dicts
with exactly the keys the TS engine emits, so canonical JSON (sorted keys) is byte-identical across engines (parity harness)."""
import json
import math

M32 = 0xFFFFFFFF
DIRS = ("up", "down", "left", "right")


# ---- rng (mulberry32, uint32 state) ----------------------------------------------------------------------------------------
def _imul(a: int, b: int) -> int:
    return (a * b) & M32


def seed_state(seed: int) -> int:
    h = (seed ^ 0x9E3779B9) & M32
    h = _imul(h ^ (h >> 16), 0x85EBCA6B)
    h = _imul(h ^ (h >> 13), 0xC2B2AE35)
    return (h ^ (h >> 16)) & M32


def rng_next(state: int):
    s = (state + 0x6D2B79F5) & M32
    t = s
    t = _imul(t ^ (t >> 15), t | 1)
    t = (t ^ ((t + _imul(t ^ (t >> 7), t | 61)) & M32)) & M32
    return ((t ^ (t >> 14)) & M32) / 4294967296, s


def pick(state: int, n: int):
    r, s = rng_next(state)
    return math.floor(r * n), s


def js_round(x: float) -> int:  # Math.round: nearest, ties toward +infinity
    return math.floor(x + 0.5)


# ---- tables ------------------------------------------------------------------------------------------------------------------
SCORE = {"splash": [0, 0, 10, 30, 60, 100, 150], "comboStep": 0.5, "trap": -20, "frostMoves": 3, "trapsFrom": 30}
LIVES, RESCUE_FREE, MAX_DRAW, MIN_SETS_PER_CAP, ANCHOR_CHANCE = 5, 5, 5, 3, 0.3
ICE_SCALE = {"min": 0.85, "max": 1.3, "p": 0.5}
ESC = {"idle": 40, "long": 660, "ramp": 40}


def _b(up, spawn, af, far, look, ice=None, esc=None):
    d = {"upTo": up, "spawn": spawn, "anchorFirst": af, "far": far, "lookalike": look}
    if ice:
        d["ice"] = {"every": ice[0], "thaw": ice[1]}
    if esc:
        d["escalate"] = dict(esc)
    return d


TUNING = {
    0: [_b(100, [1], False, False, False)],
    1: [_b(30, [1], True, False, False), _b(59, [1, 2], True, True, False), _b(70, [1, 2], True, True, True), _b(100, [2], True, True, True)],
    2: [_b(30, [1], True, False, False, (2, 34)), _b(70, [1, 2], True, True, True, (2, 34)), _b(100, [2], True, True, True, (2, 34))],
    3: [_b(30, [1], True, False, False, (2, 28)), _b(70, [1, 2], True, True, True, (3, 42)), _b(100, [2], True, True, True, (1, 24))],
}
TUNING[4] = [_b(b["upTo"], b["spawn"], b["anchorFirst"], b["far"], b["lookalike"], (b["ice"]["every"], th), ESC)
             for b, th in zip(TUNING[3], (32, 42, 20))]
TUNING[5] = [dict(b, ice=dict(b["ice"]), escalate=dict(b["escalate"])) for b in TUNING[4]]  # rules 1.0.1 (see engine.ts)
TRAPS_FROM_V5 = 31
# tv6 = rules 2.0.0 (timed rounds, see engine.ts): finite deck, no escalation, band ice re-tuned for rounds
TV6_ICE = [{"every": 2, "thaw": 26}, {"every": 2, "thaw": 31}, {"every": 2, "thaw": 48}]  # re-tune 21 Dec (RULES_v2.md)
TUNING[6] = [{"upTo": b["upTo"], "spawn": list(b["spawn"]), "anchorFirst": b["anchorFirst"], "far": b["far"], "lookalike": b["lookalike"], "ice": dict(TV6_ICE[i])}
             for i, b in enumerate(TUNING[5])]
# tv6 deck + opening (root 21 Dec re-tune; engine.ts TV6): facts per set 5 at L1-30, 4 from L31; deck fact budget
# floor(budgetPerS x (29 + L)) trimmed from the set with the most facts; the opening seats every deck anchor, deck facts up to
# openFill tiles, then ice (thaw openThaw, or the game's ice thaw) up to openMin tiles.
TV6 = {"from31": 4, "budgetPerS": 0.08, "openFill": 16, "openMin": 14, "openThaw": 10}
# Phase 140 (engine.ts TV7*): tv7 = tv6 with the wall at 40 % - ice every 5th changed move, thaw 10/12/19, opening ice up to 6
# melting in 4, trap frost 1 move. Scores unchanged.
TV7_ICE = [{"every": 5, "thaw": 10}, {"every": 5, "thaw": 12}, {"every": 5, "thaw": 19}]
TUNING[7] = [{**b, "spawn": list(b["spawn"]), "ice": dict(TV7_ICE[i])} for i, b in enumerate(TUNING[6])]
TV7 = {**TV6, "openMin": 6, "openThaw": 4}
TV7_FROST = 1
TUNING_VERSION = 5


def band_for(level, tv):
    return next(b for b in TUNING[tv] if level <= b["upTo"])


def cap_for(level):
    return 3 if level <= 30 else 4 if level <= 70 else 5


def _tv(s):
    return s.get("tv", 0)


def _min_facts(d):
    return 1 if d.get("kind") == "question" else 2


def _norm(x: str) -> str:
    return " ".join(x.lower().split()).strip()


# ---- content selection -------------------------------------------------------------------------------------------------------
def draw_facts(d, L, floor, lo, hi, mx=MAX_DRAW):
    ok = [f for f in d["fact_pool"] if f["level"] >= floor]
    win = [f for f in ok if lo <= f["level"] <= hi]
    base = win if len(win) >= _min_facts(d) else ok
    return [f["fact_id"] for f in sorted(base, key=lambda f: (abs(f["level"] - L), f["level"], f["fact_id"]))][:mx]


def deck_window(sets, level, seed=0):
    """tv6 (rules 2.0.0): the content IS the round's deck - every set, all its facts up to 5 (nearest the level, any level)."""
    L = max(1, min(100, js_round(level)))
    per = TV6["from31"] if L >= 31 else MAX_DRAW
    got = [x for x in sets if len(draw_facts(x, L, 1, 1, 100, per)) >= _min_facts(x)]
    facts = {x["set_id"]: draw_facts(x, L, 1, 1, 100, per) for x in got}
    ids, mins = sorted(facts), {x["set_id"]: _min_facts(x) for x in got}
    rng = seed_state((seed ^ 0x5BD1E995) & M32)
    total = sum(len(f) for f in facts.values())
    budget = math.inf if TV6["budgetPerS"] is None else math.floor(TV6["budgetPerS"] * (29 + L))
    while total > budget:
        at = ""
        for i in ids:
            if len(facts[i]) > mins[i] and (not at or len(facts[i]) > len(facts[at])):
                at = i
        if not at:
            break
        k, rng = pick(rng, len(facts[at]))  # a seeded fact of that set leaves this round (every fact is dealt over rounds)
        facts[at] = [f for j, f in enumerate(facts[at]) if j != k]
        total -= 1
    return {"window": {"level": L, "lo": 1, "hi": 100, "floor": 1, "widened": False}, "sets": got, "facts": facts}


def level_window(sets, level, cap=None):
    L = max(1, min(100, js_round(level)))
    cap = cap_for(level) if cap is None else cap
    floor = max(1, L - 25)
    lo, hi, widened = max(1, L - 20), min(100, L + 10), False

    def pick_sets():
        return [s for s in sets if lo <= s["level"] <= hi and s["level"] >= floor and len(draw_facts(s, L, floor, lo, hi)) >= _min_facts(s)]
    got, need = pick_sets(), cap * MIN_SETS_PER_CAP
    while len(got) < need and hi < 100:
        hi, widened = min(100, hi + 10), True
        got = pick_sets()
    while len(got) < need and lo > floor:
        lo, widened = max(floor, lo - 5), True
        got = pick_sets()
    window = {"level": L, "lo": lo, "hi": hi, "floor": floor, "widened": widened}
    if widened:
        window["note"] = f"widened to [{lo}, {hi}]: {len(got)} sets"
    return {"window": window, "sets": got, "facts": {s["set_id"]: draw_facts(s, L, floor, lo, hi) for s in got}}


def content_ceiling(sets):
    any_ = 0
    for L in range(100, 0, -1):
        n = len(level_window(sets, L)["sets"])
        if n >= cap_for(L):
            return L
        if not any_ and n > 0:
            any_ = L
    return any_ or 1


# ---- slide -------------------------------------------------------------------------------------------------------------------
def _lines(rows, cols, d):
    out = []
    if d in ("left", "right"):
        for r in range(rows):
            ln = [r * cols + c for c in range(cols)]
            out.append(ln if d == "left" else ln[::-1])
    else:
        for c in range(cols):
            ln = [r * cols + c for r in range(rows)]
            out.append(ln if d == "up" else ln[::-1])
    return out


def _is_fact_of(a, f, need, frost_blocks=False):
    return (a["kind"] == "anchor" and f["kind"] == "fact" and a["set"] == f["set"] and bool(f.get("fact")) and not (frost_blocks and f.get("frost"))
            and f["fact"] not in (a.get("absorbed") or []) and f["fact"] in need.get(a["set"], []))


def _fact_def(by_id, t):
    d = by_id.get(t["set"])
    if not d:
        return None
    return next((f for f in d["fact_pool"] if f["fact_id"] == t.get("fact")), None)


def _pair_key(by_id, sid, tv):
    d = by_id.get(sid)
    if not d:
        return None
    return (d.get("trap_key") if tv >= 2 else d.get("lookalike_key")) or None


def _copy_tile(t):
    c = dict(t)
    if t.get("absorbed") is not None:
        c["absorbed"] = list(t["absorbed"])
    return c


def _correction(by_id, f, a):
    d = _fact_def(by_id, f)
    tr = (d or {}).get("trap") or None
    if tr and tr.get("anchor_set_id") == a["set"] and tr.get("correction"):
        return tr["correction"]
    fa, aa = by_id.get(f["set"]), by_id.get(a["set"])
    return f"Belongs to {fa['anchor']['text'] if fa else f['set']}, not {aa['anchor']['text'] if aa else a['set']}."


def _slide(s, d, by_id):
    board = [_copy_tile(t) if t else None for t in s["board"]]
    nxt = [None] * len(board)
    events, combos, merged, trapped = [], {}, [], []
    st = {"changed": False, "points": 0}
    segs = []
    for full in _lines(s["rows"], s["cols"], d):
        seg = []
        for cell in full:
            t = board[cell]
            if t and (t.get("frost") or t["kind"] == "ice"):
                if seg:
                    segs.append(seg)
                seg = []
                nxt[cell] = t
            else:
                seg.append(cell)
        if seg:
            segs.append(seg)
    tv = _tv(s)
    look = band_for(s["level"], tv)["lookalike"]

    def is_trap(f, a):
        fd = _fact_def(by_id, f)
        tr = (fd or {}).get("trap") or None
        if tr and tr.get("anchor_set_id") == a["set"]:
            return True
        pk = _pair_key(by_id, f["set"], tv)
        return bool(look and f["set"] != a["set"] and pk and pk == _pair_key(by_id, a["set"], tv))

    def trap_of(a, b):
        if s["level"] < (TRAPS_FROM_V5 if tv >= 5 else SCORE["trapsFrom"]):
            return None
        if b["kind"] == "fact" and a["kind"] == "anchor" and is_trap(b, a):
            return (b, a)
        if a["kind"] == "fact" and b["kind"] == "anchor" and is_trap(a, b):
            return (a, b)
        return None

    fb = tv >= 5  # tv5: a bead frosted earlier in this slide is not absorbed in it
    for line in segs:
        out = []

        def absorb(a, f):
            a["absorbed"] = (a.get("absorbed") or []) + [f[0]["fact"]]
            k = combos.get(a["id"], 0) + 1
            combos[a["id"]] = k
            merged.append((a, f[0], f[1], k))
            st["changed"] = True
        for cell in line:
            t = board[cell]
            if not t:
                continue
            last = out[-1] if out else None
            if last and _is_fact_of(last[0], t, s["facts"], fb):
                absorb(last[0], (t, cell))
                continue
            if last and _is_fact_of(t, last[0], s["facts"], fb):
                out.pop()
                absorb(t, last)
                while out and _is_fact_of(t, out[-1][0], s["facts"], fb):
                    absorb(t, out.pop())
                out.append((t, cell))
                continue
            out.append((t, cell))
            if last and line[len(out) - 1] != cell:
                hit = trap_of(last[0], t)
                if hit and not hit[0].get("frost"):
                    hit[0]["frost"] = TV7_FROST if s.get("tv", 0) >= 7 else SCORE["frostMoves"]
                    trapped.append(hit)
                    st["points"] += SCORE["trap"]
                    st["changed"] = True
                else:
                    events.append({"t": "bump", "tile": t["id"], "into": last[0]["id"], "at": line[len(out) - 1]})
        for i, (tile, frm) in enumerate(out):
            to = line[i]
            nxt[to] = tile
            if to != frm:
                st["changed"] = True
                events.insert(0, {"t": "slide", "tile": tile["id"], "from": frm, "to": to})
    at = {t["id"]: i for i, t in enumerate(nxt) if t}
    for a, f, frm, k in merged:
        events.append(_defined({"t": "merge", "anchor": a["id"], "fact": f["id"], "factId": f["fact"], "set": a["set"], "from": frm, "at": at.get(a["id"]), "combo": k, "points": 0}))
    for f, a in trapped:  # a trapped fact absorbed later in the same slide is off the board: TS `at` is undefined (key dropped)
        events.append(_defined({"t": "trap", "tile": f["id"], "factId": f["fact"], "set": f["set"], "trapSet": a["set"], "anchor": a["id"], "at": at.get(f["id"]),
                                "correction": _correction(by_id, f, a), "points": SCORE["trap"]}))
    events.sort(key=lambda e: (0 if e["t"] == "slide" else 1 if e["t"] == "bump" else 2, e["tile"] if e["t"] == "slide" else 0))
    return {"board": nxt, "events": events, "changed": st["changed"], "combos": combos, "points": st["points"],
            "traps": [{"set": f["set"], "factId": f["fact"], "trapSet": a["set"]} for f, a in trapped]}


def _defined(e):  # JSON.stringify drops undefined values
    return {k: v for k, v in e.items() if v is not None}


def _can_move(s, by_id):
    return any(_slide(s, d, by_id)["changed"] for d in DIRS)


# ---- spawning ----------------------------------------------------------------------------------------------------------------
def _fact_text(by_id, sid, fid):
    d = by_id.get(sid)
    f = next((x for x in d["fact_pool"] if x["fact_id"] == fid), None) if d else None
    return f["text"] if f and f.get("text") is not None else fid


def _active(board):
    return [t["set"] for t in board if t and t["kind"] == "anchor"]


def _choose(s, by_id, rng, prefer_anchor):
    active = _active(s["board"])
    on_board = {_norm(_fact_text(by_id, t["set"], t["fact"])) for t in s["board"] if t and t["kind"] == "fact"}
    facts = []
    for sid in active:
        for f in s["facts"].get(sid, []):
            if f in s["dealt"] or _norm(_fact_text(by_id, sid, f)) in on_board:
                continue
            facts.append((sid, f))
    tv = _tv(s)
    band = band_for(s["level"], tv)
    keys = {by_id[i].get("lookalike_key") for i in active if i in by_id and by_id[i].get("lookalike_key")}
    texts = {_norm(_fact_text(by_id, i, f)) for i in active for f in s["facts"].get(i, [])}
    free = []
    if len(active) < s["cap"]:
        for sid in s["pool"]:
            if sid in s["started"]:
                continue
            d = by_id[sid]
            lk = d.get("lookalike_key")
            if lk and lk in keys:
                clash = [a for a in active if (by_id.get(a) or {}).get("lookalike_key") == lk]
                ok = band["lookalike"] and (tv < 2 or (bool(d.get("trap_key")) and all((by_id.get(a) or {}).get("trap_key") == d.get("trap_key") for a in clash)))
                if not ok:
                    continue
            if any(_norm(_fact_text(by_id, sid, f)) in texts for f in s["facts"].get(sid, [])):
                continue
            free.append(sid)
    pairs = {k for k in (_pair_key(by_id, i, tv) for i in active) if k}
    anchor = next((i for i in free if _pair_key(by_id, i, tv) in pairs), None) if band["lookalike"] else None
    if anchor is None:
        anchor = free[0] if free else None
    roll, r = pick(rng, 1000)
    if anchor and (prefer_anchor or band["anchorFirst"] or not active or not facts or roll < ANCHOR_CHANCE * 1000):
        return {"kind": "anchor", "set": anchor}, r
    if facts:
        i, r = pick(r, len(facts))
        return {"kind": "fact", "set": facts[i][0], "fact": facts[i][1]}, r
    return ({"kind": "anchor", "set": anchor} if anchor else None), r


def _spawn(s, by_id, prefer_anchor=False):
    empty = [i for i, t in enumerate(s["board"]) if not t]
    if not empty:
        return None
    c, s["rng"] = _choose(s, by_id, s["rng"], prefer_anchor)
    if not c:
        return None
    cells = empty
    cols = s["cols"]
    if c["kind"] == "fact" and band_for(s["level"], _tv(s))["far"]:
        ai = next((i for i, t in enumerate(s["board"]) if t and t["kind"] == "anchor" and t["set"] == c["set"]), -1)
        dist = lambda i: abs(i // cols - math.floor(ai / cols)) + abs(i % cols - _jsmod(ai, cols))  # noqa: E731
        best = max(dist(i) for i in empty)
        cells = [i for i in empty if dist(i) == best]
    k, s["rng"] = pick(s["rng"], len(cells))
    tid = s["nextId"]
    s["nextId"] += 1
    tile = {"id": tid, "kind": "anchor", "set": c["set"], "absorbed": []} if c["kind"] == "anchor" else {"id": tid, "kind": "fact", "set": c["set"], "fact": c["fact"]}
    s["board"][cells[k]] = tile
    if c["kind"] == "anchor":
        s["started"].append(c["set"])
    else:
        s["dealt"].append(c["fact"])
    e = {"t": "spawn", "tile": tid, "kind": c["kind"], "set": c["set"]}
    if c.get("fact"):
        e["fact"] = c["fact"]
    e["at"] = cells[k]
    return e


def _jsmod(a, b):  # JS % keeps the dividend's sign (only reachable with ai = -1, never in a legal game)
    return int(math.fmod(a, b))


def _spawn_ice(s, thaw, by_id):
    empty = [i for i, t in enumerate(s["board"]) if not t]
    if not empty:
        return None
    tile = {"id": s["nextId"], "kind": "ice", "set": "", "thaw": thaw}
    s["nextId"] += 1
    if by_id is not None:
        keep = []
        for i in empty:
            s["board"][i] = tile
            ok = _can_move(s, by_id)
            s["board"][i] = None
            if ok:
                keep.append(i)
        empty = keep
        if not empty:
            s["nextId"] -= 1
            return None
    k, s["rng"] = pick(s["rng"], len(empty))
    s["board"][empty[k]] = tile
    return {"t": "spawn", "tile": tile["id"], "kind": "ice", "set": "", "at": empty[k]}


# ---- game --------------------------------------------------------------------------------------------------------------------
def new_game(content, level, seed, rows=5, cols=5, tuning=TUNING_VERSION, lives=LIVES):
    tv = tuning
    lvl = js_round(level)
    eff = max(1, min(100, lvl)) if tv >= 6 else min(lvl, content_ceiling(content)) if tv >= 3 else level
    cap = cap_for(eff if tv >= 4 else level)
    lw = deck_window(content, eff, seed & M32) if tv >= 6 else level_window(content, eff, cap)
    rng = seed_state(seed & M32)
    pool = sorted(x["set_id"] for x in lw["sets"])
    for i in range(len(pool) - 1, 0, -1):
        j, rng = pick(rng, i + 1)
        pool[i], pool[j] = pool[j], pool[i]
    need = cap * MIN_SETS_PER_CAP
    scale = min(ICE_SCALE["max"], max(ICE_SCALE["min"], math.pow(need / max(1, len(lw["sets"])), ICE_SCALE["p"])))
    band_ice = next((b for b in TUNING[tv] if lvl <= b["upTo"]), {}).get("ice")
    s = {"v": 0}
    if tv:
        s["tv"] = tv
    if tv >= 4 and band_ice:
        s["iceThaw"], s["idle"] = js_round(band_ice["thaw"] * scale), 0
    if tv >= 4 and eff < lvl:
        s["ceiling"] = eff
    s.update({"rows": rows, "cols": cols, "level": max(1, min(100, lvl)) if tv >= 3 else lw["window"]["level"], "seed": seed & M32, "rng": rng,
              "cap": cap, "window": lw["window"], "pool": pool, "facts": lw["facts"], "board": [None] * (rows * cols), "nextId": 1,
              "dealt": [], "started": [], "completed": [], "traps": [], "lives": lives, "rescues": [], "score": 0, "moves": 0, "over": False})
    by_id = {x["set_id"]: x for x in content}
    events = []
    if tv >= 6:  # every deck anchor, then deck facts up to openFill tiles; ice tops up to openMin (safe seats only)
        filled = lambda: sum(1 for t in s["board"] if t)  # noqa: E731
        while filled() < TV6["openFill"]:
            e = _spawn(s, by_id, len(s["started"]) < cap)
            if not e:
                break
            events.append(e)
        o = TV7 if tv >= 7 else TV6
        while any(s["board"]) and filled() < o["openMin"]:
            e = _spawn_ice(s, o["openThaw"] if o["openThaw"] is not None else s["iceThaw"], by_id)
            if not e:
                break
            events.append(e)
    else:
        for i in range(cap * 2):
            e = _spawn(s, by_id, i < cap)
            if e:
                events.append(e)
    if not any(s["board"]):
        s["over"] = "cleared"
        events.append({"t": "over", "reason": "cleared"})
    return s, events


def _cleared(s):
    if _tv(s) >= 3:
        return not any(t and t["kind"] != "ice" for t in s["board"]) and None in s["board"]
    return not any(s["board"])


def _rescue(s):
    s["lives"] -= 1
    s["board"] = list(s["board"])
    cells, sets, gone = [], set(), []

    def clear(i):
        t = s["board"][i]
        s["board"][i] = None
        cells.append(i)
        gone.append(t)
        if t["set"]:
            sets.add(t["set"])
        if t["kind"] == "fact":
            s["dealt"] = [f for f in s["dealt"] if f != t["fact"]]

    def by(k):
        return sorted(((t, i) for i, t in enumerate(s["board"]) if t and t["kind"] == k), key=lambda x: x[0]["id"])
    for _t, i in by("fact"):
        if len(cells) >= RESCUE_FREE:
            break
        clear(i)

    def enough():
        return (len(cells) if _tv(s) >= 3 else sum(1 for t in s["board"] if not t)) >= RESCUE_FREE
    for _t, i in by("ice"):
        if enough():
            break
        clear(i)
    for a, i in by("anchor"):
        if enough():
            break
        clear(i)
        for j, t in enumerate(list(s["board"])):
            if t and t["kind"] == "fact" and t["set"] == a["set"]:
                clear(j)
    lst = sorted(sets)
    sc = sorted(cells)
    s["rescues"] = s["rescues"] + [{"move": s["moves"], "sets": lst, "cells": list(sc)}]
    return {"t": "rescue", "cells": list(sc), "sets": lst, "lives": s["lives"], "tiles": sorted(gone, key=lambda t: t["id"])}


def _stuck(s, events):
    if s["lives"] > 0:
        events.append(_rescue(s))
    else:
        s["over"] = "full"
        events.append({"t": "over", "reason": "full"})


def _unstick(s, by_id, events):
    guard = 0
    while not s["over"] and not _can_move(s, by_id) and guard < 40:
        guard += 1
        ice = sorted(((t, i) for i, t in enumerate(s["board"]) if t and t["kind"] == "ice"), key=lambda x: x[0]["id"])
        if ice:
            t, i = ice[0]
            events.append({"t": "melt", "tile": t["id"], "at": i})
            s["board"][i] = None
            continue
        e = _spawn(s, by_id)
        if not e:
            break
        events.append(e)


def move(prev, d, content, by_id=None):
    if prev["over"]:
        return prev, [{"t": "noop"}]
    by_id = by_id or {x["set_id"]: x for x in content}
    sl = _slide(prev, d, by_id)
    if not sl["changed"]:
        return prev, [{"t": "noop"}]
    s = dict(prev)
    s.update({"board": sl["board"], "dealt": list(prev["dealt"]), "started": list(prev["started"]), "completed": list(prev["completed"]),
              "moves": prev["moves"] + 1, "score": max(0, prev["score"] + sl["points"]),
              "traps": prev["traps"] + [dict(x, move=prev["moves"] + 1) for x in sl["traps"]]})
    events = list(sl["events"])
    was = {t["id"] for t in prev["board"] if t and t.get("frost")}
    was0 = {t["id"] for t in prev["board"] if t and t["kind"] == "ice"}
    for i, t in enumerate(s["board"]):
        if not t or not t.get("frost") or t["id"] not in was:
            continue
        t["frost"] -= 1
        if not t["frost"]:
            del t["frost"]
            events.append({"t": "thaw", "tile": t["id"], "at": i})
    for i, t in enumerate(s["board"]):
        if not t or t["kind"] != "ice" or t["id"] not in was0:
            continue
        n = (t.get("thaw") if t.get("thaw") is not None else 1) - 1
        if n > 0:
            s["board"][i] = dict(t, thaw=n)
        else:
            s["board"][i] = None
            events.append({"t": "melt", "tile": t["id"], "at": i})
    for i, t in enumerate(s["board"]):
        if not t or t["kind"] != "anchor":
            continue
        need = s["facts"].get(t["set"], [])
        if len(t.get("absorbed") or []) < len(need):
            continue
        combo = sl["combos"].get(t["id"], 1)
        pts = js_round(SCORE["splash"][min(6, len(need) + 1)] * (1 + SCORE["comboStep"] * (combo - 1)) * (1 + s["level"] / 100))
        s["board"][i] = None
        s["score"] += pts
        s["completed"].append({"set": t["set"], "combo": combo, "points": pts, "move": s["moves"]})
        events.append({"t": "complete", "anchor": t["id"], "set": t["set"], "at": i, "facts": len(need), "combo": combo, "points": pts})
    tv = _tv(s)
    band = band_for(s["level"], tv)
    for _ in range(band["spawn"][(s["moves"] - 1) % len(band["spawn"])]):
        e = _spawn(s, by_id)
        if not e:
            break
        events.append(e)
    if tv >= 4:
        s["idle"] = 0 if any(e["t"] in ("merge", "complete") for e in events) else s.get("idle", 0) + 1
    if band.get("ice"):
        thaw = s["iceThaw"] if s.get("iceThaw") is not None else band["ice"]["thaw"]
        if s["moves"] % band["ice"]["every"] == 0:
            e = _spawn_ice(s, thaw, by_id if tv >= 3 else None)
            if e:
                events.append(e)
        if tv >= 4 and band.get("escalate"):
            esc = band["escalate"]
            if s.get("idle", 0) >= esc["idle"]:
                e = _spawn_ice(s, thaw, by_id)
                if e:
                    events.append(e)
            over = s["moves"] - esc["long"]
            if over >= 0 and over % max(1, 4 - over // esc["ramp"]) == 0:
                e = _spawn_ice(s, thaw, None)
                if e:
                    events.append(e)
    if _cleared(s):
        s["over"] = "cleared"
        events.append({"t": "over", "reason": "cleared"})
    elif (tv >= 3 or None not in s["board"]) and not _can_move(s, by_id):
        _stuck(s, events)
        if tv >= 3:
            _unstick(s, by_id, events)
            if not s["over"] and _cleared(s):
                s["over"] = "cleared"
                events.append({"t": "over", "reason": "cleared"})
    return s, events


def summary(s, content):
    by_id = {x["set_id"]: x for x in content}
    txt = lambda sid, f: _fact_text(by_id, sid, f)  # noqa: E731
    anchor = lambda sid: by_id[sid]["anchor"]["text"] if sid in by_id else sid  # noqa: E731
    on_board = {t["set"]: t for t in s["board"] if t and t["kind"] == "anchor"}
    done = {c["set"] for c in s["completed"]}

    def corr(x):
        d = by_id.get(x["set"])
        f = next((f for f in d["fact_pool"] if f["fact_id"] == x["factId"]), None) if d else None
        tr = (f or {}).get("trap") or None
        c = tr.get("correction") if tr else None
        return c if c is not None else ""
    return {
        "lives": s["lives"], "livesUsed": LIVES - s["lives"], "rescued": sorted({x for r in s["rescues"] for x in r["sets"]}),
        "score": s["score"], "moves": s["moves"], "level": s["level"], "window": s["window"],
        "completed": [{"set": c["set"], "anchor": anchor(c["set"]), "facts": [txt(c["set"], f) for f in s["facts"].get(c["set"], [])], "combo": c["combo"], "points": c["points"]} for c in s["completed"]],
        "traps": [{"fact": txt(x["set"], x["factId"]), "hit": anchor(x["trapSet"]), "belongs": anchor(x["set"]), "correction": corr(x)} for x in s["traps"]],
        "unfinished": [{"set": i, "anchor": anchor(i), "absorbed": [txt(i, f) for f in (on_board.get(i) or {}).get("absorbed", [])],
                        "missing": [txt(i, f) for f in s["facts"].get(i, []) if f not in (on_board.get(i) or {}).get("absorbed", [])]}
                       for i in s["started"] if i not in done],
    }


def invariants(s, content):
    by_id = {x["set_id"]: x for x in content}
    bad, anchors, texts = [], set(_active(s["board"])), {}
    for t in s["board"]:
        if not t or t["kind"] != "fact":
            continue
        if t["set"] not in anchors:
            bad.append(f"orphan fact {t['fact']}")
        k = _norm(_fact_text(by_id, t["set"], t["fact"]))
        if k in texts and texts[k] != t["set"]:
            bad.append(f'ambiguous text "{k}"')
        texts[k] = t["set"]
    if len(anchors) > s["cap"]:
        bad.append(f"anchors {len(anchors)} > cap {s['cap']}")
    if _tv(s) >= 3 and not s["over"] and not _can_move(s, by_id):
        bad.append("move-less without rescue")
    return bad


def canon(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
