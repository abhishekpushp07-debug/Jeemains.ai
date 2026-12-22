"""Phase 96 (REQ-9601, Q-9604): the "practice rival" bot and the median sim student, both the W1 route-greedy player on rules 2.0.0.
Pure and deterministic from a seed (the duel id for the bot): no DB, no LLM. The bot's whole round is played at join time and
replayed on the server timeline; its log is verified by the same v2 replay as a student's."""
import hashlib
import json
import random

from features.match.engine.core import move
from features.match.engine.v2 import deck_content, replay_round, start_round, step

DIRS = ("U", "L", "D", "R")
D2 = {"U": "up", "L": "left", "D": "down", "R": "right"}
# tuned offline (bot.tune, 1,000 sims per band vs the median student; /app/memory/product/phase96/bot_tuning.json)
MISTAKE = {"L1-30": 0.30, "L31-70": 0.0, "L71-100": 0.10}


def band(level: int) -> str:
    return "L1-30" if level <= 30 else "L31-70" if level <= 70 else "L71-100"


def pace_ms(level: int) -> int:
    """the bot's mean time per move: 1.2 s at L1 up to 2.2 s at L100 (bigger, icier boards: a slower rival)"""
    return round(1200 + 1000 * (max(1, min(100, level)) - 1) / 99)


def _value(s, ev) -> float:
    c = lambda t: sum(1 for e in ev if e["t"] == t)  # noqa: E731
    b, C = s["board"], s["cols"]
    anchors = {t["set"]: i for i, t in enumerate(b) if t and t["kind"] == "anchor"}
    dist = sum(abs(i // C - anchors[t["set"]] // C) + abs(i % C - anchors[t["set"]] % C) for i, t in enumerate(b) if t and t["kind"] == "fact" and t["set"] in anchors)
    return c("complete") * 1000 + c("merge") * 100 - c("trap") * 300 - c("rescue") * 300 - dist * 3 + sum(1 for t in b if not t)


def choose(s, content, rnd: random.Random, mistake: float):
    """route greedy; with probability `mistake` a random legal swipe instead (a slip)"""
    legal = []
    for d in DIRS:
        s2, ev = move(s, D2[d], content)
        if s2 is not s:
            legal.append((d, _value(s2, ev) + rnd.random() * 5))
    if not legal:
        return rnd.choice(DIRS)
    if rnd.random() < mistake:
        return rnd.choice(legal)[0]
    return max(legal, key=lambda x: x[1])[0]


def play(config: dict, content: list, seed, mistake: float, mean_ms: int, jitter_ms: int = 400, max_entries: int = 400) -> dict:
    """A full round -> {"log", "result", "timeline": [[t_ms, score, tiles_left, lives, moves], ...]} (server-verified)."""
    rnd = random.Random(seed)
    deck = deck_content(config, content)
    r, _ = start_round(config, content)
    moves, ms, tl, t = [], [], [], 0
    while not r["over"] and len(moves) < max_entries:
        d = choose(r["session"], deck, rnd, mistake)
        dt = max(80, mean_ms - jitter_ms + rnd.randint(0, 2 * jitter_ms))
        r, _ = step(r, d, dt, deck)
        moves.append(d)
        ms.append(dt)
        t += dt
        tl.append([t, r["score"], sum(1 for x in r["session"]["board"] if x), r["session"]["lives"], r["session"]["moves"]])
    log = {"rules_version": config["rules_version"], "config": config, "moves": "".join(moves), "ms": ms, "tail_ms": 0}
    log["timeouts"] = crossings(log, content)
    v, _, tos = replay_round(log, content, keep_events=False)
    return {"log": log, "result": summary(v), "timeline": tl}


def crossings(log, content) -> list:
    from features.match.engine.v2 import finish_round
    deck = deck_content(log["config"], content)
    r, _ = start_round(log["config"], content)
    out = []
    for i, (e, t) in enumerate(zip(log["moves"], log["ms"])):
        r, ev = step(r, e, t, deck)
        out += [i for x in ev if x["t"] == "timeout"]
    r, ev = finish_round(r, log["tail_ms"])
    return out + [len(log["moves"]) for x in ev if x["t"] == "timeout"]


def summary(v: dict) -> dict:
    return {"score": v["score"], "stars": v["stars"], "cleared": v["over"] == "cleared", "over": v["over"] or None, "elapsed_ms": v["elapsedMs"],
            "lives_left": v["session"]["lives"], "moves": v["session"]["moves"]}


def bot_round(config: dict, content: list, duel_id: str) -> dict:
    L = config["level"]
    return play(config, content, f"bot:{duel_id}", MISTAKE[band(L)], pace_ms(L))


def student_round(config: dict, content: list, seed) -> dict:
    """the median sim student of the rules 2.0.0 re-tune: route greedy, 1.5 s +- 0.4 s per swipe, no slips"""
    return play(config, content, f"student:{seed}", 0.0, 1500)


def beats(a: dict, b: dict):
    """the duel winner rule on two results: cleared > score > stars > lower elapsed; None = tie"""
    ka = (a["cleared"], a["score"], a["stars"], -a["elapsed_ms"])
    kb = (b["cleared"], b["score"], b["stars"], -b["elapsed_ms"])
    return None if ka == kb else ka > kb


def _one(args):
    from features.match import parity
    from features.match.engine.core import cap_for
    from features.match.engine.v2 import make_round_config
    from features.match.rounds import rotate
    key, L, i, mistake = args
    C = parity.CONTENT[key]
    ids = sorted(x["set_id"] for x in C)
    cfg = make_round_config(int(hashlib.sha256(f"{key}{L}{i}".encode()).hexdigest()[:8], 16), L, "tune", rotate(ids, cap_for(L), {}, f"t{i}", key, L, 0), 0)
    b = play(cfg, C, f"bot:t{key}{L}{i}", mistake, pace_ms(L))["result"]
    s = play(cfg, C, f"student:{key}{L}{i}", 0.0, 1500)["result"]
    return beats(b, s)


def tune(n: int = 1000, grid=(0.0, 0.15, 0.3, 0.45, 0.6), out: str = "/app/memory/product/phase96/bot_tuning.json") -> dict:
    """$0 offline tuning: bot win rate vs the median student, n sims per band, per mistake rate (ties count half)."""
    from multiprocessing import Pool

    from features.match import parity
    keys = list(parity.CONTENT)
    levels = {"L1-30": (10, 20, 30), "L31-70": (40, 55, 70), "L71-100": (80, 90, 100)}
    res = {}
    with Pool(14) as p:
        for b, Ls in levels.items():
            res[b] = {}
            for m in grid:
                jobs = [(keys[i % len(keys)], Ls[i % 3], i, m) for i in range(n)]
                w = p.map(_one, jobs, chunksize=20)
                res[b][str(m)] = {"sims": n, "bot_win_rate": round((sum(1 for x in w if x) + 0.5 * sum(1 for x in w if x is None)) / n, 3),
                                  "ties": sum(1 for x in w if x is None)}
    pick = {b: min(r, key=lambda m: abs(r[m]["bot_win_rate"] - 0.45)) for b, r in res.items()}
    rep = {"target": "bot win rate 35-55% (aim 45%) vs the median sim student (route greedy, 1.5 s/swipe, no slips)",
           "bot": "route greedy + a random legal swipe with probability `mistake`; pace 1.2 s (L1) .. 2.2 s (L100) +- 0.4 s", "grid": res,
           "chosen": {b: {"mistake": float(m), **res[b][m]} for b, m in pick.items()}}
    json.dump(rep, open(out, "w"), indent=1)
    return rep
