"""Phase 13: Rapid Fire core: Solo Sprints on our own card bank (content_cards, Phase 2), the old app's rules.
Deal (even split across picks, no prompt twice, cards from the last 40 sprints last), complete (server key, unknown or
duplicate ids dropped, ms capped at 21000, atomic and idempotent), offline rounds (same request id = same sprint),
history, review, the phone's card bank (parts with hashes), and the guest -> account merge plug-in.
A player is "a:<account id>" when signed in (Bearer token) or "g:<guest id>" (X-Guest-Id)."""
import asyncio
import os
import hashlib
import json
import random
import re
import time
import uuid
import unicodedata
from datetime import datetime, timezone
from typing import List, Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.accounts.merge import register
from features.accounts.router import client_ip, current
from features.content.service import card_counts, chapter_index
from features.rewards.service import award, bot_scores, rival_after, rival_hits, make_bot, merge_rewards, public_profile, weak_chapters, weak_topics

router = APIRouter(prefix="/rf", tags=["rapid"])

CARD_SECONDS = 20
MS_CAP = 21000
MIN_MS = 500  # Phase 71 (REQ-7104): below this per question an answer is not counted and the round is flagged
COUNTS = (30, 50, 100)
MAX_ROUND = 100
SEEN_SPRINTS = 40
MAX_PICKS = 150
POOL_TTL = 120
EXAMS = ("JEE", "NEET")
# The picker's tabs (REQ-213): JEE plays PCM, plus English and Logical Reasoning from the BITSAT backbone.
TABS = {"JEE": [("ALL PCM", ["Physics", "Chemistry", "Mathematics"]), ("English", ["English"]), ("Logical Reasoning", ["Logical Reasoning"])],
        "NEET": [("ALL PCB", ["Physics", "Chemistry", "Biology"])]}
PREFIX = {"JEE": ("jee-", "bitsat-"), "NEET": ("neet-",)}
EMPTY_SCOPE = "Is chapter mein abhi cards nahi hain"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def fingerprint(prompt: str) -> str:
    return hashlib.sha256(re.sub(r"\s+", " ", (prompt or "").strip().casefold()).encode()).hexdigest()[:16]


def chapters_for(exam: str) -> dict:
    """Backbone chapters this exam's Rapid Fire plays, by id."""
    return {k: v for k, v in chapter_index().items() if k.startswith(PREFIX[exam]) and any(v["subject"] in s for _, s in TABS[exam])}


# ---------- the card bank in memory: {exam: {chapter_id: [[card id, fingerprint], ...]}} ----------
_pools: dict = {}


# Phase 102 part 2 (P3): the pool and the bank parts are rebuilt every POOL_TTL. The rebuild ran on the event loop
# (~0.2 s and ~0.6 s of CPU for JEE; several seconds of stall at 0.25 CPU) and every request arriving at expiry
# rebuilt it again. Now: one rebuild at a time per exam, and the per-card work (fingerprints, public cards, the JSON
# bodies and their hashes) runs in a worker thread. Same cards, same order, same bytes, same hashes.
_build_locks: dict = {}


def _lock(name: str) -> asyncio.Lock:
    return _build_locks.setdefault(name, asyncio.Lock())


# Phase 110 (REQ-11007/11008): verified-first serving - inside a chapter with at least RF_MIN verified questions, verified ones are
# drawn first (pending ones still fill the round, so no chapter ever runs short). Flag: RF_VERIFIED_FIRST=0 turns it off.
RF_MIN = 20
VERIFIED_FIRST = os.environ.get("RF_VERIFIED_FIRST", "1") != "0"


def _pool_groups(docs: list, chs: dict, exam: str = "") -> dict:
    """rows: [id, prompt fingerprint, verified, own]; own = a verified NEET-own question in the NEET pool (P124: NEET-own first)"""
    groups: dict = {}
    for c in docs:
        v = c.get("verified") == 1
        own = v and exam == "NEET" and c["wc"].get("exam") == "NEET"
        for link in c["wc"]["links"]:
            if link in chs:
                groups.setdefault(link, []).append([c["id"], fingerprint(c["prompt"]), v, own])
    return groups


async def pool(exam: str) -> dict:
    hit = _pools.get(exam)
    if hit and time.monotonic() - hit[0] < POOL_TTL:
        return hit[1]
    async with _lock(f"pool:{exam}"):
        hit = _pools.get(exam)
        if hit and time.monotonic() - hit[0] < POOL_TTL:
            return hit[1]
        chs = chapters_for(exam)
        docs = [c async for c in get_db()["content_cards"].find({"wc.served": True, "wc.links": {"$in": list(chs)}}, {"_id": 0, "id": 1, "prompt": 1, "wc.links": 1, "wc.exam": 1, "verified": 1}).batch_size(4000)]
        groups = await asyncio.to_thread(_pool_groups, docs, chs, exam)
        _pools[exam] = (time.monotonic(), groups)
        return groups


def squash(s: str) -> str:
    return re.sub(r"[\s·*×]+", "", (s or "").casefold())


def gives_away(c: dict) -> bool:
    """REQ-280: the formula line contains the correct option's text (e.g. "N = mg cosθ" over the option "mg cosθ")."""
    f, opts = squash(c.get("formula") or ""), c.get("options") or []
    a = int(c.get("answer", -1))
    ans = squash(str(opts[a])) if 0 <= a < len(opts) else ""
    if bool(f) and len(ans) >= 2 and ans in f:
        return True
    # P124 (root): the formula's right-hand side written inside the key and in no other option ("E = ρd/3ε₀" over "Uniform, ρd/3ε₀ …")
    rhs = squash(str(c.get("formula") or "").split("=")[-1])
    if len(rhs) >= 3 and rhs in ans and not any(rhs in squash(str(o)) for i, o in enumerate(opts) if i != a):
        return True
    # iteration_127: brackets, spaces, + and the minus sign differ ("ΔL = FL/(AY)" over "FL/AY", "dis + appear" over "disappear")
    def loose(s) -> str:
        return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", str(s or "")).casefold().replace("−", "-"))
    la, lf = loose(opts[a]) if 0 <= a < len(opts) else "", loose(c.get("formula"))
    if len(la) >= 3 and la in lf and not any(la in loose(o) or loose(o) in lf for i, o in enumerate(opts) if i != a and len(loose(o)) >= 3):
        return True
    return letter_map_gives(c)


def letter_map_gives(c: dict) -> bool:
    """P124 (c): a letter→number map in the formula ("E=5, J=10, O=15, …") over a key made of those letters in that order ("E, J, O, T, Y")."""
    opts, a = c.get("options") or [], int(c.get("answer", -1))
    pairs = re.findall(r"\b([A-Z])\s*=\s*\d+", str(c.get("formula") or ""))
    if len(pairs) < 3 or not 0 <= a < len(opts):
        return False

    def letters(o) -> list:
        t = re.findall(r"\b[A-Z]\b", str(o))
        return t if len(t) >= 2 and len(t) * 2 >= len(re.sub(r"[\W_]", "", str(o))) else []
    k, seq = letters(opts[a]), "".join(pairs)
    return bool(k) and "".join(k) in seq and not any(letters(o) and "".join(letters(o)) in seq for i, o in enumerate(opts) if i != a)


def public_card(c: dict, chapter_id: str, chs: dict) -> dict:
    ch = chs.get(chapter_id, {})
    return {"id": c["id"], "subject": c.get("subject") or ch.get("subject", ""), "chapter": ch.get("name") or c.get("chapter", ""), "chapter_id": chapter_id,
            "topic": c.get("topic") or "", "prompt": c["prompt"], "formula": c.get("formula") or "", "options": list(c["options"])[:4],
            "answer": int(c["answer"]), "explain": c.get("explain") or "", "formula_after": gives_away(c),
            **({"source_label": c["source_label"]} if c.get("source_label") else {}),
            **({"picture": {"url": f"/api/rf/pictures/{c['picture']['id']}?v={c['picture'].get('v', '')}", "w": c["picture"].get("w"), "h": c["picture"].get("h"),
                            "credit": c["picture"].get("credit") or "", "marks": c["picture"].get("marks") or []}} if c.get("picture") else {})}


@router.get("/pictures/{pid}")
async def rf_picture(pid: str):
    """Phase 33b: a question picture (Wikimedia Commons, re-hosted in our object storage, WebP ≤ 80 KB). Never hot-linked."""
    from features.colleges import storage
    rec = await get_db()["rf_pictures"].find_one({"_id": pid}, {"path": 1})
    if not rec:
        raise HTTPException(404, "no such picture")
    data = await asyncio.to_thread(storage.get, rec["path"])
    return Response(data, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})


class Pick(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str = Field(max_length=40)
    chapter: Optional[str] = Field(default=None, max_length=90)  # a backbone chapter id, or None for the whole subject


def normalise(picks: List[Pick], exam: str) -> list[dict]:
    chs = chapters_for(exam)
    whole = {p.subject for p in picks if not p.chapter}
    out, seen = [], set()
    for p in picks:
        if p.chapter and (p.chapter not in chs or chs[p.chapter]["subject"] != p.subject):
            continue
        row = {"subject": p.subject, "chapter": p.chapter}
        key = f"{p.subject}:{p.chapter or '*'}"
        if (p.chapter and p.subject in whole) or key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def _legacy_picks(picks, chs: dict) -> list[dict] | None:
    """Replay (P120b): rows from older app versions may hold picks without "chapter", a chapter that no longer exists or
    junk. Keep {subject, chapter|None} for each usable pick (no chapter = the whole subject); None when nothing is usable."""
    subjects = {v["subject"] for v in chs.values()}
    out = []
    for p in picks if isinstance(picks, list) else []:
        if not isinstance(p, dict) or p.get("subject") not in subjects:
            continue
        ch = p.get("chapter")
        out.append({"subject": p["subject"], "chapter": ch if ch in chs else None})
    return out or None


def label_of(picks: list[dict], exam: str) -> str:
    """'Solo Sprint · {chapter or Mixed}' in Battles (REQ-229)."""
    ch = picks[0].get("chapter") if len(picks) == 1 else None
    if ch and ch in chapters_for(exam):
        return chapters_for(exam)[ch]["name"]
    return "Mixed"


def choose(groups: dict, picks: list[dict], chs: dict, count: int, avoid: set) -> list[tuple[str, str]]:
    """The old app's deal: every pick gets an even share, inside a whole subject every chapter does; no prompt twice;
    inside a chapter the cards in `avoid` come last. Returns [(card id, chapter id)]."""
    seen, lanes = set(), []
    for p in picks:
        keys = [p["chapter"]] if p.get("chapter") else [k for k, v in chs.items() if v["subject"] == p.get("subject")]  # a legacy pick may lack "chapter"
        keys = [k for k in keys if groups.get(k)]
        random.shuffle(keys)
        lanes.append({"keys": keys, "turn": 0, "left": {}})
    if len(lanes) > 5:
        random.shuffle(lanes)

    def draw(lane, key):
        left = lane["left"].get(key)
        if left is None:
            rows = groups[key]
            fresh, seen_ = [r for r in rows if r[0] not in avoid], [r for r in rows if r[0] in avoid]
            tiers = (fresh, seen_)
            if VERIFIED_FIRST and sum(1 for r in rows if len(r) > 2 and r[2]) >= RF_MIN:
                tiers = tuple([r for r in t if r[2] == v] for t in (fresh, seen_) for v in (True, False))  # fresh verified, fresh pending, seen ...
            if any(len(r) > 3 and r[3] for r in rows):  # P124 (root): NEET deals NEET-own verified first inside each tier, then the shared/JEE pool
                tiers = tuple(x for t in tiers for x in ([r for r in t if r[3]], [r for r in t if not r[3]]))
            left = lane["left"][key] = tiers
        for rows in left:
            if rows:
                i = random.randrange(len(rows))
                rows[i], rows[-1] = rows[-1], rows[i]
                return rows.pop()
        return None

    def take(lane):
        while lane["keys"]:
            key = lane["keys"][lane["turn"] % len(lane["keys"])]
            row = draw(lane, key)
            if row is None:
                lane["keys"].remove(key)
                continue
            lane["turn"] += 1
            if row[1] not in seen and row[0] not in picked_ids:
                seen.add(row[1])
                return row[0], key
        return None

    picked, picked_ids = [], set()
    while len(picked) < count and any(lane["keys"] for lane in lanes):
        for lane in lanes:
            if len(picked) >= count:
                break
            got = take(lane)
            if got:
                picked.append(got)
                picked_ids.add(got[0])
    return picked


# ---------- who is playing ----------
async def player(authorization: Optional[str], guest: Optional[str]) -> str:
    if authorization:
        acc, _ = await current(get_db(), authorization)
        if acc:
            return f"a:{acc['_id']}"
    if guest and re.fullmatch(r"[A-Za-z0-9_-]{8,64}", guest):
        return f"g:{guest}"
    raise HTTPException(401, "Sign in or open the app as a guest first.")


async def seen_cards(uid: str, exam: str) -> set:
    ids: set = set()
    async for s in get_db()["rf_sessions"].find({"user_id": uid, "exam": exam}, {"_id": 0, "card_ids": 1}).sort("created_at", -1).limit(SEEN_SPRINTS):
        ids.update(s.get("card_ids") or [])
    return ids


async def cards_of(ids: list[str], links: dict, exam: str) -> list[dict]:
    chs = chapters_for(exam)
    docs = {d["id"]: d for d in await get_db()["content_cards"].find({"id": {"$in": ids}}, {"_id": 0}).to_list(None)}
    return [public_card(docs[i], links.get(i) or next((x for x in docs[i]["wc"]["links"] if x in chs), ""), chs) for i in ids if i in docs]


# ---------- models ----------
class SessionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Literal["JEE", "NEET"]
    picks: Optional[List[Pick]] = Field(default=None, max_length=MAX_PICKS)
    count: int = 30
    card_ids: Optional[List[str]] = Field(default=None, max_length=MAX_ROUND)  # "Repeat missed" / a revision
    mode: Literal["fresh", "weak", "rival", "revision"] = "fresh"
    request_id: str = Field(min_length=8, max_length=64)
    replay_of: Optional[str] = Field(default=None, max_length=64)  # phase 120b: one of your rounds again (same cards, order, mode) as practice


class CardResult(BaseModel):
    card_id: str = Field(max_length=64)
    outcome: Literal["correct", "incorrect", "skipped", "timed_out"]
    choice: Optional[int] = Field(default=None, ge=0, le=3)
    ms: int = Field(default=0, ge=0)


class CompleteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    results: List[CardResult] = Field(max_length=MAX_ROUND * 3)
    forfeit: bool = False  # a rival match left mid-way: a loss, no diamonds
    rival_seen: Optional[int] = Field(default=None, ge=0, le=MAX_ROUND)  # the rival's score the live bar showed last
    elapsed_ms: Optional[int] = Field(default=None, ge=0)  # time since the first card, as the bar counted it


class OfflineIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: str = Field(min_length=8, max_length=64)
    exam: Literal["JEE", "NEET"]
    picks: Optional[List[Pick]] = Field(default=None, max_length=MAX_PICKS)
    card_ids: List[str] = Field(min_length=1, max_length=MAX_ROUND)
    results: List[CardResult] = Field(max_length=MAX_ROUND * 3)
    played_at: Optional[str] = Field(default=None, max_length=40)
    repeat: bool = False


def out(s: dict, cards: Optional[list] = None) -> dict:
    s = {k: v for k, v in s.items() if k not in ("_id", "user_id", "links")}
    if cards is not None:
        s["cards"] = cards
    s["seconds_per_card"] = CARD_SECONDS
    return s


@router.post("/sessions")
async def create(body: SessionIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    db = get_db()
    old = await db["rf_sessions"].find_one({"user_id": uid, "request_id": body.request_id})
    if old:
        return out(old, await cards_of(old["card_ids"], old.get("links") or {}, old["exam"]))
    chs = chapters_for(body.exam)
    groups = await pool(body.exam)
    replay, note = None, None
    if body.replay_of:  # phase 120b (REQ-12003/12007/12008): same cards in the same order, same mode; pays as practice
        replay = await db["rf_sessions"].find_one({"id": body.replay_of, "user_id": uid, "exam": body.exam, "status": "completed"}, {"_id": 0, "card_ids": 1, "mode": 1, "picks": 1, "label": 1})
        if not replay:  # a finished RF duel / match room of yours: its cards, as a solo practice round
            d = await db["rf_duels"].find_one({"id": body.replay_of, "players.uid": uid, "exam": body.exam, "status": "finished"}, {"_id": 0, "card_ids": 1, "label": 1})
            replay = d and {"card_ids": d.get("card_ids") or [], "mode": "fresh", "picks": None, "label": d.get("label") or "Match replay"}
        if not replay:
            raise HTTPException(404, "No such round")
        ids = [i for i in replay.get("card_ids") or [] if isinstance(i, str)][:MAX_ROUND]
        if not ids:
            raise HTTPException(404, "This round can't be replayed")
        docs = await db["content_cards"].find({"id": {"$in": ids}, "wc.served": True}, {"_id": 0, "id": 1, "wc.links": 1}).to_list(MAX_ROUND)
        links = {d["id"]: next((x for x in d["wc"]["links"] if x in chs), None) for d in docs}
        picked = [(i, links[i]) for i in ids if links.get(i)]
        if len(picked) < len(ids):  # a card was taken off since: this chapter's current live cards fill its place
            have = {i for i, _ in picked}
            lp = _legacy_picks(replay.get("picks"), chs)
            fill = choose(groups, lp, chs, len(ids) - len(picked), set(ids)) if lp else []
            picked += [x for x in fill if x[0] not in have][:len(ids) - len(picked)]
            note = "Kuch cards update hue the, unki jagah is chapter ke current cards hain."
        picks, mode = _legacy_picks(replay.get("picks"), chs), replay.get("mode") or "fresh"
        if mode not in ("fresh", "weak", "rival", "revision", "repeat_missed"):
            mode = "fresh"
    elif body.card_ids:
        ids = list(dict.fromkeys(body.card_ids))
        docs = await db["content_cards"].find({"id": {"$in": ids}, "wc.served": True}, {"_id": 0, "id": 1, "wc.links": 1}).to_list(MAX_ROUND)
        links = {d["id"]: next((x for x in d["wc"]["links"] if x in chs), None) for d in docs}
        picked = [(i, links[i]) for i in ids if links.get(i)]
        picks, mode = None, "revision" if body.mode == "revision" else "repeat_missed"
    elif body.mode == "weak":
        if body.count not in COUNTS:
            raise HTTPException(422, "A sprint is 30, 50 or 100 cards.")
        picked, picks, mode = await weak_deck(uid, body.exam, body.count), None, "weak"
        if not picked:
            raise HTTPException(404, "No weak subtopics yet")
    else:
        if body.count not in COUNTS:
            raise HTTPException(422, "A sprint is 30, 50 or 100 cards.")
        picks = normalise(body.picks or [], body.exam)
        if not picks:
            raise HTTPException(404, EMPTY_SCOPE)
        picked = choose(groups, picks, chs, body.count, await seen_cards(uid, body.exam))
        mode = "rival" if body.mode == "rival" else "fresh"
        if picked and len(picked) < body.count:
            raise HTTPException(400, f"This selection has {len(picked)} unique quick-recall cards. Add another chapter or choose fewer cards for a {body.count}-card round.")
    if not picked:
        raise HTTPException(404, EMPTY_SCOPE)
    links = {i: ch for i, ch in picked}
    s = {"id": str(uuid.uuid4()), "user_id": uid, "request_id": body.request_id, "exam": body.exam, "mode": mode, "picks": picks,
         "label": (replay or {}).get("label") or {"weak": "Weak Topic Sprint", "rival": "Practice rival", "revision": "Weak chapter revision"}.get(mode) or (label_of(picks, body.exam) if picks else "Missed cards"),
         **({"replay_of": body.replay_of, "replay_note": note} if replay else {}),
         **({"bot": make_bot()} if mode == "rival" else {}), "card_ids": [i for i, _ in picked], "links": links,
         "status": "active", "results": [], "summary": None, "created_at": now_iso(), "completed_at": None}
    try:
        await db["rf_sessions"].insert_one(dict(s))
    except DuplicateKeyError:
        s = await db["rf_sessions"].find_one({"user_id": uid, "request_id": body.request_id})
    return out(s, await cards_of(s["card_ids"], s["links"], body.exam))


async def finish(s: dict, results: List[CardResult], forfeit: bool = False, rival_seen: Optional[int] = None, elapsed_ms: Optional[int] = None) -> dict:
    """Closes a sprint once from the server's own answer key. A closed sprint answers as it did then (idempotent)."""
    db = get_db()
    if s["status"] == "completed":
        return out(s)
    keys = {d["id"]: d for d in await db["content_cards"].find({"id": {"$in": s["card_ids"]}}, {"_id": 0, "id": 1, "answer": 1, "topic": 1, "chapter": 1}).to_list(None)}
    chs = chapters_for(s["exam"])
    name = lambda cid: chs.get((s.get("links") or {}).get(cid, ""), {}).get("name") or keys.get(cid, {}).get("chapter", "")  # noqa: E731
    seen, rows = set(), []
    flags = {"unserved": 0, "too_fast": 0, "wall": False}  # Phase 71 (REQ-7104): answer-integrity checks
    for r in results:
        if r.card_id not in keys or r.card_id not in s["card_ids"] or r.card_id in seen:
            flags["unserved"] += r.card_id not in s["card_ids"]
            continue  # unknown or duplicate ids are dropped
        seen.add(r.card_id)
        outcome = r.outcome
        if outcome in ("correct", "incorrect") and r.ms < MIN_MS:
            flags["too_fast"] += 1
            outcome = "skipped"  # faster than any human read + tap: not counted
        if outcome in ("correct", "incorrect"):
            outcome = "correct" if r.choice is not None and r.choice == int(keys[r.card_id]["answer"]) else "incorrect"
        rows.append({"card_id": r.card_id, "outcome": outcome, "choice": r.choice if outcome in ("correct", "incorrect") else None,
                     "ms": min(r.ms, MS_CAP), "chapter": name(r.card_id), "topic": keys[r.card_id].get("topic") or ""})
    for cid in s["card_ids"]:
        if cid not in seen:
            rows.append({"card_id": cid, "outcome": "skipped", "choice": None, "ms": 0, "chapter": name(cid), "topic": ""})
    n = lambda k: sum(x["outcome"] == k for x in rows)  # noqa: E731
    if not s.get("offline"):  # the server's own clock: the round cannot have been answered faster than MIN_MS a card
        wall = max(0.0, time.time() - datetime.fromisoformat(s["created_at"]).timestamp())
        if (n("correct") + n("incorrect")) * MIN_MS / 1000 > wall + 1:
            flags["wall"] = True
            for x in rows:
                if x["outcome"] in ("correct", "incorrect"):
                    x.update(outcome="skipped", choice=None)
    flagged = bool(flags["unserved"] or flags["too_fast"] or flags["wall"])
    correct, incorrect = n("correct"), n("incorrect")
    answered = correct + incorrect
    weak: dict = {}
    for x in rows:
        if x["outcome"] in ("incorrect", "timed_out"):
            k = x["topic"] or x["chapter"]
            weak[k] = weak.get(k, 0) + 1
    summary = {"total": len(rows), "correct": correct, "incorrect": incorrect, "skipped": n("skipped"), "timed_out": n("timed_out"),
               "answered": answered, "score": correct, "accuracy": round(100 * correct / answered, 1) if answered else None,
               "revise_topics": [k for k, _ in sorted(weak.items(), key=lambda x: -x[1])][:5]}
    rival = None
    if s.get("mode") == "rival":
        # the rival plays only as far as the student did (the cards up to the last one the student reached)
        reached = max((s["card_ids"].index(r.card_id) + 1 for r in results if r.card_id in s["card_ids"]), default=0)
        by = {x["card_id"]: x["outcome"] for x in rows}
        if rival_seen is not None:
            # The live bar (the old app's simulate_bot: the rival's own clock). What it showed is the floor, capped by what the
            # rival could have hit by then (time bounded by the server's own clock); leaving keeps it, finishing lets the
            # rival play out its cards (n = total). So the result never shows less than the bar did.
            wall = max(0.0, time.time() - datetime.fromisoformat(s["created_at"]).timestamp())
            seconds = min((elapsed_ms or 0) / 1000, wall)
            prev = min(rival_seen, rival_hits(s["bot"], len(s["card_ids"]), seconds))
            bot = prev if forfeit else rival_after(s["bot"], len(s["card_ids"]), float("inf"), correct, prev)
        else:  # an older client or a round sent later: the rival plays only as far as the student did
            scores = bot_scores(s["bot"], [by[c] for c in s["card_ids"][:reached]])
            bot = scores[-1] if scores else 0
        rival = {"score": bot, "forfeit": forfeit, "verdict": "loss" if forfeit else "win" if correct > bot else "tie" if correct == bot else "loss"}
    done = await db["rf_sessions"].find_one_and_update({"id": s["id"], "status": "active"},
                                                       {"$set": {"status": "completed", "results": rows, "summary": summary, "completed_at": now_iso(), "rival": rival}},
                                                       return_document=ReturnDocument.AFTER)
    if done:  # this call closed the round: it alone pays (REQ-242), once per round id
        outcomes = ["skipped" for _ in rows] if flagged else [x["outcome"] for x in rows]  # a flagged round earns no credit / rank
        if flagged:
            await db["rf_sessions"].update_one({"id": s["id"]}, {"$set": {"flagged": True, "integrity": flags}})
        if s.get("offline") and not flagged:  # Phase 71: an offline round can't be timed by the server - bounded pay
            why = await offline_unpaid(db, s)
            if why:
                outcomes = ["skipped" for _ in rows]
                await db["rf_sessions"].update_one({"id": s["id"]}, {"$set": {"unpaid": why}})
            elif s.get("paid_day"):
                done["paid_day"] = s["paid_day"]  # P116 triage (real bug): the first answer equals a replay's, which reads it back
        practice = bool(s.get("replay_of"))  # phase 120b (REQ-12008): a replay pays as practice (solo, no diamonds)
        reward = await award(db, s["user_id"], s["id"], "bot" if rival and not practice else "solo", outcomes, won=(rival or {}).get("verdict") == "win" and not practice,
                             diamonds_ok=s.get("mode") in ("fresh", "rival") and not forfeit and not s.get("offline") and not practice, exam=s.get("exam"))
        await db["rf_sessions"].update_one({"id": s["id"]}, {"$set": {"reward": reward}})
        done["reward"] = reward
        return out(done)
    for _ in range(30):  # closed by a parallel call a moment ago: wait for its reward
        cur = await db["rf_sessions"].find_one({"id": s["id"]})
        if cur.get("reward") is not None:
            return out(cur)
        await asyncio.sleep(0.1)
    return out(cur)


OFFLINE_PAID_PER_IP = 6  # ... and at most 6 paid offline rounds a day from one network (made-up ids can't multiply it)
OFFLINE_PAID_PER_DAY = 3  # Phase 71 (REQ-7104): offline rounds are scored on the phone, so at most 3 a day pay (no diamonds)


async def offline_unpaid(db, s) -> Optional[str]:
    """Why this offline round earns nothing (None = it pays): played in the future / over 7 days ago, or the day's paid quota used."""
    now = time.time()
    try:
        played = datetime.fromisoformat((s.get("played_at") or "").replace("Z", "+00:00")).timestamp()
    except ValueError:
        played = now
    if played > now + 300 or played < now - 7 * 86400:
        return "played_at"
    if s["user_id"].startswith("g:") and not await db["guests"].find_one({"guest_id": s["user_id"][2:], "over_cap": {"$ne": True}}, {"_id": 1}):
        return "unregistered_guest"  # a made-up or over-cap guest plays, but only a registered guest (5 a network a day) or an account is paid
    day = datetime.fromtimestamp(now + 19800, tz=timezone.utc).strftime("%Y-%m-%d")  # IST day
    if s.get("ip") and await db["rf_sessions"].count_documents({"offline": True, "ip": s["ip"], "paid_day": day}) >= OFFLINE_PAID_PER_IP:
        return "network_cap"
    res = await db["rf_offline_pay"].find_one_and_update({"uid": s["user_id"], "day": day, "n": {"$lt": OFFLINE_PAID_PER_DAY}},
                                                         {"$inc": {"n": 1}}, upsert=False, return_document=ReturnDocument.AFTER)
    if not res:
        try:
            await db["rf_offline_pay"].insert_one({"uid": s["user_id"], "day": day, "n": 1})
        except DuplicateKeyError:
            return "daily_cap"
    await db["rf_sessions"].update_one({"id": s["id"]}, {"$set": {"paid_day": day}})
    s["paid_day"] = day
    return None


@router.post("/sessions/{sid}/complete")
async def complete(sid: str, body: CompleteIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    s = await get_db()["rf_sessions"].find_one({"id": sid, "user_id": uid})
    if not s:
        raise HTTPException(404, "Session not found.")
    return await finish(s, body.results, body.forfeit, body.rival_seen, body.elapsed_ms)


@router.post("/sessions/offline")
async def offline(body: OfflineIn, request: Request, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """A sprint dealt and played on the phone, sent up afterwards. The same request id is the same sprint."""
    uid = await player(authorization, x_guest_id)
    db = get_db()
    s = await db["rf_sessions"].find_one({"user_id": uid, "request_id": body.request_id})
    if not s:
        chs = chapters_for(body.exam)
        docs = await db["content_cards"].find({"id": {"$in": list(dict.fromkeys(body.card_ids))}, "wc.served": True}, {"_id": 0, "id": 1, "wc.links": 1}).to_list(MAX_ROUND)
        links = {d["id"]: next((x for x in d["wc"]["links"] if x in chs), None) for d in docs}
        ids = [i for i in dict.fromkeys(body.card_ids) if links.get(i)]
        if not ids:
            raise HTTPException(404, "These cards are no longer in the bank.")
        picks = normalise(body.picks, body.exam) if body.picks else None
        s = {"id": str(uuid.uuid4()), "user_id": uid, "request_id": body.request_id, "exam": body.exam, "mode": "repeat_missed" if body.repeat else "fresh",
             "picks": picks, "label": label_of(picks, body.exam) if picks else "Mixed", "card_ids": ids, "links": {i: links[i] for i in ids},
             "status": "active", "results": [], "summary": None, "created_at": now_iso(), "completed_at": None, "offline": True, "played_at": body.played_at, "ip": client_ip(request)}
        try:
            await db["rf_sessions"].insert_one(dict(s))
        except DuplicateKeyError:  # the same round sent twice at the same moment
            s = await db["rf_sessions"].find_one({"user_id": uid, "request_id": body.request_id})
    return await finish(s, body.results)


@router.get("/history")
async def history(exam: Literal["JEE", "NEET"], authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    docs = await get_db()["rf_sessions"].find({"user_id": uid, "exam": exam, "status": "completed"},
                                              {"_id": 0, "id": 1, "label": 1, "mode": 1, "summary": 1, "completed_at": 1, "exam": 1, "rival": 1, "replay_of": 1}).sort("completed_at", -1).limit(50).to_list(50)
    return {"items": docs}


@router.get("/sessions/{sid}")
async def get_session(sid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    s = await get_db()["rf_sessions"].find_one({"id": sid, "user_id": uid})
    if not s:
        raise HTTPException(404, "Session not found.")
    return out(s, await cards_of(s["card_ids"], s.get("links") or {}, s["exam"]))


@router.get("/catalog")
async def catalog(exam: Literal["JEE", "NEET"]):
    """The picker: tabs -> subjects -> (Botany / Zoology) -> Class 11 then Class 12 -> chapters with their card counts."""
    counts = await card_counts()
    chs = chapters_for(exam)
    tabs = []
    for tab, subjects in TABS[exam]:
        subs = []
        for name in subjects:
            rows = sorted((c for c in chs.values() if c["subject"] == name), key=lambda c: (c["class"], c.get("group") or "", c.get("order") or 0))
            blocks: list = []
            for c in rows:
                head = " · ".join(x for x in (c.get("group"), c["class"]) if x)
                if not blocks or blocks[-1]["heading"] != head:
                    blocks.append({"heading": head, "chapters": []})
                blocks[-1]["chapters"].append({"id": c["id"], "name": c["name"], "count": counts.get(c["id"], 0)})
            subs.append({"name": name, "total": sum(ch["count"] for b in blocks for ch in b["chapters"]), "blocks": blocks})
        tabs.append({"name": tab, "subjects": subs})
    return {"exam": exam, "tabs": tabs, "counts": list(COUNTS), "seconds_per_card": CARD_SECONDS}


# ---------- the phone's card bank (REQ-226): one part per subject, listed with hashes ----------
_parts: dict = {}


def _build_parts(docs: list, chs: dict) -> dict:
    by: dict = {}
    for c in docs:
        link = next(x for x in c["wc"]["links"] if x in chs)
        card = public_card(c, link, chs)
        if c.get("verified") == 1:
            card["v"] = 1  # Phase 114 (REQ-11405): the phone's own deal is verified-first too
            if c["wc"].get("exam") == "NEET" and any(x.startswith("neet-") for x in chs):
                card["o"] = 1  # P124: ... and NEET-own first (NEET bank only)
        by.setdefault(card["subject"], []).append(card)
    built = {}
    for subject, cards in by.items():
        cards.sort(key=lambda x: x["id"])
        text = json.dumps({"subject": subject, "cards": cards}, ensure_ascii=False, separators=(",", ":")).encode()
        built[subject] = {"subject": subject, "hash": hashlib.sha256(text).hexdigest()[:24], "cards": len(cards), "bytes": len(text), "body": text}
    return built


async def parts(exam: str) -> dict:
    hit = _parts.get(exam)
    if hit and time.monotonic() - hit[0] < POOL_TTL:
        return hit[1]
    async with _lock(f"parts:{exam}"):
        hit = _parts.get(exam)
        if hit and time.monotonic() - hit[0] < POOL_TTL:
            return hit[1]
        chs = chapters_for(exam)
        docs = [c async for c in get_db()["content_cards"].find({"wc.served": True, "wc.links": {"$in": list(chs)}}, {"_id": 0}).batch_size(4000)]
        built = await asyncio.to_thread(_build_parts, docs, chs)
        _parts[exam] = (time.monotonic(), built)
        return built


@router.get("/bank")
async def bank(exam: Literal["JEE", "NEET"]):
    return {"exam": exam, "parts": [{k: v for k, v in p.items() if k != "body"} for p in (await parts(exam)).values()]}


@router.get("/bank/part")
async def bank_part(exam: Literal["JEE", "NEET"], subject: str, request: Request):
    p = (await parts(exam)).get(subject)
    if not p:
        raise HTTPException(404, "No such part.")
    etag = f'"{p["hash"]}"'
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers={"ETag": etag})
    return Response(p["body"], media_type="application/json", headers={"ETag": etag, "Cache-Control": "private, max-age=21600"})


# ---------- guest -> account (REQ-234): the guest's sprints become the account's, once (the registry guarantees once) ----------
async def merge_sprints(db, account: dict, guest_id: str, payload: dict) -> dict:
    res = await db["rf_sessions"].update_many({"user_id": f"g:{guest_id}"}, {"$set": {"user_id": f"a:{account['_id']}", "merged_from": guest_id}})
    return {"sprints": res.modified_count}


register("sprints", merge_sprints)
register("rewards", merge_rewards)


async def weak_deck(uid: str, exam: str, count: int) -> list:
    """Weak Topic Sprint: up to `count` cards from the weak subtopics only, in turn from each: the player's own
    still-missed cards first, then cards not met lately, then the rest. No prompt twice."""
    topics = await weak_topics(get_db(), uid, exam)
    if not topics:
        return []
    avoid = await seen_cards(uid, exam)
    lanes = []
    for t in topics:
        rows = await get_db()["content_cards"].find({"wc.served": True, "wc.links": t["chapter_id"], "$or": [{"topic": t["topic"]}, {"chapter": t["topic"]}]},
                                                    {"_id": 0, "id": 1, "prompt": 1}).to_list(400)
        random.shuffle(rows)
        rows.sort(key=lambda c: (c["id"] not in t["weak_ids"], c["id"] in avoid))
        lanes.append([(c["id"], t["chapter_id"], fingerprint(c["prompt"])) for c in rows])
    seen, ids, deck = set(), set(), []
    while len(deck) < count and any(lanes):
        for lane in lanes:
            while lane:
                cid, ch, fp = lane.pop(0)
                if fp not in seen and cid not in ids:
                    seen.add(fp), ids.add(cid), deck.append((cid, ch))
                    break
            if len(deck) >= count:
                break
    return deck


@router.get("/profile")
async def profile(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    return public_profile(await get_db()["rf_profiles"].find_one({"uid": uid}) or {})


@router.get("/weak")
async def weak(exam: Literal["JEE", "NEET"], authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    topics = await weak_topics(get_db(), uid, exam)
    # how many cards those subtopics can deal (the old app's WeakSprint: "{N} subtopics · {min(n, cards)} cards")
    cards = 0
    for t in topics:
        cards += await get_db()["content_cards"].count_documents({"wc.served": True, "wc.links": t["chapter_id"], "$or": [{"topic": t["topic"]}, {"chapter": t["topic"]}]})
    return {"topics": [{k: v for k, v in t.items() if k != "weak_ids"} | {"weak": len(t["weak_ids"])} for t in topics], "cards": cards}


@router.get("/revision")
async def revision(exam: Literal["JEE", "NEET"], authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    rows = await weak_chapters(get_db(), uid, exam)
    return {"chapters": rows, "cards": sum(r["remaining"] for r in rows)}


async def ensure_indexes(db) -> None:
    await db["rf_sessions"].create_index([("user_id", 1), ("request_id", 1)], unique=True, name="player_request")
    await db["rf_sessions"].create_index([("user_id", 1), ("exam", 1), ("status", 1), ("completed_at", -1)], name="history")
    await db["rf_sessions"].create_index([("user_id", 1), ("exam", 1), ("created_at", -1)], name="recent")
    await db["rf_offline_pay"].create_index([("uid", 1), ("day", 1)], unique=True, name="uid_day")
    await db["rf_sessions"].create_index([("ip", 1), ("paid_day", 1)], name="offline_ip_day", partialFilterExpression={"offline": True})
    await db["rf_sessions"].create_index("id", unique=True, name="sid")
    await db["rf_awards"].create_index([("uid", 1), ("ref", 1)], unique=True, name="pay_once")
    await db["rf_profiles"].create_index("uid", unique=True, name="uid")
