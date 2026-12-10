# G2 proof — NeetLive colours (Phase 19, Dec 2026)

One full proof pass over the branded site after G2 parts 1–8 (Phases 11–18 + 11.1 / 16.1). Tools are TEST-ONLY and re-runnable; every number below comes from the named run.

## How it was measured
- **Walk** `scripts/neetlive/p11_boxes.py` with `P19=1 P15=1 P17=1` (disposable `tejas_isolated_*` DB via `/root/p2/solo.sh` + `bridge_run.sh`): 46 screens — signed out (landing, sign-in, owner sign-in), student (home, exams, mission, rank, instructions, result, analysis, series hub, series analysis with a 4-subject TEST payload, my tests, practice, Score 200, profile, guides), Super Admin (15 tabs) and Matched (12 tabs) — × 340 / 390 / 1440 × light / dark = **276 views**. Summary: `scripts/neetlive/p19_summary.py <walk> [before]`.
- **Contrast** every visible text node: 4.5 : 1 (3 : 1 for large text). Ground = solid colour; **gradients** = the worst opaque stop of the first non-border layer; **glass** = the glass colour composited over its base **and over white and black** (worst case, blur surfaces). A DOM result on a plain solid ground is re-checked on real pixels (all text hidden, median of the box): it decides only when the ground is drawn by a pseudo-element. **Icons** (lucide SVG) at 3 : 1 on the same grounds. **Teal text** = any text with a teal hue (160–190°, saturation > 25 %) that is not Teal Ink (#0D6B66 light / #A9E0D9 dark).
- **Keyboard** `P19_FOCUS=1` run: Tab × 45 through landing, home, player (open paper), result, Super Admin home, light and dark; a control passes when its focused outline / box-shadow / border differs from its rest look.
- **Logo / icons / share card** `scripts/neetlive/p19_logo.py` (DPR 1 / 2 / 3, light / dark, favicon + apple-touch + og:image fetched from the preview, reduced-motion on landing).
- **Tap targets / sideways** `scripts/neetlive/before_pictures.py` re-run with `P4_OUT=/root/p2/p19_a11y` — the Phase 4 metric on the same 166 screen rows as `memory/neetlive/before_pictures/a11y_baseline.csv`.
- **Colour words** `scripts/neetlive/colour_words.py --check` (every colour word in rendered strings, judged in its REVIEWED table).

## Results (final walk `/root/p2/p19_final.json` vs before `/root/p2/p19_before.json`)
| Check | Result |
|---|---|
| Text contrast (27,866 texts, 1,195 on glass) | **0 below** (18 DOM-only lows on My Tests / Profile pill counts disproved on pixels: 14.5–17.7 : 1, the pill ground is a gradient the DOM walk does not see) |
| White text on orange | **0** |
| Icons at 3 : 1 (5,320) | **0 below** |
| Teal text not Teal Ink | **0** |
| Keyboard ring | landing 35, home 25, player 42, result 45, series hub 45, rank 32, Super Admin 40 controls, light + dark — **0 without a ring, 0 rings below 3 : 1** (ring read on real pixels where the DOM guess was low; the result-hero tiles and the Today's marks Analysis button checked on the saved crops — white inset ring on navy) |
| Logo | wide SVG at DPR 1 / 2 / 3, light and dark (crisp, vector); header ground never royal blue |
| Favicon / app icon / og:image | `/brand/neetlive-favicon.ico`, PNG icons, apple-touch 180 × 180, og:image `neetlive-social-1200x630.png` 1200 × 630 — all 200 from the preview |
| Reduced motion | `prefers-reduced-motion: reduce` → 0 elements still animating on landing |
| Sideways scroll | **0** of 276 views (was 2: Super Admin High chance at 340 px — fixed, item 1) and 0 of 166 Phase-4 rows |
| Tap targets < 44 px (student rows) | 849 now vs 871 Phase 4 baseline; **no screen worse** |
| Boxes ±2 px / test ids | header 0 moved. First block moved only where expected or by live data: High chance +44 px at 340 / 390 (item 1: the file pickers wrap), Exams and Super Admin home alternate between runs on the same code (a card that loads late / the rate-limited traffic card, also the only test-id count change 72 ↔ 73) |
| JeeLive reds (06 §6 item 1) | none in frontend / public / backend makers, except `brand_palette.py` `JEELIVE` (the MACHINE default by design, NeetLive's LOCAL file overrides every key) and one CSS comment |
| Colour words | 43 hits, 0 unreviewed; 7 lines renamed to the colour they now name (item 2) |
| Speed (median of 3 × 50) | health 0.9, catalogue 4.1, start 13.5, save 8.8, submit 10.5, result 12.3 ms — all below the Phase 13 baseline |
| Bundle gzip | JS 1,296,546 B (+0.08 % vs pre-Phase-18), CSS 174,555 B (+1.16 % vs Phase 15) |

## Fixed in Phase 19 (colours, plus the 3 allowed layout items)
1. **Item 1 — High chance 340 px sideways:** the tag-sheet / file pickers (`.hc-admin-files`, label + file input) could not shrink; below 480 px they now wrap inside their box (highchance.css). 0 sideways at 340.
2. **Item 2 — colour-naming copy:** "Laal column" → "Neela column" (Overview, explain), "laal patti" → "neeli patti", "kaali line" → "khadi line" (Rank; the line is navy in light and white in dark), "Red bar" → "Blue bar" (result chart), "peela" → "orange" (College sheets, Cut-off list: the edge colour is orange).
3. **Item 3 — tiles:** Series hub Today's marks is one solid readable tone (--brand-active: royal ink #16318C light, --blue #2350D9 dark; white text ≥ 11 : 1 / 6.5 : 1); Rank tool cards are a soft two-tone royal gradient (#2350D9 → #16318C light, → #1C3FB7 dark) instead of flat blue.
4. Contrast found by this pass: dark glass `--glass-bg` 0.58 → 0.72 (the worst case over white was 3.5 : 1; now ≥ 5.8), Score 200 card labels (white .7 → .9 on royal; Wing Fire face orange share 62–70 % → 42–48 %), Super Admin exam cards' short name and line → --text, Series board-link trophy → medal gold on royal, dark missed-fact icon → navy on its pale chip, `--learn-red` JeeLive #C2102C → --danger, dead `--ui-green` / `--exam-button` JeeLive reds → tokens.
5. Keyboard: one ring for every control (`:focus-visible`, 3 px `--focus-ring` = --blue / --blue-on-dark plus a 2 px halo in the page colour, outline + shadow only — no layout change). On always-dark grounds (.feature-dark heroes, the player header, the Rank page) the ring is light; inside clipping cards (.feature-dark, .rk-tile, .sh-red) it sits 4 px inside the edge so it is never cut. Independent check iteration 369 found the first version invisible on the dark feature cards (the card re-defined --focus-ring to a 7 % white) — fixed.
6. Also from iteration 369: Solutions 'chhoda' text --a-mute #6B8192 (3.87 : 1 at 18.4 px bold) → --text-muted; pale-teal text on royal (Rank tile values, Score 200 subtitles, Today's marks note #E9F7F5 / #DFFBF6) → white, so no teal-hued text other than Teal Ink; colour_words.py now also reads strings with '=' and JSX lines next to code — 43 hits, 0 unreviewed.

## Independent proof (iteration 369, two runs)
- Passed on real pixels: focus ring on the dark feature cards / result hero (≥ 13 : 1), Solutions 'chhoda' 5.66 / 6.85 : 1, no pale-teal text, 0 sideways at 340 on 15 student screens, logo SVG + favicon / PNG / apple-touch / manifest icons / og:image all 200, reduced motion 0 animations (control: /rank runs 4+ without it), tap targets not worse (landing 10/10, signin 11/13, home 3/3, rank 9/9), colour words match the drawn colours, toast glass ≥ 7.78 : 1 worst case, header / bottom-bar glass 0 failures.
- Found and fixed: Rank cut-off 'Orange' box number (warning text on orange, 1.9 / 1.0 : 1) → navy ink with its label; Rank tile ring → white; Series hub Analysis / Today's marks ring drawn on the positioned child (inset 3 px white) because the child painted over the outline; Radix popovers (role=dialog inside a popper) → solid card; dialogs / sheets / toasts glass → 92 % solid (worst case over white / black for muted text; the header keeps its glass); dark --glass-bg 0.58 → 0.72 (the first edit had not landed); High chance gaps table at 340 → scrolls inside its own box (1 px page overflow gone); Rank past-year bar grey-mauve → blue family; Wing Fire chips → navy 62 % chip ground (3.67 → ≥ 7 : 1).
- Recorded, not fixed (not colour, not one of the 3 items): result info buttons 26–30 px (the Phase 4 'result' row was the empty state, so no like-for-like baseline); index.html og:image is a relative path for crawlers that do not run JS (seo/Head.js makes it absolute at runtime) → FIX_LIST.

## Left / recorded
- Browser print of the result page keeps the sticky header and the analysis tab bar over the content (no print rules outside seo.css). The A4 PDF report is the print path. Print layout is not one of the 3 allowed items → FIX_LIST.
- Zoology on navy uses the dark token #E879A9 (light #A3164F), as accepted in Phase 18.
- The owner's look-through (06 §6 item 5) is Phase 20.
