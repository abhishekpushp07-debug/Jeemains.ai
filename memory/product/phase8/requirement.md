# Phase 8 · Storage and cache separation (G1 part 4 of 6)

Phase version: phase-8
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 8; fixed A / Y / Z: `../plan/README.md`. Phases 5–7 delivered: CONFIG_MAP (53 names), fail-closed configuration, HOST_LEDGER 0 open, relays 503 ≤ 1.54 s, Rapid Fire hidden, SWITCH_LEDGER (0 On), PAID_AI_AUDIT (10 paths, all owner-press). Storage today: Emergent object storage (no Supabase keys); shared cache: MongoDB fallback (no Upstash keys).

## Overall goal
Every file NeetLive writes (uploads, cut pictures, originals, reports, exports, ZIPs) goes through one store function into NeetLive's own storage, with a name space that can never be JeeLive's. Every cache key carries NeetLive's own prefix from configuration and holds public data only. When the owner later opens his own Supabase bucket and Upstash Redis (Phase 96), the same code works with only configuration added, and refuses any JeeLive bucket name.

Decisions:
- New configuration `CACHE_PREFIX` (value `nl` on NeetLive; JeeLive keeps its current prefix as its default, so the change is MACHINE and portable).
- When `SUPABASE_URL` is set, `SUPABASE_BUCKET` is required: the server refuses to start without it, and refuses a bucket named `jeelive-jeelive-ai` or one derived from a JeeLive host.
- Emergent storage paths get a NeetLive root (`neetlive/…`) if the store supports a prefix; otherwise record why it's already isolated by project.
- The storage badge and storage_health say "NeetLive" where they name the site.
- C4 note: the Mission card now has 3 tiles; making them line up evenly is scheduled for Phase 15 (student shell). Add it to FIX_LIST now; no change in this phase.

## Functional requirements
- REQ-91 [always] `/app/memory/neetlive/STORAGE_MAP.md` shall list every write path (module:function → kind → store function) and every read path of stored files.
- REQ-92 [always] Every write of a stored file shall go through the store module (`tejas_storage.py` / its API); direct writes found shall be routed through it (MACHINE).
- REQ-93 [event] When the owner uploads a test picture or PDF in Super Admin, the system shall store it in NeetLive's own storage, and a read-back shall match its sha256.
- REQ-94 [unwanted] If `SUPABASE_URL` is set without `SUPABASE_BUCKET`, or the bucket name is JeeLive's, then the server shall refuse to start with one line (isolated test).
- REQ-95 [always] Every shared-cache key shall start with the `CACHE_PREFIX` value (default kept for JeeLive; `nl` here).
- REQ-96 [always] The shared cache shall hold only public data. The audit lists every key family with its data class, and none holds a phone, name, PIN, session, attempt or answer.
- REQ-97 [state] While Redis is not configured or times out, the cache shall fall back to MongoDB with no error to the student (timing recorded).
- REQ-98 [always] Media links shall use this site's own host, and the API shall serve them while `MEDIA_CDN_URL` is empty; ETag / 304 / WebP behaviour stays unchanged.
- REQ-99 [event] When a never-Live paper is deleted for good, the system shall remove only that paper's own folder (isolated test).
- REQ-100 [always] Two databases with different `DB_NAME` and the same Redis shall never read each other's cache keys (isolated test).
- REQ-101 [always] The Final check storage step and the storage badge shall read NeetLive's own store and name it.

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17–Q-20 apply unchanged.
```
Q-23 Tag: Safety.OwnStorageOnly
     Scale: stored-file writes outside NeetLive's own store during a full owner + student walk
     Meter: store-call recorder + outbound recorder
     Must: 0
     Plan: 0
```
```
Q-24 Tag: Speed.CacheFallback
     Scale: ms added to a public read when Redis times out
     Meter: isolated test, 20 trials, p95
     Must: 300 (estimate)
     Plan: 100
```
