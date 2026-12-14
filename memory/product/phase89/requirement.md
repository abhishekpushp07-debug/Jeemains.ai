# Phase 89 · G10 II: sitemap, robots, titles, IndexNow, proof of search · G10 closed (covers old Phases 89–90)

Phase version: phase-89
Context: `../overview.md` › lean re-plan G10; checklist `../plan/G08_G09_G10.md` › Phases 89 and 90. Phase 87 is closed (independent iteration_15, 9/9): PYQ pages + Guides gated Off, TEST-only scope switch. Public identity `site_url = https://neetlive.ai`; the custom domain's DNS is still owner-pending (it points at the registrar's parking addresses).

## Overall goal
1. **Site-wide search basics:**
   - `sitemap.xml` (index plus parts, with split rules) lists only NeetLive public pages.
   - `robots.txt` allows public pages and blocks `/super-admin` and `/api` (apart from public page doors).
   - Every public page has its own title, description, og and twitter tags, and a canonical link on neetlive.ai.
   - Organization and WebSite structured data.
   - A 404 page.
   - 301s from old JEE public paths to their NEET equivalents.
   - Cache headers for static pages.
   - The pages and hubs JSON rebuilt for NEET.
   - Owner help text.
2. **IndexNow:**
   - The key file is served.
   - Live sends happen only on production, with the key set and the host being neetlive.ai.
   - An hourly cron, live only.
   - Preview never sends.
   - A Search Console verification slot, left empty (owner-pending).
3. **Proof and G10 gate:**
   - sitemap / robots / titles / structured-data / no-JS checks
   - 10 sample PYQ pages (TEST) with correct keys and no JEE words
   - TTFB of public pages
   - no phone or attempt id on any public page
   - old JeeLive search files absent
   - `G10_GATE.md`, `G10_OWNER_SUMMARY.md` (with Search Console steps and domain steps in plain words), CHANGELOG
4. Leave the TEST fixtures in place for my check. Tidy any leftover tester-uploaded TEST guide.

Standard rules (guards, routes ≥ 523 / 568, speed ≤ +5%, Hinglish unchanged, TEST only, spend 0, JeeLive unchanged, no git reset / commit / deploy, the preview compiling, `yarn build` green).

## Functional requirements
- REQ-462 [always] `sitemap.xml` shall list only NeetLive public pages on `https://neetlive.ai`, with no JEE, Super Admin, API or TEST URL.
- REQ-463 [unwanted] If a sitemap part would exceed 50,000 URLs or 50 MB, then the system shall split it under a sitemap index.
- REQ-464 [always] `robots.txt` shall allow public pages, disallow `/super-admin` and `/api/` (except the public page doors), and name the sitemap on neetlive.ai.
- REQ-465 [always] Every public page shall have a unique title, a description, og and twitter tags, and a canonical link on neetlive.ai.
- REQ-466 [always] The home page shall carry Organization and WebSite JSON-LD naming "neetlive.ai" and the strapline "Crack NEET with Live Power".
- REQ-467 [unwanted] If a visitor opens an unknown public path, then the system shall show the NeetLive 404 page with HTTP status 404.
- REQ-468 [event] When a visitor opens an old JEE public path that has a NEET equivalent, the system shall answer 301 to the NEET path.
- REQ-469 [always] The IndexNow key file shall be served at its configured path only when `INDEXNOW_KEY` is set.
- REQ-470 [unwanted] If the environment is preview, or the host is not neetlive.ai, or the key is missing, then IndexNow shall send nothing.
- REQ-471 [optional] Where production has the key and the host is neetlive.ai, the hourly cron shall submit changed public URLs.
- REQ-472 [always] No title or description shall contain a JEE, IIT, JoSAA, BITSAT, Maths or exam-shift word.
- REQ-473 [always] No public page shall expose a phone number or an attempt id.
- REQ-474 [always] `G10_GATE.md` and `G10_OWNER_SUMMARY.md` shall exist, the summary giving Search Console and domain steps in plain words.

## Quality requirements
```
Q-19 Tag: Search.Correctness
     Scale: invalid sitemap/robots/JSON-LD findings
     Meter: XML parse + schema check of every sitemap part; JSON-LD parse of every public page
     Must: 0
     Plan: 0
Q-20 Tag: Exposure.Words
     Scale: forbidden words, phones, attempt ids, TEST URLs in public output
     Meter: scan of every public page, title, description and sitemap
     Must: 0
     Plan: 0
Q-21 Tag: Performance.TTFB
     Scale: p95 ms TTFB of home, /guides, a guide, robots, sitemap (in-pod)
     Meter: 50 fetches each
     Must: 800 ms
     Plan: 100 ms
Q-22 Tag: Safety.IndexNow
     Scale: IndexNow requests sent from preview
     Meter: outbound capture during suite
     Must: 0
     Plan: 0
```
