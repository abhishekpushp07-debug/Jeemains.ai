"""TEST-ONLY stand-in Witcircle server (Phase 83): signs every request with a TEST key, pulls every feed from an empty cursor, then by
its last cursors; keeps a rebuilt copy (tombstones remove), checks every picture URL. Used by tests/witcircle_feed_iso83.py."""
import hashlib
import hmac
import secrets
import time
from urllib.parse import urlencode



class StandIn:
    def __init__(self, http, key):
        self.http, self.key = http, key
        self.copy, self.cursors, self.calls, self.pages = {}, {}, 0, []

    def headers(self, path, params, key=None, ts=None, nonce=None):
        ts = str(int(ts if ts is not None else time.time()))
        nonce = nonce or secrets.token_urlsafe(18)
        q = urlencode(sorted((k, str(v)) for k, v in params.items()))
        # its own HMAC, from the contract text (WITCIRCLE_FEED_V1.md), not the server's helper
        msg = f'{ts}\n{nonce}\nGET\n{path}\n{q}'.encode()
        return {'X-Feed-Timestamp': ts, 'X-Feed-Nonce': nonce, 'X-Feed-Signature': hmac.new((key or self.key).encode(), msg, hashlib.sha256).hexdigest()}

    async def get(self, path, params=None, **kw):
        params = params or {}
        self.calls += 1
        return await self.http.get(path, params=params, headers=self.headers(path, params, **kw))

    async def index(self):
        r = await self.get('/api/feed/v1')
        return r.json()['feeds'] if r.status_code == 200 else []

    async def pull(self, feed, limit=500):
        """From the stand-in's last cursor to the end; returns the ids that came back (changed or gone)."""
        seen, store = [], self.copy.setdefault(feed, {})
        while True:
            r = await self.get(f'/api/feed/v1/{feed}', {'cursor': self.cursors.get(feed, '0'), 'limit': limit})
            if r.status_code != 200:
                raise RuntimeError(f'{feed}: {r.status_code} {r.text[:120]}')
            d = r.json()
            self.pages.append((feed, d['count']))
            for it in d['items']:
                seen.append(it['id'])
                if it.get('gone'):
                    store.pop(it['id'], None)
                else:
                    store[it['id']] = it
            self.cursors[feed] = d['cursor']
            if not d['more']:
                return seen

    async def pull_all(self):
        return {f: await self.pull(f) for f in await self.index()}

    async def check_picture(self, url):
        a, b = await self.http.get(url), await self.http.get(url)
        name = url.rsplit('/', 1)[-1]
        return {'hash_named': len(name) == 68 and name.endswith('.png'), 'ok': a.status_code == b.status_code == 200,
                'immutable': a.headers.get('cache-control') == 'public, max-age=31536000, immutable', 'same': a.content == b.content,
                'hash_true': hashlib.sha256(a.content).hexdigest() == name[:64], 'bytes': a.content}
