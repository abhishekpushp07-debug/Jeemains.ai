"""TEST-ONLY (7 Dec 2026) Super Admin Mock 5 / Mock 7 on live: "Supabase file unavailable (530|403). Retry later." held a whole mock in
"Fix karna hai" with nothing to fix. The app's own routes and the real book worker; Supabase faked at the wire (fake_supabase229): every
save works, only READS of the mock's saved pictures answer 530 (Cloudflare page) or 403. Disposable DB, no network, no real keys.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/storage_read530.py"""
import asyncio, sys, time, types
from pathlib import Path
from urllib.parse import unquote
sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage_book229 import H, J, BM, DB, S, JOBS_COL, RESULTS, check, mkstaff, upload, cut_pdf, cancel_kicks, pump, finish, row, job  # noqa: E402
import httpx  # noqa: E402
from tejas import structure  # noqa: E402
from fake_supabase229 import FakeSupabase  # noqa: E402

M = '/api/admin/master'
CLOUDFLARE_530 = '<html><head><title>530</title></head><body>error code: 1016</body></html>'


class Reads(FakeSupabase):
    """Reads of saved pictures fail with `fail` = (code, body) for the next `left` reads (None: until switched off)."""
    def __init__(self, chunk):
        super().__init__(chunk)
        self.fail, self.left, self.failed = None, None, 0

    def __call__(self, req):
        p = unquote(req.url.path)
        if self.fail and req.method == 'GET' and p.startswith('/storage/v1/object/authenticated/') and '/crops/' in p and (self.left is None or self.left > 0):
            with self.lock:
                self.failed += 1
                if self.left is not None:
                    self.left -= 1
            code, body = self.fail
            return httpx.Response(code, text=body) if isinstance(body, str) else httpx.Response(code, json=body)
        return super().__call__(req)


async def live(own, mid):
    r = await own.post(M + '/status', json={'items': [{'kind': 'book_mock', 'id': mid}], 'to': 'live'}); await pump()
    return r


async def ready_book(own, sec, tag):
    bid = (await upload(own, cut_pdf(tag, long=True), 'TEST_' + tag, section_id=sec))['id']; await finish(own, bid)
    mk = await BM.find_one({'book_id': bid})
    return bid, mk['_id']


def shown(mk):
    return mk['state'], mk.get('issues'), mk.get('publish_hold'), bool(mk.get('set_id'))


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await structure.seed()
    sb = Reads(S.TUS_CHUNK)
    client = httpx.Client(transport=httpx.MockTransport(sb))
    S._client = lambda: client                                               # nothing leaves this process
    S.time = types.SimpleNamespace(time=time.time, sleep=lambda s: None)     # the storage code's own waits only
    S.STATE.update(down_until=0.0, strikes=0, last_error='', auth=None, bucket=None, failovers=0, last_failover=None, backup_since=None)
    try:
        own, _ = await mkstaff('owner', 'r530')
        slug = J(await own.post('/api/admin/catalog/exams', json={'name': 'RFX', 'short': 'RF', 'subjects': ['Physics'], 'color': 'rose'})).get('slug')
        sec = J(await own.post(f'/api/admin/catalog/exams/{slug}/sections', json={'name': 'Mock Tests', 'description': '', 'layout': 'list', 'kind': 'mocks'})).get('id')

        for label, fail in [('530 (Cloudflare page)', (530, CLOUDFLARE_530)), ('403', (403, {'statusCode': '403', 'error': 'Unauthorized', 'message': 'TEST refused'}))]:
            bid, mid = await ready_book(own, sec, 'R' + str(fail[0]))
            check(f'{label}: setup, the mock is ready', (await BM.find_one({'_id': mid}))['state'] == 'ready')
            sb.fail, sb.left, sb.failed = fail, None, 0
            r = await live(own, mid)
            mk, bk = await BM.find_one({'_id': mid}), await row(bid)
            print('   observed:', shown(mk), '| book:', bk['state'], (bk['payload'].get('storage_wait') or {}).get('error', '')[:120])
            check(f'{label}: Live pressed while picture reads fail: the mock is NOT held, has nothing to fix, keeps its Live request',
                  r.status_code == 200 and mk['state'] == 'ready' and not mk['issues'] and not mk.get('publish_hold') and mk.get('publish_requested'), shown(mk))
            check(f'{label}: the book says it waits for storage (by itself), with the code', (bk['payload'].get('storage_wait') or {}) and f'({fail[0]})' in str(bk['payload'].get('storage_wait')),
                  bk['payload'].get('storage_wait'))
            check(f'{label}: a read refused once is not called a wrong secret key', 'secret key' not in str(bk['payload'].get('storage_wait')), bk['payload'].get('storage_wait'))
            sb.fail = None; cancel_kicks()
            await JOBS_COL.update_many({'kind': 'book_step', 'payload.book_id': bid, 'status': 'queued'}, {'$set': {'next_run_at': 0}})
            await pump()
            mk = await BM.find_one({'_id': mid})
            check(f'{label}: storage answers again: the mock goes Live by itself, nothing for the owner to do', mk['state'] in ('published', 'scheduled') and mk.get('set_id'), shown(mk))

        # a short blip: 2 failed reads, then fine -> retried inside the same try, Live at once
        bid, mid = await ready_book(own, sec, 'RBLIP')
        sb.fail, sb.left, sb.failed = (530, CLOUDFLARE_530), 2, 0
        await live(own, mid)
        mk = await BM.find_one({'_id': mid})
        check('a 2-read 530 blip: retried at once, the mock goes Live in the same press', mk['state'] in ('published', 'scheduled') and sb.failed == 2, (shown(mk), sb.failed))

        # the live state today: a mock already held by the old storage note
        bid, mid = await ready_book(own, sec, 'ROLD')
        note = 'Supabase file unavailable (530). Retry later.'
        await BM.update_one({'_id': mid}, {'$set': {'state': 'held', 'issues': [note], 'publish_hold': note, 'publish_requested': True}})
        p = J(await own.get(f"/api/admin/books/{bid}/mocks/{mid}/problems"))
        check('old hold: the Fix page names it a storage hold the owner can retry', p.get('storage_hold') is True and p.get('general') == [note], {k: p.get(k) for k in ('storage_hold', 'general')})
        rev = J(await own.get(f'/api/admin/books/{bid}'))['revision']
        r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': rev, 'action': 'retry'}); await pump()
        mk = await BM.find_one({'_id': mid})
        check('old hold + "Dobara koshish karo" (book retry): the note goes and the mock goes Live', r.status_code == 200 and mk['state'] in ('published', 'scheduled') and not mk.get('publish_hold'), shown(mk))
        # exactly as on live: held, and its Live request already switched off by a later recheck
        bid, mid = await ready_book(own, sec, 'RLIVE')
        await BM.update_one({'_id': mid}, {'$set': {'state': 'held', 'issues': ['Supabase file unavailable (403). Retry later.'], 'publish_hold': 'Supabase file unavailable (403). Retry later.', 'publish_requested': False}})
        rev = J(await own.get(f'/api/admin/books/{bid}'))['revision']
        r = await own.post(f'/api/admin/books/{bid}/control', json={'revision': rev, 'action': 'retry'}); await pump()
        mk = await BM.find_one({'_id': mid})
        check('as on live (Live request off): retry clears the note, the mock is ready (Live ke liye taiyaar), nothing to fix', r.status_code == 200 and mk['state'] == 'ready' and not mk['issues'] and not mk.get('publish_hold'), shown(mk))
        await live(own, mid)
        mk = await BM.find_one({'_id': mid})
        check('...then the owner presses Live and it goes Live', mk['state'] in ('published', 'scheduled') and mk.get('set_id'), shown(mk))
        bid, mid = await ready_book(own, sec, 'RREAL')
        await BM.update_one({'_id': mid}, {'$set': {'state': 'held', 'issues': ['Printed question count conflicts with the proposed count; a missing source question cannot be waived.', note]}})
        p2 = J(await own.get(f"/api/admin/books/{bid}/mocks/{mid}/problems"))
        check('a mock with a real content problem (even beside a storage note) is not called a storage hold', p2.get('state') == 'held' and p2.get('storage_hold') is False, p2.get('storage_hold'))
    finally:
        cancel_kicks()
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB)
    print(f'TOTAL {len(RESULTS)} PASS {sum(RESULTS)} FAIL {len(RESULTS) - sum(RESULTS)}')


if __name__ == '__main__':
    asyncio.run(main())
