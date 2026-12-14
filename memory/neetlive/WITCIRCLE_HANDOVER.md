# Witcircle handover pack v2 (NeetLive → Witcircle team, Phase 99, 13 Dec 2026)

What is new in v2: two keys during a rotation, a sandbox, a rate limit with Retry-After, optional "changed" pings, the `students` feed (deletion tombstones), CDN picture URLs and a JavaScript example. The plain connect-day steps are in `WITCIRCLE_CONNECT_DAY.md`. Real connection is still **parked**: it waits for the owner (address, key and contract).

## 1. Feed v1: how to pull NEET (full contract: `WITCIRCLE_FEED_V1.md`)
1. Get the shared key `WITCIRCLE_FEED_KEY` from the NeetLive owner. Never use a JeeLive key.
2. Ask the owner to turn Super Admin › Witcircle feed On.
3. `GET {NEETLIVE}/api/feed/v1` returns the list of feeds. For each feed, pull `GET /api/feed/v1/{feed}?cursor=0&limit=500` and repeat with the returned `cursor` while `more` is true.
4. Keep each feed's last `cursor`. Next time, pull from it: you get only changes, and `{id, gone: true}` means delete.
5. Pictures: fetch `/api/media/feed/v1/{sha256}.png` once and cache it forever (immutable); a new picture has a new hash.
6. Answers you may see:
   - 503 `{off: true}`: the feed is Off or has no key. Retry later.
   - 401: the signature is wrong.
   - 304: send `If-None-Match` with the page's ETag; nothing changed.

**Signing example (Python):**
```python
import hashlib, hmac, secrets, time
from urllib.parse import urlencode
def feed_headers(key, path, params):
    ts, nonce = str(int(time.time())), secrets.token_urlsafe(18)
    text = f"{ts}\n{nonce}\nGET\n{path}\n{urlencode(sorted(params.items()))}"
    return {"X-Feed-Timestamp": ts, "X-Feed-Nonce": nonce,
            "X-Feed-Signature": hmac.new(key.encode(), text.encode(), hashlib.sha256).hexdigest()}
# feed_headers(KEY, "/api/feed/v1/papers", {"cursor": "0", "limit": "500"})
```
**Signing example (shell):**
```sh
TS=$(date +%s); NONCE=$(openssl rand -hex 12); P=/api/feed/v1/papers; Q='cursor=0&limit=500'
SIG=$(printf '%s\n%s\nGET\n%s\n%s' "$TS" "$NONCE" "$P" "$Q" | openssl dgst -sha256 -hmac "$KEY" -hex | sed 's/^.* //')
curl -s "$NEETLIVE$P?$Q" -H "X-Feed-Timestamp: $TS" -H "X-Feed-Nonce: $NONCE" -H "X-Feed-Signature: $SIG"
```

## 2. Inbound v1: what NeetLive calls on Witcircle (proposal: `WITCIRCLE_INBOUND_V1.md`)
- `{WITCIRCLE_SERVER_URL}/inbound/v1/neet-ug/` with `rank/meta`, `rank/predict` (POST), `dream`, `mission` and `rapid-fire`.
- Signed the same way, with the key and a body hash for POST. The student is only `p_<32 hex>`.
- Answer within 3 s.

## 3. NEET facts
- **Paper:** NEET UG is 180 questions = 45 each of Physics, Chemistry, Botany and Zoology.
  - Every question is MCQ with options A–D.
  - Marking is +4 / −1 / 0 (skipped), so the maximum is **720**.
  - 180 minutes.
- **No shifts:** NEET has one paper a year, no shifts and no January / April sessions. Never Mathematics, never numerical answers.
- **Series times are IST:** a day opens at its `opens_at`, the last start is `last_start_at`, and it closes at `closes_at` (epoch seconds in the feed; the owner sets the times, for example 00:01 / 20:59 / 23:59).
  - Series results (score, answers, solutions) open right after submission; the day's All India rank waits until the day's result release.
- **Score 650** (machine name `score200`) has two series, Bloodline and Wingfire. **High Chance** is lists of likely questions, for open subjects only.

## 4. Hinglish word rules (what students read)
- Hinglish in Latin letters, short and calm, for example "Abhi jud nahi paaya. Thodi der baad try karein.", "Try again", "Khelo".
- Never JEE, IIT, JoSAA, BITSAT, COMEDK, "shift", January, AITS or Maths on any NEET screen. Say "paper", "Series" and "NEET UG".
- The rank screen title is exactly "NEET rank & college predictor". The Dream meter is on 0–720.
- Keep existing NeetLive labels byte-identical when you show them.

## 5. What the website grades
- Students take tests through NeetLive's own student APIs; **NeetLive's server grades every attempt** (provisional decision, Phase 84).
- Witcircle receives ordinary papers' keys only inside a submitted attempt's result. A series paper's keys come in the `keys` feed after the day's result release.
- Key corrections arrive as a new `key_version` plus regraded `results`. The latest version is the default, and the original is listed first in `score_versions`.

## 6. Checklist: what Witcircle must send back to NeetLive
- [ ] Witcircle's server address (`WITCIRCLE_SERVER_URL`) and confirmation of the shared key.
- [ ] Confirmation or changes to the inbound v1 doors and reply shapes (section 2).
- [ ] Your signature check on inbound calls (±5 min, nonce once), and whether you sign replies.
- [ ] `rank/predict` and `rank/meta` for NEET UG (0–720, categories, states, college rows: `name, state, quota, course, closing_rank, chance`).
- [ ] `dream` (meter 0–720) and `mission` counts per `p_` pseudonym. Never a phone, name or other student's data.
- [ ] `rapid-fire`: an https `play_url` per pseudonym, and how a game result comes back (Phase 86).
- [ ] The Rank / Rapid Fire release rules on your side (when a day's All India rank opens).
- [ ] Confirmation that you never call NeetLive with JeeLive keys, and never send JEE rows for `neet-ug`.
- [ ] A TEST endpoint we can point the stand-in proof at before going live.


## v2 additions (Phase 99)
- **Feed v1 is frozen.** Changes are additive only: new fields, new feeds and new optional headers. Nothing is ever renamed, removed or retyped inside v1; that would need `/api/feed/v2`. Ignore fields you do not know.
- **Two keys during a rotation.** NeetLive accepts `WITCIRCLE_FEED_KEY` and the optional `WITCIRCLE_FEED_KEY_NEXT` at the same time. The owner retires one on the card; the card shows only fingerprints and the audit row keeps only the fingerprint. NeetLive signs its own calls to you with `WITCIRCLE_FEED_KEY`. Pseudonyms do not depend on a key, so they stay the same through a rotation.
- **Sandbox.** Sign with `WITCIRCLE_SANDBOX_KEY` and add the header `X-Feed-Sandbox: 1`. You get a frozen TEST data set with the real v1 shapes, even while the real feed is Off. The sandbox never reads NeetLive's database. Its cursor is a position in the list. It has no pictures.
- **Rate limit.** 300 signed requests per key per minute, counted across all servers (`WITCIRCLE_FEED_RATE`). Above that you get `429 {error: slow_down, retry_after}` with a `Retry-After` header. Wait that many seconds, then continue from the same cursor; nothing is lost.
- **"Changed" pings.** Off by default; the owner turns them On on the card. You get at most one signed `POST {your server}/inbound/v1/neet-ug/changed` per minute with body `{"version": "v1", "feeds": {"results": "<head cursor>", …}}`. The ping only says "pull now" and carries no records. Missing a ping loses nothing.
- **`students` feed.** One record `{id: <pseudonym>, student: <pseudonym>}` per student with results. When a student deletes their account, the next delta carries `{id: <pseudonym>, gone: true}`, together with the tombstones of that student's `results` and `rank` rows. Forget the pseudonym; no later record carries it.
- **Pictures.** URLs are content hashes. When NeetLive sets `MEDIA_CDN_URL`, the URL is absolute on the CDN host (`https://cdn…/api/media/feed/v1/<sha>.png`); otherwise it stays relative on the API host. Cache them forever either way.
- **Inbound tolerance (your replies to NeetLive's relays).**
  - Unknown fields are dropped.
  - A missing optional list counts as `[]` (`colleges`, `dreams`, `categories`, `states`).
  - A missing required part (for example `rank`) gives the student a calm "try again", never a sign-out.
  - The breaker opens after repeated failures.
  - Tested with 1,000 rank calls in 50.3 s with faults: 0 sign-outs, 0 unhandled 5xx.

**Signing example (JavaScript, Node 18+):**
```js
import crypto from "node:crypto";
// Python quote_plus: keeps A-Z a-z 0-9 _ . - ~, space → "+", everything else %XX (UTF-8). encodeURIComponent also keeps ! ' ( ) *.
const qp = (s) => encodeURIComponent(s).replace(/[!'()*]/g, (c) => "%" + c.charCodeAt(0).toString(16).toUpperCase()).replace(/%20/g, "+");
// Python compares code points; JS "<" compares UTF-16 units, which puts emoji / other non-BMP names before U+E000–U+FFFF.
const byCodePoint = (a, b) => { const A = Array.from(a, (c) => c.codePointAt(0)), B = Array.from(b, (c) => c.codePointAt(0));
  for (let i = 0; i < Math.min(A.length, B.length); i++) if (A[i] !== B[i]) return A[i] < B[i] ? -1 : 1; return A.length - B.length; };
export function feedHeaders(key, path, params = {}, method = "GET", body = "") {
  const ts = String(Math.floor(Date.now() / 1000)), nonce = crypto.randomBytes(12).toString("hex");
  // the query exactly as Python urlencode(sorted(...)) writes it: code-point order, quote_plus escaping
  const q = Object.entries(params).map(([k, v]) => [k, String(v)]).sort(([a], [b]) => byCodePoint(a, b)).map(([k, v]) => qp(k) + "=" + qp(v)).join("&");
  let text = `${ts}\n${nonce}\n${method}\n${path}\n${q}`;
  if (method !== "GET") text += "\n" + crypto.createHash("sha256").update(body).digest("hex");
  return { "X-Feed-Timestamp": ts, "X-Feed-Nonce": nonce, "X-Feed-Signature": crypto.createHmac("sha256", key).update(text).digest("hex") };
}
// const r = await fetch(NEETLIVE + "/api/feed/v1/results?cursor=0&limit=500", { headers: feedHeaders(KEY, "/api/feed/v1/results", { cursor: 0, limit: 500 }) });
// sandbox: { headers: { ...feedHeaders(SANDBOX_KEY, path, params), "X-Feed-Sandbox": "1" } }
```

**Signer edge cases (Phase 101 record):** the earlier JS line (`URLSearchParams` + `a < b`) matched Python only for plain names. Checked with node against Python `urlencode(sorted(...))` on `{"a~b": "x*y", "ｚ": "1", "😀": "2", "plain": "a b", "é": "ü"}`:
- `~`: URLSearchParams writes `%7E`, Python keeps `~`.
- `*`: URLSearchParams keeps `*`, Python writes `%2A`.
- non-BMP (😀 vs ｚ U+FF5A): JS `<` sorts 😀 first (UTF-16 surrogates), Python sorts it last.

The snippet above (`qp` + `byCodePoint`) gives the same bytes as Python for all of them. Today's feed parameters (`cursor`, `limit`, `since`) are plain ASCII, so no existing signature changes.

**Checking a "changed" ping (Python):**
```python
import hashlib, hmac
def ping_ok(key, headers, path, raw_body):
    text = f"{headers['X-Feed-Timestamp']}\n{headers['X-Feed-Nonce']}\nPOST\n{path}\n\n" + hashlib.sha256(raw_body).hexdigest()
    return hmac.compare_digest(hmac.new(key.encode(), text.encode(), hashlib.sha256).hexdigest(), headers['X-Feed-Signature'])
```
