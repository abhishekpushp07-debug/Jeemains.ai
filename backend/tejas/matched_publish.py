"""Matched to students (charan 11). The owner publishes a shift ("Publish" / "Wapas lo"): one document per shift for the app's server
(GET /api/matched, GET /api/matched/{id}) and the shift's own paper ("Attempt all matched"); and mocks made of several published shifts
(at most 75 questions, 25 a subject, a question of ours in one mock only). Only pairs the owner passed and that stand in the count at
their mock's bar are shown. A question of an All India day whose result is not out never shows. Students see nothing until a shift is
published; taking back hides, never deletes. Pictures are public links that live while the shift stands."""
import copy
import hashlib
import time
from collections import Counter
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import Field

from .exam_profile import mcq_only
from .exam_profile import nl   # noqa: E402  Matched owner words on NeetLive
from . import matched_pairs as MP
from . import matched_store as S
from .auth import owner
from .choice import SUBJECTS, choosable, papers, picture_base, picture_bytes, rect_size, typed_words
from .db import attempts, audit, now, sets
from .question_tags import out as released
from .request_contracts import Payload
from .shift_papers import minutes_of

from .exam_profile import profile as _profile   # noqa: E402
STUDENTS = _profile()['matched_students']   # the Students tak switch's start (JeeLive 'auto'; NeetLive 'off')
router = APIRouter(prefix='/api', tags=['Matched (students)'])
shifts, mocks = S.col('shifts'), S.col('mocks')
SID = r'^\d{4}-\d{2}-\d{2}-s[1-9]$'
MOCK_ID = r'^matched-mock-\d{2,3}$'
TEXT, OPTION, ANSWER, PICS, ITEMS, OURS = 6000, 1500, 300, 6, 150, 4
PER_SUBJECT, MOCK_TOP = S.R.PER_MOCK // len(S.R.SUBJECTS), S.R.PER_MOCK   # a students' mock: JeeLive 25 a subject / 75; NeetLive 45 / 180
REAL = {'set_id': 1, 'qid': 1, 'number': 1, 'subject': 1, 'paper': 1, 'read.stem': 1, 'read.options': 1, 'read.solution': 1, 'read.paths': 1}
LABEL = {s: s[0] for s in S.R.SUBJECTS}   # P / C / M (JeeLive), P / C / B / Z (NeetLive)
_cache = {}


class CardSwitch(Payload):
    value: Literal['auto', 'on', 'off']


class NewMock(Payload):
    shifts: Annotated[list[Annotated[str, Field(pattern=SID)]], Field(min_length=1, max_length=40)]


CONTRACTS = {'matched_publish.owner_view': ('owner_only_matched_students', 'normal', 'read'),
             'matched_publish.publish_shift': ('owner_only_matched_students', 'control', 'rebuild_snapshot_audited'),
             'matched_publish.take_back_shift': ('owner_only_matched_students', 'control', 'hide_never_delete_audited'),
             'matched_publish.card_switch': ('owner_only_matched_students', 'control', 'replace_value_audited'),
             'matched_publish.make_mock': ('owner_only_matched_students', 'control', 'next_number_unique_cards_audited'),
             'matched_publish.publish_mock': ('owner_only_matched_students', 'control', 'flag_audited'),
             'matched_publish.take_back_mock': ('owner_only_matched_students', 'control', 'hide_never_delete_audited'),
             'matched_publish.matched_list': ('public_published_shifts_and_mocks_only', 'normal', 'read'),
             'matched_publish.matched_shift': ('public_published_shift_only', 'normal', 'read'),
             'matched_publish.matched_picture': ('public_picture_of_published_shift_only', 'normal', 'read')}
MODELS = {'matched_publish.card_switch': CardSwitch, 'matched_publish.make_mock': NewMock}


def forget():
    _cache.clear()
    from .question_tags import forget as tags_forget
    tags_forget()


def shift_id(p):
    try:
        d = date.fromisoformat(p.get('date') or '')
    except ValueError:
        return None
    s = p.get('shift')
    return f'{d.isoformat()}-s{s}' if isinstance(s, int) and not isinstance(s, bool) and 1 <= s <= 9 else None


def day_of(s):
    from . import series_days as SD
    return SD.day_no(s.get('series_date') or '')


def token_of(card):
    """A question of ours keeps one id in every Matched paper (its shift's paper and its mock)."""
    return 'mq-' + hashlib.sha256(f'matched-q|{card}'.encode()).hexdigest()[:24]


def stamp(prev):
    return max(int(time.time()), int(prev or 0) + 1)


async def passed(pid=None):
    """(base, {paper: {real: [rows, highest % first]}}, {paper: pairs above the bar still waiting for "Pass"})."""
    b, out = await MP.everything()
    st = await S.settings()
    got, wait = {}, Counter()
    for m, x in out.items():
        bar = MP.view(m, x['n'], x['rows'], st)['bar']
        for r in x['rows']:
            if r['pct'] < bar or (pid and r['paper'] != pid):
                continue
            if r['status'] == 'CONFIRMED':
                got.setdefault(r['paper'], {}).setdefault(r['real'], []).append(r)
            else:
                wait[r['paper']] += 1
    for reals in got.values():
        for rows in reals.values():
            rows.sort(key=lambda r: (-r['pct'], r['mock'], r['q']))
    return b, got, wait


async def ours_of(keys, full=True):
    """{card: (All India paper, question)} for cards whose website copy is attached and whose All India day's result is out."""
    links = {c['_id']: c.get('link') or {} async for c in S.col('cards').find({'_id': {'$in': list(keys)}}, {'link': 1})}
    ids = list({x['set_id'] for x in links.values() if x.get('state') == 'attached' and x.get('set_id')})
    fields = {'_id': 0, 'id': 1, 'series_date': 1, 'series_window': 1, 'version': 1, 'rights_report': 1}
    fields.update({'questions': 1} if full else {f'questions.{k}': 1 for k in ('id', 'type', 'disposition', 'bonus')})
    docs = {s['id']: s async for s in sets.find({'id': {'$in': ids}, 'status': 'published'}, fields)}
    out = {}
    for k, x in links.items():
        s = docs.get(x.get('set_id'))
        if x.get('state') != 'attached' or not s or not released(s):
            continue
        q = next((y for y in s.get('questions') or [] if y.get('id') == x.get('qid')), None)
        if q and choosable(q):
            out[k] = (s, q)
    return out


def pictures(refs, sid, key, pics, base):
    out = []
    for i, ref in enumerate(refs[:PICS]):
        t = hashlib.sha256(repr((sid, key, i, sorted(ref.items(), key=str))).encode()).hexdigest()[:32]
        pics[t] = ref
        link = {'url': f'{base}/api/media/matched/{sid}/{t}'}
        w, h = rect_size(ref)
        if w and h:
            link.update(w=max(1, round(w)), h=max(1, round(h)))
        out.append(link)
    return out


def shown(q, sid, key, pics, base):
    """A question as the app reads it (Part 2.3), or None when it has neither words nor a picture."""
    refs = [r for r in q.get('q_refs') or [] if r.get('file_id')]
    mode = q.get('render_mode') or ('source' if refs else 'written')
    words = str(q.get('text') or '').strip() if mode == 'written' else ('' if refs else typed_words(q.get('text'), cut_options=False) or '')
    out = {'text': words[:TEXT], 'images': pictures(refs, sid, key + ':q', pics, base)}
    if not out['text'] and not out['images']:
        return None
    opts = q.get('options') if isinstance(q.get('options'), dict) else {}
    texts = [str(opts.get(k) or '').strip() for k in 'ABCD']
    keys = q.get('accepted_answers') if q.get('disposition') == 'multiple_accepted' else [q.get('answer')]
    keys = [str(v).strip() for v in keys or [] if str(v if v is not None else '').strip()]
    if q.get('type') == 'mcq' and mode == 'written' and all(texts) and len(keys) == 1 and keys[0] in ('A', 'B', 'C', 'D'):
        out.update(options=[t[:OPTION] for t in texts], correct=keys[0])
    elif keys:
        out['answer'] = ' / '.join(f'({v})' if q.get('type') == 'mcq' else v for v in keys)[:ANSWER]
    sol = q.get('solution')
    if isinstance(sol, str) and sol.strip():
        out['solution'] = sol.strip()[:TEXT]
    simgs = pictures([r for r in q.get('s_refs') or [] if r.get('file_id')], sid, key + ':s', pics, base)
    if simgs:
        out['solution_images'] = simgs
    return out


def read_words(r):
    """The JEE question from the engine's own read when the website has no copy of it."""
    read = r.get('read') or {}
    out = {'text': str(read.get('stem') or '').strip()[:TEXT], 'images': []}
    opts = read.get('options') if isinstance(read.get('options'), dict) else {}
    texts = [str(opts.get(k) or '').strip() for k in 'ABCD']
    if all(texts):
        out['options'] = [t[:OPTION] for t in texts]
    if isinstance(read.get('solution'), str) and read['solution'].strip():
        out['solution'] = read['solution'].strip()[:TEXT]
    return out if out['text'] else None


async def build(set_id):
    """One counted paper read now: its shift id, the matched items of Part 2.3 and what the paper needs."""
    b, got, wait = await passed(set_id)
    p = b['papers'].get(set_id)
    if not p:
        raise LookupError('Yeh paper ginti mein nahi hai (Matched › Papers mein On kijiye).')
    sid = shift_id(p)
    if not sid:
        raise ValueError(nl('Is paper ki date ya shift theek nahi. Matched › Papers mein theek kijiye.'))
    chosen = got.get(set_id, {})
    ours = await ours_of({r['card'] for rows in chosen.values() for r in rows})
    reals = {r['_id']: r async for r in S.col('reals').find({'_id': {'$in': list(chosen)}}, REAL)}
    wanted = list({r.get('set_id') for r in reals.values() if r.get('set_id')})
    real_qs = {(s['id'], q.get('id')): q async for s in sets.find({'id': {'$in': wanted}}, {'_id': 0, 'id': 1, 'questions': 1})
               for q in s.get('questions') or []}
    base, pics, items, mine, notes = picture_base(), {}, [], [], Counter()
    for rid in sorted(chosen, key=lambda k: (reals.get(k) or {}).get('number') or 999):
        r = reals.get(rid)
        if not r:
            continue
        n = r.get('number') if isinstance(r.get('number'), int) and 1 <= r['number'] <= 300 else None
        q = real_qs.get((r.get('set_id'), r.get('qid')))
        jee = shown(q, sid, 'jee:' + rid, pics, base) if q else read_words(r)
        if not jee:
            notes['jee'] += 1
            continue
        subject = r.get('subject') if r.get('subject') in SUBJECTS else None
        picked = []
        for row in chosen[rid]:
            if row['card'] not in ours:
                notes['day'] += 1
                continue
            s, aq = ours[row['card']]
            o = shown(aq, sid, row['card'], pics, base)
            if not o:
                notes['ours'] += 1
                continue
            day = day_of(s)
            o.update(source=f"AITS Day {day} · Q {row['q']}" if day else f"AITS Mock {row['mock']:02d} · Q {row['q']}", tag=f"{row['pct']}% match")
            picked.append(o)
            mine.append({'card': row['card'], 'token': token_of(row['card']), 'subject': subject or aq.get('subject'), 'n': n, 'tag': o['tag'],
                         'set_id': s['id'], 'qid': aq['id'], 'shift_name': MP.shift_name(p)})
            if len(picked) == OURS:
                break
        if not picked:
            continue
        for x in [jee, *picked]:
            notes['no_answer'] += not (x.get('correct') or x.get('answer'))
            notes['no_solution'] += not (x.get('solution') or x.get('solution_images'))
        paths = (r.get('read') or {}).get('paths') or []
        chapter = str((paths[0] if paths else {}).get('family') or '').strip()[:80]
        items.append({**({'n': n} if n else {}), **({'subject': subject} if subject else {}), **({'chapter': chapter} if chapter else {}),
                      'jee': jee, 'ours': picked})
    asked = p.get('questions') if isinstance(p.get('questions'), int) and 1 <= p['questions'] <= 300 else None
    return {'sid': sid, 'paper': p, 'items': items, 'mine': mine, 'pics': pics, 'notes': dict(notes), 'wait': wait.get(set_id, 0), 'asked': asked,
            'ours': ours}


def copied(q, s, token, number, subject, pointer):
    c = copy.deepcopy(q)
    for k in ('ai_solution', 'scoring', 'bonus'):
        c.pop(k, None)
    c.update(id=token, number=number, subject=subject, section=subject, topic=q.get('topic') or '',
             disposition='multiple_accepted' if q.get('disposition') == 'multiple_accepted' else 'standard',
             source_set_id=s['id'], source_question_id=q['id'], source_number=q.get('number'), source_version=s.get('version', 1),
             source_section=q.get('section'), matched=[pointer])
    return c


def paper_doc(pid, title, questions, rights, extra, prev, per=None):
    from .content import valid_rules
    counts = {x: sum(q['subject'] == x for q in questions) for x in SUBJECTS}
    t = now()
    return {'_id': pid, 'id': pid, 'user_id': None, 'open': False, 'exam': S.R.EXAM_KEY, 'exam_slug': S.R.EXAM, 'mode': 'matched',
            'title': title, 'rules': valid_rules({'minutes': minutes_of(questions, per) or 1, 'correct': 4, 'wrong': -1, 'skipped': 0}),
            'count': len(questions), 'maximum': len(questions) * 4, 'counts': counts,
            'types': {k: sum(q['type'] == k for q in questions) for k in ('mcq', 'integer')},
            'items': [{'token': q['id'], 'subject': q['subject'], 'type': q['type']} for q in questions], 'questions': questions,
            'rights_report': rights, 'frozen_at': t, 'test_kind': 'matched', 'version': 1, 'revision': int((prev or {}).get('revision') or 0) + 1,
            'created_at': (prev or {}).get('created_at') or t, **extra}


async def replace_paper(doc):
    """Writes a Matched paper unless students have attempted it (then its questions stay as they are). True when written."""
    if await attempts.find_one({'set_id': doc['id']}, {'_id': 1}):
        return False
    await papers.replace_one({'_id': doc['id']}, doc, upsert=True)
    from . import choice
    choice._frozen.pop(doc['id'], None)
    return True


async def shift_paper(x):
    """The shift's own paper ("Attempt all matched"): every question of ours once. ({card tokens in the paper}, list-only count)."""
    pid = 'matched-' + x['sid']
    prev = await papers.find_one({'id': pid}, {'_id': 0, 'revision': 1, 'created_at': 1, 'items.token': 1})
    ours = x['ours']
    seen, questions = set(), []
    for m in x['mine']:
        if m['card'] in seen or m['subject'] not in SUBJECTS:
            continue
        seen.add(m['card'])
        s, q = ours[m['card']]
        questions.append(copied(q, s, m['token'], len(questions) + 1, m['subject'], {'shift': x['sid'], 'n': m['n'], 'tag': m['tag']}))
    if not questions:
        return set(), 0
    doc = paper_doc(pid, f"Matched paper · {S.R.EXAM_KEY} {x['mine'][0]['shift_name']}", questions,
                    all(bool(ours[c][0].get('rights_report')) for c in seen), {'shift': x['sid']}, prev)
    if await replace_paper(doc):
        return {q['id'] for q in questions}, 0
    kept = {i['token'] for i in (prev or {}).get('items') or []}
    return kept, len({q['id'] for q in questions} - kept)


@router.get('/admin/matched-students')
async def owner_view(u=Depends(owner)):
    """Every shift that counts: what would go to students now, and what has gone; the mocks; Home's card switch."""
    b, got, wait = await passed()
    ours = await ours_of({r['card'] for reals in got.values() for rows in reals.values() for r in rows}, full=False)
    docs = {d['_id']: d async for d in shifts.find({}, {'items': 0, 'pictures': 0})}
    rows = []
    for pid, p in b['papers'].items():
        sid, chosen = shift_id(p), got.get(pid, {})
        d = (docs.get(sid) or {}) if sid else {}
        paper = d.get('paper_id')
        rows.append({'set_id': pid, 'id': sid, 'shift': MP.shift_name(p), 'origin': p.get('origin'), 'title': p.get('title') or '',
                     'asked': p.get('questions'), 'ready': sum(1 for rs in chosen.values() if any(r['card'] in ours for r in rs)),
                     'waiting_day': sum(1 for rs in chosen.values() for r in rs if r['card'] not in ours), 'waiting_pass': wait.get(pid, 0),
                     'published': bool(d.get('published')) and d.get('set_id') == pid, 'other_paper': bool(d) and d.get('set_id') != pid,
                     'updated_at': d.get('updated_at'), 'matched': d.get('matched', 0), 'paper_id': paper, 'notes': d.get('notes') or {},
                     'list_only': d.get('list_only', 0), 'attempts': await attempts.count_documents({'set_id': paper}) if paper else 0})
    rows.sort(key=lambda r: r['id'] or '')
    ms = [mock_row(m) | {'attempts': await attempts.count_documents({'set_id': m['paper_id']})} async for m in mocks.find({}).sort('number', 1)]
    card = (await S.col('students').find_one({'_id': 'card'}) or {}).get('value', STUDENTS)
    return {'shifts': rows, 'mocks': ms, 'card': card, 'published': sum(1 for d in docs.values() if d.get('published'))}


@router.post('/admin/matched-students/shifts/{set_id}/publish')
async def publish_shift(set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$'), u=Depends(owner)):
    try:
        x = await build(set_id)
    except LookupError as e:
        raise HTTPException(404, str(e)) from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    if not x['items']:
        raise HTTPException(422, nl('Is shift mein abhi koi pass ki hui jodi nahi dikh sakti. Pehle Jaanch mein "Pass" kijiye (aur AITS din ka result aane dijiye).'))
    if len(x['items']) > ITEMS:
        raise HTTPException(422, nl(f'Ek shift mein {ITEMS} se zyada matched sawaal nahi ja sakte ({len(x["items"])} hain).'))
    other = await shifts.find_one({'_id': x['sid']}, {'set_id': 1, 'published': 1, 'updated_at': 1})
    if other and other.get('published') and other.get('set_id') != set_id:
        raise HTTPException(409, nl('Is shift ka doosra paper pehle se published hai. Pehle use "Wapas lo" kijiye.'))
    tokens, list_only = await shift_paper(x)
    k = 0
    for it in x['items']:
        for o in it['ours']:
            t = x['mine'][k]['token']
            if t in tokens:
                o['question_id'] = t
            k += 1
    pid = 'matched-' + x['sid'] if tokens else None
    t = stamp((other or {}).get('updated_at'))
    doc = {'set_id': set_id, 'asked': x['asked'], 'updated_at': t, 'paper_id': pid, 'items': x['items'], 'pictures': x['pics'],
           'mine': [{k2: m[k2] for k2 in ('card', 'token', 'subject', 'n', 'tag')} for m in x['mine']], 'matched': len(x['items']), 'engine': 'aits', 'headline': None,
           'published': True, 'published_at': t, 'by': u['id'], 'notes': x['notes'], 'list_only': list_only}
    await shifts.update_one({'_id': x['sid']}, {'$set': doc, '$inc': {'revision': 1}, '$setOnInsert': {'created_at': t}}, upsert=True)
    if pid:
        await papers.update_one({'id': pid}, {'$set': {'open': True}})
    await audit(u['id'], 'Matched shift published', x['sid'], f"{len(x['items'])} matched, paper {pid or '-'}, list only {list_only}")
    forget()
    return {'message': f"Publish ho gaya: {len(x['items'])} matched sawaal. App 2 minute mein le lega.", 'id': x['sid'], 'matched': len(x['items']),
            'paper_id': pid, 'list_only': list_only, 'notes': x['notes'], 'updated_at': t}


@router.post('/admin/matched-students/shifts/{sid}/take-back')
async def take_back_shift(sid: str = Path(pattern=SID), u=Depends(owner)):
    d = await shifts.find_one({'_id': sid}, {'updated_at': 1, 'paper_id': 1, 'published': 1})
    if not d or not d.get('published'):
        raise HTTPException(409, nl('Yeh shift published nahi hai.'))
    t = stamp(d.get('updated_at'))
    await shifts.update_one({'_id': sid}, {'$set': {'published': False, 'updated_at': t, 'taken_back_at': t, 'by': u['id']}, '$inc': {'revision': 1}})
    if d.get('paper_id'):
        await papers.update_one({'id': d['paper_id']}, {'$set': {'open': False}})
    await audit(u['id'], 'Matched shift taken back', sid, 'hidden from students; nothing deleted')
    forget()
    return {'message': nl('Wapas le liya. Students ko ab yeh shift nahi dikhegi; kuch delete nahi hua.'), 'id': sid, 'updated_at': t}


@router.put('/admin/matched-students/card')
async def card_switch(data: CardSwitch, u=Depends(owner)):
    await S.col('students').update_one({'_id': 'card'}, {'$set': {'value': data.value, 'updated_at': now(), 'by': u['id']}}, upsert=True)
    await audit(u['id'], 'Matched Home card switch', data.value, '')
    forget()
    return {'message': f'Home ka card: {data.value}.', 'card': data.value}


# ------------------------------------------------------------------ mocks: several published shifts in one paper

def mock_row(m):
    return {k: m.get(k) for k in ('id', 'number', 'title', 'paper_id', 'shifts', 'counts', 'question_ids', 'minutes', 'updated_at', 'published')}


@router.post('/admin/matched-students/mocks')
async def make_mock(data: NewMock, u=Depends(owner)):
    """A new mock from published shifts, in the order given: each shift's questions of ours by their number, 25 a subject at most,
    75 in all, a question already in another mock left out."""
    if len(set(data.shifts)) != len(data.shifts):
        raise HTTPException(422, nl('Ek shift do baar chuni gayi hai.'))
    docs = {d['_id']: d async for d in shifts.find({'_id': {'$in': data.shifts}, 'published': True}, {'mine': 1, 'paper_id': 1})}
    if len(docs) != len(data.shifts):
        raise HTTPException(422, nl('Mock sirf published shifts se banta hai. List dobara kholiye.'))
    used = {c async for m in mocks.find({}, {'cards': 1}) for c in m.get('cards') or []}
    srcs, rights = {}, True
    async for p in papers.find({'id': {'$in': [d['paper_id'] for d in docs.values() if d.get('paper_id')]}}, {'_id': 0, 'id': 1, 'questions': 1, 'rights_report': 1}):
        srcs.update({q['id']: q for q in p.get('questions') or []})
        rights = rights and bool(p.get('rights_report'))
    picked, cards, counts = [], [], Counter()
    for sid in data.shifts:
        for m in sorted(docs[sid].get('mine') or [], key=lambda m: m.get('n') or 999):
            q = srcs.get(m['token'])
            if not q or m['card'] in used or m['card'] in cards or counts[q['subject']] >= PER_SUBJECT or len(picked) >= MOCK_TOP:
                continue
            c = copy.deepcopy(q)
            c['number'] = len(picked) + 1
            picked.append(c)
            cards.append(m['card'])
            counts[q['subject']] += 1
    if not picked:
        raise HTTPException(422, nl('In shifts mein koi naya matched sawaal nahi bacha (har sawaal ek hi mock mein jaata hai).'))
    order = {s: i for i, s in enumerate(SUBJECTS)}
    pairs = sorted(zip(picked, cards), key=lambda x: (order[x[0]['subject']], x[0]['number']))
    picked = [dict(q, number=i + 1) for i, (q, _) in enumerate(pairs)]
    cards = [c for _, c in pairs]
    number = 1 + max([m.get('number') or 0 async for m in mocks.find({}, {'number': 1})] or [0])
    mid = f'matched-mock-{number:02d}'
    from .choice import rates
    doc = paper_doc(mid, f'Matched Mock {number}', picked, rights, {'mock': mid}, None, per=await rates())
    await papers.insert_one(doc)
    t = stamp(0)
    m = {'_id': mid, 'id': mid, 'number': number, 'title': f'Matched Mock {number}', 'paper_id': mid, 'shifts': data.shifts,
         'counts': {s: counts[s] for s in SUBJECTS}, 'question_ids': [q['id'] for q in picked], 'minutes': doc['rules']['minutes'],
         'updated_at': t, 'published': False, 'cards': cards, 'created_at': t, 'by': u['id']}
    await mocks.insert_one(m)
    await audit(u['id'], 'Matched mock made', mid, f"{len(picked)} questions from {', '.join(data.shifts)}")
    return {'message': f'{m["title"]} ban gaya: {len(picked)} sawaal. Students ko tab dikhega jab aap Publish karenge.', 'mock': mock_row(m)}


async def mock_flag(mid, on, u):
    m = await mocks.find_one({'_id': mid}, {'updated_at': 1, 'published': 1, 'paper_id': 1, 'counts': 1, 'question_ids': 1})
    if not m:
        raise HTTPException(404, 'Mock nahi mila.')
    if bool(m.get('published')) == on:
        raise HTTPException(409, 'Mock pehle se published hai.' if on else 'Mock published nahi hai.')
    total = sum((m.get('counts') or {}).values())
    if on and not (1 <= total <= MOCK_TOP and all(0 <= v <= PER_SUBJECT for v in (m.get('counts') or {}).values())):
        raise HTTPException(422, 'Yeh mock niyam (75 tak, har subject 25 tak) par khara nahi utarta.')
    t = stamp(m.get('updated_at'))
    await mocks.update_one({'_id': mid}, {'$set': {'published': on, 'updated_at': t, 'by': u['id']}})
    await papers.update_one({'id': m['paper_id']}, {'$set': {'open': on}})
    await audit(u['id'], 'Matched mock published' if on else 'Matched mock taken back', mid, 'nothing deleted')
    forget()
    return {'message': 'Publish ho gaya.' if on else 'Wapas le liya; kuch delete nahi hua.', 'id': mid, 'updated_at': t}


@router.post('/admin/matched-students/mocks/{mid}/publish')
async def publish_mock(mid: str = Path(pattern=MOCK_ID), u=Depends(owner)):
    return await mock_flag(mid, True, u)


@router.post('/admin/matched-students/mocks/{mid}/take-back')
async def take_back_mock(mid: str = Path(pattern=MOCK_ID), u=Depends(owner)):
    return await mock_flag(mid, False, u)


# ------------------------------------------------------------------ the public doors (the app's server and the website's page)

async def pointers():
    """{card: [{shift, n, tag}]} of the published shifts, newest shift first, two a card at most (the tags door's `matched`)."""
    hit = _cache.get('ptr')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    out = {}
    async for d in shifts.find({'published': True}, {'mine': 1}).sort('_id', -1):
        for m in d.get('mine') or []:
            got = out.setdefault(m['card'], [])
            if len(got) < 2 and m.get('n'):
                got.append({'shift': d['_id'], 'n': m['n'], 'tag': m['tag']})
    _cache['ptr'] = (time.monotonic() + 30, out)
    return out


@router.get('/matched')
async def matched_list():
    """Only what the owner published: shifts (newest first, 200 at most) and mocks; and Home's card switch."""
    hit = _cache.get('list')
    if not hit or hit[0] < time.monotonic():
        rows = [{'id': d['_id'], 'updated_at': d.get('updated_at'), 'asked': d.get('asked'), 'matched': d.get('matched', 0),
                 'paper_id': d.get('paper_id') or '', 'subjects': dict(Counter(it['subject'] for it in d.get('items') or [] if it.get('subject'))),
                 **({'headline': d['headline']} if d.get('headline') else {}), **({'origin': d['origin']} if d.get('origin') else {})}
                async for d in shifts.find({'published': True}, {'updated_at': 1, 'asked': 1, 'matched': 1, 'paper_id': 1, 'items.subject': 1, 'headline': 1, 'origin': 1}).sort('_id', -1).limit(200)]
        ms = [mock_row(m) async for m in mocks.find({'published': True}).sort('number', 1)]
        card = (await S.col('students').find_one({'_id': 'card'}) or {}).get('value', STUDENTS)
        if card == 'off' and STUDENTS == 'off':   # NeetLive: Off means nothing of Matched reaches students
            rows, ms = [], []
        hit = (time.monotonic() + 15, {'shifts': rows, 'mocks': [{k: v for k, v in m.items() if k != 'published'} for m in ms], 'card': card})
        _cache['list'] = hit
    return hit[1]


@router.get('/matched/{sid}')
async def matched_shift(sid: str = Path(pattern=SID)):
    if STUDENTS == 'off' and (await S.col('students').find_one({'_id': 'card'}) or {}).get('value', STUDENTS) == 'off':
        raise HTTPException(404, 'Yeh abhi Matched mein nahi hai.')
    d = await shifts.find_one({'_id': sid, 'published': True}, {'asked': 1, 'updated_at': 1, 'paper_id': 1, 'items': 1, 'headline': 1, 'engine': 1, 'origin': 1, 'sections': 1})
    if not d:
        raise HTTPException(404, nl(f"Yeh {'paper' if mcq_only() else 'shift'} abhi Matched mein nahi hai."))   # NEET: one paper, no shifts
    return {'id': sid, **({'asked': d['asked']} if d.get('asked') else {}), 'updated_at': d['updated_at'],
            **({'paper_id': d['paper_id']} if d.get('paper_id') else {}), **({'headline': d['headline'], 'engine': d.get('engine')} if d.get('headline') else {}),
            **({'origin': d['origin']} if d.get('origin') else {}), **({'sections': d['sections']} if d.get('sections') else {}),
            'items': d.get('items') or []}


@router.get('/media/matched/{sid}/{token}')
async def matched_picture(sid: str = Path(pattern=SID), token: str = Path(pattern=r'^[0-9a-f]{32}$')):
    """A picture of a published shift: public, no sign-in, the same link while the shift stands."""
    d = await shifts.find_one({'_id': sid, 'published': True}, {f'pictures.{token}': 1})
    ref = ((d or {}).get('pictures') or {}).get(token)
    if not ref:
        raise HTTPException(404, 'Picture not found.')
    from tejas_storage import StorageError
    from .canonical import CanonicalIntegrityError
    try:
        got = await picture_bytes(ref)
    except StorageError:
        raise HTTPException(503, 'Picture abhi load nahi hui. Dobara try karo.') from None
    except (ValueError, KeyError, CanonicalIntegrityError):
        raise HTTPException(404, 'Picture not found.') from None
    if not got:
        raise HTTPException(404, 'Picture not found.')
    kind = 'image/webp' if got[:4] == b'RIFF' else 'image/png'
    return Response(got, media_type=kind, headers={'Cache-Control': 'public, max-age=86400, s-maxage=86400',
                                                   'Access-Control-Allow-Origin': '*', 'Cross-Origin-Resource-Policy': 'cross-origin'})
