# Phase 87 · G10 I: NEET PYQ public pages and NEET Guides (covers old Phases 87–88)

Phase version: phase-87
Context: `../overview.md` › lean re-plan G10; checklist `../plan/G08_G09_G10.md` › Phases 87 and 88, pocket by pocket; readiness notes `/app/memory/neetlive/SEO_PYQ_READINESS_P37.md`. G1–G9 (83–84) are closed; 86 is parked. The public identity is `site_url = https://neetlive.ai` (site.json / exam-site.json). Only TEST PYQ papers exist; the owner's real papers and articles come later.

## Overall goal
1. **NEET PYQ Google pages:**
   - `tejas/seo_pyq.py` is converted from JEE Main to NEET: year-only slugs (`/neet-ug/pyq/{year}` and a page per question), no shift word, built from `pyq_year`, and reading question text, options, key and solution straight from the published PYQ paper.
   - Each page shows the question, the options and the key, plus the owner's solution only where "Sirf mera hal" allows it.
   - The pages are no-JS HTML, carry a canonical link on neetlive.ai and Quiz / Question structured data, and are cached publicly at the edge.
   - Two owner switches, "Google pages: NEET UG PYQ" and "PYQ pages", both Off. A count of questions ready, the "Roke gaye sawaal" list, and the owner's sample list of 10 pages.
2. **NEET Guides:** Super Admin Guides (published / draft counts, "Articles daalo" for .md / .txt / .docx with many at once, paste, "Save karte hi publish karo"), the public `/guides` "NEET Guides" and guide pages with Article data. Images and tables in .docx; Hindi Unicode; a plain reason for a bad file. None of JeeLive's guides are carried over.
3. Fixtures for my independent check: a TEST PYQ paper and TEST guides on preview, recorded under "Phase 87 G10 fixtures" with a removal command.

Standard rules (guards, routes ≥ 512 / 557, speed ≤ +5%, Hinglish unchanged, TEST only, spend 0, JeeLive unchanged, no git reset / commit / deploy, the preview compiling).

## Functional requirements
- REQ-446 [always] PYQ pages shall be addressed `/neet-ug/pyq/{year}` and per question under it, with no "shift" or JEE word (interpreted slugs).
- REQ-447 [always] Each PYQ question page shall show the question, the four options A–D and the key that matches the paper's current answer-key ledger.
- REQ-448 [optional] Where the paper's "Sirf mera hal" allows the owner's solution, the page shall show that solution.
- REQ-449 [unwanted] If a question has no released key or is on the "Roke gaye sawaal" list, then its page shall not be published.
- REQ-450 [state] While "Google pages: NEET UG PYQ" is Off, every PYQ page shall carry `noindex` and be absent from sitemaps.
- REQ-451 [state] While "PYQ pages" is Off, PYQ page addresses shall answer 404.
- REQ-452 [always] PYQ and guide pages shall serve full HTML without JavaScript, with a canonical URL on `https://neetlive.ai`.
- REQ-453 [always] PYQ pages shall carry Quiz / Question structured data, and guide pages shall carry Article structured data.
- REQ-454 [always] Public PYQ and guide pages shall send public cache headers (interpreted: `public, max-age ≥ 300`).
- REQ-455 [always] Super Admin shall show the count of PYQ questions ready, the "Roke gaye sawaal" list and a sample list of 10 pages.
- REQ-456 [event] When the owner uploads one or more .md, .txt or .docx articles in "Articles daalo", the system shall create one guide per file, keeping images, tables and Hindi text.
- REQ-457 [unwanted] If an uploaded article file is unreadable or the wrong type, then the system shall show a plain reason for that file and keep the others.
- REQ-458 [optional] Where "Save karte hi publish karo" is On, a saved guide shall be published at once.
- REQ-459 [always] Public `/guides` shall be titled "NEET Guides" and list only published guides.
- REQ-460 [unwanted] If a page would contain a JEE, IIT, JoSAA, BITSAT, Maths or shift word, a phone or an attempt id, then the build shall flag it in the scan, and the scan shall fail.
- REQ-461 [unwanted] If preview tries to send IndexNow, then the system shall refuse it ("preview never sends").

## Quality requirements
```
Q-14 Tag: Trust.KeyCorrectness
     Scale: sampled PYQ pages whose shown key differs from the ledger's current key
     Meter: suite over every TEST page + 10-page owner sample
     Must: 0
     Plan: 0
Q-15 Tag: Performance.TTFB
     Scale: p95 ms time-to-first-byte of PYQ / guide pages on preview
     Meter: 50 fetches each, cold + warm
     Must: 800 ms
     Plan: 200 ms warm (estimate)
Q-16 Tag: Exposure.Words
     Scale: forbidden words, phones or attempt ids on public pages
     Meter: scan of every built page
     Must: 0
     Plan: 0
Q-17 Tag: Device.Layout
     Scale: sideways scroll or clipped content at 340 / 390 / 1440
     Meter: walk of sample pages
     Must: 0
     Plan: 0
Q-18 Tag: Content.Fidelity
     Scale: .docx images/tables/Hindi lost in conversion
     Meter: TEST .docx fixture with 2 images, 1 table, Hindi paragraph
     Must: 0 lost
     Plan: 0 lost
```
