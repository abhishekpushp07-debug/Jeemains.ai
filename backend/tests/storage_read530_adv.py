"""TEST-ONLY (T1, 7 Dec 2026) adversarial cases for the Mock 5 / Mock 7 storage-read fix (storage_read530.py's harness).
A. sb_get classification at the wire: 520/522/524 -> wait 'away'; 400 wrapping statusCode '404' -> StorageError code 404 (not a wait);
   401 -> wait 'blocked' with the key text; 402 / 540 -> 'blocked'; 403 -> 'away' without key text.
B. end to end Live presses: 522 / 401 on reads -> not held, book waits; a genuine missing picture (404) -> what the owner sees.
C. storage_hold flag: false for ready, false with a real general issue beside the note, true for the newer wait note; reviewer GET.
Disposable tejas_isolated_* DB, fake Supabase only, no network, no real keys.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/storage_read530_adv.py"""
import asyncio, sys, time, types
from pathlib import Path
from urllib.parse import unquote
sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage_book229 import H, J, BM, DB, S, JOBS_COL, RESULTS, check, mkstaff, upload, cut_pdf, cancel_kicks, pump, finish, row, job  # noqa: E402
import httpx  # noqa: E402
from tejas import structure  # noqa: E402
from fake_supabase229 import FakeSupabase  # noqa: E402
from storage_read530 import Reads, live, ready_book, shown, CLOUDFLARE_530  # noqa: E402

M = '/api/admin/master'
NOTE = 'Supabase file unavailable (530). Retry later.'


def reset_state():
    S.STATE.update(down_until=0.0, strikes=0, last_error='', auth=None, bucket=None, failovers=0, last_failover=None, backup_since=None)


def unit(sb, fail):
    """One direct sb_get on a crop path while reads answer `fail`; returns the exception (or None)."""
    reset_state()
    sb.fail, sb.left, sb.failed = fail, None, 0
    try:
        S.sb_get(S.bucket_name(), 'jeelive/books/00000000-0000-0000-0000-000000000000/crops/x.png')
        return None
    except Exception as exc:  # noqa: BLE001
        return exc
    finally:
        sb.fail = None


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    sb = Reads(S.TUS_CHUNK)
    client = httpx.Client(transport=httpx.MockTransport(sb))
    S._client = lambda: client
    S.time = types.SimpleNamespace(time=time.time, sleep=lambda s: None)
    reset_state()
    try:
        # ---- A. wire classification
        for code in (520, 522, 524, 530):
            body = CLOUDFLARE_530.replace('530', str(code))
            e = unit(sb, (code, body))
            check(f'A sb_get {code} -> StorageWaiting scope away (not a hold)', isinstance(e, S.StorageWaiting) and e.scope == 'away' and e.code == code, (type(e), getattr(e, 'scope', None), e))
        e = unit(sb, (400, {'statusCode': '404', 'error': 'not_found', 'message': 'Object not found'}))
        check('A sb_get 400/statusCode 404 (genuinely missing) -> plain StorageError code 404, not a wait',
              type(e) is S.StorageError and e.code == 404 and 'Supabase file unavailable (404)' in str(e), (type(e), getattr(e, 'code', None), e))
        e = unit(sb, (401, {'statusCode': '401', 'error': 'Unauthorized', 'message': 'TEST bad key'}))
        check('A sb_get 401 -> StorageWaiting blocked with the secret key text', isinstance(e, S.StorageWaiting) and e.scope == 'blocked' and 'secret key' in (e.reason + e.step), (type(e), getattr(e, 'scope', None), getattr(e, 'reason', '')))
        e = unit(sb, (402, {'statusCode': '402', 'error': 'Payment', 'message': 'TEST billing'}))
        check('A sb_get 402 -> blocked (billing text)', isinstance(e, S.StorageWaiting) and e.scope == 'blocked' and 'billing' in e.reason.lower(), (type(e), getattr(e, 'scope', None), getattr(e, 'reason', '')))
        e = unit(sb, (540, '<html>paused</html>'))
        check('A sb_get 540 -> blocked (paused text)', isinstance(e, S.StorageWaiting) and e.scope == 'blocked' and 'paused' in e.reason.lower(), (type(e), getattr(e, 'scope', None), getattr(e, 'reason', '')))
        e = unit(sb, (403, {'statusCode': '403', 'error': 'Unauthorized', 'message': 'TEST refused'}))
        check('A sb_get 403 -> away, no secret-key text', isinstance(e, S.StorageWaiting) and e.scope == 'away' and 'secret key' not in (e.reason + e.step), (type(e), getattr(e, 'scope', None), getattr(e, 'reason', '')))
        e = unit(sb, (400, {'statusCode': '403', 'error': 'Unauthorized', 'message': 'TEST wrapped'}))
        check('A sb_get 400 wrapping statusCode 403 -> away', isinstance(e, S.StorageWaiting) and e.scope == 'away', (type(e), getattr(e, 'scope', None)))
        reset_state()

        # ---- B. end to end
        own, _ = await mkstaff('owner', 'r530a'); rev_c, _ = await mkstaff('reviewer', 'r530a')
        slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'RFA', 'short': 'RA', 'subjects': ['Physics'], 'color': 'rose'})).get('slug')
        sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')
        for label, fail, keytext in [('522', (522, CLOUDFLARE_530.replace('530', '522')), False), ('401', (401, {'statusCode': '401', 'error': 'Unauthorized', 'message': 'TEST bad key'}), True)]:
            reset_state()
            bid, mid = await ready_book(own, sec, 'A' + label)
            sb.fail, sb.left, sb.failed = fail, None, 0
            r = await live(own, mid)
            mk, bk = await BM.find_one({'_id': mid}), await row(bid)
            w = bk['payload'].get('storage_wait') or {}
            check(f'B {label} on reads during Live: mock not held, keeps Live request', r.status_code == 200 and mk['state'] == 'ready' and not mk['issues'] and mk.get('publish_requested'), shown(mk))
            check(f'B {label}: book storage_wait names ({label})' + (' and the key' if keytext else ''), w and f'({label})' in str(w) and (('secret key' in str(w)) == keytext), w)
            sb.fail = None; cancel_kicks(); reset_state()
            await JOBS_COL.update_many({'kind': 'book_step', 'payload.book_id': bid, 'status': 'queued'}, {'$set': {'next_run_at': 0}})
            await pump()
            mk = await BM.find_one({'_id': mid})
            check(f'B {label}: storage back -> goes Live by itself', mk['state'] in ('published', 'scheduled') and mk.get('set_id'), shown(mk))

        reset_state()
        bid, mid = await ready_book(own, sec, 'A404')
        sb.fail, sb.left, sb.failed = (400, {'statusCode': '404', 'error': 'not_found', 'message': 'Object not found'}), None, 0
        await live(own, mid)
        sb.fail = None; cancel_kicks()
        mk = await BM.find_one({'_id': mid})
        print('   404 observed:', shown(mk))
        check('B genuine missing picture (404): mock is held (a real fault, not a silent wait)', mk['state'] == 'held' and any('(404)' in x for x in mk['issues']), shown(mk))
        p = J(await own.get(f'/api/admin/books/{bid}/mocks/{mid}/problems'))
        print('   404 problems storage_hold =', p.get('storage_hold'), p.get('general'))
        check('B genuine missing picture (404): NOT labelled a storage hold ("no mistake, just retry")', p.get('storage_hold') is False, p.get('storage_hold'))

        # ---- C. flag
        bid, mid = await ready_book(own, sec, 'AFLAG')
        p = J(await own.get(f'/api/admin/books/{bid}/mocks/{mid}/problems'))
        check('C storage_hold false (bool) for a non-held ready mock', p.get('storage_hold') is False and p.get('state') == 'ready', p.get('storage_hold'))
        await BM.update_one({'_id': mid}, {'$set': {'state': 'held', 'issues': ['Printed instructions or marking rules are missing for this mock.', NOTE], 'publish_hold': NOTE}})
        p = J(await own.get(f'/api/admin/books/{bid}/mocks/{mid}/problems'))
        check('C real general issue + storage note -> storage_hold false', p.get('storage_hold') is False and len(p.get('general', [])) == 2, (p.get('storage_hold'), p.get('general')))
        await BM.update_one({'_id': mid}, {'$set': {'issues': ['Supabase abhi file nahi de raha (530). Thodi der mein apne aap phir koshish hogi.'], 'publish_hold': 'x'}})
        p = J(await own.get(f'/api/admin/books/{bid}/mocks/{mid}/problems'))
        check('C newer wait-note text alone -> storage_hold true', p.get('storage_hold') is True, p.get('storage_hold'))
        await BM.update_one({'_id': mid}, {'$set': {'issues': [NOTE], 'publish_hold': NOTE}})
        rv = await rev_c.get(f'/api/admin/books/{bid}/mocks/{mid}/problems')
        check('C reviewer GET problems on a storage-held mock: 200 and storage_hold present', rv.status_code == 200 and J(rv).get('storage_hold') is True, (rv.status_code, rv.text[:200]))
        rv = await rev_c.get(f'/api/admin/books/{bid}/mocks/{mid}/problems')
        brev = J(await own.get(f'/api/admin/books/{bid}'))['revision']
        rc = await rev_c.post(f'/api/admin/books/{bid}/control', json={'revision': brev, 'action': 'retry'})
        print('   reviewer control retry ->', rc.status_code, rc.text[:160])
        check('C reviewer cannot press book retry (control is owner-only)', rc.status_code in (401, 403, 404), rc.status_code)
        await pump()
        rc = await own.post(f'/api/admin/books/{bid}/control', json={'revision': brev - 1 if isinstance(brev, int) else 'stale', 'action': 'retry'})
        check('C owner retry with a stale revision is refused (409/422), nothing changes', rc.status_code in (409, 422), (rc.status_code, rc.text[:160]))
        rc = await own.post(f'/api/admin/books/{bid}/control', json={'revision': J(await own.get(f'/api/admin/books/{bid}'))['revision'], 'action': 'retry'}); await pump()
        mk = await BM.find_one({'_id': mid})
        check('C owner retry clears the storage hold (Live request off -> ready)', rc.status_code == 200 and mk['state'] == 'ready' and not mk['issues'], shown(mk))

        # ---- D. as on live: one book, several mocks; one Live, one storage-held. Book retry must not disturb the Live one.
        from book_publishing_iso170 import build_pdf, q3
        K = [(1, 'B'), (2, 'B'), (3, 'C')]
        bid = (await upload(own, build_pdf([{'n': i, 'qs': q3(f'D{i}'), 'keys': K} for i in (1, 2, 3)]), 'TEST_R530_MULTI', section_id=sec))['id']; await finish(own, bid)
        ms = [m async for m in BM.find({'book_id': bid}).sort('order', 1)]
        check('D setup: three ready mocks in one book', len(ms) == 3 and all(m['state'] == 'ready' for m in ms), [m['state'] for m in ms])
        await live(own, ms[0]['_id'])
        m0 = await BM.find_one({'_id': ms[0]['_id']})
        check('D setup: mock 1 is Live', m0['state'] in ('published', 'scheduled') and m0.get('set_id'), shown(m0))
        await BM.update_one({'_id': ms[1]['_id']}, {'$set': {'state': 'held', 'issues': ['Supabase file unavailable (403). Retry later.'], 'publish_hold': 'Supabase file unavailable (403). Retry later.', 'publish_requested': False}})
        before = {k: m0.get(k) for k in ('state', 'set_id', 'generation', 'published_generation', 'revision')}
        set_before = await DB.tejas_sets.find_one({'$or': [{'_id': m0['set_id']}, {'id': m0['set_id']}]}) if m0.get('set_id') else None
        rc = await own.post(f'/api/admin/books/{bid}/control', json={'revision': J(await own.get(f'/api/admin/books/{bid}'))['revision'], 'action': 'retry'}); await pump()
        m0b, m1b, m2b = [await BM.find_one({'_id': m['_id']}) for m in ms]
        after = {k: m0b.get(k) for k in ('state', 'set_id', 'generation', 'published_generation', 'revision')}
        set_after = await DB.tejas_sets.find_one({'$or': [{'_id': m0['set_id']}, {'id': m0['set_id']}]}) if m0.get('set_id') else None
        check('D book retry: the Live mock is untouched (state, set, generation)', rc.status_code == 200 and {k: before[k] for k in ('state', 'set_id', 'generation', 'published_generation')} == {k: after[k] for k in ('state', 'set_id', 'generation', 'published_generation')}, (before, after))
        check('D book retry: the Live set keeps its status and questions', (set_before or {}).get('status') == (set_after or {}).get('status') and len((set_before or {}).get('questions') or []) == len((set_after or {}).get('questions') or []),
              ((set_before or {}).get('status'), (set_after or {}).get('status')))
        check('D book retry: the storage-held mock is ready, nothing to fix', m1b['state'] == 'ready' and not m1b['issues'] and not m1b.get('publish_hold'), shown(m1b))
        check('D book retry: the untouched ready mock stays ready, not Live by itself', m2b['state'] == 'ready' and not m2b.get('set_id'), shown(m2b))
        bk = await row(bid)
        check('D book retry: the book ends settled (not stuck in matching / no storage wait)', bk['state'] not in ('received', 'reading', 'matching') and not bk['payload'].get('storage_wait'), (bk['state'], bk['payload'].get('storage_wait')))
    finally:
        cancel_kicks()
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
    print(f'TOTAL {len(RESULTS)} PASS {sum(RESULTS)} FAIL {len(RESULTS) - sum(RESULTS)}')


if __name__ == '__main__':
    asyncio.run(main())
