"""Phase 99 (W10, root 22 Dec): anchor-conflict pairs, enforced when a deck is dealt.

A conflict pair is two published sets of one chapter whose anchors a prepared student could fairly confuse: synonym anchors,
or a tile of one that also answers the other. Two anchors of one pair are NEVER dealt into the same round: every deck builder
(rounds.start for solo and revise, duels.api.make_round for duels / rooms / gang wars / cups / Cup Night, multi-chapter
included) passes the pairs to rounds.rotate, which picks greedily in its usual order and skips a set that conflicts with
one already picked; the deck is topped up from the rest of the window, so its size stays the same. Content selection only:
the rules, engine, scoring and golden vectors are untouched, and the dealt deck is pinned in the config and its hash as
before, so replays verify.

match_conflicts: {pair_id, chapter_id, a, b (a < b), reasons: [...], sources: [...], active, at}. Content: shipped in the
Match release bundle (conflicts.jsonl.gz, replace-on-differ). Built by `python -m features.match.w10 conflicts`.
"""
import hashlib

from core.db import get_db

CONFLICTS = "match_conflicts"


def pair_id(a: str, b: str) -> str:
    a, b = sorted((a, b))
    return "cf-" + hashlib.sha256(f"{a}|{b}".encode()).hexdigest()[:16]


async def conflict_map(set_ids, db=None) -> dict:
    """set_id -> set of set_ids it must never share a round with (active pairs among these ids only)"""
    ids = list(set(set_ids))
    if not ids:
        return {}
    db = db if db is not None else get_db()
    out: dict = {}
    async for p in db[CONFLICTS].find({"active": True, "a": {"$in": ids}, "b": {"$in": ids}}, {"_id": 0, "a": 1, "b": 1}):
        out.setdefault(p["a"], set()).add(p["b"])
        out.setdefault(p["b"], set()).add(p["a"])
    return out


def compatible(order: list, conflicts: dict | None, taken=()) -> list:
    """the greedy pick: in this order, every id that conflicts with none already picked (taken counts as picked)"""
    out, have = [], set(taken)
    for sid in order:
        if sid in have or (conflicts and conflicts.get(sid, set()) & have):
            continue
        out.append(sid)
        have.add(sid)
    return out
