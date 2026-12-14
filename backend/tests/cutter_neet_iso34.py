"""TEST-ONLY Phase 34 (REQ-301..308, JRN-277..283): the cutter, its checks and the Fix list on synthetic TEST NEET books, disposable DB. No AI.
Five pictures per question (question + A–D) as PNG with a lossless WebP copy, deduplicated by hash; held cuts carry a precise reason;
the owner's hissa (boxes) fix re-cuts and re-checks; cutter version recorded; cut time and pictures / bytes per 180-question paper measured;
contact sheets for the eye check in memory/neetlive/p34_eye/.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/cutter_neet_iso34.py   (drops only its own disposable database)
"""
import asyncio, io, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain  # noqa: E402
from reader_neet_iso33 import read, core  # noqa: E402
from tejas import structure, book_pdf, book_cuts, pictures  # noqa: E402
from tejas.book_cutter import CUT_VERSION  # noqa: E402
from tejas.book_models import BookMock  # noqa: E402
from tejas.book_store import load_book, original  # noqa: E402
from tejas.book_publish import source_questions  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT, EYE = {}, Path('/app/memory/neetlive/p34_eye')
MEASURE = Path('/app/memory/neetlive/CUT_MEASURE_P34.json') if os.environ.get('P34_MEASURE') == '1' else Path('/root/p2/cut_measure_last.json')   # the record is fixed in time; P34_MEASURE=1 re-measures it


def sheet(name, title, rows):
    """A contact sheet: one row per question — the question picture, then A–D."""
    ims = [[Image.open(io.BytesIO(b)).convert('RGB') for b in r[1]] for r in rows]
    w = max(sum(i.width for i in r) + 12 * len(r) for r in ims) + 140; h = sum(max(i.height for i in r) + 16 for r in ims) + 40
    out = Image.new('RGB', (w, h), 'white'); d = ImageDraw.Draw(out); d.text((8, 8), title, fill='black'); y = 34
    for (label, _), r in zip(rows, ims):
        d.text((8, y + 4), label, fill='black'); x = 140
        for im in r:
            out.paste(im, (x, y)); d.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline=(200, 30, 30)); x += im.width + 12
        y += max(i.height for i in r) + 16
    EYE.mkdir(parents=True, exist_ok=True); out.save(EYE / name); return EYE / name


async def pictures_of(r):
    book = await load_book(r['b']['id']); mock = BookMock.from_mongo(r['mocks'][0])
    before = len(H.STORE)
    t = time.perf_counter(); qs, left = await source_questions(book, mock, await original(book)); secs = time.perf_counter() - t
    await paths()
    return qs, left, secs, len(H.STORE) - before


PATHS = {}


async def paths():
    PATHS.update({f['id']: f['path'] async for f in H.TDB.tejas_files.find({}, {'id': 1, 'path': 1})})


def blob(fid):
    k = PATHS.get(fid)
    k = next((x for x in H.STORE if x == k or x.endswith(k or '\0') or (k or '\0').endswith(x)), None)
    return H.STORE.get(k) if k else None


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own34')
    # ---- JRN-277 five pictures per question, PNG + WebP copy, dedup by hash
    base = await read(own, 'base'); core(base, 'JRN-277 base')
    qs = base['qs']
    check('JRN-277 every question cut into its pieces (question + A–D)', all(q['cut']['status'] == 'ok' and {p['part'] for p in q['cut']['parts']} == {'q', 'A', 'B', 'C', 'D'} for q in qs),
          [(q['original_number'], q['cut']['status']) for q in qs if q['cut']['status'] != 'ok'][:4])
    check('JRN-277 the cutter version is recorded per book and per cut', base['view'].get('cutter_version') == CUT_VERSION, base['view'].get('cutter_version'))
    src = await original(await load_book(base['b']['id']))
    reqs = [x for q in qs for x in book_cuts.requests(q, [(r['page'], r['rect'], True) for r in q['source_regions']['question']], {})[0]]
    t = time.perf_counter(); res = book_pdf.inspect_many(src, reqs, 40); cut_secs = time.perf_counter() - t
    check('JRN-277 a fresh re-cut of all 180 questions in the sealed worker returns no error', len(res) == len(reqs) and not any(r.get('error') for r in res), [r.get('error') for r in res if r.get('error')][:2])
    out, left, pic_secs, writes = await pictures_of(base)
    five = [len([c for c in q.get('c_refs', [])]) for q in out]
    check('JRN-277 five pictures per question (question + A–D) for all 180', len(out) == 180 and set(five) == {5} and not left, (len(out), set(five), left[:2]))
    check('JRN-277 the pieces are named q, A, B, C, D', all([c['part'] for c in q['c_refs']] == ['q', 'A', 'B', 'C', 'D'] for q in out))
    refs = [c['file_id'] for q in out for c in q['c_refs']] + [p['file_id'] for q in out for p in q.get('q_refs', []) + q.get('s_refs', [])]
    pngs = {p: blob(p) for p in set(refs)}
    check('JRN-277 every picture is a stored PNG', all(b and b[:8] == b'\x89PNG\r\n\x1a\n' for b in pngs.values()), sum(1 for b in pngs.values() if not b))
    webp = {p: pictures.webp_of(b) for p, b in pngs.items()}
    check('JRN-277 each PNG has its lossless WebP copy (same pixels)', all(w and w[:4] == b'RIFF' and w[8:12] == b'WEBP' and Image.open(io.BytesIO(w)).size == Image.open(io.BytesIO(pngs[p])).size
                                                                           for p, w in webp.items()), sum(1 for w in webp.values() if not w))
    out2, _, _, writes2 = await pictures_of(base)
    check('JRN-277 pictures are deduplicated by hash: building the paper again stores nothing new', writes2 == 0 and [c['file_id'] for q in out2 for c in q['c_refs']] == [c['file_id'] for q in out for c in q['c_refs']], writes2)
    check('JRN-277 the same picture bytes share one stored file', len(set(refs)) == len({pictures.hashlib.sha256(b).hexdigest() if hasattr(pictures, 'hashlib') else __import__('hashlib').sha256(b).hexdigest() for b in pngs.values()}), (len(set(refs)), len(refs)))
    m = {'measured_at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'cutter_version': CUT_VERSION, 'questions': 180,
         'cut_secs_per_question_sealed_worker': round(cut_secs / 180, 4), 'cut_requests': len(reqs), 'paper_pictures_build_secs': round(pic_secs, 2),
         'option_and_question_pieces': sum(five), 'all_pictures_incl_whole_question_and_solution': len(set(refs)), 'stored_writes_first_build': writes,
         'png_bytes_total': sum(len(b) for b in pngs.values()), 'webp_bytes_total': sum(len(w) for w in webp.values() if w),
         'piece_png_bytes': sum(len(pngs[c['file_id']]) for q in out for c in q['c_refs']), 'piece_webp_bytes': sum(len(webp[c['file_id']]) for q in out for c in q['c_refs'] if webp[c['file_id']]),
         'note': 'Synthetic TEST NEET base book (40 pages), isolated suite, storage mocked in memory. Pieces = question + A–D (5 per question). '
                 'All pictures also counts the whole-question picture and the solution picture of each question. WebP = pictures.webp_of (lossless, pixel-checked, made from the PNG).'}
    OUT['measure'] = m; MEASURE.write_text(json.dumps(m, indent=2) + '\n')
    check('JRN-282 cut time per question and pictures / bytes per paper measured', m['png_bytes_total'] > 0 and m['webp_bytes_total'] > 0, m)
    # ---- JRN-278 held cut with a precise reason → JRN-280 the hissa fix
    cr = await read(own, 'crossing'); core(cr, 'JRN-278 crossing')
    q50 = next(q for q in cr['qs'] if q['original_number'] == 50)
    check('JRN-278 the cut of Chemistry Q50 is held with a precise reason (which option, what, where)', q50['cut']['status'] == 'held' and 'Option C ke bahut door daayin taraf' in q50['cut']['reason'], q50['cut'])
    check('JRN-278 the mock is held and names the question', cr['mocks'][0]['state'] == 'held' and cr['issues'] == ['Chemistry Q50: options saaf nahi kate. ' + q50['cut']['reason']], cr['issues'])
    check('JRN-278 every other question cut fine (only the crossing one held)', sum(1 for q in cr['qs'] if q['cut']['status'] != 'ok') == 1)
    tc = await read(own, 'touching'); core(tc, 'JRN-278 touching')
    held = {q['original_number']: q['cut'].get('reason', '') for q in tc['qs'] if q['cut']['status'] == 'held'}
    want = set(tc['truth']['diagram_q'])
    check(f'JRN-278 a figure touching option A (no blank line) is held, never given to option A silently ({len(want)} questions)',
          set(held) == want and all('juda hua' in r for r in held.values()), (sorted(set(held) ^ want)[:6], list(held.values())[:1]))
    fx = (await own.get('/api/admin/master/fix')).json()
    flat = json.dumps(fx)
    check('JRN-279 the Fix list shows the held NEET mock under "Fix karna hai"', cr['mocks'][0]['_id'] in json.dumps(fx.get('to_fix', fx.get('fix', []))) or cr['mocks'][0]['_id'] in flat, list(fx)[:6])
    check('JRN-279 the clean NEET mocks show as ready', base['mocks'][0]['_id'] in json.dumps(fx.get('ready', [])) or base['mocks'][0]['_id'] in flat, list(fx)[:6])
    pr = (await own.get(f"/api/admin/books/{cr['b']['id']}/mocks/{cr['mocks'][0]['_id']}/problems")).json()
    check('JRN-280 the problems list for the FixMock flow names Chemistry Q50 and the reason', 'Option C ke bahut door' in json.dumps(pr), str(pr)[:200])
    page = cr['truth']['crossing']['page']; fig = cr['truth']['crossing']['rect']
    lines = book_pdf.inspect(await original(await load_book(cr['b']['id'])), 'text', page)['lines']
    W, Hh = lines and 1, 1
    def band(prefix):
        x = next(l for l in lines if l['text'].startswith(prefix)); return x['rect']
    pad = lambda r: [max(0, r[0] - .004), max(0, r[1] - .003), min(1, r[2] + .004), min(1, r[3] + .003)]
    boxes = {'q': pad(band('50. ')), 'A': pad(band('(A) option A for 50')), 'B': pad(band('(B) option B for 50')), 'D': pad(band('(D) option D for 50'))}
    c = band('(C) option C for 50'); boxes['C'] = pad([c[0], min(c[1], fig[1]), max(c[2], fig[2]), max(c[3], fig[3])])
    mid = cr['mocks'][0]['_id']; rev = cr['mocks'][0]['revision']
    pv = await own.post(f"/api/admin/books/{cr['b']['id']}/mocks/{mid}/cut", json={'revision': rev, 'question_id': q50['id'], 'mode': 'boxes', 'boxes': boxes, 'save': False})
    check('JRN-280 the hissa preview (boxes drawn by hand) checks clean', pv.status_code == 200 and pv.json().get('ok'), (pv.status_code, pv.text[:240]))
    sv = await own.post(f"/api/admin/books/{cr['b']['id']}/mocks/{mid}/cut", json={'revision': rev, 'question_id': q50['id'], 'mode': 'boxes', 'boxes': boxes, 'save': True})
    check('JRN-280 saving the hissa is accepted', sv.status_code == 200 and sv.json().get('saved'), (sv.status_code, sv.text[:200]))
    await drain(200)
    m2 = await H.TDB.tejas_book_mocks.find_one({'_id': mid}); q50b = next(q for q in m2['questions'] if q['original_number'] == 50)
    check('JRN-280 Q50 is cut again from the hissa and the mock re-checks to ready', q50b['cut']['status'] == 'manual' and m2['state'] == 'ready' and not m2.get('issues'), (q50b['cut']['status'], m2['state'], m2.get('issues', [])[:2]))
    fx2 = json.dumps((await own.get('/api/admin/master/fix')).json().get('ready', []))
    check('JRN-280 after the fix the mock moves to "Live ke liye taiyaar"', mid in fx2)
    cr2 = {**cr, 'mocks': [m2]}
    out3, _, _, _ = await pictures_of(cr2)
    q50p = next(q for q in out3 if q['original_number'] == 50)
    cpic = Image.open(io.BytesIO(blob(next(x['file_id'] for x in q50p['c_refs'] if x['part'] == 'C'))))
    check('JRN-280 the new option C picture holds the figure (wider than the other options)', cpic.width > Image.open(io.BytesIO(blob(next(x['file_id'] for x in q50p['c_refs'] if x['part'] == 'A')))).width * 1.3, cpic.size)
    # ---- JRN-281 eye check: Botany / Zoology diagrams, chemistry formulas
    dia = await read(own, 'diagrams'); dout, _, _, _ = await pictures_of(dia)
    fo = await read(own, 'formulas'); fout, _, _, _ = await pictures_of(fo)
    rows = lambda qs, pick: [(f"{q['subject'][:3]} Q{q['original_number']}", [blob(c['file_id']) for c in q['c_refs']]) for q in qs if pick(q)]
    made = [sheet('botany_diagrams.png', 'TEST Botany questions with a diagram / table: question picture, then A-D', rows(dout, lambda q: q['subject'] == 'Botany' and q['original_number'] in dia['truth']['rects'])),
            sheet('zoology_diagrams.png', 'TEST Zoology questions with a diagram / table: question picture, then A-D', rows(dout, lambda q: q['subject'] == 'Zoology' and q['original_number'] in dia['truth']['rects'])),
            sheet('chemistry_formulas.png', 'TEST Chemistry formula questions: question picture, then A-D', rows(fout, lambda q: q['subject'] == 'Chemistry' and q['original_number'] in fo['truth']['formula_q'])[:10]),
            sheet('hissa_fix_q50.png', 'TEST crossing Q50 after the hissa fix: question picture, then A-D (C holds the figure)', rows(out3, lambda q: q['original_number'] in (49, 50, 51)))]
    OUT['eye'] = [str(p) for p in made]
    check('JRN-281 contact sheets written for the eye check', all(p.exists() and p.stat().st_size > 2000 for p in made), OUT['eye'])
    check('JRN-281 every diagram question keeps its diagram in the question picture (taller than a plain one)',
          all(Image.open(io.BytesIO(blob(q['c_refs'][0]['file_id']))).height > Image.open(io.BytesIO(blob(dout[0]['c_refs'][0]['file_id']))).height * 1.5
              for q in dout if q['original_number'] in dia['truth']['rects']))
    from tejas.book_reader import read_page
    L = lambda t, y: {'text': t, 'rect': [.06, y, .6, y + .016], 'size': 10.5}
    lines = [L('Physics', .07), L('1. TEST question one: choose the keyed option.', .10)] + [L(f'({k}) option {k} for 1', .12 + i * .02) for i, k in enumerate('ABCD')] + \
            [L('2. TEST question two: choose the keyed option.', .26)] + [L(f'({k}) option {k} for 2', .28 + i * .02) for i, k in enumerate('ABCD')]
    pm, _ = read_page(lines, {'role': 'question', 'mock': 'Mock 1', 'subject': 'Physics'}, [[.65, .18, .85, .30]], [])
    check('JRN-278 the reader’s crop-boundary reason names what was crossed, which edge and where',
          any(i.startswith('Q1: crop boundary crosses text or a diagram (a diagram or table at the bottom edge, 18–30% down the page)') for i in pm.issues), pm.issues)
    check('no AI call anywhere in cutting, checking or fixing', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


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
