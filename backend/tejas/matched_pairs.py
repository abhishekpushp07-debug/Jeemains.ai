"""Matched, count v2: every match is a named pair with a match % ("Mock 12 · Q34 ↔ 24 Jan 2027 · Shift 2 · Q51 · 82%").
A pair the AI checked: the server's score of its seven verdicts. A pair it did not check: what the tags share (same chapter 20–29, same
topic 30–39, same subtopic 40–50, placed inside the range by the idea words; never above 50). A pair the owner made by hand ("Khud jodo")
that the AI has not checked yet: its tags' %, at least 20. In one mock an AITS question keeps one pair (the owner's own pair first, then
the highest) and a real question is used once. The bar: the owner's (60 at first); a mock under the aim there goes down 10 at a time, never under 20. Reads only."""
import time
from datetime import date

from . import matched_engine as E
from . import matched_grade as G
from . import matched_rubric as R
from . import matched_store as S
from .db import now

RANGE = {'F': (20, 9), 'T': (30, 9), 'S': (40, 10)}
BARS, LOWEST, TTL = (60, 50, 40, 30, 20), 20, 10
TWO = 'BOOK_LABEL_B'   # the 242 AITS questions where Source A and Source B name different chapters
CARD = {'q': 1, 'mock': 1, 'brief.subject': 1, 'family': 1, 'paths': 1, 'words': 1, 'read.words': 1, 'link.state': 1}
DOC = {'card': 1, 'real': 1, 'mock': 1, 'status': 1, 'owner_grade': 1, 'model1.score': 1, 'model1.verdicts.concept': 1, 'hand': 1, 'revision': 1, 'agree': 1,
       'model2.score': 1}
_cache = {}


def forget():
    _cache.clear()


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


def pct_of(checked, tags, hand=False):
    """(%, 'ai' | 'tags' | 'owner') of one pair, or None. checked: (the score of the AI's verdicts, the AI called the idea DIFFERENT) or None;
    tags: its % by the tags, 0 when they share nothing. A pair whose idea the AI called different is never lifted by its tags."""
    if not checked:
        if hand:
            return max(tags, LOWEST), 'owner'
        return (tags, 'tags') if tags else None
    score = whole(checked[0])
    if tags > score and not checked[1]:
        return tags, 'tags'
    return (LOWEST, 'owner') if hand and score < LOWEST else (score, 'ai')   # the owner's own pair stays counted (an issue tells them)


def choose(cands):
    """cands: [(%, by, card, real, order[, owner's own pair])]. The owner's own pairs ("Khud jodo") first, then the highest %: a card
    keeps one pair, a real question is used once. Lowering a bar never changes a pair above it."""
    out, cards, reals = [], set(), set()
    for c in sorted(cands, key=lambda c: (not (len(c) > 5 and c[5]), -c[0], c[1] != 'ai', c[4])):
        if c[0] >= LOWEST and c[2] not in cards and c[3] not in reals:
            cards.add(c[2])
            reals.add(c[3])
            out.append(c)
    return out


def bars(top):
    """The owner's bar, then 10 at a time down to 20 (60: 60 50 40 30 20; 65: 65 55 45 35 25 20)."""
    out = [max(LOWEST, top)]
    while out[-1] - 10 >= LOWEST:
        out.append(out[-1] - 10)
    if out[-1] != LOWEST:
        out.append(LOWEST)
    return out


def shift_name(p):
    try:
        d = date.fromisoformat(p.get('date') or '')
    except ValueError:
        return p.get('title') or ''
    if not R.SHIFTS:   # NeetLive: one paper a year, no shift
        return f"{d.day} {d.strftime('%b')} {d.year} · {R.EXAM_KEY} paper"
    return f"{d.day} {d.strftime('%b')} {d.year} · Shift {p.get('shift')}"


async def base():
    """The papers that count (one per exam shift), their read questions, and the memory-based pairs the owner passed before NTA came."""
    papers = {p['_id']: p for p in await E.counted_papers()}
    ids, alias = list(papers), await S.aliases()
    reals, at = {}, {}
    async for r in S.col('reals').find({'paper': {'$in': ids}, 'read.paths': {'$exists': True}, 'stage': {'$ne': 'gone'}},
                                       {'paper': 1, 'number': 1, 'subject': 1, 'read.paths': 1, 'read.words': 1, 'set_id': 1, 'qid': 1}):
        paths = [(G.norm(p.get('family')), G.norm(p.get('topic')), G.norm(p.get('subtopic_family'))) for p in r['read']['paths']]
        reals[r['_id']] = (r, paths, set(r['read'].get('words') or []))
        for fam in {p[0] for p in paths if p[0]}:
            at.setdefault((r.get('subject'), fam), []).append(r['_id'])
    reg = {p['_id']: p async for p in S.col('papers').find({'_id': {'$nin': ids}, 'origin': 'memory'}, {'date': 1, 'shift': 1})}
    before = {}
    async for p in S.col('pairs').find({'paper': {'$in': list(reg)}, 'status': 'CONFIRMED'}, {'card': 1, 'paper': 1}):
        before.setdefault(p['card'], set()).add((reg[p['paper']].get('date'), reg[p['paper']].get('shift')))
    return {'papers': papers, 'alias': alias, 'reals': reals, 'at': at, 'before': before}


async def docs(b, mocks=None):
    """The owner's and the AI's word on pairs, per mock: checked {card: {real: (score, idea different)}}, shut, hand {card: {real}}, doc."""
    out = {}
    async for p in S.col('pairs').find({'paper': {'$in': list(b['papers'])}, **({'mock': {'$in': mocks}} if mocks else {})}, DOC):
        m = out.setdefault(p['mock'], {'checked': {}, 'shut': set(), 'hand': {}, 'own': set(), 'doc': {}})
        k = (p['card'], p['real'])
        m['doc'][k] = p
        if p.get('status') == 'REMOVED' or p.get('owner_grade') == 'E':
            m['shut'].add(k)   # the owner said no: this pair is not counted, by its tags either
            continue
        if p.get('hand'):
            m['own'].add(k)
        if p.get('model1'):
            m['checked'].setdefault(p['card'], {})[p['real']] = (p['model1']['score'], p['model1']['verdicts']['concept'] == 'DIFFERENT')
        elif p.get('hand'):
            m['hand'].setdefault(p['card'], set()).add(p['real'])
    return out


def cands_of(c, b, d):
    subject = (c.get('brief') or {}).get('subject') or (c.get('family') or {}).get('subject')
    paths, mine, hands = E.card_paths(c, subject, b['alias']), d['checked'].get(c['_id'], {}), d['hand'].get(c['_id'], set())
    words = set(c.get('words') or []) | set((c.get('read') or {}).get('words') or [])
    out = []
    for rid in {x for p in paths if p[0] for x in b['at'].get((subject, p[0]), ())} | set(mine) | hands:
        if rid not in b['reals'] or (c['_id'], rid) in d['shut']:
            continue
        r, rp, rw = b['reals'][rid]
        t = rung(paths, rp) if r.get('subject') == subject else None
        own = (c['_id'], rid) in d['own']
        got = pct_of(mine.get(rid), tag_pct(t, G.similarity(words, rw)) if t else 0, own)
        if got:
            p = b['papers'][r['paper']]
            out.append((*got, c['_id'], rid, (c['q'], p.get('date') or '', p.get('shift') or 0, r.get('number') or 0, rid), own))
    return out


def row(b, d, mock, pct, by, card, rid):
    r, q = b['reals'][rid][0], int(card[5:])
    p, doc = b['papers'][r['paper']], d['doc'].get((card, rid)) or {}
    return {'card': card, 'aits_id': R.aits_id(mock, q), 'mock': mock, 'q': q, 'real': rid, 'paper': p['_id'], 'shift': shift_name(p), 'origin': p.get('origin'),
            'number': r.get('number'), 'subject': r.get('subject') or '', 'pct': pct, 'by': by, 'status': doc.get('status') or 'SUGGESTED',
            'pair': doc.get('_id'), 'revision': doc.get('revision'), 'agree': doc.get('agree') or '', 'hand': bool(doc.get('hand')), 'seen': bool(doc.get('model1')),
            'before': p.get('origin') == 'nta' and (p.get('date'), p.get('shift')) in b['before'].get(card, ()),
            'name': f"Mock {mock:02d} · Q{q} ↔ {shift_name(p)} · Q{r.get('number')} · {pct}%"}


async def compute(mocks=None):
    """(base, {mock: {n, rows, cands}}): the chosen pairs of each mock, highest % first."""
    b = await base()
    ds = await docs(b, mocks)
    empty = {'checked': {}, 'shut': set(), 'hand': {}, 'own': set(), 'doc': {}}
    found, n = {}, {}
    async for c in S.col('cards').find({'mock': {'$in': mocks}} if mocks else {'mock': {'$gte': 1, '$lte': R.MOCKS}}, CARD):
        n[c['mock']] = n.get(c['mock'], 0) + 1
        if (c.get('link') or {}).get('state') == S.HELD:   # its address holds another question now: its old tags pair nothing
            continue
        found.setdefault(c['mock'], []).extend(cands_of(c, b, ds.get(c['mock'], empty)))
    out = {}
    for m in mocks or range(1, R.MOCKS + 1):
        d, cands = ds.get(m, empty), found.get(m, [])
        out[m] = {'n': n.get(m, 0), 'rows': [row(b, d, m, *c[:4]) for c in choose(cands)], 'cands': cands}
    return b, out


async def everything():
    """compute() of all 50 mocks, kept a few seconds (an owner's word clears it at once)."""
    hit = _cache.get('all')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    value = await compute()
    _cache['all'] = (time.monotonic() + TTL, value)
    return value


def view(mock, n, rows, st):
    """One mock: how many pairs stand at each bar, the bar it used (the owner's, lower only while under the aim), and its number."""
    steps = bars(st['bar'])
    at = [{'bar': x, 'pairs': sum(1 for r in rows if r['pct'] >= x)} for x in steps]
    used = next((a['bar'] for a in at if a['pairs'] >= st['aim']), steps[-1])
    kept = [r for r in rows if r['pct'] >= used]
    k = len(kept)
    return {'mock': mock, 'questions': n, 'at': at, 'bar': used, 'top': steps[0], 'lowered': used != steps[0], 'matched': k,
            'share': round(100 * k / n) if n else 0, 'avg': round(sum(r['pct'] for r in kept) / k) if k else None,
            'ai': sum(1 for r in kept if r['by'] == 'ai'), 'state': 'ok' if k >= st['aim'] else 'low' if k >= st['floor'] else 'short'}


async def of_mock(mock):
    """The named pairs of one mock against the papers that count (one per exam shift), highest % first."""
    b, out = await compute([mock])
    x = out[mock]
    return {**view(mock, x['n'], x['rows'], await S.settings()), 'pairs': x['rows'], 'papers': len(b['papers']), 'reals': len(b['reals'])}


async def count():
    """All 50 mocks ("47 / 75 (63%)", the average % of those pairs, the bar used) and every shift ("75 mein se 52 sawaal AITS mein mile")."""
    b, out = await everything()
    st = await S.settings()
    mocks, found = [], {}
    for m, x in out.items():
        v = view(m, x['n'], x['rows'], st)
        mocks.append(v)
        for r in x['rows']:
            if r['pct'] >= v['bar']:
                found.setdefault(r['paper'], set()).add(r['real'])
    read = {}
    for r, _, _ in b['reals'].values():
        read[r['paper']] = read.get(r['paper'], 0) + 1
    shifts = sorted(({'set_id': pid, 'shift': shift_name(p), 'date': p.get('date'), 'origin': p.get('origin'), 'title': p.get('title') or '',
                      'questions': p.get('questions') or 0, 'read': read.get(pid, 0), 'found': len(found.get(pid, ()))} for pid, p in b['papers'].items()),
                    key=lambda s: (s['date'] or '', s['shift']))
    return {'mocks': mocks, 'shifts': shifts, 'settings': {k: st[k] for k in ('bar', 'aim', 'floor')}, 'bars': bars(st['bar']),
            'two_chapters': await S.col('cards').count_documents({'family.rule': TWO}), 'papers': len(b['papers']), 'reals': len(b['reals']), 'at': now()}


async def wanted(limit=20):
    """The AI's next deep checks for mocks under the aim at the owner's bar: their pairs found by tags only, highest % first, each pair
    asked once. [(real, [cards])], at most 5 cards a real question."""
    b, out = await everything()
    st = await S.settings()
    top = bars(st['bar'])[0]
    asked = {r['_id']: set(r.get('asked') or []) | set(r.get('ask') or [])
             async for r in S.col('reals').find({'paper': {'$in': list(b['papers'])}, '$or': [{'asked.0': {'$exists': True}}, {'ask.0': {'$exists': True}}]}, {'asked': 1, 'ask': 1})}
    picks = []
    for x in out.values():
        need = st['aim'] - sum(1 for r in x['rows'] if r['pct'] >= top)
        if need > 0:
            picks += [r for r in x['rows'] if r['by'] == 'tags' and not r['seen'] and r['status'] == 'SUGGESTED' and r['card'] not in asked.get(r['real'], ())][:need]
    by = {}
    for r in sorted(picks, key=lambda r: -r['pct']):
        if len(by.setdefault(r['real'], [])) < 5 and r['card'] not in by[r['real']]:
            by[r['real']].append(r['card'])
    return list(by.items())[:limit]
