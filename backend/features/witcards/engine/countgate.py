"""Root (Phase 71 follow-up; fixed baseline 21 Dec): a chapter's live cards may not drop without an explanation.
Root 21 Dec: the baseline is FIXED per phase (it never rolls forward - a 10%-per-cycle drop used to pass forever). It stores the
live card ids per chapter. Every cycle each dropped id is checked: explained = hidden with a hidden_reason AND alias_of naming a
live keeper that lists it in its aliases (stars resolve). Unexplained drops of ANY size -> COUNT-DROP alert. A cumulative drop
> 20% from the baseline that is fully explained is reported (COUNT-INFO), not blocking. A lane's log_reason() since the baseline
also explains that chapter's drops (declared removals, e.g. off-syllabus). New chapters join the baseline when first seen.
Earlier notes:
The Ecosystem chapter fell 72 -> 4 live overnight (an id collision let Evolution's import take over its ids) and nothing noticed.
Run by postgate every gate cycle ($0): compares each chapter's live count with its baseline; a drop > 20% with no reason logged
for that chapter since the baseline -> COUNT-DROP alert (and the baseline is kept, so it keeps alerting until explained).
A lane that removes cards on purpose calls log_reason(chapter, why) first."""
import json
import os
from datetime import datetime, timezone

from .core import db

BASE = "/app/backend/data/chapter_live_counts.json"  # {"phase", "at", "counts", "ids"}
PHASE = "W3-92"
REPORT = "/app/backend/data/count_drop_report.json"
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


def live_ids() -> dict:
    out: dict = {}
    for d in db()["witcards"].find({"hidden": {"$ne": True}}, {"_id": 0, "id": 1, "chapter_id": 1}):
        out.setdefault(d.get("chapter_id"), []).append(d["id"])
    return out


def live_counts() -> dict:
    return {ch: len(v) for ch, v in live_ids().items()}


def baseline() -> dict | None:
    b = json.load(open(BASE)) if os.path.exists(BASE) else None
    return b if b and "ids" in b else None  # the old rolling {chapter: {n, at}} file is not a phase baseline


def _write(b: dict) -> None:
    tmp = BASE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(b, f, indent=0)
    os.replace(tmp, BASE)


def set_baseline(phase: str = PHASE, now: str | None = None) -> dict:
    ids = live_ids()
    b = {"phase": phase, "at": now or datetime.now(timezone.utc).isoformat(), "counts": {k: len(v) for k, v in ids.items()},
         "ids": {k: sorted(v) for k, v in ids.items()}}
    _write(b)
    return b


def explained(ids: list) -> set:
    """Dropped ids that are hidden with a reason and alias_of a live keeper listing them in aliases."""
    W = db()["witcards"]
    docs = {d["id"]: d for d in W.find({"id": {"$in": list(ids)}}, {"_id": 0, "id": 1, "hidden": 1, "hidden_reason": 1, "alias_of": 1})}
    keep = {d["id"]: set(d.get("aliases") or []) for d in W.find({"id": {"$in": [d.get("alias_of") for d in docs.values() if d.get("alias_of")]},
                                                                  "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "aliases": 1})}
    return {i for i, d in docs.items() if d.get("hidden") and d.get("hidden_reason") and d.get("alias_of") in keep and i in keep[d["alias_of"]]}


def check(now: str | None = None) -> list[str]:
    now = now or datetime.now(timezone.utc).isoformat()
    b = baseline()
    if b is None:
        set_baseline(PHASE, now)
        return []
    cur, why, alerts, info = live_ids(), _reasons(), [], []
    for ch in sorted(set(cur) - set(b["ids"])):  # first seen: joins the phase baseline (not a roll-forward)
        b["ids"][ch], b["counts"][ch] = sorted(cur[ch]), len(cur[ch])
    for ch, base_ids in sorted(b["ids"].items()):
        dropped = sorted(set(base_ids) - set(cur.get(ch, [])))
        if not dropped:
            continue
        n, n0 = len(cur.get(ch, [])), len(base_ids)
        pct = 100 - 100 * n // max(1, n0)
        logged = [r for r in why.get(ch, []) if r["at"] >= b["at"]]
        unexplained = [] if logged else sorted(set(dropped) - explained(dropped))
        if unexplained:
            alerts.append(f"COUNT-DROP {ch}: live cards {n0} -> {n} (-{pct}%), {len(unexplained)} unexplained since {b['phase']} baseline: {unexplained[:5]}")
        elif n < n0 * (1 - DROP):
            info.append(f"COUNT-INFO {ch}: live cards {n0} -> {n} (-{pct}%) since {b['phase']} baseline, every drop explained")
    _write(b)
    tmp = REPORT + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"at": now, "phase": b["phase"], "alerts": alerts, "info": info}, f, indent=1)
    os.replace(tmp, REPORT)
    return alerts


if __name__ == "__main__":
    for a in check():
        print(a)


def alias_bad(ch: str) -> list:
    """Hidden cards of a chapter whose alias_of is not a live keeper listing them (stars would not resolve). [] = intact."""
    W = db()["witcards"]
    live = {d["id"]: set(d.get("aliases") or []) for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"id": 1, "aliases": 1})}
    return [(h["id"], h.get("alias_of")) for h in W.find({"chapter_id": ch, "hidden": True}, {"id": 1, "alias_of": 1})
            if h.get("alias_of") not in live or h["id"] not in live[h["alias_of"]]]


def invariant(ch: str) -> list:
    """The phase-baseline invariant for tests: live count >= the baseline (lanes may add cards), every baseline card still live
    or explained (hidden_reason + alias_of a live keeper listing it), and alias integrity. [] = holds."""
    b = baseline()
    base = set((b or {}).get("ids", {}).get(ch, []))
    live = set(live_ids().get(ch, []))
    out = [f"live {len(live)} < baseline {len(base)}"] if len(live) < len(base) else []
    gone = base - live
    out += [f"unexplained drop {i}" for i in sorted(gone - explained(sorted(gone)))]
    return out + [f"alias broken {x}" for x in alias_bad(ch)]
