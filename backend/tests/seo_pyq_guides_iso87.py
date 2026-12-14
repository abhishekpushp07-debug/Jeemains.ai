"""TEST-ONLY Phase 87 (REQ-446–461, JRN-409–419, Q-14–Q-18): the NEET PYQ public pages and NEET Guides on a disposable isolated NEET database.
A real-looking paper (no "TEST" title) and a TEST paper; storage is an in-memory stand-in (no Emergent call); no AI call; IndexNow cannot send.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/seo_pyq_guides_iso87.py
"""
import asyncio, io, json, os, re, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, '/app/scripts/neetlive')
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from tejas import structure  # noqa: E402
from tejas import guides as GD, seo_pyq as SP, seo_pyq_neet as N  # noqa: E402
import tejas_storage  # noqa: E402
import seed_preview_p87 as FX  # noqa: E402

STORE = {}
WORDS = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|Maths|Mathematics|shift)\b', re.I)


class Got:
    def __init__(self, b):
        self.content = b


def fake_request(method, path, data=None, content_type=None):
    if method == 'PUT':
        STORE[path] = data
        return Got(b'')
    return Got(STORE[path])


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'data' in j and 'meta' in j else j


def real_paper():
    p = FX.paper()
    p.update(id='real87-' + uuid.uuid4().hex[:8], title='NEET UG PYQ · 2023', display_title='NEET UG PYQ · 2023', source='Written by the owner', pyq_year=2023)
    for q in p['questions']:
        q['id'] = p['id'] + '-' + q['id'].split('-')[-1]
        q['text'] = q['text'].replace('TEST P87 ', 'Sample ')
    return p


def ld_of(html):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    tejas_storage.request = fake_request
    GD.put_pic = lambda sha, ext, raw: fake_request('PUT', GD.pic_path(sha, ext), raw)
    own, _ = await mkstaff('owner', 'own87')
    kid = await student('F87A')
    anon = client()
    real, test = real_paper(), FX.paper()
    await H.TDB.tejas_sets.insert_many([dict(real), dict(test)])
    SP._cache.clear()
    RP = f'/neet-ug/pyq/2023'
    TP = f'/neet-ug/pyq/2024'

    # JRN-409: owner card, both Off
    v = unwrap(await own.get('/api/admin/seo/neet'))
    check('JRN-409: both switches Off by default; test scope Off', v['switches'] == {'google_pages': False, 'pyq': False} and v['test_scope'] == {'pyq': False, 'google_pages': False}, v['switches'])
    check('REQ-455: ready count 18 of 24 (9 per paper), held list with reasons, 10-page sample', v['total'] == 24 and v['ready'] == 18 and len(v['sample']) == 10
          and {h['reason'] for h in v['held']} == {'key', 'dropped', 'options'} and all(h['why'] for h in v['held']), (v['total'], v['ready'], v['held_counts']))
    check('sample spreads over the four subjects', {s['subject'] for s in v['sample']} == {'Physics', 'Chemistry', 'Botany', 'Zoology'}, [s['subject'] for s in v['sample']])
    check('student 403 and signed-out 401 on the owner card and its writes', (await kid.get('/api/admin/seo/neet')).status_code == 403
          and (await anon.get('/api/admin/seo/neet')).status_code == 401 and (await kid.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': True})).status_code == 403
          and (await kid.put('/api/admin/seo/neet/hold', json={'set_id': real['id'], 'number': 1, 'held': True})).status_code == 403)

    # JRN-410: Off = 404 everywhere
    rs = [await anon.get(u) for u in (f'/api/pages{RP}', f'/api/pages{RP}/q1', f'/api/pages{TP}/q1', f'/api/public/neet-ug/pyq/page?path={RP}/q1')]
    check('JRN-410 / REQ-451: "PYQ pages" Off -> year, question and app-copy addresses answer 404', all(r.status_code == 404 for r in rs), [r.status_code for r in rs])
    lst = (await anon.get('/api/public/neet-ug/pyq?full=1')).json()
    sm = (await anon.get('/api/pages/neet-ug/pyq/sitemap.xml')).text
    check('Off: the build list is empty and the PYQ sitemap has no address', lst == {'on': False, 'pages': []} and '<loc>' not in sm, (lst, sm[:120]))

    # JRN-411: real "PYQ pages" On (Google Off)
    r = await own.put('/api/admin/seo', json={'google_pages': False, 'pyq': True})
    check('owner turns "PYQ pages" On (Google stays Off)', r.status_code == 200, r.text[:100])
    r = await anon.get(f'/api/pages{RP}/q1')
    h = r.text
    lds = ld_of(h)
    check('JRN-411: full no-JS HTML with the question, options A–D and the key', r.status_code == 200 and 'Sample Physics: a body starts' in h
          and all(f'data-key="{k}"' in h for k in 'ABCD') and 'Answer: (B)' in h and '<script src' not in h, h[:200])
    check('REQ-452: canonical on https://neetlive.ai/neet-ug/pyq/2023/q1', f'<link rel="canonical" href="https://neetlive.ai{RP}/q1"/>' in h)
    check('REQ-453: Quiz JSON-LD with a Question whose accepted answer is option B', any(x.get('@type') == 'Quiz' and x['hasPart'][0]['@type'] == 'Question'
          and x['hasPart'][0]['acceptedAnswer']['position'] == 2 for x in lds), [x.get('@type') for x in lds])
    check('REQ-450: Google Off -> meta robots noindex and X-Robots-Tag noindex', '<meta name="robots" content="noindex, nofollow"/>' in h
          and 'noindex' in r.headers.get('x-robots-tag', ''), r.headers.get('x-robots-tag'))
    check('REQ-454: public cache headers (public, max-age >= 300)', re.match(r'public, max-age=(\d+)', r.headers.get('cache-control', ''))
          and int(re.match(r'public, max-age=(\d+)', r.headers['cache-control']).group(1)) >= 300, r.headers.get('cache-control'))
    check('Q-16: no JEE / shift words, no phone, no id on the page', not WORDS.search(re.sub(r'<[^>]+>', ' ', h)) and not N.bad_words(re.sub(r'<[^>]+>', ' ', h)))
    y = await anon.get(f'/api/pages{RP}')
    check('year page /neet-ug/pyq/2023: HTML, ItemList JSON-LD, answer key table, no shift word', y.status_code == 200 and 'pyq-key-table' in y.text
          and any(x.get('@type') == 'ItemList' for x in ld_of(y.text)) and not WORDS.search(re.sub(r'<[^>]+>', ' ', y.text)))
    check('the TEST paper stays 404 under the real switch (real On never opens TEST)', (await anon.get(f'/api/pages{TP}/q1')).status_code == 404)
    app = await anon.get(f'/api/public/neet-ug/pyq/page?path={RP}/q1')
    a = app.json()
    check("the app's copy carries the same markup, index false and the canonical", app.status_code == 200 and a['index'] is False and a['canonical'] == f'https://neetlive.ai{RP}/q1'
          and 'Answer: (B)' in a['inner'], str(a)[:160])
    codes = [(await anon.get(f'/api/pages{RP}/q{n}')).status_code for n in (2, 5, 11)]
    check('REQ-449: no key (Q2), dropped (Q5) and three options (Q11) are 404', codes == [404, 404, 404], codes)
    check('REQ-446: no address has a shift or JEE word; every page path is /neet-ug/pyq/{year}[/q{n}]', all(re.fullmatch(r'/neet-ug/pyq/\d{4}(/q\d+)?', p['path'])
          for p in (await anon.get('/api/public/neet-ug/pyq')).json()['pages']))

    # Q-14 / JRN-412: every page's key = the paper's current key; a correction shows at once
    async def keys_match(p):
        s = await H.TDB.tejas_sets.find_one({'id': p['id']})
        bad = []
        for q in s['questions']:
            pg = await anon.get(f'/api/public/neet-ug/pyq/page?path=/neet-ug/pyq/{s["pyq_year"]}/q{q["number"]}')
            if pg.status_code != 200:
                continue
            want = q['accepted_answers'] if q.get('disposition') == 'multiple_accepted' else [q['answer']]
            if f'Answer: {" or ".join(f"({k})" for k in sorted(want))}' not in pg.json()['inner']:
                bad.append(q['number'])
        return bad
    check('Q-14: every open page shows the paper\'s current key (0 differ)', await keys_match(real) == [])
    kc = await own.post(f'/api/admin/key-corrections/{real["id"]}', json={'changes': [{'question_id': real['questions'][0]['id'], 'disposition': 'standard', 'answer': 'D'}], 'note': 'TEST'})
    check('owner corrects Q1 key B -> D (new ledger version 2)', kc.status_code == 200 and unwrap(kc)['version'] == 2, kc.text[:200])
    h2 = (await anon.get(f'/api/pages{RP}/q1')).text
    old = await H.TDB.tejas_set_versions.find_one({'set_id': real['id'], 'version': 1})
    check('JRN-412: the page shows the corrected key at once (D, not B); the old version kept B', 'Answer: (D)' in h2 and 'Answer: (B)' not in h2
          and old and old['questions'][0]['answer'] == 'B')
    check('Q-14 after the correction: 0 pages differ from the ledger', await keys_match(real) == [])
    lv = unwrap(await own.get('/api/admin/seo/neet'))
    check('owner card shows key v2 for the paper', next(p for p in lv['papers'] if p['set_id'] == real['id'])['key_version'] == 2)

    # JRN-413: hold, release
    r = await own.put('/api/admin/seo/neet/hold', json={'set_id': real['id'], 'number': 3, 'held': True})
    v2 = unwrap(await own.get('/api/admin/seo/neet'))
    check('JRN-413: "Roke gaye sawaal" hold -> Q3 404 and ready drops by 1', r.status_code == 200 and (await anon.get(f'/api/pages{RP}/q3')).status_code == 404
          and v2['ready'] == v['ready'] - 1 and any(h['reason'] == 'held' and str(h['n']) == '3' for h in v2['held']), (v2['ready'],))
    await own.put('/api/admin/seo/neet/hold', json={'set_id': real['id'], 'number': 3, 'held': False})
    check('released -> Q3 back (200)', (await anon.get(f'/api/pages{RP}/q3')).status_code == 200)
    check('hold of a question not in a NEET PYQ paper -> 404', (await own.put('/api/admin/seo/neet/hold', json={'set_id': real['id'], 'number': 99, 'held': True})).status_code == 404)
    qx = dict(real['questions'][0], id=real['id'] + '-q13', number='13', text='Sample Physics: a question with no key at all here.', answer='')
    await H.TDB.tejas_sets.update_one({'id': real['id']}, {'$push': {'questions': qx}, '$inc': {'revision': 1}})
    check('JRN-413: a question added with no key is not published (404), listed with reason key', (await anon.get(f'/api/pages{RP}/q13')).status_code == 404
          and any(h['reason'] == 'key' and str(h['n']) == '13' and h['set_id'] == real['id'] for h in unwrap(await own.get('/api/admin/seo/neet'))['held']))

    # REQ-448: "Sirf mera hal"
    check('Sirf mera hal Off: Q3 shows no solution', 'pyq-own-solution' not in (await anon.get(f'/api/pages{RP}/q3')).text)
    await own.put('/api/admin/one-solution', json={'on': True})
    h3 = (await anon.get(f'/api/pages{RP}/q3')).text
    check('REQ-448: Sirf mera hal On -> the owner\'s own solution on Q3 (and only where it has one)', 'pyq-own-solution' in h3 and 'own solution: using' in h3
          and 'pyq-own-solution' not in (await anon.get(f'/api/pages{RP}/q1')).text)
    await own.put('/api/admin/one-solution', json={'on': False})

    # REQ-460: words scan
    qw = dict(real['questions'][0], id=real['id'] + '-q14', number='14', text='Sample Physics: as asked in JEE Main, find the phase of the wave.', answer='A')
    await H.TDB.tejas_sets.update_one({'id': real['id']}, {'$push': {'questions': qw}, '$inc': {'revision': 1}})
    v3 = unwrap(await own.get('/api/admin/seo/neet'))
    check('REQ-460: a question with a JEE word is held (reason words) and never published', (await anon.get(f'/api/pages{RP}/q14')).status_code == 404
          and any(h['reason'] == 'words' for h in v3['held']))
    check('Q-16: the scan over every built page finds 0', v3['scan']['hits'] == [] and v3['scan']['pages'] >= 9, v3['scan'])
    check('the scan itself flags JEE, "Shift 1", a phone and an id', len(N.scan_pages([{'path': '/x', 'title': 'JEE', 'description': 'Shift 1 · call 9876543210',
          'inner': str(uuid.uuid4()), 'ld': []}])[0]['found']) == 4)

    # JRN-411 (TEST scope) and JRN-414 (Google)
    await own.put('/api/admin/seo', json={'google_pages': False, 'pyq': False})
    await own.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': False})
    check('TEST scope On: TEST pages 200, real pages 404 (real switch Off)', (await anon.get(f'/api/pages{TP}/q1')).status_code == 200
          and (await anon.get(f'/api/pages{RP}/q1')).status_code == 404)
    await own.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': True})
    tq = await anon.get(f'/api/pages{TP}/q1')
    sm = (await anon.get('/api/pages/neet-ug/pyq/sitemap.xml')).text
    check('JRN-414: Google On -> pages in the sitemap, noindex gone (meta and header)', f'https://neetlive.ai{TP}/q1</loc>' in sm and 'noindex' not in tq.text
          and 'noindex' not in tq.headers.get('x-robots-tag', '') and f'{RP}/q1' not in sm, (tq.headers.get('x-robots-tag'), sm[:200]))
    await own.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': False})
    sm = (await anon.get('/api/pages/neet-ug/pyq/sitemap.xml')).text
    check('JRN-414: Google Off again -> gone from the sitemap, noindex back', '<loc>' not in sm and 'noindex' in (await anon.get(f'/api/pages{TP}/q1')).text)
    tl = (await anon.get('/api/public/neet-ug/pyq?full=1')).json()
    check('the build list: only open pages, each with index false, markup included', tl['on'] and all(p['index'] is False and p['inner'] for p in tl['pages'])
          and all(p['path'].startswith(TP) for p in tl['pages']), len(tl['pages']))

    # Q-15: TTFB
    async def p95(u, cold):
        ms = []
        for _ in range(50):
            if cold:
                SP._cache.pop('neet', None)
            t0 = time.perf_counter(); await anon.get(u); ms.append((time.perf_counter() - t0) * 1000)
        return sorted(ms)[47]
    warm, cold = await p95(f'/api/pages{TP}/q1', False), await p95(f'/api/pages{TP}/q1', True)
    gw, gc = await p95('/api/pages/guides', False), 0
    print('TTFB p95 ms  PYQ warm / cold', round(warm, 1), round(cold, 1), ' guides warm', round(gw, 1))
    check('Q-15: PYQ page p95 TTFB < 800 ms warm and cold (50 fetches each)', warm < 800 and cold < 800, (warm, cold))

    # JRN-418 / REQ-461: IndexNow
    import httpx
    sent = []
    real_post = httpx.AsyncClient.post
    httpx.AsyncClient.post = lambda self, url, *a, **k: (sent.append(url) if 'indexnow.org' in str(url).lower() else None) or real_post(self, url, *a, **k)
    ix = unwrap(await own.post('/api/admin/seo/indexnow'))
    httpx.AsyncClient.post = real_post
    check('JRN-418: IndexNow "Abhi bhejo" on preview is refused ("preview never sends") and nothing goes out', ix.get('refused') == 'preview never sends' and not sent, ix)

    # Root's "shift" decision (Phase 87 resume): science "shift" is published; only the exam-structure uses are held (this page scan only)
    sci = ['Sample Physics: the Doppler shift heard by a listener moving towards the source is?', 'Sample Physics: the phase shift between voltage and current is?',
           'Sample Chemistry: the shift in equilibrium on adding more reactant is?', 'Sample Physics: the graph shifts upward when the mass doubles; why?',
           'Sample Physics: a lens shift of 2 cm moves the image by how much?']
    exam = ['Sample Physics: NEET 2023 Shift 1 asked this question on lenses.', 'Sample Physics: this question is from Shift-2 of the paper.',
            'Sample Physics: from the shift-n paper set on optics.', 'Sample Physics: asked in the morning shift on optics.',
            'Sample Physics: asked in the evening shift on optics.', 'Sample Physics: the January shift asked this on optics.',
            'Sample Physics: the April 8 shift asked this on optics.']
    extra = [dict(real['questions'][0], id=f'{real["id"]}-s{i}', number=str(20 + i), text=t, answer='A') for i, t in enumerate(sci + exam)]
    await H.TDB.tejas_sets.update_one({'id': real['id']}, {'$push': {'questions': {'$each': extra}}, '$inc': {'revision': 1}})
    await own.put('/api/admin/seo', json={'google_pages': False, 'pyq': True})
    sc_codes = [(await anon.get(f'/api/pages{RP}/q{20 + i}')).status_code for i in range(len(sci))]
    ex_codes = [(await anon.get(f'/api/pages{RP}/q{20 + len(sci) + i}')).status_code for i in range(len(exam))]
    check('shift decision: science "shift" (Doppler, phase, equilibrium, the graph shifts, a 2 cm shift) is published (200)', sc_codes == [200] * len(sci), sc_codes)
    check('shift decision: "Shift 1", "Shift-2", "shift-n", morning / evening shift, January shift, April 8 shift are held (404, reason words)',
          ex_codes == [404] * len(exam) and sum(1 for h in unwrap(await own.get('/api/admin/seo/neet'))['held'] if h['reason'] == 'words' and int(h['n']) >= 20) == len(exam), ex_codes)
    check('shift decision: the word scan stays 0 with the science pages public', unwrap(await own.get('/api/admin/seo/neet'))['scan']['hits'] == [])
    check('shift decision (unit): bad_words both ways', not any(N.bad_words(t) for t in sci + ['red shift', 'blue-shift', 'phase shift 2 rad'])
          and all(N.bad_words(t) for t in exam + ['Shift II', 'January 27, 2024 shift']))
    await own.put('/api/admin/seo', json={'google_pages': False, 'pyq': False})

    # Pocket T: "Search se students" counts NeetLive's year-only pages
    t0 = time.time()
    rows = [('www.google.com', f'{TP}/q7'), ('www.google.co.in', f'{TP}/q1'), ('www.bing.com', TP), ('www.google.com', '/neet-ug/pyq'),
            ('www.google.com', '/guides/test-p87-neet-mock-plan'), ('t.co', f'{TP}/q3')]
    await H.TDB.tejas_phone_profiles.insert_many([{'id': f'p87-ss-{i}', 'name': f'Student {i}', 'phone': f'+9190000870{i:02d}', 'created_at': t0, 'signup_source': {'referrer': r, 'landing': l}}
                                                  for i, (r, l) in enumerate(rows)])
    from tejas import ceo
    ceo._cache.clear() if hasattr(ceo, '_cache') else None
    ss = unwrap(await own.get('/api/admin/seo/search-students?days=7'))
    lands = {x['name']: x['count'] for x in ss['landings']}
    check('pocket T: "Search se students" counts NEET PYQ question / paper / list landings (2 / 1 / 1, a guide 1; t.co not search)',
          ss['from_search'] == 5 and lands.get('PYQ question') == 2 and lands.get('PYQ paper') == 1 and lands.get('PYQ list') == 1 and lands.get('Guide') == 1, (ss['from_search'], lands))
    from tejas.seo_students import kind
    check('pocket T: JeeLive\'s JEE paths still count the same way', kind('/jee-main/pyq/2024-jan-27-shift-1/q3') == 'PYQ question' and kind('/jee-main/pyq/2024-jan-27-shift-1') == 'PYQ paper'
          and kind('/neet-ug/pyq/2024/q3/') == 'PYQ question' and kind('/neet-ug/pyq/2024x') == 'Other pages')

    # Guides: JRN-415 – 417
    docx = FX.make_docx()
    d = await own.post('/api/admin/guides/docx', files={'file': ('p87.docx', docx, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')})
    dj = unwrap(d)
    check('JRN-415: the .docx is read: 2 pictures stored in storage (not Mongo), its table and Hindi kept', d.status_code == 200 and dj['pictures'] == 2
          and dj['text'].count('![Picture](/api/media/guides/') == 2 and '| Botany | 45 |' in dj['text'] and 'हिंदी अनुच्छेद' in dj['text']
          and len(STORE) == 2 and all(k.startswith('guides/pics/') for k in STORE), (d.status_code, list(STORE)[:2]))
    pics_in_mongo = await H.TDB.tejas_guide_pics.find_one({}, {'_id': 0})
    check('Mongo keeps only the picture record (path, type, size), never its bytes', pics_in_mongo and set(pics_in_mongo) <= {'path', 'type', 'size', 'at', 'by'})
    bad = await own.post('/api/admin/guides/docx', files={'file': ('broken.pdf', b'%PDF-1.4 TEST broken', 'application/pdf')})
    check('JRN-415 / REQ-457: a broken / wrong file gets a plain reason (422)', bad.status_code == 422 and 'padhi nahi ja saki' in bad.text, bad.text[:120])
    md = await own.post('/api/admin/guides', json={'text': FX.MD.replace('test-p87-neet-mock-plan', 'iso87-md'), 'publish': True})
    dx = await own.post('/api/admin/guides', json={'text': 'slug: iso87-docx\n' + dj['text'], 'publish': True})
    check('JRN-415: 2 guides created (the .md and the .docx), both published', md.status_code == 200 and dx.status_code == 200
          and unwrap(md)['status'] == unwrap(dx)['status'] == 'published', (md.text[:120], dx.text[:120]))
    g = await anon.get('/api/pages/guides/iso87-docx')
    gl = ld_of(g.text)
    check('Q-18: the guide page keeps 2 pictures, the table and the Hindi paragraph (0 lost)', g.text.count('<img src="/api/media/guides/') == 2
          and '<table>' in g.text and '<td>Botany</td>' in g.text and 'हिंदी अनुच्छेद' in g.text)
    check('REQ-452/453: guide HTML with Article JSON-LD, canonical on neetlive.ai, public cache', any(x.get('@type') == 'Article' for x in gl)
          and '<link rel="canonical" href="https://neetlive.ai/guides/iso87-docx"/>' in g.text and g.headers['cache-control'].startswith('public, max-age=300'))
    src = re.search(r'/api/media/guides/([0-9a-f]{64}\.png)', g.text).group(1)
    pic = await anon.get('/api/media/guides/' + src)
    check('the picture is served from storage by hash, public and immutable', pic.status_code == 200 and pic.content[:4] == b'\x89PNG'
          and 'immutable' in pic.headers.get('cache-control', ''))
    pub = await own.post('/api/admin/guides', json={'text': '# Iso87 pasted and published\nA pasted NEET UG article that is saved and published at once.', 'publish': True})
    dr = await own.post('/api/admin/guides', json={'text': '# Iso87 pasted draft\nA pasted NEET UG article that stays a draft for now.', 'publish': False})
    lst = (await anon.get('/api/guides')).json()
    lst = lst.get('data', lst)
    check('JRN-416: "Save karte hi publish karo" On -> published at once; Off -> draft, not on /guides', unwrap(pub)['status'] == 'published' and unwrap(dr)['status'] == 'draft'
          and 'iso87-pasted-and-published' in [x['slug'] for x in lst['items']] and 'iso87-pasted-draft' not in [x['slug'] for x in lst['items']])
    c = unwrap(await own.get('/api/admin/guides'))
    check('JRN-416: published / draft counts update (3 published, 1 draft)', c['published'] == 3 and c['total'] - c['published'] == 1, (c['published'], c['total']))
    gi = await anon.get('/api/pages/guides')
    check('JRN-417 / REQ-459: /guides HTML titled "NEET Guides", published only', '<h1>NEET Guides</h1>' in gi.text and 'iso87-docx' in gi.text
          and 'iso87-pasted-draft' not in gi.text and (await anon.get('/api/pages/guides/iso87-pasted-draft')).status_code == 404)
    hindi = await own.post('/api/admin/guides', json={'text': 'slug: iso87-hindi\n# NEET तैयारी: हिंदी लेख\nयह पूरा लेख हिंदी में है और Unicode में सही दिखना चाहिए।', 'publish': True})
    check('Hindi Unicode article saved and shown as written', hindi.status_code == 200 and 'यह पूरा लेख हिंदी में है' in (await anon.get('/api/pages/guides/iso87-hindi')).text)
    sm = (await anon.get('/api/guides/sitemap.xml')).text
    check('guides sitemap: published only, never a TEST-titled guide (Phase 89)', 'iso87-pasted-and-published' in sm and 'iso87-hindi' in sm and 'iso87-pasted-draft' not in sm and 'iso87-docx' not in sm, sm[:300])
    check('no JeeLive guide anywhere (none seeded, none carried over)', not any('jee' in x['slug'] for x in (await anon.get('/api/guides')).json().get('items', lst['items'])))
    check('no real model call (spend 0)', not H.AI_CALLS.get('ask') and not H.AI_CALLS.get('solve'), dict(H.AI_CALLS))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
