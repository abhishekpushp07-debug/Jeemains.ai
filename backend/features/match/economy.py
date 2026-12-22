"""Phase 97a ($0, offline): calibrate the Match payout table against Rapid Fire (Q-9703).
RF side: real paid rounds from rf_awards/rf_sessions/rf_duels history (read-only). Match side: sims of the median student
(route greedy, 1.5 s per swipe) on the same content and level bands as the bot tuning; solo rounds, practice-rival duels and
human duels (two median students), counted equally. XP per minute of play = the round's XP / its verified elapsed minutes
(a duel: the seat's own elapsed). The table's XP values scale by one factor (shape kept); coins stay as written."""
import hashlib
import json
import statistics

from features.match.duels import bot

LEVELS = (10, 20, 30, 40, 55, 70, 80, 90, 100)


def _sim(args):
    from features.match import parity
    from features.match.engine.core import cap_for
    from features.match.engine.v2 import make_round_config
    from features.match.rounds import rotate
    key, L, i = args
    C = parity.CONTENT[key]
    ids = sorted(x["set_id"] for x in C)
    cfg = make_round_config(int(hashlib.sha256(f"eco{key}{L}{i}".encode()).hexdigest()[:8], 16), L, "eco", rotate(ids, cap_for(L), {}, f"e{i}", key, L, 0), 0)
    s = bot.play(cfg, C, f"student:eco{key}{L}{i}", 0.0, 1500)["result"]
    t = bot.play(cfg, C, f"student:eco2{key}{L}{i}", 0.0, 1500)["result"]
    b = bot.bot_round(cfg, C, f"eco{key}{L}{i}")["result"]
    return L, s, t, b


def rf_model(n: int = 20000, seed: int = 97) -> dict:
    """CTO (d): RF's own payout() on a modelled real student - 8 s a card, 70% correct; a 10-card solo round and a 30-card human
    duel at a 50% win rate, mixed 50/50 by time (3 solo rounds of 80 s per 240 s duel). Read-only: RF code is only called."""
    import random

    from features.rewards.service import payout
    rnd, rows = random.Random(seed), []
    for i in range(n):
        if i % 4 < 3:
            c = sum(rnd.random() < 0.7 for _ in range(10))
            xp, coins, _ = payout("solo", c, 10, 10, None)
            rows.append((xp, coins, 10 * 8 / 60))
        else:
            c = sum(rnd.random() < 0.7 for _ in range(30))
            xp, coins, _ = payout("duel", c, 30, 30, rnd.random() < 0.5)
            rows.append((xp, coins, 30 * 8 / 60))
    return _medians(rows)


def _medians(rows: list) -> dict:
    """time-weighted median of per-round XP/min and coins/min (each round weighs its minutes), plus the time-weighted means"""
    def wmed(vals):
        vals = sorted(vals)
        half, acc = sum(w for _, w in vals) / 2, 0.0
        for v, w in vals:
            acc += w
            if acc >= half:
                return round(v, 2)
    mins = sum(r[2] for r in rows)
    return {"median_xp_per_min": wmed([(r[0] / r[2], r[2]) for r in rows]), "median_coins_per_min": wmed([(r[1] / r[2], r[2]) for r in rows]),
            "mean_xp_per_min": round(sum(r[0] for r in rows) / mins, 2), "mean_coins_per_min": round(sum(r[1] for r in rows) / mins, 2), "rounds": len(rows)}


def match_rates(rows: list, scale: float, coin_scale: float) -> dict:
    from features.match import rewards as R
    R.PAY.clear()
    R.PAY.update(R.build_pay(scale, coin_scale))
    out = []
    for L, s, t, b in rows:
        m = s["elapsed_ms"] / 60000
        for kind, won in (("solo", None), ("rival", bot.beats(s, b) is True), ("duel", bot.beats(s, t) is True)):
            xp, coins = R.amounts(kind, s, won) if not R.short(s) else (0, 0)
            out.append((xp, coins, m))
    return {"scale": scale, "coin_scale": coin_scale, "pay": json.loads(json.dumps(R.PAY)), **_medians(out)}


def calibrate(n: int = 1800, out: str = "/app/memory/product/phase97/economy_sims.json") -> dict:
    from multiprocessing import Pool

    from features.match import parity
    keys = list(parity.CONTENT)
    with Pool(14) as p:
        rows = p.map(_sim, [(keys[i % len(keys)], LEVELS[i % len(LEVELS)], i) for i in range(n)], chunksize=20)
    rf = rf_model()
    base = match_rates(rows, 1.0, 1.0)
    ks = rf["median_xp_per_min"] / base["median_xp_per_min"]
    kc = rf["median_coins_per_min"] / base["median_coins_per_min"] if base["median_coins_per_min"] else rf["mean_coins_per_min"] / base["mean_coins_per_min"]
    coin_key = "median_coins_per_min" if base["median_coins_per_min"] else "mean_coins_per_min"
    best = min((match_rates(rows, s / 100, kc) for s in range(int(ks * 100) - 20, int(ks * 100) + 21, 2)), key=lambda r: abs(r["median_xp_per_min"] / rf["median_xp_per_min"] - 1))
    best = min((match_rates(rows, best["scale"], c / 100) for c in range(max(5, int(kc * 100) - 40), int(kc * 100) + 41, 5)), key=lambda r: abs(r[coin_key] / rf[coin_key] - 1))
    rep = {"rf_model": rf, "sims": n, "levels": LEVELS, "base_table": base, "raw_xp_factor": round(ks, 3), "raw_coin_factor": round(kc, 3), "coin_metric": coin_key,
           "calibrated": best, "xp_ratio": round(best["median_xp_per_min"] / rf["median_xp_per_min"], 3), "coin_ratio": round(best[coin_key] / rf[coin_key], 3)}
    json.dump(rep, open(out, "w"), indent=1)
    return rep
