"""TEST-ONLY Phase 39 S1 (JRN-320): the five PDF-opening paths outside the reader (FIX_LIST L1–L5) open the PDF only in the sealed worker.
Proof per path: fitz.open is made to fail in THIS (API) process, and the path still gives the right answer (so the PDF was opened elsewhere),
and from each path's worker verb the probe (TEST_SEAL_PROBE) finds network, socket, files, the .env, /etc, /app, file writes and new
processes all refused, uid 65534, no secret / database / storage name in its environment. No database, no network, TEST PDFs only.
Run: cd /app/backend && python -u tests/pdf_seal_iso39.py    (red before Phase 39: every path fails with fitz.open blocked)
"""
import asyncio, os, sys
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(Path(__file__).resolve().parents[1] / '.env')
import fitz  # noqa: E402

RESULTS = []


def check(name, ok, info=''):
    RESULTS.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {str(info)[:300]}'), flush=True)


def pdf(title='Bloodline Question Bank (TEST)', pages=3):
    d = fitz.open()
    for n in range(pages):
        p = d.new_page(width=595, height=842); p.insert_text((72, 100), f'TEST page {n + 1}', fontsize=14)
        p.draw_rect(fitz.Rect(60, 150, 540, 300), color=(0, 0, 0), width=1)
    d.set_metadata({'title': title})
    if pages >= 3:
        d.set_toc([[1, 'Questions', 1], [1, 'Answer key', 2], [1, 'Worked solutions', 3]])
    raw = d.tobytes(); d.close(); return raw


def release():
    d = fitz.open()
    for n, head in enumerate(['QUESTIONS'] + ['Q'] * 36 + ['ANSWER KEY', 'WORKED SOLUTIONS', 'END']):
        d.new_page(width=595, height=842).insert_text((72, 60), head, fontsize=12)
    d.set_metadata({'title': 'Bloodline Question Bank (TEST)'}); raw = d.tobytes(); d.close(); return raw


def blocked(*a, **k):
    raise RuntimeError('TEST: fitz.open is blocked in the API process')


def probe_ok(name):
    from tejas import pdf_seal
    got = getattr(pdf_seal.call, 'last_probe', None) or {}
    pdf_seal.call.last_probe = None
    secrets = [k for k in got.get('env', []) if any(w in k for w in ('MONGO', 'KEY', 'SECRET', 'TOKEN', 'PASSWORD', 'STORAGE', 'SUPABASE', 'DB_NAME'))]
    reach = ('network', 'socket', 'read_env_file', 'read_etc', 'list_app', 'write_file', 'new_process')
    check(f'{name}: sealed — network, socket, .env, /etc, /app, file write, new process all refused; uid 65534; no secret in env',
          got and all(str(got.get(k, '')).startswith('refused') for k in reach) and got.get('uid') == 65534 and not secrets, got or 'no probe')


async def main():
    raw, other, rel_raw = pdf(), pdf('Some other book'), release()
    os.environ['TEJAS_SEAL_PROBE'] = '1'
    real = fitz.open
    fitz.open = blocked
    try:
        from tejas import t200_store, t200_machine, matched_store
        # L1 Score 200 / 650 upload check
        try:
            got = t200_store._check({'role': 'pdf', 'series': 'bloodline'}, raw)
            check('L1 t200_store._check reads the title + page count with fitz blocked here (3 pages)', got == {'pages': 3}, got)
        except Exception as e:  # noqa: BLE001
            check('L1 t200_store._check reads the title + page count with fitz blocked here (3 pages)', False, repr(e))
        probe_ok('L1')
        try:
            t200_store._check({'role': 'pdf', 'series': 'bloodline'}, other); check('L1 a PDF with another title is refused in plain words', False)
        except ValueError as e:
            check('L1 a PDF with another title is refused in plain words', 'nahi lagta' in str(e), str(e))
        try:
            t200_store._check({'role': 'pdf', 'series': 'bloodline'}, b'%PDF-1.4 broken'); check('L1 a broken PDF: "PDF khul nahi saka."', False)
        except ValueError as e:
            check('L1 a broken PDF: "PDF khul nahi saka."', str(e) == 'PDF khul nahi saka.', str(e))
        # L2 pictures (render_many, page_png)
        item = {'qid': 'BL-01-01', 'pages': {'q': 1}, 'crops': {'q': [60, 150, 540, 220], 'options': [[60, 220, 300, 260], [300, 220, 540, 260], [60, 260, 300, 300], [300, 260, 540, 300]]},
                'solution': {'page': 2, 'rect': [60, 150, 540, 300]}}
        try:
            out = t200_store.render_many(raw, [item], 2.0)
            crops = out[0][1]
            check('L2 render_many: question + 4 options + solution as PNG, with fitz blocked here', out[0][0] == 'BL-01-01' and [c[1] for c in crops] == ['q', 'A', 'B', 'C', 'D', 'solution']
                  and all(c[4][:8] == b'\x89PNG\r\n\x1a\n' for c in crops) and list(crops[0][3]) == [60, 150, 540, 220], [c[:4] for c in crops])
        except Exception as e:  # noqa: BLE001
            check('L2 render_many: question + 4 options + solution as PNG, with fitz blocked here', False, repr(e))
        probe_ok('L2 render_many')
        try:
            png = t200_store.page_png(raw, 2)
            check('L2 page_png gives a PNG of page 2', png[:8] == b'\x89PNG\r\n\x1a\n', png[:8])
        except Exception as e:  # noqa: BLE001
            check('L2 page_png gives a PNG of page 2', False, repr(e))
        probe_ok('L2 page_png')
        # L3 the whole release read
        from tejas import pdf_seal
        try:
            rel = pdf_seal.call(rel_raw, 'read_release')
            check('L3 the release read runs in the sealed worker and answers its full shape', isinstance(rel, dict) and {'items', 'pages'} <= set(rel), sorted(rel)[:12] if isinstance(rel, dict) else rel)
        except ValueError as e:   # a TEST release this small stops with the reader's own plain reason, raised inside the seal
            check('L3 the release read runs in the sealed worker: a plain reason from inside the seal (TEST release)', 'page' in str(e) or 'nahi lagta' in str(e), str(e))
        probe_ok('L3 read_release')
        src = Path(t200_store.__file__).read_text()
        check('L3 t200_store sends the release read to the sealed worker (no in-process read_pdf call)', "pdf_seal.call(raw, 'read_release'" in src and 'run_in_threadpool(read_pdf' not in src)
        # L4 the machine's second cut
        it = {'id': 'BL-01-01', 'page': 1, 'format': 'mcq', 'blocks': {'q': [60, 150, 540, 220], 'options': [[60, 220, 300, 260], [300, 220, 540, 260], [60, 260, 300, 300], [300, 260, 540, 300]]}}
        try:
            v = t200_machine.machine_cuts(raw, {'BL-01-01': it})
            check('L4 machine_cuts gives its verdict with fitz blocked here (sizes + verdicts from the sealed worker)', set(v) == {'BL-01-01'} and isinstance(v['BL-01-01'], str), v)
        except Exception as e:  # noqa: BLE001
            check('L4 machine_cuts gives its verdict with fitz blocked here (sizes + verdicts from the sealed worker)', False, repr(e))
        probe_ok('L4 verdicts')
        # L5 Matched upload page count
        try:
            got = matched_store._check('atlas', raw)
            check('L5 matched_store._check counts pages with fitz blocked here (3)', got == {'pages': 3}, got)
        except Exception as e:  # noqa: BLE001
            check('L5 matched_store._check counts pages with fitz blocked here (3)', False, repr(e))
        probe_ok('L5')
        try:
            matched_store._check('atlas', b'%PDF-1.4 broken'); check('L5 a broken PDF answers its plain reason', False)
        except Exception as e:  # noqa: BLE001
            check('L5 a broken PDF answers its plain reason', 'PDF khul nahi saka' in str(e), repr(e))
        # ceilings
        try:
            pdf_seal.call(b'x' * (151 * 1024 * 1024), 'meta'); check('a PDF over 150 MB is refused before the worker', False)
        except ValueError as e:
            check('a PDF over 150 MB is refused before the worker', '150 MB' in str(e), str(e))
        w = Path(pdf_seal.__file__).with_name('pdf_seal_worker.py').read_text()
        check('the worker seals before it opens the PDF (seal(...) comes before handle(...))', w.index('seal(str(root)') < w.index("handle(raw, req['verb']"))
    finally:
        fitz.open = real
        os.environ.pop('TEJAS_SEAL_PROBE', None)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
