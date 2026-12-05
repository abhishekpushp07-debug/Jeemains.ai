"""Question tags: what the website's super admin says about each question of a paper (GET /api/tags/paper/<set_id>).

The super admin's AI tags a question ONCE, on the question itself; every paper that carries that question (All India,
chapter-wise, Student Choice, Misfire Mock, PYQ, a shift paper) then gives the same tags. This server reads nothing and
matches nothing by itself: it carries what the website says and puts it into the ONE form the phone draws.

The phone knows five shapes and nothing else: a chip on a question, a table (counted on the phone from the student's own
right and wrong answers), a highlight card, a note under a solution, and the JEE Main question a question matched.
WHICH tags exist, their names, words, colours and order are decided HERE and by the website, so a tag the website
starts sending next month shows by itself, with no app update (phones get none before July 2027).

The website's side (memory/WEBSITE_TAGS_NOTE.md): one door, suggested GET /api/question-tags/<set_id>, open without
sign-in; 404 = this paper has no tags to show yet. It is read when a student opens a result of that paper, at most once
in five minutes for each paper, and kept in this server's memory only.

For the owner's eyes on the preview only: documents with `sample: true` in `question_tags` (written by
tests/tags_sample.py) are read only by the workspace's own server (workspace.py tells why). A sample may also lend each
question one of the four levels (`levels` in the answer, marked `levels_look`), so the owner can see them before the
website sends its own."""
import logging
import os
import re
import time
from collections import deque
from datetime import datetime

from fastapi import APIRouter, Path

import matched
import workspace
from fast_json import FastJSONResponse
from jl_transport import UpstreamError, canonical_request
from matched import ID, _id, _number, _side, _text, real_shift, site_data
from metadata_cache import MetadataCache

logger = logging.getLogger("jeelive")

# ---- What the owner can change after the store build (edit, then Publish) -------------------------------------------
# The switch for students. "off": no phone asks for tags and this server gives none (every screen as before).
# "on": tags show wherever the website has sent them. The workspace's own server (the preview) is always on.
# On since 5 Dec 2026 (the owner: "App tags nahi dikha rha"; the website's own "Tags students ko" switch is On).
TAGS = "on"
# The website's door (on JEELIVE_API, which ends in /api), and how long one answer is kept for a paper: 30 seconds, so
# a highlight card leaves the phones about 90 seconds after the owner takes its Matched shift back ("Wapas lo"; the
# website keeps its own answer 60 seconds, its note of 30 Nov 2026).
SITE_PATH = "question-tags"
SITE_EVERY = 30
# The most reads of that door one server process makes in a minute, whatever is asked of it (a paper beyond that simply
# shows its tags a little later): nobody can make this server press on the website.
SITE_PER_MINUTE = 240
# A tag the website sends under one of these names is shown with these words, in this order; any other name is shown
# under its own name ("ncert_line" -> "Ncert line", table "Ncert line-wise") after these. Per name:
#   title  the word for the tag           table  the heading of its table in Analysis > Performance (False = no table)
#   tone   its colour: info (blue) teal warn (amber) brand (red) good (green) bad (red) plain mute
#   hide   True = never shown
NAMES = {
    "topic": {"title": "Topic", "table": "Topic-wise", "tone": "info"},
    "subtopic": {"title": "Sub-topic", "table": "Sub-topic-wise", "tone": "info"},
    "concept": {"title": "Concept", "table": "Concept-wise", "tone": "teal"},
    "type": {"title": "Type", "table": "Sawaal ka type", "tone": "teal"},
    "skill": {"title": "Skill", "table": "Skill-wise", "tone": "warn"},
    "source": {"title": "Source", "table": "Source-wise", "tone": "plain"},
}
# The small heading and the line under the title of every tag table (a name above may carry its own "kicker" / "note"),
# and the colour of a highlight card.
TABLE_KICKER, TABLE_NOTE, CARD_TONE = "SAWAALON KE TAGS", "Row par tap karo, uske sawaal khulenge.", "teal"
# Never drawn from this door: the Analysis already shows them from the website's own analysis (note, part B).
HIDDEN = ("subject", "chapter", "difficulty", "level")
# The colours a name not listed above takes, in turn.
TONES = ("info", "teal", "warn", "brand", "plain", "mute")
# Limits: what fits a phone's screen.
MAX_QUESTIONS, MAX_CHIPS, MAX_VALUES, MAX_NOTES, MAX_JEE, MAX_CARDS, MAX_TABLES, MAX_ROWS = 300, 6, 4, 3, 2, 2, 6, 40
MAX_JEE_PAPER, MAX_SHIFTS = 60, 12  # JEE questions carried for one paper, and Matched shifts read for it
# A table needs a value that at least this many questions share: sixteen rows of one question each tell nothing.
MIN_SHARED = 2
# The words over a JEE Main question.
WORDS = {"jee": "JEE MAIN {year} MEIN AAYA", "where": "{day} · Shift {shift}", "number": " · Q{n}"}
# ----------------------------------------------------------------------------------------------------------------------

ALL_TONES = ("info", "teal", "warn", "brand", "good", "bad", "plain", "mute")
LEVELS = ("easy", "medium", "hard", "extreme")  # the four levels, as the phone reads them (frontend/src/analysis/levels.ts)
NAME = re.compile(r"^[a-z][a-z0-9_]{0,29}$")
PUBLIC = {"Cache-Control": "public, max-age=30"}
RETRY = 30  # seconds before the website is asked again about a paper it did not answer for
MAX_PAPERS, MAX_BYTES, MAX_ENTRY = 400, 16 * 1024 * 1024, 2 * 1024 * 1024
NONE = {"updated_at": 0, "questions": {}, "tables": [], "cards": []}
_failed: dict = {}
_asked: deque = deque()


def room() -> bool:
    """Whether the website may be asked now (SITE_PER_MINUTE); a yes is counted."""
    now = time.monotonic()
    while _asked and now - _asked[0] > 60:
        _asked.popleft()
    if len(_asked) >= SITE_PER_MINUTE:
        return False
    _asked.append(now)
    return True


class PaperCache(MetadataCache):
    """The same cache with room for more papers than the shared limit of 64 entries: most answers here are a few bytes
    ("this paper has no tags"), and each one saves a call to the website."""
    def _remember(self, key, value, raw, ttl):
        if len(raw) > MAX_ENTRY:
            return
        if key in self._l1:
            self._bytes -= self._l1.pop(key)[2]
        self._l1[key] = (time.monotonic() + ttl, value, len(raw), ttl)
        self._bytes += len(raw)
        while self._bytes > MAX_BYTES or len(self._l1) > MAX_PAPERS:
            self._bytes -= self._l1.popitem(last=False)[1][2]

    def last(self, key):
        """The copy still held, even past its time: better than nothing while the website is not answering."""
        entry = self._l1.get(key)
        return entry[1] if entry else None


cache = PaperCache(shared="tags")


class Busy(Exception):
    """The website did not say yes or no for this paper: nothing is kept, and it is asked again a little later."""


def on() -> bool:
    return TAGS == "on" or workspace.own()


def _line(value, limit: int) -> str:
    """Short words on one line."""
    return re.sub(r"\s+", " ", _text(value, 4 * limit))[:limit].strip()


def _values(value) -> list:
    """A tag's value: a short text, or a list of up to four. Numbers, true / false and nested data are not words."""
    out = []
    for v in (value if isinstance(value, list) else [value])[:MAX_VALUES]:
        text = _line(v, 40)
        if text and text not in out:
            out.append(text)
    return out


def tag_rows(row) -> list:
    """One question's tags as [(name, [values])], in the order sent. A name is letters, digits and _ ("NCERT line" is
    read as ncert_line); a hidden name, an odd name or an empty value is left out. They come under `tags`
    ({name: value}); the website's door of 30 Nov 2026 gives its six named fields (topic, subtopic, concept, type, skill,
    source) and may give them on the question's row itself: then those six are read from the row (nothing else of it)."""
    out = []
    tags = {**{n: row[n] for n in NAMES if n in row}, **(row["tags"] if isinstance(row.get("tags"), dict) else {})}
    for raw, value in tags.items():
        name = re.sub(r"[\s-]+", "_", raw.strip().lower()) if isinstance(raw, str) else ""
        if not NAME.match(name) or name in HIDDEN or NAMES.get(name, {}).get("hide") or any(name == n for n, _ in out):
            continue
        values = _values(value)
        if values:
            out.append((name, values))
    return out


def title_of(name: str) -> str:
    return NAMES.get(name, {}).get("title") or name.replace("_", " ").capitalize()


def table_title(name: str) -> str:
    return NAMES.get(name, {}).get("table") or title_of(name) + "-wise"


def _notes(value) -> list:
    out = []
    for row in value if isinstance(value, list) else []:
        text = _text(row.get("text"), 600) if isinstance(row, dict) else ""
        if text:
            out.append({"title": _line(row.get("title"), 40), "text": text})
        if len(out) == MAX_NOTES:
            break
    return out


def _shift(value) -> str:
    if not real_shift(value):
        return ""
    try:
        datetime.strptime(value[:10], "%Y-%m-%d")
    except ValueError:
        return ""
    return value


def _jee(value, shifts: dict) -> list:
    """The JEE Main questions this one matched: where each was asked, how close, and the question itself. The question
    is the one sent with the row (`jee`), else the one Matched has for that shift and number. None found = left out."""
    out = []
    for row in value if isinstance(value, list) else []:
        sid = _shift(row.get("shift")) if isinstance(row, dict) else ""
        if not sid:
            continue
        n = _number(row.get("n"), 300)
        side = _side(row.get("jee")) or next((i["jee"] for i in (shifts.get(sid) or {}).get("items", []) if n and i["n"] == n), None)
        if not side:
            continue
        day = datetime.strptime(sid[:10], "%Y-%m-%d")
        where = WORDS["where"].format(day=f"{day.day} {day.strftime('%b')}", shift=sid[-1]) + (WORDS["number"].format(n=n) if n else "")
        out.append({"head": WORDS["jee"].format(year=sid[:4]), "where": where, "tag": _line(row.get("tag"), 40), "jee": side})
        if len(out) == MAX_JEE:
            break
    return out


def _cards(value) -> list:
    out = []
    for row in value if isinstance(value, list) else []:
        title = _line(row.get("title"), 40) if isinstance(row, dict) else ""
        if not title:
            continue
        ids = row.get("question_ids") if isinstance(row.get("question_ids"), list) else []
        out.append({"title": title, "text": _line(row.get("text"), 120), "tone": CARD_TONE,
                    "ids": list(dict.fromkeys(q for q in (_id(x) for x in ids[:MAX_QUESTIONS]) if q))})
        if len(out) == MAX_CARDS:
            break
    return out


def wanted(data) -> list:
    """The Matched shifts whose questions this paper's tags point to (those that do not bring the question along)."""
    out = []
    for row in (data.get("questions") if isinstance(data, dict) and isinstance(data.get("questions"), list) else [])[:MAX_QUESTIONS]:
        for m in (row.get("matched") if isinstance(row, dict) and isinstance(row.get("matched"), list) else []):
            sid = _shift(m.get("shift")) if isinstance(m, dict) else ""
            if sid and not isinstance(m.get("jee"), dict) and sid not in out and len(out) < MAX_SHIFTS:
                out.append(sid)
    return out


def shape(data, shifts=None, jee: bool = True) -> dict:
    """The website's answer for one paper, as the phone draws it. `shifts` {shift id: that shift as Matched shapes it};
    `jee` False = no JEE Main questions (the paper is itself a Matched paper: it shows them already)."""
    rows = data.get("questions") if isinstance(data, dict) and isinstance(data.get("questions"), list) else []
    tagged, extras, seen, carried = {}, {}, [], 0
    for row in rows[:MAX_QUESTIONS]:
        qid = _id(row.get("question_id")) if isinstance(row, dict) else ""
        if not qid or qid in tagged:
            continue
        tagged[qid] = tag_rows(row)
        seen += [name for name, _ in tagged[qid] if name not in seen]
        asked = _jee(row.get("matched"), shifts or {})[:max(0, MAX_JEE_PAPER - carried)] if jee else []
        carried += len(asked)
        extras[qid] = {"notes": _notes(row.get("notes")), "jee": asked}
    # The listed names first, in their order; then the others, in the order the paper brought them.
    names = [n for n in NAMES if n in seen] + [n for n in seen if n not in NAMES]
    others = [n for n in names if n not in NAMES]
    tone = {n: NAMES[n]["tone"] if NAMES.get(n, {}).get("tone") in ALL_TONES else TONES[others.index(n) % len(TONES)] if n in others else "mute" for n in names}
    questions = {}
    for qid, tags in tagged.items():
        mine = dict(tags)
        chips = [{"key": n, "name": title_of(n), "text": v, "tone": tone[n]} for n in names for v in mine.get(n, [])][:MAX_CHIPS]
        if chips or extras[qid]["notes"] or extras[qid]["jee"]:
            questions[qid] = {"chips": chips, **extras[qid]}
    tables = []
    for n in names:
        if NAMES.get(n, {}).get("table") is False or len(tables) == MAX_TABLES:
            continue
        groups = {}
        for qid, tags in tagged.items():
            for v in dict(tags).get(n, []):
                groups.setdefault(v, []).append(qid)
        # The same on every question, on too many values to read, or shared by no two questions: chips only.
        whole = len(groups) == 1 and len(next(iter(groups.values()))) == len(tagged)
        if not groups or whole or len(groups) > MAX_ROWS or max(len(ids) for ids in groups.values()) < MIN_SHARED:
            continue
        tables.append({"key": n, "title": table_title(n), "kicker": _line(NAMES.get(n, {}).get("kicker") or TABLE_KICKER, 30),
                       "note": _line(NAMES.get(n, {}).get("note") or TABLE_NOTE, 120),
                       "rows": [{"name": v, "ids": ids} for v, ids in sorted(groups.items(), key=lambda g: -len(g[1]))]})
    stamp = data.get("updated_at") if isinstance(data, dict) else None
    return {"updated_at": int(stamp) if isinstance(stamp, (int, float)) and not isinstance(stamp, bool) and 0 < stamp < 10 ** 11 else 0,
            "questions": questions, "tables": tables, "cards": _cards(data.get("cards") if isinstance(data, dict) else None)}


def sample_levels(data) -> dict:
    """{question id: level} of a made-up sample: the owner's preview look of the four levels (Easy, Medium, Hard,
    Extremely hard). A real paper's levels come in the website's own analysis (`questions[].level`), never from this
    door: `level` in the website's answer here stays hidden."""
    out = {}
    for row in (data.get("questions") if isinstance(data.get("questions"), list) else [])[:MAX_QUESTIONS]:
        qid = _id(row.get("question_id")) if isinstance(row, dict) else ""
        if qid and isinstance(row.get("level"), str) and row["level"] in LEVELS:
            out[qid] = row["level"]
    return out


async def read_site(client, set_id: str):
    """(status, data) of the website's door for one paper; (0, None) when there is no website to ask."""
    base, http = os.environ.get("JEELIVE_API", "").rstrip("/"), client()
    if not base or http is None:
        return 0, None
    path = f"{SITE_PATH}/{set_id}"
    r = await canonical_request(http, "GET", f"{base}/{path}", path=path, params=None, body=None, headers={"Accept": "application/json"})
    try:
        return r.status_code, site_data(r.json()) if r.is_success else None
    except ValueError:
        return r.status_code, None


async def load(db, client, set_id: str) -> dict:
    """One paper's tags from the website (on the preview, a made-up sample when the website has none), shaped."""
    status, data = 0, None
    try:
        if room():
            status, data = await read_site(client, set_id)
    except UpstreamError:
        pass
    body = data if status == 200 and isinstance(data, dict) and isinstance(data.get("questions"), list) else None
    lent = {}
    if body is None and workspace.own():
        doc = await db.question_tags.find_one({"_id": set_id, "sample": True, "listed": True})
        body = doc.get("body") if doc and isinstance(doc.get("body"), dict) else None
        lent = sample_levels(body) if body else {}
    if body is None:
        if status == 404:  # the website's plain "no tags for this paper yet": kept, so it is not asked again for a while
            return NONE
        if len(_failed) > 2000:
            _failed.clear()
        _failed[set_id] = time.monotonic()
        raise Busy()
    # A Matched paper shows the JEE question under each of its own already (src/matched/MatchedWith.tsx).
    own, _ = await matched.cache.get_or_load("paper:" + set_id, lambda: matched.load_paper(db, set_id), ttl=60)
    shifts = {}
    if not own:
        for sid in wanted(body):
            shifts[sid], _ = await matched.cache.get_or_load("shift:" + sid, lambda sid=sid: matched.load_shift(db, sid), ttl=60)
    out = shape(body, shifts, jee=not own)
    return {**out, "levels": lent, "levels_look": True} if lent else out


async def tags_of(db, client, set_id: str) -> dict:
    """Never fails and never makes a student wait twice: no answer from the website = the last copy this server still
    holds, else no tags for now."""
    key = "paper:" + set_id
    if time.monotonic() - _failed.get(set_id, float("-inf")) < RETRY:
        return cache.last(key) or NONE
    try:
        data, _ = await cache.get_or_load(key, lambda: load(db, client, set_id), ttl=SITE_EVERY)
    except Busy:
        return NONE
    except Exception as e:  # noqa: BLE001 - tags are an extra: the result and its analysis never depend on them
        logger.warning("question tags: not read: %s", type(e).__name__)
        _failed[set_id] = time.monotonic()
        return NONE
    return data


def make_router(db, client):
    r = APIRouter()

    @r.get("/tags/paper/{set_id}")
    async def paper(set_id: str = Path(..., pattern=ID)):
        """Public, as the website's door is: a paper's tags are the same for everyone."""
        if not on():
            return FastJSONResponse({"on": False}, headers=PUBLIC)
        return FastJSONResponse({"on": True, "set_id": set_id, **await tags_of(db, client, set_id)}, headers=PUBLIC)

    return r
