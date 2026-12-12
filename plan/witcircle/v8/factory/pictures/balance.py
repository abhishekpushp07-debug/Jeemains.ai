"""Biology pictures, the rule: at least half of the Biology cards a student can be dealt show a picture while they
answer (z = the cards before, x, plus the factory's new ones, y), and, where the pictures allow, half in every chapter.
When there are not enough pictures yet, some of the new text cards (bio-text-1) wait: status "waiting", reason kept,
nothing deleted. Pass 1: each chapter under half lets its new text cards wait until it is at half (or none is left).
Pass 2: while Biology as a whole is under half, more new text cards wait, from the chapters that added the most.
Run again when there are more pictures: waiting cards come back first.

    cd /app/plan/witcircle/v8/factory && python3 pictures/balance.py          # decide and print the table
    python3 pictures/balance.py --dry                                         # print only
"""
import asyncio
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import ncert_index as N  # noqa: E402

SOURCED = ["pilot-1", "bio-pictures-1", "bio-text-1"]
WAITS = "bio-text-1"  # only cards of this batch ever wait
SHARE = 0.5
TARGET = 0.505  # Biology as a whole: a little over half, so a release-time skip never takes it under
WHY = "Biology needs more pictures first (half its cards show one)"


class Chapter:
    def __init__(self, name, old, items, attached):
        self.name, self.old, self.items, self.attached = name, old, items, attached
        self.waiting = set()
        cw = [it for it in items if it["batch"] == WAITS and not self.pictured(it)]
        random.Random(name).shuffle(cw)
        cw.sort(key=lambda it: bool(self.twins(it)))  # an item with an older twin last (its old card would come back)
        self.can_wait = cw

    def pictured(self, it):
        return bool(it.get("picture")) or it["card_id"] in self.attached or ((it.get("steps") or {}).get("clean") or {}).get("needs") == "picture"

    @staticmethod
    def twins(it):
        return set(((it.get("steps") or {}).get("dedupe") or {}).get("old_twins") or [])

    def count(self):
        dealt = [it for it in self.items if it["card_id"] not in self.waiting]
        aside = set().union(*[self.twins(it) for it in dealt]) if dealt else set()
        olds = [c for c in self.old if c["id"] not in aside]
        pics = sum(bool(c.get("diagram")) or c["id"] in self.attached for c in olds) + sum(self.pictured(it) for it in dealt)
        return len(olds) + len(dealt), pics, len(olds), len(dealt)

    def wait_one(self) -> bool:
        for it in self.can_wait:
            if it["card_id"] not in self.waiting:
                self.waiting.add(it["card_id"])
                return True
        return False


async def held_ids(d) -> set:
    """The server's held list without the factory's own waiting (wc_neet.held): these cards are never dealt."""
    sys.path.insert(0, "/app/backend")
    import wc_neet
    out = set(wc_neet.HELD) | set(wc_neet.FINDING_HOLDS)
    async for h in d.wc_card_holds.find({}, {"held": 1}):
        (out.add if h.get("held") else out.discard)(h["_id"])
    return out


async def load(d, name, held) -> Chapter:
    old = [c for c in await d.rf_cards.find({"exam": "NEET", "subject": "Biology", "chapter": name, "retired": {"$ne": True}, "batch": {"$exists": False}},
                                            {"_id": 0, "id": 1, "diagram": 1}).to_list(None) if c["id"] not in held]
    items = await d.wc_factory_items.find({"subject": "Biology", "chapter": name, "batch": {"$in": SOURCED}, "status": {"$in": ["ready", "waiting"]}},
                                          {"card_id": 1, "batch": 1, "status": 1, "picture": 1, "figure": 1, "steps.dedupe": 1,
                                           "steps.clean": 1}).to_list(None)
    items = [it for it in items if it["card_id"] not in held]
    attached = {a["_id"] async for a in d.wc_factory_attach.find({"chapter": name, "ok": True}, {"_id": 1})}  # passed the check only
    return Chapter(name, old, items, attached)


async def main(dry: bool):
    d = C.db()
    held = await held_ids(d)
    chs = [await load(d, n, held) for n in N.CHAPTERS]
    for ch in chs:  # pass 1: every chapter to half where it can
        z, pics, _, _ = ch.count()
        while pics < SHARE * z and ch.wait_one():
            z, pics, _, _ = ch.count()

    def totals():
        rows = [ch.count() for ch in chs]
        return sum(r[0] for r in rows), sum(r[1] for r in rows)
    z, p = totals()
    while p < TARGET * z:  # pass 2: Biology as a whole to half
        ch = max((c for c in chs if any(it["card_id"] not in c.waiting for it in c.can_wait)),
                 key=lambda c: c.count()[3] - len(c.waiting), default=None)
        if ch is None or not ch.wait_one():
            break
        z, p = totals()
    if not dry:
        for ch in chs:
            ids = [it["_id"] for it in ch.items if it["batch"] == WAITS]
            await d.wc_factory_items.update_many({"_id": {"$in": ids}, "card_id": {"$nin": list(ch.waiting)}, "status": "waiting"},
                                                 {"$set": {"status": "ready"}, "$unset": {"waiting": ""}})
            await d.wc_factory_items.update_many({"_id": {"$in": ids}, "card_id": {"$in": list(ch.waiting)}},
                                                 {"$set": {"status": "waiting", "waiting": WHY}})
    print(f"{'chapter':42} {'x old':>6} {'y new':>6} {'z':>6} {'pics':>6} {'share':>6} {'wait':>5}")
    for ch in chs:
        z1, p1, x1, y1 = ch.count()
        print(f"{ch.name[:42]:42} {x1:6} {y1:6} {z1:6} {p1:6} {p1 / max(z1, 1):6.0%} {len(ch.waiting):5}")
    rows = [ch.count() for ch in chs]
    z, p = sum(r[0] for r in rows), sum(r[1] for r in rows)
    print(f"{'Biology':42} {sum(r[2] for r in rows):6} {sum(r[3] for r in rows):6} {z:6} {p:6} {p / max(z, 1):6.0%} {sum(len(c.waiting) for c in chs):5}")
    print("below half:", [ch.name for ch in chs if ch.count()[1] < SHARE * ch.count()[0]] or "none")


if __name__ == "__main__":
    asyncio.run(main("--dry" in sys.argv))
