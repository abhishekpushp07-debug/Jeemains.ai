"""TEST-ONLY Phase 33 probe: read one synthetic NEET book on a disposable DB and print what the reader found.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/probe_reader33.py base
"""
import asyncio, collections, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402
from book_publishing_iso170 import H, mkstaff, upload, complete  # noqa: E402
from tejas import structure  # noqa: E402
from neet_pdf_maker33 import make  # noqa: E402


async def main(variant):
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'p33')
    raw, truth = make(variant)
    t = time.time()
    b = await upload(own, raw, f'TEST NEET {variant}', section_id='neet-ug:mocks')
    r, v = await complete(own, b['id'])
    print('state', v.get('state'), 'msg', v.get('message') or (v.get('payload') or {}).get('message'), 'secs', round(time.time() - t, 1))
    pages = [p async for p in H.TDB.tejas_book_pages.find({'book_id': b['id']}).sort('number', 1)]
    for p in pages if '-v' in sys.argv else []:
        roles = collections.Counter(r['role'] for r in p.get('regions', []))
        qs = [(r.get('subject', '')[:3], r['number'], ''.join(r.get('option_labels', [])), r.get('answer', '')) for r in p.get('regions', []) if r['role'] == 'question']
        print(p['number'], p['classification'], dict(roles), qs[:3], '…', qs[-1:] if len(qs) > 3 else '', p.get('issues', [])[:2])
    mocks = [m async for m in H.TDB.tejas_book_mocks.find({'book_id': b['id']})]
    for m in mocks:
        qs = m.get('questions', [])
        print('MOCK', m['label'], m['state'], len(qs), collections.Counter(q.get('subject') for q in qs), m.get('issues', [])[:4])
        wrong = [(q.get('number'), q.get('answer'), truth['questions'].get(q.get('number'), {}).get('key')) for q in qs if q.get('answer') != truth['questions'].get(q.get('number'), {}).get('key')]
        print(' key mismatches', len(wrong), wrong[:5], 'labels', collections.Counter(''.join(q.get('options', {})) for q in qs), 'sol', collections.Counter(q.get('solution_kind') for q in qs), 'cut', collections.Counter((q.get('cut') or {}).get('status') for q in qs))
        print(' issues', len(m.get('issues', [])), collections.Counter(i.split(': ', 1)[-1][:70] for i in m.get('issues', [])).most_common(6))
        print(' held cuts', [(q['original_number'], q['cut'].get('reason')) for q in qs if q.get('cut', {}).get('status') not in ('ok', None)][:4])
        print(' qkeys', sorted(qs[0].keys()) if qs else None)


async def run():
    try:
        await main(sys.argv[1] if len(sys.argv) > 1 else 'base')
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_')
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)

asyncio.run(run())
