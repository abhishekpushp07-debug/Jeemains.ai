# Wit Card handover pack v1 (NeetLive → Wit Card team, Phase 105, 14 Dec 2026)

Wit Card is the second partner app on NeetLive's feed v1. It reads **the same NEET data as Witcircle**: the same feeds, records, cursors and student pseudonyms. It uses **its own key**, and the owner has **its own switch** for it. The full contract is `WITCIRCLE_FEED_V1.md` (frozen, additive-only). Every rule there applies to Wit Card word for word. The only differences are the key names and the switch.

**Rank / Dream / Mission / Rapid Fire:** Wit Card gets these **directly from Witcircle's server**, not from NeetLive. NeetLive's inbound relays and its "changed" pings stay Witcircle-only. In v1, Wit Card only pulls.

## 1. What you get from the NeetLive owner
- `WITCARD_FEED_KEY`: your key. It must be different from every Witcircle key; an equal key is never accepted.
- `WITCARD_FEED_KEY_NEXT` (only during a key change): both keys work until the owner retires the old one.
- `WITCARD_SANDBOX_KEY`: reads only a frozen TEST data set. Use it to build and test your puller before the real switch is On.
- The owner turns **Super Admin › Witcircle feed › Wit Card feed** On. Until then, every request is `503 {"off": true}`.

## 2. Pull (same as Witcircle)
1. `GET /api/feed/v1` lists the feeds (`papers`, `series`, `catalogue`, `score650`, `high-chance`, `chapter-wise`, `choice`, `misfire`, `keys`, `results`, `rank`, `matched`, `matched-cards`, `pictures`, `students`).
2. For each feed: `GET /api/feed/v1/{feed}?cursor=0&limit=500`. Repeat with the returned `cursor` while `more` is true.
3. **Keep each feed's last `cursor`** and pull from it next time: you get only changes.
4. **Deletions:** `{"id": "...", "gone": true}` means delete that record on your side. When a student deletes their account, their pseudonym arrives as a tombstone in `students`, and their results and rank leave.
5. **Pictures:** `GET /api/media/feed/v1/{sha256}.png` needs no signature and is immutable. Cache it forever; a changed picture has a new hash.
6. **Students** are only `p_<32 hex>`. This is the same pseudonym Witcircle sees, so you can join with Witcircle's Rank data. A record never carries a phone, PIN, name or session.

## 3. Sign every request (HMAC-SHA256)
- `text = ts + "\n" + nonce + "\n" + "GET" + "\n" + path + "\n" + sorted_query`
- Headers: `X-Feed-Timestamp` (unix seconds, ±5 minutes), `X-Feed-Nonce` (16–64 of `A-Z a-z 0-9 _ -`, **one use**), `X-Feed-Signature` (hex).
- Sandbox: sign with `WITCARD_SANDBOX_KEY` and add `X-Feed-Sandbox: 1`. A sandbox key without the header is refused; a real key with the header is 401.

## 4. Answers
- `200`: a page.
- `304`: you sent `If-None-Match` with the page's ETag and nothing changed.
- `503 {"off": true}`: Off, or no key. Retry later; `Retry-After` says when.
- `401`: wrong signature, old timestamp or a reused nonce.
- `429 {"error": "slow_down"}`: over your limit (300 requests / minute / key by default). Wait `Retry-After` seconds, then sign again. Your limit is your own, so Witcircle's traffic never slows you down, and yours never slows Witcircle.

## 5. Python example (standard library only), `scripts/neetlive/witcard_examples/pull.py`
```python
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
```
Run: `NEETLIVE=https://neetlive.ai WITCARD_KEY=... SANDBOX=1 python pull.py`

## 6. JavaScript example (Node 18+, no packages), `scripts/neetlive/witcard_examples/pull.mjs`
```js
import { createHmac, randomBytes } from 'node:crypto';

const BASE = process.env.NEETLIVE.replace(/\/$/, ''), KEY = process.env.WITCARD_KEY, SANDBOX = process.env.SANDBOX === '1';

async function get(path, params = {}) {
  const q = new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)]).sort(([a], [b]) => (a < b ? -1 : 1))).toString();
  const ts = String(Math.floor(Date.now() / 1000)), nonce = randomBytes(18).toString('base64url');
  const sig = createHmac('sha256', KEY).update(`${ts}\n${nonce}\nGET\n${path}\n${q}`).digest('hex');
  const r = await fetch(BASE + path + (q ? `?${q}` : ''), { headers: { 'X-Feed-Timestamp': ts, 'X-Feed-Nonce': nonce, 'X-Feed-Signature': sig, ...(SANDBOX ? { 'X-Feed-Sandbox': '1' } : {}) } });
  if (r.status === 429) { await new Promise((ok) => setTimeout(ok, 1000 * Number(r.headers.get('retry-after') || 5))); return get(path, params); }
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
}

const copy = {};
for (const feed of (await get('/api/feed/v1')).feeds) {
  const store = (copy[feed] = new Map());
  let cursor = '0';
  for (;;) {
    const page = await get(`/api/feed/v1/${feed}`, { cursor, limit: 500 });
    for (const it of page.items) (it.gone ? store.delete(it.id) : store.set(it.id, it));
    cursor = page.cursor;
    if (!page.more) break;
  }
}
console.log('PULLED', JSON.stringify(Object.fromEntries(Object.keys(copy).sort().map((f) => [f, copy[f].size]))));
```
Run: `NEETLIVE=https://neetlive.ai WITCARD_KEY=... SANDBOX=1 node pull.mjs`

**Proof (14 Dec 2026):**
- `tests/witcard_iso105.py` › 549 starts the real app on a disposable TEST DB, with only `WITCARD_SANDBOX_KEY` set in that process.
- Both examples pulled the whole sandbox over HTTP, and their counts matched the frozen file: catalogue 3, chapter-wise 1, choice 1, misfire 1, papers 2, rank 3, results 3, students 3; all other feeds 0.
- The same key without `SANDBOX=1` got 503 off.

## 7. Day-one checklist
1. Build against the sandbox (section 5 or 6, with `SANDBOX=1`).
2. Send the owner a request for the real `WITCARD_FEED_KEY`. It is generated by you or the owner, it is never the Witcircle key, and it is shared out of band, never in chat or code.
3. The owner sets it in the deploy settings, redeploys, and turns the Wit Card switch On.
4. Pull from cursor 0 once, then every few minutes from your saved cursors.
5. For Rank / Dream / Mission / Rapid Fire, call Witcircle's server (ask the Witcircle team for that contract).
