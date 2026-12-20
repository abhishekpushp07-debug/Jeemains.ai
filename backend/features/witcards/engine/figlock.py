"""Root (iteration 100): figure ownership. A figure set by an explicit named fix carries `figure_locked` (a snapshot). No automated pass
may replace it - only fix it within the same family. enforce() is the safety net run after every postgate cycle / lane post step:
a locked card whose figure family changed gets its locked figure back."""
from datetime import datetime, timezone

from .core import db


def lock(card_id: str, why: str) -> None:
    W = db()["witcards"]
    c = W.find_one({"id": card_id}, {"figure": 1})
    W.update_one({"id": card_id}, {"$set": {"figure_locked": {"figure": c["figure"], "why": why, "at": datetime.now(timezone.utc).isoformat()}}})


def locked(d: dict) -> bool:
    return isinstance(d.get("figure_locked"), dict)


def same_family(d: dict, new: dict) -> bool:
    return (new or {}).get("family") == ((d.get("figure_locked") or {}).get("figure") or {}).get("family")


def enforce() -> int:
    W, n = db()["witcards"], 0
    for d in W.find({"figure_locked": {"$type": "object"}}, {"id": 1, "figure": 1, "figure_locked": 1}):  # False = unlocked (AI reverts)
        if not same_family(d, d.get("figure") or {}):
            W.update_one({"id": d["id"]}, {"$set": {"figure": d["figure_locked"]["figure"]}, "$push": {"figure_history": {
                "at": datetime.now(timezone.utc).isoformat(), "event": "iteration-100: locked figure restored (an automated pass replaced it)",
                "old_family": (d.get("figure") or {}).get("family")}}})
            n += 1
    return n


if __name__ == "__main__":
    print("FIGLOCK restored", enforce())
