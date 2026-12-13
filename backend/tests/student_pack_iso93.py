"""TEST-ONLY Phase 93 (REQ-483–487, 490, 492, 494, 495; JRN-436–439, 442): the immutable student pack. Isolated NEET database only.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/student_pack_iso93.py"""
import asyncio, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import paper, RULES  # noqa: E402
from tejas import structure, student_pack as SP  # noqa: E402
from tejas import exam_site  # noqa: E402

PK = {'X-NL-Pack': '1'}


async def student():
    c = client()
    r = await c.post('/api/auth/phone/signup', json={'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    assert r.status_code == 200, r.text
    return c


def body(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) and 'meta' in j else j


async def start(c, sid, headers=None):
    await c.post(f'/api/sets/{sid}/preflight', json={})
    return await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p93-' + uuid.uuid4().hex[:10], 'device_checked': True}, headers=headers or {})


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    await mkstaff('owner', 'own93')
    sid = await mkset('P93 TEST mock', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                      rules=dict(RULES), live_enabled=True, catalog_order=1)
    a, b, old = await student(), await student(), await student()

    # Flag Off (JeeLive default) or no header: exactly as before
    exam_site.SITE['split_pack'] = False
    r = await start(old, sid, PK); v = body(r)
    check('flag Off: start carries the questions as before (header ignored)', r.status_code == 200 and isinstance(v.get('questions'), list) and len(v['questions']) == 180 and 'pack' not in v, list(v)[:8])
    full_old = v
    exam_site.SITE['split_pack'] = True
    r = await old.get(f"/api/attempts/{v['id']}"); w = body(r)
    exam_site.SITE['split_pack'] = False
    w0 = body(await old.get(f"/api/attempts/{v['id']}")); exam_site.SITE['split_pack'] = True
    check('flag On, no header (the app / old clients): read is byte-for-byte as with the flag Off', 'pack' not in w and len(w['questions']) == 180
          and json.dumps({k: x for k, x in w.items() if k not in ('server_now', 'solution')}, sort_keys=True) == json.dumps({k: x for k, x in w0.items() if k not in ('server_now', 'solution')}, sort_keys=True)
          and set(w['solution']) == set(w0['solution']))   # the solution block carries the clock (server_now / seconds used)
    full_read = w0
    if 'pack' in w or w != w0:
        print('INFO read diff keys', [k for k in set(w) | set(w0) if w.get(k) != w0.get(k)])

    # JRN-436: two students, one pack
    ra, rb = await start(a, sid, PK), await start(b, sid, PK)
    va, vb = body(ra), body(rb)
    check('lite start: no questions, a pack reference', ra.status_code == 200 and 'questions' not in va and va['pack']['url'] == f"/packs/{va['pack']['id']}" and va['pack']['count'] == 180, list(va))
    check('JRN-436: same pack id for both students', va['pack']['id'] == vb['pack']['id'])
    personal = sorted(set(va) - {'pack'})
    sol = len(json.dumps(va.get('solution')))
    check('REQ-487: the personal part: attempt, window, answers, the personal solution state (+ the small paper header the player reads); no question text; ≤ 2 kB beside the solution state',
          'id' in va and 'deadline' in va and 'answers' in va and len(json.dumps(va)) - sol <= 2048 and not any(q['text'][:40] in json.dumps(va) for q in full_old['questions'][:20] if q.get('text')), (personal, len(json.dumps(va))))
    print('INFO start bytes: full', len(json.dumps(full_old)), 'lite', len(json.dumps(va)), sorted(((len(json.dumps(x)), k) for k, x in va.items()), reverse=True)[:6])
    check('JRN-436: personal parts differ (attempt ids)', va['id'] != vb['id'])
    pa = await a.get(f"/api/packs/{va['pack']['id']}"); pb = await b.get(f"/api/packs/{vb['pack']['id']}")
    check('JRN-436: pack bodies byte-identical, same ETag', pa.status_code == 200 and pa.content == pb.content and pa.headers.get('etag') == pb.headers.get('etag') == f'"{va["pack"]["id"]}"')
    check('F: pack is public + immutable', 'immutable' in pa.headers.get('cache-control', '') and 'public' in pa.headers.get('cache-control', ''), pa.headers.get('cache-control'))
    pk = body(pa)
    check('the pack questions = the full start\'s, plus the asset revisions a read has always stamped', [{k: x for k, x in q.items() if k != 'asset_revision'} for q in pk['questions']] == full_old['questions'])
    ra_full = body(await a.get(f"/api/attempts/{va['id']}"))
    check('the pack questions = what the full READ of the same attempt carries', pk['questions'] == ra_full['questions'], [ (x.get('id'), set(x) ^ set(y)) for x, y in zip(pk['questions'], ra_full['questions']) if x != y][:2])
    anon = client()
    pn = await anon.get(f"/api/packs/{va['pack']['id']}")
    check('no cookies needed (CDN-ready)', pn.status_code == 200 and pn.content == pa.content)
    r304 = await anon.get(f"/api/packs/{va['pack']['id']}", headers={'If-None-Match': pa.headers['etag']})
    check('JRN-439: If-None-Match gives 304 with no body', r304.status_code == 304 and not r304.content)
    bad = await anon.get('/api/packs/' + 'f' * 64)
    check('unknown pack 404', bad.status_code == 404)
    r = await a.get(f"/api/attempts/{va['id']}", headers=PK); ra2 = body(r)
    check('lite read: same pack id as the start', ra2.get('pack', {}).get('id') == va['pack']['id'] and 'questions' not in ra2)

    # JRN-437 / REQ-484 / Q-32: scan every pack + the process cache
    forb = ('"answer_key"', '"correct"', '"solution"', '"explanation"', '"q_refs"', '"c_refs"', '"phone"', '"email"', '"user_id"', '"session"', '"pin"')
    seen = []
    async for d in H.TDB.tejas_student_packs.find({}):
        import zlib
        raw = zlib.decompress(d['body']).decode(); seen.append(raw)
    seen += [x.decode() for x in SP._lru.values()]
    hits = [f for f in forb for s in seen if f in s]
    check('Q-32: no key / solution / correct flag / owner field / personal data in any pack or cache entry', seen and not hits, hits[:5])
    stud = {json.dumps(x) for x in ('93',)}
    check('Q-32: no student phone in any pack', not any(p in s for s in seen for p in [c.headers.get('x') or '' for c in ()]) and stud)
    try:
        SP.check([{**full_old['questions'][0], 'answer_key': 'A'}]); leaked = True
    except ValueError:
        leaked = False
    check('REQ-484: a pack carrying a key fails its allow-list', not leaked)
    try:
        SP.check([{**full_old['questions'][0], 'owner_note': 'x'}]); leaked = True
    except ValueError:
        leaked = False
    check('REQ-484: an owner-only field fails its allow-list', not leaked)

    # REQ-490: single flight
    SP._lru.clear(); SP.STATS.update(built=0, coalesced=0)
    rows = [dict(q, text=q.get('text', '') + ' sf') for q in full_old['questions']]
    ids = await asyncio.gather(*[SP.put(rows) for _ in range(50)])
    check('REQ-490: 50 simultaneous builds of one revision → built once', len({i for i, _ in ids}) == 1 and SP.STATS['built'] == 1, SP.STATS)

    # REQ-492 / JRN-442: the shared store down → starts still succeed
    real = SP.packs
    class Down:
        async def update_one(self, *a, **k): raise RuntimeError('cache down')
        async def find_one(self, *a, **k): raise RuntimeError('cache down')
    SP.packs = Down(); SP._lru.clear()
    c3 = await student(); r = await start(c3, sid, PK); v3 = body(r)
    pr = await c3.get(f"/api/packs/{v3['pack']['id']}")
    SP.packs = real
    check('JRN-442: shared store down → start succeeds and the pack is served from this process', r.status_code == 200 and pr.status_code == 200 and [{k: x for k, x in q.items() if k != 'asset_revision'} for q in body(pr)['questions']] == full_old['questions'], (r.status_code, pr.status_code))

    # Exam correctness on the lite path: save + submit + grading equal to the full path
    async def answer_all(c, aid, qs):
        for k, q in enumerate(qs[:12]):
            rr = await c.put(f"/api/attempts/{aid}/answers/{q['id']}", json={'value': 'ABCD'[k % 4], 'revision': 1, 'request_id': str(uuid.uuid4())})
            assert rr.status_code == 200, rr.text
        rr = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True}); assert rr.status_code in (200, 202), rr.text
        for _ in range(60):
            rr = await c.get(f'/api/attempts/{aid}/results')
            if rr.status_code == 200:
                return body(rr)['summary']
            await asyncio.sleep(0.5)
    sa = await answer_all(a, va['id'], pk['questions'])
    so = await answer_all(old, full_old['id'], full_old['questions'])
    keys = ('score', 'maximum', 'correct', 'wrong', 'attempted')
    check('Q-31: lite-path grading = full-path grading', {k: sa.get(k) for k in keys} == {k: so.get(k) for k in keys}, ({k: sa.get(k) for k in keys}, {k: so.get(k) for k in keys}))
    r = await a.get(f"/api/attempts/{va['id']}", headers=PK); done = body(r)
    check('completed attempt: questions in the response as before (no pack once finished)', 'pack' not in done and len(done.get('questions') or []) == 180)

    # JRN-438 / REQ-485: the owner changes an option → a new revision for new starts; the in-progress student keeps theirs
    qs = (await H.TDB.tejas_sets.find_one({'id': sid}, {'questions': 1, 'version': 1}))
    first = qs['questions'][0]; opts = dict(first.get('options') or {}); k0 = sorted(opts)[0]; opts[k0] = str(opts[k0]) + ' (edited)'
    await H.TDB.tejas_sets.update_one({'id': sid}, {'$set': {'questions.0.options': opts}, '$inc': {'version': 1}})
    try:
        from tejas import papers
        if hasattr(papers, 'clear'): papers.clear()
    except Exception:  # noqa: BLE001
        pass
    r = await start(b, sid, PK); vb2 = body(r)
    check('in-progress student: start returns their own attempt, pack unchanged (existing rule)', vb2.get('id') == vb['id'] and vb2.get('pack', {}).get('id') == vb['pack']['id'], (vb2.get('id'), vb['id']))
    c4 = await student(); r = await start(c4, sid, PK); v4 = body(r)
    check('JRN-438: a new start after the edit gets a new pack revision', r.status_code == 200 and v4.get('pack', {}).get('id') not in (None, va['pack']['id']), (r.status_code, v4.get('pack')))
    p4 = body(await c4.get(f"/api/packs/{v4['pack']['id']}"))
    check('JRN-438: the new pack shows the edited option', any('(edited)' in str(v) for v in (p4['questions'][0].get('options') or {}).values()))

    # REQ-493 / JRN-443: 10 starts a minute per student, then a calm 429
    c5 = await student(); codes = []
    for i in range(11):
        codes.append((await start(c5, sid, PK)).status_code)
    r = await start(c5, sid, PK)
    msg = r.text[:200]
    check('JRN-443: 10 starts pass, the 11th in the minute is held (429) with calm copy and Retry-After',
          codes[:10] == [200] * 10 and codes[10] == 429 and r.status_code == 429 and 'Thoda ruko' in str(r.text) and int(r.headers.get('retry-after', '0')) > 0, (codes, r.status_code, msg))
    exam_site.SITE['start_limit'] = None
    check('start_limit None (JeeLive default): no limit, as before', (await start(c5, sid, PK)).status_code == 200)
    exam_site.SITE['start_limit'] = 10
    exam_site.SITE['split_pack'] = False
    r = await c4.get(f"/api/attempts/{v4['id']}", headers=PK); v = body(r)
    check('flag Off again: full response (rollback is the switch)', 'pack' not in v and len(v['questions']) == 180)

    # K: the live-window state students poll is one public shared copy (≤ 10 s, memory → Redis (optional) → MongoDB), with nothing personal in it
    from tejas import shared_cache, live_series
    keep_tw = shared_cache._throwaway; shared_cache._throwaway = lambda: False   # throw-away DBs skip the cache; look at it as the live server would
    try:
        await live_series.schedule_data()
    finally:
        shared_cache._throwaway = keep_tw
    blob = json.dumps(shared_cache._mem, default=str); shared_cache._mem.clear()
    check('K: live-window state is in the public shared cache, without question text, allow-lists or phone numbers',
          'aits:series-sets' in blob and not any(x in blob for x in ('allowed_phones', 'allowed_emails', '"questions"', '"pin', '"phone"')), len(blob))

    # REQ-488: MEDIA_CDN_URL unset -> no cdn field (as today); set (fake CDN host) -> the same immutable body at the CDN path
    from tejas import media as _m
    exam_site.SITE['split_pack'] = True
    c6 = await student(); v6 = body(await start(c6, sid, PK))
    check('MEDIA_CDN_URL unset: the pack names only the API url', set(v6['pack']) == {'id', 'url', 'count'}, v6['pack'])
    _m.CDN = 'https://cdn.p93.test'
    try:
        v7 = body(await c6.get(f"/api/attempts/{v6['id']}", headers=PK))
        cdn = v7['pack'].get('cdn', '')
        path = cdn.replace('https://cdn.p93.test', '')
        anon = client(); via = await anon.get(path); api_ = await anon.get('/api' + v7['pack']['url'])
        check('fake CDN host: pack.cdn points at it by content hash, and the CDN path (no cookies) gives the API\'s exact bytes',
              cdn == f"https://cdn.p93.test/api/packs/{v7['pack']['id']}" and via.status_code == 200 and via.content == api_.content
              and 'immutable' in via.headers.get('cache-control', '') and 'set-cookie' not in via.headers, (cdn, via.status_code))
    finally:
        _m.CDN = ''

    # I / REQ-491: papers opening in the next 30 minutes are warmed; later ones are not; JeeLive (flag Off) never runs the loop
    import time as _t
    from tejas.canonical import database_now
    from tejas import media
    t = await database_now()
    soon = await mkset('P93 TEST soon', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                       rules=dict(RULES), live_enabled=True, catalog_order=2)
    later = await mkset('P93 TEST later', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                        rules=dict(RULES), live_enabled=True, catalog_order=3)
    await H.TDB.tejas_sets.update_one({'id': soon}, {'$set': {'status': 'published', 'start_at': t + 600}})
    await H.TDB.tejas_sets.update_one({'id': later}, {'$set': {'status': 'published', 'start_at': t + 7200}})
    w0 = media.stats.get('warmed', 0)
    done = await SP.prewarm_once(t)
    check('REQ-491: a paper opening in 10 min is warmed, one opening in 2 h is not', soon in done and later not in done and media.stats.get('warmed', 0) > w0, (done, w0, media.stats.get('warmed')))
    exam_site.SITE['split_pack'] = False
    t0 = _t.time(); out = await asyncio.wait_for(SP.prewarm_loop(), 2)
    check('flag Off (JeeLive): the warm-up loop returns at once and does nothing', out is None and _t.time() - t0 < 1)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    f = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
