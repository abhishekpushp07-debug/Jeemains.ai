"""Phase 99 J (REQ-568): optional "something changed" pings to Witcircle's server, Off by default (owner switch `witcircle_pings`).
On: after a ledger rebuild that changed a feed, one signed POST {server}/inbound/v1/neet-ug/changed with {version, feeds: {name: head cursor}},
at most once a minute, 3 s timeout, never retried. A ping only says "pull now"; it carries no records and no personal data.
Off, no WITCIRCLE_SERVER_URL or no key: nothing is sent, ever."""
import json
import time

from . import feed_core as FC

SWITCH = 'witcircle_pings'
EVERY = 60
_dirty, _state, _on = set(), {'last': 0.0, 'sent': 0, 'failed': 0, 'last_outcome': None}, {}


def dirty(feed):
    _dirty.add(feed)


def forget():
    _on.clear()


async def is_on():
    hit = _on.get('v')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    v = bool((await FC.FLAGS.find_one({'_id': SWITCH}, {'on': 1}) or {}).get('on'))
    _on['v'] = (time.monotonic() + 3, v)
    return v


async def maybe():
    from . import witcircle_relay as WR
    if not _dirty or not await is_on() or not WR.server() or not FC.key() or time.time() - _state['last'] < EVERY:
        return False
    feeds = {}
    for f in sorted(_dirty):
        h = await FC.ITEMS.find_one({'feed': f}, {'seq': 1}, sort=[('seq', -1)])
        feeds[f] = str(h['seq']) if h else '0'
    _dirty.clear()
    _state['last'] = time.time()
    raw = json.dumps({'version': 'v1', 'feeds': feeds}, separators=(',', ':')).encode()
    path = f'/inbound/v1/{WR.EXAM}/changed'
    from urllib.parse import urlsplit
    try:
        r = await WR.client().post(WR.server() + path, content=raw, headers=WR.signed('POST', urlsplit(WR.server()).path.rstrip('/') + path, {}, raw))
        _state['last_outcome'] = r.status_code
        _state['sent' if r.status_code < 300 else 'failed'] += 1
    except Exception:  # noqa: BLE001  a ping is a hint; Witcircle's normal pull still finds everything
        _state['failed'] += 1
        _state['last_outcome'] = 'timeout'
    return True


async def view():
    from . import witcircle_relay as WR
    return {'on': await is_on(), 'server_set': bool(WR.server()), 'sent': _state['sent'], 'failed': _state['failed'],
            'last_at': _state['last'] or None, 'last_outcome': _state['last_outcome'], 'every_seconds': EVERY}
