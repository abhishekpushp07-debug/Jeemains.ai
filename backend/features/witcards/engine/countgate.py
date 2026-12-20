"""Root (Phase 71 follow-up): a chapter's live card count may not drop by more than 20% without a logged reason.
The Ecosystem chapter fell 72 -> 4 live overnight (an id collision let Evolution's import take over its ids) and nothing noticed.
Run by postgate every gate cycle ($0): compares each chapter's live count with its baseline; a drop > 20% with no reason logged
for that chapter since the baseline -> COUNT-DROP alert (and the baseline is kept, so it keeps alerting until explained).
A lane that removes cards on purpose calls log_reason(chapter, why) first."""
import json
import os
from datetime import datetime, timezone

from .core import db

BASE = "/app/backend/data/chapter_live_counts.json"
REASONS = "/app/backend/data/count_drop_reasons.jsonl"
DROP = 0.20


def log_reason(chapter: str, reason: str) -> None:
    with open(REASONS, "a") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(), "chapter": chapter, "reason": reason[:300]}) + "\n")


def _reasons() -> dict:
    out: dict = {}
    if os.path.exists(REASONS):
        for ln in open(REASONS):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            out.setdefault(r["chapter"], []).append(r)
    return out


def live_counts() -> dict:
    return {r["_id"]: r["n"] for r in db()["witcards"].aggregate([
        {"$match": {"hidden": {"$ne": True}}}, {"$group": {"_id": "$chapter_id", "n": {"$sum": 1}}}])}


def check(now: str | None = None) -> list[str]:
    now = now or datetime.now(timezone.utc).isoformat()
    base = json.load(open(BASE)) if os.path.exists(BASE) else {}
    cur, why, alerts = live_counts(), _reasons(), []
    for ch in sorted(set(base) | set(cur)):
        n, b = cur.get(ch, 0), base.get(ch)
        if b and n < b["n"] * (1 - DROP):
            ok = [r for r in why.get(ch, []) if r["at"] >= b["at"]]
            if not ok:
                alerts.append(f"COUNT-DROP {ch}: live cards {b['n']} -> {n} (-{100 - 100 * n // b['n']}%) with no logged reason")
                continue  # keep the old baseline: it alerts every cycle until someone explains or restores it
        base[ch] = {"n": n, "at": now}
    tmp = BASE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(base, f, indent=0)
    os.replace(tmp, BASE)
    return alerts


if __name__ == "__main__":
    for a in check():
        print(a)
    print("COUNTGATE ok")
