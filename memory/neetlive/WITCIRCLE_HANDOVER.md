# Witcircle handover pack (NeetLive → Witcircle team)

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
