# Phase 31 · Words students see (G3 "The exam", part 11 of 12)

Phase version: phase-31
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 31 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md`, `06_BRAND.md`.

What Phase 30 delivered:
- One per-exam series constant: `/series/all-india-neet`, with redirects from the old addresses.
- Placeholder dates, hidden with "coming soon" and "TBC" marks.
- Independent test: iterations 385 and 386, nothing open. Routes are 492 / 534.

Known leftovers to clean up here:
- The header and footer say "JEE Main 2027", "BITSAT" and "JEE Guides".
- "teeno subjects" lines appear on NEET screens.

## Overall goal
Every word a student (or a public visitor / search engine) sees speaks NEET UG:
- screens and data
- SEO pages, hubs and guides
- landing, Home, instructions, result and analysis next-steps
- the PDF report and share picture
- Mission
- errors and toasts
- header and footer

The owner's own Hinglish labels stay byte-identical. The word "AI" is never shown to students.

Decisions (word map):
- JeeLive → NeetLive. JEE / JEE Main → NEET (UG). `jee-main` slugs in data → `neet-ug` (code-only identifiers may stay, each listed with a reason).
- Mathematics / Maths → the right Botany / Zoology / Biology wording where shown.
- "teeno subjects" (all three) → "chaaron subjects" (all four), and "3 subjects" → "4 subjects".
- percentile-first wording → marks and expected rank (NEET students think in marks / AIR). Keep "percentile" only where NTA's own term is truly needed, and explain each one in the ledger.
- "shift" → removed, or "paper".
- IIT / NIT / JoSAA → MBBS / BDS / medical colleges / MCC counselling. Use no specific college names unless they're already in the owner's data.
- BITSAT / COMEDK: no student link, menu item or hub anywhere. The header and footer show NEET items only ("NEET Guides", NEET UG 2027).
- Landing copy uses NEET defaults with the official tagline "Crack NEET with Live Power." The owner's final landing words and Mission story stay pending in `PENDING_OWNER.md` (non-blocking), with the defaults marked.
- SEO: `pages.json`, `hubs.json` and `guides.json` wording, titles and descriptions become NEET. Keep the URLs for pages that don't exist yet unpublished or redirected, never as broken JEE pages.
- **Ledger:** `memory/neetlive/WORD_LEDGER_P31.csv`, built from A1 plus a fresh search. Each hit is fixed, or kept with a reason (logic-only names). 0 open.
- **Guards:** prove the owner's Hinglish label diff = 0 with a script. Check that "AI" never shows to students by search plus a page walk.
- Same rules as before: re-run every guard, routes ≥ 492 / 534 with none removed, speed ≤ +5% (or explained as machine load with the health-check ratio, as before).

## Functional requirements
- REQ-277 [always] No student-visible screen, data text, header, footer, error or toast shall show JeeLive, JEE, jee-main, Maths, numerical, shift, IIT / NIT / JoSAA, BITSAT or COMEDK.
- REQ-278 [always] Subject-count wording shall say four subjects ("chaaron subjects" / "4 subjects").
- REQ-279 [always] Result and analysis wording shall lead with marks out of 720 and expected rank. Next-steps sentences shall name NEET subjects.
- REQ-280 [always] The PDF report and share picture text shall be NEET wording.
- REQ-281 [always] The SEO pages, hubs and guides shall have NEET titles, descriptions and text, with no broken JEE pages.
- REQ-282 [always] The landing and Mission screens shall use NEET defaults with "Crack NEET with Live Power." The owner's final words shall be tracked as pending.
- REQ-283 [always] The owner's Hinglish labels shall be unchanged (diff = 0). The word "AI" shall not appear to students.
- REQ-284 [always] The word ledger shall be closed with every kept item reasoned. Guards green. Routes ≥ 492 / 534. Speed ≤ +5%.

## Journeys
- id: JRN-253
  steps: As a public visitor, open the landing page, the header menus and the footer at 390 px and on laptop.
  expected: NEET words only, with "NEET Guides" and the tagline. No JEE, BITSAT or COMEDK. No sideways scroll, no page errors.
- id: JRN-254
  steps: As a TEST student, walk Home, the hub, the sections, the instructions and the player.
  expected: The word scan finds 0 banned words, and the four-subject wording is right.
- id: JRN-255
  steps: Submit a TEST paper; open the result, the analysis (with next steps), the PDF report and the share picture.
  expected: Marks out of 720 and expected-rank wording with NEET subjects. 0 banned words in the text, the PDF or the picture.
- id: JRN-256
  steps: Open the public SEO pages, hubs and guides, and check their page titles and descriptions.
  expected: NEET wording. No broken JEE page.
- id: JRN-257
  steps: Trigger common errors and toasts (wrong sign-in, offline save, expired page).
  expected: NEET or neutral wording, with no banned words and no "AI".
- id: JRN-258
  steps: Open Mission, Rank, My Tests and Profile as a TEST student.
  expected: 0 banned words. Defaults are marked pending where the owner's story is awaited.
- id: JRN-259
  steps: Run the Hinglish label diff script and the "AI" search plus walk.
  expected: Diff = 0. "AI" is not shown to students.
- id: JRN-260
  steps: Check the word ledger; run every guard; count routes; run the speed median of 3.
  expected: 0 open, each kept item reasoned. Guards green. Routes ≥ 492 / 534. Speed ≤ +5%.
