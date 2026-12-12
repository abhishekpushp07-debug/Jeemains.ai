"""Matched, the owner's review table (charan 10): every pair of the count with its %, filters, "Pass" / "Hatao", "X% se upar sab pass",
"Khud jodo" (the owner names the AITS question; the AI checks it once), one pair side by side with the seven fields, the rehearsal against
the pack's hand grades (21 Jan 2026 Shift 1) and the Excel report. Writes only tejas_matched_pairs and tejas_matched_reals (audited)."""
import io

from pymongo.errors import BulkWriteError, DuplicateKeyError

from .exam_profile import id_cells, id_cols, nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_ai as A
from . import matched_engine as E
from . import matched_grade as G
from . import matched_pairs as MP
from . import matched_rubric as R
from . import matched_store as S
from .book_store import identity
from .db import audit, now

PAGE = 50
FIELDS = (('concept', 'Idea (concept)'), ('given', 'Di hui situation'), ('asked', 'Kya maanga hai'), ('method', 'Hal ka tareeka'),
          ('decisive_step', 'Nirnayak kadam'), ('relations', 'Formula / niyam'), ('structure', 'Sawaal ki banavat'))
SAY = {'SAME': 'Wahi', 'CLOSE': 'Kareeb', 'SWAPPED': 'Diya aur maanga ulta', 'DIFFERENT': 'Alag'}
STATUS = {'open': 'SUGGESTED', 'passed': 'CONFIRMED'}
REHEARSAL = ('2026-01-21', 1)
STALE = 'Jodi abhi kisi aur ne badli. Dobara kholiye.'


def matches(r, f):
    return ((not f.get('mock') or r['mock'] == f['mock']) and (not f.get('paper') or r['paper'] == f['paper'])
            and (not f.get('subject') or r['subject'] == f['subject']) and f.get('lo', 0) <= r['pct'] <= f.get('hi', 100)
            and (not f.get('status') or r['status'] == STATUS.get(f['status'])))


async def removed(b, f):
    out = []
    async for p in S.col('pairs').find({'paper': {'$in': list(b['papers'])}, '$or': [{'status': 'REMOVED'}, {'owner_grade': 'E'}]}, MP.DOC):
        if p['real'] not in b['reals']:
            continue
        x = MP.row(b, {'doc': {(p['card'], p['real']): p}}, p['mock'], MP.whole((p.get('model1') or {}).get('score') or 0), 'ai' if p.get('model1') else 'tags',
                   p['card'], p['real'])
        if matches({**x, 'pct': 0}, {**f, 'status': '', 'lo': 0, 'hi': 100}):
            out.append({**x, 'status': 'REMOVED'})
    return sorted(out, key=lambda r: (r['mock'], r['q']))


async def table(f, page=1):
    """Pairs of the count (highest % first), the removed ones, or the real questions that have no pair in any mock."""
    b, out = await MP.everything()
    if f.get('unpaired'):
        used = {r['real'] for x in out.values() for r in x['rows']}
        items = [{'real': rid, 'paper': r['paper'], 'shift': MP.shift_name(b['papers'][r['paper']]), 'number': r.get('number'), 'subject': r.get('subject') or ''}
                 for rid, (r, _, _) in sorted(b['reals'].items(), key=lambda x: (b['papers'][x[1][0]['paper']].get('date') or '', x[1][0].get('number') or 0))
                 if rid not in used and (not f.get('paper') or r['paper'] == f['paper']) and (not f.get('subject') or r.get('subject') == f['subject'])]
    elif f.get('status') == 'removed':
        items = await removed(b, f)
    else:
        items = sorted((r for x in out.values() for r in x['rows'] if matches(r, f)), key=lambda r: (-r['pct'], r['mock'], r['q']))
    papers = [{'set_id': pid, 'shift': MP.shift_name(p), 'origin': p.get('origin')}
              for pid, p in sorted(b['papers'].items(), key=lambda x: (x[1].get('date') or '', x[1].get('shift') or 0))]
    return {'items': items[(page - 1) * PAGE:page * PAGE], 'total': len(items), 'page': page, 'page_size': PAGE, 'papers': papers}


def fresh():
    MP.forget()
    E._cache['at'] = 0


async def _known(card, real):
    c = await S.col('cards').find_one({'_id': card}, {'_id': 1})
    r = await S.col('reals').find_one({'_id': real}, {'paper': 1})
    if not c or not r:
        raise LookupError('Jodi ka sawaal nahi mila. Page dobara kholiye.')
    return r


async def _new(card, real, status, actor):
    r = await _known(card, real)
    t = now()
    doc = {'_id': identity('matched-pair', real, card), 'real': real, 'paper': r['paper'], 'card': card, 'mock': int(card[1:3]), 'q': int(card[5:]), 'route': 'TAGS',
           'pool_rank': 0, 'why': '', 'status': status, 'owner_grade': None, 'note': '', 'created_at': t, 'revision': 1, 'passed_by': actor, 'passed_at': t}
    try:
        await S.col('pairs').insert_one(doc)
    except DuplicateKeyError:
        raise S.StateError(STALE) from None
    await S.history(card, 'pair', {'pair': doc['_id'], 'status': status}, actor)
    return {**{k: v for k, v in doc.items() if k != '_id'}, 'id': doc['_id']}


async def decide(card, real, status, expected, actor):
    """"Pass" / "Hatao" / back to open, for a pair the AI checked or one found by tags only (then its record is made now)."""
    pid = identity('matched-pair', real, card)
    await S.not_held(card)
    doc = await S.col('pairs').find_one({'_id': pid}, {'owner_grade': 1})
    if doc:
        grade = None if status == 'CONFIRMED' and doc.get('owner_grade') == 'E' else doc.get('owner_grade')
        out = await E.change_pair(pid, status, grade, '', -1 if expected is None else expected, actor)
        out.pop('_id', None)
    elif expected is not None:
        await _known(card, real)
        raise S.StateError(STALE)
    else:
        out = await _new(card, real, status, actor)
    fresh()
    await audit(actor, 'matched.pair_' + status.lower(), pid, f'{card} ↔ {real}')
    return out


async def pass_above(lo, hi, f, actor):
    """"X% se upar sab pass": every open pair of the count from X% up to the filter's top (inside the filter) is passed. Removed pairs stay removed."""
    _, out = await MP.everything()
    rows = [r for x in out.values() for r in x['rows'] if r['status'] == 'SUGGESTED' and matches(r, {**f, 'lo': lo, 'hi': hi, 'status': ''})][:5000]
    t, n = now(), 0
    have = [r['pair'] for r in rows if r['pair']]
    if have:
        n += (await S.col('pairs').update_many({'_id': {'$in': have}, 'status': 'SUGGESTED'}, {'$set': {'status': 'CONFIRMED', 'passed_by': actor, 'passed_at': t},
                                                                                              '$inc': {'revision': 1}})).modified_count
    new = [{'_id': identity('matched-pair', r['real'], r['card']), 'real': r['real'], 'paper': r['paper'], 'card': r['card'], 'mock': r['mock'], 'q': r['q'], 'route': 'TAGS',
            'pool_rank': 0, 'why': '', 'status': 'CONFIRMED', 'owner_grade': None, 'note': '', 'created_at': t, 'revision': 1, 'passed_by': actor, 'passed_at': t}
           for r in rows if not r['pair']]
    if new:
        try:
            n += len((await S.col('pairs').insert_many(new, ordered=False)).inserted_ids)
        except BulkWriteError as e:
            n += e.details.get('nInserted', 0)
    fresh()
    await audit(actor, 'matched.pass_above', str(lo), f'{n} jodiyan pass, {lo}% ya upar; filter {f}'[:300])
    return {'passed': n, 'message': f'{n} jodiyan pass hui ({lo}% ya upar).' if n else f'{lo}% ya upar koi khuli jodi nahi thi.'}


async def hand(real, aits_id, actor):
    """"Khud jodo": the owner names the AITS question of a real question. The pair is passed at once and the AI checks it once."""
    at = R.parse_id(str(aits_id).strip().upper())
    if not at or not R.in_scope(*at):
        raise ValueError('AITS ID aise likhiye: AITS-M07-Q23.')
    card = R.card_key(*at)
    c = await S.col('cards').find_one({'_id': card}, {'brief.subject': 1, 'family.subject': 1})
    r = await S.col('reals').find_one({'_id': real}, {'paper': 1, 'subject': 1, 'number': 1})
    if not c:
        raise LookupError(nl('Yeh AITS sawaal Matched mein nahi mila.'))
    if not r:
        raise LookupError('Real sawaal nahi mila. Page dobara kholiye.')
    await S.not_held(card)
    subject = (c.get('brief') or {}).get('subject') or (c.get('family') or {}).get('subject')
    if subject != r.get('subject'):
        raise ValueError(nl(f'Subject alag hai: AITS {subject or "?"}, real {r.get("subject") or "?"}. Isi subject ka AITS sawaal chuniye.'))
    pid, t = identity('matched-pair', real, card), now()
    await S.col('pairs').update_one({'_id': pid}, {'$set': {'hand': True, 'status': 'CONFIRMED', 'owner_grade': None, 'passed_by': actor, 'passed_at': t},
                                                   '$setOnInsert': {'real': real, 'paper': r['paper'], 'card': card, 'mock': at[0], 'q': at[1], 'route': 'OWNER', 'pool_rank': 0,
                                                                    'why': 'Owner ne joda', 'note': '', 'created_at': t}, '$inc': {'revision': 1}}, upsert=True)
    await S.col('reals').update_one({'_id': real}, {'$addToSet': {'ask': card}})
    await S.col('reals').update_one({'_id': real}, {'$pull': {'asked': card}})
    await S.history(card, 'pair', {'pair': pid, 'status': 'CONFIRMED', 'hand': True}, actor)
    await audit(actor, 'matched.pair_hand', pid, f'{R.aits_id(*at)} ↔ {real}')
    fresh()
    A.kick()
    return {'pair': pid, 'message': f'Jodi bani: {R.aits_id(*at)} ↔ Q{r.get("number")}. AI ise ek baar gehrai se jaanchega (roz ki seema ke andar).'}


def fields(m):
    if not m:
        return []
    return [{'key': k, 'name': n, 'weight': G.WEIGHTS[k], 'v': m['verdicts'][k], 'say': SAY.get(m['verdicts'][k], m['verdicts'][k]),
             'why': (m.get('reasons') or {}).get(k, ''), 'points': round(G.WEIGHTS[k] * G.CREDIT[m['verdicts'][k]], 1)} for k, n in FIELDS]


async def _q(set_id, qid):
    q = await A._question(set_id, qid) if set_id and qid else None
    if not q:
        return None
    refs = q.get('q_refs') or []
    return {'base': f'/studio/sets/{set_id}/questions/{qid}', 'options': q.get('options') if isinstance(q.get('options'), dict) else None,
            'question': {'id': q.get('id'), 'render_mode': q.get('render_mode') or ('source' if refs else 'written'), 'text': q.get('text') or '',
                         'asset_count': len(refs), 'asset_labels': q.get('asset_labels'), 'accessible_text': q.get('accessible_text')}}


async def pair_detail(card, real):
    """One pair side by side: both questions (with their pictures), the seven fields with the AI's reason, the differences and the %."""
    c = await S.col('cards').find_one({'_id': card}, {'link': 1, 'sources': 1, 'brief': 1, 'aits_id': 1})
    r = await S.col('reals').find_one({'_id': real}, {'set_id': 1, 'qid': 1, 'number': 1, 'subject': 1, 'paper': 1, 'read.stem': 1, 'read.options': 1, 'read.solution': 1})
    if not c or not r:
        raise LookupError('Jodi ka sawaal nahi mila.')
    mock = int(card[1:3])
    _, out = await MP.compute([mock])
    x = out[mock]
    cand = max((k for k in x['cands'] if k[2] == card and k[3] == real), default=None, key=lambda k: k[0])
    p = await S.col('pairs').find_one({'_id': identity('matched-pair', real, card)}, {'model1': 1, 'model2': 1, 'status': 1, 'revision': 1, 'hand': 1, 'agree': 1}) or {}
    paper = await S.col('papers').find_one({'_id': r['paper']}, {'date': 1, 'shift': 1, 'origin': 1, 'title': 1}) or {}
    m1, link = p.get('model1') or {}, c.get('link') or {}
    a = (await S._values([S._src(c, 'A')])).get(S._src(c, 'A')) or {}
    read = r.get('read') or {}
    return {'card': card, 'aits_id': c.get('aits_id') or R.aits_id(mock, int(card[5:])), 'real': real, 'number': r.get('number'), 'subject': r.get('subject'),
            'shift': MP.shift_name(paper), 'origin': paper.get('origin'), 'pct': cand[0] if cand else None, 'by': cand[1] if cand else None,
            'counted': any(w['card'] == card and w['real'] == real for w in x['rows']), 'status': p.get('status') or 'SUGGESTED', 'revision': p.get('revision'),
            'hand': bool(p.get('hand')), 'agree': p.get('agree') or '', 'score': m1.get('score'), 'transfer': m1.get('transfer'), 'same_data': m1.get('same_data'),
            'differences': m1.get('differences') or [], 'fields': fields(m1), 'second': {'model': (p.get('model2') or {}).get('model'), 'score': (p.get('model2') or {}).get('score'),
                                                                                       'fields': fields(p.get('model2'))} if p.get('model2') else None,
            'real_q': await _q(r.get('set_id'), r.get('qid')) or {'text': read.get('stem') or '', 'options': read.get('options')},
            'aits_q': (await _q(link.get('set_id'), link.get('qid')) if link.get('state') == 'attached' else None)
            or {'text': a.get('stem') or '', 'options': {x: a.get(f'option_{x.lower()}') for x in 'ABCD'}, 'solution': a.get('solution_text') or ''}}


async def rehearsal():
    """21 Jan 2026 Shift 1: the engine's pairs beside the pack's 75 hand grades (one reviewer; a reference to argue with, not the truth)."""
    ref = await S.col('reference').find_one({'_id': 'current'}, {'rehearsal': 1}) or {}
    hand = ref.get('rehearsal') or []
    if not hand:
        return {'state': 'no_file', 'say': 'Engine Pack mein rehearsal ki file (rehearsal_21jan2026_shift1_reference.csv) nahi aayi. Pack dobara upload karke "Lagao" kijiye.'}
    paper = await S.col('papers').find_one({'date': REHEARSAL[0], 'shift': REHEARSAL[1], 'on': True})
    if not paper:
        return {'state': 'no_paper', 'rows': len(hand), 'say': 'Rehearsal band hai: 2025 aur 2026 ke PYQ hamara database hain, real paper nahi (owner, 5 Dec). 2027 ka asli paper aate hi "50 Mocks" aur "Poora database" mein ginti dikhegi.'}
    b, out = await MP.everything()
    if paper['_id'] not in b['papers']:
        return {'state': 'no_paper', 'rows': len(hand), 'say': nl('Is shift ka doosra paper ginti mein hai. Rehearsal wala paper count mein laiye.')}
    reals = {r.get('number'): rid for rid, (r, _, _) in b['reals'].items() if r['paper'] == paper['_id']}
    best, pct, kept = {}, {}, set()
    for x in out.values():
        for w in x['rows']:
            kept.add((w['card'], w['real']))
            if w['paper'] == paper['_id'] and w['pct'] > best.get(w['real'], (0,))[0]:
                best[w['real']] = (w['pct'], w['card'], w['by'])
        for k in x['cands']:
            pct[(k[2], k[3])] = max(pct.get((k[2], k[3]), 0), k[0])
    items, by = [], {}
    for h in hand:
        rid, card = reals.get(h['n']), h.get('card') or ''
        top = best.get(rid) if rid else None
        mine = pct.get((card, rid)) if rid and card else None
        item = {'n': h['n'], 'subject': h['subject'], 'summary': h.get('summary') or '', 'hand': h['grade'], 'hand_name': G.NAMES.get(h['grade'], h['grade'] or '—'),
                'hand_aits': R.aits_id(int(card[1:3]), int(card[5:])) if card else '', 'read': bool(rid), 'engine_aits': R.aits_id(int(top[1][1:3]), int(top[1][5:])) if top else '',
                'engine_pct': top[0] if top else None, 'engine_by': top[2] if top else '', 'hand_pct': mine, 'kept': (card, rid) in kept, 'same': bool(top and card and top[1] == card)}
        items.append(item)
        g = by.setdefault(h['grade'] or '—', {'grade': h['grade'] or '—', 'name': item['hand_name'], 'n': 0, 'same': 0, 'kept': 0, 'pcts': []})
        g['n'] += 1
        g['same'] += item['same']
        g['kept'] += item['kept']
        if mine is not None:
            g['pcts'].append(mine)
    grades = [{**{k: v for k, v in g.items() if k != 'pcts'}, 'avg': round(sum(g['pcts']) / len(g['pcts'])) if g['pcts'] else None}
              for g in sorted(by.values(), key=lambda g: G.GRADES.index(g['grade']) if g['grade'] in G.GRADES else 9)]
    return {'state': 'ready', 'paper': E.paper_view(paper), 'rows': len(hand), 'read': len(reals), 'same': sum(i['same'] for i in items), 'kept': sum(i['kept'] for i in items),
            'by_grade': grades, 'items': items, 'note': 'Haath ke grade ek reviewer ke hain (zyadatar summary padh kar): behas ke liye, pakka sach nahi.'}


def _cell(v):
    s = '' if v is None else v
    return "'" + s if isinstance(s, str) and s[:1] in ('=', '+', '-', '@', '\t', '\r') else s


async def report():
    """The Excel report: each mock's number, every pair of the count with its %, and each shift's coverage."""
    from openpyxl import Workbook
    c = await MP.count()
    _, out = await MP.everything()
    wb = Workbook()
    ws = wb.active
    ws.title = 'Mocks'
    ws.append(['Mock', 'Sawaal', 'Jodiyan (bar par)', 'Hissa %', 'Ausat %', 'Bar %', 'Bar neeche aaya', 'AI ki jaanchi', 'Haalat'])
    bar = {}
    for m in c['mocks']:
        bar[m['mock']] = m['bar']
        ws.append([m['mock'], m['questions'], m['matched'], m['share'], m['avg'], m['bar'], 'haan' if m['lowered'] else '', m['ai'], m['state']])
    ws = wb.create_sheet('Jodiyan')
    ws.append(['Mock', *id_cols()] + [nl(x) for x in ['Shift', 'Source', 'Real Q', 'Subject', 'Match %', 'Kaise', 'Haalat', 'Bar par gina', 'Jodi']])
    for m in sorted(out):
        for w in out[m]['rows']:
            ws.append([m, *id_cells(w['aits_id']), _cell(w['shift']), 'NTA' if w['origin'] == 'nta' else 'Memory', w['number'], w['subject'], w['pct'],
                       {'ai': 'AI ki jaanch', 'tags': 'tags se', 'owner': 'Owner ne joda'}[w['by']], w['status'], 'haan' if w['pct'] >= bar[m] else '', _cell(w['name'])])
    ws = wb.create_sheet('Shifts')
    ws.append([nl(x) for x in ['Shift', 'Paper', 'Source', 'Sawaal', 'Padhe']] + [nl('AITS mein mile')])
    for s in c['shifts']:
        ws.append([_cell(s['shift']), _cell(s['title']), 'NTA' if s['origin'] == 'nta' else 'Memory', s['questions'], s['read'], s['found']])
    o = io.BytesIO()
    wb.save(o)
    return o.getvalue()
