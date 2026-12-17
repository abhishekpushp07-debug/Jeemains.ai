// Wit Card feed v1 example (Node 18+, no packages). Env: NEETLIVE, WITCARD_KEY, SANDBOX=1 for the frozen TEST sandbox set.
// Pulls every feed from cursor 0 (keep `cursor` per feed in your own store to pull only changes next time).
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
