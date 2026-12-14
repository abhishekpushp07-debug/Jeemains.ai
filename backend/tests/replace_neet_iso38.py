"""TEST-ONLY Phase 38a (REQ-333..335, 337 part; JRN-307, 308, 309, 312): Picture badlo on a NEET TEST book. Draft: the question picture from a
15 MB PDF (chunked, crop, preview, Replace), an option piece and a solution picture; "Machine wala wapas" on one. Live: one picture switched in
place: the epoch is bumped, the paper's pack id is unchanged, every part gets a new name carrying the new content hash, the old link answers 404
and is in no list, and the student gets the new bytes. A byte-identical picture already on another question is refused (409). S1: storage delete
takes only an item's own folder under neetlive/ and refuses every other path (asserted). Disposable DB; storage mocked; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/replace_neet_iso38.py   (drops only its own disposable database)
"""
import asyncio, hashlib, io, json, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, client  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from publish_neet_iso35 import status, student  # noqa: E402
from replace_iso300 import png, send, problems, replace, epoch_n  # noqa: E402
from tejas import structure  # noqa: E402
import tejas_storage as S  # noqa: E402
import fitz  # noqa: E402

DB, OUT = H.TDB, {}
sha = lambda b: hashlib.sha256(b).hexdigest()   # noqa: E731


def big_pdf(mb=15):
    """A one-page TEST PDF of about `mb` MB: a noise picture (it does not compress) with a TEST label."""
    from PIL import Image, ImageDraw
    side = int((mb * 1024 * 1024 / 3) ** .5)
    im = Image.frombytes('RGB', (side, side), os.urandom(side * side * 3)); ImageDraw.Draw(im).rectangle((0, 0, side, side // 3), fill='white')
    ImageDraw.Draw(im).text((40, 40), 'TEST 15 MB replacement page', fill='black')
    b = io.BytesIO(); im.save(b, 'PNG', compress_level=0)
    d = fitz.open(); p = d.new_page(width=800, height=800); p.insert_image(p.rect, stream=b.getvalue()); raw = d.tobytes(deflate=False); d.close()
    return raw


def pick(p):
    return next(q for q in p['questions'] if q.get('c_refs') and q.get('s_refs') and q.get('q_refs'))


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own38'); rev, _ = await mkstaff('reviewer', 'rev38')
    base = await read(own, 'base', 'TEST NEET picture badlo'); bid = base['b']['id']; mid = base['mocks'][0]['_id']
    p = await problems(own, bid, mid); qs = [q for q in p['questions'] if (q.get('cut') or {}).get('status') in ('ok', 'manual', 'trim')]
    check('fixture: a NEET Draft mock whose questions are cut (question, option pieces)', len(qs) >= 3, (len(qs), [q.get('cut') for q in p['questions'][:2]]))
    # ---- E: a 15 MB PDF, chunked
    raw = big_pdf(); OUT['pdf_mb'] = round(len(raw) / 1048576, 1)
    t = time.perf_counter(); r, src = await send(own, bid, mid, raw, 'TEST_q_15mb.pdf'); OUT['upload_secs'] = round(time.perf_counter() - t, 2)
    check('E/JRN-307 a 15 MB PDF uploads in chunks (sha-checked parts) and opens', r.status_code == 200 and r.json().get('kind') == 'pdf' and 14 <= len(raw) / 1048576 <= 20 and len(raw) // src['chunk_size'] >= 20,
          (r.status_code, r.text[:160], OUT['pdf_mb']))
    over = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/sources', json={'filename': 'x.pdf', 'size': 21 * 1024 * 1024, 'sha256': 'a' * 64})
    check('E over 20 MB is refused', over.status_code == 422, over.status_code)
    pg = await own.get(f"/api/admin/books/{bid}/mocks/{mid}/replace/sources/{src['id']}/page/1")
    check('F the page shows for cropping (owner-only, never cached)', pg.status_code == 200 and pg.content[:4] == b'\x89PNG' and pg.headers.get('cache-control') == 'private, no-store', pg.headers.get('cache-control'))
    # ---- B / F: question picture: preview, then Replace
    q = qs[0]
    pr = await replace(own, bid, mid, p['revision'], q['id'], 'question:0', src['id'], rect=(0.05, 0.4, 0.95, 0.9))
    check('F/JRN-307 preview: the cropped picture as students will get it, nothing saved yet', pr.status_code == 200 and pr.json()['image'].startswith('data:image/png;base64,')
          and (await problems(own, bid, mid))['revision'] == p['revision'], (pr.status_code, pr.text[:120]))
    r = await replace(own, bid, mid, p['revision'], q['id'], 'question:0', src['id'], rect=(0.05, 0.4, 0.95, 0.9), save=True)
    p = await problems(own, bid, mid); q = next(x for x in p['questions'] if x['id'] == q['id'])
    check('B/JRN-307 the question picture is replaced on the Draft', r.status_code == 200 and 'question:0' in q.get('replaced', []), (r.status_code, r.text[:160], q.get('replaced')))
    # ---- C / D: one option piece, one solution picture (from images)
    _, s_opt = await send(own, bid, mid, png('TEST new option A', (700, 220)), 'opt.png')
    _, s_sol = await send(own, bid, mid, png('TEST new solution', (900, 400)), 'sol.png')
    r1 = await replace(own, bid, mid, p['revision'], q['id'], 'piece:A', s_opt['id'], save=True); p = await problems(own, bid, mid)
    r2 = await replace(own, bid, mid, p['revision'], q['id'], 'solution:0', s_sol['id'], save=True); p = await problems(own, bid, mid)
    q = next(x for x in p['questions'] if x['id'] == q['id'])
    check('C/D/JRN-307 an option piece and a solution picture are replaced', r1.status_code == r2.status_code == 200 and set(q['replaced']) >= {'question:0', 'piece:A', 'solution:0'},
          (r1.status_code, r2.status_code, q['replaced']))
    # ---- G: Machine wala wapas
    u = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q['id'], 'target': 'piece:A'}); p = await problems(own, bid, mid)
    q = next(x for x in p['questions'] if x['id'] == q['id'])
    check('G/JRN-307 "Machine wala wapas" brings the machine piece back (the other two stay)', u.status_code == 200 and set(q['replaced']) == {'question:0', 'solution:0'}, (u.status_code, q['replaced']))
    check('only the owner replaces (reviewer 403)', (await replace(rev, bid, mid, p['revision'], q['id'], 'piece:B', s_opt['id'], save=True)).status_code == 403)
    # ---- I: byte-identical picture already on another question → 409
    other = next(x for x in qs if x['id'] != q['id'])
    r = await replace(own, bid, mid, p['revision'], other['id'], 'question:0', src['id'], rect=(0.05, 0.4, 0.95, 0.9), save=True)
    check('I/JRN-309 the same picture (byte for byte) on another question is refused with 409 and its reason', r.status_code == 409 and 'pehle se lagi hai' in r.text, (r.status_code, r.text[:200]))
    # ---- H: Live switch
    await status(own, 'book_mock', mid, 'live')
    sid = (await DB.tejas_book_mocks.find_one({'_id': mid}))['set_id']
    stu = await student('Badlo'); await stu.post(f'/api/sets/{sid}/preflight', json={})
    aid = (await stu.post(f'/api/sets/{sid}/start', json={'start_key': 'k38-' + uuid.uuid4().hex[:10], 'device_checked': True})).json()['id']
    a1 = await DB.tejas_attempts.find_one({'id': aid}); l1 = (await stu.get(f'/api/attempts/{aid}/assets/links')).json()['parts']
    sq = next(x for x in (await DB.tejas_sets.find_one({'id': sid}))['questions'] if x.get('source_question_id') == q['id'] or x['id'] == q['id'])
    before_bytes = (await client().get(l1[0])).content
    e1 = await epoch_n(); p = await problems(own, bid, mid)
    _, s_live = await send(own, bid, mid, png('TEST Live switched picture', (900, 300), noise=True), 'live.png')
    r = await replace(own, bid, mid, p['revision'], q['id'], 'question:0', s_live['id'], save=True)
    e2 = await epoch_n(); l2 = (await stu.get(f'/api/attempts/{aid}/assets/links')).json()['parts']
    sq2 = next(x for x in (await DB.tejas_sets.find_one({'id': sid}))['questions'] if x['id'] == sq['id'])
    f2 = await DB.tejas_files.find_one({'id': sq2['q_refs'][0]['file_id']})
    OUT['links'] = {'before': l1[0].split('/')[-1], 'after': l2[0].split('/')[-1], 'epoch': [e1, e2]}
    check('H/JRN-308 switched in place on the Live paper: same question refs, the saved record now holds the new bytes', r.status_code == 200 and r.json().get('live') is True
          and sq2['q_refs'] == sq['q_refs'] and f2.get('replaced'), (r.status_code, r.text[:160]))
    check('H/JRN-308 the epoch is bumped', e2 == e1 + 1, (e1, e2))
    check("H/JRN-308 the paper's pack is unchanged (same pack id)", (await DB.tejas_attempts.find_one({'id': aid}))['pack_id'] == a1['pack_id'] and l2[0].split('/')[4] == l1[0].split('/')[4])
    check('H/JRN-308 every part has a new name with the picture number and the new content hash', len(l2) == len(l1) and not set(l1) & set(l2)
          and all(f'-v{e2}-' in x and len(x.split(f'-v{e2}-')[1].split('-')[0]) == 10 for x in l2), OUT['links'])
    old = await client().get(l1[0]); new = await client().get(l2[0])
    check('H/JRN-308 the old link is gone (404, "Reload"), the new one serves, cached a year, immutable', old.status_code == 404 and new.status_code == 200
          and new.headers.get('cache-control', '').startswith('public, max-age=31536000') and 'immutable' in new.headers.get('cache-control', ''), (old.status_code, new.status_code))
    check('H/JRN-308 the student gets the new picture bytes, not the old', new.content != before_bytes and len(new.content) > 0)
    links_again = (await stu.get(f'/api/attempts/{aid}/assets/links')).json()['parts']
    check('H/JRN-308 the old link is in no list the player gets (reload)', not set(l1) & set(links_again))
    p = await problems(own, bid, mid)
    u = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q['id'], 'target': 'question:0'})
    l3 = (await stu.get(f'/api/attempts/{aid}/assets/links')).json()['parts']
    check('H "Machine wala wapas" on the Live paper is a switch too: epoch again, new names again, the last link 404', u.status_code == 200 and await epoch_n() == e2 + 1 and not set(l3) & set(l2)
          and (await client().get(l2[0])).status_code == 404, (u.status_code, await epoch_n()))
    # ---- S1: storage delete only in an item's own folder under neetlive/
    folder = S.own_folder('books', bid); mine = S._rooted(folder)
    check('S1 the own folder is under the site root neetlive/', mine == f'neetlive/books/{bid}/', mine)   # Phase 39 S2: new writes in the NeetLive inner folder
    inside = [x['path'] for x in await DB.tejas_files.find({'book_import_id': bid}).to_list(500)]
    got = S.delete_folder(folder, [x for x in inside if S._rooted(x).startswith(mine)])
    check('S1 its own files are accepted (Emergent: listed as left, no delete API)', got['removed'] == 0 and got['left'] and all(x.startswith(mine) for x in got['left']), len(got['left']))
    refused = {}
    for name, (f, paths) in {'a path outside the folder': (folder, [f'jeelive/books/{uuid.uuid4()}/x.png']), 'a path outside neetlive/': (folder, ['jeelive2/x.png']),
                             "'..' in a path": (folder, [f'jeelive/books/{bid}/../other/x.png']), 'the shared top folder': ('jeelive/books/', []),
                             'the site root itself': ('neetlive/', []), 'another kind of folder': (f'jeelive/students/{bid}/', []), "'..' as the folder": (f'jeelive/books/{bid}/../', [])}.items():
        try:
            S.delete_folder(f, paths); refused[name] = False
        except ValueError:
            refused[name] = True
    check('S1/JRN-312 storage delete refuses every other path (asserted)', all(refused.values()), refused)
    try:
        S.own_folder('books', '../x'); bad = False
    except ValueError:
        bad = True
    check('S1 an item id that is not a uuid is refused', bad)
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
        print('MEASURED', json.dumps(OUT)[:800], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
