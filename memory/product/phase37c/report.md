# Phase 37c: proof and polish (REQ-898–904, Q-374–376)

No look changes and no new features. Nothing is committed.

## 1. The two missing invitation moments (REQ-898, REQ-899)

| Moment | Where | Change | Proof (preview, fake clock via `__witInvite`) |
|---|---|---|---|
| Compare | Rank → College Compare (`rank-tile-compare` → `cmp-add-college`) | `src/jl/rank/CompareColleges.tsx` `add()`: adding a **2nd** college raises `inviteMoment("compare")`, the same rule as the College page. Removing a college or adding the 1st does not. | 1st college (MANIT Bhopal): sheet 0. 2nd college (MNIT Jaipur): `invite-sheet` 1 |
| First favourite | Chapter star (`chapter-star`, `toggleChapter`) | `src/witcards/data.tsx` `toggleChapter` now matches `toggleCard`: the first favourite of either kind raises `inviteMoment("favourite")`. Never for a signed-in player. | First chapter star on Laws of Motion: `invite-sheet` 1 |

Both still pass through the 37b cap rule and the busy hold, so the daily caps and the never-mid-game rule apply as before.

## 2. Offline guest use and later sync (REQ-900, REQ-901, Q-374)

### Audit: what works offline (network switched off in the browser after first load)

| Area | Offline today | Result |
|---|---|---|
| Rapid Fire Solo Sprint | Works: "Offline · cards from your phone", 30 cards from the on-phone bank. The finished round is kept on the phone (`src/rapid/rounds.ts`, up to 200). | OK |
| Wit Cards (chapter page, card viewer) | Works from the phone's copy. Starring cards and chapters works and is kept on the phone. | OK |
| Stories | Viewer works from the cached ring. Read slides are kept on the phone as pending. | OK, after the sync fix below |
| Rank tools on device data (Rank World inputs, tool grid) | Works | OK |
| Colleges list (server data) | Shows its existing message: "Colleges load nahi hue. Internet check karke Retry dabao." | OK |
| Subject page | Uses the phone's copy; its existing offline line shows when it has none | OK |
| **Battles** (server history) | **Gap:** with no line it showed the "no battles yet" empty state, which is wrong. | **Fixed:** shows the existing offline message "Internet nahi mil raha. Net check karke dobara try karo." (shared `GlassError`, existing "Retry" label). After reconnecting, Retry loads it. |
| Duels, rooms, cups, gangs, friends, All India, Cup Night | Need other players: existing offline/error messages | OK, unchanged |

Icon glyphs can be blank on **web** offline because the icon font is fetched there. Native builds bundle the fonts, so this does not apply to the app.

### Sync on reconnect, exactly once

| Data | How it reaches the guest record | Why a replay never doubles |
|---|---|---|
| Sprints played offline | `sendRounds` sends kept rounds oldest first. **Fix:** if there is no line, it tries again every 30 s while the app is open, so a reconnect sends them without waiting for the next Quiz or Battles visit. | Each round carries its own `request_id`. The server stores one session per (player, request id), with a unique index. `finish()` closes a session only once, atomically (`status: active → completed`), and only that one call grants coins, xp and streak. |
| Story slides read offline | Pending ids are kept on the phone. **Fix:** a failed send now retries every 30 s, so a reconnect sends them. | The server keeps a set (union), so a repeat adds nothing. |
| Wit Card favourites and seen | On the phone for a guest, as designed in 37a. Joined into the account as a set union at sign-up. | Set union |
| Story Streak days | On the phone (37a B9) and carried at sign-up | Per-day map |
| Invitation counters | 37b mirror: the newer copy wins | Newer wins |

Browser proof (network off, then on):
- **Story slides read offline:** 1 failed attempt while offline. Within 30 s of reconnecting, `POST /stories/seen/me {"ids":["kinematics-third","work-energy"]}` was sent once, then the next slides as they were read.

Backend proof (`tests/test_phase37c.py`, 2 passed):
- **`test_a_replayed_offline_batch_never_counts_twice`:** the same offline batch is sent once, then again, then 4 times at the same moment. Coins, xp, streak and the completed-sessions count are unchanged after the first send. A different sprint does count.
- **`test_sign_up_after_offline_use_carries_everything_once`:** two offline sprints, then sign-up with the guest id. The account has both sprints and at least the guest's coins and xp. Then the phone's queue flushes again with the account token and the merge is retried. Nothing changes.

## 3. No tracking (REQ-902, Q-375)

A full guest session in the browser, covering choose exam, Home, chapter, Wit Cards, Stories, Quiz, Solo Sprint, Battles, Rank and its tools, Compare, Colleges, Mission and Me, called these hosts:

| Host | What |
|---|---|
| `rapid-rank--8vhe42xh.expo.preview.emergentagent.com` | The app bundle and assets (preview) |
| `rapid-rank--8vhe42xh.preview.emergentagent.com` | The app's own backend `/api` (preview) |
| `static.cloudflareinsights.com` | **Not from the app.** The preview's Cloudflare edge injects `<script src="https://static.cloudflareinsights.com/beacon.min.js…">` into the HTML it serves to browsers. It is not in the source (`grep` of `src/`, `app/`, `public/` finds nothing), not in the bundle, and native builds never load that HTML. |

There were no other hosts. Object storage and fonts are served through the same own hosts in this session. The only other absolute URL in the source is `api.whatsapp.com`, which opens only when the player taps a WhatsApp share.

Analytics in the code: `src/jl/jlTracker.ts` `track()` and `src/jl/searchTrack.ts` `useSearchTrack()` are empty no-op stubs left from the port, since Phase 23/24. They send nothing and store nothing. No analytics, ads or tracking SDK is in `package.json`, and no Mixpanel, Amplitude, Segment, Sentry, Firebase Analytics, PostHog, Clarity or Facebook code is present.

## 4. Guest-first proof (REQ-904)

Every test starts from a brand-new guest id with no account. All files are in `backend/tests/`.

| REQ | Feature | Test | Status |
|---|---|---|---|
| 862 | Solo Sprint (start → finish) | `test_phase37c_proof.py::test_req862_solo_revision_weak_rival` | Pass |
| 862 | Revision, weak topics | same | Pass |
| 862 | Offline-played sprint | same, and `test_phase37c.py` (both) | Pass |
| 862 | Practice rival sprint | `test_phase37c_proof.py::test_req862_solo_revision_weak_rival` (mode rival) | Pass |
| 863 | Quick Match duel | `test_phase37c_proof.py::test_req863_quick_match_duel` | Pass |
| 863 | Code duel (create code, join), match room | `test_phase37a.py::test_guest_code_duel_room_and_friends_cup` | Pass |
| 864 | Friends: code, add, list, feed, remove, block | `test_phase37a.py::test_guest_friends_feed_badla_inbox_and_handle` | Pass |
| 864 | Badla, notices inbox, guest handle "Guest · XXXX" | same | Pass |
| 864 | Guest display name uses the same filter | `test_phase37a.py::test_guest_display_name_uses_the_same_filter` | Pass |
| 865 | Gangs: create, join, leave, gang war board | `test_phase37a.py::test_guest_gangs_create_join_leave` | Pass |
| 866 | Friends Cup (private) | `test_phase37a.py::test_guest_code_duel_room_and_friends_cup` | Pass |
| 866 | Open Cups, Cup Night, All India (daily and board) | `test_phase37c_proof.py::test_req866_cups_cup_night_all_india` | Pass |
| 867 | Store, vault, profile, own Friend Code, trophies, cup cabinet | `test_phase37c_proof.py::test_req867_store_profile_trophies` | Pass |
| 868 | Rank tools, PDF download, Dream, saved Rank details | `test_phase37c_proof.py::test_req868_rank_tools_pdf_dream_details` | Pass |
| 868 | Rank share | Device-only share sheet (no server), Phase 30/37a e2e | Pass |
| 869 | Colleges Dream (set and read), college page | `test_phase37c_proof.py::test_req869_colleges_dream_and_compare` | Pass |
| 869 | Colleges Compare / Rank College Compare | Preview e2e above (2 colleges compared, moment raised) | Pass |
| 870 | Stories seen state | `test_phase37c_proof.py::test_req870_stories_seen_streak_battles`, `test_phase34a_stories.py::test_seen_is_kept_per_ring_and_guest_merges_once` | Pass |
| 870 | Both streaks (Story Streak on the phone, Rapid Fire day streak on the profile) | `test_phase37c_proof.py::test_req870…`, `test_phase34h_streak.py::test_api_guest_merge_takes_the_guest_run` | Pass |
| 870 | Battles history | `test_phase37c_proof.py::test_req870…` (history lists the guest's sprint) | Pass |
| 870 | Wit Cards favourites | Phone-side (37a B10). Preview e2e: chapter and card stars offline and online. | Pass |
| — | Isolation (one guest cannot read another) | `test_phase37a.py::test_one_guest_cannot_read_another` | Pass |
| — | Merge of every record type, exactly once | `test_phase37a.py::test_merge_every_new_record_type_exactly_once`, `test_phase37c.py::test_sign_up_after_offline_use_carries_everything_once` | Pass |
| — | Account-only actions stay gated (restore, change and reset PIN) | `test_phase37a.py::test_account_only_actions_stay_gated` | Pass |

Targeted run: `test_phase37a.py`, `test_phase37b.py`, `test_phase37c.py` and `test_phase37c_proof.py` gave 23 passed.

## 5. Swipe-down on the sheet grabber, on a touch viewport

Tested in a touch browser context (`has_touch`, `is_mobile`), using real CDP touch events on `invite-sheet-grabber` (12 × 18 px drag):

- **Before:** the drag still closed the sheet, but the browser sent `pointercancel` after the first move. It took the gesture as a page scroll, which can steal the drag on real mobile browsers.
- **Fix:** `src/kit/WaterKit.tsx` sets `touchAction: "none"` on the grab strip, on web only. No visual change.
- **After:** at 390 and 340 wide, 3 of 3 swipes closed the sheet, with 0 `pointercancel` events.

Native is unchanged (PanResponder).

## Files changed

- `frontend/src/jl/rank/CompareColleges.tsx`: compare moment on the 2nd college
- `frontend/src/witcards/data.tsx`: first-favourite moment on `toggleChapter`
- `frontend/app/(tabs)/battles.tsx`: offline message instead of the empty state when the history cannot load
- `frontend/src/rapid/rounds.ts`: 30 s retry for kept rounds when there is no line
- `frontend/src/stories/api.ts`: 30 s retry for pending read slides
- `frontend/src/kit/WaterKit.tsx`: `touchAction: "none"` on the grabber strip (web)
- `backend/tests/test_phase37c.py`, `backend/tests/test_phase37c_proof.py`: new tests

The backend app code is unchanged.

## Verification

- Full backend suite (run alone): **384 passed in 681.29s (0:11:21)**. After that, the edited proof file was re-run with `test_phase37c.py`: 9 passed.
- Fake-clock invitation rule tests: 10 passed.
- Lint and TypeScript are clean on the changed files. The only ESLint error in `stories/api.ts` (line 185) exists at HEAD.
- `/api/openapi.json`: 200 locally and 200 on the preview URL.
