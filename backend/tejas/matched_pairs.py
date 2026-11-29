"""Matched, count v2 (Phase 2, pocket 1): every match is a named pair with a match % ("Mock 12 · Q34 ↔ 24 Jan 2027 · Shift 2 · Q51 · 82%").
A pair the AI checked: the server's score of its seven verdicts. A pair it did not check: what the tags share (same chapter 20–29, same
topic 30–39, same subtopic 40–50, placed inside the range by the idea words; never above 50). In one mock an AITS question keeps one
pair, its highest, and a real question is used once. Reads only; the old count (matched_engine.ladder) is not changed."""
from datetime import date

from . import matched_engine as E
from . import matched_grade as G
from . import matched_store as S

RANGE = {'F': (20, 9), 'T': (30, 9), 'S': (40, 10)}
BARS, LOWEST = (60, 50, 40, 30, 20), 20


def whole(x):
    return int(x + 0.5)


def rung(card_paths, real_paths):
    """'S' same subtopic, 'T' same topic, 'F' same chapter, or None: the most the tags of an AITS question and a real question share."""
    best = None
    for fam, top, sub in card_paths:
        for rf, rt, rs in real_paths:
            if fam and fam == rf:
                best = G.better(best, 'S' if top and sub and (top, sub) == (rt, rs) else 'T' if top and top == rt else 'F')
    return best


def tag_pct(r, likeness):
    low, span = RANGE[r]
    return low + whole(span * min(1.0, max(0.0, likeness)))


def pct_of(checked, tags):
    """(%, 'ai' | 'tags') of one pair, or None. checked: (the score of the AI's verdicts, the AI called the idea DIFFERENT) or None;
    tags: its % by the tags, 0 when they share nothing. A pair whose idea the AI called different is never lifted by its tags."""
    if not checked:
        return (tags, 'tags') if tags else None
    score = whole(checked[0])
    return (tags, 'tags') if tags > score and not checked[1] else (score, 'ai')


def choose(cands):
    """cands: [(%, by, card, real, order)]. The highest % first: a card keeps one pair, a real question is used once. Lowering a bar
    never changes a pair above it."""
    out, cards, reals = [], set(), set()
    for c in sorted(cands, key=lambda c: (-c[0], c[1] != 'ai', c[4])):
        if c[0] >= LOWEST and c[2] not in cards and c[3] not in reals:
            cards.add(c[2])
            reals.add(c[3])
            out.append(c)
    return out


def shift_name(p):
    try:
        d = date.fromisoformat(p.get('date') or '')
    except ValueError:
        return p.get('title') or ''
    return f"{d.day} {d.strftime('%b')} {d.year} · Shift {p.get('shift')}"


async def of_mock(mock):
    """The named pairs of one mock against the papers that count (one per exam shift), highest % first."""
    papers = {p['_id']: p for p in await E.counted_papers()}
    ids, alias = list(papers), await S.aliases()
    reals, at = {}, {}
    async for r in S.col('reals').find({'paper': {'$in': ids}, 'read.paths': {'$exists': True}, 'stage': {'$ne': 'gone'}},
                                       {'paper': 1, 'number': 1, 'subject': 1, 'read.paths': 1, 'read.words': 1}):
        paths = [(G.norm(p.get('family')), G.norm(p.get('topic')), G.norm(p.get('subtopic_family'))) for p in r['read']['paths']]
        reals[r['_id']] = (r, paths, set(r['read'].get('words') or []))
        for fam in {p[0] for p in paths if p[0]}:
            at.setdefault((r.get('subject'), fam), []).append(r['_id'])
    checked, shut = {}, set()
    async for p in S.col('pairs').find({'paper': {'$in': ids}, 'mock': mock}, {'card': 1, 'real': 1, 'status': 1, 'owner_grade': 1, 'model1.score': 1,
                                                                             'model1.verdicts.concept': 1}):
        if p.get('status') == 'REMOVED' or p.get('owner_grade') == 'E':
            shut.add((p['card'], p['real']))   # the owner said no: this pair is not counted, by its tags either
        elif p.get('model1'):
            checked.setdefault(p['card'], {})[p['real']] = (p['model1']['score'], p['model1']['verdicts']['concept'] == 'DIFFERENT')
    cands, n = [], 0
    async for c in S.col('cards').find({'mock': mock}, {'q': 1, 'brief.subject': 1, 'family': 1, 'paths': 1, 'words': 1, 'read.words': 1}):
        n += 1
        subject = (c.get('brief') or {}).get('subject') or (c.get('family') or {}).get('subject')
        paths, mine = E.card_paths(c, subject, alias), checked.get(c['_id'], {})
        words = set(c.get('words') or []) | set((c.get('read') or {}).get('words') or [])
        for rid in {x for p in paths if p[0] for x in at.get((subject, p[0]), ())} | set(mine):
            if rid not in reals or (c['_id'], rid) in shut:
                continue
            r, rp, rw = reals[rid]
            t = rung(paths, rp) if r.get('subject') == subject else None
            got = pct_of(mine.get(rid), tag_pct(t, G.similarity(words, rw)) if t else 0)
            if got:
                p = papers[r['paper']]
                cands.append((*got, c['_id'], rid, (c['q'], p.get('date') or '', p.get('shift') or 0, r.get('number') or 0, rid)))
    rows = []
    for pct, by, card, rid, _ in choose(cands):
        r, p, q = reals[rid][0], papers[reals[rid][0]['paper']], int(card[5:7])
        rows.append({'card': card, 'q': q, 'real': rid, 'paper': p['_id'], 'shift': shift_name(p), 'origin': p.get('origin'), 'number': r.get('number'), 'pct': pct, 'by': by,
                     'name': f"Mock {mock:02d} · Q{q} ↔ {shift_name(p)} · Q{r.get('number')} · {pct}%"})
    return {'mock': mock, 'questions': n, 'pairs': rows, 'at': [{'bar': b, 'pairs': sum(1 for x in rows if x['pct'] >= b)} for b in BARS],
            'papers': len(papers), 'reals': len(reals)}
