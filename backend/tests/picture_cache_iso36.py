"""TEST-ONLY Phase 36 S1 (REQ-323, JRN-298): picture caching. A paper's question pictures go out as public parts named by the paper's content
hash (+ the picture number after a replacement) and a signature; a complete part carries "public, max-age=31536000, s-maxage=<link life>, immutable";
a part with a missing picture, the private pack, a private question picture and owner files are never cached. A replacement changes the name.
Disposable DB; storage mocked in memory; no AI. Part first byte (cold / warm) on this ASGI app is measured.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/picture_cache_iso36.py   (drops only its own disposable database)
"""
import asyncio, json, os, re, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, client  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from publish_neet_iso35 import status, student  # noqa: E402
from tejas import structure, media, pictures  # noqa: E402

OUT, DB = {}, H.TDB
PRIVATE = 'private, no-store'


def age_of(cc, key):
    m = re.search(rf'(?:^|[ ,]){key}=(\d+)', cc or '')
    return int(m[1]) if m else None


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own36c')
    base = await read(own, 'base', 'TEST NEET cache base'); mid = base['mocks'][0]['_id']
    await status(own, 'book_mock', mid, 'live')
    sid = (await DB.tejas_book_mocks.find_one({'_id': mid}))['set_id']
    stu = await student('Cache')
    await stu.post(f'/api/sets/{sid}/preflight', json={})
    a = (await stu.post(f'/api/sets/{sid}/start', json={'start_key': 'k36c-' + str(time.time()), 'device_checked': True})).json(); aid = a['id']
    links = (await stu.get(f'/api/attempts/{aid}/assets/links')).json()
    parts = links.get('parts', [])
    pack_id = parts[0].split('/')[4] if parts else ''
    check('JRN-298 the paper\'s pictures go out as public parts named by the paper\'s content hash (64 hex) and a signature', len(parts) == 15 and re.fullmatch(r'[0-9a-f]{64}', pack_id) and
          all(p.startswith(f'/api/media/pack/{pack_id}/') and p.endswith('.bin') for p in parts), parts[:1])
    anon = client(); anon.cookies.clear()
    times, heads = [], []
    for _ in range(2):
        t = time.perf_counter(); r = await anon.get(parts[0]); times.append(round((time.perf_counter() - t) * 1000, 1)); heads.append(dict(r.headers))
    cc = heads[0].get('cache-control', '')
    OUT['part'] = {'cache_control': cc, 'first_ms': times, 'bytes': len(r.content)}
    check('JRN-298 a complete part: public, max-age a year, immutable', r.status_code == 200 and cc.startswith('public, ') and age_of(cc, 'max-age') == 31536000 and 'immutable' in cc, cc)
    check('JRN-298 …a shared cache (CDN) keeps it no longer than its signed link lives (s-maxage ≤ 1 day)', 0 < (age_of(cc, 's-maxage') or 0) <= 86400, cc)
    check('JRN-298 the part is fetched without cookies and sets none; same ETag twice', 'set-cookie' not in heads[0] and heads[0].get('etag') == heads[1].get('etag') and heads[0].get('etag'), heads[0].get('etag'))
    check('the part carries no answers', b'"answer"' not in r.content and b'"key"' not in r.content)
    bad = await anon.get(parts[0][:-6] + 'AAAAA.bin')
    check('JRN-298 a wrong signature is 404 and never cached', bad.status_code == 404 and bad.headers.get('cache-control') == PRIVATE, (bad.status_code, bad.headers.get('cache-control')))
    # a part with a missing picture is never cached (a CDN never keeps a broken copy)
    m = re.fullmatch(r'/api/media/pack/[0-9a-f]{64}/(\d+)-(\d+)-(\d+)-(\d+)-(?:v\d+-)?[A-Za-z0-9_-]{22}\.bin', parts[1])
    media._parts.clear()
    real = media._render
    media._render = lambda sources, part, webp=False: real(sources, part, webp)[:-1]
    try:
        r2 = await anon.get(parts[1])
    finally:
        media._render = real; media._parts.clear()
    check('JRN-298 a part with a picture that could not be read: no-store', m and r2.status_code == 200 and r2.headers.get('cache-control') == 'no-store', (r2.status_code, r2.headers.get('cache-control')))
    # private: the pack, one question picture, the owner's page render and file download
    q0 = (await DB.tejas_sets.find_one({'id': sid}))['questions'][0]['id']
    pv = {'pack': await stu.get(f'/api/attempts/{aid}/assets/pack?offset=0&limit=12'), 'question_picture': await stu.get(f'/api/attempts/{aid}/questions/{q0}/asset/question/0'),
          'links': await stu.get(f'/api/attempts/{aid}/assets/links')}
    bid = base['b']['id']
    pv['owner_original_page'] = await own.get(f'/api/admin/books/{bid}/pages/1/image')
    shown = {k: (v.status_code, v.headers.get('cache-control')) for k, v in pv.items() if v is not None}
    OUT['private'] = shown
    check('JRN-298 the private pack, a private question picture and the links list: private, no-store (status 200)', all(shown[k] == (200, PRIVATE) for k in ('pack', 'question_picture', 'links')), shown)
    check('JRN-298 a page of the owner\'s private original PDF is never cached (private, no-store)', shown['owner_original_page'] == (200, PRIVATE), shown.get('owner_original_page'))
    chap = await own.get(f'/api/admin/master/chapters/{bid}/asset/page/1')
    check('JRN-298 owner-only page pictures of a book are never cached (private, no-store or 404 off ChapterSplit)', chap.headers.get('cache-control') == PRIVATE, (chap.status_code, chap.headers.get('cache-control')))
    # a replacement changes the name
    before = set(parts); pictures._newer(pictures.number() + 1)
    after = (await stu.get(f'/api/attempts/{aid}/assets/links')).json().get('parts', [])
    check('JRN-298 after saved pictures are replaced, every part gets a new name (v<number>-), so no stale picture is served', after and not before & set(after) and all('-v' in p for p in after), after[:1])
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:2000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
