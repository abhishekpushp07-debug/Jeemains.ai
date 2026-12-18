"""TEST-ONLY Phase 111 (REQ-737–747, Q-117 / Q-118): the one-time launch switches and "no AI by itself".
Disposable DB. A stand-in counts every AI-model call (astra._call + emergentintegrations LlmChat.send_message): no paid call is possible.
Run: cd /app/backend && python tests/launch_switches_iso111.py [idle_seconds, default 60]"""
import asyncio, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
for k in ('WITCIRCLE_APP_API', 'WITCIRCLE_SERVER_URL', 'WITCIRCLE_FEED_KEY', 'WITCARD_FEED_KEY', 'APP_SERVER_KEY'):
    os.environ.pop(k, None)   # production-like: no addresses, no keys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, _oj  # noqa: E402
from g5_accounts_iso43 import signup, num  # noqa: E402
from structure_iso173 import mkset, start, qs  # noqa: E402
from tejas import launch_switches as L, structure, astra  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

IDLE = int(sys.argv[1]) if len(sys.argv) > 1 else 60
AI = {'calls': 0, 'where': []}


def stand_in_ai():
    def counted(*a, **k):
        AI['calls'] += 1; AI['where'].append('astra')
        raise RuntimeError('stand-in: no AI in this suite')
    astra._call = counted
    try:
        from emergentintegrations.llm import chat
        async def send(self, *a, **k):
            AI['calls'] += 1; AI['where'].append('LlmChat')
            raise RuntimeError('stand-in: no AI in this suite')
        chat.LlmChat.send_message = send
    except Exception:  # noqa: BLE001
        pass


def d(r):
    j = _oj(r)
    return j.get('data', j) if isinstance(j, dict) else j


async def owner_browse(own):
    paths = ['/api/admin/switches', '/api/admin/witcircle-feed', '/api/admin/seo', '/api/admin/seo/neet', '/api/admin/app-keys', '/api/admin/app-files',
             f'/api/admin/choice/{L._choice_exam()}', '/api/admin/one-solution', '/api/admin/app-first', '/api/auth/me']
    return [(p, (await own.get(p)).status_code) for p in paths]


async def main():
    stand_in_ai()
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    SITE['launch_switches'] = False
    check('JeeLive (flag off): apply changes nothing and writes no marker', await L.apply_once() == [] and not await L.FLAGS.find_one({'_id': L.MARKER}))
    SITE['launch_switches'] = True
    t0 = AI['calls']
    changed = await L.apply_once()
    check('REQ-737: first start turns On all 10 safe switches, then writes the marker', sorted(changed) == sorted(s[0] for s in L.ON)
          and (await L.FLAGS.find_one({'_id': L.MARKER}) or {}).get('state') == 'done', changed)
    from tejas import db as TDB
    n_audit = await TDB.audits.count_documents({'action': 'Launch switch On (one time)', 'actor': L.BY})
    check('every change audited (one row per switch)', n_audit == len(changed), n_audit)
    check('Q-118: a second start changes nothing', await L.apply_once() == [])
    own, _ = await mkstaff('owner', 'own111')
    await L.FLAGS.update_one({'_id': 'one_solution'}, {'$set': {'on': False, 'by': 'owner'}})   # the owner turns one Off later
    await L.FLAGS.update_one({'_id': 'witcircle_feed'}, {'$set': {'on': False, 'by': 'owner'}})
    check('REQ-738: switches the owner turned Off stay Off after a restart', await L.apply_once() == []
          and not (await L.FLAGS.find_one({'_id': 'one_solution'}))['on'] and not (await L.FLAGS.find_one({'_id': 'witcircle_feed'}))['on'])
    await L.FLAGS.update_one({'_id': 'one_solution'}, {'$set': {'on': True}}); await L.FLAGS.update_one({'_id': 'witcircle_feed'}, {'$set': {'on': True}})
    s = d(await own.get('/api/admin/switches'))
    rows = {x['id']: x for x in s['switches']}
    check('Switches summary: the AI line, every ON switch On, every stays-Off switch Off, each with a reason and a link',
          s['ai_line'] == 'AI sirf aapke button dabane par chalta hai' and all(rows[i]['on'] for i, *_ in L.ON)
          and all(not rows[i]['on'] for i, *_ in L.OFF) and all(x['reason'] and x['link'].startswith('/super-admin') for x in rows.values()), [k for k, v in rows.items() if not v['reason']])
    stu, _ = await signup(num()); anon = client()
    check('summary: student 403, signed-out 401', (await stu.get('/api/admin/switches')).status_code == 403 and (await anon.get('/api/admin/switches')).status_code == 401)
    # what On does with no content and no keys (production-like)
    st = d(await anon.get('/api/witcircle/status'))
    check('Rank + Rapid Fire relay On: status says so; with no address every door is calm (503), never data', st == {'rank': True, 'rapid_fire': True}
          and (await stu.get('/api/witcircle/rapid-fire')).status_code == 503 and (await anon.get('/api/rank/neet')).status_code == 503, st)
    fv = await anon.get('/api/feed/v1')
    check('Witcircle feed On without its key: still refuses (no data out)', fv.status_code in (401, 403, 503) and 'records' not in fv.text, fv.status_code)
    rf = d(await stu.get('/api/rapid-fire/state'))
    check('Rapid Fire one sign-in On: /rapid-fire/state says on; the website hides the button while the arena link is empty (build value)', rf.get('one_sign_in') is True, rf)
    pl = d(await anon.get('/api/public/neet-ug/pyq'))
    sm = await anon.get('/api/pages/neet-ug/pyq/sitemap.xml')
    yr = await anon.get('/api/pages/neet-ug/pyq/2025')
    check('Google + PYQ pages On with no published PYQ: 0 pages, empty sitemap, year page 404 (nothing thin goes to Google)',
          pl.get('on') is False and pl.get('pages') == [] and '<url>' not in sm.text and yr.status_code == 404, (pl, yr.status_code))
    check('TEST scope stays Off (no TEST paper on Google)', not ((await L.FLAGS.find_one({'_id': 'seo_test'})) or {}).get('google_pages'))
    af = d(await anon.get('/api/app-first')); gl = await anon.get('/api/glimpse/catalog/exams'); gc = await anon.get('/api/glimpse/choice/home')
    check('App first On, empty DB: /app-first says on; the signed-out glimpses answer with names / counts only (no question text)',
          af.get('on') is True and gl.status_code == 200 and gc.status_code in (200, 404) and '"text"' not in gl.text + gc.text, (af, gl.status_code, gc.status_code))
    os1 = d(await own.get('/api/admin/one-solution'))
    check('One solution On (owner card): on, 0 places with an empty DB, and its note says new AI solutions are off site-wide', os1.get('on') is True and 'AI hal likhna abhi poori site par band' in os1.get('note', ''), {k: os1.get(k) for k in ('on', 'note')})
    gd, gs = d(await anon.get('/api/guides')), await anon.get('/api/guides/sitemap.xml')
    check('Guides with no published guide: an empty list and no guide URL in the sitemap', (gd.get('guides') if isinstance(gd, dict) else gd) in ([], None) and '/guides/' not in gs.text.split('<loc>', 1)[-1], (str(gd)[:80], gs.status_code))
    # Student Choice: empty pool → calm, never an empty test
    exam = L._choice_exam()
    home = d(await stu.get(f'/api/choice/home?exam={exam}'))
    check('Student Choice open (pick + random) with an empty pool: home says 0 questions', home.get('pick') and home.get('random') and home.get('questions') == 0, {k: home.get(k) for k in ('pick', 'random', 'questions')})
    mk = await stu.post('/api/choice/papers', json={'exam': exam, 'request_key': 'k111' + uuid.uuid4().hex[:10], 'mode': 'random', 'count': 3})
    n_att = await H.tdbmod.db.tejas_attempts.count_documents({}) if hasattr(H.tdbmod.db, 'tejas_attempts') else 0
    check('empty pool: a random paper is refused (422, Hinglish), no paper and no attempt made', mk.status_code == 422 and n_att == 0, (mk.status_code, mk.text[:90]))
    # seeded TEST pool: the owner publishes a chapter-wise test → it works by itself
    q = qs('p111', n=6)
    for i, x in enumerate(q):
        x['subject'] = 'Physics'
    from tejas.exam_profile import slug
    await structure.sections.update_one({'exam_slug': slug(), 'slug': 'chapters'}, {'$set': {'hidden': False}})   # the owner shows Chapter-wise when publishing
    await structure.visibility(force=True)
    sec = await structure.section_by_slug(slug(), 'chapters', None)
    await mkset('p111ch', exam='NEET UG', questions=q, test_kind='chapter', chapter_subject='Physics', chapter_number=2, chapter_title='02 Units and Measurements', catalog_section_id=sec['id'])
    from tejas import choice as CH
    CH._pool.update(value=None, at=0)
    home = d(await stu.get(f'/api/choice/home?exam={exam}'))
    mk = await stu.post('/api/choice/papers', json={'exam': exam, 'request_key': 'k111' + uuid.uuid4().hex[:10], 'mode': 'random', 'count': 3})
    sid = (d(mk) or {}).get('set_id') if mk.status_code == 200 else None
    check('seeded TEST pool (6 questions): home counts them and a random paper of 3 is made with no new switch', home.get('questions', 0) >= 3 and mk.status_code == 200 and sid, (home.get('questions'), mk.status_code, mk.text[:120]))
    if sid:
        r = await start(stu, sid)
        b = d(r) or {}
        check('the Choice paper starts with its 3 questions (never 0)', r.status_code in (200, 201) and len(b.get('questions') or []) == 3, (r.status_code, len(b.get('questions') or [])))
    # Q-117: no AI by itself: a startup run, the 15-minute upkeep, an idle period, a student journey, an owner browse
    from tejas import jobs
    try:
        await jobs.maintenance()
    except Exception as e:  # noqa: BLE001
        print('maintenance raised (counted anyway):', type(e).__name__)
    from tejas import matched_intake, bank_match
    await matched_intake.routine(); await bank_match.resume()
    for p in ('/api/auth/me', '/api/home', f'/api/choice/status?exam={exam}', '/api/witcircle/status', '/api/my/chapters', '/api/attempts'):
        await stu.get(p)
    browse = await owner_browse(own)
    t_end = time.monotonic() + IDLE
    while time.monotonic() < t_end:
        await asyncio.sleep(min(10, max(0.1, t_end - time.monotonic())))
    check(f'Q-117: 0 AI calls after the launch apply, an upkeep run, a student journey, an owner browse and {IDLE} s idle', AI['calls'] == t0 == 0, AI)
    print('owner browse statuses:', browse, flush=True)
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
