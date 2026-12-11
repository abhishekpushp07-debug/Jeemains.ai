# Phase 32 · Proof of the exam · G3 closed (G3 "The exam", part 12 of 12)

Phase version: phase-32
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 32 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `07_GATES.md` §G3.

What G3 Phases 21–31 delivered:
- NEET UG is the only exam: P / C / B / Z, 180 questions, +4 / −1, maximum 720.
- NEET sections, MCQ only, the 82-chapter syllabus, chapter time 1.4 / 1.0 / 0.8 / 0.8.
- High Chance on NMC units, the series at `/series/all-india-neet`, and NEET words everywhere.
- Builder independent tests: iterations 374 to 387, all closed. Routes are 492 / 534.
- Production deployed (https://neet-mock-live.emergent.host). Its P31-PROD read-only smoke check passed except:
  - the health message names "jeemains.ai";
  - the old key and download paths return 200 with the "Page not found" app page (hosting setting, owner / platform);
  - signed-out `/api/openapi.json` returns 404 on production (preview returns 401).

## Overall goal
Prove G3 is complete with a full re-scan and re-walk of every student path, plus the core re-checks:
- the scoring proof
- four-subject full papers at 340 px and laptop
- BITSAT / COMEDK unreachable
- JEE records hidden with their data intact
- chapter counts, chapter time and the series path

Fix what the proof finds, re-walk, write the G3 gate record, the MACHINE / LOCAL CHANGELOG, the collected app-contract notes for Phase 84, an owner summary and a pending-list review. Also fix the two code-side production findings.

Decisions:
- **Health message:** service name "neetlive.ai" (LOCAL setting; MACHINE default unchanged).
- **openapi on production:** find out why it returns 404, without production access: compare how preview and production handle `/api/openapi.json` (for example docs_url disabled when a production flag is set, or a route mounted only in dev). If the cause is in the code, make signed-out return 401 in every environment and owner-only return 200. If it's the platform's routing, record it under "Production" in `PENDING_OWNER.md`. Never make it public.
- **Old JEE paths:** their 404 behaviour stays a hosting item (owner / platform). No code workaround that could break the app router.
- **Inventory:** re-run `make_inventory.py`. Each A1 leftover on a student path is fixed or explained, with 0 JEE words on student paths.
- **Word-scan walk at 390 px:** way in, Home, hub, sections, instructions, player, result, analysis, series, practice products, Rank, Mission, My Tests, Profile, Guides, info pages and the public SEO pages.
- **Records:** findings go in `memory/neetlive/FIX_P32.csv`. Write `memory/neetlive/G3_OWNER_SUMMARY.md` in plain words. Collect the app notes in `APP_CONTRACT_NOTES.md` for Phase 84.
- Same rules as before: re-run every guard, routes ≥ 492 / 534 with none removed, speed ≤ +5% (or explained with the health-check ratio).

## Functional requirements
- REQ-285 [always] The inventory re-run and the word scans across every student and public path shall find 0 JEE / BITSAT / COMEDK / Maths / numerical / shift / IIT / JoSAA / percentile words (disclaimers reasoned), and no "AI".
- REQ-286 [always] The scoring proof suite (720, −180, 0, bonus_all, multiple_accepted, fail-closed) shall pass.
- REQ-287 [event] When a TEST student takes a full 180-question, 4-subject paper at 340 px and on laptop, the start, answers, submit, result and analysis shall all work, with no sideways scroll and no page errors.
- REQ-288 [always] BITSAT / COMEDK direct URLs shall not be reachable for students. JEE records shall stay hidden with their data intact.
- REQ-289 [always] The chapter counts (29 / 21 / 17 / 15), the chapter time (1.4 / 1.0 / 0.8 / 0.8, 45 a subject = 180) and the series path shall re-check green.
- REQ-290 [always] The health message shall name neetlive.ai. Signed-out `/api/openapi.json` shall return 401 (code side), or the platform cause shall be recorded.
- REQ-291 [always] The G3 gate record, CHANGELOG, collected app notes, owner summary and pending review shall be written. The fix ledger shall be closed after the re-walk.
- REQ-292 [always] Every guard shall be green. Routes ≥ 492 / 534. Speed ≤ +5%.

## Journeys
- id: JRN-261
  steps: Re-run the inventory; word-scan walk at 390 px over every student and public path listed in Decisions.
  expected: 0 banned words and 0 "AI". Each leftover is explained.
- id: JRN-262
  steps: A TEST student takes a full 180-question paper at 340 px (tabs, answers in all 4 subjects, submit), then on laptop.
  expected: The paper works end to end. Result out of 720, with the 4 subjects and the Biology total. No sideways scroll, no page errors.
- id: JRN-263
  steps: Run the scoring proof suite.
  expected: All pass.
- id: JRN-264
  steps: As a TEST student, open the BITSAT and COMEDK hub URLs and the JEE hub URLs directly; as owner, list all exam records.
  expected: Students land on NEET pages. The JEE records are hidden with their data intact.
- id: JRN-265
  steps: Re-check the chapter counts, the chapter-time maths and the series path redirect.
  expected: 29 / 21 / 17 / 15. 180 min. `/series/all-india-jee` → `/series/all-india-neet`.
- id: JRN-266
  steps: Call health; call `/api/openapi.json` signed out and as owner on preview.
  expected: Health names neetlive.ai. Signed out gets 401, the owner gets 200. The production cause is recorded.
- id: JRN-267
  steps: Check the G3 gate record, CHANGELOG, app notes, owner summary, pending review and fix ledger.
  expected: All present. The fix ledger has 0 open.
- id: JRN-268
  steps: Run every guard; count routes; run the speed median of 3.
  expected: Green. Routes ≥ 492 / 534. Speed ≤ +5%.
