"""TEST-ONLY NeetLive Phase 7 (REQ-90): every outside connection empty -> a full student journey on an ISOLATED DB:
sign-up -> Home reads -> paper -> submit -> result -> analysis, with an outbound recorder (0 requests leave the process).
Run: cd /app/backend/tests && python -m pytest test_p7_journey_isolated.py -p no:asyncio -n0 -q -p no:cacheprovider
"""
import asyncio, os
import httpx, pytest
import analysis_fixture195 as F
from book_publishing_iso170 import H

LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(LOOP)
run = LOOP.run_until_complete
OUTSIDE = ['JEELIVE_APP_API', 'JEELIVE_SITE_URL', 'JEELIVE_SHARE_LINK_BASE', 'RAPID_FIRE_RETURN_URLS', 'APP_SERVER_KEY', 'SUPABASE_URL',
           'SUPABASE_SECRET_KEY', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'MEDIA_CDN_URL', 'JLIVE_TRACKING_SECRET_KEY',
           'JLIVE_COLLECTOR_URL', 'INDEXNOW_SITE_URL', 'CEO_DASHBOARD_KEY', 'WEBSITE_CEO_TOKEN']
OUT = []
_real = httpx.AsyncClient.send


async def _rec(self, request, *a, **k):
    if isinstance(self._transport, httpx.ASGITransport):
        return await _real(self, request, *a, **k)
    OUT.append(str(request.url.copy_with(query=None)))
    raise httpx.ConnectError('outbound blocked by test', request=request)


@pytest.fixture(scope='module')
def journey():
    httpx.AsyncClient.send = _rec
    try:
        yield run(F.build(others=1))
    finally:
        httpx.AsyncClient.send = _real
        run(H.tdbmod.client.drop_database(H.TEST_DB))


def test_outside_all_empty():
    assert [n for n in OUTSIDE if os.environ.get(n, '').strip()] == []


def test_full_student_journey(journey):
    c, aid = journey['hero'], journey['hero_attempt']

    async def go():
        me = await c.get('/api/auth/me')
        home = [(p, (await c.get(p)).status_code) for p in ('/api/catalog/exams', '/api/choice/home', '/api/my/tests',
                                                             '/api/series/all-india-jee', '/api/app-first', '/api/rapid-fire/state')]
        res = (await c.get(f'/api/attempts/{aid}/results')).json()
        r, an = await F.analysis(c, aid)
        return me.status_code, home, res, r.status_code, an
    me, home, res, an_code, an = run(go())
    assert me == 200
    assert all(code == 200 for _, code in home), home
    assert res.get('summary') and res['summary'].get('total_questions', 30) == 30, str(res)[:200]
    assert an_code == 200 and an and an['class']['state'] != 'preparing', an_code


def test_no_outbound(journey):
    assert OUT == [], OUT[:5]
