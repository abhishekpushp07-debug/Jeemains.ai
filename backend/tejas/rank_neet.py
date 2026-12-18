"""Phase 108 E (NeetLive `rank_neet`): the REAL Witcircle app-server Rank API, passed through as served.
GET /api/rank/neet, GET /api/rank/x/neet/meta (held in memory ≤ 5 min); POST /api/rank/neet/estimate and /api/rank/x/neet/{predict,
estimate, college, branch, compare} (no-store). Headers to the app server: X-WC-Build: 1, X-WC-Type: neet.12 | neet.11 (from the student's
class_level; default neet.12); X-JL-Relay = APP_SERVER_KEY only when a key is set (Phase 109: Rank needs no key). Address: env WITCIRCLE_APP_API.
Phase 109 (REQ-710): a college tool (x/neet/*) answered with any 4xx → our own 423 "Jaldi aa raha hai." (never the app server's text). Calm states: unset / the owner's Rank switch
Off → 503 "jaldi"; 423 from the app server → 423 SOON as served; down → 503 try again. At most 1 retry; never signs anybody out.
JeeLive: app_connect keeps its own /api/rank/* exactly as before (this module is never reached)."""
import asyncio, os, time

import httpx
import logging
from fastapi import HTTPException, Request
from fastapi.responses import Response

from .exam_site import SITE

GET = {'neet', 'x/neet/meta'}
POST = {'neet/estimate', *(f'x/neet/{t}' for t in ('predict', 'estimate', 'college', 'branch', 'compare'))}
TTL, MAX_BODY, WAIT = 300, 16 * 1024, 4.0
NO_STORE = {'Cache-Control': 'no-store'}
SOON = 'Rank abhi tayyar nahi hai. Thodi der mein dobara dekho.'
DOWN = 'Rank abhi load nahi hua. Retry dabao.'
TOOL_SOON = 'Jaldi aa raha hai.'
_held: dict = {}
log = logging.getLogger('tejas.rank_neet')
if not log.handlers:   # one line per app-server call (method, path, X-WC-Type, status): no address, no key, no body
    _h = logging.StreamHandler(); _h.setFormatter(logging.Formatter('%(levelname)s: %(name)s %(message)s'))
    log.addHandler(_h); log.setLevel(logging.INFO); log.propagate = False
_http = None


def on():
    return bool(SITE.get('rank_neet'))


def handles(method, path):
    return on() and path in (GET if method == 'GET' else POST)


def base():
    return (os.environ.get('WITCIRCLE_APP_API') or '').strip().rstrip('/')


def client():
    global _http
    if _http is None or _http.is_closed:
        _http = httpx.AsyncClient(timeout=httpx.Timeout(8.0, connect=3.0), headers={'User-Agent': 'neetlive-rank/1.0', 'Accept': 'application/json'})
    return _http


async def _kind(request):
    try:
        from .auth import current
        u = await current(request)
        return 'neet.11' if u.get('class_level') == 11 else 'neet.12'
    except Exception:   # noqa: BLE001  signed out / any session problem: the default, never a sign-out
        return 'neet.12'


async def _switch_on():
    from .witcircle_relay import switch
    return await switch('rank')


def _tool_soon():
    return HTTPException(423, TOOL_SOON, headers={'Retry-After': '1800', **NO_STORE})


async def _call(method, path, kind, body=None):
    if not base() or not await _switch_on():
        raise HTTPException(503, SOON, headers={'Retry-After': '30', **NO_STORE})
    h = {'X-WC-Build': '1', 'X-WC-Type': kind}
    key = os.environ.get('APP_SERVER_KEY') or ''
    if key:
        h['X-JL-Relay'] = key
    if body is not None:
        h['Content-Type'] = 'application/json'
    for attempt in (1, 2):   # at most one retry, only for a network error or a 5xx
        try:
            res = await asyncio.wait_for(client().request(method, f'{base()}/api/rank/{path}', content=body, headers=h), WAIT)
        except (httpx.HTTPError, asyncio.TimeoutError):
            res = None
        log.info('call %s %s %s -> %s', method, path, kind, res.status_code if res is not None else 'no answer')
        if res is not None and res.status_code in (401, 403, 407):   # a key problem between the servers is never the student's sign-out
            log.warning('rank_neet: app server refused the relay (%s)', res.status_code)
            if path.startswith('x/neet/'):
                raise _tool_soon()
            break
        if res is not None and res.status_code < 500:
            if path.startswith('x/neet/') and res.status_code >= 400:   # e.g. live host today: meta 422 "Input should be 'adv' or 'wb'"
                raise _tool_soon()
            return res
    raise HTTPException(503, DOWN, headers={'Retry-After': '5', **NO_STORE})


def _out(res, cache=False):
    head = {'Cache-Control': 'public, max-age=300'} if cache else dict(NO_STORE)
    if res.status_code == 423:
        head['Retry-After'] = res.headers.get('retry-after', '3600')
    return Response(res.content, status_code=res.status_code, media_type=res.headers.get('content-type', 'application/json'), headers=head)


async def get(path, request: Request):
    kind = await _kind(request)
    key = (base(), path, kind)   # per address and X-WC-Type: a class 11 table is never served to class 12
    hit = _held.get(key)
    if hit and hit[0] > time.monotonic():
        return Response(hit[1], media_type='application/json', headers={'Cache-Control': 'public, max-age=300'})
    res = await _call('GET', path, kind)
    if res.status_code == 200:
        _held[key] = (time.monotonic() + TTL, res.content)
        return _out(res, cache=True)
    return _out(res)


async def post(path, request: Request):
    body = await request.body()
    if len(body) > MAX_BODY:
        raise HTTPException(413, 'Request too large')
    return _out(await _call('POST', path, await _kind(request), body))
