"""Phase 90 (root 21 Dec, owner decision 6a): the chapter's content ceiling, served by the pilot API as `content_ceiling`.
A 1:1 port of the engine's levelWindow / drawFacts / contentCeiling (src/match/engine/engine.ts) - the highest level whose
window can deal a full anchor cap; levels above it deal that window (pressure still follows the chosen level).
tests/test_match_phase90.py checks parity against the TypeScript values on the same content."""

MAX_DRAW, MIN_SETS_PER_CAP = 5, 3


def cap_for(level: int) -> int:
    return 3 if level <= 30 else 4 if level <= 70 else 5


def _min_facts(d: dict) -> int:
    return 1 if d.get("kind") == "question" else 2


def draw_facts(d: dict, L: int, floor: int, lo: int, hi: int) -> list:
    ok = [f for f in d["fact_pool"] if f["level"] >= floor]
    win = [f for f in ok if lo <= f["level"] <= hi]
    base = win if len(win) >= _min_facts(d) else ok
    return [f["fact_id"] for f in sorted(base, key=lambda f: (abs(f["level"] - L), f["level"], f["fact_id"]))][:MAX_DRAW]


def level_window(sets: list, level: int) -> list:
    L = max(1, min(100, round(level)))
    floor = max(1, L - 25)
    lo, hi = max(1, L - 20), min(100, L + 10)
    pick = lambda: [s for s in sets if lo <= s["level"] <= hi and s["level"] >= floor and len(draw_facts(s, L, floor, lo, hi)) >= _min_facts(s)]  # noqa: E731
    got, need = pick(), cap_for(L) * MIN_SETS_PER_CAP
    while len(got) < need and hi < 100:
        hi = min(100, hi + 10)
        got = pick()
    while len(got) < need and lo > floor:
        lo = max(floor, lo - 5)
        got = pick()
    return got


def content_ceiling(sets: list) -> int:
    any_ = 0
    for L in range(100, 0, -1):
        n = len(level_window(sets, L))
        if n >= cap_for(L):
            return L
        if not any_ and n > 0:
            any_ = L
    return any_ or 1
