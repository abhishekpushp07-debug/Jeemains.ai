# seo2.pdf: report back (4–5 Dec 2026)

Only what seo2.pdf asks. No API route, no database, no auth change. Nothing is live until the owner publishes.

## Phase 1: head tags and real HTML per public page
- What: one route list (`frontend/src/seo/pages.json`, 13 public URLs) feeds both the React pages (`src/seo/Head.js` sets
  title, description, canonical, og:*, twitter:*) and a plain-Node `postbuild` script (`frontend/scripts/prerender.js`, no
  browser) that writes `build/<route>/index.html` with the same head tags and the page text in the HTML.
- SEO pages: the text sits in `#seo-shell` before `#root`. CSS keeps React hidden while the shell is there, and the React page
  removes the shell when it shows the same content, so nothing flashes.
- Other public pages (home, about, privacy, accessibility): the text block sits inside `#root`, hidden for JavaScript users.
- Private screens (signed-in, attempt, result, admin, unknown) get `noindex, nofollow`.
- Files: `src/seo/Head.js`, `src/seo/pages.json`, `src/seo/hubs.json`, `scripts/prerender.js`, `package.json` (postbuild),
  `public/index.html`, `src/App.js`.
- Test: production build, then curl on a local static host. All 13 pages show title, canonical, one H1 and the body text
  (44–1083 words) with no JavaScript.

## Phase 2: sitemap, robots, 404
- `build/sitemap.xml` is written by the same script: the 13 indexable URLs only, with lastmod. Every one exists as a real file.
- `public/robots.txt`: every Disallow line kept, `Sitemap: https://jeelive.ai/sitemap.xml` added.
- Unknown URLs: a real "page not found" screen with links to /exams and Home, `noindex`.
- NOT POSSIBLE FROM CODE: a real HTTP 404 status. The live host (Emergent's Cloudflare Worker over R2) answers unknown paths
  with the app shell and status 200. Changing that needs the platform. Checked with the deployer.

## Phase 3: public pages with real text
- /jee-main/free-mock-tests, /jee-main/pyq, /jee-main/chapter-wise/physics | chemistry | mathematics, /bitsat/free-mock-tests,
  /jee-main/2027, plus unique titles and canonicals for /about, /privacy and /accessibility.
- Our own words only, with 3–5 original sample questions and our own explanations.
- Every number comes from live data, read only:
  - All India series: 50 mocks, 9 Dec 2026 – 27 Jan 2027, 75 questions, 180 minutes, +4/−1.
  - Chapter tests: 81 (30 / 24 / 27) with each chapter's real question count, 1250 questions per subject.
  - PYQ: 30 papers (2026: 19, 2025: 11).
  - BITSAT: 129 chapter tests of 50 questions each, and it says plainly that full mocks are not published yet.
- Every word, for reading before publishing: `docs/seo/PAGE_TEXT.md`.

## Phase 4: structured data and links
- JSON-LD in the built head:
  - Home: Organization and WebSite.
  - Every page: BreadcrumbList.
  - Index pages: ItemList.
  - FAQPage only where the FAQ is on the page.
  - MobileApplication (EducationalApplication, the Play URL, price 0). No ratings.
- Header links to the hubs. Footer links to all 9 hubs. Breadcrumbs on every public page, all real `<a href>` links.
- "Get it on Google Play" badge (official artwork, saved in the app) on home and in the footer, linking with
  `?utm_source=website&utm_medium=badge`.
- Test: every JSON-LD block parses, 13 pages, no duplicate title or description.
- OPEN: Google's Rich Results Test needs the live URL, so it runs after the publish. Google's Software App result asks for a
  rating or review. We have none and the PDF says not to add any, so that one item may show "aggregateRating / review missing"
  until the app has real Play ratings.

## Phase 5: speed
- All images lazy with alt text. The Rapid Fire tab art is now WebP (63 KB → 12 KB). Analytics load async or deferred.
  `pages.json` sits in its own chunk (main bundle 172.6 → 174.3 KB gzip).
- Lighthouse, mobile:

  | Page | When | Where | Perf | A11y | BP | SEO | LCP |
  |---|---|---|---|---|---|---|---|
  | Home | Before | live | 73 | 95 | 100 | 100 | 4.2 s |
  | /jee-main/free-mock-tests | After | local build | 93 | 100 | 96 | 100 | 2.1 s |
  | /jee-main/chapter-wise/physics | After | local build | 93 | 100 | 96 | 100 | 2.1 s |

  - On the SEO pages CLS is 0 and LCP is under the 2.5 s target.
  - Best practices 96 locally is only the preview API refusing a localhost page.
  - The home page on Lighthouse's Android phone waits for the App-first check (an existing feature, left untouched).

## Acceptance (preview)
1. Raw HTML without JavaScript shows title, H1, canonical and text on every page: PASS (local static host). On live after the
   publish.
2. Unique title and description on every public URL: PASS.
3. Sitemap is XML with only real pages, and robots has the Sitemap line: PASS (in the build). The live host must serve the file as
   XML; check after the publish.
4. A random URL returns HTTP 404: NOT POSSIBLE on this host (see Phase 2). It shows a not-found page with noindex.
5. Regression, all isolated, no paid AI:
   - Attempt, Student Choice, Misfire, Matched, Score 200, High Chance and Solution suites: 15 suites, all PASS.
   - Rapid Fire walk 16/16. App-first / Android doors 74/74. Login / account 19/19. Series walk 16/16. 2027 attempt walk 42/42.
6. Rich Results Test: after the publish (see Phase 4).

## Independent check (testing agent, /app/test_reports/iteration_331.json)
- All 11 public URLs pass: one H1, unique titles, canonical, breadcrumbs, CTAs, A–D samples, FAQ, header / footer hubs, the Play
  badge link, the not-found page with noindex, and no overflow at 390 / 340 px.
- Its findings, fixed after it ran:
  - og:image, og:type and twitter:card are now also set in the browser (they were only in the built HTML).
  - The not-found page has an H1.
- Left as they are (looks only): button heights in the hero row, and the light H1 weight on SEO pages.


## Gap from the SEO agent (2026-12-04): home canonical / og:url and noindex for every visitor
- Live check before the change (read-only curl): known bots (Googlebot, Bingbot, WhatsApp, Facebook, X, LinkedIn, Telegram,
  Slack, Discord, DuckDuckGo, Apple, Yandex) get the platform's rendered HTML, which already had them. A plain browser or tool
  got the raw build/index.html: no canonical, no og:url, no robots on "/" or on any unknown URL. The 13 SEO pages were fine.
- Why: build/index.html is both "/" and the host's answer to every unknown address, so one file serves both.
- Done in scripts/prerender.js:
  - build/index.html now carries `<link rel="canonical" href="https://jeelive.ai/">` and `og:url` = https://jeelive.ai/.
  - A tiny first script in its <head> runs before the app: on any address that is not one of the 13 pages it removes the
    canonical and og:url and adds `<meta name="robots" content="noindex, nofollow">` (the same rule as RouteHead).
  - Checked in a real browser with the app's JavaScript blocked (only the static HTML and that script): "/" and "/?utm=x" keep
    the home canonical and og:url, no noindex; an unknown address gets noindex with no canonical / og:url; the SEO pages keep
    their own canonical. Live after the next publish.
  - A client that runs no JavaScript at all (and is not a known bot) still reads home's canonical on an unknown URL: the URL is
    then folded into home, not indexed on its own. No static file can tell the two apart on this host.
- Real HTTP 404: NOT POSSIBLE from the app (deployer, 2026-12-04). The Worker falls back to index.html with 200 for every path
  that has no file; a build/404.html, _headers, _redirects, routes.json or not_found_handling file is not read. It needs an
  Emergent Worker change (a per-app not-found rule or a list of app route prefixes).
