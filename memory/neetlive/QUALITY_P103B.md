# Phase 103b: final quality sweep. Parity and quality record (pocket X), 14 Dec 2026

The checks below were all run on the preview tree against TEST data. Every tool used its own disposable `tejas_isolated_*` DB and dropped it afterwards. No writes went to production.

## Real defects fixed (before → after)
| # | Pocket | Defect | Before | After | Files |
|---|---|---|---|---|---|
| 1 | K | A removed / unknown paper had no way back | `/attempts/<removed id>` showed "Attempt not found." with only "Try again", which can never help | It still shows the same message and "Try again", plus a **"Home par jao"** link (new testid `error-home`). The link also appears on any 404 error box | `components/Shared.js` (ErrorBox: optional `home` prop, link on 404), `features/Player.js` (passes `home` on the load error) |
| 2 | G | Contrast on the current subject tab in the player | Question count `small` #5B6478 on the current-tab tint #CFD9F7 = 4.21 : 1 (axe serious) | Uses `var(--text)` on the current tab only, so ≥ 4.5 : 1 in light and dark. Other tabs are unchanged | `app-theme.css` (+1 rule) |
| 3 | G | Result tables that scroll sideways could not be scrolled by keyboard | `.a2-scroll` was not focusable (axe `scrollable-region-focusable`, serious) | `tabIndex={0}` on every `.a2-scroll` (10 files). The global focus ring shows on it | `components/analysis/*.js`, `components/series/{FriendCompare,SeriesBoard}.js` |
| 4 | G | Report button spoken name vs visible text (axe `label-content-name-mismatch`, 1 node) | aria-label "Report download: poora analysis ek PDF mein" | **Not changed: owner-approved exception.** Removing it changed an owner Hinglish label (`hinglish_diff_p31` HINGLISH DIFF 1, words_iso31 23 / 24), so it was reverted (DIFF 0, 24 / 24). The words already match the visible text except for case and the colon | none (reverted) |
| 5 | G | The result question grid's spoken names did not include the visible number | aria-label `Q1 Chhoda` for a visible "1" (181 nodes) | `Q 1 Chhoda` (the same words, with the number as its own word) | `components/analysis/charts.js` |
| 6 | G | Radix tab triggers pointed `aria-controls` at panels that are not mounted | `aria-valid-attr-value` (serious) on My Tests and Result tabs | `aria-controls` is dropped on `TabsTrigger` (optional in the WAI-ARIA tabs pattern). Role, `aria-selected` and the keyboard are unchanged | `components/ui/tabs.jsx` |

**Not defects** (the measurement was wrong, not the product):
- **axe `list` / `listitem` on breadcrumbs and lists:** caused only by the preview's visual-edit wrapper `<span data-ve-dynamic style="display: contents">`, which a production build does not contain. The walk unwraps it before running axe.
- **Contrast hits on cards that fade in:** these were measured mid-animation, at reduced opacity. The walk now finishes finite animations before it scans, and they do not recur.
- **429 errors:** the preview ingress throttled the dev hot-reload `/ws` socket. The walk blocks `/ws`, which production does not have.
- **Owner Brand / High chance / Matched at 1440 dark:** these failed with `ERR_FAILED` only because the bridge's own 40-minute timer ran out. The rerun of the whole owner set in dark at 1440 passed 15 / 15 (`WALK_P103B_owner_dark_rerun.json`).

## Pockets
- **A · parity:** `PARITY_TABLE_P103.md`. Every JeeLive tool and screen has a NeetLive status with evidence, and 0 are "missing".
- **E · delete + restore (JRN-564):** `tests/account_iso103b.py` 10 / 10.
  - Delete gives the 30-day message.
  - After the delete, the account is marked deleted, the name is off the board, the session is gone and the old PIN gets 403 "delete ho chuka".
  - After the owner's "Wapas lao", the same PIN signs in to the same id and the result reads the same as before the delete (only the clock and the per-request solution block differ).
  - Name and number are back.
  - The deeper road `g5_accounts_iso43` passes 119 / 119 (the 30-day purge keeps marks without a name).
- **G · accessibility:** axe-core 4.14.1 (already in node_modules through the toolchain; no package added) at 390 light on every student screen (12), serious + critical: **0 after the fixes**, apart from the one listed exception (row 4), which the walk filters by name (`WALK_P103B_a11y_final.json`: 18 / 18). Keyboard pass: Tab reaches a visible, focused control on 12 / 12.
- **H · words:** rendered text of 12 student screens × 340 / 390 / 1440 × light / dark (72 renders). Hits for JEE / IIT / JoSAA / BITSAT / Maths / shift(s) / a bare "AI" claim: **0**.
  - Owner-approved exceptions (not hits): the domain `neetlive.ai`; "AI-free" / "AI nahi" statements; owner-only screens; the JeeLive profile.
- **I · brand:** 72 / 72 student renders show the NeetLive logo, no "JeeLive" text, and the requested theme (light and dark).
- **K · states:** unknown URL, PYQ page while its switch is Off (404 page), removed paper, removed result, expired link and API down, each × 340 / 390 / 1440 × light / dark: **36 / 36**. Each has a way back, no JS errors, and nothing blank.
- **Q · speed vs the start-of-G11 baseline (wtA39):** 4 groups × 5 interleaved rounds. Worst paired change +2.9 % (health 1.5 ms), catalogue −24.2 %, start +0.4 %, save +0.0 %, submit −0.9 %, result −2.7 %. **AB PASS (limit +5 %).**
- **R · weight vs P92:** `p92_budget.py p103b`: **BUDGET PASS (9 routes, 0 over)**.
  - Raw against WEIGHT_P92_final3, every route is +1.3 to +3.0 kB JS + CSS (+0.4 to 0.8 %). That is the sum of Phases 93–103b (calm busy words, live-day, error link, etc.). No admin code is on any student route: Handbook, content check, Wit Card and owner desk are absent from the main chunk.
- **S · full walk:** `scripts/neetlive/walk103b.py` checks 168 renders: 12 student screens × 3 widths × 2 themes, 15 owner screens × 390 / 1440 × 2 themes, and 6 states × 6.
  - 165 passed on the first run. The 3 bridge-timeout rows passed on the rerun.
  - **0 console errors, 0 sideways scroll.** `WALK_P103B.json`.
- **U · JeeLive suites, this tree vs the 103e-closed tree (`/root/p2/wt105A`):** identical results. See the table in G12 › Phase 103b.
- **V · owner list:** `PENDING_OWNER.md` now opens with one plain-Hinglish list of 17 items. Domain is **DONE (verified 14 Dec 2026)**.

## X · full regression (this tree, after every fix)
| Suite | Result |
|---|---|
| p62 guards (REGRESSION_SET, 128 suites incl. new account_iso103b) | 127 / 128 in the run. words_iso31 then 23 / 24 caught the reverted label (row 4). After the revert it is 24 / 24, so all 128 are green |
| every iso suite through Phase 105 (inside the guards: iso93–iso101, owner_doors / launch_safety / same_origin iso103, witcard_iso105, content_check_iso102 25 / 25, dry_run102 9 / 9, account_iso103b 10 / 10) | all pass |
| e1_tests | 143 passed, twice in a row |
| Witcircle byte-diff (`witcircle_bytediff105`) | steps 80 vs 80 · differences 0 · PASS |
| Journey P92 | modes 3 × before / after · problems 0 · PASS |
| yarn build | Compiled (the one existing hook warning) |
| JeeLive U (see G12) | identical on both trees |
| disposable DBs | 17 / 13 isolated → 4 / 0 · other DBs unchanged |
