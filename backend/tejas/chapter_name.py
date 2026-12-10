"""One chapter, one name, without its number: "08 Redox Reactions" is "Redox Reactions" in the analysis, the result, Misfire and the
Misfire Mock (the app's rule: All India, shift and PYQ papers have no chapter-test number). "Previous-year paper" is never a chapter.
Labels only: a paper, an attempt, an answer or a score is never written."""
import re
import time

from .db import sets

NUMBER = re.compile(r'^\s*0*\d{1,3}\s*[.):-]?\s+(?=\S)')
NOT_A_CHAPTER = frozenset({'previous-year paper', 'previous year paper', 'uncategorised', 'uncategorized'})
TTL = 300
_sets = {}


def plain(name):
    return NUMBER.sub('', str(name or '').strip())


def is_chapter(name):
    return bool(name) and name.strip().casefold() not in NOT_A_CHAPTER


def matching(name):
    """A Mongo filter for a stored chapter name, with or without its number."""
    return {'$regex': r'^\s*(0*\d{1,3}\s*[.):-]?\s+)?' + re.escape(plain(name)) + r'\s*$'}


async def of_set(set_id):
    """The chapter a chapter-wise test is, without its number; '' for any other paper."""
    hit = _sets.get(set_id)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    s = await sets.find_one({'id': set_id}, {'_id': 0, 'title': 1, 'display_title': 1, 'chapter_title': 1, 'chapter_book_id': 1, 'test_kind': 1, 'series_id': 1}) or {}
    chapter = s.get('test_kind') == 'chapter' or (s.get('chapter_book_id') and s.get('test_kind') in (None, 'chapter') and not s.get('series_id'))
    name = plain(s.get('chapter_title') or s.get('display_title') or s.get('title')) if chapter else ''
    if len(_sets) > 2000:
        _sets.clear()
    _sets[set_id] = (time.monotonic() + TTL, name)
    return name


async def label(a, questions):
    """Every question's chapter under its one name; a chapter-wise test's own chapter where a question carries none."""
    own = await of_set(a['set_id']) if a.get('set_id') and not a.get('series_id') else ''
    for q in questions:
        topic = q.get('topic') or own
        if topic:
            q['topic'] = plain(topic)
    return questions


def own_chapters(questions):
    """{question id: its own chapter} for a chapter-wise test whose questions print more than one chapter under their address
    ('Organic Mix 1': each question 'CH 20 / Haloalkanes and Haloarenes'); {} for any other test, where every question is its test's chapter."""
    from .question_link import chapter_name
    found = {q['id']: plain(chapter_name(q.get('text') or '')) for q in questions if q.get('id')}
    return {k: v for k, v in found.items() if v} if len({v.casefold() for v in found.values() if v}) > 1 else {}


def default_class(s):
    """The app's Class 11 / 12 for a chapter-wise test; none for a test of several chapters (the owner may still choose one)."""
    return None if s.get('chapter_mix') else class_of(s.get('chapter_subject'), s.get('chapter_number'))


# Class 11 / 12 of a JEE Main chapter-wise test, by its chapter number: the app's list of 30 Nov 2026 (Chemistry 24 Miscellaneous: none).
CLASS = {'Physics': {**{n: 11 for n in range(1, 16)}, **{n: 12 for n in range(16, 31)}},
         'Chemistry': {**{n: 11 for n in (*range(1, 9), 15, 16, 17)}, **{n: 12 for n in (*range(9, 15), *range(18, 24))}},
         'Mathematics': {**{n: 11 for n in range(1, 18)}, **{n: 12 for n in range(18, 28)}}}


JEE_CLASS = CLASS


def _home_class():
    from .syllabus import class_map
    return class_map() or JEE_CLASS   # NEET UG: by the pack's chapter order (NCERT); JeeLive: the JEE Main list above


CLASS = _home_class()


def class_of(subject, number):
    return CLASS.get(subject or '', {}).get(number) if isinstance(number, int) else None
