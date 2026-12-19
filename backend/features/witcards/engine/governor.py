"""Phase 61 fix pocket: the BUDGET GOVERNOR for the rollout (CTO decision).

Before each chapter: cards = min(target, what the NCERT sections support, what the subject bucket can still pay for), never below
the floor of 80 (unless the NCERT text itself supports fewer ideas: never padding). If the bucket cannot pay for the floor the
chapter is not started (BudgetShort) and the run stops for a decision. Sections get cards in proportion to their NCERT text."""
from .core import BUCKETS, GLOBAL_CAP, Run

TARGET = {"physics": 80, "chemistry": 80, "maths": 80, "biology": 80}  # root (Phase 62): target 80, floor 60
FLOOR = 60
SMALL_FLOOR = 60  # root (Phase 62): chapters with <= 8 NCERT sections, or naturally small ones, floor 70; never padding
SMALL = ("experimental-skills", "electromagnetic-waves", "magnetism-and-matter")


def floor_for(chapter: str, n_sections: int) -> int:
    return SMALL_FLOOR if n_sections <= 8 or any(k in chapter for k in SMALL) else FLOOR
PER_SECTION_MAX = 14  # the most distinct card ideas one NCERT section carries (the planner may return fewer: never padding)
SUBJECT = {"Physics": "physics", "Chemistry": "chemistry", "Mathematics": "maths", "Biology": "biology"}
RESERVE_MIN = 5.0
BORROW = {"chemistry": 1.00}  # root (17 Dec): chemistry may take up to $1.00 from the reserve to keep the 60-card floor (reserve stays >= $4.38)


class BudgetShort(Exception):
    pass


def chapters() -> dict[str, int]:
    """Unique chapters per subject bucket (a chapter shared by JEE and NEET is written once)."""
    from ..importer import chapter_index
    seen: dict[str, set] = {b: set() for b in TARGET}
    for v in chapter_index().values():
        b = SUBJECT.get(v.get("subject"))
        if b:
            seen[b].add((v.get("class"), v["name"].lower()))
    return {b: len(s) for b, s in seen.items()}


def cards_for(subject: str, n_sections: int, chapters_left: int, per_card: float, spent: float | None = None, supported: int | None = None,
              chapter: str = "") -> int:
    left = BUCKETS[subject] - (Run.spent_bucket(subject) if spent is None else spent)
    afford = int(left / max(1, chapters_left) / (per_card * 1.3))  # iteration 99: the waste guard lets a chapter spend 1.3x its estimate -
    # the plan leaves that headroom in the bucket, so a chapter can never stall at the bucket cap with nothing imported
    supported = supported or n_sections * PER_SECTION_MAX
    floor = min(floor_for(chapter, n_sections) if chapter else FLOOR, supported)
    if afford < floor:  # root (17 Dec): the floor holds chapter by chapter while the bucket (+ its reserve loan) pays for it
        loan = BORROW.get(subject, 0.0) - max(0.0, (Run.spent_bucket(subject) if spent is None else spent) - BUCKETS[subject])
        if left + max(0.0, loan) >= floor * per_card * 1.1:
            return floor
        raise BudgetShort(f"{subject}: ${left:.2f} left for {chapters_left} chapters buys {afford} cards/chapter at ${per_card:.4f}; floor {floor}")
    return max(floor, min(TARGET[subject], afford, supported))


def alloc(sections: dict[str, str], n: int, least: int = 3) -> dict[str, int]:
    """n cards over the sections in proportion to their NCERT text length (each at least `least`); sums to n exactly."""
    tot = sum(len(t) for t in sections.values()) or 1
    raw = {k: max(least, n * len(t) / tot) for k, t in sections.items()}
    out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: raw[k] - int(raw[k]), reverse=True)[: max(0, n - sum(out.values()))]:
        out[k] += 1
    while sum(out.values()) > n:
        k = max(out, key=out.get)
        out[k] -= 1
    return out


def measured_per_card(chapter: str, cards: int, bucket: str | None = None) -> float:
    """The $/card the last chapter really cost (its whole ledger / its live cards): the governor re-plans with it every chapter."""
    from .core import db
    q = {"chapter": chapter, **({"bucket": bucket} if bucket else {})}
    return sum(r.get("usd", 0) for r in db()["wc_spend"].find(q, {"usd": 1})) / max(1, cards)


def projection(per_card: float, done: dict[str, int] | None = None, buckets: dict | None = None) -> dict:
    """The rollout at a measured $/card: per subject, the cards the governor gives each remaining chapter and their cost."""
    done = done or {"physics": 1}
    ch = chapters()
    out, total = {}, 0.0
    for b in TARGET:
        left_ch = ch[b] - done.get(b, 0)
        bk = (buckets or BUCKETS)[b]
        try:
            n = cards_for(b, 10, left_ch, per_card, spent=BUCKETS[b] - bk)
        except BudgetShort:
            n = int(bk / max(1, left_ch) / per_card)  # below the floor: the governor stops before such a chapter
        cost = round(left_ch * n * per_card, 2)
        out[b] = {"chapters": left_ch, "cards_per_chapter": n, "cards": left_ch * n, "cost": cost, "bucket": bk, "floor_ok": n >= FLOOR}
        total += cost
    spent = Run.spent_total()
    out["total"] = {"rollout": round(total, 2), "spent_so_far": round(spent, 2), "all_in": round(total + spent, 2),
                    "reserve_left": round(GLOBAL_CAP - total - spent, 2), "ok": GLOBAL_CAP - total - spent >= RESERVE_MIN}
    return out


TOPUP_ORDER = ("biology", "physics", "chemistry", "maths")  # root: leftover money after all chapters goes to Biology first


def topup_plan(per_card: float, live: dict[str, tuple[str, int]], spent: dict[str, float] | None = None) -> dict[str, int]:
    """After every chapter is done: the money left in the four subject buckets buys extra cards, Biology chapters first (up to
    their target), then the others. live = {chapter_id: (bucket, live cards)}. Returns {chapter_id: extra cards}."""
    spent = spent if spent is not None else {b: Run.spent_bucket(b) for b in TARGET}
    money = sum(max(0.0, BUCKETS[b] - spent.get(b, 0.0)) for b in TARGET)
    out: dict[str, int] = {}
    for b in TOPUP_ORDER:
        for ch, (bk, n) in sorted(live.items()):
            if bk != b or n >= TARGET[b]:
                continue
            extra = min(TARGET[b] - n, int(money / per_card))
            if extra <= 0:
                return out
            out[ch] = extra
            money -= extra * per_card
    return out
