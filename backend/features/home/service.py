"""Home config service: the row lives in Mongo (`home_config`), seeded once if missing, cached briefly in memory.
The Phase 26 owner page will edit this document; nothing here ever deletes or overwrites it."""
import os
import time
from datetime import datetime, timezone

from core.db import get_db
from features.home.models import Countdown, HomeConfigDoc, HomeResponse, Share, StoriesByExam, StoriesRow, StoryItem, SubjectStory

COLLECTION = "home_config"
KEY = "home"
CACHE_SECONDS = 30

DEFAULT_STORIES = [
    StoryItem(id="c11-formulae", name="Class 11 Formulae", state="soon", kind="formulae", cls="11", order=1),
    StoryItem(id="c12-formulae", name="Class 12 Formulae", state="soon", kind="formulae", cls="12", order=2),
    StoryItem(id="c11-concepts", name="Class 11 Concepts", state="soon", kind="concepts", cls="11", order=3),
    StoryItem(id="c12-concepts", name="Class 12 Concepts", state="soon", kind="concepts", cls="12", order=4),
]

# Phase 2 (REQ-136/137): JEE 6 rings, NEET 8 rings, each subject as Class 11 then Class 12. Still "soon".
STORY_SUBJECTS = {"JEE": ["Physics", "Chemistry", "Maths"], "NEET": ["Physics", "Chemistry", "Botany", "Zoology"]}
DEFAULT_STORIES_BY_EXAM = StoriesByExam(by_exam={
    exam: [SubjectStory(id=f"{exam.lower()}-{subj.lower()}-{cls}", subject=subj, cls=cls, state="soon", order=i * 2 + k + 1)
           for i, subj in enumerate(subjects) for k, cls in enumerate(("11", "12"))]
    for exam, subjects in STORY_SUBJECTS.items()})

# Official dates only (never guessed). JEE Main 2027 Session 1: NTA notice of 24 Oct 2026 gives 20–28 Jan 2027.
DEFAULT_COUNTDOWN = [
    Countdown(exam="JEE", name="JEE Main 2027 · Session 1", date="2027-01-20", date_label="20 Jan 2027",
              source="Source: NTA notice, 24 Oct 2026", announced_on="2026-10-24"),
    Countdown(exam="NEET", name="NEET UG 2027", note="Date abhi announce nahi hui"),
]
DEFAULT_SHARE_MESSAGE = {
    "JEE": "JEE ki taiyari ke liye Wit Cards try karo: Rank, Rapid Fire aur Stories, ek hi calm app mein. {url}",
    "NEET": "NEET ki taiyari ke liye Wit Cards try karo: Rank, Rapid Fire aur Stories, ek hi calm app mein. {url}",
}

_cache: dict = {"at": 0.0, "value": None}


def default_config() -> HomeConfigDoc:
    return HomeConfigDoc(key=KEY, version=2, stories=StoriesRow(items=DEFAULT_STORIES), stories_by_exam=DEFAULT_STORIES_BY_EXAM, countdown=DEFAULT_COUNTDOWN,
                         share_message=DEFAULT_SHARE_MESSAGE, updated_at=datetime.now(timezone.utc).isoformat())


async def seed_home_config() -> None:
    try:
        col = get_db()[COLLECTION]
        await col.update_one({"key": KEY}, {"$setOnInsert": default_config().to_mongo()}, upsert=True)
        # Revision 3: add fields an older document lacks (adds only; never overwrites or deletes)
        await col.update_one({"key": KEY, "countdown": {"$exists": False}}, {"$set": {"countdown": [c.model_dump() for c in DEFAULT_COUNTDOWN]}})
        await col.update_one({"key": KEY, "share_message": {"$exists": False}}, {"$set": {"share_message": DEFAULT_SHARE_MESSAGE}})
        # Phase 2: the subject-and-class row is added beside the old one (which stays, unused)
        await col.update_one({"key": KEY, "stories_by_exam": {"$exists": False}}, {"$set": {"stories_by_exam": DEFAULT_STORIES_BY_EXAM.model_dump(), "version": 2}})
    except Exception:
        pass  # Mongo unreachable at start: the endpoint still answers with the default


async def get_home() -> HomeResponse:
    now = time.monotonic()
    if _cache["value"] is not None and now - _cache["at"] < CACHE_SECONDS:
        return _cache["value"]
    try:
        doc = HomeConfigDoc.from_mongo(await get_db()[COLLECTION].find_one({"key": KEY}))
    except Exception:
        doc = None
    cfg = doc or default_config()
    row = cfg.stories_by_exam or DEFAULT_STORIES_BY_EXAM
    row = StoriesByExam(layout=row.layout, by_exam={e: sorted(items, key=lambda s: s.order) for e, items in row.by_exam.items()})
    share = Share(url=os.environ["APP_SHARE_URL"], message=cfg.share_message or DEFAULT_SHARE_MESSAGE)
    value = HomeResponse(version=cfg.version, stories=row,
                         countdown=cfg.countdown or DEFAULT_COUNTDOWN, share=share)
    _cache.update(at=now, value=value)
    return value
