"""Matched from the whole database (Phase 3, pocket 1): the five code routes that find a real JEE question's nearest Yaad cards. Pure.
1 CHAPTER  every card of its chapter families, measured by the fingerprints
2 TEXT     words across the whole subject
3 ANSWER   the same answer and the same numbers (catches the very same question even when its chapter is written wrong)
4 CONCEPT  the concept, the decisive step and the key relations (F1, F7, F8) across the whole subject
5 ALIAS    the other chapter names the AI gave
Each route's best 8 always go on; together at most 40, best first. A card not read yet still comes by TEXT and ANSWER."""
from . import matched_grade as G
from . import yaad_cards as Y

TOP, KEEP = 8, 40
ROUTES = ('CHAPTER', 'TEXT', 'ANSWER', 'CONCEPT', 'ALIAS')


def _fp_words(fp, keys):
    return G.words(*((fp or {}).get(k) for k in keys))


def families(read):
    return {p.get('family') for p in (read or {}).get('paths') or [] if p.get('family')}


def real_view(r):
    """What the routes need of a real question (its read by the Matched AI, its key and numbers)."""
    read = r.get('read') or {}
    fp = read.get('fingerprint') or {}
    key = Y.norm((read.get('solution') or {}).get('answer') or r.get('key') or '')
    return {'words': set(read.get('words') or []), 'fp': set(_fp_words(fp, ('F1', 'F2', 'F4', 'F6', 'F7', 'F8', 'F9'))),
            'concept': set(_fp_words(fp, ('F1', 'F7', 'F8'))), 'families': families(read), 'alt': set(read.get('alt_families') or []),
            'answer': key, 'numbers': set(Y.numbers(read.get('stem'))), 'paths': read.get('paths') or []}


def card_view(c):
    read = c.get('read') or {}
    fp = read.get('fingerprint') or {}
    return {'words': set(c.get('words') or []) | set(read.get('words') or []), 'fp': set(_fp_words(fp, ('F1', 'F2', 'F4', 'F6', 'F7', 'F8', 'F9'))),
            'concept': set(_fp_words(fp, ('F1', 'F7', 'F8'))), 'families': families(read) | set(read.get('alt_families') or []),
            'answers': {Y.norm(a) for a in c.get('answer') or []}, 'numbers': set(c.get('numbers') or []), 'paths': read.get('paths') or []}


def _jac(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def scores(rv, cv):
    """{route: score} for one card (a route a card does not reach is left out)."""
    out = {}
    text = G.similarity(rv['words'], cv['words'])
    if text > 0:
        out['TEXT'] = text
    if rv['families'] & cv['families']:
        out['CHAPTER'] = max(G.similarity(rv['fp'], cv['fp']), text, 1e-6)
    if rv['answer'] and rv['answer'] in cv['answers'] and (_jac(rv['numbers'], cv['numbers']) >= .5 or not rv['numbers'] and not cv['numbers']):
        out['ANSWER'] = 0.5 + _jac(rv['numbers'], cv['numbers']) / 2
    if rv['concept'] and cv['concept']:
        c = G.similarity(rv['concept'], cv['concept'])
        if c > 0:
            out['CONCEPT'] = c
    if rv['alt'] & cv['families']:
        out['ALIAS'] = max(text, 1e-6)
    return out


def candidates(r, cards):
    """[(card id, [routes], best score)] best first, at most 40: every route's best 8 first, then the best of the rest."""
    rv = real_view(r)
    scored = {c['_id']: scores(rv, card_view(c)) for c in cards}
    picked = {}
    for route in ROUTES:
        best = sorted(((s[route], k) for k, s in scored.items() if route in s), key=lambda x: (-x[0], x[1]))[:TOP]
        for v, k in best:
            picked.setdefault(k, set()).add(route)
    rows = [(k, sorted(rs, key=ROUTES.index), round(max(scored[k].values()), 4)) for k, rs in picked.items()]
    rows.sort(key=lambda x: (-len(x[1]), -x[2], x[0]))
    return rows[:KEEP]


def tag_rung(real_paths, card_paths):
    """What the chapter tags share, code only: Same subtopic 'S', Same topic 'T', Same chapter 'F', or None."""
    best = None
    for a in real_paths or []:
        for b in card_paths or []:
            if not a.get('family') or Y.norm(a.get('family')) != Y.norm(b.get('family')):
                continue
            if a.get('subtopic_family') and Y.norm(a['subtopic_family']) == Y.norm(b.get('subtopic_family')):
                return 'S'
            if a.get('topic') and Y.norm(a['topic']) == Y.norm(b.get('topic')):
                best = 'T'
            elif best is None:
                best = 'F'
    return best
