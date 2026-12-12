# Phase 89 journeys · search basics + G10 proof

- id: JRN-420
  steps: Fetch /sitemap.xml (and every part it names) signed out.
  expected: Valid XML. Only https://neetlive.ai URLs of public pages. No /super-admin, /api internals, JEE paths or TEST pages while the switches are Off. The guides appear only when published.
- id: JRN-421
  steps: Fetch /robots.txt.
  expected: Allows public pages. Disallows /super-admin and /api/ (except the public page doors). A Sitemap line on https://neetlive.ai.
- id: JRN-422
  steps: Fetch the home page, /guides, a guide, /exams/neet-ug and the landing pages with JavaScript off.
  expected: Each page has its own title and description, og and twitter tags, and a canonical link on neetlive.ai. The home page has Organization and WebSite JSON-LD with "neetlive.ai" and "Crack NEET with Live Power". No forbidden words.
- id: JRN-423
  steps: Open an unknown path such as /no-such-page.
  expected: The NeetLive 404 page, with HTTP status 404 for the no-JS fetch.
- id: JRN-424
  steps: Open old JEE public paths (e.g. /exams/jee-main, /series/all-india-jee, /score-200).
  expected: 301 (or the existing redirect) to the NEET path, with no JEE page shown.
- id: JRN-425
  steps: On preview, trigger the IndexNow cron and "Abhi bhejo"; fetch the key-file path.
  expected: Nothing is sent ("preview never sends"). With INDEXNOW_KEY unset, the key file answers 404.
- id: JRN-426
  steps: In an isolated test, simulate production with the key set and host neetlive.ai; then with host = the emergent.host domain.
  expected: The first sends only changed public URLs, captured by a stub. The second sends nothing.
- id: JRN-427
  steps: With the TEST scope On, check 10 sample PYQ pages; then set it Off.
  expected: The keys match the ledger, there are no forbidden words, and no phone or attempt id appears. With the scope Off, they are gone from the sitemap again.
- id: JRN-428
  steps: Read G10_GATE.md and G10_OWNER_SUMMARY.md; run guards, the G3–G10 suites, the TTFB measure, the route count, speed and yarn build.
  expected: Both records exist. The summary has Search Console and domain steps in plain words. Green except the inherited suites. TTFB within Q-21. Routes ≥ 523 / 568. Speed ≤ +5%. Spend 0.
