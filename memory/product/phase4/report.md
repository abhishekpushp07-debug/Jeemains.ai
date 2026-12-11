# Phase 4 report — Subject feature + Wit Cards (plus Phase 3 Revision 2 and pocket 4a)

Date: 2026-12-10. No Universal Key / LLM used. No JEELIVE host contacted; no-old-app guard: 0 hits in 9 live paths.
Package id unchanged: `com.emergent.witcards.kt2g15`. Home untouched.

## Built
- **4a (REQ-203)** `client_ip()` trusts only the ingress hop: X-Real-IP if the ingress sets it, else the right-most
  X-Forwarded-For value. Test `test_ip_from_ingress_hop_only` (spoofed left-most value does not move the IP bucket).
- **Revision 2 (REQ-204..208, JRN-111..114)** recovery codes switched off (`RECOVERY_CODE_ENABLED = False`), code kept
  dormant, nothing deleted. Create account → signed in, straight back. Forgot PIN = number + new PIN twice → "Set new PIN"
  → "Your new PIN is set." + "Go to sign in"; unknown number → "No account with this number. Create one instead."
  Me has no "New recovery code". Kept: PIN hashing, 5-wrong-PIN limit, Change PIN, Delete account, guest → account merge.
- **witcard.v1** checker + idempotent import (CLI `python -m features.witcards.importer <file>`): per-card failures with
  id + reasons (missing fields, unknown chapter/subtopic, core > 60 words, lengths, PYQ statistics, diagram bounds/shapes,
  LaTeX that does not compile, formula too wide), duplicates by id and by chapter+title. LaTeX → SVG at import (MathJax),
  tinted at draw time (royal red dark / royal blue light). Diagrams = portable vector spec drawn with react-native-svg.
- **APIs** `GET /api/witcards/chapter/{id}` (ETag/304, gzip), `GET /api/witcards/counts?exam=`, `GET /api/me/witcards`,
  `PUT /api/me/favourites`, `POST /api/me/seen`; merge registry plug-in `witcards` (guest favourites + seen join the account once).
  On every sign-in the phone's marks are also joined with the account's; sign-out leaves the phone a clean guest.
- **Screens** Subject (Class 11/12 tabs remembered, chapter rows with subtopic + card counts or "Soon", Biology grouped
  Botany / Zoology, Favourites button) · Chapter (subtopics, Start Wit Cards, Seen X / N, star, "Wit Cards jald aa rahe hain")
  · Deck (swipe, n / N, star, subtopic chips, opens at first unseen, web settles on a whole card) · Favourites (chapters + cards).
  Opened chapters are cached on the phone; an unopened chapter offline says "Connect once to load this chapter".
- **Sample** 40 hand-written cards, 10 each: Physics 11 Laws of Motion, Chemistry 11 Some Basic Concepts, Mathematics 12
  Integrals, Biology 11 Cell: The Unit of Life — every card with diagram, shortcut, insight, NCERT section.
- **Content kit** `/app/content_kit/`: README, 157 prompts (75 JEE + 82 NEET, one per backbone chapter) with format, rules,
  subtopic ids and three example cards; `tools/make_prompts.py`, `tools/tex2svg.mjs`.

## Tests
- Backend pytest: 53 passed (Phases 1–4, incl. `tests/test_phase4.py`).
- Testing agent: iteration 11 (3 defects + 2 minor) → fixed → iteration 12 all fixed; its 2 low notes also fixed
  (subtopic rows show "—" offline; sign-out clears phone marks).

## Quality numbers
| Q | Measured | Must / Plan | Verdict |
|---|---|---|---|
| Q-29 chapter open | median 216 ms, max 224 ms (10 trials, browser) | 600 / 250 | Plan met |
| Q-30 long tasks while swiping 10 formula cards | 0, 0, 0 (3 trials) | 3 / 0 | Plan met |
| Q-31 120-card payload (gzip) | synthetic 120-card files (`content_kit/tools/measure_payload.py`, built in memory, never served): every card a different formula 86.5 KB (worst); Chemistry mix 51.7 KB; sample mix 78.7 KB. Real 10-card chapters now 15.9 / 16.3 / 14.9 / 3.5 KB | 250 / 120 | Plan met |
| Q-32 content errors in 40 cards | 0 found in own NCERT check; tester checked every card renders all sections | 0 / 0 | met (owner review welcome) |
| Q-33 card beauty | tester: no layout, legibility or clutter faults | — | met |
| Q-34 fit at 390×844 and 340×720, both themes | 0 cut/overlap (only the decorative background glows bleed, by design) | 0 / 0 | met |

## Screenshots (`shots/`)
`card_{physics,chemistry,mathematics,biology}_{light,dark}_390.png`

## Deviations / notes
- With recovery codes off anyone who knows a number can reset its PIN (owner's decision, until OTP).
- Seen cards cannot be un-seen via the API (not required).

## Audit fixes (iteration_5, 10 Dec 2026)
- Seen: the card on screen (the first one too) is marked seen after 2 s (REQ-190); marks change from the latest state, so nothing is lost; resume opens at the first unseen card (REQ-184). Self-test: viewing cards 1–2 → "Seen 2 / 10" → reopens at 3 / 10.
- Each card shows its subtopic as a small spaced caps label next to "n / N" (REQ-187).
- Favourites empty text: "Star a card or chapter to keep it here".
- Q-31: MathJax glyphs are lifted into one shared glyph table per chapter (`glyphs` in the payload), ids/metadata stripped, numbers rounded to 1 decimal.
- Formulas set at ~24 px; at that size they use the true royal red #F2445C (dark) / royal blue (light) with the titles' halo; ones shrunk to fit use the small-text tone.
- Integrals card 1: parabolas sampled every 10 px and drawn as smooth cubic curves (all "plot" items are now smooth).
- Chapter-row star: filled royal blue/red; on web the row icons were painting under the glass blur layer (smudged) — fixed.
- Deck clamps at both ends (the list's flex gap was also applied to virtual spacers on web; now a separator).
- e1_tests: recovery-code test skipped as superseded (Revision 2), two account tests and the Stories test updated to current specs. 83 passed, 1 skipped.
- The 8 card screenshots are saved in `shots/` (jpeg).
