"""Matched › Yaad (Phase 2, pocket 1): one card per question of the whole JEE Main database. Pure: no database, no AI.
A question's identity (its Yaad id) is its subject, kind, words, options, answer and pictures: the same question in several sections is one
card with every place it sits ("locations"). Sections have fixed names; a location keeps when students could first see it there."""
import hashlib
import json
import re

from . import matched_grade as G
from .exam_profile import SUBJECTS, profile   # noqa: F401  SUBJECTS: the home exam's, in order (a live view of the profile)

SERIES = profile()['series_section']   # the home series' section (JeeLive: AITS; NeetLive: Series)
SECTIONS = (SERIES, 'PYQ', 'High Chance', 'Chapter-wise', 'Bloodline', 'Wing Fire', 'Mocks')
READ_ORDER = ('PYQ', 'High Chance', 'Chapter-wise', 'Bloodline', 'Wing Fire', 'Mocks', SERIES)   # the owner's order for old questions
_SPACE = re.compile(r'\s+')
_NUM = re.compile(r'(?<![A-Za-z])\d+(?:\.\d+)?')


def norm(t):
    return _SPACE.sub(' ', str(t or '')).strip().lower()


def answers(q):
    keys = q.get('accepted_answers') if q.get('disposition') == 'multiple_accepted' else [q.get('answer')]
    return [str(v).strip() for v in keys or [] if str(v if v is not None else '').strip()]


def options(q):
    o = q.get('options')
    if isinstance(o, dict):
        return [str(o.get(k) or '') for k in 'ABCD']
    return [str(x or '') for x in (o or [])[:4]] if isinstance(o, list) else []


def picture_marks(q):
    """What identifies a question's printed pictures: the stored file and the region of each."""
    return [[r.get('file_id'), r.get('page'), *[round(float(r.get(k) or 0), 1) for k in ('x', 'y', 'w', 'h')]] for r in q.get('q_refs') or [] if r.get('file_id')]


def yaad_id(q, subject):
    raw = json.dumps([subject, q.get('type') or '', norm(q.get('text')), [norm(x) for x in options(q)], [norm(x) for x in answers(q)], picture_marks(q)],
                     ensure_ascii=False, sort_keys=True)
    return 'Y' + hashlib.sha256(raw.encode()).hexdigest()[:20]


def numbers(text):
    return sorted(set(_NUM.findall(str(text or ''))))[:60]


def label(section, title, number, extra=''):
    """The source line a student reads ("AITS Mock 12 · Q 5", "High Chance Physics PHY-045")."""
    if section == 'High Chance':
        return f'High Chance {title} {extra}'.strip() if extra else f'High Chance {title} · Q {number}'
    t = str(title or '').strip()[:90]
    return f'{t} · Q {number}' if number else t


def location(section, set_id, title, number, qid, visible_from, extra=''):
    return {'section': section, 'set_id': set_id, 'title': str(title or '')[:120], 'number': number, 'question_id': qid,
            'visible_from': float(visible_from or 0), 'label': label(section, title, number, extra)}


def card_of(q, subject, loc):
    """A new card's content (words and numbers for the code's search; the read comes later)."""
    text = str(q.get('text') or '')
    return {'subject': subject, 'type': q.get('type') or '', 'text': text[:6000], 'options': [x[:1500] for x in options(q)], 'answer': answers(q),
            'chapter': str(q.get('topic') or q.get('chapter') or '')[:120], 'pictures': bool(picture_marks(q)),
            'words': sorted(G.words(text, *options(q)))[:400], 'numbers': numbers(text), 'home': {'set_id': loc['set_id'], 'question_id': loc['question_id'],
                                                                                                'section': loc['section']}}


def order_of(sections):
    return min((READ_ORDER.index(s) for s in sections if s in READ_ORDER), default=len(READ_ORDER))


def merge(cards):
    """{yaad id: (content, [locations])} -> the card fields that follow from all its places: sections, first seen, read order."""
    out = {}
    for yid, (content, locs) in cards.items():
        locs = sorted(locs, key=lambda x: (x['visible_from'] or 9e18, x['label']))
        secs = sorted({x['section'] for x in locs}, key=SECTIONS.index)
        out[yid] = {**content, 'locations': locs, 'sections': secs, 'visible_from': min((x['visible_from'] for x in locs if x['visible_from']), default=0),
                    'order': order_of(secs)}
    return out
