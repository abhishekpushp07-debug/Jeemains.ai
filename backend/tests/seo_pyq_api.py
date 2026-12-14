"""TEST-ONLY (6 Dec 2026) SEO Phase 1 pocket 2: /api/public/pyq*, /api/admin/seo. Isolated DB (iso_harness_book170): two real PYQ papers
copied read-only from the preview DB, scripted Matched readings (no AI), a TEST owner and a TEST reviewer. Pictures: render_crop is replaced
by a tiny test PNG (crop rendering itself is older, tested code). Drops only its own DB.
Run: cd /app/backend && python tests/seo_pyq_api.py"""
import asyncio, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as B  # noqa: E402  (imports the harness first: isolated DB)
from book_publishing_iso170 import H, check, client, mkstaff  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
import os  # noqa: E402

TITLES = ['JEE Main PYQ · 22 Jan 2025 · Shift 1', 'JEE Main PYQ · 21 Jan 2026 · Shift 2']


def read(stem='A block of mass $m$ slides on a rough incline of angle $\\theta$. Find its acceleration.', options=('$g\\sin\\theta$', '$g\\cos\\theta$', '$g(\\sin\\theta-\\mu\\cos\\theta)$', '$0$'),
         steps=({'title': 'Forces', 'work': 'Along the incline: $mg\\sin\\theta-\\mu mg\\cos\\theta=ma$.'},), agrees=True, problems=()):
    return {'stem': stem, 'options': list(options), 'visual': {'type': 'None', 'description': ''}, 'key_agrees': agrees, 'problems': list(problems),
            'solution': {'concept': 'Newton second law', 'steps': list(steps), 'answer': 'C', 'insight': 'Resolve along the incline.', 'shortcut': None, 'seconds': 60},
            'paths': [{'family': 'Laws of Motion', 'topic': 'Friction', 'subtopic_family': 'Incline', 'is_new': False}]}


async def main():
    src = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    sets = [s async for s in src.tejas_sets.find({'title': {'$in': TITLES}}, {'_id': 0})]
    check('two real PYQ papers copied from the preview DB (read only)', len(sets) == 2, [s.get('title') for s in sets])
    await H.TDB.tejas_sets.insert_many([dict(s) for s in sets])
    fids = sorted({f for s in sets for f in s.get('file_ids') or []})
    await H.TDB.tejas_files.insert_many([f async for f in src.tejas_files.find({'id': {'$in': fids}})])
    a = next(s for s in sets if '2025' in s['title'])
    b = next(s for s in sets if '2026' in s['title'])
    qa = {q['number']: q for q in a['questions']}
    qb = {q['number']: q for q in b['questions']}
    mcq = [n for n in sorted(qa) if qa[n]['type'] == 'mcq' and qa[n].get('disposition') == 'standard'][:6]
    num = next(n for n in sorted(qa) if qa[n]['type'] == 'integer')
    own, _ = await mkstaff('owner', 'seo')
    rev, _ = await mkstaff('reviewer', 'seo')
    anon = client()

    r = await anon.get('/api/public/pyq')
    check('switch Off: list is empty and says Off', r.status_code == 200 and r.json() == {'on': False, 'papers': []}, r.text)
    for path in ('/api/public/pyq/2025-jan-22-shift-1', '/api/media/pyq/2025-jan-22-shift-1/%d/q.webp' % mcq[0]):
        r = await anon.get(path)
        check('switch Off: 404 ' + path.split('/api')[1], r.status_code == 404, r.status_code)
    check('bad address: 422', (await anon.get('/api/public/pyq/2025-jan-22')).status_code == 422)
    check('owner screen without sign-in: 401', (await anon.get('/api/admin/seo')).status_code == 401)
    r = await rev.put('/api/admin/seo', json={'google_pages': True, 'pyq': True})
    check('a reviewer cannot turn it On (403)', r.status_code == 403, r.status_code)
    r = await rev.get('/api/admin/seo')
    check('a reviewer cannot read the owner screen (403)', r.status_code == 403, r.status_code)
    r = await own.put('/api/admin/seo', json={'google_pages': True, 'pyq': False})
    check('master On alone keeps pages off', r.status_code == 200 and (await anon.get('/api/public/pyq')).json()['on'] is False, r.text)
    r = await own.put('/api/admin/seo', json={'google_pages': True, 'pyq': True, 'extra': 1})
    check('unknown field refused (422)', r.status_code == 422, r.status_code)
    r = await own.put('/api/admin/seo', json={'google_pages': True, 'pyq': True})
    check('owner turns both On', r.status_code == 200 and r.json()['google_pages'] and r.json()['pyq'] and 'On' in r.json()['message'], r.text)
    check('the switch is audited', await H.TDB.tejas_audits.count_documents({'action': 'SEO switches'}) == 2)
    r = (await anon.get('/api/public/pyq')).json()
    check('On but nothing read yet: no paper listed', r == {'on': True, 'papers': []}, r)
    st = (await own.get('/api/admin/seo')).json()
    check('owner screen: 150 questions, 0 ready, all held as unread', st['total'] == 150 and st['ready'] == 0 and {h['reason'] for h in st['held']} <= {'unread', 'bonus'}, {k: st[k] for k in ('total', 'ready')})

    rows = [(a, qa[mcq[0]], read(), 'read'), (a, qa[mcq[1]], read(agrees=False), 'read'), (a, qa[mcq[2]], read(options=('x', 'y', 'z')), 'read'),
            (a, qa[mcq[3]], read(steps=()), 'read'), (a, qa[mcq[4]], read(problems=('cut-off figure',)), 'read'), (a, qa[mcq[5]], read(), 'gone'),
            (a, qa[num], read(stem='Find the number of integers $n$ with $1\\le n\\le 20$ and $n^2+1$ prime.', options=()), 'shortlisted'),
            (b, qb[1], read(stem='short'), 'read')]
    await H.TDB.tejas_matched_reals.insert_many([{'_id': f"{s['id']}:{q['id']}", 'paper': s['id'], 'set_id': s['id'], 'qid': q['id'], 'stage': stage, 'read': rd}
                                                  for s, q, rd, stage in rows])
    from tejas import seo_pyq
    seo_pyq._cache.clear()
    r = (await anon.get('/api/public/pyq')).json()
    check('only the paper with passing questions is listed', [p['slug'] for p in r['papers']] == ['2025-jan-22-shift-1'], r)
    p = r['papers'][0]
    check('paper names', p['name'] == 'JEE Main 22 Jan 2025 Shift 1' and p['date'] == '22 Jan 2025' and p['session'] == 'January' and p['year'] == 2025 and p['total'] == 75, p)
    check('2 ready: the good MCQ and the good numerical', p['ready'] == 2 and [q['n'] for q in p['questions']] == sorted([mcq[0], num]), p['questions'])
    check('list without full=1 has only number + subject', all(set(q) == {'n', 'subject'} for q in p['questions']), p['questions'])
    full = (await anon.get('/api/public/pyq?full=1')).json()['papers'][0]['questions']
    m = next(q for q in full if q['n'] == mcq[0])
    n = next(q for q in full if q['n'] == num)
    check('MCQ: stem, 4 options, official key, steps, chapter', m['type'] == 'mcq' and len(m['options']) == 4 and m['answer'] == [qa[mcq[0]]['answer']]
          and m['solution']['steps'][0]['work'] and m['chapter'] == 'Laws of Motion' and m['stem'].startswith('A block'), m)
    check('numerical: no options, its key', n['type'] == 'numerical' and n['options'] == [] and n['answer'] == [str(qa[num]['answer'])], n)
    blob = str(full)
    check('nothing private leaks (_qid, _set, held, ids, refs)', not any(k in blob for k in ("'_qid'", "'_set'", "'held'", 'q_refs', 's_refs', qa[mcq[0]]['id'], a['id'])), blob[:300])
    r = await anon.get('/api/public/pyq/2025-jan-22-shift-1')
    check('paper endpoint: 2 questions', r.status_code == 200 and [q['n'] for q in r.json()['questions']] == sorted([mcq[0], num]), r.text[:300])
    check('paper with no ready question: 404', (await anon.get('/api/public/pyq/2026-jan-21-shift-2')).status_code == 404)
    st = (await own.get('/api/admin/seo')).json()
    c = {h['reason']: h['count'] for h in st['held_counts']}
    check('owner sees each held reason', st['ready'] == 2 and c.get('key') == 1 and c.get('options') == 1 and c.get('solution') == 1 and c.get('problems') == 1
          and c.get('stem') == 1 and c.get('unread', 0) == 150 - 2 - 5 - c.get('bonus', 0), c)
    check('held rows say why in Hinglish', all(h['why'] and h['paper'] for h in st['held']), st['held'][:2])

    from tejas import derivatives
    from PIL import Image
    buf = io.BytesIO(); Image.new('RGB', (40, 20), 'white').save(buf, 'PNG'); png = buf.getvalue()
    real, derivatives.render_crop = derivatives.render_crop, lambda f, ref, scale=2: png
    try:
        r = await anon.get('/api/media/pyq/2025-jan-22-shift-1/%d/q.webp' % mcq[0])
        img = Image.open(io.BytesIO(r.content)) if r.status_code == 200 else None
        check('question picture: WebP, cached publicly a day, no noindex header', r.status_code == 200 and r.headers['content-type'] == 'image/webp' and img.format == 'WEBP'
              and 'max-age=86400' in r.headers.get('cache-control', '') and 'x-robots-tag' not in r.headers, dict(r.headers))
        r = await anon.get('/api/media/pyq/2025-jan-22-shift-1/%d/s.webp' % mcq[0])
        check('solution picture: 200', r.status_code == 200, r.status_code)
        r = await anon.get('/api/media/pyq/2025-jan-22-shift-1/%d/q.webp' % mcq[1])
        check('held question picture: 404', r.status_code == 404, r.status_code)
        check('bad part: 422', (await anon.get('/api/media/pyq/2025-jan-22-shift-1/%d/x.webp' % mcq[0])).status_code == 422)
        r = await anon.get('/api/public/pyq')
        check('data answers keep private, no-store', 'no-store' in r.headers.get('cache-control', ''), r.headers.get('cache-control'))
    finally:
        derivatives.render_crop = real
    r = await own.put('/api/admin/seo', json={'google_pages': False, 'pyq': True})
    check('master Off: at once empty again', (await anon.get('/api/public/pyq')).json() == {'on': False, 'papers': []} and 'Off' in r.json()['message'])
    check('nothing else written: sets and readings unchanged', await H.TDB.tejas_sets.count_documents({}) == 2 and await H.TDB.tejas_matched_reals.count_documents({}) == 8)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('completed without exception', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in B.RESULTS if not r[1]]
        print('dropped', H.TEST_DB)
        print(f'TOTAL {len(B.RESULTS)} PASS {len(B.RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
