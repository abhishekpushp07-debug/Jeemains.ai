# Witcircle connect day (plain steps, Phase 99)

The real connection is **parked**. It needs three things from the NeetLive owner: Witcircle's server address, the shared key, and a signed contract. Until then the preview has no keys and every feed door answers `503 {off: true}`. Nothing below happens on the preview.

## Before the day (both teams)
1. Witcircle tries the **sandbox** first. The NeetLive owner sets `WITCIRCLE_SANDBOX_KEY` (production only) and shares it. Witcircle signs as usual and adds `X-Feed-Sandbox: 1`. It pulls the frozen TEST data: the same shapes as real, no real content.
2. Witcircle builds its puller from `WITCIRCLE_HANDOVER.md`:
   - sign every call (Python and JavaScript examples there);
   - keep a cursor per feed;
   - delete records marked `{id, gone: true}`;
   - on 429, wait `Retry-After` seconds and go on from the same cursor;
   - ignore fields it does not know.
3. Witcircle builds its 4 inbound doors (`WITCIRCLE_INBOUND_V1.md`): rank meta, rank predict, dream / mission and rapid fire.

## On the day (NeetLive owner, Super Admin › Witcircle feed)
1. Set `WITCIRCLE_FEED_KEY` (the shared key) and `WITCIRCLE_SERVER_URL` (Witcircle's address) in production. Redeploy.
2. On the card, "Key (abhi)" should say `set · <fingerprint>`. Tell Witcircle the fingerprint so they can check they hold the same key. Never send the key itself in chat.
3. Turn the feed **On**. Witcircle does a first full pull, starting each feed from cursor 0.
4. On the card:
   - "Health" turns to Theek.
   - "Puller lag" shows seconds.
   - Every feed's cursor line shows `x / y · 0 peeche` once Witcircle has caught up.
5. Turn the **Rank** relay On, then **Rapid Fire**. Students see the tools. If Witcircle is down, students get a calm "try again", never a sign-out.
6. Optional: turn **"Changed" pings** On, so Witcircle hears "pull now" at most once a minute.

## Changing the key later (no downtime)
1. Set the new key as `WITCIRCLE_FEED_KEY_NEXT` and redeploy. Both keys now work.
2. Witcircle switches to the new key. On the card, "last used" moves to "Nayi key".
3. Retire the old key on the card. The audit row keeps only its fingerprint. Later, move the new value into `WITCIRCLE_FEED_KEY` and unset `_NEXT`.
4. Student pseudonyms stay the same through the change.

## If something goes wrong
- Witcircle sees 401: the key or the signature is wrong. Compare fingerprints, and check the clock (±5 minutes).
- Witcircle sees 503 off: the feed is Off or has no key.
- Witcircle sees 429: too fast. Wait `Retry-After` seconds.
- Turning the feed Off stops every door at once. Witcircle keeps its copy and its cursors, and resumes when the feed is On again.
