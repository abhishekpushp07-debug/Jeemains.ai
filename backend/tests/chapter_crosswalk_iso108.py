"""TEST-ONLY Phase 108 C + D: the chapter crosswalk files, and the two additive fields (app_chapter / app_chapters) on real NeetLive answers.
Byte-diff rule: the same answer with the flag Off, compared with the flag-On answer minus the two fields, must be identical.
Disposable DB, dropped. Run: cd /app/backend && python tests/chapter_crosswalk_iso108.py"""
import asyncio, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, _oj  # noqa: E402
from g5_accounts_iso43 import signup, num  # noqa: E402
from structure_iso173 import mkset, start, qs  # noqa: E402
from tejas import structure, app_chapter as AC  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

A = Path(__file__).resolve().parent.parent / 'assets' / 'exams'
PACK = json.loads((Path(__file__).resolve().parent.parent / 'tejas' / 'exam_packs' / 'neet-ug.json').read_text())
FIELDS = ('app_chapter', 'app_chapters')
VOLATILE = {'request_id', 'server_now', 'computed_at', 'generated_at', 'total_left', 'left'}   # clock values, not answer content


def strip(x):
    if isinstance(x, list):
        return [strip(i) for i in x]
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in FIELDS and k not in VOLATILE}
    return x


def found(x, out):
    if isinstance(x, list):
        for i in x:
            found(i, out)
    elif isinstance(x, dict):
        if 'app_chapter' in x:
            out.append(x)
        for v in x.values():
            found(v, out)
    return out


def files():
    app = json.loads((A / 'app_chapters_v1.json').read_text())
    cw = json.loads((A / 'chapter_crosswalk_v1.json').read_text())['chapters']
    keys = {c['key'] if isinstance(c, dict) else c for c in (app['chapters'] if isinstance(app, dict) else app)}
    ours = [(s, c) for s, cs in ((s, [ch['name'] if isinstance(ch, dict) else ch for ch in v]) for s, v in AC_pack().items()) for c in cs]
    check('app list: 84 app chapters', len(keys) == 84, len(keys))
    check('crosswalk: one row for each of the 82 official chapters, official names unchanged', len(cw) == 82 and {(r['subject'], r['chapter']) for r in cw} == set(ours), len(cw))
    check('every app chapter is reached by at least one official chapter', keys == {k for r in cw for k in r['app_chapters']})
    check('every alias is a real app chapter; app_chapter is the first of app_chapters', all(set(r['app_chapters']) <= keys and (r['app_chapter'] is None or r['app_chapter'] == r['app_chapters'][0]) for r in cw))
    ex = [r for r in cw if r['chapter'] == 'Experimental Skills']
    keys_ok = ex and all(r['app_chapter'] in keys for r in ex[0].get('rules', []))
    check('Phase 109: version 1.1; Experimental Skills per question: base null / [], the app team\'s 11 rules with exact app keys, a reason', json.loads((A / 'chapter_crosswalk_v1.json').read_text())['version'] == '1.1'
          and len(ex) == 1 and ex[0]['app_chapter'] is None and ex[0]['app_chapters'] == [] and len(ex[0].get('rules', [])) == 11 and keys_ok and ex[0].get('reason'))
    v2 = Path('/app/memory/neetlive/incoming/pkg_v2/NEETLIVE_Data_Handover/chapters.json')
    if v2.exists():
        d = json.loads(v2.read_text()); d = d if isinstance(d, list) else d.get('chapters', d)
        k2 = {c.get('key') or f"{c['subject']}|{c.get('chapter') or c['name']}" for c in d}
        check('the 84 app keys equal the v2 package chapters.json (same 84)', k2 == keys, sorted(k2 ^ keys)[:4])
    splits = [r for r in cw if len(r['app_chapters']) > 1]
    check('every split chapter maps each topic to one of its own app chapters', splits and all(r['topics'] and set(r['topics'].values()) <= set(r['app_chapters']) for r in splits), len(splits))
    check('Botany / Zoology names match the app exactly (Biology|<same name>)', all(r['app_chapter'] == 'Biology|' + r['chapter'] for r in cw if r['subject'] in ('Botany', 'Zoology')))


def AC_pack():
    out = {}
    for f in PACK['chapters']['families']:
        out.setdefault(f['subject'], []).append(f['family'])
    return out


async def both(c, method, path, **kw):
    SITE['app_chapters'] = False
    await c.request(method, path, **kw)   # warm-up: a first analysis read moves it from 'preparing' to 'ready'
    SITE['app_chapters'] = True
    on = await c.request(method, path, **kw)
    SITE['app_chapters'] = False
    off = await c.request(method, path, **kw)
    SITE['app_chapters'] = True
    return on, off


async def main():
    files()
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    check('flag from site.json: app_chapters on for NeetLive', SITE.get('app_chapters') is True)
    names = ['Motion in a Plane', 'Biomolecules', 'Experimental Skills', 'Equilibrium']
    q = qs('p108')
    for i, x in enumerate(q):
        x['topic'] = names[i % len(names)]
    sid = await mkset('p108', exam='NEET UG', questions=q, test_kind='chapter', chapter_title='03 Motion in a Plane')
    stu, _ = await signup(num())
    r = await start(stu, sid)
    body = _oj(r); att = (body.get('data') or body)
    qq = att.get('questions') or []
    got = {x.get('topic'): (x.get('app_chapter'), x.get('app_chapters')) for x in qq}
    check('questions (start): official chapter kept, app_chapter beside it',
          got.get('Motion in a Plane') == ('Physics|Kinematics', ['Physics|Kinematics', 'Physics|Circular Motion']) and got.get('Biomolecules', (0,))[0] == 'Biology|Biomolecules', got)
    check('Experimental Skills question with no rule word: app_chapter null, app_chapters [] (nothing invented)', 'Experimental Skills' in got and got['Experimental Skills'] == (None, []), got.get('Experimental Skills'))
    aid = att['id']
    for i, x in enumerate(qq):
        await stu.put(f'/api/attempts/{aid}/answers/{x["id"]}', json={'answer': 'A'})
    sub = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    check('submit works', sub.status_code < 300 and (_oj(sub).get('data') or {}).get('status') == 'completed', (sub.status_code, sub.text[:160]))
    for name, path in (('attempt', f'/api/attempts/{aid}'), ('results', f'/api/attempts/{aid}/results'), ('analysis', f'/api/attempts/{aid}/analysis'),
                       ('analysis questions', f'/api/attempts/{aid}/analysis/questions'), ('solution', f'/api/attempts/{aid}/solution'),
                       ('my chapters', '/api/my/chapters'), ('chapter-test catalogue', '/api/chapter-exams'), ('my chapter tests', '/api/my/chapter-exams')):
        on, off = await both(stu, 'GET', path)
        bo, bf = (_oj(on), _oj(off)) if 'json' in on.headers.get('content-type', '') else (None, None)
        hits = found(bo, []) if bo is not None else []
        check(f'{name}: status as before ({off.status_code}); flag-On answer minus the two fields == flag-Off answer', on.status_code == off.status_code and strip(bo) == strip(bf), (on.status_code, off.status_code))
        check(f'{name}: flag Off carries no app fields', not found(bf, []) if bf is not None else True)
        if strip(bo) != strip(bf):
            for k in [k for k in (strip(bo).get('data') or {}) if (strip(bo).get('data') or {}).get(k) != (strip(bf).get('data') or {}).get(k)][:2]:
                print('   DIFF', k, json.dumps(strip(bo)['data'][k])[:200], '|', json.dumps(strip(bf)['data'][k])[:200])
        print(f'  {name}: {on.status_code} rows with app_chapter = {len(hits)}', flush=True)
        if name in ('results', 'analysis questions'):
            check(f'{name}: chapter rows carry app_chapter', len(hits) > 0, len(hits))
    if 'score' in json.dumps(_oj(sub)):
        on, off = await both(stu, 'GET', f'/api/attempts/{aid}/results')
        so, sf = (_oj(on).get('data') or {}), (_oj(off).get('data') or {})
        check('score identical with the flag On and Off', so.get('score') == sf.get('score') and so.get('total') == sf.get('total'))
    rec = [{'id': 'c1', 'subject': 'Chemistry', 'chapter': 'Equilibrium', 'topic': 'Ionic equilibrium'}, {'id': 'c2', 'subject': 'Physics', 'chapter': 'Experimental Skills'}]
    AC.add(rec)
    check('feed v1 record shape: split chapter uses its topic for app_chapter (Ionic Equilibrium), list kept; Experimental Skills (no question words) null / []',
          rec[0].get('app_chapter') == 'Chemistry|Ionic Equilibrium' and len(rec[0]['app_chapters']) == 2 and rec[1].get('app_chapter', 0) is None and rec[1]['app_chapters'] == [], rec)
    # Phase 109 JRN-608: TEST Experimental Skills questions through a real start
    cases = [('A vernier callipers has 10 divisions on its vernier scale. Find its least count.', 'Physics|Units & Measurements'),
             ('The pitch of a screw gauge is 0.5 mm with 50 circular divisions. Find the reading.', 'Physics|Units & Measurements'),
             ('In the simple pendulum experiment the length is doubled. The time period becomes', 'Physics|Oscillations'),
             ('In a metre bridge experiment the null point is at 40 cm. Find the unknown resistance.', 'Physics|Current Electricity'),
             ('The focal length of a convex lens is found by the u-v method. Which graph is used?', 'Physics|Ray Optics'),
             ("In the Young's modulus experiment the wire's diameter is read with a screw gauge. The error is", 'Physics|Elasticity'),
             ('A potentiometer wire of 10 m balances a cell at 6 m. Find the emf ratio.', 'Physics|Current Electricity'),
             ('The angle of minimum deviation of a prism is 30 degrees. Find the refractive index.', 'Physics|Ray Optics'),
             ('The Zener diode in the regulator circuit breaks down at 5 V. Find the current.', 'Physics|Semiconductors'),
             ('Water rises in a capillary tube of radius r: the surface tension is', 'Physics|Fluid Mechanics'),
             ('In the resonance tube experiment the first resonance is at 16 cm. Find the speed of sound.', 'Physics|Waves'),
             ('The figure of merit of a galvanometer is found by the half deflection method.', 'Physics|Magnetic Effects of Current'),
             ('By the method of mixtures the specific heat of a solid is found to be', 'Physics|Thermal Properties'),
             ('TEST p109: an experiment we have no rule for (a spinning top).', None)]
    q2 = qs('p109', n=len(cases) + 1)
    for x, (text, _) in zip(q2, cases):
        x['topic'] = 'Experimental Skills'; x['text'] = text
    q2[-1]['subject'] = 'Chemistry'; q2[-1]['topic'] = 'Principles Related to Practical Chemistry'; q2[-1]['text'] = 'TEST p109 salt analysis: which cation gives a brick red flame?'
    q3 = qs('p109c', n=1)[0]; q3.update({'id': q3['id'], 'number': len(q2) + 1, 'subject': 'Chemistry', 'topic': 'Experimental Skills', 'text': 'TEST p109 a titration of oxalic acid against KMnO4: the end point is'})
    q2.append(q3)
    sid2 = await mkset('p109', exam='NEET UG', questions=q2)
    stu2, _ = await signup(num())
    b2 = _oj(await start(stu2, sid2)); qq2 = (b2.get('data') or b2).get('questions') or []
    by = {x.get('text'): (x.get('app_chapter'), x.get('app_chapters')) for x in qq2}
    for text, want in cases:
        check(f'JRN-608: "{text[:38]}…" → {want}', by.get(text) == (want, [want] if want else []), by.get(text))
    check('JRN-608: a Practical Chemistry chapter question → Chemistry|Practical Chemistry', by.get(q2[-2]['text'], (0,))[0] == 'Chemistry|Practical Chemistry', by.get(q2[-2]['text']))
    check('a Chemistry Experimental Skills question → Chemistry|Practical Chemistry (only it)', by.get(q3['text']) == ('Chemistry|Practical Chemistry', ['Chemistry|Practical Chemistry']), by.get(q3['text']))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e)[:200])
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        for r in bad:
            print('FAIL', r[0], r[2:] if len(r) > 2 else '', flush=True)
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
