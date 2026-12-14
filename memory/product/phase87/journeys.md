# Phase 87 journeys · NEET PYQ pages + Guides

- id: JRN-409
  steps: As owner, with the TEST PYQ paper published, open the PYQ pages admin.
  expected: Both switches ("Google pages: NEET UG PYQ", "PYQ pages") are Off. There is a count of questions ready, the "Roke gaye sawaal" list and a 10-page sample list.
- id: JRN-410
  steps: With "PYQ pages" Off, open /neet-ug/pyq/{year} and a question page signed out.
  expected: 404.
- id: JRN-411
  steps: On an isolated DB (or with the TEST switch on only for TEST papers, per the fixture), turn "PYQ pages" On and fetch a question page with JavaScript disabled.
  expected: Full HTML with the question, the options A–D and the key matching the ledger. The canonical link is on https://neetlive.ai. Quiz / Question JSON-LD is present, along with meta robots noindex (Google switch Off), public cache headers, no shift / JEE words, and no phone or attempt id.
- id: JRN-412
  steps: The owner corrects one key on that PYQ paper; fetch the page again.
  expected: The page shows the corrected key.
- id: JRN-413
  steps: Mark a question on "Roke gaye sawaal", and add a question with no key; fetch both pages.
  expected: Neither page is published (404). The ready count drops accordingly.
- id: JRN-414
  steps: Turn the Google switch On (isolated); fetch the sitemap and the page.
  expected: The pages appear in the sitemap, and noindex is gone. When the switch is Off, they disappear and noindex is back.
- id: JRN-415
  steps: As owner, upload 3 files in "Articles daalo": a .md, a .docx with 2 images, a table and Hindi text, and a broken .pdf.
  expected: 2 guides are created. The .docx keeps its images, table and Hindi. The .pdf shows a plain reason, and the others are unaffected.
- id: JRN-416
  steps: Paste an article with "Save karte hi publish karo" On; then save another as a draft.
  expected: The first is published at once. The draft is not on /guides. The published / draft counts update.
- id: JRN-417
  steps: Open /guides and a guide page signed out at 340, 390 and 1440, and with JavaScript disabled.
  expected: The title is "NEET Guides" and only published guides are listed. The guide page has full HTML, Article JSON-LD and a canonical link on neetlive.ai. No sideways scroll, and no JeeLive guides.
- id: JRN-418
  steps: Press IndexNow "Abhi bhejo" on preview.
  expected: It is refused with "preview never sends", and nothing goes out.
- id: JRN-419
  steps: Run the word / phone / attempt-id scan over every built page, the TTFB measure, the guards, the G3–G9 suites, the route count and the speed check.
  expected: Scan 0. TTFB within Q-15. Green except the inherited suites. Routes ≥ 512 / 557. Speed ≤ +5%. Spend 0.
