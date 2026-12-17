"""Wit Card feed v1 example (Python 3, standard library only). Pulls every feed from your saved cursors, signs each request.
Env: NEETLIVE (e.g. https://neetlive.ai), WITCARD_KEY (your key), SANDBOX=1 to read only the frozen TEST sandbox set.
Cursors are kept in cursors.json next to this file; {"id": ..., "gone": true} means delete that record on your side."""
import hashlib, hmac, json, os, secrets, time, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urlencode

BASE, KEY, SANDBOX = os.environ['NEETLIVE'].rstrip('/'), os.environ['WITCARD_KEY'], os.environ.get('SANDBOX') == '1'
STATE = Path(os.environ.get('CURSORS', Path(__file__).with_name('cursors.json')))


def get(path, params=None):
    params = {k: str(v) for k, v in (params or {}).items()}
    q = urlencode(sorted(params.items()))
    ts, nonce = str(int(time.time())), secrets.token_urlsafe(18)
    sig = hmac.new(KEY.encode(), f'{ts}\n{nonce}\nGET\n{path}\n{q}'.encode(), hashlib.sha256).hexdigest()
    h = {'X-Feed-Timestamp': ts, 'X-Feed-Nonce': nonce, 'X-Feed-Signature': sig, **({'X-Feed-Sandbox': '1'} if SANDBOX else {})}
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{BASE}{path}' + (f'?{q}' if q else ''), headers=h), timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:   # slow down: wait as told, then sign again (a nonce is one use)
                time.sleep(int(e.headers.get('Retry-After', '5')))
                return get(path, params)
            raise


cursors = json.loads(STATE.read_text()) if STATE.exists() else {}
copy = {}
for feed in get('/api/feed/v1')['feeds']:
    store = copy.setdefault(feed, {})
    while True:
        page = get(f'/api/feed/v1/{feed}', {'cursor': cursors.get(feed, '0'), 'limit': 500})
        for item in page['items']:
            store.pop(item['id'], None) if item.get('gone') else store.__setitem__(item['id'], item)
        cursors[feed] = page['cursor']
        if not page['more']:
            break
STATE.write_text(json.dumps(cursors))
print('PULLED', json.dumps({f: len(v) for f, v in sorted(copy.items())}, separators=(',', ':')))
