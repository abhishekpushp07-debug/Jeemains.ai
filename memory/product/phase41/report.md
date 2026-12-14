# Phase 41 report: tab designs for all 12 sections

**Scope.** Templates per section and stream are built on the Phase 40 engine, which is unchanged. Nothing outside `src/colleges/viewer/` changed except the test-data CLI (the max-length fixture).

## How it is built (pockets 1–25)

| Pocket | Where | What |
|---|---|---|
| 1 Mapping layer | `viewer/fields.ts` `readSection()` | The ONE place that reads stored data (college.v2 stories, and v1 mapped to v2). It returns a typed `Model`: notes, aspects, glance, special, ranks, courses + MBBS seats, route, cut-offs / quotas, fees + lakh headline, by quota, bond, stipend, scholarships, numbers, chips, news, updates, contact. Phase 42 changes only this file. |
| 2 Formats | `viewer/format.ts` | ₹ in Indian grouping (`₹1,25,000`) and lakh / crore in headlines (`₹1.3 lakh`, `₹21 lakh`, `₹1.3 crore`). Years are chips and dates read "12 Mar 2026". "Not available" is quiet text and never 0. |
| 3 Fit guard per kind | `viewer/tabs.ts` `tabHeight()` | Heights are estimated at 272 px of text (a 340 px screen) for every kind. Glass is ≤ 480 px, and a photo's lower band ≤ 340 px, so the photo stays the hero. The source-chip line is always counted. Overflow goes to "(contd.)" tabs, with at most 6 tabs per section. |
| 4 Campus | `photo` | Full-bleed photo, landmark caption (headline up to 60 chars, callout beyond), a one-line note (the landmark point) and the credit. |
| 5 Campus Life | an opening `photo` (the summary as its note), then `band` | One aspect per tab (clubs, fests and culture, sports…). Each has its own photo, and its title and up to 3 points sit on a soft lower glass band. The scrim grows with the words, so long text stays readable. |
| 6 Hostel Life | same as Campus Life | Hostels, rooms, mess and rules, one per band. |
| 7 About | `photo` → `tiles` "At a glance" → `points` "Why it's special" | The tiles show Established, Type, City, Campus (+ Hospital for medical) and any other facts, 6 per tab. |
| 8 Rankings | `ranks` | Big numerals with a year chip; "Not ranked" is quiet text. 4 per tab, so tab 1 shows ≥ 3 types. |
| 9 Courses | `list` | Up to 5 rows: name, duration, seats. Branch lists from cards follow. Medical opens with `seats`: MBBS seats in big numerals and a mini bar of AIQ vs State. |
| 10 Admission (engineering) | `route` → `list` | The route first (exam → counselling → steps), then closing ranks (Rank data first, 8 rows over 2 tabs, with a year column). |
| 11 Admission (medical) | `route` → one `list` per quota | Quota chips (AIQ 15 % / State 85 % / Deemed…) sit above the table, with the quota in front highlighted. |
| 12 Fees | `list` with headline | A lakh headline (tuition), then the breakdown in full ₹ with a year chip. |
| 13 Fees (medical) | `list` "By quota" + `big` "Bond & stipend" | Govt / Management / NRI, then the bond years and penalty (lakh) and the stipend per month. |
| 14 Scholarships | `list` (in Fees) | Name and who it is for, 4 per tab. |
| 15 Placements | `photo` → `big` → `chips` → `links` | 3 big numbers (median, highest, % placed) with a year chip, then recruiters (names only, no logos), then up to 3 news rows. |
| 16 Clinical (medical) | `big` → `chips` → `links` | Hospital name, beds, daily OPD; speciality chips; news. |
| 17 Opportunities | `photo` → `band` | Research, startups, exchange: one aspect per tab. |
| 18 Updates | `links` | Up to 5 official rows: kind chip, title, date and host, plus "checked on". |
| 19 Contact | `links` | 5 tappable rows: address (opens the map), phone, email, website, map. A missing one is a quiet "Not available" row that does nothing. |
| 20 Source chip | `Sources` | A source chip (globe + host, tappable) and "checked 20 Nov 2026" on every info and band tab. |
| 21 Not-available states | `Quiet` | Quiet text everywhere; never blank or 0. |
| 22 Max-length fixture | `testdata.py --import-max` / `--remove test-max` | "TEST · Wit Cards Max-Length Sample": summary 280, 8 cards × 60-char titles × 8 points of 220 chars, 140-char captions, 5 news / updates of 140 chars, money at the top of its range. Its import report says 12 sections live. Documented in test_credentials.md. |
| 23 Fit + contrast | `phase41/fit41.py` | Below. |
| 24 Owner sheet | `owner_template_sheet.jpg` | One tab of every kind, light and navy. |
| 25 Report | this file | |

**Tokens:** only the existing story / Water Glass tokens (`story.panel`, `chip`, `chipRim`, `dim`, `link`, `palette.*`) and existing type variants. No new colours, fonts or bitmaps. The viewer keeps its own dark story palette, so navy and light both show white text.

## Proof

### Fit and contrast
`fit41.py` walks every tab with ArrowRight. A tab fails on:
- any scrollable box;
- glass or end buttons off screen or under the header;
- cut text;
- the header not drawn above the tab;
- **contrast on real pixels**. For every text node of the front tab and the header, it crops the screenshot and takes the background as the median of the half of the pixels farthest in luminance from the text colour. Normal text needs 4.5, and large text (≥ 18 px, or bold ≥ 14 px) needs 3.

| College (exam) | Tabs | 340 light | 340 navy | 390 light | 390 navy |
|---|---|---|---|---|---|
| IIT Bombay (JEE) | 16 | 0 failing | 0 | 0 | 0 |
| NIT Trichy (JEE) | 15 | 0 | 0 | 0 | 0 |
| RVCE (JEE) | 16 | 0 | 0 | 0 | 0 |
| TEST engineering (JEE) | 27 | 0 | 0 | 0 | 0 |
| TEST medical (NEET) | 20 | 0 | 0 | 0 | 0 |
| TEST max-length (JEE) | 57 | 0 | 0 | 0 | 0 |

**The contrast check catches real failures:**
- **Found:** on its first run it flagged 3 max-length photo captions at 3.70–3.91 (140-char captions rising above the fixed scrim).
- **Fixed:** the scrim height now follows the caption and note length (`scrimFor`).
- **After:** 0 fails.

**Over the cap:**
- The max-length college has 404 tabs' worth of content above the 6-tab cap. They are counted (`trimmed`), never scrolled; that is expected at the field limits.
- The 5 real and test colleges trim 0.

**Adapter test.** `node --experimental-strip-types --import ./scripts/ts-resolve.mjs src/colleges/viewer/tabs.test.ts` passes. It covers:
- **All 151 tabs** of the 6 colleges:
  - every height within its budget;
  - bands ≤ 3 points with a photo;
  - lists ≤ 5 rows;
  - a source chip on every info tab;
  - exactly one end tab, which is last.
- **Formats:** `₹1,25,000`, `₹21 lakh`, `₹1.3 crore`, `12 Mar 2026`; "Not available" stays null.
- **Medical:** fees → Yearly / By quota / Bond & stipend; admission → route + one list per quota with quota chips.
- **Planted long content:** splits into 6 tabs, with the overflow counted.

`scripts/ts-resolve.mjs` is a 10-line Node resolve hook for extensionless imports, test tooling only.

### Tap latency: the shared harness (CTO decision)
`phase41/shared_tap.py` is a faithful Python port of the tester's `/app/.emergent/scripts/checks/p40-tap-latency-header-visible.mjs`. It uses the same colleges, sizes, 2 runs, CPU 4×, CDP touch, and the time from t0 in the page to the first rAF after "n / N" changes.

| Dev preview, CPU 4× | Phase 40 (iteration_50, tester) | Phase 41 (`shared_tap_p41_dev.json`) |
|---|---|---|
| p95 of all taps | 123–127 ms | **123 ms** |
| max first tap | 82–135 ms | **95 ms** |
| header-visible check | pass | **pass** (0 bad) |

No regression (within 10 ms). The final ≤ 100 ms gate is in Phase 43 (production export + real Android), per the CTO.

**Notes for Phase 43 (cheap, safe wins I did not chase):**
- When the next tab is promoted, its `TabView` re-renders once to add testIDs. Moving the testIDs onto the wrapper only would make the swap commit tiny.
- The harness's own `page.evaluate` round trip before the CDP touch adds ~20–30 ms at 4× on the dev bundle; Phase 43 should time from the touch event's `timeStamp` instead.

### Bundle size (web export, all JS)
| | Raw | Gzip (entry) |
|---|---|---|
| Phase 40 | 4,058,307 B | 1,037,494 B |
| Phase 41 | 4,073,626 B | 1,041,192 B |
| Change | **+15.3 KB (+0.38 %)** | **+3.7 KB** |

### Unchanged
- **Phase 40 engine:** `Viewer.tsx` (gestures, timer, pause / hold, seen / resume, Reduce Motion fade, prefetch / under-tab, ghost-click guard) has no changes in Phase 41.
- **Out of scope, untouched:** Chapter Stories, Home, Rapid Fire, Rank, Colleges home, Dream and Compare.
- **Backend:** only `features/colleges/testdata.py` (the max-length fixture).

## Testing agent (iteration_51): all templates and Phase 40 behaviour pass; 2 Contact issues + polish, all fixed
**Run:** 240 tab views at 340×720 and 390×844: all fit, the header was visible everywhere and the text was readable.
- **Tap speed:** on the tester's port of the shared harness, p95 125 / 125 ms and max first tap 125 / 109 ms, against Phase 40's 123–127 / 82–135 ms. No regression, and the header check passes.

**Fixes:**
1. **Medium: the address row was not tappable when there were no map coordinates.** It now opens a Google Maps search by the address text. Checked: on test-medical it opens `maps/search/?api=1&query=Test%20Road%2C%20Testpur%20110029`.
2. **Low: tapping a "Not available" contact row moved the story.** The row now takes the touch and does nothing. Checked: Mail and Map on test-medical, where the tab stays.
3. **Polish:**
   - The summary split never leaves a scrap of text: pieces under 60 characters join their neighbour. This removes the test-max "TEST DATA." tab.
   - Lakh / crore headlines round down, never up: 2 decimals under 10 (₹1,25,000 → "₹1.25 lakh"), 1 decimal above ("₹21.5 lakh").
   - Exam lists that name the counselling (IIT Bombay "JoSAA") show as "Counselling: JoSAA".
   - A card titled like the section ("Courses") no longer repeats as every row's subtitle.
   - List keys carry their index.
4. **TEST data:** the medical fixture has a second quota row (State 85 %, State counselling), and both fixtures' Updates have `checked_on` 2026-11-20. That lets the quota chips switch and "checked 20 Nov 2026" be seen.
   - **Re-imported:** `--import` gave 22 sections OK.
   - **Checked:** test-medical Admission 2/3 shows the AIQ 15 % table and 3/3 the State 85 % table, with both chips and the active one highlighted.

**After the fixes:**
- **Adapter test:** passes.
- **Fit + contrast at 340 light:** 0 failing for test-medical (21 tabs), IIT Bombay (16) and test-max (57).

## iteration_52 → iteration_53
- **iteration_52** confirmed every iteration_51 fix. The shared harness gave p95 124 / 122 ms and max first tap 105 / 119 ms, so no regression against Phase 40.
- **Medium: lakh headlines rounded down past the true value** (₹1,15,000 showed "₹1.14 lakh"). Cause: floating point (1.15 is stored as 1.1499…).
  - **Fix:** `+1e-6` before rounding down, with new cases in `tabs.test.ts`.
  - **Check:** the tester swept 19,801 round amounts from 1 lakh to 100 crore and found **0 mismatches** (`/app/tests/p41_inrshort_sweep.ts`).
- **Minor: the quota chip in front was hard to spot.** It is now filled (white, black text, about 21:1 contrast).
- **iteration_53:** both fixes pass; fit and header pass on all 21 test-medical tabs; no console errors.
- **After the fixes:** fit + contrast 0 failing for test-medical and test-engineering at 340 and 390, light and navy.

**Left (minor):**
- On engineering colleges, the "Tuition / yr" headline label repeats as the first fee row. The headline is in lakh and the row is the exact ₹ figure.
- test-max's fees are not all at the top of their range: only hostel reached ₹10,00,000, and tuition is still ₹1,25,000.
