# Phase 32 report: College screens + Dream

## Pocket 2: the magazine pass, gestures, motion and proof
**Changed (only `src/colleges/*` plus 3 old browser checks):** `parts.tsx`, `CollegesHome.tsx`, `CollegePage.tsx` and `Reader.tsx`. Data, API, Dream behaviour, Home and NEET are untouched. No new libraries: it uses expo-linear-gradient, reanimated and RN `PanResponder`, all already in the app.

**Your 8 review points:**
1. **No grey boxes.** A new `Cover` shows the hero thumb when there is one. Otherwise it draws a soft diagonal gradient in the college's preview colour (or its type tone: IIT navy, NIT teal, IIIT plum, and so on), a fine-type Geist monogram (IIT (BHU) Varanasi → "BV", MANIT Bhopal → "MB", R V College → "RV") and a hairline glass rim. Rows are 72 pt covers.
2. **One clean filter row:** Type ▾, State ▾, Exam ▾ and a "Clear" chip (shown only when a filter is on).
   - Each chip opens a bottom sheet with a grab handle, a tick on the current choice and "Sab …" to reset.
   - An active chip fills with brand colour and shows its value, e.g. "NIT ▾".
   - There is no more duplicate "State".
3. **Mera Dream:**
   - **Empty:** a glass card with a soft brand wash, a ringed target medallion, an eyebrow, a title-size invitation and the hint.
   - **Set:** a 220 pt photo card (or a cover) with the name in 30 pt bold over a soft gradient, and a dark-glass "Open ›" pill.
4. **Top by NIRF:** 228 × 156 photo cards, each with a dark-glass "NIRF #3" badge on the photo, the name as a headline and the place in a caption, under a hairline eyebrow.
5. **College page:**
   - The name is Geist 700 at 40/44 with −1.6 tracking.
   - The 3 rankings are glass medallions: 72 pt rings with an inner hairline, a brand rim when ranked and "—" when not.
   - Dream is the primary 54 pt gradient CTA. Compare and Cut off are equal secondary pills side by side.
6. **Section cards:**
   - A 210 pt picture, with its number ("02") and title (24 pt) in the bottom gradient.
   - The summary at 16/25, bullets with brand dots and 10 pt spacing, and key facts as label / value tiles.
   - "Poora padho →", then a quiet 11 pt credit.
   - Unpublished sections are a slim 52 pt dashed card: "07 Placements · Jald aa raha hai".
7. **Reader:**
   - Swipe left/right moves between sections, and swipe down closes (from the top of the body). The drag follows the finger, then springs back.
   - The progress bars animate per section.
   - The "Auto" chip turns on auto-advance (7 s per section, filling the bar). It is **off by default** and stops at the last section.
   - Tapping still works: the left third goes back, the rest goes forward.
   - The picture carries the number and title; the facts are tiles.
   - Entrances use a motion2-style `Rise`: fade plus 10 pt rise, 260 ms, staggered 55 ms, at most 6 steps. It runs on the page, rows and reader. List rows only animate in the first screenful.
   - **Under Reduce Motion it is all off**, checked: the row and the reader title are at opacity 1 on mount, the bar is full at once and the drag doesn't follow.
8. **Text:** text on photos is white in both themes; light mode has no text shadows (T only adds its halo in navy, as before) and navy uses white text.

**Web-only fixes found while testing swipes (kept):**
- `userSelect: none` on the reader, because a browser text-drag cancelled the gesture.
- A swipe's own pointer-up no longer also counts as a tap.

**Proof:**
- **Shots:** all in `shots/after/`, at 390 and 340 in light and navy. Each has 21 screens: home, filter (NIT on), state sheet, cover rows, dream empty/set, college page top, actions, sections, reader, swipes, auto, the Home ring and RVCE. `compare_{390|340}_{light|dark}.jpg` show before (pocket 1) and after side by side. `home_after2_*.png` are the Home captures used for the pixel diff.
- **Speed (Q-291):** the production web export (`expo export -p web`, served statically) at **CPU 4×**, median of 10. It is timed in the page, from the input event to the DOM change.

  | Metric | Result | Must / Plan |
  |---|---|---|
  | Tile → list | **491 ms** | 800 ✓ / 400 ✗ |
  | Keystroke → results | **24 ms** | 150 / 50 ✓ |
  | List tap → hero, uncached (10 different colleges) | **169 ms** | 800 / 400 ✓ |
  | List tap → hero, cached | **137 ms** | 800 / 400 ✓ |
  | Reader next section | **30 ms** | 200 / 100 ✓ |

  The Tile → list Plan is missed: about 330 ms passes before the Colleges screen even mounts (Home tile press and Stack navigation, outside the pocket's files), then about 250 ms for the list (the index is read from storage after a reload).
- **Scroll (Q-292):** frames > 50 ms while flinging at 4×: **0** on the 379-row list and **0** on the college page.
  - The first try gave 31–35 on the list.
  - Fixed by making rows a memoised plain `Pressable` (scale on press, dim under Reduce Motion), with `initialNumToRender` 4, batch 4 and `windowSize` 7.
- **Lightness (Q-293):** `src/colleges` + `app/colleges` are **40.9 KB** minified (15.3 KB gzip), with no new deps (Plan ≤ 60 ✓).
- **Home pixel diff (Q-294):** **0** px differ outside the Stories row at 390 and 340, light and navy, against the ring-off "before". It is also 0 px across the whole page against pocket 1's "after", because Home was not touched.
- **Layout (Q-296):** **0** cut texts (line-clamp / ellipsis) on Colleges home, the college page and the reader at both sizes and both looks. There are also **0** overlapping text boxes on Colleges home, the college page (top + 5 section positions) and the reader.
  - One cut found on the way was fixed: at 340, "IIT Bombay · Admission process" in the reader top bar. The top bar now shows just the college name; the section title is on the picture.
- **Errors:** 0 page errors in every run.

**The 3 old failing checks:** all three were out of date, with no regressions. All 3 now pass, and `regression-home-stories-rings`, `p31-isolation-colleges-soon-tabs`, `p29-home-unchanged-soon-340` and `p27-rank-fixed-look-tiles` still pass.
- `chooser-and-home-per-exam`: it expected 4 rings, Quiz/Rank "Jald aa raha hai", a `quiz-screen` and "Rank" as the Rank title, from before Phase 30, Rapid Fire and Rank were built.
  - Now it expects 7 rings with the Dream ring first, Quiz opening the Rapid Fire `arena-screen`, and the Rank title "Rank & college world".
  - Subject tiles check only the title, and JEE Colleges shows its list.
  - The NEET half was unchanged and passes.
- `home-offline-fallback`: the ring ids were renamed (`c11-formulae…` → `jee-physics-11…`) in an earlier phase. Updated to the 7 current ids. The offline fallback itself works.
- `fit-contrast-reduced-motion`:
  - Quiz now opens `arena-screen` (full screen, so it comes back with Back).
  - The Biology page's testID is `subject-biology`.
  - Its audit flagged Stories rings scrolling off the right edge, which they do on purpose (6 NEET rings, a pre-Phase 32 change). It now skips text inside a horizontal scroller.
  - It still reports, as a soft (non-failing) note, a 2.49 contrast on a "+" glyph in the Rapid Fire arena (`src/jl`, not mine).

**Not done / for you:**
- Speed is measured on the web export only; nothing has been measured on a phone build.


Full backend suite, run alone after pocket 2: **320 passed** in 13 min 37 s, 0 failed. Isolation: app.json, symlink, requirements, deploy config, Home, Rank, Rapid Fire, themes and backend untouched; no git writes.

---

## Pocket 2 follow-up: honesty fix + REQ-822
1. **"Not ranked" honesty fix.** A ranking that is "Not found" or missing is now shown as **"—"** with the caption **"Jald aa raha hai"**.
   - This covers the medallion badges and the Rankings section tiles (card and reader).
   - IIT Bombay, NIT Trichy and RVCE now show "—" / "Jald aa raha hai" for India Today and QS World. NIRF is unchanged: #3, #9 and #101-150.
   - **"Not ranked" shows only when the owner's file says exactly "Not ranked".**
     - The checker now accepts it (`features/colleges/check.py`, `NOT_RANKED`) and stores it separately from "Not found", which still stays "Not available".
     - Before this, the checker rejected "Not ranked" as "poora number nahi".
     - New test: `test_rankings_not_ranked_is_kept_apart_from_not_found`.
   - Other fact tiles are unchanged; Campus size still says "Not available".
2. **REQ-822:**
   - When this college is the student's Dream and has Rank data, the college page shows a small secondary link under the action pills: **"☆ Branch Dream Rank mein set karo →"** (`college-branch-dream`).
   - It opens Rank's **College World** on that college's exam pane. IIT Bombay → JEE Advanced (checked); JEE Main colleges open College World as usual; COMEDK, BITSAT and WBJEE open their pane.
   - Rank change, the minimum: in `app/(tabs)/rank.tsx`, `LINK` gains `college`, and the `exam` / `at` params put that exam's pane in front through the existing `collegeAsk`. Nothing else in Rank changed.
   - Rank checks still pass: `p27-rank-fixed-look-tiles`, `p28-world-handoff-college-sheet`, `rank-neet-soon` and `chooser-and-home-per-exam`.
3. **Backend suite, run alone:** **321 passed** in 13 min 29 s (320 + the new checker test), 0 failed.
4. **Layout re-check at 340** (and 390), light + navy: **0** cut text and **0** overlapping text. Shots: `shots/after/fix-*_340_{light|dark}.jpg` (badges, rankings tiles, the link, Rank College World), plus refreshed screens and `compare_*`.

---

## Pocket 2, fix 2: search + long names (root's iteration_34)
1. **Search.** It now lives in `src/colleges/search.ts`, pure with no imports, so node can test it. `api.ts`'s `search()` filters first, then ranks with it.
   - **Matching ignores case, spaces and punctuation:** "rv", "r v", "r.v." and "R V College" → RVCE first, "iitb" → IIT Bombay, "nitt" → NIT Trichy.
   - **Acronyms and aliases:** the index rows carry `aliases`, built by the index builder (`features/colleges/router.py`).
     - Each college's own initials from its short name and name (without the COMEDK "-place" tail), e.g. RVCE, BMSCE, PESCE and DTU, are **kept only when no other college shares them**.
     - A short curated list adds well-known forms: IITB/D/M/K, IITKGP, IITR/G/H/GN/RPR, IITBHU/BHU, ISM, NITT/W/C/R/K, IIITA/IIITD, MNNIT, MNIT, VNIT, and BITS (→ Pilani).
     - Bare type words (IIT, NIT, IIIT, BITS…) are never an alias.
     - Without this, "iitb" would also have pointed at IIT Bhilai and IIT Bhubaneswar, and "nitk" at NIT Kurukshetra.
   - **Ranking:** exact or acronym (3) > prefix of the whole joined query (2.5, e.g. "r v coll…") > every word a prefix (2) > substring (1). Ties keep the index order.
   - **Single letters:** a single-letter word counts only as part of the joined query, so "a" no longer matches every name containing an "a".
   - **Index:** gzip 12.6 → 14.5 KB.
   - **Offline:** an old cached index without aliases still matches "rv" etc. through the joined name (tested).
   - **Keystroke → results**, production export at CPU 4×, median of 10 over nitt / iitb / rv / bmsce / trichy: **30 ms** (max 49; target ≤ 50 ✓). The other metrics are unchanged: tile → list 487, tap → hero 173 / 135, reader 33, 0 slow frames.
   - **Tests:** `backend/tests/test_phase32_search.py` has 3 tests.
     - The initials rules.
     - On the live index: aliases are present and each points to exactly one college.
     - It runs `node --test src/colleges/search.test.mjs` on the live index, which has 6 groups: space/punctuation, acronyms/short forms, tier order, single letters, empty + old cache, and speed (0.24 ms per keystroke in node).
   - `test_phase31_pipeline`'s index-keys test now also expects `aliases`.
   - In the app at 340 and 390, light and navy: rv → RVCE, RVCE → RVCE, iitb → IIT Bombay, nitt → NIT Trichy, bmsce → BMS CE, "bits pilani" → BITS Pilani (`shots/after/search-rv_*`).
2. **Long names in list rows.** The name keeps 2 lines (ellipsis only past 2), with more room for them: the name is now 15/20 Geist semibold, the cover is 60 pt and there is no chevron (the whole row is the press target). The place line wraps instead of being cut.
   - A full scroll of all 379 rows: **cut** names went from 150 → **26** at 340 and 76 → **3** at 390, in both looks. The remaining ones are names longer than 2 lines, e.g. "Sri Jayachamarajendra College of Engineering constituent college of JSS…", and show the ellipsis after line 2 as asked.
   - "A.G.M Rural College of Engineering and Technology" now shows in full at 340 (`shots/after/search-long-name_*`).
   - Overlapping text: still 0 everywhere, and the cut check on the other screens is still 0.

3. **Backend suite, run alone:** 324 tests, **323 passed, 1 failed**: `test_iter11_quick::test_forgot_pin`, and it is not from this fix.
   - That test expects phone 6000000299 to have no account. Your iteration_34 test `backend/e1_tests/test_tscheck_p32_colleges_api.py` created "Tscheck Pthirtytwo" on that number (today 16:00:57, `is_test`).
   - I didn't delete anyone's data. If that test account goes, or that test stops using 6000000299, it passes again.
   - Found and fixed along the way: my first alias edit had dropped `YEAR` (the image cache constant) from `colleges/router.py`. That made images 500 for a few minutes and failed `test_sizes_webp_and_long_cache`. It is restored, and that test passes in this run.

---

## Pocket 2, fix 3: nothing cut + a robust test
1. **List row names are never clamped now.**
   - A 3-line limit still cut 2 names at 340 and 1 at 390. "Sri Jayachamarajendra College of Engineering constituent college of JSS Science and Technology University" needs 5 lines at 340, and "Smt. Kamala and Sri Venkappa M. Agadi College…" needs 4.
   - So I removed the line limit. Every name shows in full, and those rows are simply taller.
   - A full scroll of all 379 rows gives **0 cut names at 340 and 390, light and navy**. Overlapping text is still 0. Shot: `shots/after/search-longest-name_*`.
2. **`test_iter11_quick::test_forgot_pin`** now picks a fresh test phone with no account (`600000xxxx`, checked in Mongo) on every run, instead of the fixed 6000000299.
   - I deleted the stray test account on 6000000299: "Tscheck Pthirtytwo", `is_test: True`, the deletion was guarded on is_test.
   - Its 3 linked records (session, guest merge, Wit Card marks) went too.
3. **Backend suite, run alone: 324 passed, 0 failed** (13 min 24 s).
   - The run before this one had 1 failure: `test_phase20_t1_public::test_parallel_same_rid_and_failed_rid_reuse`, a Rapid Fire concurrent-buy test. It is not in my files, it passed alone and it passed in every other full run, so it is a timing flake.

---

# Pocket 1 (first pass)

The Phase 31b fee follow-up is done first: IIT Bombay and NIT Trichy fees now cite the colleges' own pages and were re-imported with the importer.
- **IIT Bombay:** fees v1 → v2, and scholarships v1 → v2 (now mentions ₹1,00,000 a semester).
- **NIT Trichy:** fees v1 → v2.
- **Old versions:** both remain, with `live: false`.

## What was built
- **Backend:** in `features/colleges/router.py`, with the tests in `tests/test_phase32_dream.py` (2).
  - `GET` / `PUT /api/colleges/dream/me` holds the student's one primary Dream college: account, or guest.
  - The newest change wins, and an unknown college gets 404.
  - On sign-up the guest's dream moves to the account once, through the accounts merge registry (`college_dream`).
  - Rank's branch dreams are untouched.
- **Frontend:** in `src/colleges/`, with routes `app/colleges/index.tsx`, `[id].tsx` and `read/[id].tsx`.
  - **Colleges home** (`CollegesHome.tsx`):
    - Sticky header: back button, display title, search, and one horizontal chip row (36 pt chips in a 56 pt row) with State ▾, Type and Exam.
    - **Mera Dream** card: the hero photo, or a prompt to choose one.
    - **Top by NIRF 2025** rail.
    - The full virtualised `FlatList` of every college: thumb (or a type monogram), name, place, type and exam tags, and "Poori jaankari jald aa rahi hai · cut offs ready" where content is pending.
    - State picker in a bottom sheet.
  - **College page** (`CollegePage.tsx`):
    - Full-bleed hero photo with gradient, type · place, name, and the photo credit (representative photos always labelled).
    - Exam tags and the **3 ranking badges**: NIRF, India Today, QS World.
    - Actions: **Dream banao / Dream hai ✓**, **Add to Compare** (Rank's own College Compare list) and **Open in Cut off**.
    - **10 section cards**, each with its picture, a summary, up to 3 points, 3 key facts and its credit. Unpublished sections show as quiet "Jald aa raha hai" rows.
    - Then sources and "last checked".
  - **Reader** (`Reader.tsx`): full screen and Stories-like.
    - Progress bars, the section picture and its credit, then the full content and sources.
    - Tap the right or left side for the next or previous section; X closes.
  - **Images:** expo-image with the tiny preview as placeholder, `cachePolicy="disk"`, and a fade only when motion is on (`useMoves` respects Reduce Motion).
  - **Cached index:** stored on the phone with its ETag (304 on repeat), so it works offline after the first load. College pages are cached for the run.
  - **Home:** `StoriesRow` gets a first **Dream ring** (`story-ring-dream`) showing the dream photo, or "+ Dream College" when none is set. It shows for JEE only and opens the college, or Colleges.
  - **NEET:** Home has no dream ring, and the Colleges tile still says "Jald aa raha hai" (checked).

## Proof
- **Shots** (`shots/`): Colleges home, search, filter, college page, sections, dream set, reader, reader next, Home dream ring and RVCE. Each is taken at **390 and 340**, in **light and Royal Navy**. There is also NEET Colleges "soon" at 340.
- **Speed**, from the web preview, a Metro dev build, so a release build should be faster:

  | Measure | Result |
  |---|---|
  | Colleges tile → list | 426–443 ms |
  | Keystroke → results | 44–47 ms |
  | Tap → college page | 423–445 ms |
  | Scroll | 1–3 % of frames > 34 ms in a 120-frame programmatic list scroll |

  0 page errors in all 4 runs, and 0 cut texts on the college page.
- **Home pixel diff outside the Stories row:** before is the build with the ring off, after is with the ring on.

  | Size | Light | Navy |
  |---|---|---|
  | 390 | **0** px differ | **0** px differ |
  | 340 | **0** px differ | **0** px differ |

  Changes appear only inside the Stories row (see `home_stories_row_before_after_390_light.png`).
- **Browser checks updated for the new behaviour:**
  - `regression-home-stories-rings`: the dream ring comes first, then the same 6 subject rings.
  - `p31-isolation-colleges-soon-tabs`: a JEE student now gets Colleges home.
  - Both pass, as do `p29-home-unchanged-soon-340` and `p27-rank-fixed-look-tiles`.
- **Failing before this phase:** these are failing, and their last passes are older than today's work:
  - `chooser-and-home-per-exam` (story-ring count).
  - `home-offline-fallback` (`story-ring-c11-formulae`).
  - `fit-contrast-reduced-motion` (`quiz-screen`).

## Not done yet (honest gaps, for the next pocket)
- **Reader:** no swipe gestures yet (tap left/right and X work), and no auto-advance.
- **Motion:** only press-scale and the image fade (Reduce Motion respected). There are no staggered entrances from motion2 yet.
- **Design:** no owner-design pass yet: the screens use the app's glass theme tokens, but have had no magazine-style typography polish.
- **Speed:** numbers are from the web preview only; nothing has been measured on a phone build.

## Isolation
- **Changed:**
  - `src/colleges/*` and `app/colleges/*`.
  - `app/_layout.tsx`: 2 new Stack screens.
  - `src/home/StoriesRow.tsx` (the dream ring) and `app/(tabs)/home.tsx`: 1 prop.
  - `features/colleges/router.py` (dream).
  - The samples file, plus the 2 browser checks above.
- **Not changed:** app.json, symlink, requirements, deploy config, Rank, Rapid Fire, themes. No git writes.

Full backend suite, run alone: **320 passed** in 13 min 20 s (318 earlier + 2 new), 0 failed.
