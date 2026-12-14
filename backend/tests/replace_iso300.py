"""TEST-ONLY iteration 300: the owner's "Picture badlo" (tejas/book_replace.py). Draft mock: a solution picture and an option piece are
replaced from an uploaded image / PDF, previewed, saved, undone, and used when the mock goes Live. Live mock: a saved picture is switched in
place (paper and packs unchanged), every student gets it, "Machine wala wapas" restores the machine's own bytes. Guards: owner only, own
uploads only, revision, rect, target, non-picture file, a picture used by another question.
Isolated DB, storage + AI mocked (harness), real sealed PDF worker, real JWT. Run: cd /app/backend && python tests/replace_iso300.py
"""
import asyncio, hashlib, io, json, math, os
import book_publishing_iso170 as T  # noqa: F401  (harness first: isolated DB, mocked storage/AI)
from book_publishing_iso170 import H, check, mkstaff, upload, complete, drain, RESULTS, OUT, client
from book_publishing_ext170 import view, start, grade, save as save_answer
from solution_reread_iso300 import book, J, M
from tejas import structure
from PIL import Image, ImageDraw
import fitz

sha = lambda b: hashlib.sha256(b).hexdigest()


def png(text, size=(900, 300), noise=False):
    im = Image.frombytes('RGB', size, os.urandom(size[0] * size[1] * 3)) if noise else Image.new('RGB', size, 'white')
    ImageDraw.Draw(im).text((20, 20), text, fill='black')
    buf = io.BytesIO(); im.save(buf, 'PNG'); return buf.getvalue()


def two_page_pdf():
    d = fitz.open()
    for t in ('Replacement page one', 'Replacement page two: option A is two'):
        p = d.new_page(); p.insert_text((60, 80), t, fontsize=16)
    raw = d.tobytes(); d.close(); return raw


def dims(raw):
    with Image.open(io.BytesIO(raw)) as im:
        return im.size


async def send(c, bid, mid, raw, name):
    base = f'/api/admin/books/{bid}/mocks/{mid}/replace/sources'
    r = await c.post(base, json={'filename': name, 'size': len(raw), 'sha256': sha(raw)})
    if r.status_code != 200:
        return r, None
    s = r.json(); ch = s['chunk_size']
    for n in range(math.ceil(len(raw) / ch)):
        part = raw[n * ch:(n + 1) * ch]
        pr = await c.put(f"{base}/{s['id']}/parts/{n}", params={'sha256': sha(part)}, content=part, headers={'content-type': 'application/octet-stream'})
        if pr.status_code != 200:
            return pr, s
    return await c.post(f"{base}/{s['id']}/complete"), s


async def problems(c, bid, mid):
    return (await c.get(f'/api/admin/books/{bid}/mocks/{mid}/problems', params={'all': 'true'})).json()


def by_number(p, n):
    return next(q for q in p['questions'] if q['number'] == n)


async def replace(c, bid, mid, rev, qid, target, sid, page=1, rect=(0.0, 0.0, 1.0, 1.0), save=False):
    return await c.post(f'/api/admin/books/{bid}/mocks/{mid}/replace', json={'revision': rev, 'question_id': qid, 'target': target, 'source_id': sid,
                                                                           'page': page, 'rect': list(rect), 'save': save})


async def epoch_n():
    return ((await H.TDB.tejas_operations.find_one({'_id': 'picture-epoch'})) or {}).get('n', 0)


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own300r'); own2, _ = await mkstaff('owner', 'own300r2'); rev, _ = await mkstaff('reviewer', 'rev300r')
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '93' + os.urandom(4).hex()[:8].translate(str.maketrans('abcdef', '123456')), 'pin': '8261', 'confirm_pin': '8261'})
    slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'REPX', 'short': 'RX', 'subjects': ['Physics', 'Chemistry'], 'color': 'rose'})).get('slug')
    sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
    await structure.exams.update_one({'_id': slug}, {'$set': {'shown': True}})
    b = await upload(own, book('REP'), 'TEST_QA300 Replace', section_id=sec); _, v = await complete(own, b['id']); bid = b['id']
    m = next(m for m in v['mocks'] if m['label'] == 'Mock 1'); mid = m['id']
    p = await problems(own, bid, mid)
    q1, q2, q3 = by_number(p, 1), by_number(p, 2), by_number(p, 3)
    check('fixture: Draft mock ready with cut pieces', m['state'] == 'ready' and (q1.get('cut') or {}).get('status') in ('ok', 'manual', 'trim'), (m['state'], q1.get('cut', {}).get('status')))
    check('problems view lists replaced (empty) per question', q1.get('replaced') == [], q1.get('replaced'))
    # ---- uploads
    big = png('NEW SOLUTION Q2 big', (800, 800), noise=True)
    r, s_big = await send(own, bid, mid, big, 'solution_q2.png')
    check('chunked image upload completes (more than one part)', r.status_code == 200 and r.json().get('pages') == 1 and len(big) > 512 * 1024, (r.status_code, r.text[:200], len(big)))
    r, s_pdf = await send(own, bid, mid, two_page_pdf(), 'options.pdf')
    check('PDF upload completes with 2 pages', r.status_code == 200 and r.json().get('pages') == 2 and r.json().get('kind') == 'pdf', r.text[:200])
    r, _ = await send(own, bid, mid, b'hello, not a picture at all' * 10, 'notes.txt')
    check('non-picture file is refused on complete (422)', r.status_code == 422, (r.status_code, r.text[:200]))
    r = await own.get(f"/api/admin/books/{bid}/mocks/{mid}/replace/sources/{s_pdf['id']}/page/2")
    check('upload page 2 renders as PNG', r.status_code == 200 and r.content[:4] == b'\x89PNG', r.status_code)
    r = await own.get(f"/api/admin/books/{bid}/mocks/{mid}/replace/sources/{s_pdf['id']}/page/3")
    check('page outside the upload 404', r.status_code == 404, r.status_code)
    # ---- who may
    r = await replace(rev, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'])
    check('reviewer cannot replace (403)', r.status_code == 403, r.status_code)
    r = await replace(own2, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'])
    check("another owner cannot use this book or upload (404)", r.status_code == 404, r.status_code)
    r = await rev.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/sources', json={'filename': 'x.png', 'size': 10, 'sha256': 'a' * 64})
    check('reviewer cannot upload a replacement source', r.status_code == 403, r.status_code)
    # ---- guards
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'], rect=(0.5, 0.5, 0.5, 0.9))
    check('empty box refused (422)', r.status_code == 422, r.status_code)
    r = await replace(own, bid, mid, p['revision'], q1['id'], 'piece:E', s_pdf['id'])
    check('a piece the question does not have is refused (409)', r.status_code == 409, (r.status_code, r.text[:160]))
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:7', s_big['id'])
    check('a solution picture the question does not have is refused (409)', r.status_code == 409, r.status_code)
    r = await replace(own, bid, mid, p['revision'] + 5, q2['id'], 'solution:0', s_big['id'], save=True)
    check('stale revision refused on save (409)', r.status_code == 409, r.status_code)
    # ---- Draft: solution picture
    old_sol = (await own.get(f"/api/admin/books/{bid}/mocks/{mid}/questions/{q2['id']}/asset/solution/0")).content
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'], rect=(0.0, 0.0, 1.0, 0.5))
    pv = r.json() if r.status_code == 200 else {}
    check('preview: PNG at the width of the old solution picture', r.status_code == 200 and pv.get('image', '').startswith('data:image/png;base64,') and pv.get('width') == dims(old_sol)[0] and pv.get('live') is False,
          (r.status_code, r.text[:160], pv.get('width'), dims(old_sol)))
    check('preview changes nothing', (await problems(own, bid, mid))['revision'] == p['revision'])
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'], rect=(0.0, 0.0, 1.0, 0.5), save=True)
    check('Draft solution picture saved', r.status_code == 200 and r.json().get('saved') and r.json().get('live') is False, r.text[:200])
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    check('problems view marks solution:0 replaced', q2['replaced'] == ['solution:0'], q2['replaced'])
    mock = await H.TDB.tejas_book_mocks.find_one({'_id': mid})
    entry = next(iter(mock['replaced'].values()))['solution:0'] if len(mock['replaced']) == 1 else None
    f = await H.TDB.tejas_files.find_one({'id': (entry or {}).get('file_id')})
    shown = (await own.get(f"/api/admin/books/{bid}/mocks/{mid}/questions/{q2['id']}/asset/solution/0")).content
    check('fix screen now shows the owner picture for solution 0', f and sha(shown) == f['sha256'] and shown != old_sol, (bool(f), len(shown)))
    check('replacement saved as its own picture (rendered_png, source_mask none)', f and f['kind'] == 'rendered_png' and f['source_mask']['state'] == 'none' and f.get('replacement'), f)
    # ---- Draft: option piece from PDF page 2
    part = next(x for x in q1['cut']['parts'] if x['part'] == 'A'); rr, size = part['rect'], part['size']
    want = (max(8, round((rr[2] - rr[0]) * size[0] * 2)), max(8, round((rr[3] - rr[1]) * size[1] * 2)))
    r = await replace(own, bid, mid, p['revision'], q1['id'], 'piece:A', s_pdf['id'], page=2, rect=(0.05, 0.05, 0.9, 0.15), save=True)
    check('Draft option A piece saved', r.status_code == 200, r.text[:200])
    p = await problems(own, bid, mid); q1 = by_number(p, 1)
    r = await own.get(f"/api/admin/books/{bid}/mocks/{mid}/questions/{q1['id']}/replaced/piece%3AA")
    check('option A replacement served at the exact piece box size', r.status_code == 200 and dims(r.content) == want, (r.status_code, dims(r.content) if r.status_code == 200 else None, want))
    # undo the option, keep the solution
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q1['id'], 'target': 'piece:A'})
    p = await problems(own, bid, mid); q1 = by_number(p, 1)
    check('Draft undo: option A back to the machine piece', r.status_code == 200 and q1['replaced'] == [], (r.status_code, q1['replaced']))
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q1['id'], 'target': 'piece:A'})
    check('undo of something never replaced 404', r.status_code == 404, r.status_code)
    r = await replace(own, bid, mid, p['revision'], q1['id'], 'piece:B', s_pdf['id'], page=2, rect=(0.05, 0.05, 0.9, 0.15), save=True)
    check('Draft option B piece saved (to be used when Live)', r.status_code == 200, r.text[:200])
    # ---- go Live: the Draft replacements are used
    r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'}); await drain()
    v = await view(own, bid); m = next(m for m in v['mocks'] if m['label'] == 'Mock 1')
    check('mock goes Live', m['state'] == 'published', (r.status_code, r.text[:200], m['state'], m.get('issues', [])[:3]))
    if m['state'] != 'published':
        return
    mock = await H.TDB.tejas_book_mocks.find_one({'_id': mid}); slots = mock['replaced']
    sol_fid = next(e['solution:0']['file_id'] for e in slots.values() if 'solution:0' in e)
    b_fid = next(e['piece:B']['file_id'] for e in slots.values() if 'piece:B' in e)
    s = await H.TDB.tejas_sets.find_one({'id': m['set_id']})
    sq = {q['number']: q for q in s['questions']}
    check('Live paper: Q2 solution picture is the owner picture', sq[2]['s_refs'][0]['file_id'] == sol_fid, sq[2]['s_refs'])
    check('Live paper: Q1 option B piece is the owner picture, A is the machine piece', next(r['file_id'] for r in sq[1]['c_refs'] if r['part'] == 'B') == b_fid
          and next(r['file_id'] for r in sq[1]['c_refs'] if r['part'] == 'A') != b_fid)
    check('Live paper lists the owner pictures in its file ids', {sol_fid, b_fid} <= set(s['file_ids']))
    # ---- a student gives the paper and sees the owner picture
    await asyncio.sleep(2); await structure.visibility(force=True)
    a = await start(stu, m['set_id']); check('student starts the Live mock', a.status_code == 200, a.text[:200])
    if a.status_code != 200:
        return
    a = a.json(); qid = {q['number']: q['id'] for q in a['questions']}
    for n in (1, 2, 3):
        await save_answer(stu, a['id'], qid[n], 'B')
    await stu.post(f"/api/attempts/{a['id']}/submit"); await grade()
    sol_file = await H.TDB.tejas_files.find_one({'id': sol_fid})
    r = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[2]}/asset/solution/0")
    check('student gets the owner solution picture after submit', r.status_code == 200 and sha(r.content) == sol_file['sha256'], (r.status_code, len(r.content)))
    # ---- undo a Draft-time replacement now that the mock is Live, then replace it again on Live and undo again
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    machine_fid = next(e['solution:0'].get('machine') for e in (await H.TDB.tejas_book_mocks.find_one({'_id': mid}))['replaced'].values() if 'solution:0' in e)
    machine_file = await H.TDB.tejas_files.find_one({'id': machine_fid or ''})
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q2['id'], 'target': 'solution:0'})
    r2 = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[2]}/asset/solution/0")
    check('Live undo of a Draft-time replacement: student gets the machine picture again', r.status_code == 200 and machine_file and r2.status_code == 200
          and sha(r2.content) == machine_file['sha256'], (r.status_code, r.text[:160], bool(machine_file)))
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    r = await replace(own, bid, mid, p['revision'], q2['id'], 'solution:0', s_big['id'], rect=(0.0, 0.0, 1.0, 0.5), save=True)
    r2 = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[2]}/asset/solution/0")
    owner_again = await H.TDB.tejas_files.find_one({'id': sol_fid})
    check('same owner picture chosen again on Live: student gets it again', r.status_code == 200 and sha(r2.content) == owner_again['sha256'] != machine_file['sha256'], (r.status_code, r.text[:160]))
    p = await problems(own, bid, mid); q2 = by_number(p, 2)
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q2['id'], 'target': 'solution:0'})
    r2 = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[2]}/asset/solution/0")
    check('and undo brings the machine picture back once more', r.status_code == 200 and sha(r2.content) == machine_file['sha256'], r.status_code)
    # ---- Live: switch Q3 solution in place
    p = await problems(own, bid, mid); q3 = by_number(p, 3)
    live_fid = sq[3]['s_refs'][0]['file_id']; before = await H.TDB.tejas_files.find_one({'id': live_fid})
    old_bytes = (await stu.get(f"/api/attempts/{a['id']}/questions/{qid[3]}/asset/solution/0")).content
    paper_before = json.dumps(s['questions'], sort_keys=True, default=str)
    pack_before = (await H.TDB.tejas_attempts.find_one({'id': a['id']}, {'pack_id': 1})).get('pack_id')
    n0 = await epoch_n()
    r = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s_big['id'], rect=(0.0, 0.5, 1.0, 1.0))
    check('Live preview says live and keeps the old width', r.status_code == 200 and r.json()['live'] is True and r.json()['width'] == dims(old_bytes)[0], (r.status_code, r.text[:200]))
    r = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s_big['id'], rect=(0.0, 0.5, 1.0, 1.0), save=True)
    check('Live solution picture switched', r.status_code == 200 and r.json()['live'] is True, r.text[:200])
    after = await H.TDB.tejas_files.find_one({'id': live_fid})
    check('saved record: new path beside the old, old place kept in replaced.from', after['path'] != before['path'] and after['replaced']['from']['path'] == before['path']
          and after['replaced']['from']['sha256'] == before['sha256'] and '/crops/' in after['path'], (before['path'], after.get('path')))
    check('old picture still in storage (never overwritten)', H.STORE.get(before['path']) is not None)
    s2 = await H.TDB.tejas_sets.find_one({'id': m['set_id']})
    check('Live paper itself unchanged (same refs, same pack)', json.dumps(s2['questions'], sort_keys=True, default=str) == paper_before
          and (await H.TDB.tejas_attempts.find_one({'id': a['id']}, {'pack_id': 1})).get('pack_id') == pack_before)
    check('servers told (picture number went up)', await epoch_n() == n0 + 1, (n0, await epoch_n()))
    r = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[3]}/asset/solution/0")
    check('student who already gave the paper now gets the new picture', r.status_code == 200 and sha(r.content) == after['sha256'] and r.content != old_bytes, r.status_code)
    # ---- Live: the question piece keeps its box size; an option piece printed the same in other questions is never switched
    p = await problems(own, bid, mid); q1 = by_number(p, 1)
    ref_q = next(x for x in sq[1]['c_refs'] if x['part'] == 'q')
    r = await replace(own, bid, mid, p['revision'], q1['id'], 'piece:q', s_pdf['id'], page=2, rect=(0.05, 0.05, 0.6, 0.12), save=True)
    qfile = await H.TDB.tejas_files.find_one({'id': ref_q['file_id']})
    raw_q = H.STORE.get(qfile['path'])
    check('Live question piece switched at its exact box size', r.status_code == 200 and raw_q and dims(raw_q) == (max(8, round(ref_q['w'] * 2)), max(8, round(ref_q['h'] * 2))),
          (r.status_code, r.text[:160], dims(raw_q) if raw_q else None, ref_q.get('w'), ref_q.get('h')))
    p = await problems(own, bid, mid); q1 = by_number(p, 1)
    ref_c = next(x for x in sq[1]['c_refs'] if x['part'] == 'C'); c_before = await H.TDB.tejas_files.find_one({'id': ref_c['file_id']})
    r = await replace(own, bid, mid, p['revision'], q1['id'], 'piece:C', s_pdf['id'], page=2, rect=(0.05, 0.05, 0.6, 0.12), save=True)
    c_after = await H.TDB.tejas_files.find_one({'id': ref_c['file_id']})
    check('option C printed the same in Q2/Q3 (one shared picture) is refused and left as it was', r.status_code == 409 and 'Q' in r.text and c_after == c_before, (r.status_code, r.text[:200]))
    # ---- Live undo: machine picture back
    p = await problems(own, bid, mid); q3 = by_number(p, 3)
    n1 = await epoch_n()
    r = await own.post(f'/api/admin/books/{bid}/mocks/{mid}/replace/undo', json={'revision': p['revision'], 'question_id': q3['id'], 'target': 'solution:0'})
    back = await H.TDB.tejas_files.find_one({'id': live_fid})
    check('Live undo restores the machine picture record exactly', r.status_code == 200 and back['path'] == before['path'] and back['sha256'] == before['sha256']
          and back.get('size') == before.get('size') and 'replaced' not in back, (r.status_code, back.get('path')))
    r = await stu.get(f"/api/attempts/{a['id']}/questions/{qid[3]}/asset/solution/0")
    check('student gets the machine picture again', r.status_code == 200 and r.content == old_bytes, r.status_code)
    check('servers told again on undo', await epoch_n() == n1 + 1)
    # ---- a picture used by another question is never switched in place
    p = await problems(own, bid, mid); q3 = by_number(p, 3)
    await H.TDB.tejas_sets.insert_one({'id': 'TEST_shared_set', 'title': 'TEST_QA300 other paper', 'questions': [{'id': 'TEST_other_q', 's_refs': [{'file_id': live_fid}]}]})
    r = await replace(own, bid, mid, p['revision'], q3['id'], 'solution:0', s_big['id'], save=True)
    still = await H.TDB.tejas_files.find_one({'id': live_fid})
    check('shared picture refused (409) and left exactly as it was', r.status_code == 409 and still['path'] == before['path'] and 'replaced' not in still, (r.status_code, r.text[:200]))
    await H.TDB.tejas_sets.delete_one({'id': 'TEST_shared_set'})
    check('audit rows for replace and undo', await H.TDB.tejas_audits.count_documents({'action': 'Book picture replaced'}) >= 4
          and await H.TDB.tejas_audits.count_documents({'action': 'Book picture replacement undone'}) >= 2)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')
        json.dump(RESULTS, open(OUT / 'results300r.json', 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(run())
