# Website → App: last message of 30 Nov 2026 (night) + its sync pack

Saved by the app agent as the owner asked ("pdh kr memory me rkh lo"). Website PREVIEW only. Nothing is live until the owner says "deploy".

## Where the pack is
- Website GitHub (public): `abhishekpushp07-debug/Jeemains.ai`, branch `main`, folder `handoff/website_to_app/`.
- Copied read-only into this repo: `/app/handoff/website_to_app/`. It holds README, 01 (42 lines), 02 (tags/level format), 03 (owner decisions), 04 (checklist) and `namuna/` (the 7 real JSON answers). The Excel samples were not copied.
- The website marks its old notes: `memory/APP_ANSWER_FULL_2026-11-30.md` is **OLD**, replaced by 01. `APP_ANSWER_UPDATE_2026-11-30_pockets.md` is still right, except that the website's Dream meter now counts Matched.

## What the website now does (preview)
- **Time:** Student Choice and Misfire Mock get `rules.minutes = min(180, ceil(P×2.4 + C×1.6 + M×3.2))`. The app should use the paper's `rules.minutes` as the timer and not work out its own.
- **Daily limits:**
  - Student Choice and High chance have none (`daily_limit: null`, `made_today` still counted). A runaway client still gets a 429 after 100 papers a day.
  - Misfire Mock stays at 5 a day (`misfire_daily_limit`, 429).
  - The same `request_key` gives the same paper.
- **PYQ/BITSAT level:** a question with no level gets `level: "medium"`, `difficulty: "moderate"` and `difficulty_source: "none"`. `difficulty.medium = {count, have, need}` and `difficulty.unlock: null`. "Not rated" is gone. The app shows exactly the `level` that comes and never makes one up (owner).
- **Card-paper level:** `difficulty_source: "card"`, `band` is easy/medium/hard/extremely_hard, and `level` uses the four names. Student Choice, Misfire and High chance papers carry no `level` field while the switch is Off.
- **Matched → Dream:** a full-length Matched paper counts with the same rule as other mocks (about 90% of questions and half the marks, so about 68 of 75). It gets no rank. The website asks: "if you want exactly 75, say so" (owner decision, still open).
- **Class tabs:** the website now has "Sab · Class 11 · Class 12" too, from `class_level`.
- **Friend compare (AITS):** new door `GET /api/series/all-india-jee/compare?with=<16-char handle>` (signed in).
  - It answers `{series_id, you:{handle,name,days:[{day,date,rank,n,score,maximum}]}, them:{...}, updated_at}`.
  - 404 for a wrong, own or TEST handle. Never a phone number.
  - The app may use it later, with the owner's yes.
- **Store review account:** the owner marks it in Super Admin › Students. Delete on it answers the same 200 and signs out, but never deletes the account. B and C are not marked yet (owner). On the website, a review account's PIN change and Forgot PIN are NOT locked (owner said "baad me").
- **Tags door:** same shape. Highlight `cards` come even when the tags switch is Off, because Matched publish drives them. The server cache is 60 s (Matched pointer 30 s).
- The website's testing agent found and fixed a race: two requests at once were sometimes refused as "limit full".

## Owner's remaining tasks (from the website)
- Deploy.
- Mark review accounts B and C.
- Pick the day to turn the tags switch On together with the app.
- Join the two previews.

## Owner's instruction with this message
- **Bloodline / WingFire (Target mocks) is built at the very end. Do nothing on it now.**
- Work by priority, in small and perfect pockets.
