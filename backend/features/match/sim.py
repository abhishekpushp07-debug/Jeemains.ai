"""Phase 91 (JRN-9105 / Q-9102): invariant sims in the Python engine - 1,000 games per chapter x band x policy.
    python -m features.match.sim CHAPTER BAND POLICY [GAMES]      (chapter: phy | chem; band: 0..2; policy: random | greedy)
Checks every step: orphan facts, cap, ambiguity, move-less without rescue (frozen), rescues clearing < 5, spawn on a full
board, and every game ends within 1,000 changed moves."""
import json
import sys

from features.match.engine.core import DIRS, invariants, move, new_game, rng_next, seed_state
from features.match.parity import CONTENT

BANDS = [(10, 30), (31, 70), (71, 100)]
MAX_LEN = 1000


def greedy(s, content, by_id, noise):
    best, bs = None, float("-inf")
    for d in ("up", "left", "down", "right"):
        n, ev = move(s, d, content, by_id)
        if ev[0]["t"] == "noop":
            continue
        c = lambda t: sum(1 for e in ev if e["t"] == t)  # noqa: E731
        b, C = n["board"], n["cols"]
        dist = 0
        for i, t in enumerate(b):
            if t and t["kind"] == "fact":
                a = next((j for j, x in enumerate(b) if x and x["kind"] == "anchor" and x["set"] == t["set"]), -1)
                if a >= 0:
                    dist += abs(i // C - a // C) + abs(i % C - a % C)
        noise, r = rng_next(noise)[1], rng_next(noise)[0]
        sc = c("complete") * 1000 + c("merge") * 100 - c("trap") * 300 - c("bump") * 5 - dist * 3 + sum(1 for t in b if not t) + r / 2
        if sc > bs:
            bs, best = sc, d
    return best, noise


def run(ch: str, band: int, policy: str, games: int = 1000) -> dict:
    content = CONTENT[ch]
    by_id = {x["set_id"]: x for x in content}
    lo, hi = BANDS[band]
    st = {"chapter": ch, "band": f"L{lo}-{hi}", "policy": policy, "games": games, "orphan": 0, "cap": 0, "ambiguous": 0, "frozen": 0,
          "unended": 0, "rescue_under5": 0, "spawn_on_full": 0, "rescued": 0, "over": 0, "cleared": 0, "lens": []}
    for g in range(games):
        level = lo + (g * 37) % (hi - lo + 1)
        s, _ = new_game(content, level, 7 + g)
        rs, noise, length, k = seed_state(99 + g), seed_state(31337 + g), 0, 0
        while not s["over"] and length < MAX_LEN and k < MAX_LEN * 4:
            k += 1
            if policy == "random":
                r, rs = rng_next(rs)
                d = DIRS[int(r * 4)]
            else:
                d, noise = greedy(s, content, by_id, noise)
                if d is None:
                    st["frozen"] += 1
                    break
            full = None not in s["board"]
            s2, ev = move(s, d, content, by_id)
            if ev[0]["t"] == "noop":
                continue
            s, length = s2, length + 1
            if full and any(e["t"] == "spawn" for e in ev) and not any(e["t"] in ("merge", "slide") for e in ev):
                st["spawn_on_full"] += 1
            for e in ev:
                if e["t"] == "rescue":
                    st["rescue_under5"] += len(e["cells"]) < 5
            for b in invariants(s, content):
                key = "orphan" if b.startswith("orphan") else "cap" if b.startswith("anchors") else "frozen" if b.startswith("move-less") else "ambiguous"
                st[key] += 1
        st["unended"] += not s["over"]
        st["rescued"] += bool(s["rescues"])
        st["over"] += s["over"] == "full"
        st["cleared"] += s["over"] == "cleared"
        st["lens"].append(length)
    L = sorted(st.pop("lens"))
    st.update(len_median=L[len(L) // 2], len_p95=L[min(len(L) - 1, int(len(L) * 0.95))], len_max=L[-1],
              rescue_pct=round(100 * st["rescued"] / games, 1), over_pct=round(100 * st["over"] / games, 1))
    return st


if __name__ == "__main__":
    r = run(sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1000)
    print(json.dumps(r))
    bad = sum(r[k] for k in ("orphan", "cap", "ambiguous", "frozen", "unended", "rescue_under5", "spawn_on_full"))
    sys.exit(1 if bad else 0)
