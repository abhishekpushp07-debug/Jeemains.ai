"""TEST-ONLY Phase 103e N (deploy blocker 1): a write from the page on the deployed address itself (Origin = the request's own Host, e.g.
https://<app>.emergent.host before the neetlive.ai domain is linked) is not cross-origin and is accepted on NeetLive (`same_origin_writes`).
A foreign origin is still refused 403 origin_denied, the configured origins work as before, and with the flag Off (JeeLive) the same-host
write is still refused (unchanged). Disposable NEET DB. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/same_origin_iso103.py"""
import asyncio, os, sys, uuid
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS  # noqa: E402
import httpx  # noqa: E402
from tejas import structure  # noqa: E402
from tejas.exam_site import SITE  # noqa: E402

DEPLOYED = 'https://neetlive-p103.emergent.host'


async def signup(base, origin):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=base, headers={'Origin': origin} if origin else {}) as c:
        r = await c.post('/api/auth/phone/signup', json={'phone': '97' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
        return r.status_code, 'origin_denied' if 'origin_denied' in r.text else None


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    check('NeetLive flag on (site.json same_origin_writes)', SITE.get('same_origin_writes') is True, SITE.get('same_origin_writes'))
    check('a write from the deployed address itself (Origin = Host) is accepted', await signup(DEPLOYED, DEPLOYED) == (200, None))
    got = await signup(DEPLOYED, 'https://evil.example')
    check('a foreign origin is still refused 403 origin_denied', got == (403, 'origin_denied'), got)
    check('a look-alike origin (other port / host suffix) is refused', await signup(DEPLOYED, DEPLOYED + ':8443') == (403, 'origin_denied')
          and await signup(DEPLOYED, 'https://neetlive-p103.emergent.host.evil.example') == (403, 'origin_denied'))
    check('the configured origin neetlive.ai works as before', (await signup(DEPLOYED, 'https://neetlive.ai'))[0] == 200)
    check('no Origin header (a non-browser client) works as before', (await signup(DEPLOYED, None))[0] == 200)
    SITE['same_origin_writes'] = False
    try:
        check('flag Off (JeeLive): the same-host write is refused exactly as before', await signup(DEPLOYED, DEPLOYED) == (403, 'origin_denied'))
    finally:
        SITE['same_origin_writes'] = True


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
