"""TEST-ONLY: Run Your Institute stage 2 pocket 2 (JeeLive's questions for coaching) in a disposable DB, storage in memory.
Run: cd /app/backend && python tests/institute_s2_bank_iso.py   (MONGO_URL/DB_NAME untouched; the test DB is dropped at the end).
The JeeLive sources are fixtures in the test DB: All India sets (yesterday / today / tomorrow / draft), and stand-ins for Student Choice's
chapter pool, High Chance and Score 200 (their own rules are tested in their own suites; here only how coaching uses them)."""
import asyncio, copy, hashlib, json, sys, time, uuid
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_p1_iso as P  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from institute_p1_iso import H, body, check  # noqa: E402
from institute_p3_iso import user  # noqa: E402
from institute_p7_iso import upload  # noqa: E402
import institute_p8b_kit as K  # noqa: E402
from tejas import choice, high_chance, institute, levels, t200_papers  # noqa: E402
from tejas.db import db as TD, sets  # noqa: E402
from tejas.institute import inst_bank as B, inst_papers as PA, inst_store as S  # noqa: E402


def ist(days=0):
    return time.strftime('%Y-%m-%d', time.gmtime(time.time() + 19800 + days * 86400))


def fixture_questions(raw, tag, subjects=('Physics',)):
    out = []
    for i, q in enumerate(raw):
        c = {k: copy.deepcopy(v) for k, v in q.items() if k not in ('flag', 'pdf', 'pdf_labels', 'input')}
        c.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}:{i}')), subject=subjects[i % len(subjects)], approved=True, disposition='standard')
        out.append(c)
    return out


async def aits_set(sid, title, day, qs, status='published'):
    await sets.insert_one({'id': sid, 'title': title, 'series_id': 'aits-test', 'series_date': day, 'status': status, 'test_kind': 'mock',
                           'exam': 'JEE Main', 'questions': qs})


def digest(doc):
    return hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    await institute.indexes()
    own = await P.staff('owner', 'own')
    await P.mode(own, 'all')
    a, _, _ = await user()
    (t, t_id, t_ph), (t2, _, t2_ph), (s1, _, _), (x, _, _), (m, _, _) = [await user() for _ in range(5)]
    iid = body(await a.post('/api/institutes', json={'name': 'Bank Classes', 'city': 'Kota', 'exams': ['JEE Main']}))['id']
    su, pe, pa, rel, dv, bk = (f'/api/institutes/{iid}/{p}' for p in ('setup', 'people', 'papers', 'releases', 'drive', 'bank'))
    course = body(await a.post(su + '/courses', json={'name': 'JEE 2027'}))['item']
    mb = body(await a.post(su + '/batches', json={'name': 'Morning', 'course_id': course['id']}))['item']
    eb = body(await a.post(su + '/batches', json={'name': 'Evening', 'course_id': course['id']}))['item']
    for ph, c in ((t_ph, t), (t2_ph, t2)):
        await a.post(pe + '/staff', json={'phone': ph, 'role': 'teacher'}); await c.get('/api/institutes/mine')
    await s1.post('/api/institutes/join', json={'code': mb['code']})
    phy = body(await a.post(su + '/subjects', json={'name': 'Physics'}))['item']
    await a.put(su + '/assignments', json={'batch_id': mb['id'], 'subject_id': phy['id'], 'teacher_ids': [t_id]})
    # ---- fixture pictures: JeeLive's own reader cuts a typed PDF (in a throwaway institute), then the cut questions become JeeLive sets
    mid = body(await m.post('/api/institutes', json={'name': 'Fixture Maker', 'city': 'Pune', 'exams': ['JEE Main']}))['id']
    fp = body(await m.post(f'/api/institutes/{mid}/papers', json={'title': 'fixture', 'subject': 'Physics'}))['item']['id']
    f_pdf = await upload(m, f'/api/institutes/{mid}/drive', 'fixture.pdf', K.paper())
    await m.post(f'/api/institutes/{mid}/papers/{fp}/pdf', json={'question_file': f_pdf, 'subject': 'Physics'})
    raw = (await PA.papers.find_one({'id': fp}))['questions']
    check('fixture: 4 cut questions to build JeeLive sets from', len(raw) == 4 and all(q.get('c_refs') for q in raw), len(raw))
    past = fixture_questions(raw, 'aits-past', ('Physics', 'Chemistry'))
    await aits_set('aits-past', 'AITS Mock 1', ist(-1), past)
    await aits_set('aits-today', 'AITS Mock 2', ist(0), fixture_questions(raw, 'aits-today'))
    await aits_set('aits-future', 'AITS Mock 3', ist(1), fixture_questions(raw, 'aits-future'))
    await aits_set('aits-draft', 'AITS Mock 0', ist(-3), fixture_questions(raw, 'aits-draft'), status='draft')
    chap = fixture_questions(raw, 'chapter-kin')
    await sets.insert_one({'id': 'chap-kin', 'title': 'Kinematics', 'status': 'published', 'test_kind': 'chapter', 'exam': 'JEE Main', 'questions': chap})
    before = digest(await sets.find_one({'id': 'aits-past'}, {'_id': 0}))

    async def fake_pool():
        return {'chapters': {'chap-kin': {'title': 'Kinematics', 'order': 1, 'subject': 'Physics'}},
                'questions': {q['id']: {'set_id': 'chap-kin', 'question_id': q['id'], 'subject': 'Physics', 'type': q['type'], 'number': i + 1}
                              for i, q in enumerate(chap)}}
    hc_item = {'id': 'hc-1', 'subject': 'Physics', 'chapter': 'Laws of Motion', 'level': 'hard', 'position': 1, 'question': copy.deepcopy(chap[1])}
    await TD.tejas_hc_items.insert_one(dict(hc_item))
    await TD.tejas_hc_items.insert_one({**copy.deepcopy(hc_item), 'id': 'hc-2', 'removed': True})

    async def fake_hc_state():
        return {'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}, 'count': {}, 'revision': 1}
    t_item = {'qid': 's200-q1', 'mock': 'BL01', 'subject': 'Chemistry', 'format': 'integer', 'alloc': 'Mole Concept', 'pos': 7, 'level': 'Medium'}

    async def fake_live(series):
        return ['BL01'] if series == 'bloodline' else []

    async def fake_t200_pool(series):
        return [dict(t_item), {**t_item, 'qid': 's200-q2', 'mock': 'BL09'}] if series == 'bloodline' else []

    async def fake_items_of(series, ids):
        return [dict(t_item)] if ids == ['s200-q1'] else []

    def fake_question(it, n):
        return {**copy.deepcopy(raw[3]), 'id': 's200w-' + it['qid'], 'subject': 'Chemistry', 'type': 'integer', 'answer': '60'}

    async def fake_lv_state():
        return {'aits': False, 'chapters': True, 'high_chance': True, 'tags': False, 'shift': False, 'mark': 'x'}

    async def fake_lookup(ids):
        return {chap[0]['id']: ('easy', 'card', 'chapter'), chap[2]['id']: ('hard', 'card', 'chapter'), past[0]['id']: ('hard', 'card', 'paper')}
    real = (choice.pool, high_chance.state, t200_papers.live_refs, t200_papers.pool, t200_papers.items_of, t200_papers.question, levels.state, levels.lookup)
    (choice.pool, high_chance.state, t200_papers.live_refs, t200_papers.pool, t200_papers.items_of, t200_papers.question, levels.state, levels.lookup) = (
        fake_pool, fake_hc_state, fake_live, fake_t200_pool, fake_items_of, fake_question, fake_lv_state, fake_lookup)
    try:
        await bank_checks(locals())
    finally:
        (choice.pool, high_chance.state, t200_papers.live_refs, t200_papers.pool, t200_papers.items_of, t200_papers.question, levels.state, levels.lookup) = real
    check('the JeeLive source set is unchanged after coaching used it', digest(await sets.find_one({'id': 'aits-past'}, {'_id': 0})) == before)


async def bank_checks(v):
    own, a, t, t2, s1, x = (v[k] for k in ('own', 'a', 't', 't2', 's1', 'x'))
    iid, pa, rel, bk, mb, eb, past, chap = (v[k] for k in ('iid', 'pa', 'rel', 'bk', 'mb', 'eb', 'past', 'chap'))
    # ---- the switch
    r = await t.get(bk)
    check("JeeLive's questions Off by default: 404 with a plain note", r.status_code == 404 and 'not open yet' in r.text, r.text[:160])
    check('institute shows the part Off', body(await a.get(f'/api/institutes/{iid}'))['parts'] == {k: False for k in S.PARTS})
    check('an institute owner cannot turn a part On (403)', (await a.put('/api/admin/institutes/parts', json={'part': 'bank', 'on': True})).status_code == 403)
    check('an unknown part is refused (422)', (await own.put('/api/admin/institutes/parts', json={'part': 'video', 'on': True})).status_code == 422)
    r = await own.put('/api/admin/institutes/parts', json={'part': 'bank', 'on': True})
    check('Super Admin turns it On', r.status_code == 200 and body(r)['settings']['parts']['bank'] is True and 'On' in body(r)['message'], r.text[:200])
    S._settings.update(at=-1e9)
    check('institute now shows the part On, the rest still Off', body(await a.get(f'/api/institutes/{iid}'))['parts'] == {**{k: False for k in S.PARTS}, 'bank': True})
    # ---- who
    check('student cannot browse (403)', (await s1.get(bk)).status_code == 403)
    check('outsider sees nothing (404)', (await x.get(bk)).status_code == 404)
    o = body(await t.get(bk))
    src = {s['id']: s for s in o['sources']}
    check('sources: chapter tests 4, AITS 4 (yesterday only), High Chance 1, Bloodline 1, Wing Fire 0',
          [src[k]['count'] for k in ('chapters', 'aits', 'high_chance', 'bloodline', 'wingfire')] == [4, 4, 1, 1, 0], {k: s['count'] for k, s in src.items()})
    check("AITS: only yesterday's paper is listed (today, tomorrow and draft hidden)", [u['title'] for u in src['aits']['units']] == [f'AITS Mock 1 · {ist(-1)}'], src['aits']['units'])
    check('AITS subjects counted', src['aits']['subjects'] == {'Physics': 2, 'Chemistry': 2, 'Mathematics': 0}, src['aits']['subjects'])
    check('levels only where the owner shows them (chapters yes, AITS no)', src['chapters']['levels'] and not src['aits']['levels'] and src['high_chance']['levels'])
    check('batches and the daily count (0 of 50)', {b['name'] for b in o['batches']} == {'Morning', 'Evening'} and o['today'] == {'papers': 0, 'cap': 50}, o['today'])
    lst = body(await t.get(bk + '/questions', params={'source': 'aits'}))
    check('AITS list: 4 questions with pictures and a solution note', lst['total'] == 4 and all(i['pictures'] >= 1 for i in lst['items']), lst['total'])
    hidden = B.token_of('aits', 'aits-today', (await sets.find_one({'id': 'aits-today'}))['questions'][0]['id'])
    check("today's paper picture is not served (404)", (await t.get(f'{bk}/pictures/{hidden}/0')).status_code == 404)
    tok = lst['items'][0]['token']
    ph = await t.get(f'{bk}/pictures/{tok}/0')
    check('teacher sees a JeeLive question picture', ph.status_code == 200 and ph.headers['content-type'].startswith('image/'), ph.status_code)
    check('student cannot open bank pictures (403)', (await s1.get(f'{bk}/pictures/{tok}/0')).status_code == 403)
    check('a bad picture token is refused (422)', (await t.get(f'{bk}/pictures/nothex/0')).status_code == 422)
    r = body(await t.get(bk + '/questions', params={'source': 'aits', 'subject': 'Chemistry'}))
    check('subject filter: Chemistry only', r['total'] == 2 and {i['subject'] for i in r['items']} == {'Chemistry'})
    r = body(await t.get(bk + '/questions', params={'source': 'chapters', 'type': 'integer'}))
    check('type filter: numerical only', r['total'] == 1 and r['items'][0]['type'] == 'integer', r['total'])
    r = body(await t.get(bk + '/questions', params={'source': 'chapters', 'level': 'hard'}))
    check('level filter: hard only', r['total'] == 1 and r['items'][0]['level'] == 'hard', r)
    r = body(await t.get(bk + '/questions', params={'source': 'high_chance'}))
    check('High Chance: only the item not removed, with its level', r['total'] == 1 and r['items'][0]['level'] == 'hard' and r['items'][0]['unit'] == 'Laws of Motion', r)
    r = body(await t.get(bk + '/questions', params={'source': 'bloodline'}))
    check('Score 200: only the live mock, its chapter and level', r['total'] == 1 and r['items'][0]['unit'] == 'Mole Concept' and r['items'][0]['level'] == 'medium', r)
    check('a bad source is refused (422)', (await t.get(bk + '/questions', params={'source': 'pyq'})).status_code == 422)
    # ---- adding to a paper
    pid = body(await t.post(pa, json={'title': 'Mixed DPP', 'subject': 'Physics'}))['item']['id']
    p2 = body(await t2.post(pa, json={'title': 'Other teacher', 'subject': 'Physics'}))['item']['id']
    ch = body(await t.get(bk + '/questions', params={'source': 'chapters'}))['items']
    hc = body(await t.get(bk + '/questions', params={'source': 'high_chance'}))['items']
    bl = body(await t.get(bk + '/questions', params={'source': 'bloodline'}))['items']
    pick = [lst['items'][0]['token'], ch[0]['token'], ch[3]['token'], hc[0]['token'], bl[0]['token']]
    check("another teacher's paper: refused (403)", (await t.post(f'{pa}/{p2}/bank', json={'tokens': pick, 'revision': 1})).status_code == 403)
    check('student cannot add (403)', (await s1.post(f'{pa}/{pid}/bank', json={'tokens': pick, 'revision': 1})).status_code == 403)
    check('unknown question refused (409), nothing counted', (await t.post(f'{pa}/{pid}/bank', json={'tokens': ['0' * 24], 'revision': 1})).status_code == 409
          and body(await t.get(bk))['today']['papers'] == 0)
    r = await t.post(f'{pa}/{pid}/bank', json={'tokens': pick, 'revision': 1})
    check('5 JeeLive questions added from four sources', r.status_code == 200 and body(r)['added'] == 5, r.text[:200])
    check('one paper counted for today', body(await t.get(bk))['today']['papers'] == 1)
    r = await t.post(f'{pa}/{pid}/bank', json={'tokens': pick[:2], 'revision': body(r)['revision']})
    check('adding the same again: nothing added, said plainly', r.status_code == 200 and body(r)['added'] == 0 and 'already' in body(r)['message'], r.text[:200])
    d = body(await t.get(f'{pa}/{pid}'))
    qs = d['questions']
    check('paper has 5, numbered 1-5, ready to give', [q['number'] for q in qs] == [1, 2, 3, 4, 5] and d['problems'] == [], d['problems'])
    check('each shows where it came from', [q['jeelive']['source'] for q in qs] == ['aits', 'chapters', 'chapters', 'high_chance', 'bloodline'])
    check('no JeeLive file ids reach the editor', all(q['images'] == [] and q['pictures'] == [] for q in qs))
    check('keys come along (B, B, 60, B, 60)', [q['answer'] for q in qs] == ['B', 'B', '60', 'B', '60'], [q['answer'] for q in qs])
    stored = (await PA.papers.find_one({'id': pid}))['questions']
    check('copies get new ids; the origin is noted', all(q['id'] != q['jeelive']['question_id'] for q in stored) and stored[1]['jeelive']['question_id'] == chap[0]['id'])
    pp = await t.get(f"{pa}/{pid}/questions/{qs[0]['id']}/jeelive/0")
    check('editor picture of a JeeLive question loads', pp.status_code == 200 and pp.headers['content-type'].startswith('image/'), pp.status_code)
    rev = d['revision']
    mcq = {'subject': 'Physics', 'type': 'mcq', 'text': 'changed', 'answer': 'A', 'options': [{'text': w} for w in 'abcd'], 'id': qs[0]['id'], 'revision': rev}
    check('JeeLive question cannot be rewritten (422)', (await t.post(f'{pa}/{pid}/questions', json=mcq)).status_code == 422)
    check('JeeLive key cannot be changed (422)', (await t.post(f"{pa}/{pid}/questions/{qs[0]['id']}/fix", json={'answer': 'A', 'revision': rev})).status_code == 422)
    r = await t.post(f"{pa}/{pid}/questions/{qs[4]['id']}/move", json={'to': 1, 'revision': rev})
    check('JeeLive question can be moved', r.status_code == 200 and body(await t.get(f'{pa}/{pid}'))['questions'][0]['jeelive']['source'] == 'bloodline', r.text[:200])
    # ---- daily papers limit
    r = await own.put(f'/api/admin/institutes/{iid}/limits', json={'bank_papers_day': 1})
    check('Super Admin sets 1 paper a day for this coaching', r.status_code == 200 and body(r)['limits']['bank_papers_day'] == 1, r.text[:200])
    p3 = body(await t.post(pa, json={'title': 'Second DPP', 'subject': 'Physics'}))['item']['id']
    r = await t.post(f'{pa}/{p3}/bank', json={'tokens': [ch[1]['token']], 'revision': 1})
    check('second paper today: refused (429) with a plain note', r.status_code == 429 and 'today' in r.text, r.text[:200])
    rv = body(await t.get(f'{pa}/{pid}'))['revision']
    r = await t.post(f'{pa}/{pid}/bank', json={'tokens': [ch[1]['token']], 'revision': rv})
    check('the paper already started today can still take more', r.status_code == 200 and body(r)['added'] == 1, r.text[:200])
    check('still 1 paper today', body(await t.get(bk))['today']['papers'] == 1)
    r = await t.post(f'{pa}/{pid}/bank', json={'tokens': [ch[2]['token']], 'revision': rv})
    check('stale revision refused (409), no extra count', r.status_code == 409 and body(await t.get(bk))['today']['papers'] == 1)
    await own.put(f'/api/admin/institutes/{iid}/limits', json={'use_default': ['bank_papers_day']})
    # ---- given to Morning; marked as given; the student plays it
    d = body(await t.get(f'{pa}/{pid}'))
    r = await t.post(rel, json={'kind': 'dpp', 'title': 'Mixed DPP', 'batch_ids': [mb['id']], 'paper_id': pid, 'due_at': int(time.time()) + 7200})
    check('paper with JeeLive questions given as a DPP', r.status_code == 200, r.text[:200])
    rid = body(r)['item']['id']
    r = body(await t.get(bk + '/questions', params={'source': 'chapters'}))
    given = {i['token']: i['given_to'] for i in r['items']}
    check('chapter list marks what Morning was given', given[ch[0]['token']] == ['Morning'] and given[ch[2]['token']] == [], given)
    r = body(await t.get(bk + '/questions', params={'source': 'chapters', 'batch': mb['id'], 'fresh': 'true'}))
    check('"not yet given to Morning" hides the given ones', {i['token'] for i in r['items']} == {ch[2]['token']}, [i['token'] for i in r['items']])
    r = body(await t.get(bk + '/questions', params={'source': 'chapters', 'batch': eb['id'], 'fresh': 'true'}))
    check('"not yet given to Evening" shows all 4', r['total'] == 4)
    st = await s1.post(f'/api/sets/{rid}/start', json={'start_key': uuid.uuid4().hex})
    at = body(st)
    check('student starts it: 6 questions with pictures', st.status_code == 200 and len(at['questions']) == 6 and all(q.get('asset_count') for q in at['questions']), st.text[:300])
    check('the student never sees JeeLive origin notes', 'jeelive' not in st.text and 'aits-past' not in st.text and 'chap-kin' not in st.text)
    a1 = await s1.get(f"/api/attempts/{at['id']}/questions/{at['questions'][0]['id']}/asset/question/0")
    check('student loads a JeeLive picture in the player', a1.status_code == 200, a1.status_code)
    doc = await TD.tejas_inst_releases.find_one({'id': rid})
    right = {q['id']: q['answer'] for q in doc['questions']}
    for q in at['questions']:
        await s1.put(f"/api/attempts/{at['id']}/answers/{q['id']}", json={'value': right[q['id']], 'revision': 1, 'request_id': uuid.uuid4().hex})
    sub = await s1.post(f"/api/attempts/{at['id']}/submit", json={'manual': True})
    res = body(await s1.get(f"/api/attempts/{at['id']}/results"))
    check('all six right: 24 marks', sub.status_code in (200, 202) and res.get('summary', {}).get('score') == 24, res.get('summary'))
    # ---- the day passes for today's All India paper
    await sets.update_one({'id': 'aits-today'}, {'$set': {'series_date': ist(-1)}})
    B.forget()
    check("after its day, Mock 2 joins the list", len(body(await t.get(bk))['sources'][1]['units']) == 2)
    await sets.update_one({'id': 'aits-today'}, {'$set': {'series_date': ist(0)}})
    B.forget()
    await build_checks(v, ch)
    await print_checks(v, pid)
    # ---- switch Off again: browsing and adding stop, papers and given work stay
    await own.put('/api/admin/institutes/parts', json={'part': 'bank', 'on': False})
    S._settings.update(at=-1e9)
    check('Off again: browsing refused (404)', (await t.get(bk)).status_code == 404)
    check('Off again: adding refused (404)', (await t.post(f'{pa}/{pid}/bank', json={'tokens': [ch[2]['token']], 'revision': 1})).status_code == 404)
    check('Off again: the paper still opens with its JeeLive questions', len(body(await t.get(f'{pa}/{pid}'))['questions']) == 6)
    check('Off again: no builder summary, no random draw', body(await t.get(f'{pa}/{pid}'))['plan'] is None
          and (await t.post(f'{pa}/{pid}/bank/draw', json={'source': 'aits', 'rules': [{'count': 1}], 'revision': 1})).status_code == 404)
    check('Off again: the student still reads the result', (await s1.get(f"/api/attempts/{at['id']}/results")).status_code == 200)


async def print_checks(v, pid):
    own, a, t, s1, x, pa, iid = (v[k] for k in ('own', 'a', 't', 's1', 'x', 'pa', 'iid'))
    built = (await PA.papers.find_one({'institute_id': iid, 'title': 'Built DPP'}))['id']
    out = Path('/root/p2/print'); out.mkdir(parents=True, exist_ok=True)
    url = lambda p, w: f'{pa}/{p}/print/{w}'  # noqa: E731
    check('printing Off by default (404)', (await t.get(url(pid, 'questions'))).status_code == 404)
    r = await own.put('/api/admin/institutes/parts', json={'part': 'print', 'on': True})
    S._settings.update(at=-1e9)
    check('Super Admin turns printing On', r.status_code == 200 and body(r)['settings']['parts']['print'] is True)
    lg = await a.post(f'/api/institutes/{iid}/logo', files={'file': ('logo.png', P.png((240, 240), (20, 20, 20)), 'image/png')})
    check('owner adds a logo', lg.status_code == 200, lg.text[:200])
    check('student cannot print (403)', (await s1.get(url(pid, 'key'))).status_code == 403)
    check('outsider cannot print (404)', (await x.get(url(pid, 'key'))).status_code == 404)
    check('unknown print kind refused (422)', (await t.get(url(pid, 'omr'))).status_code == 422)
    empty = body(await t.post(pa, json={'title': 'Empty', 'subject': 'Physics'}))['item']['id']
    check('empty paper: nothing to print (409)', (await t.get(url(empty, 'questions'))).status_code == 409)
    texts = {}
    for p, tag in ((pid, 'mixed'), (built, 'built')):
        for w in ('questions', 'key', 'solutions'):
            r = await t.get(url(p, w))
            ok = r.status_code == 200 and r.headers['content-type'] == 'application/pdf' and r.content[:4] == b'%PDF'
            check(f'{tag} {w}: a PDF downloads', ok and 'attachment' in r.headers.get('content-disposition', ''), (r.status_code, r.text[:160] if not ok else ''))
            if ok:
                (out / f'{tag}-{w}.pdf').write_bytes(r.content)
                doc = fitz.open(stream=r.content, filetype='pdf')
                texts[tag, w] = (len(doc), ' '.join(' '.join(pg.get_text().split()) for pg in doc), sum(len(pg.get_images()) for pg in doc))
                doc.close()
    n, words, imgs = texts.get(('mixed', 'questions'), (0, '', 0))
    check('question paper: institute name, name and roll lines, JeeLive footer, Q1-Q6', 'Bank Classes' in words and 'Roll no' in words
          and 'Questions from JeeLive.ai' in words and all(f'Q{i}.' in words for i in range(1, 7)) and f'Page 1 of {n}' in words, words[:300])
    check('question paper: logo and every question picture (6 + logo)', imgs >= 7, imgs)
    check('question paper has no keys or solutions', 'Answer:' not in words and 'Answer key' not in words)
    _, kw, _ = texts.get(('mixed', 'key'), (0, '', 0))
    check('answer key lists every number with its answer', all(f'{i}.' in kw for i in range(1, 7)) and ' 60' in kw and 'Answer key' in kw, kw[:300])
    _, sw, _ = texts.get(('built', 'solutions'), (0, '', 0))
    check('solutions: each question with its answer (own one too)', sw.count('Answer:') == 6 and 'Answer: 1' in sw, sw[:300])
    _, bq, _ = texts.get(('built', 'questions'), (0, '', 0))
    check('own typed question prints its words', 'moles in 18 g of water' in bq, bq[:300])
    own_only = body(await t.post(pa, json={'title': 'Own only', 'subject': 'Chemistry'}))['item']['id']
    await t.post(f'{pa}/{own_only}/questions', json={'subject': 'Chemistry', 'type': 'mcq', 'text': 'Which is a noble gas?', 'answer': 'C',
                                                     'options': [{'text': w} for w in ('N2', 'O2', 'Ar', 'Cl2')], 'revision': 1})
    r = await t.get(url(own_only, 'questions'))
    doc = fitz.open(stream=r.content, filetype='pdf'); ow = ' '.join(' '.join(pg.get_text().split()) for pg in doc); doc.close()
    (out / 'own-questions.pdf').write_bytes(r.content)
    check('own-only paper: options print, no JeeLive footer', r.status_code == 200 and '(C) Ar' in ow and 'JeeLive' not in ow, ow[:300])


async def build_checks(v, ch):
    t, t2, s1, pa, mb = (v[k] for k in ('t', 't2', 's1', 'pa', 'mb'))
    pid = body(await t.post(pa, json={'title': 'Built DPP', 'subject': 'Physics'}))['item']['id']
    own_q = {'subject': 'Chemistry', 'type': 'integer', 'text': 'Own question: moles in 18 g of water?', 'answer': '1', 'options': [], 'revision': 1}
    r = await t.post(f'{pa}/{pid}/questions', json=own_q)
    check('builder: teacher starts with one own Chemistry question', r.status_code == 200, r.text[:200])
    rev = body(r)['revision']
    draw = lambda rules, **kw: t.post(f'{pa}/{pid}/bank/draw', json={'source': 'aits', 'rules': rules, 'revision': rev, **kw})  # noqa: E731
    check('draw: 0 questions refused (422)', (await draw([{'subject': 'Physics', 'count': 0}])).status_code == 422)
    check('draw: more than 100 at once refused (422)', (await draw([{'subject': 'Physics', 'count': 60}, {'subject': 'Chemistry', 'count': 60}])).status_code == 422)
    check('draw: a chapter of another source refused (409)', (await draw([{'unit': 'ch:chap-kin', 'count': 1}])).status_code == 409)
    check("draw: another teacher's paper refused (403)", (await t2.post(f'{pa}/{pid}/bank/draw', json={'source': 'aits', 'rules': [{'count': 1}], 'revision': rev})).status_code == 403)
    check('draw: student refused (403)', (await s1.post(f'{pa}/{pid}/bank/draw', json={'source': 'aits', 'rules': [{'count': 1}], 'revision': rev})).status_code == 403)
    r = await draw([{'subject': 'Physics', 'count': 2}, {'subject': 'Chemistry', 'count': 5}])
    d = body(r)
    check('draw by subject: 2 Physics + only 2 Chemistry left, said plainly', r.status_code == 200 and d['added'] == 4 and d['short'] == ['Chemistry: 2 of 5']
          and 'Not enough left for Chemistry: 2 of 5' in d['message'], r.text[:300])
    rev = d['revision']
    p = body(await t.get(f'{pa}/{pid}'))
    check('drawn questions come after own ones, Physics first', [(q['subject'], bool(q.get('jeelive'))) for q in p['questions']] == [
        ('Chemistry', False), ('Physics', True), ('Physics', True), ('Chemistry', True), ('Chemistry', True)], [(q['subject'], bool(q.get('jeelive'))) for q in p['questions']])
    check('draw again: nothing left in that paper (409)', (await draw([{'subject': 'Physics', 'count': 1}])).status_code == 409)
    r = await t.post(f'{pa}/{pid}/bank/draw', json={'source': 'chapters', 'rules': [{'unit': 'ch:chap-kin', 'count': 2}], 'batch': mb['id'], 'revision': rev})
    d = body(r)
    stored = (await PA.papers.find_one({'id': pid}))['questions']
    check('draw by chapter, not yet given to Morning: only the 1 fresh one', r.status_code == 200 and d['added'] == 1 and d['short'] == ['Kinematics: 1 of 2']
          and stored[-1]['jeelive']['t'] == ch[2]['token'], r.text[:300])
    rev = d['revision']
    check('draw with type filter that nothing matches (409)', (await t.post(f'{pa}/{pid}/bank/draw', json={'source': 'high_chance', 'rules': [{'count': 1}], 'type': 'integer', 'revision': rev})).status_code == 409)
    plan = body(await t.get(f'{pa}/{pid}'))['plan']
    check('summary: Chemistry 3 (2 JeeLive), Physics 3 (all JeeLive)', {s['subject']: (s['count'], s['jeelive']) for s in plan['subjects']} == {'Chemistry': (3, 2), 'Physics': (3, 3)}, plan)
    check('suggested time: 3 x 2.4 + 3 x 1.6 = 12 minutes', plan['minutes'] == 12 and plan['per_question']['Mathematics'] == 3.2, plan['minutes'])
    r = await t.post(f'{pa}/{pid}/arrange', json={'order': ['Physics', 'Chemistry'], 'revision': rev})
    p = body(await t.get(f'{pa}/{pid}'))
    check('arrange: Physics first, each subject keeps its own order', r.status_code == 200 and [q['subject'] for q in p['questions']] == ['Physics'] * 3 + ['Chemistry'] * 3
          and not p['questions'][3].get('jeelive') and [q['number'] for q in p['questions']] == [1, 2, 3, 4, 5, 6], r.text[:200])
    r = await t.post(f'{pa}/{pid}/arrange', json={'order': ['Physics', 'Chemistry'], 'revision': p['revision']})
    check('arrange again: already in this order, nothing saved', r.status_code == 200 and 'already' in body(r)['message'] and body(r)['revision'] == p['revision'])
    check('arrange with an old revision refused (409)', (await t.post(f'{pa}/{pid}/arrange', json={'order': ['Chemistry'], 'revision': rev})).status_code == 409)
    check("arrange another teacher's paper refused (403)", (await t2.post(f'{pa}/{pid}/arrange', json={'order': ['Chemistry'], 'revision': p['revision']})).status_code == 403)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        if H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB:  # only this run's disposable test database
            await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in P.RESULTS if not r[1]]
        print(f'TOTAL {len(P.RESULTS)} PASS {len(P.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
