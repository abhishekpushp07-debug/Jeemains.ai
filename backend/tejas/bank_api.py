"""Matched from the whole database (Phase 2–3, pocket 5): the owner's doors and the publication. Matched › Yaad: per section cards and reads,
"Padhai chalao / Roko", today's AI calls. Matched › Poora database: every counted shift with its progress and "Pakki jaanch"; one shift's
75 questions with their nearest matches; "Hatao / Wapas lo" on a match; "Publish" only when the five checks are green (a red "Same chapter"
needs the owner's explicit word). Publication writes the same shift document the app's server already reads (GET /api/matched/{id}),
each match with its rung name as the tag, its source line, its Yaad id (question_key) and all its places; "Wapas lo" is today's door."""
import hashlib
import json
import logging
from collections import Counter
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import Field, StringConstraints
from pymongo.errors import DuplicateKeyError

from . import abhyaas as AB
from . import bank_match as BM
from . import bank_pick as P
from . import bank_removed as BR
from . import bank_view as BV
from . import matched_pairs as MP
from . import matched_publish as MPub
from . import matched_store as MS
from . import yaad_auto as YA
from . import yaad_fill as YF
from . import yaad_padhai as YP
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
             'bank_api.yaad_cards': ('owner_only_matched_yaad', 'normal', 'read'),
             'bank_api.yaad_cards_build': ('owner_only_matched_yaad', 'control', 'rebuild_cards_never_delete_audited'),
             'bank_api.yaad_cards_list': ('owner_only_matched_yaad', 'normal', 'read'),
             'bank_api.yaad_card': ('owner_only_matched_yaad', 'normal', 'read'),
             'bank_api.yaad_card_review': ('owner_only_matched_yaad', 'control', 'replace_value_audited'),
             'bank_api.padhai_view': ('owner_only_matched_yaad', 'normal', 'read'),
             'bank_api.padhai_start': ('owner_only_matched_yaad', 'control', 'not_idempotent_audited'),
             'bank_api.padhai_retry': ('owner_only_matched_yaad', 'control', 'not_idempotent_audited'),
             'bank_api.padhai_stop': ('owner_only_matched_yaad', 'control', 'flag_audited'),
             'bank_api.padhai_control': ('owner_only_matched_yaad', 'control', 'flag_audited'),
             'bank_api.bank_auto': ('owner_only_matched_bank', 'control', 'flag_audited'),
             'bank_api.bank_hide': ('owner_only_matched_bank', 'control', 'flag_audited'),
             'bank_api.bank_one_ai': ('owner_only_matched_bank', 'control', 'flag_audited'),
             'bank_api.bank_list': ('owner_only_matched_bank', 'normal', 'read'),
             'bank_api.bank_shift': ('owner_only_matched_bank', 'normal', 'read'),
             'bank_api.bank_remove': ('owner_only_matched_bank', 'control', 'flag_audited'),
             'bank_api.bank_removed': ('owner_only_matched_bank', 'normal', 'read'),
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
    card: str = Field(pattern=r'^(Y[0-9a-f]{20}|\*)$')   # '*': every match of that question
    on: bool = True


class Publish(Payload):
    red_ok: bool = False
    skip_stuck: bool = False


class Hidden(Payload):
    hidden: bool


class Review(Payload):
    ok: bool
    note: str = Field(default='', max_length=300)


class PadhaiStart(Payload):
    kind: Literal['sample', 'full', 'resume']
    confirm: bool


class PadhaiRetry(Payload):
    ids: list[Annotated[str, StringConstraints(pattern=YID)]] = Field(default_factory=list, max_length=500)


class PadhaiControl(Payload):
    """The "Padhai" switch (on), or one type read or not (section + read)."""
    on: bool | None = None
    section: Literal['AITS', 'PYQ', 'High Chance', 'Chapter-wise', 'Bloodline', 'Wing Fire', 'Mocks'] | None = None
    read: bool | None = None


MODELS = {'bank_api.yaad_switch': Switch, 'bank_api.yaad_limits': Limits, 'bank_api.bank_remove': Remove, 'bank_api.bank_publish': Publish,
          'bank_api.abhyaas_hide': Hidden, 'bank_api.yaad_card_review': Review, 'bank_api.padhai_start': PadhaiStart, 'bank_api.padhai_retry': PadhaiRetry, 'bank_api.padhai_control': PadhaiControl,
          'bank_api.bank_auto': Switch, 'bank_api.bank_hide': Switch, 'bank_api.bank_one_ai': Switch}


@router.get('/yaad')
async def yaad_view(u=Depends(owner)):
    st = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}) or {}
    states = {x['_id']: x['n'] async for x in YS.cards.aggregate([{'$match': {'gone': {'$ne': True}}}, {'$group': {'_id': '$read.state', 'n': {'$sum': 1}}}])}
    day = await YR.today()
    done = states.get('done', 0)
    return {'on': bool(st.get('on')), 'note': st.get('note', ''), 'last_run': st.get('last_run'), 'synced_at': st.get('synced_at'), 'reader': st.get('reader') or 'old',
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


@router.get('/yaad/cards')
async def yaad_cards(u=Depends(owner)):
    return await YF.summary()


@router.post('/yaad/cards/build')
async def yaad_cards_build(u=Depends(owner)):
    """"Card banao": the cards from every section, then their fields from what the website already holds. No AI, no money."""
    await YS.sync()
    got = await YF.fill()
    await audit(u['id'], 'Matched Yaad cards filled', 'yaad', f"{got['cards']} cards, {got['changed']} changed, {got['reused']} PYQ readings reused")
    return {**await YF.summary(), 'got': got, 'message': f"{got['cards']} card taiyaar · {got['changed']} badle · bina AI, bina paisa."}


@router.get('/yaad/cards/list')
async def yaad_cards_list(section: str = Query('', max_length=40), state: str = Query('', pattern='^(|full|needs_ai)$'),
                          q: str = Query('', max_length=80), page: int = Query(1, ge=1, le=5000),
                          only: str = Query('', pattern='^(|sample|done|failed|held)$'), u=Depends(owner)):
    return await YF.listing(section, state, q, page, only)


@router.get('/yaad/cards/{yid}')
async def yaad_card(yid: str = Path(pattern=YID), u=Depends(owner)):
    c = await YF.one(yid)
    if not c:
        raise HTTPException(404, 'Yeh card nahi mila.')
    return c


@router.post('/yaad/cards/{yid}/review')
async def yaad_card_review(body: Review, yid: str = Path(pattern=YID), u=Depends(owner)):
    if not await YP.review(yid, body.ok, body.note, u['id']):
        raise HTTPException(409, 'Yeh card abhi AI ne padha nahi; padhe card par hi "Theek / Galat" hota hai.')
    await audit(u['id'], 'Matched Yaad card review', yid, 'theek' if body.ok else 'galat')
    return {'ok': body.ok, 'message': 'Theek mana.' if body.ok else 'Galat mana.'}


@router.get('/yaad/padhai')
async def padhai_view(u=Depends(owner)):
    return {**await YP.view(), 'auto': await YA.view()}


async def _padhai(do):
    try:
        return await do
    except MS.StateError as e:
        raise HTTPException(409, str(e)) from None


@router.post('/yaad/padhai/start')
async def padhai_start(body: PadhaiStart, u=Depends(owner)):
    if not body.confirm:
        raise HTTPException(422, 'Andaaza dekh kar "haan" kijiye.')
    v = await _padhai(YP.start(body.kind, u['id']))
    await audit(u['id'], 'Matched Yaad reading started', 'yaad', f"{body.kind}: {(v.get('run') or {}).get('cards')} cards, estimate {(v.get('run') or {}).get('estimate')}")
    return {**v, 'message': 'Padhai shuru.'}


@router.post('/yaad/padhai/retry')
async def padhai_retry(body: PadhaiRetry, u=Depends(owner)):
    v = await _padhai(YP.start('retry', u['id'], body.ids))
    await audit(u['id'], 'Matched Yaad reading retry', 'yaad', f"{len(body.ids) or 'all'} put-aside cards")
    return {**v, 'message': 'Ruke card dobara padhe ja rahe hain.'}


@router.post('/yaad/padhai/stop')
async def padhai_stop(u=Depends(owner)):
    v = await YP.stop(u['id'])
    await audit(u['id'], 'Matched Yaad reading stop', 'yaad', '')
    return {**v, 'message': 'Roka ja raha hai: chal raha card poora hote hi ruk jayega.'}


async def _kick():
    """The switch just went On: a paused run carries on (the upkeep's own resume), then the no-hands reading takes its look."""
    await YP.resume()
    await YA.tick()


@router.put('/yaad/padhai/control')
async def padhai_control(body: PadhaiControl, u=Depends(owner)):
    """The owner's "Padhai" switch (Off: nothing is read, nothing starts by itself) or one type's read / not read."""
    if (body.on is None) == (body.section is None) or (body.section is None) != (body.read is None):
        raise HTTPException(422, 'Ya "Padhai" switch, ya ek type (section + read) bhejiye.')
    if body.on is not None:
        was = bool((await db.tejas_yaad_settings.find_one({'_id': 'auto'}, {'on': 1}) or {}).get('on'))
        change, say = ({'$set': {'on': body.on, 'on_by': u['id'], 'on_at' if body.on else 'off_at': now()}} if was != body.on else None), 'on' if body.on else 'off'
    else:
        change, say = {'$pull' if body.read else '$addToSet': {'skip': body.section}}, f"{body.section}: {'read' if body.read else 'not read'}"
    if change:                                          # On when already On changes nothing (a double click never lifts a "Roko")
        await db.tejas_yaad_settings.update_one({'_id': 'auto'}, change, upsert=True)
        await audit(u['id'], 'Matched Yaad reading control', 'yaad', say)
    if body.on and change:
        MS.spawn(_kick())   # carry on now, not only at the next upkeep
    msg = ('Padhai chalu: chuni hui types padhi jayengi.' if body.on else 'Padhai band: chal raha card poora hote hi ruk jayegi, apne aap kuch shuru nahi hoga.') \
        if body.on is not None else f"{body.section}: {'padha jayega' if body.read else 'nahi padha jayega'}."
    return {**await YP.view(), 'auto': await YA.view(), 'message': msg}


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
    y = await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'synced_at': 1, 'limits_at': 1, 'auto_publish': 1}) or {}
    since = max(float(y.get('synced_at') or 0), float(y.get('limits_at') or 0), float((await BV.S.settings()).get('updated_at') or 0))
    ids = [p['_id'] async for p in BV.S.col('papers').find({'on': True}, {'_id': 1}).sort('date', -1)]
    notes = {p['_id']: p async for p in BV.S.col('papers').find({'_id': {'$in': ids}}, {'auto_note': 1, 'student_hidden': 1})}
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
                   | {'id': sid, 'published': bool(d and d.get('published') and d.get('set_id') == pid), 'engine': (d or {}).get('engine') or '',
                      'auto_note': (notes.get(pid) or {}).get('auto_note') or '', 'student_hidden': bool((notes.get(pid) or {}).get('student_hidden'))})
    return {'shifts': out, 'auto': bool(y.get('auto_publish'))}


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
    await auto_round()
    return {'message': ('Hata diya; uski jagah koi aur nahi aayega.' if body.card != '*' else 'Is sawaal ke saare match hata diye.') if body.on else 'Wapas laga diya.',
            'matched': v['matched'], 'checks': v['checks']}


@router.get('/bank-removed')
async def bank_removed(u=Depends(owner)):
    """"Hataye hue": everything the owner took off the students' page and has not put back, newest first (read only)."""
    return await BR.log()


@router.put('/bank/auto')
async def bank_auto(body: Switch, u=Depends(owner)):
    """"Naya Matched students ko": Off (the start) = nothing new reaches students by itself; On = each shift that passes its five checks does."""
    await db.tejas_yaad_settings.update_one({'_id': 'yaad'}, {'$set': {'auto_publish': body.on, 'auto_at': now(), 'auto_by': u['id']}}, upsert=True)
    await audit(u['id'], 'Matched auto publication switch', 'yaad', 'on' if body.on else 'off')
    if body.on:
        await auto_round()
    return {'on': body.on, 'message': 'On: jo shift paanchon jaanch paas karegi, woh apne aap students tak jayegi.' if body.on else
            'Off: ab kuch naya apne aap students tak nahi jayega. Jo dikh raha hai, woh waisa hi hai.'}


@router.post('/bank/{set_id}/hide')
async def bank_hide(body: Switch, set_id: str = Path(pattern=SET), u=Depends(owner)):
    """"Poora paper hatao / wapas lo": the paper off the students' page (nothing deleted); while off it never goes there by itself."""
    paper = await BV.S.col('papers').find_one({'_id': set_id}, {'date': 1, 'shift': 1, 'origin': 1})
    if not paper:
        raise HTTPException(404, 'Yeh paper Matched mein nahi hai.')
    await BV.S.col('papers').update_one({'_id': set_id}, {'$set': {'student_hidden': body.on, 'hidden_at': now(), 'hidden_by': u['id']}})
    sid = MPub.shift_id(paper)
    d = await MPub.shifts.find_one({'_id': sid}, {'set_id': 1, 'published': 1}) if sid else None
    if body.on and d and d.get('published') and d.get('set_id') == set_id:
        await _take_back(sid, u['id'], 'owner took the whole paper off')
    await audit(u['id'], 'Matched paper ' + ('off the students' if body.on else 'back for the students'), set_id, '')
    await auto_round()
    return {'on': body.on, 'message': 'Poora paper students se hata diya; kuch delete nahi hua.' if body.on else 'Paper wapas: paanchon jaanch hari ho to students tak jayega.'}


@router.post('/bank/{set_id}/one-ai')
async def bank_one_ai(body: Switch, set_id: str = Path(pattern=SET), u=Depends(owner)):
    """"Sirf ek AI se bhejo": while the second checker is away, this paper's pairs are checked by the first one only (owner only)."""
    res = await BV.S.col('papers').update_one({'_id': set_id}, {'$set': {'one_ai': body.on}})
    if not res.matched_count:
        raise HTTPException(404, 'Yeh paper Matched mein nahi hai.')
    await audit(u['id'], 'Matched paper one AI ' + ('on' if body.on else 'off'), set_id, '')
    return {'on': body.on, 'message': 'Ab is paper ki jodiyan sirf pehle AI se jaanchi jayengi.' if body.on else 'Ab dono AI jaanchenge.'}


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
    return await publish_core(set_id, u['id'], body.red_ok, body.skip_stuck)


def _items_hash(items):
    return hashlib.sha256(json.dumps(items, sort_keys=True, default=str).encode()).hexdigest()[:20]


async def publish_core(set_id, actor, red_ok=False, skip_stuck=False, auto=False):
    """The shift's publication (the owner's "Publish", or the automatic one of pocket 7: auto never passes red_ok or skip_stuck, may take
    the place of a paper of the same shift that no longer stands, and writes nothing when what students would see is the same)."""
    try:
        v = await BV.view(set_id)
    except LookupError as e:   # never a 500 for a paper Matched does not have (an Abhyaas run's id included)
        raise HTTPException(404, str(e)) from None
    stuck_ok = skip_stuck and v['stuck'] and v['checked'] + v['stuck'] >= v['asked'] > 0
    bad = [m for m in v['checks'] if not m['ok'] and not (m['key'] == 'rung' and red_ok) and not (m['key'] == 'read' and stuck_ok)]
    if bad:
        raise HTTPException(409, 'Pakki jaanch abhi hari nahi: ' + '; '.join(m['text'] for m in bad))
    paper = await BV.S.col('papers').find_one({'_id': set_id})
    sid = MPub.shift_id(paper)
    if not sid:
        raise HTTPException(422, 'Is paper ki date ya shift theek nahi. Matched › Papers mein theek kijiye.')
    other = await MPub.shifts.find_one({'_id': sid}, {'set_id': 1, 'published': 1, 'updated_at': 1, 'items_hash': 1})
    if other and other.get('published') and other.get('set_id') != set_id and not auto:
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
    ih = _items_hash(items)
    if auto and other and other.get('published') and other.get('set_id') == set_id and other.get('items_hash') == ih:
        return {'message': 'Pehle jaisa hi: kuch nahi badla.', 'id': sid, 'unchanged': True}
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
           'by': actor, 'notes': {'red_ok': red_ok, 'skip_stuck': bool(stuck_ok), 'filled': v['filled'], 'signature': v['signature']}, 'list_only': list_only,
           'auto': auto, 'items_hash': ih, 'origin': paper.get('origin') or '',
           'sections': dict(Counter(((o.get('locations') or [{}])[0].get('section') or '') for it in items for o in it['ours']))}
    try:   # guarded: if another paper of this shift was published meanwhile, this one is refused, not written over it (auto: it replaces)
        await MPub.shifts.update_one({'_id': sid, **({} if auto else {'$or': [{'set_id': set_id}, {'published': {'$ne': True}}]})},
                                     {'$set': doc, '$inc': {'revision': 1}, '$setOnInsert': {'created_at': t}}, upsert=True)
    except DuplicateKeyError:
        raise HTTPException(409, 'Is shift ka doosra paper abhi publish hua. Page reload kijiye.') from None
    if pid:
        await papers.update_one({'id': pid}, {'$set': {'open': True}})
    await audit(actor, 'Matched shift published (whole database)' + (' automatically' if auto else ''), sid,
                f"{len(items)} matched, red_ok {red_ok}, skip_stuck {bool(stuck_ok)}, paper {pid or '-'}")
    MPub.forget()
    return {'message': f'Publish ho gaya: {headline}. App 2 minute mein le lega.', 'id': sid, 'matched': len(items), 'paper_id': pid, 'updated_at': t}


async def _take_back(sid, actor, why):
    d = await MPub.shifts.find_one({'_id': sid}, {'updated_at': 1, 'paper_id': 1, 'published': 1})
    if not d or not d.get('published'):
        return
    t = MPub.stamp(d.get('updated_at'))
    await MPub.shifts.update_one({'_id': sid}, {'$set': {'published': False, 'updated_at': t, 'taken_back_at': t, 'by': actor}, '$inc': {'revision': 1}})
    if d.get('paper_id'):
        await papers.update_one({'id': d['paper_id']}, {'$set': {'open': False}})
    await audit(actor, 'Matched shift taken back', sid, why)
    MPub.forget()


async def auto_round():
    """Pocket 7, "Naya Matched students ko" (Off until the owner turns it On): per exam shift, the paper that stands for it (NTA before
    memory-based) goes to students by itself when all five checks are green. Not green: what students already see stays, the reason is
    kept for the owner. A paper that no longer stands (the NTA one taken off: the memory-based one comes back) or that the owner took off
    the students' page is taken back. Never raises."""
    try:
        if not ((await db.tejas_yaad_settings.find_one({'_id': 'yaad'}, {'auto_publish': 1})) or {}).get('auto_publish'):
            return
        from . import matched_engine as E
        papers_ = {p['_id']: p async for p in BV.S.col('papers').find({'on': True})}
        stand = {p['_id'] for p in E.counted([p for p in papers_.values() if not p.get('student_hidden')])}   # a paper taken off never stands
        async for d in MPub.shifts.find({'published': True, 'auto': True}, {'set_id': 1}):
            p = papers_.get(d.get('set_id'))
            if not p or p['_id'] not in stand:
                await _take_back(d['_id'], 'auto', 'owner took the paper off' if p and p.get('student_hidden') else 'no longer stands for its shift')
        for pid in sorted(stand):
            p = papers_[pid]
            if not MPub.shift_id(p):
                continue
            try:
                await publish_core(pid, 'auto', auto=True)
                note = ''
            except HTTPException as e:
                note = str(e.detail)[:300]
            await BV.S.col('papers').update_one({'_id': pid}, {'$set': {'auto_note': note, 'auto_at': now()}})
    except Exception:  # noqa: BLE001  the worker and the upkeep go on; the next round tries again
        logging.getLogger(__name__).exception('Matched auto publication')
