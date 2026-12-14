# Live day ops record (Phase 98, 13 Dec 2026)

Where: Super Admin › Live day (NeetLive only). The runbook is in the app at Super Admin › Live day › Runbook.

- **Numbers.** Each server counts in memory per minute and adds its counts to MongoDB (`tejas_live_minutes`, kept for 2 days) at most every 10 s. The page sums every server and refreshes every 10 s.
- **Switches** (all Off at start): Naye start roko, PDF roko, Share picture roko, Analysis baad mein, Board baad mein. They live in `tejas_live_day` (`_id: now`), and every server reads them at most 5 s old. Students get calm 429 words with Retry-After 300. Saves and submits never read a switch.
- **Banner.** Students see it through `GET /api/live/status` (public, the same for everyone) within 25 s.
- **Checklists.** Pre-open and post-close are read-only. The last run of each is kept in `tejas_live_day` (`pre` / `post`) and audited.
- **Sab theek** (one button, asks first) turns every switch Off and clears the banner in one audited step. Extensions are not undone.
- **Extend.** It changes only that day's series paper(s) (`series_window`, `end_at`) and that day's live attempts (close-capped deadlines, `competition_end`). The total is kept in `tejas_live_day` (`ext:<day>`) with its log. It is audited and writes an incident row. It cannot shorten, cannot go past 240 minutes per day, and cannot run after the day has ended.
  - An open player sees the new end time within about 15–25 s without a reload: `/api/live/status` carries a public `deadline_v`, and the player re-reads its own deadline when that changes. At the device's zero it re-checks the server once anyway.
  - The public series times still show the normal times.
- **Integrity.** The check is read-only on attempts, answers and results. The last report is kept in `tejas_live_day` (`integrity`).
- **Alerts** show in the app only. Email is pending: there is no Emergent-managed email in this codebase, and the email switch refuses On.
- **Backup** shows "Platform se nahi milta".
- **Proofs**:
  - `tests/live_day_iso98.py` runs in-process.
  - `tests/live_rehearsal98.py` uses 4 workers and 1,000 TEST students.
  - `scripts/neetlive/p98_live_walk.py` is the browser walk.
