"""JEE Main chapter-wise tests: time by the ratio, Physics 2.4, Chemistry 1.6, Maths 3.2 minutes a question, the sum rounded up,
180 at most (owner 28 Nov, app list A4). Applied once to the tests already there (each marked `minutes_rule`, its old time kept
in `minutes_before_rule`), and to every chapter book read after this. A running attempt keeps its own clock; a test whose time
the owner set by hand after this is never changed again."""
from collections import Counter
from .choice import MINUTES, minutes_for
from .db import sets

RULE, CAP = 'ratio-v1', 180
CHAPTERS = {'exam': 'JEE Main', '$or': [{'chapter_book_id': {'$exists': True}}, {'test_kind': 'chapter'}]}


def chapter_minutes(subject, count):
    if subject not in MINUTES or count < 1:
        return None
    return min(CAP, minutes_for({subject: count}, MINUTES))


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
        m = chapter_minutes(subject_of(s), len(s.get('questions') or []))
        if m is None:
            continue
        done = await sets.update_one({'id': s['id'], 'minutes_rule': {'$ne': RULE}},
                                     {'$set': {'rules.minutes': m, 'minutes_rule': RULE, 'minutes_before_rule': s['rules']['minutes']},
                                      '$inc': {'revision': 1}})
        changed += done.modified_count
    return changed
