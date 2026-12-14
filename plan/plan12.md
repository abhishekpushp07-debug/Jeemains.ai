# JEELIVE.AI — 12-phase plan for everything still left (4 Dec 2026, night)

Owner (4 Dec, night): "Sabse phle app ko kya dena hai wo do. Aur ek 12 phase ka plan bana kr execute kro. Aur plan me sare left work
ho kr do fir app guide ... Do not ask me any questions. Take all the decisions ... Seo me bas ye cheezein kro baki dusre agent krenge
tum bas pdf wala kr lo" (seo2.pdf, kept at /root/p2/seo/seo2.pdf, text in /root/p2/seo/seo2.txt).

Rules for every phase (unchanged golden rules):
- Small pockets, 1–3 files, additive. A pocket never changes how another feature works.
- Never touched: login / signup / PIN, AITS, attempts, answer saving, scoring, results, answer review, Rapid Fire, Super Admin
  behaviour, Student Choice, Score 200, Misfire, Random mock, every door the Android app uses (routes, fields, auth).
- No database schema change, no API route change, no auth change for SEO (seo2.pdf hard rule 1).
- Tests on isolated databases only, one suite at a time (`tests/runners/solo.sh`). Nothing is written to live by the builder.
  The builder never publishes; the owner does.
- The live build machine has no browser: pre-rendering is done by a plain Node script at build time (no Puppeteer, no Chrome).

## Phase 1 — The app's message first
- Final message for the app job (docs/app_reply_v7/MESSAGE_FOR_APP.md), refreshed for the 4 Dec publish.
- Read on live (read only): tags door, Solution door, High Chance door, so the message says only what live really does.

## Phase 2 — Close the last review's points
- High Chance memory checks (count + start seconds; daily full count), short forms (EMI / EMW), meaning-word guard
  (Definite / Indefinite, Organic / Inorganic, Alkyl / Aryl), Score 200 100 MB rule at dry-run start, tags `updated_at`,
  home header at 340 px. Re-run the suites around each.

## Phase 3 — SEO 1: head tags + real HTML per public page
- One route list file (title < 60, description < 155, canonical, og:*, twitter:*, one H1, body text, links) used by both
  the React pages (client head) and a Node `postbuild` script that writes `build/<route>/index.html` with the head tags and a
  plain-text content block inside #root (React then renders over it). Private screens get `noindex` (client side + static
  shell fallback).

## Phase 4 — SEO 2: sitemap, robots, 404
- `sitemap.xml` written by the same postbuild script from the route list (only public, indexable pages, lastmod).
- `robots.txt`: add `Sitemap: https://jeelive.ai/sitemap.xml`, keep every Disallow line.
- Unknown URLs: a real "page not found" screen linking /exams and Home, `noindex`; the HTTP 404 status only as far as the
  hosting allows (facts from the deployer; told plainly in the report if the host always answers 200).

## Phase 5 — SEO 3: public pages with real text
- /jee-main/free-mock-tests, /jee-main/pyq, /jee-main/chapter-wise/physics | chemistry | mathematics,
  /bitsat/free-mock-tests, /jee-main/2027; unique titles + canonicals for /about, /privacy, /accessibility.
- Only our own words; 3–5 ORIGINAL sample questions per page with our own explanations (no NTA text, no coaching text).
- Facts only from our own data (series dates, pattern, counts read from public doors). Page text written to
  docs/seo/PAGE_TEXT.md for the owner to read before he publishes.

## Phase 6 — SEO 4: structured data + links
- JSON-LD: Organization + WebSite (home), BreadcrumbList + ItemList (index pages), FAQPage only where the FAQ is visible,
  MobileApplication (Play id com.emergent.jeelivemobile.kt2g15). No ratings.
- Header / footer links to every public hub, breadcrumbs on every public page, real <a href> links,
  "Get it on Google Play" badge (home + footer) with ?utm_source=website&utm_medium=badge.

## Phase 7 — SEO 5: speed
- Lazy below-the-fold images, alt text, hero as WebP, analytics deferred. Lighthouse (mobile) before and after, both scores
  reported (run in the preview pod, never in the build).

## Phase 8 — SEO acceptance on the preview
- The PDF's six acceptance tests on the preview build (raw HTML without JavaScript, unique titles, sitemap, robots, 404,
  regression of login / mocks / attempts / results / Rapid Fire / admin / app doors). Rich-results check by a JSON-LD
  validator in the pod (Google's own tool needs the live URL: listed for after the publish).

## Phase 9 — Owner's January checklist (plan 2D)
- A short day-of-exam checklist on the owner's Matched page (read-only card: Yaad read state, Abhyaas accepted, today's
  shifts, five checks). No new switch, no AI.

## Phase 10 — Honest regression
- Old failing suites (iteration 135 / 137, test_ai_pause, the 20 old lines in 9 suites) brought to today's rules, test
  files only. The publish-readiness findings (old hard deletes / TTL caches) re-read; kept unless one can lose real data.

## Phase 11 — Live watch (read only)
- After the owner's publish: upkeep runs, Score 200 type / skill filled on live, Solution opens, High Chance. One pocket per
  problem found (preview fix, owner publishes).

## Phase 12 — App guide v8 + full check
- docs/app_reply_v8: everything the app needs after this plan (Score 200 tags, Solution, High Chance, SEO effects = none on
  app doors), full regression chain, independent review, memory files updated.


## Status (5 Dec, ~22:25 UTC)
- Phase 1: done. The app message is docs/app_reply_v7/MESSAGE_FOR_APP.md (refreshed with live facts plus the Matched PYQ rule).
- Phase 2: done (memory checks 20/20 and 13/13, 340 px header, Score 200 100 MB).
- Phases 3–8: done on the preview. See docs/seo/SEO_REPORT.md. Still open:
  - HTTP 404 needs the platform.
  - Rich Results Test and a live curl, after the publish.
- Added on the owner's word (5 Dec): Matched "2025 / 2026 PYQ = our database". See memory/CHANGELOG.md.
- Phase 9: done (36/36).
- Phase 10: done. See memory/hc900/PHASE10_OLD_SUITES.md (1 real bug fixed; iteration 135–137 classified).
- Phase 11: waits for the owner's publish (read-only live watch). Checklist: memory/ROADMAP.md, top.
- Phase 12: no new app door came out of this plan, so v7 stays the app guide (no v8 folder needed).
