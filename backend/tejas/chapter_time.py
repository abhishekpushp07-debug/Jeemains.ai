"""Chapter-wise tests of the home exam: time by the profile ratio a question (JeeLive: Physics 2.4, Chemistry 1.6, Mathematics 3.2; NEET UG 1.4 / 1.0 / 0.8 / 0.8), the sum rounded up,
180 at most (owner 28 Nov, app list A4). Applied once per database to the tests already there (each marked `minutes_rule`, its
old time kept in `minutes_before_rule`); chapter books read after this make their tests by the ratio. Tests made later by other
paths keep the time they were made with. A running attempt keeps its own clock; competition tests keep their published window."""
import logging, time
from collections import Counter
from .choice import MINUTES, minutes_for
from .db import db, sets
from .structure import CHAPTER_FILTER

RULE, CAP, DONE = 'ratio-v1', 180, 'chapter-time-ratio-v1'
from .exam_profile import key as _key
CHAPTERS = {'exam': _key(), 'competition': {'$ne': True}, **CHAPTER_FILTER}   # the home exam's chapter tests (JeeLive: JEE Main)
log = logging.getLogger('tejas')


def chapter_minutes(subject, count, per=None):
    per = per or MINUTES   # the owner's rates (choice.rates()) when the caller has them, else the profile
    if subject not in per or count < 1:
        return None
    return min(CAP, minutes_for({subject: count}, per))


def subject_of(s):
    if s.get('chapter_subject') in MINUTES:
        return s['chapter_subject']
    seen = Counter(q.get('subject') for q in s.get('questions') or [] if q.get('subject') in MINUTES)
    return seen.most_common(1)[0][0] if seen else None


async def apply_ratio():
    """Idempotent; safe on several servers at once (each test is written once, guarded by the mark)."""
    changed = 0
    async for s in sets.find({**CHAPTERS, 'minutes_rule': {'$ne': RULE}},
                             {'_id': 0, 'id': 1, 'chapter_subject': 1, 'questions.subject': 1, 'rules.minutes': 1}):
        old, m = (s.get('rules') or {}).get('minutes'), chapter_minutes(subject_of(s), len(s.get('questions') or []))
        if m is None or old is None:
            log.warning('chapter-wise time: %s left as it is (no P/C/M subject, no questions or no time)', s['id'])
            continue
        done = await sets.update_one({'id': s['id'], 'minutes_rule': {'$ne': RULE}},
                                     {'$set': {'rules.minutes': m, 'minutes_rule': RULE, 'minutes_before_rule': old},
                                      '$inc': {'revision': 1}})
        changed += done.modified_count
    return changed


async def apply_ratio_once():
    """Server start: the first time only; afterwards a time set by any other path is never replaced."""
    if await db.tejas_migrations.find_one({'_id': DONE, 'state': 'done'}, {'_id': 1}):
        return 0
    changed = await apply_ratio()
    await db.tejas_migrations.update_one({'_id': DONE}, {'$set': {'state': 'done', 'finished_at': time.time()}, '$inc': {'changed': changed}}, upsert=True)
    log.info('chapter-wise time by ratio applied to %s JEE Main chapter tests', changed)
    return changed
