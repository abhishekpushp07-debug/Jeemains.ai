# Phase 98a evidence: Match learning depth (backend only, $0)

Covers REQ-9801..9808, 9814..9819 and 9821, plus Q-9801, Q-9802 and Q-9805. This was built on 22 Dec 2026 and spent no money (no LLM calls).

## Routes (OpenAPI tag `match-v1-learning`; gate = the exam's portal flag or the preview-only DEV_ROUTES)

### GET /api/match/v1/learning/due?chapter_ids=a,b (1-5 chapters)
- Response: `{due_count, due_sets: [{set_id, anchor, box, due_day}], next_due_day, today}`.
- Sets are queued sets whose `due_day <= today` (IST), oldest first (due_day, then set_id).
- Paused sets (`match_paused_sets` status paused) and sets that are no longer published (retired) are left out.
- `next_due_day` is the earliest due day after today for these chapters, or null.
- Errors: 401 unauthorized, 422 chapter_required, 404 not_available (the gate).
- UI copy (REQ-9806/9808): "Revise · N sets due"; when due_count = 0, "Nothing to revise — nice!" and the entry is disabled.
- Speed on the preview: 200 queue rows, 2 chapters, 53 due, 30 calls → p50 78 ms, p95 84 ms (Q-9806 plan ≤ 300 ms). The query uses the `due` index. Script: `phase98/perf_due_98a.py` (its rows are deleted afterwards).

### POST /api/match/v1/sessions with `revise: true` (rules_version "2.0.0" only)
- Body: `{chapter_id | chapter_ids, level, rules_version: "2.0.0", revise: true}`.
- Deck:
  - Due sets come first, oldest due first, up to the level's deck size (cap_for(level): 3 / 4 / 5).
  - They come from this round's content, excluding paused and retired sets.
  - The rest of the deck is filled by the normal rotation.
- Response additions: `revise: true`, `revise_set_ids: [...]` (sorted), and `config.revise: true`.
  - `config.revise` is pinned: the finish compares the whole config, so a log with a changed `revise` gets 422 config_mismatch.
- Every response now carries `revise` (false on a normal round), and `revise_set_ids` ([] on a normal round).
- Rules, replay verification, rewards and caps are unchanged (the finish path is identical).
- Errors:
  - 409 `nothing_due` with message "Nothing to revise — nice!".
  - 422 `revise_needs_v2` without rules_version "2.0.0".

### POST /api/match/v1/learning/report → 201
- Body: `{set_id, fact_id? | tile_id? | anchor?: true, reason: "wrong_fact"|"wrong_match"|"typo_symbol"|"unclear"|"other", note?: ≤200 chars}`.
  - `tile_id` is an alias: a fact id or "anchor".
  - The tile key is `<set_id>:<fact_id|anchor>`.
- 201 response: `{report_id: "mrp_…", status: "received", message: "Thanks — we'll check this tile."}`.
- Errors:
  - 409 `{"code": "already_reported", "message": "You already reported this tile"}`: one report per player per tile.
  - 429 `{"code": "report_limit", "message": "Report limit reached for today"}`: 20 per IST day per player.
  - 404 `unknown_tile` / `not_available`.
  - 422 `tile_required` / bad reason / note over 200 characters.
  - 401 unauthorized.
- Stored in `match_reports`: `{report_id, player_id, test_player, set_id, chapter_id, tile, tile_key, reason, note, day, at, resolved: null}`.
  - `test_player` uses the Match boards rule: RF's rule plus guests whose id or name starts with "tscheck".
- Auto-pause: when 3 distinct non-test players have unresolved reports on the same tile, `match_paused_sets` gets `{set_id, status: "paused", chapter_id, tile_key, reporters, paused_at}`.
  - Test players and repeat reports never count.

## Outcomes (REQ-9801/9802, Q-9801)
- When they are recorded:
  - After a verified solo 2.0.0 finish (ref `solo:<session_id>`).
  - After a verified duel seat finish (`duel:<duel_id>:<player_id>`), cup duel seat (`cup:<duel_id>:<player_id>`), and room / gang war seat finish (`room|gangwar:<room_id>:<player_id>`).
- How they are derived: `learning.outcomes()` replays the log with the same `engine.v2` steps that `replay_round` uses.
  - It tracks merge events net of a successful undo; traps are never undoable.
  - The engine, its rules, its scores and its goldens are unchanged. `golden_rules_v2.json` sha256 is still `cf7a8d3c…00ad`, and `parity.v2_check` shows 86/86 equal.
- Per fact: `{set_id, fact_id, merged, trapped (count), trap_sets [...], unfinished}`.
- Per set: `trapped` > `unfinished` (started, not completed) > `clean` (completed, no trap). Sets never started have no outcome.
- `match_learning_refs` stores one row per ref (`_id` = ref; outcomes included). It is the idempotency key: a repeat or concurrent call writes nothing.
- `match_fact_stats` holds one row per (player_id, set_id, fact_id), incrementing `seen / merged / trapped / unfinished`, plus `chapter_id` and `last_at`.
- Unverified logs never reach the hook (422/409 before it), and a hook failure never changes a finish response.

## Leitner (REQ-9803..9805, Q-9802)
- `match_set_srs` holds one row per (player_id, set_id): `{box 1-5 | null, due_day (IST) | null, status: "queued" | "graduated", chapter_id, anchor, last_result, last_day, history: last 10 [{day, result, ref}]}`.
- Rules:
  - A trapped or unfinished result puts the set in box 1, due the next day. This applies to a new entry, a reset from any box, and a set that had graduated.
  - A clean result on a queued set that is due moves it up one box, due today + 3 / 7 / 16 / 35 days.
  - A clean result on a set in box 5 that is due graduates it.
  - A clean result on a set that isn't due yet keeps its box and due day; only the history is updated.
  - A clean result on a set that never failed writes no row.
- Day clock: `features.daily.clock` (the RF QA clock seam, documented in test_credentials.md).

## Paused sets: every deck builder
- `learning.dealable()` removes paused sets from the content before the level window, in `rounds.start` (solo + revise) and `duels.api.make_round` (duels, rooms, gang wars, cups, Cup Night all deal there).
- A test checks that these are the only two runtime `make_round_config` call sites. The replay still uses the pinned pack, because the deck only lists dealt sets.

## Owner CLI (REQ-9818/9819)
- `python -m features.match.reports list | show <set_id> | resolve <set_id> keep|retire --by "<who: why>"`.
- keep: the set returns to decks (status "kept") and its open reports are closed.
- retire: `match_v1_sets` status becomes retired (retire_reason "reports 98a: …"), then `refresh_chapter` (new chapter row and pack; old packs stay for replays) and a `match_import_log` row (kind "retire").
  - The source Wit Card is never touched.
- Every resolve writes `match_report_audit {set_id, action, by, at, status_before, open_reports}`.

## Tests: tests/test_match_phase98.py (isolated `<DB>_pytest_match98`), 9 passed
1. 30 verified rounds (golden trap / undo / fail / timeout vectors + seeded bot rounds): outcomes equal an independent recomputation (effective session path, trap events, engine summary). The goldens are unchanged and parity is 86/86.
2. A 60-day Leitner sim over 200 sets against an independent model of the rule. It covers entry, promotion, early clears, graduation, resets and never-failed sets.
3. A verified solo finish through the routes, with a trapped and an unfinished set: box 1 due tomorrow, fact counts, unverified → no rows, an idempotent repeat, and the due route after the day moves.
4. A duel seat finish records once.
5. Revise: nothing_due, due first oldest first, top-up, deck cap, revise pinned (a tampered config gets 422), the finish pays normally, and v2 only.
6. Paused / retired exclusion: due, revise, solo (15 levels), make_round (40 decks), a live quick match, and the static call-site check.
7. Reports: the copy, dedupe, a 20/day limit (and the next day), anchor reports, validation; 4 test players + a repeat never pause, and the 3rd real player pauses; paused sets are never dealt.
8. CLI list / show / keep / retire: importer path, audit, non-Match collections untouched.
9. The gate (404 with the portal off) and 401.
- Match suite 125 passed (1 warning). RF: phase15 + 20_t1_public + 21 → 42 passed; phase16 / 18 / 19 / 20 / 23 / 25 / 25_night_guard → 34 passed.
EOF