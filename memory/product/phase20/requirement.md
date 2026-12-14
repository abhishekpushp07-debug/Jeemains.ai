# Phase 20 · Side-by-side and the owner's look · G2 closed (G2 part 10 of 10)

Phase version: phase-20
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 20; fixed A / Y / Z: `../plan/README.md`. G2 so far: logo (traced master, Phase 11.1), light / dark tokens, teal glass (16.1, owner change), all sheets / JS / charts / PDF / share on tokens, `G2_PROOF.md` (27,866 texts, 0 below contrast; focus ring; 340 px no sideways scroll). Carried into this phase: Mission card / popup / share text still say "JEELIVE.AI" (brand name); og:image is a relative path (FIX_LIST).

## Overall goal
Close the brand step: no JeeLive brand **name** visible to students or the owner, every guide screen pictured after the change beside its before-picture, an owner-only brand review page with the side-by-side sheet and a downloadable PDF, and the G2 gate record.

Decisions:
- Brand-name pass: every rendered "JeeLive / JEELIVE.AI / Jeelive.ai / jeelive" **brand name** on student, owner and share surfaces → "NeetLive.ai" (or "NeetLive" where the short name reads better). Not JEE exam words (Phase 31). Use COPY_LEDGER.csv to find them; update the ledger (brand rows done, JEE rows stay for Phase 31). LOCAL changes.
- og:image / twitter:image → absolute URL built from `FRONTEND_URL` (MACHINE).
- Owner brand review page: `/super-admin/brand` (owner-only, read-only): the colour board (navy, royal blue, teal family, orange, royal red, green, violet, 4 subject colours), the logo set, and the side-by-side sheet (JeeLive before | NeetLive after) for every guide screen at 390 and 1440, light + dark. Plus "Download PDF", a single PDF of the sheet built on demand. A route contract for it; no student route. Hinglish/English labels short.
- Owner approval of the look is **recorded as pending** in PENDING_OWNER and does not block G3.
- Then close G2 in NEETLIVE_GATES.md (07 template), proof items of 06 §6 1–5, and the CHANGELOG LOCAL (brand) lines. Keep token names identical to JeeLive's for portability (check).

## Functional requirements
- REQ-191 [always] No rendered page, share picture, PDF, title or meta shall show a JeeLive brand name (scan of rendered text over the walk set + generated PDF / share pictures + built HTML).
- REQ-192 [always] og:image and twitter:image shall be absolute URLs on this site's own host.
- REQ-193 [always] Every before-picture row shall have an after-picture (light + dark where the before had them), indexed together.
- REQ-194 [event] When the owner opens `/super-admin/brand`, the system shall show the colour board, logo set and side-by-side sheet; "Download PDF" shall return a PDF of the sheet.
- REQ-195 [unwanted] If a non-owner opens `/super-admin/brand` or its API, then the system shall refuse it (401/403).
- REQ-196 [always] The G2 gate record shall be closed with the full proof list, and the owner-look approval recorded as pending.

## Journeys
- id: JRN-171
  steps: Run the rendered-text brand scan over landing, Home, hub, series, Mission (card, popup, share), result, analysis, PDF, share pictures, /owner-login, Super Admin, built index.html.
  expected: 0 JeeLive brand names; JEE exam words may remain (Phase 31).
- id: JRN-172
  steps: Fetch the site root HTML.
  expected: og:image and twitter:image are absolute own-host URLs returning 200.
- id: JRN-173
  steps: Compare before_pictures/index.csv with the after index.
  expected: Every before row has its after row.
- id: JRN-174
  steps: As owner open /super-admin/brand; press Download PDF. As a TEST student and signed out, request it.
  expected: Owner sees board, logos and side-by-side, and gets a PDF; others are refused.
- id: JRN-175
  steps: Read NEETLIVE_GATES.md G2 and PENDING_OWNER.md; token-name diff vs JeeLive's token list.
  expected: G2 closed with the proof list; owner-look approval pending; token names identical (plus additive ones).
- id: JRN-176
  steps: Speed median of 3; routes; health.
  expected: ≤ +5 %; routes 522 + the new owner route(s); health 200.
