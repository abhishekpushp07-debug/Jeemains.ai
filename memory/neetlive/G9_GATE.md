# G9 gate: Witcircle supply (NeetLive → Witcircle)

## Phase 83: G9 I, the outbound feed v1 (pockets A–D)
- **A, inventory:** `WITCIRCLE_FEED_INVENTORY.md` maps every JeeLive app door, `docs/app_reply_*` shape and relay to the NEET feed that copies its fields.
- **B, the feed:**
  - `tejas/feed_core.py`: HMAC-SHA256 with the new `WITCIRCLE_FEED_KEY`, ±5 min, nonce once; switch; log; change ledger.
  - `feed_build.py`: 14 builders, release rules.
  - `feed_api.py`: `/api/feed/v1`, `/api/feed/v1/{feed}`, `/api/media/feed/v1/{sha}.png`, and the owner card `/api/admin/witcircle-feed`.
  - The contract is `WITCIRCLE_FEED_V1.md`.
- **C, pictures:** content-hash URLs, `public, max-age=31536000, immutable`, stored once under the neetlive storage root; originals private. This closes G9-HC-PICS for the feed.
- **D, proof:** `tests/witcircle_feed_iso83.py` with the stand-in Witcircle server (`tests/witcircle_standin.py`, its own HMAC from the contract) passes **42/42**:
  - no key / switch Off → every door 503 `{off:true}`;
  - On is refused without the key (409);
  - 390 forged / replayed / session requests (26 per door) → all 401, 0 with data;
  - the full pull is Live only (never Draft / Library / TEST / fixture / restricted / an unopened series day);
  - 180 = 45×4, MCQ A–D, +4 / −1, 720;
  - no answer / solution / correct before release, keys after the series day's release;
  - pseudonyms only;
  - the delta has only the changed records plus tombstones, and a changed picture gets a new hash while the old URL keeps its bytes;
  - a key correction → `results` regraded (latest default, original kept) and the released paper's `keys` at version 2;
  - 3 compare runs with 0 mismatches;
  - ETag 304;
  - a fault → calm 503, logged, website students 200;
  - the log holds no key, signature or nonce;
  - p95 per 500-record page 4–10 ms; student saves while pulling nonstop are within +5% (240 samples each, the server's own work per pull).
- **Super Admin › Witcircle feed** (NeetLive only): the switch (Off, cannot turn On without the key), "Key: set / not set", last pull, errors (24 h), refusals today, log. Students 403.
- **Independent test, iteration 411:**
  - preview 39/39 (every door 503 `{off:true}`; owner card; openapi 200 for the owner) and iso 40/40.
  - Its minor findings were all fixed:
    - refusals are counted, not logged rows;
    - an open series day's results / rank rows wait for release;
    - test accounts, staff logins and TEST-imported High Chance never go;
    - any feed name is 503 while Off;
    - the switch cannot turn On without the key;
    - the stand-in has its own HMAC;
    - the page cache is keyed after a store's writes;
    - pictures' permanence is documented.
  - 65 probe rows were removed from the preview feed log (audited).
- **Guards:** 101 lines, green except the inherited test_iter105 (11 failed / 42) and test_iter135 (4 failed / 18). JeeLive's 20 Matched / Yaad suites are unchanged (JEE_SAME). Hinglish diff 0.
- **Routes:** 505 paths / 550 ops (was 501 / 545). **Speed** ×5 interleaved: health −8.3%, catalogue −27.2%, start −1.0%, save −1.5%, submit −3.7%, result −2.0%.
- **Preview:** no key, switch Off. TEST-only exercise: `scripts/neetlive/witcircle_standin_check.sh` (in `test_credentials.md` › Phase 83 G9 fixtures).
- **Owner-pending** (in PENDING_OWNER): Witcircle's server address, the shared key, the Rank / Rapid Fire contract (Phases 84 / 86), and whether Witcircle may grade ordinary papers.

**Phase 83 CLOSED.** Root's independent iteration_13 passed 8/8, plus the stand-in 42/42, root's own signer 16/16 and the full e1 58/58, with 0 bugs.

## Phase 84: G9 II, inbound Rank / Dream / Mission / Rapid Fire (Witcircle → NeetLive)
- **Relays** (`tejas/witcircle_relay.py`):
  - Signed with the feed v1 HMAC and `WITCIRCLE_FEED_KEY` to `WITCIRCLE_SERVER_URL`. A path prefix is signed in full, and POST bodies are hashed.
  - The student is only `p_…`. 3 s timeout; breaker 5 / 60 s → 30 s.
  - Replies: field allowlist per door, then sanitised (phones, other students' names, non-NEET rows), then shape-checked.
  - The calm 503 says "Abhi jud nahi paaya. Thodi der baad try karein." It is never a 401 and never a sign-out.
  - The public predictor is limited to 30 a minute per address.
  - On NeetLive `app_connect` and `rapid_fire_link` have no JeeLive address (`profile.witcircle`).
- **Switches:** Rank (with Dream and Mission) and Rapid Fire, Off by default. On without address + key gives 409; every press is audited; students get 403. Off hides them from the bottom tabs, header nav and Home; `/rank` ("NEET rank & college predictor") and `/rapid-fire` are calm shells. JeeLive keeps its own Rank.
- **Owner card:** Super Admin › Witcircle feed adds the switches, "Server: set / not set", relay errors (24 h) and the breaker.
- **Proof:** `tests/witcircle_inbound_iso84.py` passes **31/31** against the stand-in Witcircle (`tests/witcircle_inbound_standin.py`, its own HMAC, proven not lenient). It covers:
  - off states, 409s and 403;
  - connected meta / predict / Dream 0–720 / Mission;
  - requests carry the pseudonym only;
  - leaky replies are cleaned;
  - the rate limit;
  - the fault matrix (hang / 5xx / garbage / bad signature) × 20, all calm, a hang ≤ 3.5 s, 0 sign-outs;
  - the breaker opens and recovers;
  - the relay log holds no secrets;
  - Rapid Fire On / Off;
  - Q-11: student saves while relays fail nonstop, p95 +0% (240 samples).
- **Screens:** `scripts/neetlive/p84_witcircle_walk.py` covers the real Off state plus a browser-only stand-in (not connected, connected, Rapid Fire On) at 340 / 390 / 1440 × light / dark: **36 screens, BAD 0**.
- **Docs:** `WITCIRCLE_INBOUND_V1.md` (proposal), `WITCIRCLE_HANDOVER.md` (goal 6: feed how-to with Python and shell signing, inbound, NEET facts, Hinglish word rules, what the website grades, the checklist), `APP_CONTRACT_NOTES.md`, `DECISIONS.md`.
- **Independent test, iteration 412:**
  - preview 12/12 plus the isolated suites;
  - every finding was fixed:
    - page titles left to the SEO head;
    - the reply field allowlist;
    - the JeeLive Rapid Fire and share addresses blanked on NeetLive;
    - path-prefix signing;
    - the predictor rate limit;
    - the admin sub-heading and hint;
    - the stand-in negative signature test.
- **Guards:** 102 lines, green except the inherited test_iter105 (11 failed / 42) and test_iter135 (4 failed / 18). JeeLive's 20 suites are unchanged (JEE_SAME). Hinglish diff 0. e1 is 57/58; the one failure is `g8_fixture`, because the run consumed open Issues, and the G8 preview is re-seeded to 6 open.
- **Routes:** 512 / 557. **Speed** ×5: health +0.0%, catalogue −25.4%, start +1.3%, save −2.0%, submit +0.0%, result −1.1%.
- **Check for root:** `scripts/neetlive/witcircle_check.sh` (outbound 42/42 + inbound 31/31) and the p84 walk (`test_credentials.md` › Phase 84 G9 fixtures).

**Phase 84 CLOSED.** Root's independent iteration_14: 10/10 functional, 0 bugs. The 2 flaky checks were preview Cloudflare 429s and pass when run alone; 1 stale localhost check is now covered by `g9-owner-relay-switches-off`.

**G9 CLOSED except Phase 86**, which is parked as owner-pending: Witcircle's server address, the shared key, and the Rank / Rapid Fire contract.
