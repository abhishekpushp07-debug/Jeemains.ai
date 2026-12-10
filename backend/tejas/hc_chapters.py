"""High Chance 900, Phase 2: each subject's chapters, clean. One rule matches names (case and extra spaces never make a new chapter); an
empty or made-up chapter ("Physics", "General") is "Chapter nahi diya"; a chapter-wise PDF's own chapter name counts for its questions that
have none (read here, never written back); a chapter the owner gave (tags sheet) always wins. Built once per list revision. The near-name
warning (punctuation, "&" / "and", word order, a letter or two apart in a long name, Matrices / Matrix, a short form like SHM / Simple Harmonic
Motion; never p / s block, 1D / 2D, I / II) is for the owner only: it never changes a name."""
import re
import time
import unicodedata
from collections import Counter

from fastapi import APIRouter, Depends, Query

from . import high_chance as HC
from . import syllabus as SY
from .auth import owner
from .db import db

router = APIRouter(prefix='/api/admin/high-chance', tags=['High chance chapters'])
NONE = 'Chapter nahi diya'
FAKE = {'physics', 'chemistry', 'mathematics', 'maths', 'math', 'phy', 'chem', 'general', 'question', 'questions', 'chapter nahi diya',
        'na', 'n/a', '-', 'none'}
SMALL = {'and', 'the', 'of', 'a', 'an'}
JOINED = {'electromagnetic': 'electro magnetic', 'em': 'electro magnetic'}   # one written word, two letters of a short form: EMI, EM Waves
NOT = ('in', 'ir', 'im', 'il', 'un', 'non', 'dis')   # Definite / Indefinite, Organic / Inorganic, Reversible / Irreversible: two chapters
CONTRACTS = {'hc_chapters.owner_chapters': ('owner_only_high_chance_list_and_settings', 'normal', 'read')}
MODELS = {}
_tables = {}


def tidy(name):
    return ' '.join(str(name or '').split())[:120]


def key_of(name):
    """The one matching rule: case and extra spaces never make a new chapter. None means "Chapter nahi diya"."""
    k = tidy(name).lower()
    return None if not k or k in FAKE else k


def raw(k):
    s = unicodedata.normalize('NFKD', k).encode('ascii', 'ignore').decode().replace('&', ' and ')
    return [x for w in re.split(r'[^a-z0-9]+', s) if w for x in JOINED.get(w, w).split()]


def one(w):
    """One form for a word and its plural: matrices / matrix, vertices / vertex, indices / index; else a plain plural s comes off."""
    if len(w) > 5 and w.endswith('ices'):
        return w[:-4] + 'ix'
    if len(w) > 4 and w.endswith('ex'):
        return w[:-2] + 'ix'
    return w[:-1] if len(w) > 3 and w.endswith('s') else w


def words(k):
    return [one(w) for w in raw(k) if w not in SMALL]


def short_form(a, b):
    """SHM / Simple Harmonic Motion, AOD / Application of Derivatives, P & C / Permutations and Combinations: one side is a short form
    (one word of 2-6 letters, or single letters) and its letters are the first letters of the other side's words."""
    ta, tb = raw(a), raw(b)
    for x, y in ((ta, tb), (tb, ta)):
        big, full = [w for w in x if w not in SMALL], [w for w in y if w not in SMALL]
        if not big or not all(w.isalpha() for w in big) or len(full) < 2 or not any(len(w) > 2 for w in full):
            continue
        if len(big) == 1 and 2 <= len(big[0]) <= 6:
            s = big[0]
        elif len(big) >= 2 and all(len(w) == 1 for w in big):
            s = ''.join(big)
        else:
            continue
        if s in (''.join(w[0] for w in y), ''.join(w[0] for w in full)):
            return True
    return False


def loose(k):
    return ''.join(words(k))


def tiny(w):
    """A word whose one letter is the meaning: p / s block, 1D / 2D, I / II, class 11 / 12."""
    return len(w) <= 2 or w.isdigit() or set(w) <= set('ivx')


def apart(a, b, most):
    """Letters to change to turn a into b, or most + 1 as soon as it is past most."""
    if abs(len(a) - len(b)) > most:
        return most + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > most:
            return most + 1
        prev = cur
    return prev[-1]


def near(a, b):
    """Two different chapter keys that look like one chapter written two ways."""
    wa, wb = words(a), words(b)
    la, lb = ''.join(wa), ''.join(wb)
    if la == lb or sorted(wa) == sorted(wb):
        return bool(la)
    if short_form(a, b):
        return True
    ca, cb = Counter(wa), Counter(wb)
    da, db = list((ca - cb).elements()), list((cb - ca).elements())
    if len(da) == len(db) == 1:
        x, y = da[0], db[0]
        if any(x == p + y or y == p + x for p in NOT) or apart(x, y, 2) * 10 > 3 * max(len(x), len(y)):
            return False   # a word that says "not", or a third of a word changed (Alkyl / Aryl): another chapter
    if any(tiny(w) for w in (ca - cb) + (cb - ca)):
        return False
    short = min(len(la), len(lb))
    most = 2 if short >= 10 else 1 if short >= 8 else 0
    return bool(most) and apart(la, lb, most) <= most


def similar(names):
    """[[name, name]] pairs to check, from {key: shown name}; at most 50."""
    keys, out = sorted(names), []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if near(a, b):
                out.append([names[a], names[b]])
                if len(out) == 50:
                    return out
    return out


async def titles_of(import_ids):
    """{machine test id: its chapter-wise PDF's chapter name} for the tests that have one."""
    return {s['id']: s['chapter_title'] async for s in db.tejas_sets.find({'id': {'$in': list(import_ids)}, 'chapter_title': {'$nin': [None, '']}},
                                                                         {'_id': 0, 'id': 1, 'chapter_title': 1})}


async def table(subject):
    """The subject's listed questions as (id, chapter key or None, type), each chapter's shown name and MCQ / numerical counts."""
    rev = (await HC.state())['revision']
    hit = _tables.get(subject)
    if hit and hit[0] == rev and hit[1] > time.monotonic():
        return hit[2]
    shown = (await HC.subject_view(subject))['by_id']
    rows = [r async for r in HC.items.find({'subject': subject, 'removed': {'$ne': True}}, {'_id': 0, 'id': 1, 'chapter': 1, 'import_id': 1})
            .sort([('position', 1), ('id', 1)]).limit(HC.MAX_LIST) if r['id'] in shown]
    titles = await titles_of({r.get('import_id') for r in rows})
    out, names, counts, none, from_pdf = [], {}, {}, {'mcq': 0, 'numerical': 0, 'total': 0}, 0
    for r in rows:
        k, name = key_of(r.get('chapter')), tidy(r.get('chapter'))
        if not k and key_of(titles.get(r.get('import_id'))):
            k, name = key_of(titles[r['import_id']]), tidy(titles[r['import_id']])
            from_pdf += 1
        hit = SY.resolve(name, subject) if k else None
        if hit:   # NEET: an alias spelling counts under the pack's chapter (subject + name)
            k, name = key_of(hit['name']), hit['name']
        kind = 'numerical' if shown[r['id']]['type'] == 'integer' else 'mcq'
        out.append((r['id'], k, kind))
        if not k:
            none[kind] += 1
            none['total'] += 1
            continue
        c = counts.setdefault(k, {'mcq': 0, 'numerical': 0, 'total': 0, 'spellings': Counter()})
        c[kind] += 1
        c['total'] += 1
        c['spellings'][name] += 1
    for k, c in counts.items():
        names[k] = c['spellings'].most_common(1)[0][0]   # the most used spelling; the first seen on a tie
    order = {key_of(c['name']): c['number'] for c in SY.chapters() if c['subject'] == subject}
    counts = dict(sorted(counts.items(), key=lambda kv: (order.get(kv[0], 999), kv[0])))
    view = {'revision': rev, 'items': out, 'none': none, 'from_pdf': from_pdf, 'total': len(out),
            'syllabus': [c for c in SY.listing() if c['subject'] == subject],
            'unknown': [names[k] for k in counts if SY.chapters() and k not in order],
            'chapters': [{'key': k, 'name': names[k], 'mcq': c['mcq'], 'numerical': c['numerical'], 'total': c['total'],
                          'spellings': [s for s, _ in c['spellings'].most_common()] if len(c['spellings']) > 1 else []} for k, c in counts.items()],
            'similar': similar(names)}
    _tables[subject] = (rev, time.monotonic() + 60, view)
    return view


@router.get('/{exam}/chapters')
async def owner_chapters(exam: str, subject: str = Query(..., max_length=40), u=Depends(owner)):
    """The owner's chapters card: every chapter with its MCQ and numerical count, "Chapter nahi diya", and names that look alike."""
    HC._exam(exam)
    HC._subject(subject)
    t = await table(subject)
    return {'subject': subject, 'short': HC.SHORT[subject], 'none_name': NONE, **{k: v for k, v in t.items() if k != 'items'}}
