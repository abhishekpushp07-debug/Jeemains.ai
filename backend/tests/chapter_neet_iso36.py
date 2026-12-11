"""TEST-ONLY Phase 36a (REQ-317..322, JRN-292..294, 297, and the switch for 295/296): chapter-wise TEST NEET books for Botany, Zoology,
Physics and Chemistry through ChapterSplit (split, rename to the 82 names, pick the subject, mark starts), chapter tests under
Chapter-wise Tests with the Phase 28 minutes, an unknown chapter held and a wrong chapter fixed, Draft → Live and the Library,
the Chapter-wise switch Off by default (students see nothing new) and On in TEST, the chapter-book records, the sealed organiser
worker, and the time per split. Disposable DB; storage mocked in memory; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/chapter_neet_iso36.py   (drops only its own disposable database)
P36_MEASURE=1 writes the time per split to memory/neetlive/SPLIT_MEASURE_P36.json.
"""
import asyncio, hashlib, json, os, subprocess, sys, tempfile, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, put_part, drain, client  # noqa: E402
from chapter_pdf_maker36 import make, BOOKS, PER  # noqa: E402
from tejas import structure, sandbox, exam_site  # noqa: E402
from tejas.chapter_time import chapter_minutes  # noqa: E402

OUT, DB, SEC = {'split_secs': {}}, H.TDB, 'neet-ug:chapters'
MEASURE = Path('/app/memory/neetlive/SPLIT_MEASURE_P36.json') if os.environ.get('P36_MEASURE') == '1' else Path('/root/p2/split_measure_last.json')
RATES = {'Physics': 1.4, 'Chemistry': 1.0, 'Botany': 0.8, 'Zoology': 0.8}


async def send(own, raw, title):
    r = await own.post('/api/admin/books', json={'filename': title + '.pdf', 'title': title, 'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(raw),
                                                'rights_confirmed': True, 'section_id': SEC})
    b = r.json(); ch = b['chunk_size']
    for n in range(-(-len(raw) // ch)):
        await put_part(own, b['id'], n, raw[n * ch:(n + 1) * ch])
    t = time.perf_counter(); await own.post(f"/api/admin/books/{b['id']}/complete"); await drain(600)
    return b['id'], time.perf_counter() - t


async def mocks(bid):
    return await DB.tejas_book_mocks.find({'book_id': bid}).sort('order', 1).to_list(100)


async def status(own, kind, id, to, **kw):
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': kind, 'id': id}], 'to': to, **kw}); await drain(400); return r


async def types(own):
    return {i['id']: i for i in (await own.get(f'/api/admin/master/types/{SEC}/mocks')).json().get('items', [])}


async def student(tag):
    c = client(); ph = '9' + str(uuid.uuid4().int)[:9]
    await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'})
    await DB.tejas_phone_profiles.update_one({'phone': {'$regex': ph[-8:] + '$'}}, {'$set': {'name': 'TEST ' + tag}})
    return c


def keys_ok(ms, truth):
    """Every key read matches the printed key of its chapter (chapter = its place in the book)."""
    bad = [(i, q['original_number'], q['answer']) for i, m in enumerate(ms, 1) for q in m['questions'] if q['answer'] != truth['keys'][(i, q['original_number'])]]
    return not bad and all(len(m['questions']) == PER for m in ms), bad[:4]


async def sees_chapters(stu, sid):
    hub = (await stu.get('/api/catalog/exams/neet-ug')).json(); hub = hub.get('data', hub)
    cat = await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'chapters'})
    mine = (await stu.get('/api/my/sets', params={'exam': 'NEET UG'})).json()
    one = await stu.get(f'/api/my/sets/{sid}')
    return {'hub': any(s.get('id') == SEC for s in hub.get('sections', [])), 'catalogue': cat.status_code, 'my_sets': sid in json.dumps(mine), 'open': one.status_code}


async def split_books(own):
    out = {}
    for s in BOOKS:
        raw, truth = make(s)
        bid, secs = await send(own, raw, f'TEST NEET {s} chapter-wise')
        out[s] = {'id': bid, 'truth': truth}; OUT['split_secs'][s] = {'read': round(secs, 2), 'pages': truth['pages']}
    return out


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    sec = await DB.tejas_catalog_sections.find_one({'_id': SEC})
    check('M the Chapter-wise switch starts Off on NeetLive (Chapter-wise Tests hidden, once, by the site setting)',
          sec and sec['hidden'] is True and exam_site.SITE['off_at_start'] == ['chapters'] and await DB.tejas_migrations.find_one({'_id': structure.OFF_AT_START_ID}), sec and sec.get('hidden'))
    check('M MACHINE (JeeLive) default switches nothing Off', exam_site.JEELIVE['off_at_start'] == [], exam_site.JEELIVE['off_at_start'])
    own, _ = await mkstaff('owner', 'own36'); rev, _ = await mkstaff('reviewer', 'rev36')
    books = await split_books(own)
    # ---- JRN-292 B–E the four books; F split; G names; H subject; I starts
    for s in ('Botany', 'Zoology', 'Chemistry'):
        b = await DB.tejas_books.find_one({'_id': books[s]['id']}); ms = await mocks(books[s]['id'])
        check(f'JRN-292 F {s}: split by its chapter headings into 3 chapter tests of {PER}', len(ms) == 3 and b['payload'].get('chapters') and all(len(m['questions']) == PER for m in ms),
              (b['state'], [(m['label'], len(m['questions'])) for m in ms]))
        ok, bad = keys_ok(ms, books[s]['truth'])
        check(f'JRN-292 {s}: every key read is the printed key of its chapter', ok, bad)
    zo = await mocks(books['Zoology']['id']); ch = await mocks(books['Chemistry']['id'])
    check('JRN-292 G Zoology: the printed names are the syllabus names', [(m['chapter']['title'], m['chapter']['subject'], m['state']) for m in zo] ==
          [('Animal Kingdom', 'Zoology', 'ready'), ('Structural Organisation in Animals', 'Zoology', 'ready'), ('Biomolecules', 'Zoology', 'ready')], [m.get('chapter') for m in zo])
    check("JRN-292 G Chemistry: 'Atomic Structure' is matched to the syllabus name 'Structure of Atom' (alias), with its Class 11 number",
          [m['chapter']['title'] for m in ch] == ['Some Basic Concepts of Chemistry', 'Structure of Atom', 'Chemical Bonding and Molecular Structure'] and all(m['state'] == 'ready' for m in ch),
          [(m['chapter'].get('title'), m['chapter'].get('number'), m['state']) for m in ch])
    pid = books['Physics']['id']; pb = await DB.tejas_books.find_one({'_id': pid})
    check('JRN-292 I Physics (no headings): asks the owner to mark the chapter starts, makes no test by itself', pb['state'] == 'chapters_needed' and not await mocks(pid), (pb['state'], pb['payload'].get('message')))
    view = (await own.get(f'/api/admin/master/chapters/{pid}')).json()
    names = view.get('syllabus') or {}
    check('JRN-292 G ChapterSplit offers the 82 NEET chapter names by subject (P 29 / C 21 / B 17 / Z 15)', {k: len(v) for k, v in names.items()} == {'Physics': 29, 'Chemistry': 21, 'Botany': 17, 'Zoology': 15},
          {k: len(v) for k, v in names.items()})
    check('JRN-292 H ChapterSplit offers only the four NEET subjects', sorted(view.get('subjects') or []) == sorted(RATES), view.get('subjects'))
    check('JRN-292 I the pages where a question 1 is printed are suggested as starts', {2, 5, 8} <= set(view.get('restarts') or []), view.get('restarts'))
    tr = books['Physics']['truth']['chapters']
    body = {'chapters': [{'title': c['final'], 'subject': 'Physics'} for c in tr],
            'starts': [x for i, c in enumerate(tr) for x in ({'page': c['question_page'], 'chapter': i, 'role': 'question'}, {'page': c['key_page'], 'chapter': i, 'role': 'key'})]}
    bad = await own.put(f'/api/admin/master/chapters/{pid}/starts', json={**body, 'chapters': [{'title': 'Units and Measurements', 'subject': 'Mathematics'}] + body['chapters'][1:]})
    check('JRN-292 H a subject outside NEET UG is refused (422)', bad.status_code == 422, (bad.status_code, bad.text[:120]))
    rv = await rev.put(f'/api/admin/master/chapters/{pid}/starts', json=body)
    check('JRN-292 only the owner splits (reviewer 403)', rv.status_code == 403, rv.status_code)
    t = time.perf_counter(); r = await own.put(f'/api/admin/master/chapters/{pid}/starts', json=body); await drain(600); OUT['split_secs']['Physics']['marked_starts'] = round(time.perf_counter() - t, 2)
    ph = await mocks(pid)
    check('JRN-292 I marked starts: 3 Physics chapter tests with the names and subject chosen', r.status_code == 200 and [(m['chapter']['title'], m['chapter']['subject'], m['state']) for m in ph] ==
          [(c['final'], 'Physics', 'ready') for c in tr], (r.text[:160], [(m['label'], m.get('chapter', {}).get('title'), m['state'], m['issues'][:1]) for m in ph]))
    ok, bad = keys_ok(ph, books['Physics']['truth'])
    check('JRN-292 Physics: every key read is the printed key of its chapter', ok, bad)
    # ---- JRN-293 N unknown held; V wrong chapter fixed; H subject picked
    bo = await mocks(books['Botany']['id'])
    check("JRN-293 N 'TEST Imaginary Chapter' (not one of the 82) is held with its reason and the closest names", bo[2]['state'] == 'held' and
          any("'TEST Imaginary Chapter' is not in the NEET UG syllabus for Botany. Closest:" in x for x in bo[2]['issues']), bo[2]['issues'][:2])
    check("JRN-293 V the wrong chapter ('Animal Kingdom' printed in the Botany book) is held, pointing to Plant Kingdom", bo[1]['state'] == 'held' and
          any('Closest: Plant Kingdom' in x for x in bo[1]['issues']), bo[1]['issues'][:2])
    dview = (await own.get(f"/api/admin/master/chapters/{books['Botany']['id']}")).json()
    check('JRN-293 ChapterSplit shows the held chapters as To fix', [c['to_fix'] for c in dview['chapters']] == [0, 1, 1], [(c['title'], c['state'], c['to_fix']) for c in dview['chapters']])
    t = time.perf_counter()
    r = await own.put(f"/api/admin/master/chapters/{books['Botany']['id']}/details", json={'items': [{'label': bo[1]['label'], 'title': 'Plant Kingdom', 'subject': 'Botany'}]}); await drain(600)
    OUT['split_secs']['Botany']['fix_one'] = round(time.perf_counter() - t, 2)
    bo = await mocks(books['Botany']['id'])
    check('JRN-293 V fix flow: renamed to Plant Kingdom and re-saved, it is ready with its syllabus place and its 8 minutes', r.status_code == 200 and bo[1]['state'] == 'ready'
          and bo[1]['chapter'].get('syllabus') == 'Botany|Plant Kingdom' and bo[1]['rules']['minutes'] == 8, (r.text[:120], bo[1]['state'], bo[1].get('chapter'), bo[1]['issues'][:1]))
    check('JRN-293 N the unknown chapter stays held after the save (never guessed)', bo[2]['state'] == 'held', bo[2]['state'])
    r = await own.put(f"/api/admin/master/chapters/{books['Zoology']['id']}/details", json={'items': [{'label': zo[2]['label'], 'title': 'Biomolecules', 'subject': 'Chemistry'}]}); await drain(600)
    z3 = (await mocks(books['Zoology']['id']))[2]
    check("JRN-293 H 'Biomolecules' is in Chemistry and Zoology: picking Chemistry moves it there, marked chosen by you, with the Chemistry time",
          r.status_code == 200 and z3['chapter'].get('syllabus') == 'Chemistry|Biomolecules' and z3['chapter'].get('subject_from') == 'you' and z3['rules']['minutes'] == 10, (z3.get('chapter'), z3['rules'].get('minutes')))
    await own.put(f"/api/admin/master/chapters/{books['Zoology']['id']}/details", json={'items': [{'label': zo[2]['label'], 'title': 'Biomolecules', 'subject': 'Zoology'}]}); await drain(600)
    z3 = (await mocks(books['Zoology']['id']))[2]
    check('JRN-293 H …and back to Zoology', z3['chapter'].get('syllabus') == 'Zoology|Biomolecules' and z3['rules']['minutes'] == 8, (z3.get('chapter'), z3['rules'].get('minutes')))
    bad = await own.put(f"/api/admin/master/chapters/{books['Zoology']['id']}/details", json={'items': [{'label': zo[2]['label'], 'title': 'Biomolecules', 'subject': 'Mathematics'}]})
    check('JRN-293 a subject outside NEET UG is refused in the fix flow (422)', bad.status_code == 422, bad.status_code)
    # ---- K Phase 28 minutes; J under Chapter-wise Tests; L Draft → Live; W Library
    allm = {s: await mocks(books[s]['id']) for s in BOOKS}
    mins = {s: sorted({m['rules']['minutes'] for m in ms if m['state'] == 'ready'}) for s, ms in allm.items()}
    want = {s: [chapter_minutes(s, PER)] for s in BOOKS}
    check('K chapter minutes from Phase 28: 10 questions → Physics 14, Chemistry 10, Botany 8, Zoology 8 (rates 1.4 / 1.0 / 0.8 / 0.8)', mins == want == {'Botany': [8], 'Zoology': [8], 'Physics': [14], 'Chemistry': [10]}, mins)
    ty = await types(own)
    drafts = [m['_id'] for ms in allm.values() for m in ms]
    check('J every chapter test is a Draft under NEET UG › Chapter-wise Tests, with its subject', all(ty.get(i, {}).get('status') == 'draft' for i in drafts) and
          {ty[i].get('subject') for i in drafts if i in ty} == set(RATES), [(ty.get(i, {}).get('title'), ty.get(i, {}).get('status'), ty.get(i, {}).get('subject')) for i in drafts[:4]])
    live = {s: allm[s][0]['_id'] for s in BOOKS}
    t = time.perf_counter()
    for s in ('Botany', 'Physics', 'Chemistry'):
        r = await status(own, 'book_mock', live[s], 'live')
    OUT['publish_three_secs'] = round(time.perf_counter() - t, 2)
    pub = {s: await DB.tejas_sets.find_one({'id': (await DB.tejas_book_mocks.find_one({'_id': live[s]})).get('set_id')}) or {} for s in ('Botany', 'Physics', 'Chemistry')}
    check('L Draft → Live: three chapter tests published under Chapter-wise Tests (test_kind chapter, NEET UG, +4 / −1)', all(p.get('status') == 'published' and p.get('catalog_section_id') == SEC and p.get('test_kind') == 'chapter'
          and p.get('exam') == 'NEET UG' and p['rules']['correct'] == 4 and p['rules']['wrong'] == -1 for p in pub.values()), {s: (p.get('status'), p.get('catalog_section_id'), p.get('test_kind')) for s, p in pub.items()})
    check('K the published tests keep the minutes (Botany 8, Physics 14, Chemistry 10) and their chapter names', [(pub[s]['rules']['minutes'], pub[s].get('chapter_title'), pub[s].get('chapter_subject')) for s in ('Botany', 'Physics', 'Chemistry')] ==
          [(8, 'The Living World', 'Botany'), (14, 'Units and Measurements', 'Physics'), (10, 'Some Basic Concepts of Chemistry', 'Chemistry')], {s: (p['rules']['minutes'], p.get('chapter_title')) for s, p in pub.items()})
    r = await status(own, 'book_mock', live['Zoology'], 'live')
    zs = (await DB.tejas_book_mocks.find_one({'_id': live['Zoology']})).get('set_id')
    r = await status(own, 'set', zs, 'library'); lib = (await own.get('/api/admin/library')).json()
    zset = await DB.tejas_sets.find_one({'id': zs}) or {}
    check('W a chapter test goes to the Library like a mock (archived, listed in the Library under Chapter-wise Tests)', r.status_code == 200 and zset.get('archived') is True
          and any(i['id'] == zs and i.get('section_kind') == 'chapters' for i in lib.get('items', [])), (r.status_code, r.text[:120], zset.get('archived')))
    held = bo[2]['_id']; r = await status(own, 'book_mock', held, 'live'); hm = await DB.tejas_book_mocks.find_one({'_id': held})
    check('N the held unknown chapter cannot go Live', not hm.get('set_id') or (await DB.tejas_sets.find_one({'id': hm['set_id']}) or {}).get('status') != 'published', (r.status_code, r.text[:160], hm.get('state')))
    # ---- JRN-295 M switch Off: a TEST student sees nothing new
    stu = await student('Chapter'); bsid = pub['Botany']['id']
    off = await sees_chapters(stu, bsid)
    pf = await stu.post(f'/api/sets/{bsid}/preflight', json={})
    check('JRN-295 M switch Off: no Chapter-wise card in the hub, the list is 404, nothing in My sets, the test itself 404 and cannot start',
          off == {'hub': False, 'catalogue': 404, 'my_sets': False, 'open': 404} and pf.status_code == 404, (off, pf.status_code))
    # ---- JRN-296 switch On (TEST): list by subject; start; timer; submit; score
    r = await own.patch(f'/api/admin/catalog/sections/{SEC}', json={'hidden': False})
    on = await sees_chapters(stu, bsid)
    cat = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'chapters'})).json()
    check('JRN-296 Q switch On (owner, TEST DB): the hub shows Chapter-wise Tests and the test opens', r.status_code == 200 and on == {'hub': True, 'catalogue': 200, 'my_sets': True, 'open': 200}, (r.status_code, on))
    check('JRN-296 Q the chapter list is grouped by subject (Botany, Chemistry, Physics live; the Library one is not listed)', cat.get('subject_counts') == {'Botany': 1, 'Chemistry': 1, 'Physics': 1}
          and zs not in json.dumps(cat), cat.get('subject_counts'))
    await stu.post(f'/api/sets/{bsid}/preflight', json={})
    st = await stu.post(f'/api/sets/{bsid}/start', json={'start_key': 'k36-' + uuid.uuid4().hex[:12], 'device_checked': True}); a = st.json(); aid = a.get('id')
    doc = await DB.tejas_attempts.find_one({'id': aid}) or {}
    check('JRN-296 R the timer matches the minutes (Botany 10 questions → 8 min)', st.status_code == 200 and round(doc.get('deadline', 0) - doc.get('started_at', 0)) == 8 * 60, (st.status_code, st.text[:120], doc.get('deadline', 0) - doc.get('started_at', 0)))
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: doc[k] - 400 for k in ('started_at', 'deadline', 'ready_until') if doc.get(k)}})
    qs = pub['Botany']['questions']
    for q in qs:
        v = q['answer'] if q['number'] != 1 else 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4]
        await stu.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})
    sub = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True}); await drain(100)
    sm = (await DB.tejas_attempts.find_one({'id': aid}) or {}).get('summary') or {}
    check('JRN-296 R submitted: 9 right, 1 wrong → 9×4 − 1 = 35 of 40', sub.status_code in (200, 202) and (sm.get('score'), sm.get('maximum')) == (35, 40), (sub.status_code, sub.text[:120], sm.get('score'), sm.get('maximum')))
    r = await own.patch(f'/api/admin/catalog/sections/{SEC}', json={'hidden': True}); again = await sees_chapters(stu, bsid)
    check('M switched Off again: hidden everywhere again', r.status_code == 200 and again == off, again)
    # ---- JRN-297 S records; T sealed organiser
    recs = {s: await DB.tejas_books.find_one({'_id': books[s]['id']}) for s in BOOKS}
    check('S chapter-book records: one book record a subject under Chapter-wise Tests, marked chapter-wise, with its pages',
          all(r['payload'].get('chapters') and r['payload']['destination']['section_id'] == SEC and r['payload'].get('pages') == books[s]['truth']['pages'] for s, r in recs.items()), {s: r['state'] for s, r in recs.items()})
    check("S Physics keeps the owner's marked plan (plan_source owner, 6 starts)", recs['Physics']['payload'].get('plan_source') == 'owner' and len(recs['Physics']['payload'].get('chapter_plan') or []) == 6,
          recs['Physics']['payload'].get('plan_source'))
    allm = [m for s in BOOKS for m in await mocks(books[s]['id'])]
    check('S one chapter record a chapter: 12, each with title, number, subject and (when known) its syllabus key', len(allm) == 12 and all({'title', 'number', 'subject'} <= set(m['chapter']) for m in allm)
          and sum(1 for m in allm if m['chapter'].get('syllabus')) == 11, [(m['chapter'].get('title'), m['chapter'].get('syllabus')) for m in allm if not m['chapter'].get('syllabus')])
    check('S the legacy studio chapter-books collection is not written by the NeetLive split', await DB.tejas_chapter_books.count_documents({}) == 0)
    await sealed_organiser(books)
    check('no AI call in reading, splitting, fixing or publishing chapter tests', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)
    per = [v['read'] / v['pages'] for v in OUT['split_secs'].values()]
    OUT['secs_per_page'] = round(sum(per) / len(per), 3)
    MEASURE.write_text(json.dumps({'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), **OUT,
                                   'note': 'Isolated suite on the preview pod (storage mocked in memory). read = upload complete → every page read and every chapter test made (cut + checked); marked_starts = owner marks the Physics starts → re-read; fix_one = owner renames one Botany chapter → re-checked.'}, indent=1, default=str))
    check('U time per split measured and written', MEASURE.exists() and all(v['read'] > 0 for v in OUT['split_secs'].values()), OUT['split_secs'])


async def sealed_organiser(books):
    """T: the organiser worker starts the way sandbox.organise_pdfs starts it; the seal refuses network, files and secrets."""
    seen = {}
    real = asyncio.create_subprocess_exec

    async def spy(*a, **k):
        seen.update(args=[str(x) for x in a], env=dict(k.get('env') or {})); return await real(*a, **k)
    sandbox.asyncio.create_subprocess_exec = spy
    try:
        raw, _ = make('Zoology'); p = Path(tempfile.mkdtemp()) / 'z.pdf'; p.write_bytes(raw)
        try:
            res = await sandbox.organise_pdfs(p, chapter_book=True); err = ''
        except ValueError as e:
            res, err = {}, str(e)
    finally:
        sandbox.asyncio.create_subprocess_exec = real
    OUT['organiser'] = {'script': Path(seen.get('args', ['', ''])[1]).name if seen else None, 'env': sorted(seen.get('env', {})), 'error': err[:120], 'sandbox': res.get('sandbox')}
    check('T the organiser worker runs as its own process with only PATH / LANG / thread settings / SITE_EXAMS', OUT['organiser']['script'] == 'chapter_book_organiser_worker.py' and
          set(seen.get('env', {})) <= {'PATH', 'LANG', 'PYTHONIOENCODING', 'OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'PYTHONDONTWRITEBYTECODE', 'SITE_EXAMS'}, OUT['organiser'])
    check('T it refuses a NEET chapter book with its clear reason (it is the legacy JEE / BITSAT studio path; NeetLive splits in ChapterSplit)', 'chapter book with explicit Chapter headings' in err, err)
    src = Path(sandbox.__file__).with_name('chapter_book_organiser_worker.py').read_text()
    main = src[src.index('def main'):] if 'def main' in src else src
    check('T the organiser seals itself before it parses the PDF (it reads only its own input file first)', 'seal(' in main and main.index('seal(') < main.index('fitz.open('), main[:200])
    probe = r'''
import json, os, socket, sys
sys.path.insert(0, sys.argv[2])
from pdf_organiser_worker import seal
env = sorted(os.environ)
seal(sys.argv[1])
out = {'env': env}
def tryit(name, fn):
    try: fn(); out[name] = 'ALLOWED'
    except Exception as e: out[name] = 'refused ' + type(e).__name__
tryit('network', lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(('1.1.1.1', 443)))
tryit('socket', lambda: socket.socket())
tryit('read_env_file', lambda: open('/app/backend/.env').read())
tryit('read_etc', lambda: open('/etc/hostname').read())
tryit('list_app', lambda: os.listdir('/app'))
tryit('write_file', lambda: open('/x.txt', 'w').write('x'))
tryit('spawn', lambda: os.system('true') == 0 or (_ for _ in ()).throw(OSError('no')))
out['uid'] = os.getuid()
print(json.dumps(out))
'''
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, '-c', probe, tmp, str(Path(sandbox.__file__).parent)], capture_output=True, timeout=60, env=seen.get('env') or {'PATH': '/usr/bin:/bin'})
    try:
        got = json.loads(r.stdout.decode().strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        got = {'raw': r.stdout[-300:], 'err': r.stderr[-300:]}
    OUT['organiser_sealed'] = got
    leaked = [k for k in got.get('env', []) if any(w in k for w in ('MONGO', 'KEY', 'SECRET', 'TOKEN', 'PASSWORD', 'STORAGE', 'SUPABASE', 'DB_NAME'))]
    check('JRN-297 T the organiser gets no secret, database or storage name', got.get('env') is not None and not leaked, leaked or got)
    for k in ('network', 'socket', 'read_env_file', 'read_etc', 'list_app', 'write_file', 'spawn'):
        check(f'JRN-297 T the sealed organiser refuses {k}', str(got.get(k, '')).startswith('refused'), got.get(k))
    check('JRN-297 T it runs as nobody (uid 65534)', got.get('uid') == 65534, got.get('uid'))


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:2500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
