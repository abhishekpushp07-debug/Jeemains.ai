# Phase 120b evidence (28 Dec 2026)

## 1 · Battles: both games, with Replay (REQ-12001..12008)
- `app/(tabs)/battles.tsx`: RF sprints (`/api/rf/history`), RF duels / rooms (`/api/rf/duels`) and Match rounds (`/api/match/v1/history?limit=50`, the exam's chapters) in one list, newest first.
  - The chips All · Rapid Fire · Match sit in a sticky row (36 pt chips, 56 pt row, one horizontal scroller).
  - Every row has **Replay** and **Review**; RF sprints also have **Galat wale dobara** (the old Repeat missed).
  - The empty state keeps its words, with "Quiz kholo" and "Match kholo".
  - Profile and Settings are at the top-right, also on the empty state.
- **RF replay:** `POST /api/rf/sessions {replay_of}` gives the same card ids in the same order, with the same mode, label and picks.
  - An RF duel or room replays its cards as a solo round.
  - A card taken off since is replaced by a live card from the same picks, with a note.
  - Pays as practice: solo kind, no diamonds. The original row is unchanged.
- **Match replay:** `POST /api/match/v1/sessions {replay_of, rules_version: "2.0.0"}` gives the same chapters, level, deck, seed and round_no, so the config is identical and the board is the same.
  - If a set in that deck is no longer live, the player gets the chapter's current round with a note (REQ-12007).
  - The replay session carries `replay_of`. It never writes a new best and pays no phoenix diamonds; the existing daily and repeat-clear caps apply.
- **Match review:** `GET /api/match/v1/history/{session_id}` returns score, stars, cleared, time and level, plus the deck's sets (anchor + facts, done marks) from the round's own immutable pack.
  - The screen is `app/match/review.tsx`, with Replay.
- **Speed (Q-12002):** the list uses FlatList windowing (8 initial rows). A guest with 50 RF + 50 Match rows can be seeded with `phase120b/seed_battles.py` (guest `qa120b-battles-100`) for the 4× CPU check.

## 2 · Mission + Settings (REQ-12011..12016)
- **Mission** (`app/(tabs)/mission.tsx`, `src/mission/FounderCard.tsx`):
  - The title "Mission" is on the left, Settings and Profile on the right.
  - The founder's card uses the owner's copy exactly, on light/dark glass with a soft warm gradient and a gold rule.
  - Fonts: system serif for the title, the pull line and the signature; no new font files.
  - Decorative asset: one tiny drawn flourish.
  - "Doston ko bhejo" opens the native share sheet with the given message and the Play link. "Rating do" shows only when `PLAY_STORE_URL` is set on the server (`/api/app/config`).
  - Below the card: the existing streak / rounds / correct-cards summary, when there is one.
- **Settings** (`app/settings.tsx`):
  - Look, exam, Match haptics/sounds (`setFeel`), Rapid Fire card/game sounds (`setSoundPrefs`) and the night reminder.
  - For signed-in students: Change PIN and Delete account.
  - Privacy, Terms, deletion steps, Help & support and the version, through `LegalLinks`, now shared with Me (one copy).
- **Profile + Settings buttons** (`src/nav/TopButtons.tsx`, the round button Home uses): on Mission, Rank, Quiz and Battles. A Lucide gear icon was added.
- **Shots:** `phase120b/shots/`. Mission light/dark at 412×915 and fold 673×841, Battles (empty + 100 rows), Settings, the Match review and the trial gate.

## 3 · Guest trial (REQ-12021..12028)
- **Server** (`features/trial/router.py`):
  - `GET /api/app/config` returns `{guest_trial_minutes, play_store_url}`, read from env at each call. Default `GUEST_TRIAL_MINUTES=10`; 0 means no limit.
  - `GET /api/guest/trial` and `POST /api/guest/trial/beat` count by guest id. A beat is bounded by the wall clock since the last beat (max 120 s). The phone's `device_total` can only raise the count (offline time).
  - A signed-in student never has a limit.
- **App** (`src/trial/trial.tsx`, mounted in `_layout.tsx`):
  - Counts active foreground time every 5 s (app active and the web page visible). It keeps the count in storage per guest id, beats every 15 s, and reads the server count at start, so a restart never resets it.
  - At the limit it shows the full-screen "Free account banao (30 sec)" gate, which opens the existing number + PIN sign-up or sign-in.
  - The gate does not show while an RF or Match round is on screen (`useRoundActive`), while offline, or on /entry, /privacy, /terms, /forgot-pin, /recovery-code, /new-code and /change-pin.
  - Progress merges on sign-up (merge_guest, unchanged).
- **Reviewer notes:** `phase116/play.md` §4 and the listing bullet are updated.

## Not part of the asks
- **Match multi-chapter fix:** `src/match/state/api.ts acceptsChapterIds()` read `/api/openapi.json`, which production returns as 404 (P117 lockdown). So **production Match played only the first of the chosen chapters**. A 404 now counts as "yes": the server has taken chapter_ids since phase 94.

## Checks
- **Speed Score** (same-hour A/B, `phase106/p106_score.mjs`, median of 3): Deploy build (522ae4fc) **60**, this build **60**. No drop.
- **Goldens:** 86/86 (`test_match_v2_rounds`), and `match-test.mjs` reports ALL PASS.
- **Backend tests:** `tests/test_phase120b.py`. Each item, then the full suite and the independent test, is in the report to root.
