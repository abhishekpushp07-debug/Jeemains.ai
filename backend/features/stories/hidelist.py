"""Root (29 Dec): a persistent hide-list for story ring builds. A slide hidden by a content decision stays hidden across every
rebuild (build66, the postgate lane) unless its source card's text changed AND the changed text passed a fact check.
Collection story_hide, one doc per (ring, card_id): why, hidden_hash (text hash when hidden, None = unknown), cleared_hash (the
text hash a fact check accepted), cleared_by / cleared_note. A rebuild shows the slide only when cleared_hash == the current hash."""
import hashlib
from datetime import datetime, timezone

COL = "story_hide"


def text_hash(title: str, text: str, latex: str | None) -> str:
    return hashlib.sha1(f"{title}\x1f{text}\x1f{latex or ''}".encode()).hexdigest()[:16]


def hide(db, ring: str, card_id: str, why: str, h: str | None = None) -> None:
    db[COL].update_one({"ring": ring, "card_id": card_id}, {"$set": {"why": why, "hidden_hash": h, "cleared_hash": None,
                                                                     "at": datetime.now(timezone.utc).isoformat()}}, upsert=True)


def clear(db, ring: str, card_id: str, h: str, by: str, note: str) -> None:
    """a fact check accepted the slide's current text (hash h): rebuilds show it again while the text stays h"""
    db[COL].update_one({"ring": ring, "card_id": card_id}, {"$set": {"cleared_hash": h, "cleared_by": by, "cleared_note": note,
                                                                     "cleared_at": datetime.now(timezone.utc).isoformat()}})


def blocked(db, ring: str) -> dict:
    """card_id -> the hide doc, for one ring"""
    return {d["card_id"]: d for d in db[COL].find({"ring": ring}, {"_id": 0})}


def keep_out(entry: dict | None, h: str) -> bool:
    """True = the rebuild must leave this slide out: hidden and not cleared for exactly this text"""
    return bool(entry) and entry.get("cleared_hash") != h
