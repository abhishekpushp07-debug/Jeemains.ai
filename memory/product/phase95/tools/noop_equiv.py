# Phase 95 fix: property check on the SERVER's own engine (backend features/match/engine/v2.py, read-only use):
# a log with its no-op swipes removed (their time carried into the next entry, as the app now does) replays to the
# same round as the full log (board, score, lives, moves, clock, outcome) and passes the server's replay_round checks.
# usage: cd /app/backend && python3 /app/memory/product/phase95/tools/noop_equiv.py [rounds]
import gzip, json, random, sys, urllib.request
sys.path.insert(0, "/app/backend")
from features.match.engine import v2  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
CH = ["jee-phy-11-laws-of-motion", "jee-phy-11-work-energy-and-power", "jee-chem-11-redox-reactions", "jee-phy-11-units-and-measurement"]


def pack(ch):
    raw = urllib.request.urlopen(urllib.request.Request(f"http://localhost:8001/api/match/v1/packs/{ch}", headers={"Accept-Encoding": "gzip"})).read()
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    return json.loads(raw)["sets"]


def sig(r):
    s = r["session"]
    return json.dumps([s["board"], r["score"], s["lives"], s["moves"], r["over"], r["elapsedMs"], r["limitMs"], r["timeouts"]], sort_keys=True)


packs = {c: pack(c) for c in CH}
res = {"rounds": 0, "equal": 0, "full_entries": 0, "kept_entries": 0, "noops_removed": 0, "server_replay_ok": 0, "mismatch": []}
rng = random.Random(95)
for i in range(N):
    ch = CH[i % len(CH)]; sets = packs[ch]; level = rng.randint(1, 40)
    ids = sorted(s["set_id"] for s in sets)
    deck = sorted(rng.sample(ids, min(len(ids), rng.randint(3, 8))))
    cfg = v2.make_round_config(seed=rng.getrandbits(32), level=level, chapter_id=ch, deck_set_ids=deck, round_no=0)
    c = v2.deck_content(cfg, sets)
    r, _ = v2.start_round(cfg, sets)
    full_m, full_ms, kept_m, kept_ms, carry, tos_full, tos_kept = "", [], "", [], 0, [], []
    for k in range(rng.randint(5, 400)):
        if r["over"]:
            break
        e = rng.choice("UDLRUDLRUDLRZH")
        ms = rng.randint(80, 900)
        r2, ev = v2.step(r, e, ms, c)
        tos_full += [len(full_m) for x in ev if x["t"] == "timeout"]
        full_m += e; full_ms.append(ms)
        noop = e in "UDLR" and r2["session"] is r["session"] and all(x["t"] == "noop" for x in ev)
        if noop:
            carry += ms; res["noops_removed"] += 1
        else:
            tos_kept += [len(kept_m) for x in ev if x["t"] == "timeout"]
            kept_m += e; kept_ms.append(ms + carry); carry = 0
        r = r2
    tail_full, tail_kept = 0, carry
    a, _, ta = v2.replay_round({"rules_version": v2.RULES_V2, "config": cfg, "moves": full_m, "ms": full_ms, "tail_ms": tail_full, "timeouts": tos_full}, sets)
    # the reduced log's time-out indices, exactly as the app records them (index = entries committed so far)
    rr, _ = v2.start_round(cfg, sets); tb = []
    for j, e in enumerate(kept_m):
        rr, ev = v2.step(rr, e, kept_ms[j], c); tb += [j for x in ev if x["t"] == "timeout"]
    rr, ev = v2.finish_round(rr, tail_kept); tb += [len(kept_m) for x in ev if x["t"] == "timeout"]
    b, _, tb = v2.replay_round({"rules_version": v2.RULES_V2, "config": cfg, "moves": kept_m, "ms": kept_ms, "tail_ms": tail_kept, "timeouts": tb}, sets)  # the server's full check
    res["server_replay_ok"] += 1
    res["rounds"] += 1; res["full_entries"] += len(full_m); res["kept_entries"] += len(kept_m)
    if sig(a) == sig(b):
        res["equal"] += 1
    else:
        res["mismatch"].append({"i": i, "ch": ch, "level": level})
print(json.dumps({k: (v[:5] if isinstance(v, list) else v) for k, v in res.items()}))
json.dump(res, open("/app/memory/product/phase95/check_noop_equiv.json", "w"), indent=1)
