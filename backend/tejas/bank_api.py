"""Matched from the whole database (Phase 2–3, pocket 5): the owner's doors and the publication. Matched › Yaad: per section cards and reads,
"Padhai chalao / Roko", today's AI calls. Matched › Poora database: every counted shift with its progress and "Pakki jaanch"; one shift's
75 questions with their nearest matches; "Hatao / Wapas lo" on a match; "Publish" only when the five checks are green (a red "Same chapter"
needs the owner's explicit word). Publication writes the same shift document the app's server already reads (GET /api/matched/{id}),
each match with its rung name as the tag, its source line, its Yaad id (question_key) and all its places; "Wapas lo" is today's door."""
from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from . import abhyaas as AB
from . import bank_match as BM
from . import bank_pick as P
from . import bank_view as BV
from . import matched_pairs as MP
from . import matched_publish as MPub
from . import yaad_read as YR
from . import yaad_sync as YS
from .auth import owner
from .choice import SUBJECTS, choosable, papers, picture_base
from .db import audit, db, now, sets
from .question_tags import out as released
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/matched', tags=['Matched whole database'])
SET = r'^[A-Za-z0-9_-]{3,80}$'
RID = r'^A[0-9a-f]{16}$'
YID = r'^Y[0-9a-f]{20}$'
CONTRACTS = {'bank_api.yaad_view': ('owner_only_matched_yaad', 'normal', 'read'),
             'bank_api.yaad_sync': ('owner_only_matched_yaad', 'control', 'rebuild_cards_never_delete_audited'),
             'bank_api.yaad_switch': ('owner_only_matched_yaad', 'control', 'flag_audited'),
             'bank_api.yaad_limits': ('owner_only_matched_yaad', 'control', 'replace_value_audited'),
             'bank_api.bank_list': ('owner_only_matched_bank', 'normal', 'read'),
             'bank_api.bank_shift': ('owner_only_matched_bank', 'normal', 'read'),
             'bank_api.bank_remove': ('owner_only_matched_bank', 'control', 'flag_audited'),
             'bank_api.bank_publish': ('owner_only_matched_bank', 'control', 'rebuild_snapshot_audited'),
             'bank_api.abhyaas_list': ('owner_only_matched_abhyaas', 'normal', 'read'),
             'bank_api.abhyaas_plan': ('owner_only_matched_abhyaas', 'normal', 'read'),
             'bank_api.abhyaas_start': ('owner_only_matched_abhyaas', 'control', 'not_idempotent_audited'),
             'bank_api.abhyaas_view': ('owner_only_matched_abhyaas', 'normal', 'read'),
             'bank_api.abhyaas_hide': ('owner_only_matched_abhyaas', 'control', 'flag_audited'),
             'bank_api.abhyaas_stop': ('owner_only_matched_abhyaas', 'control', 'flag_audited')}


class Switch(Payload):
    on: bool


class Limits(Payload):
    low: int = Field(ge=1, le=75)
    high: int = Field(ge=1, le=75)
    calls_a_day: int | None = Field(default=None, ge=1, le=5000)


class Remove(Payload):
    real: str = Field(min_length=3, max_length=200)
    card: str = Field(pattern=YID)
    on: bool = True


class Publish(Payload):
    red_ok: bool = False


class Hidden(Payload):
    hidden: bool


MODELS = {'bank_api.yaad_switch': Switch, 'bank_api.yaad_limits': Limits, 'bank_api.bank_remove': Remove, 'bank_api.bank_publish': Publish,
          'bank_api.abhyaas_hide': Hidden}


@router.get('/yaad')
async def yaad_view(u=Depends(owner)):
    st = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}) or {}
    states = {x['_id']: x['n'] async for x in YS.cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$group': {'_id': '$read.state', 'n': {'$sum': 1}}}])}
    day = await YR.today()
    done = states.get('done', 0)
    return {'on': bool(st.get('on')), 'note': st.get('note', ''), 'last_run': st.get('last_run'), 'synced_at': st.get('synced_at'),
            'sections': await YS.counts(), 'cards': sum(states.values()), 'read': done, 'unread': states.get('unread', 0), 'failed': states.get('failed', 0),
            'today': {k: day.get(k, 0) for k in ('calls', 'opus', 'figure', 'second', 'chars')}, 'model': YR.OPUS[1],
            'cost': await YS.cost(day.get('taken', day.get('calls', 0))),
            'limits': {'low': int(st.get('low') or 38), 'high': int(st.get('high') or 51)},
            'reals': {x['_id']: x['n'] async for x in BM.reals.aggregate([{'$group': {'_id': '$stage', 'n': {'$sum': 1}}}])}}


@router.post('/yaad/sync')
async def yaad_sync(u=Depends(owner)):
    rows = await YS.sync()
    await audit(u['id'], 'Matched Yaad synced', 'yaad', ', '.join(f"{r['section']} {r['read']}/{r['cards']}" for r in rows))
    return {'sections': rows, 'message': 'Yaad taaza ho gayi.'}


@router.put('/yaad/switch')
async def yaad_switch(body: Switch, u=Depends(owner)):
    if body.on:
        await YS.sync()
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'on': body.on, 'switched_at': now(), 'switched_by': u['id']}}, upsert=True)
    await audit(u['id'], 'Matched Yaad switch', 'yaad', 'on' if body.on else 'off')
    if body.on:
        BM.kick()
    return {'on': body.on, 'message': 'Padhai chal rahi hai.' if body.on else 'Padhai ruk gayi. Jo padha, woh save hai.'}


@router.put('/yaad/limits')
async def yaad_limits(body: Limits, u=Depends(owner)):
    if body.low > body.high:
        raise HTTPException(422, 'Kam se kam wali ginti zyada se zyada se badi nahi ho sakti.')
    calls = {} if body.calls_a_day is None else {'calls_a_day': body.calls_a_day}
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'low': body.low, 'high': body.high, 'limits_at': now(), **calls}}, upsert=True)
    await audit(u['id'], 'Matched bank limits', 'yaad', f'{body.low}-{body.high}' + (f', Yaad {body.calls_a_day} AI calls a day' if calls else ''))
    if calls and (await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'on': 1}) or {}).get('on'):
        BM.kick()   # a raised limit lets Yaad go on today
    return {'low': body.low, 'high': body.high, 'calls_a_day': await YS.a_day()}


@router.get('/bank')
async def bank_list(u=Depends(owner)):
    """Every counted shift from its saved summary (plan 1D.1), so the list opens at once. A summary older than a change (the worker
    touched the shift, Yaad was refreshed or read a card, a limit or a Matched setting changed, or its read count moved) is built again
    here. Opening one shift always builds it fresh."""
    y = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'synced_at': 1, 'limits_at': 1}) or {}
    since = max(float(y.get('synced_at') or 0), float(y.get('limits_at') or 0), float((await BV.S.settings()).get('updated_at') or 0))
    ids = [p['_id'] async for p in BV.S.col('papers').find({'on': True}, {'_id': 1}).sort('date', -1)]
    read = {x['_id']: x['n'] async for x in BV.S.col('reals').aggregate([{'$match': {'paper': {'$in': ids}, 'read.paths.0': {'$exists': True}}},
                                                                       {'$group': {'_id': '$paper', 'n': {'$sum': 1}}}])}
    saved = {s['_id']: s async for s in BM.summaries.find({'_id': {'$in': ids}})}
    done = await BM.cards.count_documents({'read.state': 'done'})
    out = []
    for pid in ids:
        s = saved.get(pid) or {}
        v = s.get('summary')
        if not v or s.get('built') != s.get('ver', 0) or s.get('at', 0) < since or v.get('read') != read.get(pid, 0) or s.get('yaad_read') != done:
            v = await BV.view(pid)
        sid = MPub.shift_id(await BV.S.col('papers').find_one({'_id': pid}) or {})
        d = await MPub.shifts.find_one({'_id': sid}, {'published': 1, 'engine': 1, 'set_id': 1}) if sid else None
        out.append({k: v[k] for k in ('set_id', 'title', 'date', 'shift', 'origin', 'asked', 'read', 'checked', 'matched', 'red', 'green', 'checks')}
                   | {'id': sid, 'published': bool(d and d.get('published') and d.get('set_id') == pid), 'engine': (d or {}).get('engine') or ''})
    return {'shifts': out}


@router.get('/bank/{set_id}')
async def bank_shift(set_id: str = Path(pattern=SET), u=Depends(owner)):
    try:
        return await BV.view(set_id)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None


@router.post('/bank/{set_id}/remove')
async def bank_remove(body: Remove, set_id: str = Path(pattern=SET), u=Depends(owner)):
    await BV.removed.update_one({'_id': f'{body.real}|{body.card}'}, {'$set': {'paper': set_id, 'real': body.real, 'card': body.card, 'on': body.on,
                                                                            'by': u['id'], 'at': now()}}, upsert=True)
    await audit(u['id'], 'Matched bank claim ' + ('removed' if body.on else 'restored'), set_id, f'{body.real} {body.card}')
    v = await BV.view(set_id)
    return {'message': 'Hata diya; agla sabse paas apne aap aa gaya.' if body.on else 'Wapas laga diya.', 'matched': v['matched'], 'checks': v['checks']}


@router.get('/abhyaas')
async def abhyaas_list(u=Depends(owner)):
    """Matched › Abhyaas: the shifts the owner can pick, every run (hidden ones marked) and the running one. No AI, nothing started."""
    active = ((await AB.claim.find_one({'_id': 'abhyaas'})) or {}).get('active')
    return {'shifts': await AB.shifts(), 'runs': await AB.listing(), 'active': active}


@router.get('/abhyaas/plan/{set_id}')
async def abhyaas_plan(set_id: str = Path(pattern=SET), u=Depends(owner)):
    try:
        return await AB.plan(set_id)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None


@router.post('/abhyaas/{set_id}/start')
async def abhyaas_start(set_id: str = Path(pattern=SET), u=Depends(owner)):
    try:
        rid, new = await AB.start(set_id, u['id'])
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except ValueError as e:
        raise HTTPException(409, str(e)) from None
    if new:
        await audit(u['id'], 'Matched Abhyaas started', rid, set_id)
    return {'run': rid, 'started': new,
            'message': 'Abhyaas shuru ho gaya.' if new else 'Ek Abhyaas pehle se chal raha hai; naya tab shuru hoga jab woh poora ho ya ruke.'}


@router.get('/abhyaas/run/{rid}')
async def abhyaas_view(rid: str = Path(pattern=RID), u=Depends(owner)):
    try:
        return await AB.view(rid)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None


@router.put('/abhyaas/run/{rid}/hidden')
async def abhyaas_hide(body: Hidden, rid: str = Path(pattern=RID), u=Depends(owner)):
    try:
        await AB.hide(rid, body.hidden)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except ValueError as e:
        raise HTTPException(409, str(e)) from None
    await audit(u['id'], 'Matched Abhyaas ' + ('hidden' if body.hidden else 'restored'), rid, '')
    return {'hidden': body.hidden, 'message': 'Abhyaas chhup gaya. "Wapas lo" se laut aata hai.' if body.hidden else 'Abhyaas wapas aa gaya.'}


@router.post('/abhyaas/run/{rid}/stop')
async def abhyaas_stop(rid: str = Path(pattern=RID), u=Depends(owner)):
    stopped = await AB.end(rid, 'stopped')
    if stopped:
        await audit(u['id'], 'Matched Abhyaas stopped', rid, '')
    return {'stopped': stopped, 'message': 'Abhyaas ruk gaya. Jo bana, woh save hai.' if stopped else 'Yeh Abhyaas chal nahi raha tha.'}


async def place_question(loc):
    """(source doc, question) of one place, as the publication copies it; None when it is not there any more."""
    sid, qid = loc['set_id'], loc['question_id']
    if loc['section'] == 'High Chance':
        i = await db.tejas_hc_items.find_one({'_id': qid, 'removed': {'$ne': True}}, {'question': 1})
        return ({'id': sid, 'rights_report': True, 'version': 1}, {**i['question'], 'id': qid}) if i else None
    if loc['section'] in ('Bloodline', 'Wing Fire'):
        p = await papers.find_one({'id': sid, 'open': True}, {'_id': 0, 'id': 1, 'rights_report': 1, 'version': 1, 'questions': 1})
    else:
        p = await sets.find_one({'id': sid, 'status': 'published'}, {'_id': 0, 'id': 1, 'rights_report': 1, 'version': 1, 'series_date': 1,
                                                                    'series_window': 1, 'questions': 1})
        if p and loc['section'] == 'AITS' and not released(p):
            return None   # an All India day whose result is not out never shows (today's rule)
    q = next((x for x in (p or {}).get('questions') or [] if x.get('id') == qid), None)
    return (p, q) if q and choosable(q) else None


async def ours_entry(m, sid, pics, base):
    for loc in m['locations']:
        got = await place_question(loc)
        if not got:
            continue
        o = MPub.shown(got[1], sid, m['card'], pics, base)
        if o:
            o.update(source=loc['label'], tag=m['name'], question_key=m['card'], rung=m['rung'], score=m['score'],
                     locations=[{k: x[k] for k in ('section', 'label', 'set_id', 'question_id', 'number')} for x in m['locations']])
            return o, got
    return None, None


@router.post('/bank/{set_id}/publish')
async def bank_publish(body: Publish, set_id: str = Path(pattern=SET), u=Depends(owner)):
    try:
        v = await BV.view(set_id)
    except LookupError as e:   # never a 500 for a paper Matched does not have (an Abhyaas run's id included)
        raise HTTPException(404, str(e)) from None
    bad = [m for m in v['checks'] if not m['ok'] and not (m['key'] == 'rung' and body.red_ok)]
    if bad:
        raise HTTPException(409, 'Pakki jaanch abhi hari nahi: ' + '; '.join(m['text'] for m in bad))
    paper = await BV.S.col('papers').find_one({'_id': set_id})
    sid = MPub.shift_id(paper)
    if not sid:
        raise HTTPException(422, 'Is paper ki date ya shift theek nahi. Matched › Papers mein theek kijiye.')
    other = await MPub.shifts.find_one({'_id': sid}, {'set_id': 1, 'published': 1, 'updated_at': 1})
    if other and other.get('published') and other.get('set_id') != set_id:
        raise HTTPException(409, 'Is shift ka doosra paper pehle se published hai. Pehle use "Wapas lo" kijiye.')
    reals = {r['_id']: r async for r in BV.S.col('reals').find({'paper': set_id}, MPub.REAL)}
    real_qs = {(s['id'], q.get('id')): q async for s in sets.find({'id': {'$in': list({r.get('set_id') for r in reals.values() if r.get('set_id')})}},
                                                                 {'_id': 0, 'id': 1, 'questions': 1}) for q in s.get('questions') or []}
    base, pics, items, mine, ours = picture_base(), {}, [], [], {}
    for row in [x for x in v['rows'] if x['chosen']]:
        r = reals.get(row['real'])
        q = real_qs.get((r.get('set_id'), r.get('qid'))) if r else None
        jee = MPub.shown(q, sid, 'jee:' + row['real'], pics, base) if q else (MPub.read_words(r) if r else None)
        if not jee:
            continue
        picked = []
        floor = max(P.LADDER.index('T'), P.LADDER.index(row['nearest'][0]['rung']))   # never below Same topic unless that is the closest there is
        for m in [x for x in row['nearest'] if P.LADDER.index(x['rung']) <= floor]:
            o, got = await ours_entry(m, sid, pics, base)
            if o:
                picked.append(o)
                ours[m['card']] = got
                mine.append({'card': m['card'], 'token': MPub.token_of(m['card']), 'subject': row['subject'], 'n': row['number'], 'tag': m['name'],
                             'shift_name': MP.shift_name(paper)})
        if picked:
            paths = ((r or {}).get('read') or {}).get('paths') or []
            chapter = str((paths[0] if paths else {}).get('family') or '').strip()[:80]
            items.append({'n': row['number'], **({'subject': row['subject']} if row['subject'] in SUBJECTS else {}), **({'chapter': chapter} if chapter else {}),
                          'jee': jee, 'ours': picked})
    if not items:
        raise HTTPException(422, 'Is shift ka koi match abhi students ko nahi dikh sakta (source ya AITS result abhi nahi).')
    tokens, list_only = await MPub.shift_paper({'sid': sid, 'mine': mine, 'ours': ours})
    for it in items:
        for o in it['ours']:
            if MPub.token_of(o['question_key']) in tokens:
                o['question_id'] = MPub.token_of(o['question_key'])
    pid = 'matched-' + sid if tokens else None
    t = MPub.stamp((other or {}).get('updated_at'))
    headline = f"{v['asked']} mein se {len(items)} sawaalon ki aatma pehle se hamare app par thi"
    doc = {'set_id': set_id, 'asked': v['asked'], 'updated_at': t, 'paper_id': pid, 'items': items, 'pictures': pics, 'engine': 'bank', 'headline': headline,
           'mine': [{k: m[k] for k in ('card', 'token', 'subject', 'n', 'tag')} for m in mine], 'matched': len(items), 'published': True, 'published_at': t,
           'by': u['id'], 'notes': {'red_ok': body.red_ok, 'filled': v['filled'], 'signature': v['signature']}, 'list_only': list_only}
    try:   # guarded: if another paper of this shift was published meanwhile, this one is refused, not written over it
        await MPub.shifts.update_one({'_id': sid, '$or': [{'set_id': set_id}, {'published': {'$ne': True}}]},
                                     {'$set': doc, '$inc': {'revision': 1}, '$setOnInsert': {'created_at': t}}, upsert=True)
    except DuplicateKeyError:
        raise HTTPException(409, 'Is shift ka doosra paper abhi publish hua. Page reload kijiye.') from None
    if pid:
        await papers.update_one({'id': pid}, {'$set': {'open': True}})
    await audit(u['id'], 'Matched shift published (whole database)', sid, f"{len(items)} matched, red_ok {body.red_ok}, paper {pid or '-'}")
    MPub.forget()
    return {'message': f'Publish ho gaya: {headline}. App 2 minute mein le lega.', 'id': sid, 'matched': len(items), 'paper_id': pid, 'updated_at': t}
