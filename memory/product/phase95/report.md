# Phase 95 (Match W6): JEE PLAYABLE, UI part 1 report

All checks below ran on the **production web export** (`expo export -p web`, `__DEV__` false), served locally, 390×844.
Raw results are in `check_*.json`. The script is `tools/p95.mjs`, with modes `flags | resting | resume | badge | perf | regress`.
Where a check needs `features.portal`, the catalog response is intercepted with a copy of the real local catalog. The flag is either added to it or removed from it.

## What was built
| Req | Where | Result |
|---|---|---|
| Portal flag | `src/match/state/portal.ts` (`usePortal`) | Reads `features.portal.{JEE,NEET}`. A missing flag counts as false. In dev only, `__DEV__ && EXPO_PUBLIC_DEV_ROUTES==="1"` can force it on with the storage key `match.portal.dev`; this branch is dropped from the production build. The last snapshot is cached on disk and shown first, so Home does not wait for the network. If the cached flag was on and the API is down or empty, the portals show the resting state. |
| JEE portals | `src/match/ui/portal/PortalRings.tsx` and a small branch in `src/home/StoriesRow.tsx` | Only for JEE with the flag on. Each subject gets one portal ring in place of its class rings. Each ring uses the `StoryRing` glass, the subject colour and icon, and a badge showing the lowest remembered level or "New". Tapping opens `/match?subject=…`. A subject with 0 sets shows "Coming soon" and does nothing when tapped. With the flag off, or on NEET, the old code path runs unchanged. |
| Deep links | `app/match/index.tsx`, `MatchSetup.tsx`, `gate.tsx` | `witcards://match?subject=&chapter=` and web `/match?…` preselect the subject and chapter. If the gate is off, the link goes to `/` (Home). If the subject is missing, it is worked out from the chapter id. |
| Resume | `src/match/state/resume.ts`, `useMatchGame.ts`, `ui/portal/ResumePrompt.tsx` | Saved after every entry: config, moves, ms, timeouts, sid, chapters and the start time. The prompt (Resume round / Abandon) appears on Home (portal on) and on Match setup. Resume rebuilds the round with `replayRound`, and the finish goes to the normal server finish. A saved round older than 24 h can only be abandoned. |
| Prefetch | `portal.ts schedulePrefetch` | Runs after Home is idle (`requestIdleCallback`, or a 1.5 s timer as fallback). It loads at most 3 last-played chapters plus the chapters chosen in setup, using the ETag pack cache. It also warms the syllabus, so practice works offline. It is skipped on Save-Data or 2g connections and when `deviceMemory` is under 2. |
| Resting | Portals and the setup banner | "Match is resting — try again soon". Home does not crash. |
| Attribution | `Results.tsx` | "Built from your Wit Cards and Rapid Fire questions." |
| Prod stripping | `app/match-lab.tsx`, `useMatchGame.ts`, `PlayScreen.tsx`, `portal.ts` | Static `__DEV__` guards. |
| Part 2 seams | `src/match/state/seams.ts` | `recordCalibration` is a no-op for now and is called at finish. There is also an `openCardInStories` stub and a session-history slot comment in setup. |

## Evidence (production build)
- **Flag on, JEE:** 3 portals (physics on, chemistry on, maths soon). No JEE story rings and the Dream ring is still there. Tapping Physics opens `/match?subject=physics`. Tapping Maths stays on `/home`. The deep link `/match?subject=chemistry&chapter=jee-chem-11-redox-reactions` opens setup with "1 of 21 chapters" selected.
- **Flag off, JEE:** 0 portals and the original 6 JEE rings plus Dream. `/match` redirects to Home.
- **NEET with the flag on (NEET false):** the 8 NEET rings are unchanged and there are no portals.
- **Badges:** with levels {LoM 7, WEP 4, Redox 12} saved, the badges read Physics "L 4", Chemistry "L 12", Maths "New".
- **Prefetch:** packs fetched for LoM, WEP and Redox after Home went idle. With the API then blocked, Physics → Laws of Motion played as offline practice from the cached pack.
- **Resting:**
  - API down after a cached "on": all portals show *resting* and Home does not crash. Tapping opens setup with the banner "Match is resting — try again soon…".
  - Empty catalog: the portals rest, tapping keeps you on Home and shows the note.
- **Resume:**
  - Before the reload: 6 moves, 26 s, 5/5 lives.
  - The prompt read "Laws of Motion · L 1 · 6 moves · 26s left".
  - After Resume: 6 moves, the same board tiles and 5/5 lives. The clock read 25 s because it carried on ticking.
  - The round was finished and verified by the server, and the saved round was cleared afterwards.
  - Making the saved round older than 24 h turned the prompt into "expired" with only Abandon available.
- **Production stripping (grep on the prod export):**
  - No `__matchAuto`, `match-dev-*`, `forceTrap=1` or `match.portal.dev` strings.
  - The `match-lab` chunk is 273 B and contains only a `<Redirect>`; it was 15 315 B.
  - The `auto` and `devTimeout` hooks compile to `()=>{}`. The only LCG constant left belongs to the engine.
  - The route name `/match-lab` still appears in the router manifest, because the file route still exists. In production it only redirects.

## Performance and size
- **Home TTI at 390×844, production web.** Measured from navigation start until the ring row (rings or portals) is on screen, median of 7 runs.
  - Repeat open: off 841 ms, on 840 ms, **Δ −1 ms**.
  - Cold first open: off 1386 ms, on 1359 ms, **Δ −27 ms**.
  - Both are within the +100 ms limit.
  - On the very first launch ever (nothing cached), the class rings show first and switch to portals once the catalog arrives.
- **Bundle:** total JS is 4 499 334 B against 4 498 966 B for the phase 94c export, so **+368 B**, within the +40 KB limit.
  - That baseline already includes v5.2 and v5.3.
  - The `home` chunk grew by 210 B.
  - Code moved from `__common` (−30.7 KB) into the `play` chunk (+45 KB), and the match-lab chunk shrank by 15 KB.
- `tsc --noEmit`: 0 errors. ESLint on the changed files: 0 errors.

## Regression checks (production; flag off JEE, flag on JEE, flag on NEET)
In every mode, Home has 3 rank cards, the Explore section and the Dream ring, and there were 0 page errors. Each of the following was checked and is ok: Rank (and the rank-card tap goes to `/rank`), Important deck `/cards/important`, Rapid Fire `/quiz` and the daily round, Chapter Stories `/chapter-stories/jee-phy-11-laws-of-motion`, the subject page and Colleges. Story-ring taps opened `/stories/jee-physics-11` with the flag off on JEE and `/stories/neet-physics-11` on NEET. With the flag on, JEE has no class rings, by design.

## Notes and known limits
- The backend now sends `features.portal` as {JEE:false, NEET:false}, and Maths has 49 sets, so a live Maths portal appears by itself. The "Coming soon" check and screenshot forced Maths to 0 sets in the intercepted catalog.
- Native iOS and Android were not run on a device. All evidence is from web.
- On Home, the resting state shows as a "Resting" tag on each ring. The full sentence appears on tap, in the setup banner and in the a11y label.

## Screenshots (`shots/`, WebP q80)
`home_JEE_portals_on`, `home_JEE_flag_off`, `home_NEET_unchanged`, `maths_coming_soon`, `resume_prompt`, `home_JEE_resting`.

---

# Phase 95 part 2: history, calibration events, "Open card"

These checks ran against the **real backend** on the preview. The dev web build (Metro `:3000`, `__DEV__` + `EXPO_PUBLIC_DEV_ROUTES=1`) was used for the flag-on journeys. The portal was turned on only through the dev-only local override `match.portal.dev`. **The server flag stayed OFF** (`features.portal = {JEE:false, NEET:false}` was checked in the catalog answer) and was not changed. Rounds were finished with the dev seam `__matchAuto`, which sends random swipes through the normal entry path.

The scripts are `tools/p95b.mjs` (modes `rounds | resume | offline | regress`) and `tools/p95_prod_real.mjs`. The raw output is in `check_p2_*.json`.

## What was built
| Req | Where | Behaviour |
|---|---|---|
| REQ-9506 | `src/match/state/history.ts`, `src/match/ui/setup/History.tsx` (slot in `MatchSetup.tsx`) | `GET /history?limit=5` is called once per setup open, using the player's identity (Bearer or X-Guest-Id). The cached answer (memory + phone, per player) shows at once and also offline. **Recent rounds** shows up to 5 rows: chapter title(s), `L n · relative date`, 3 stars and the score. **Your best** has one row per selected chapter: a single-chapter best first, else the best mix that includes the chapter, else "no best yet". The card is v5 glass and collapsible, and the choice is remembered. New players see an empty state. |
| REQ-9511 | `src/match/state/events.ts`, called from `useMatchGame.end()` | One `round_end` per finished round, server or offline practice; a quit sends nothing. The body is built to the strict contract and every field is clamped to its range. `session_id` is sent only when it is a real `mr_<32 hex>`. Offline practice sends `offline: true` with no `session_id`. The call is fire-and-forget and never awaited by the UI. Network failures and 5xx go into a stored queue (`match.events.v1`, newest 50). The queue is flushed on the web `online` event, when the app returns to the foreground, after the next event, and when setup opens. A 429 is dropped silently, and so is any other 4xx. |
| REQ-9507 | `src/match/state/cards.ts`, `Overlays.tsx` (`LearnedList`, `CardChooser`, Peek `onCard`), `Results.tsx`, `PlayScreen.tsx` | When results show, one batched `GET /cards?ids=` is made for all learned sets' `source_card_ids` (20 per call; one call in practice). Each learned row gets **Open card ↗**, and so does the learned peek on the results screen. 1 resolved card: `router.push(route)`. 2–3 cards: a small "Which card?" chooser. More than 3: the first card. Missing cards are dropped, and the action is hidden if none resolve. Retired ids resolve to the live card on the server side. The viewer's close calls `router.back()`, which returns to the results screen, still mounted. |
| REQ-9508 hardening | `useMatchGame.ts`, `PlayScreen.tsx` | The idle tail is now saved every 2 s, so a resumed round no longer gains the seconds since the last swipe. Before this, the time showed 29 s before the reload and 30 s after resume; it is now 29 s and 29 s. Reloading or reopening `/match/play` with a saved round no longer starts a new round over it. It sends you to setup, where Resume / Abandon is offered. |

The part 1 seam file `seams.ts` was removed; its two stubs are now real implementations.

## Journeys (real backend)
| Journey | Result | Evidence |
|---|---|---|
| JRN-9501 | **Pass.** With the override on there are 3 portals and 0 JEE class rings, and the Dream ring stays. Badges read "New" for a new guest. **Maths is now live** (49 sets on the server), so the live catalog has no "Coming soon" ring. That state was shown in part 1 with Maths forced to 0 sets. | check_p2_rounds.json |
| JRN-9502 | **Pass.** Tapping the Physics portal opens `/match?subject=physics` with Physics on. Picking Laws of Motion shows "1 of 29 chapters". Play → cleared → "Verified by the server: equal to your game", with the attribution line shown. | check_p2_rounds.json |
| JRN-9503 | **Pass** on the production export, against the real backend with the flag off. JEE has 6 class rings and 0 portals; NEET has 8 rings and 0 portals. The Dream ring stays. `/match`, `/match/play` and `/match-lab` all redirect to `/home`. The override key planted in storage does nothing in production. | check_p2_prod_real.json |
| JRN-9504 | **Pass** with the flag on, for JEE and NEET. Chapter page → story rail ring → Chapter Stories viewer → close returns to `/chapter/…`. The flag-off case is covered by part 1's regression run. | check_p2_regress.json |
| JRN-9505 | **Pass.** Flag on (dev): `/match?subject=chemistry&chapter=jee-chem-11-redox-reactions` opens setup with "1 of 21 chapters", Chemistry selected. Flag off (production, real backend): the link goes to `/home`. | check_p2_deeplink_dev.json, check_p2_prod_real.json |
| JRN-9506 | **Pass.** A new guest sees "No rounds yet…". After 3 verified rounds (Laws of Motion, Work Energy & Power, Units & Measurement), Recent rounds lists them newest first with level, stars, score and "just now" / "1 min ago". Your best has rows for the 2 selected chapters, and the card collapses and expands. | check_p2_rounds.json, shots/setup_with_history.webp |
| JRN-9507 | **Pass.** 3 learned sets gave 3 Open card actions after **1** `/cards` call. Tapping one opened `/chapter-stories/jee-phy-11-laws-of-motion?card=…`, and the viewer showed that card's title (checked against the `/cards` answer). Close went back to `/match/play` with the results visible and the viewer gone. The peek on the results screen also has Open card. | check_p2_rounds.json, shots/results_open_card.webp, shots/chapter_stories_from_match.webp |
| JRN-9507 chooser and missing | **Pass**, using an intercepted session answer whose source ids were made multi-card or missing (the real decks happen to have 1 card per set here). Ids `[live, wc-phy11-lom-06, missing]` gave a chooser with 2 titles; picking the second opened `?card=wc-phy11-lom-06` and Back returned to the results. Ids `[missing]` gave 0 Open card actions for 3 learned sets. | shots/results_card_chooser.webp |
| JRN-9508 | **Pass.** 6 entries in: HUD 29 s, 3 moves, 5/5 lives. After a reload, setup's prompt read "Laws of Motion · L 2 · 6 moves · 29s left". Resume showed 29 s, 3 moves, 5/5 lives. Finishing gave "Verified by the server: equal to your game", and the saved round was cleared. The Abandon path hides the prompt and clears storage. "6 moves" counts every entry in the log, including swipes that moved nothing; the HUD counts only real moves. | check_p2_resume.json |
| JRN-9509 | **Pass.** Home went idle and prefetched, then the API was blocked (`**/api/**` aborted). Physics portal → Laws of Motion → "Practice · not scored" round from the cached pack, finished. The `round_end` was **queued** (`offline:true`, no session_id). After unblocking and an `online` event it was sent (202) and the queue was empty. | check_p2_offline.json |
| JRN-9510 | **Pass.** With the API blocked and the flag cached on, all 3 portals show resting and Home doesn't crash. | check_p2_offline.json, shots/home_JEE_resting_dev.webp |
| JRN-9511 | **Pass** on a grep of the new production export. No `__matchAuto`, `__matchTimeout`, `__matchHues`, `match-dev-force-trap`, `forceTrap=1`, `match.portal.dev` or `MatchLab` strings. The match-lab chunk is still 273 B (a redirect only). Match is reachable only through the flag, as JRN-9503 shows. | below |
| JRN-9512 | **Pass** with the flag on, for JEE and NEET. Home has 3 rank cards and the Dream ring. The NEET Stories ring opens `/stories/neet-physics-11`. Rank, the Important deck, Rapid Fire (`/quiz`) and Colleges are ok, the chapter star is present, and there were 0 page errors. Part 1 covered the flag-off case. | check_p2_regress.json |

Events seen in the network log: every finished server round got a `202` with `offline:false` and a `session_id` (3 in `rounds`, 1 in `resume`). The offline practice round got a `202` with `offline:true` after the queue flushed. The backend log shows one `/cards` call per results screen.

## Size, speed, checks
- **Bundle:** production web JS is **4 510 348 B**.
  - Against part 1 (4 499 334 B) that is **+11 014 B (+10.8 KB)**.
  - Against the phase 94c export (4 498 966 B), all of Phase 95 is **+11 382 B**, within the 40 KB limit.
  - The `home` chunk is unchanged at 31 436 B. `__common` grew by 21 KB, because Match setup and play now share these modules; the `play` chunk is 79 680 B, down from 94 899 B.
- **Home TTI, re-measured (production, 390×844, median of 7, repeat open):** off 873 ms, on 852 ms, **Δ −21 ms**, so within the +100 ms limit.
- `tsc --noEmit`: 0 errors. ESLint on `src/match`, `app/match`, `app/match-lab.tsx` and `src/home/StoriesRow.tsx`: 0 errors.

## Known limits
- History shows only finished, server-verified 2.0.0 rounds, as the contract defines. Offline practice rounds never appear there.
- During play, the learned peek does not offer Open card, because leaving would run the round's clock. It appears on the results screen and in the results peek.
- Native iOS and Android were not run on a device. All of this is web evidence.

New shots (WebP q80): `setup_with_history`, `results_open_card`, `chapter_stories_from_match`, `results_card_chooser`, `home_JEE_resting_dev`.

---

# Phase 95 fix: a resumed round's finish was rejected (422 bad_moves)

## Root cause (reproduced, then confirmed against the server)
I reproduced the bug before changing anything (`tools/p95c.mjs`, results in `check_p2_resume_before.json`). A resumed round at L11 came back as **"Not verified (bad_moves)"**. The server's answer was:

`{"code":"bad_moves","message":"moves must be a string of at most 600 entries (U D L R Z H)"}`

The submitted log had **681 entries**. Replaying it with the server's own engine (`features/match/engine/v2.py`) works and the round clears at entry 680. So the log was consistent; it was just over the size limit. `backend/features/match/rounds.py` caps a round log at `MAX_ENTRIES = 600` before it replays anything.

The client logged **every swipe, including no-ops**: swipes that moved nothing. The engine does accept no-ops as entries, and `replayRound` and the server replay them happily. But they count towards the 600 cap. With `__matchAuto` sending a swipe every 85 ms, a round that runs past about 50 s goes over the cap.

**Resumed rounds were the ones that hit it.** After a resume they are finished by more auto-play and run longer. Rounds that were never resumed cleared quickly, which is why they verified 4/4.

**Why the HUD and prompt disagreed:** the HUD counts real moves, while the old prompt counted log entries (no-ops included). That explains the "HUD 3–5 moves, prompt 6 moves" evidence. It was a second counter, not unapplied entries.

The suspected causes were checked and **ruled out**:
- **Queued swipes:** they were never logged before being stepped.
- **Entries written during reload or unload:** each write is a single key, written synchronously.
- **Ticks vs replay:** replay matched every live round once the invariant below was running.

## Fix (`useMatchGame.ts`, `state/resume.ts`, `ui/portal/ResumePrompt.tsx`, `ui/game/PlayScreen.tsx`)
1. **Single source of truth.**
   - An entry is committed only after `step()` returns, and only if it changed something. A U/D/L/R swipe whose result leaves the session untouched and has only `noop` events is discarded. The live round is not updated and nothing is logged. Its time stays on the run clock, so the next committed entry's delta includes it. Undo and hint entries are always committed.
   - On the **server's own engine**, `tools/noop_equiv.py` checked this over 300 random rounds. Removing the no-ops and carrying their time forward gave the identical final round (board, score, lives, moves, clock, outcome) in **300/300**, and every reduced log passed `replay_round`. About 44% of entries were no-ops (19 568 of 44 161).
   - A queued swipe is never logged. Nothing is stepped or logged once `round.over` is set.
   - The log also never passes **600 entries**: at the cap the round closes (finish with its tail) and still verifies. `tools/p95_cap.mjs`, at L100 with auto-play, gave exactly 600 entries and "Verified by the server" (`check_p2_cap600.json`).
   - The resume record is **one atomic record**, `{sid, config, moves, ms, timeouts, elapsed}` (`match.resume.log.v2`). It is rewritten after every committed entry. `logOf()` builds it, and finish uses the same `logOf()`. The saved log is therefore exactly what finish submits, with `tail_ms = elapsed − sum(ms)`.
2. **Resume goes through `replayRound(savedLog)`.** `loadResume` rebuilds the round with the engine's replay, which runs the same checks the server does. That rebuilt round becomes the live round.
   - The prompt shows that round's own moves, lives and time left, so it always equals the HUD after resume: 20/20 in the runs below.
   - A log that doesn't replay can only be abandoned ("This round can't be resumed").
3. **Idle time.** Every 2 s, and on a time-out, the record's `elapsed` is updated. No entry is added and `ms[]` is untouched. On resume, the idle part becomes the replay's `tail_ms`, and the next entry's delta runs from the last entry. That is exactly what the server's timer checks expect: every delta ≥ 80 ms, `sum(ms) + tail` within the wall clock, and time-out indices equal to the recomputed crossings.
4. **Dev-only invariant** (`devReplayCheck`, `__DEV__` only). After every committed entry, and after every idle save, it runs `replayRound(currentLog)` and compares it with the live round: board, score, lives, moves, clock, limit and time-outs. It checks every entry up to 200, then every 10th. A mismatch or a replay error logs `MATCH INVARIANT …` with the full log attached. Both strings, and the `__matchInvariant` counter, are absent from the production export.
5. **Found while reproducing: a reload while the finish was in flight lost the round.** A reload just after the last splash came while the server was still checking the finish, and the round was simply gone.
   - The closed log is now kept, marked `final`, until the server answers. That is still no new entry, only the tail.
   - On the next open, the prompt says "Your last round wasn't checked yet" with **Send result**. The same finish runs, then the level and `round_end` are applied.
   - A late answer never wipes a newer round's record (`clearResumeIf(sid)`). Starting a new round first sends any pending finished one.
   - 2/2 such rounds were sent and verified (`check_p2_resume_ended.json`, shots `resume_send_result*.webp`).

## Verification: 20 runs against the real backend, dev build (`check_p2_resume20.json`)
- **Method:** `__matchAuto` at 85 ms through the normal entry path, then a reload, then Resume from setup, then auto-play to the end, then the server's finish.
  - **anim (8 runs):** reload at a random moment inside a swipe stream.
  - **absorb (4 runs):** reload 0–100 ms after the score moved, while a merge is animating.
  - **splash (4 runs):** reload 0–120 ms after a set completed, while the splash is animating.
  - **timeout (4 runs):** reload 0–300 ms after a time-out fired (lives 4 of 5, "15s left").
- **Result: 20/20 resumed finishes were "Verified by the server: equal to your game"**, with 0 retries.
  - The finish logs held 10–338 entries.
  - The rebuilt prompt's move count equalled the HUD after resume in 20/20.
  - The dev invariant ran **3 213 checks with 0 mismatches**.
- **Earlier batches of 20 on intermediate builds**, before the final changes:
  - Each had 19 resumed rounds verified.
  - The one miss each time was a round that had ended before the reload, so there was nothing to resume. One of those exposed item 5 above.
- **Production export, real backend, flag off:**
  - JEE and NEET Home are unchanged, Match routes go to Home, and there are 0 page errors.
  - The dev-only strings (`MATCH INVARIANT`, `__matchInvariant`, `__matchAuto`, force-trap, the portal override, `MatchLab`) appear 0 times.
- **Bundle:** 4 514 442 B in total, **+4 094 B** against part 2. The `home` chunk is unchanged, and the engine still loads into the prompt only when a round is saved.
- `tsc --noEmit`: 0 errors. ESLint on the Match files: 0 errors.

## Behaviour changes to know
- A swipe that moves nothing is no longer an entry. Scores, boards and outcomes are identical (300/300 on the server engine); logs are about 44% shorter.
- A round that reaches 600 entries closes there and is still verified. That is about 90 s of non-stop swiping at L100.
- Records saved by older builds (`match.resume.log.v1`) are ignored and cleared. Their round can only be abandoned.

New shots (WebP q80): `resume_prompt_rebuilt` (moves, lives and time from the rebuilt round), `resume_send_result`, `resume_send_result_done`.
